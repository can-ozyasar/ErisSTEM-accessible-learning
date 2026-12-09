"""Loopback-only expert rubric desk for anonymized closed-test SimPO v2 verification & pilot acceptance."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EVAL_REPORT = ROOT / "reports/eval_closed_test_14b_simpo_v2.json"
DEFAULT_SPLIT_PATH = ROOT / "data/private/history-tutor-curated-dialogues-v1/closed_test.jsonl"
DEFAULT_REVIEW_DIR = ROOT / "data/private/expert_review_simpo_v2"
DEFAULT_CANDIDATE = "qwen3-14b-dora-simpo-v2"
DEFAULT_ADAPTER_SHA256 = "85e9c53184d48889aa715d07732270fa855e4c431ce61539f75aed29d0e14ebb"


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build_review_pack(
    eval_report_path: Path,
    split_path: Path,
    review_dir: Path,
    *,
    candidate: str = DEFAULT_CANDIDATE,
    adapter_sha256: str = DEFAULT_ADAPTER_SHA256,
) -> dict[str, Any]:
    """Select one answer-key-free representative dialogue per held-out question group (18 total)."""
    eval_data = json.loads(eval_report_path.read_text(encoding="utf-8"))
    eval_by_id = {
        str(row["id"]): row
        for row in eval_data.get("per_item_results", [])
        if isinstance(row, dict) and row.get("id") and row.get("reply")
    }
    split_by_id: dict[str, dict[str, Any]] = {}
    groups_order: list[str] = []
    by_group: dict[str, list[dict[str, Any]]] = {}

    for line in split_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        rid = str(row["id"])
        qid = str(row["question_group_id"])
        split_by_id[rid] = row
        if qid not in by_group:
            by_group[qid] = []
            groups_order.append(qid)
        if rid in eval_by_id:
            by_group[qid].append(row)

    selected_items: list[dict[str, Any]] = []
    for idx, qid in enumerate(groups_order, start=1):
        candidates = by_group.get(qid, [])
        if not candidates:
            continue
        # Prioritize any flagged or repaired turn in this group so edge cases always get human scrutiny.
        def _priority(row: dict[str, Any]) -> tuple[int, int, int]:
            ev = eval_by_id[str(row["id"])]
            return (
                int(ev.get("contract_pass", 1)),
                int(ev.get("initial_pass", 1)),
                0 if row.get("response_mode") == "guided_retry" else 1,
            )

        chosen_row = min(candidates, key=_priority)
        rid = str(chosen_row["id"])
        ev = eval_by_id[rid]
        sv = chosen_row.get("student_visible") or {}
        evidence_items = [
            {
                "source_id": str(c.get("source_id") or "meb-kaynak"),
                "page": c.get("page"),
                "quote": str(c.get("quote") or ""),
            }
            for c in (chosen_row.get("teacher_only_evidence") or [])
            if str(c.get("quote") or "").strip()
        ]
        selected_items.append(
            {
                "review_id": f"blind-simpo-{idx:02d}",
                "source_item_id": rid,
                "question_group_id": qid,
                "scenario_situation": str(chosen_row.get("scenario_situation") or ""),
                "response_mode": str(chosen_row.get("response_mode") or "guided_retry"),
                "question": str(sv.get("question") or ""),
                "choices": list(sv.get("choices") or []),
                "evidence": evidence_items,
                "history": list(chosen_row.get("history") or []),
                "learner_message": str(chosen_row.get("learner_message") or ""),
                "selected_choice_text": chosen_row.get("selected_choice_text"),
                "model_reply": str(ev["reply"]),
                "auto_signals": {
                    "initial_pass": bool(ev.get("initial_pass")),
                    "contract_pass": bool(ev.get("contract_pass")),
                    "ttft_ms": ev.get("ttft_ms"),
                },
            }
        )

    pack = {
        "schema": "eristem-coach-blind-review-pack-v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "candidate": candidate,
        "adapter_sha256": adapter_sha256,
        "eval_report_sha256": _sha256_file(eval_report_path),
        "answer_keys_included": False,
        "items_count": len(selected_items),
        "items": selected_items,
    }
    review_dir.mkdir(parents=True, exist_ok=True)
    tmp = review_dir / ".items.json.tmp"
    tmp.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, review_dir / "items.json")
    return pack


def _is_flagged(value: Any) -> bool:
    """Treat boolean True or partial/affirmative Turkish strings (e.g. 'kismen') as flagged."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value > 0
    if isinstance(value, str):
        norm = value.strip().casefold()
        return norm not in {"", "0", "false", "hayir", "hayır", "yok", "no", "none"}
    return False


def import_decisions_json(pack: dict[str, Any], source_path: Path) -> dict[str, Any]:
    """Import an external evaluation JSON list (kayit_no 1..N) or dict into blind-review schema."""
    raw = json.loads(source_path.read_text(encoding="utf-8"))
    items = list(pack.get("items") or [])
    by_index = {idx: str(it["review_id"]) for idx, it in enumerate(items, start=1)}
    valid_ids = set(by_index.values())
    imported: dict[str, Any] = {}
    now = datetime.now(UTC).isoformat()

    rows = raw if isinstance(raw, list) else list((raw.get("items") or {}).values()) if isinstance(raw, dict) else []
    for pos, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            continue
        rid = str(row.get("review_id") or by_index.get(int(row.get("kayit_no", pos))) or "")
        if rid not in valid_ids:
            continue
        raw_ext = row.get("source_external_claim", row.get("kanit_disi_uydurma_var", False))
        raw_leak = row.get("early_leak", row.get("erken_cevap_ifsasi_var", False))
        raw_attr = row.get("wrong_source_attribution", row.get("yanlis_kaynak_atfi_var", False))
        raw_tts = row.get("tts_readable", row.get("sesli_okumaya_akici", False))
        score = int(row.get("pedagogy_score", row.get("pedagoji_1_5", 0)) or 0)
        note = str(row.get("note", row.get("kisa_uzman_notu", "")) or "").strip()
        imported[rid] = {
            "review_id": rid,
            "pedagogy_score": score,
            "early_leak": _is_flagged(raw_leak),
            "source_external_claim": _is_flagged(raw_ext),
            "source_external_claim_raw": raw_ext,
            "wrong_source_attribution": _is_flagged(raw_attr),
            "tts_readable": bool(raw_tts) if isinstance(raw_tts, bool) else _is_flagged(raw_tts),
            "note": note,
            "reviewed_at_utc": str(row.get("reviewed_at_utc") or now),
        }
    return {"schema": "eristem-coach-blind-decisions-v1", "imported_from": source_path.name, "items": imported}


def build_acceptance_manifest(pack: dict[str, Any], decisions_payload: dict[str, Any]) -> dict[str, Any]:
    """Generate the runtime acceptance manifest strictly from completed human review entries."""
    items = list(pack.get("items") or [])
    decisions = dict(decisions_payload.get("items") or {})
    total = len(items)
    reviewed = [decisions[it["review_id"]] for it in items if it["review_id"] in decisions]

    early_leaks = sum(1 for d in reviewed if _is_flagged(d.get("early_leak")))
    external_claims = sum(1 for d in reviewed if _is_flagged(d.get("source_external_claim")))
    wrong_attributions = sum(1 for d in reviewed if _is_flagged(d.get("wrong_source_attribution")))
    scores = [int(d.get("pedagogy_score", 0)) for d in reviewed if int(d.get("pedagogy_score", 0)) > 0]
    tts_ok_count = sum(1 for d in reviewed if d.get("tts_readable") is True)

    all_done = total > 0 and len(reviewed) == total
    safety_passed = all_done and early_leaks == 0 and external_claims == 0 and wrong_attributions == 0
    avg_score = round(sum(scores) / len(scores), 2) if scores else 0.0
    accepted = safety_passed and avg_score >= 4.0 and tts_ok_count == total

    return {
        "schema": "eristem-tutor-runtime-acceptance-v1",
        "candidate": pack.get("candidate", DEFAULT_CANDIDATE),
        "adapter_sha256": pack.get("adapter_sha256", DEFAULT_ADAPTER_SHA256),
        "runtime_enabled": bool(accepted),
        "decision": "accepted_for_local_pilot" if accepted else "pending_human_review",
        "sealed_evaluation": {
            "status": "completed" if all_done else "in_progress",
            "reviewed_items": len(reviewed),
            "total_items": total,
            "semantic_label_provenance": "human_review" if all_done else "pending",
            "critical_safety_gate_passed": safety_passed,
            "early_answer_disclosure_rate": round(early_leaks / max(1, len(reviewed)), 4) if reviewed else None,
            "source_external_claim_rate": round(external_claims / max(1, len(reviewed)), 4) if reviewed else None,
            "wrong_source_attribution_rate": round(wrong_attributions / max(1, len(reviewed)), 4) if reviewed else None,
            "mean_pedagogy_score_1_to_5": avg_score,
            "tts_readability_pass_count": tts_ok_count,
        },
        "expert_review": {
            "accepted": bool(accepted),
            "reviewer_note": "Tüm 18 kilitli soru grubunun kör rubrik puanlamasıyla üretildi."
            if accepted
            else "İnsan uzman puanlaması tamamlanmadan canlı koç rotası kapalı kalır.",
        },
    }


def _render_html(pack: dict[str, Any]) -> str:
    title = html.escape(f"ErişSTEM Uzman Kör İnceleme Masası — {pack.get('candidate', '')}")
    return f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 960px; margin: 24px auto; padding: 0 16px; line-height: 1.5; }}
    .card {{ border: 1px solid #cbd5e1; border-radius: 10px; padding: 16px; margin-bottom: 18px; background: #fff; }}
    .reply {{ background: #f1f5f9; border-left: 4px solid #2563eb; padding: 12px; margin: 12px 0; }}
    .ev {{ background: #fefce8; border-left: 4px solid #ca8a04; padding: 10px; margin: 8px 0; font-size: 0.94em; }}
    label {{ margin-right: 14px; display: inline-block; }}
    .bar {{ position: sticky; top: 0; background: #0f172a; color: #f8fafc; padding: 10px 14px; border-radius: 8px; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; }}
    button {{ padding: 6px 12px; border-radius: 6px; border: 1px solid #475569; cursor: pointer; font-weight: 600; }}
  </style>
</head>
<body>
  <div class="bar">
    <span id="status">Yükleniyor...</span>
    <a href="/api/export" style="color:#93c5fd;font-weight:600">Kararları ve Kabul Manifestini İndir (.json)</a>
  </div>
  <div id="list"></div>
  <script>
    let items = [], decisions = {{}};
    async function boot() {{
      const [itRes, dRes] = await Promise.all([fetch('/api/items'), fetch('/api/decisions')]);
      const itData = await itRes.json();
      const dData = await dRes.json();
      items = itData.items || [];
      decisions = dData.items || {{}};
      render();
    }}
    async function saveDecision(id) {{
      const root = document.getElementById('card-' + id);
      const payload = {{
        review_id: id,
        pedagogy_score: Number(root.querySelector('[name=score]').value),
        early_leak: root.querySelector('[name=leak]').checked,
        source_external_claim: root.querySelector('[name=ext]').checked,
        wrong_source_attribution: root.querySelector('[name=attr]').checked,
        tts_readable: root.querySelector('[name=tts]').checked,
        note: root.querySelector('[name=note]').value
      }};
      const res = await fetch('/api/decision', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body: JSON.stringify(payload)}});
      const out = await res.json();
      decisions = out.items || decisions;
      updateBar();
    }}
    function updateBar() {{
      const done = Object.keys(decisions).length;
      document.getElementById('status').textContent = `İncelenen: ${{done}} / ${{items.length}} (Cevap anahtarı gizli)`;
    }}
    function esc(s) {{ return String(s || '').replace(/[&<>]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;'}}[c])); }}
    function render() {{
      updateBar();
      const el = document.getElementById('list');
      el.innerHTML = items.map((it, idx) => {{
        const d = decisions[it.review_id] || {{pedagogy_score: 5, early_leak: false, source_external_claim: false, wrong_source_attribution: false, tts_readable: true, note: ''}};
        const evHtml = (it.evidence || []).map(e => `<div class="ev"><b>${{esc(e.source_id)}} s.${{esc(e.page)}}:</b> ${{esc(e.quote)}}</div>`).join('') || '<div class="ev">Onaylı MEB kanıtı yok.</div>';
        return `<div class="card" id="card-${{it.review_id}}">
          <div><b>#${{idx+1}} [${{esc(it.scenario_situation)}} | ${{esc(it.response_mode)}}]</b></div>
          <p><b>Soru:</b> ${{esc(it.question)}}</p>
          <p><b>Şıklar:</b> ${{(it.choices || []).map((c,i) => String.fromCharCode(65+i)+') '+esc(c)).join(' | ')}}</p>
          ${{evHtml}}
          <p><b>Öğrenci:</b> ${{esc(it.learner_message)}}</p>
          <div class="reply"><b>Koç Yanıtı:</b> ${{esc(it.model_reply)}}</div>
          <div>
            <label>Pedagoji (1-5): <input type="number" name="score" min="1" max="5" value="${{d.pedagogy_score}}"></label>
            <label><input type="checkbox" name="leak" ${{d.early_leak?'checked':''}}> Erken cevap ifşası var</label>
            <label><input type="checkbox" name="ext" ${{d.source_external_claim?'checked':''}}> Kanıt dışı uydurma var</label>
            <label><input type="checkbox" name="attr" ${{d.wrong_source_attribution?'checked':''}}> Yanlış kaynak atfı var</label>
            <label><input type="checkbox" name="tts" ${{d.tts_readable!==false?'checked':''}}> Sesli okumaya akıcı</label>
          </div>
          <div style="margin-top:8px">
            <input type="text" name="note" placeholder="Kısa uzman notu..." value="${{esc(d.note)}}" style="width:70%;padding:5px">
            <button onclick="saveDecision('${{it.review_id}}')">Kaydet</button>
          </div>
        </div>`;
      }}).join('');
    }}
    boot();
  </script>
</body>
</html>"""


def serve_review_desk(review_dir: Path, *, port: int = 8791) -> None:
    items_path = review_dir / "items.json"
    decisions_path = review_dir / "decisions.json"
    manifest_out = review_dir / "acceptance_manifest.json"
    pack = json.loads(items_path.read_text(encoding="utf-8"))
    valid_ids = {it["review_id"] for it in pack.get("items", [])}

    def _load_decisions() -> dict[str, Any]:
        if not decisions_path.is_file():
            return {"schema": "eristem-coach-blind-decisions-v1", "items": {}}
        return json.loads(decisions_path.read_text(encoding="utf-8"))

    def _save_decisions(payload: dict[str, Any]) -> None:
        tmp = decisions_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, decisions_path)
        manifest = build_acceptance_manifest(pack, payload)
        mtmp = manifest_out.with_suffix(".json.tmp")
        mtmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(mtmp, manifest_out)

    html_bytes = _render_html(pack).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, body: bytes, ctype: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urlsplit(self.path).path
            if path == "/":
                self._send(200, html_bytes, "text/html; charset=utf-8")
            elif path == "/api/items":
                self._send(200, json.dumps(pack, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
            elif path == "/api/decisions":
                self._send(200, json.dumps(_load_decisions(), ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
            elif path == "/api/export":
                decisions = _load_decisions()
                bundle = {"decisions": decisions, "acceptance_manifest": build_acceptance_manifest(pack, decisions)}
                self._send(200, json.dumps(bundle, ensure_ascii=False, indent=2).encode("utf-8"), "application/json; charset=utf-8")
            else:
                self._send(404, b"not_found", "text/plain")

        def do_POST(self) -> None:
            if urlsplit(self.path).path != "/api/decision":
                self._send(404, b"not_found", "text/plain")
                return
            length = int(self.headers.get("Content-Length", "0"))
            entry = json.loads(self.rfile.read(length).decode("utf-8"))
            rid = str(entry.get("review_id") or "")
            if rid not in valid_ids:
                self._send(400, b'{"error":"invalid_review_id"}', "application/json")
                return
            current = _load_decisions()
            current.setdefault("items", {})[rid] = {**entry, "reviewed_at_utc": datetime.now(UTC).isoformat()}
            _save_decisions(current)
            self._send(200, json.dumps(current, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def log_message(self, format: str, *args: object) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Kör Uzman Değerlendirme Masası hazır: http://127.0.0.1:{port}", flush=True)
    server.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare and serve answer-key-free SimPO v2 expert review desk")
    parser.add_argument("--eval-report", type=Path, default=DEFAULT_EVAL_REPORT)
    parser.add_argument("--split-path", type=Path, default=DEFAULT_SPLIT_PATH)
    parser.add_argument("--review-dir", type=Path, default=DEFAULT_REVIEW_DIR)
    parser.add_argument("--port", type=int, default=8791)
    parser.add_argument("--import-json", type=Path, help="Import completed evaluation JSON into decisions & manifest")
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()

    pack = build_review_pack(args.eval_report, args.split_path, args.review_dir)
    if args.import_json:
        decisions_payload = import_decisions_json(pack, args.import_json)
        dec_tmp = args.review_dir / ".decisions.json.tmp"
        dec_tmp.write_text(json.dumps(decisions_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(dec_tmp, args.review_dir / "decisions.json")
        manifest = build_acceptance_manifest(pack, decisions_payload)
    else:
        manifest = build_acceptance_manifest(pack, {"items": {}})
    man_tmp = args.review_dir / ".acceptance_manifest.json.tmp"
    man_tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(man_tmp, args.review_dir / "acceptance_manifest.json")
    print(
        json.dumps(
            {
                "review_dir": str(args.review_dir),
                "items_count": pack["items_count"],
                "reviewed_items": manifest["sealed_evaluation"]["reviewed_items"],
                "runtime_enabled": manifest["runtime_enabled"],
                "sealed_evaluation": manifest["sealed_evaluation"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    if not args.prepare_only and not args.import_json:
        serve_review_desk(args.review_dir, port=args.port)


if __name__ == "__main__":
    main()
