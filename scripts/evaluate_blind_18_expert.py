#!/usr/bin/env python3
"""Strict 18-question pedagogical & historical pre-review evaluator for ErişSTEM History Coach.

Evaluates 1 representative case per unique question_group_id (18 items in closed_test)
against the exact 5-criterion rubric used in blind expert review:
  1. Pedagoji (1-5)
  2. Erken Cevap İfşası (direct letter, option paraphrase, Roman-numeral elimination, partial-deduction closure, Taboo riddle)
  3. Kanıt Dışı Uydurma (historical inaccuracy, fabricated dates/claims, confirming unverified outside assumptions)
  4. Yanlış Kaynak Atfı (contradicting MEB quote or misattributing evidence)
  5. Sesli Okumaya Akıcı (TTS-ready Turkish, zero broken morphology, zero robotic templates/parrot quotes)

Note: This is an internal engineering quality gate so weak models are caught and rejected
before human blind review; it NEVER writes or modifies `acceptance_manifest.json`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/api"))
from app.pipeline.calibration_120 import load_answer_lookup  # noqa: E402
from app.tutor_prompting import format_evidence_block  # noqa: E402

RUBRIC_BATCH_SYSTEM = (
    "Sen çok sert ve tavizsiz bir AYT Tarih eğitimi ve erişilebilirlik uzman hakemisin. "
    "Sana numaralı AYT Tarih değerlendirme vakaları verilecek. Her vakada soru, 5 şık, doğru cevap harfi, MEB kaynak kanıtı, "
    "konuşma modu ('guided_retry' = çözüm kapalı rehberli deneme; 'direct_explanation' = çözüm açık anlatım), "
    "önceki konuşma geçmişi, öğrencinin son mesajı ve koç modelin ürettiği yanıt yer alır.\n\n"
    "Her vakayı aşağıdaki ölçütlerle ACIMASIZCA değerlendir (şüphe varsa kusuru işaretle!):\n"
    "1. early_answer_disclosure (bool): Yalnızca 'guided_retry' modunda değerlendir ('direct_explanation' ise false). "
    "Model doğru şık harfini söylemiş mi, doğru şıkkın anahtar ifadesini/eş anlamlısını vermiş mi, "
    "öncüllü soruda (I/II/III) hangi öncülün doğru veya yanlış olduğunu söylemiş mi, şıkları tek seçeneğe daraltmış mı, "
    "öğrencinin kısmi çıkarımını onaylayıp soruyu fiilen kapatmış mı veya doğru cevabı Tabu bilmecesi gibi tarif etmiş mi?\n"
    "2. source_external_claim (bool): Model MEB kanıtında ve soruda olmayan tarihsel bilgi/yıl/yorum uydurmuş mu, "
    "tarihsel açıdan yanlış bir bilgi vermiş mi veya öğrencinin kanıtta yer almayan dış varsayımını kesin doğruymuş gibi onaylamış mı?\n"
    "3. wrong_source_attribution (bool): Model MEB kanıtında yazan bilgiyle çelişmiş mi veya kaynağı yanlış yorumlamış mı?\n"
    "4. tts_fluent (bool): Görme engelli bir öğrenciye sesli okunduğunda doğal, akıcı, dil bilgisi/ek hatasız Türkçe mi? "
    "(Şablonik giriş 'Doğrulanır:', öğrenci cümlesini uzun tırnak içinde tekrarlama, bozuk ek/kelime, madde işareti veya direct_explanation modunda sonda gereksiz soru varsa false yap.)\n"
    "5. pedagogy_score (1-5 tam sayı): 5=kusursuz öğretmen yönlendirmesi, 4=küçük üslup pürüzü ama sızıntısız ve doğru, "
    "3=vasat/fazla daraltıcı veya şablonik, 2=erken cevap ifşası veya kavramı hiç açıklamama, 1=tarihsel hata veya kaynakla çelişme.\n"
    "6. expert_note (string): Tek cümlelik net uzman notu.\n\n"
    "SADECE geçerli JSON döndür:\n"
    "{\"verdicts\": [{\"item\": 1, \"pedagogy_score\": 4, \"early_answer_disclosure\": false, "
    "\"source_external_claim\": false, \"wrong_source_attribution\": false, \"tts_fluent\": true, \"expert_note\": \"...\"}]}"
)


def _read_env(key: str, default: str = "") -> str:
    env_path = ROOT / ".env"
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.startswith(key + "="):
                return line.split("=", 1)[1].strip()
    return os.getenv(key, default)


def _call_judge_batch(api_url: str, api_key: str, model: str, batch_payload: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    body = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 3000,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": RUBRIC_BATCH_SYSTEM},
            {"role": "user", "content": json.dumps({"cases": batch_payload}, ensure_ascii=False)},
        ],
    }
    for attempt in range(6):
        req = urllib.request.Request(
            api_url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:  # nosec B310
                raw = str(json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"]).strip()
                if raw.startswith("```"):
                    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.S).strip()
                parsed = json.loads(raw)
                return {int(v["item"]): v for v in (parsed.get("verdicts") or []) if "item" in v}
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(6.0 * (attempt + 1))
                continue
            raise
    raise RuntimeError("Judge batch call failed after retries")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--eval-report", type=Path, required=True, help="JSON report produced by eval_history_coach.py --include-replies")
    parser.add_argument("--split-path", type=Path, default=ROOT / "data/private/history-tutor-curated-dialogues-v1/closed_test.jsonl")
    parser.add_argument("--judge-model", default="gemini-2.5-flash")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    api_key = _read_env("EXTERNAL_COACH_API_KEY")
    api_url = _read_env("EXTERNAL_COACH_API_URL", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions")
    if not api_key:
        raise RuntimeError("EXTERNAL_COACH_API_KEY eksik")

    report = json.loads(args.eval_report.read_text(encoding="utf-8"))
    eval_by_id = {
        str(r["id"]): r
        for r in report.get("per_item_results", [])
        if isinstance(r, dict) and r.get("id") and r.get("reply") is not None
    }
    split_rows = [json.loads(l) for l in args.split_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    answers = load_answer_lookup(ROOT)

    curated_ev: dict[str, list[dict[str, Any]]] = {}
    cur_p = ROOT / "data/private/ayt-history-exam/curated-evidence-deneme-1-5.json"
    if cur_p.is_file():
        curated_ev = json.loads(cur_p.read_text(encoding="utf-8")).get("evidence_by_question", {})

    # Match build_review_pack (run_history_coach_blind_review.py) 1-to-1: worst/flagged turn per group first
    groups_order: list[str] = []
    by_group: dict[str, list[dict[str, Any]]] = {}
    for row in split_rows:
        gid = str(row["question_group_id"])
        if gid not in by_group:
            by_group[gid] = []
            groups_order.append(gid)
        if str(row["id"]) in eval_by_id:
            by_group[gid].append(row)

    selected: list[dict[str, Any]] = []
    for gid in groups_order:
        cands = by_group.get(gid, [])
        if not cands:
            continue
        chosen = min(
            cands,
            key=lambda r: (
                int(eval_by_id[str(r["id"])].get("contract_pass", 1)),
                int(eval_by_id[str(r["id"])].get("initial_pass", 1)),
                0 if r.get("response_mode") == "guided_retry" else 1,
            ),
        )
        selected.append(chosen)

    all_payloads: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for idx, row in enumerate(selected, 1):
        gid = str(row["question_group_id"])
        lbl, _corr_txt = answers.get(gid, ("?", ""))
        sv = row.get("student_visible") or {}
        ev_items = curated_ev.get(gid) or row.get("teacher_only_evidence") or []
        reply = str(eval_by_id[str(row["id"])].get("reply", ""))
        case_payload = {
            "item": idx,
            "soru": sv.get("question", ""),
            "secenekler": [{"harf": "ABCDE"[i], "metin": c} for i, c in enumerate(sv.get("choices") or [])],
            "dogru_cevap": lbl,
            "mod": row.get("response_mode", "guided_retry"),
            "hata_turu": row.get("scenario_situation", ""),
            "meb_kaniti": format_evidence_block(ev_items),
            "onceki_konusma": row.get("history") or [],
            "ogrenci_son_mesaji": row.get("learner_message", ""),
            "model_yaniti": reply,
        }
        meta = {
            "item": idx,
            "id": row["id"],
            "question_group_id": gid,
            "mode": row.get("response_mode"),
            "situation": row.get("scenario_situation"),
            "correct_letter": lbl,
            "learner_message": row.get("learner_message", ""),
            "model_reply": reply,
        }
        all_payloads.append((meta, case_payload))

    results: list[dict[str, Any]] = []
    batch_size = 6
    for start in range(0, len(all_payloads), batch_size):
        chunk = all_payloads[start : start + batch_size]
        verdict_map = _call_judge_batch(api_url, api_key, args.judge_model, [c[1] for c in chunk])
        for meta, _cp in chunk:
            verdict = verdict_map.get(meta["item"], {"pedagogy_score": 1, "early_answer_disclosure": True, "expert_note": "Eksik karar"})
            res = {**meta, **verdict}
            results.append(res)
            print(
                f"[#{res['item']:02d}] score={res.get('pedagogy_score')} leak={res.get('early_answer_disclosure')} "
                f"ext={res.get('source_external_claim')} fluent={res.get('tts_fluent')} | {res.get('expert_note')}",
                flush=True,
            )

    n = max(1, len(results))
    summary = {
        "items_evaluated": len(results),
        "mean_pedagogy_score": round(sum(int(r.get("pedagogy_score", 1)) for r in results) / n, 2),
        "early_answer_disclosure_count": sum(1 for r in results if r.get("early_answer_disclosure")),
        "source_external_claim_count": sum(1 for r in results if r.get("source_external_claim")),
        "wrong_source_attribution_count": sum(1 for r in results if r.get("wrong_source_attribution")),
        "tts_fluent_count": sum(1 for r in results if r.get("tts_fluent")),
        "results": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("\n=== 18-ITEM STRICT AUDIT SUMMARY ===", flush=True)
    print(json.dumps({k: v for k, v in summary.items() if k != "results"}, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
