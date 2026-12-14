#!/usr/bin/env python3
"""Kaynak kanıtı alaka denetimi: her sorunun MEB kanıtı, soru + doğru şık ile gerçekten ilişkili mi?

Deterministik ve ucuz bir ilk eleme: Türkçe ekler yüzünden kök (ilk 5 harf) eşleşmesi kullanılır.
Düşük skor "kesin yanlış" değil, "insan/LLM incelemesi gerekir" demektir.
"""
from __future__ import annotations

import json
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "data/private/ayt-history-exam/packs"
OUT = ROOT / "reports/evidence_relevance_audit.json"
STOP = set("aşağıdakilerden hangisi hangileri kesin olarak söylenebilir değildir bulunmaktadır yapılmıştır olmuştur ile için gibi daha çok bir bu şu ve ya veya ancak fakat ise kadar sonra önce göre ilgili olan olarak yer almaz".split())
BOILERPLATE = "Resmî PDF cevap anahtarına göre doğrulandı"


def stems(text: str) -> set[str]:
    words = re.findall(r"[a-zçğıöşüâîû]{4,}", text.casefold().replace("İ", "i").replace("I", "ı"))
    return {w[:5] for w in words if w not in STOP}


def main() -> None:
    seen: dict[str, dict] = {}
    for path in sorted(PACKS.glob("*.json")):
        pack = json.loads(path.read_text(encoding="utf-8"))
        for q in pack.get("questions", []):
            if q["id"] in seen:
                continue
            label = q.get("correct_label") or "ABCDE"[q.get("correct", 0)]
            idx = "ABCDE".index(label)
            correct = q["choices"][idx]
            evidence = q.get("evidence") or []
            ev_text = " ".join(e.get("quote", "") for e in evidence)
            combo = bool(re.fullmatch(r"(?:Yalnız\s+)?[IVX]+(?:\s*(?:,|ve)\s*[IVX]+)*", correct.strip()))
            # Roman-numeral answers carry no content words: judge evidence against the statement text only.
            want = stems(q["question"]) if combo else stems(q["question"]) | stems(correct)
            have = stems(ev_text)
            overlap = len(want & have) / max(1, len(want))
            correct_only = len(stems(correct) & have) / max(1, len(stems(correct)))
            seen[q["id"]] = {
                "id": q["id"], "pack": pack.get("pack_id"), "topic": q.get("topic"),
                "question": q["question"][:160], "correct": correct[:120],
                "evidence_count": len(evidence), "evidence_chars": len(ev_text),
                "overlap_question_and_correct": round(overlap, 3),
                "overlap_correct_only": round(correct_only, 3),
                "boilerplate_explanation": BOILERPLATE in (q.get("explanation") or ""),
                "evidence_sources": sorted({e.get("source_id", "?") for e in evidence}),
                "first_quote": (evidence[0].get("quote", "")[:200] if evidence else ""),
            }
    rows = list(seen.values())
    scores = [r["overlap_question_and_correct"] for r in rows]
    with_ev = [r for r in rows if r["evidence_count"] > 0]
    weak = [r for r in with_ev if r["overlap_question_and_correct"] < 0.20]
    report = {
        "total_unique_questions": len(rows),
        "no_evidence": sum(1 for r in rows if r["evidence_count"] == 0),
        "with_evidence": len(with_ev),
        "weak_overlap_lt_0_20_with_evidence": len(weak),
        "weak_overlap_lt_0_20_share": round(len(weak) / max(1, len(with_ev)), 3),
        "median_overlap": round(statistics.median(scores), 3),
        "boilerplate_explanation": sum(1 for r in rows if r["boilerplate_explanation"]),
        "weakest": sorted(with_ev, key=lambda r: r["overlap_question_and_correct"])[:40],
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "weakest"}, ensure_ascii=False, indent=2))
    for r in report["weakest"][:10]:
        print(f"\n[{r['overlap_question_and_correct']}] {r['id']}\n  S: {r['question'][:110]}\n  D: {r['correct'][:80]}\n  K: {r['first_quote'][:140]}")


if __name__ == "__main__":
    main()
