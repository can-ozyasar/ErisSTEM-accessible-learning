#!/usr/bin/env python3
"""DeepSeek hakemiyle kanıt alaka yargısı: şüpheli (düşük örtüşme) + kontrol örneği (yüksek örtüşme)."""
from __future__ import annotations

import json
import os
import random
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "data/private/ayt-history-exam/packs"
AUDIT = ROOT / "reports/evidence_relevance_audit.json"
OUT = ROOT / "reports/evidence_relevance_judged.json"


def load_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("DEEPSEEK_API_KEY="):
            return line.split("=", 1)[1].strip()
    return os.environ.get("DEEPSEEK_API_KEY", "")


def judge(key: str, q: dict) -> dict:
    letters = "ABCDE"
    label = q.get("correct_label") or letters[q.get("correct", 0)]
    payload = {
        "soru": q["question"], "secenekler": {letters[i]: c for i, c in enumerate(q["choices"])},
        "dogru_sik": label, "kanit_parcalari": [e.get("quote", "") for e in q.get("evidence", [])],
    }
    prompt = (
        "Bir tarih sorusunun öğrenciye gösterilecek MEB kaynak kanıtlarını denetliyorsun. Kanıt, sorudaki kavramı veya doğru şıkkın "
        "neden doğru olduğunu açıklamaya gerçekten yardım ediyor mu? Karar: 'relevant' (doğrudan yardımcı), 'partial' (konuyla ilgili ama "
        "soruyu çözmeye yetmiyor), 'irrelevant' (konu dışı / başka konudan). Yalnız JSON: {\"verdict\":\"...\",\"reason\":\"tek kısa cümle\"}.\n"
        + json.dumps(payload, ensure_ascii=False)
    )
    body = {"model": "deepseek-chat", "temperature": 0, "max_tokens": 160, "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request("https://api.deepseek.com/chat/completions", data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                out = json.loads(json.loads(r.read())["choices"][0]["message"]["content"])
            return {"id": q["id"], "verdict": out.get("verdict", "error"), "reason": str(out.get("reason", ""))[:200]}
        except Exception as exc:  # noqa: BLE001 - network flake, retry
            err = type(exc).__name__
    return {"id": q["id"], "verdict": "error", "reason": err}


def main() -> None:
    key = load_key()
    assert key, "DEEPSEEK_API_KEY bulunamadı"
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    weak_ids = {r["id"] for r in audit["weakest"]}
    questions: dict[str, dict] = {}
    for path in sorted(PACKS.glob("*.json")):
        for q in json.loads(path.read_text(encoding="utf-8")).get("questions", []):
            questions.setdefault(q["id"], q)
    # weakest list holds only top-40; recompute full weak set cheaply from the same rule
    import re
    sys.path.insert(0, str(ROOT / "scripts"))
    import audit_evidence_relevance as ar  # noqa: E402
    weak, strong = [], []
    for q in questions.values():
        ev = " ".join(e.get("quote", "") for e in q.get("evidence", []))
        if not ev:
            continue
        label = q.get("correct_label") or "ABCDE"[q.get("correct", 0)]
        correct = q["choices"]["ABCDE".index(label)]
        combo = bool(re.fullmatch(r"(?:Yalnız\s+)?[IVX]+(?:\s*(?:,|ve)\s*[IVX]+)*", correct.strip()))
        want = ar.stems(q["question"]) if combo else ar.stems(q["question"]) | ar.stems(correct)
        score = len(want & ar.stems(ev)) / max(1, len(want))
        (weak if score < 0.20 else strong).append(q)
    random.Random(7).shuffle(strong)
    control = strong[:40]
    if "--all" in sys.argv:
        jobs = [(q, "all") for q in weak + strong]
    else:
        jobs = [(q, "suspect") for q in weak] + [(q, "control") for q in control]
    print(f"şüpheli={len(weak)} kontrol={len(control)}", flush=True)
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda j: {**judge(key, j[0]), "group": j[1]}, jobs))
    def tally(group: str) -> dict:
        rows = [r for r in results if r["group"] == group]
        return {v: sum(1 for r in rows if r["verdict"] == v) for v in ("relevant", "partial", "irrelevant", "error")} | {"n": len(rows)}
    groups = ("all",) if "--all" in sys.argv else ("suspect", "control")
    summary = {g: tally(g) for g in groups}
    if "--all" in sys.argv:
        ids = sorted(r["id"] for r in results if r["verdict"] == "irrelevant")
        qfile = ROOT / "apps/api/app/data/evidence_quarantine.json"
        qfile.parent.mkdir(parents=True, exist_ok=True)
        qfile.write_text(json.dumps({"schema": "eristem-evidence-quarantine-v1", "method": "deepseek-chat relevance judge, temperature 0",
                                     "count": len(ids), "question_ids": ids}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("karantina:", len(ids), "->", qfile)
    OUT.write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
