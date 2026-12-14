#!/usr/bin/env python3
"""Aynı sorular, aynı yapılandırılmış öğretmen istemi: Colab 14B vs DeepSeek (otomatik, cevap anahtarlı ölçüm).

Ölçütler (hepsi otomatik ve nesnel):
  letter_acc        modelin 'doğru şık X' dediği harf == resmi cevap anahtarı
  fabricated_year   yanıtta kanıtta/soruda/şıklarda geçmeyen yıl var
  repeats_question  yanıt soru metnini kelimesi kelimesine tekrar ediyor (öğretmen değil, papağan)
  too_short/long    80 karakterden kısa veya 1100'den uzun
  latency_s         toplam yanıt süresi
Her model için yalnız sorun olan soruların kanıtı olan alt kümesi kullanılır; kara listedeki soru atlanır.
"""
from __future__ import annotations

import json
import random
import re
import statistics
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "data/private/ayt-history-exam/packs"
QUARANTINE = ROOT / "apps/api/app/data/evidence_quarantine.json"
OUT = ROOT / "reports/coach_model_comparison.json"
YEAR = re.compile(r"\b(1\d{3}|20\d{2})\b")
NEG = re.compile(r"(değildir|değil\b|yer almaz|söylenemez|bulunmaz|yoktur|ulaşılamaz|yanlıştır|dışındadır|olmamıştır)", re.I)


def env(name: str) -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()
    return ""


def build_prompt(q: dict, label: str) -> str:
    letters = "ABCDE"
    evidence = "\n".join(e.get("quote", "") for e in q["evidence"])
    payload = {
        "soru": q["question"], "soru_yonu": "OLUMSUZ (doğru şık ifadenin YANLIŞ / kapsam dışı olanıdır)" if NEG.search(q["question"][-220:]) else "OLUMLU",
        "secenekler": [{"harf": letters[i], "metin": c} for i, c in enumerate(q["choices"])],
        "dogru_harf": label, "meb_kanitlari": evidence, "ogrenci_mesaji": "bilmiyorum, bu soruyu açıklar mısın?",
    }
    return ("Sen deneyimli bir Türk tarih öğretmenisin. Öğrenci takıldı. Doğru şıkkın neden doğru olduğunu yalnız meb_kanitlari ve sorudaki "
            "bilgilerle, konuşur gibi 5-8 cümleyle anlat; kanıtta ve soruda geçmeyen yıl/isim/olay ekleme. Cevabı 'Doğru şık X' diye açıkça belirt. "
            "Yalnız JSON: {\"aciklama\":\"...\"}.\n" + json.dumps(payload, ensure_ascii=False))


def call_model(kind: str, prompt: str) -> tuple[str, float]:
    start = time.monotonic()
    if kind == "deepseek":
        url, key, model = "https://api.deepseek.com/chat/completions", env("DEEPSEEK_API_KEY"), "deepseek-chat"
    else:
        url, key, model = env("LOCAL_TUTOR_LLM_URL"), "", env("LOCAL_TUTOR_LLM_MODEL") or "eristem-history-coach"
    body = {"model": model, "temperature": 0.2, "max_tokens": 520, "messages": [{"role": "user", "content": prompt}]}
    if kind == "deepseek":
        body["response_format"] = {"type": "json_object"}
    headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {key}"} if key else {})}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        content = json.loads(r.read())["choices"][0]["message"]["content"]
    try:
        content = json.loads(content)["aciklama"]
    except (ValueError, KeyError, TypeError):
        pass  # fine-tuned model may answer in plain text
    return str(content).strip(), time.monotonic() - start


def stated_letter(text: str) -> str | None:
    m = re.search(r"(?i:doğru\s+(?:şık|cevap|yanıt)[^A-E]{0,12}|cevap[^A-E]{0,6})\b([A-E])\b", text) or re.search(r"\b([A-E])\s+(?i:şıkkı\s+doğru)", text)
    return m.group(1) if m else None


def evaluate(kind: str, q: dict, label: str) -> dict:
    row = {"id": q["id"], "model": kind}
    try:
        text, latency = call_model(kind, build_prompt(q, label))
    except Exception as exc:  # noqa: BLE001
        return {**row, "error": type(exc).__name__}
    allowed = set(YEAR.findall(" ".join([q["question"], *q["choices"], *(e.get("quote", "") for e in q["evidence"])])))
    row.update({
        "latency_s": round(latency, 1), "stated_letter": stated_letter(text),
        "letter_correct": stated_letter(text) == label,
        "fabricated_year": any(y not in allowed for y in YEAR.findall(text)),
        "too_short": len(text) < 80, "too_long": len(text) > 1100,
        "repeats_question": q["question"][:60].casefold() in text.casefold(),
        "negative_root": bool(NEG.search(q["question"][-220:])), "text": text[:700],
    })
    return row


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--deneme-1-5", action="store_true", help="Deneme Kitabi 1-5 (49 soru, temizlenmis MEB kanitiyla)")
    parser.add_argument("--models", default="deepseek,local14b", help="Virgulle ayrilmis modeller: deepseek,local14b")
    parser.add_argument("--n", type=int, default=30)
    args = parser.parse_args()

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    curated = {}
    for p in (
        ROOT / "data/private/ayt-history-exam/curated-evidence-deneme-1-5.json",
        ROOT / "apps/api/app/data/evidence_curated_deneme_1_5.json",
    ):
        if p.exists():
            curated = json.loads(p.read_text(encoding="utf-8")).get("evidence_by_question", {})
            break

    if args.deneme_1_5:
        sample = []
        for i in range(1, 6):
            for q in json.loads((PACKS / f"deneme-kitabi-0{i}.json").read_text(encoding="utf-8"))["questions"]:
                q2 = {**q, "evidence": curated[q["id"]]} if q["id"] in curated else q
                if q2.get("evidence"):
                    sample.append(q2)
    else:
        banned = set(json.loads(QUARANTINE.read_text())["question_ids"]) if QUARANTINE.exists() else set()
        pool: dict[str, dict] = {}
        for path in sorted(PACKS.glob("*.json")):
            for q in json.loads(path.read_text(encoding="utf-8")).get("questions", []):
                q2 = {**q, "evidence": curated[q["id"]]} if q["id"] in curated else q
                if q2.get("evidence") and q2["id"] not in banned:
                    pool.setdefault(q2["id"], q2)
        items = list(pool.values())
        random.Random(2026).shuffle(items)
        sample = items[:args.n]
        neg = [q for q in items[args.n:] if NEG.search(q["question"][-220:])][:max(6, args.n // 5)]
        sample += neg
    jobs = [(kind, q) for q in sample for kind in models]
    with ThreadPoolExecutor(6) as ex:
        rows = list(ex.map(lambda j: evaluate(j[0], j[1], j[1].get("correct_label") or "ABCDE"[j[1].get("correct", 0)]), jobs))
    summary = {}
    for kind in models:
        r = [x for x in rows if x["model"] == kind]
        ok = [x for x in r if "error" not in x]
        neg_rows = [x for x in ok if x["negative_root"]]
        summary[kind] = {
            "n": len(r), "errors": len(r) - len(ok),
            "letter_accuracy": round(sum(x["letter_correct"] for x in ok) / max(1, len(ok)), 3),
            "letter_accuracy_negative_root": round(sum(x["letter_correct"] for x in neg_rows) / max(1, len(neg_rows)), 3), "negative_root_n": len(neg_rows),
            "fabricated_year_rate": round(sum(x["fabricated_year"] for x in ok) / max(1, len(ok)), 3),
            "repeats_question_rate": round(sum(x["repeats_question"] for x in ok) / max(1, len(ok)), 3),
            "bad_length_rate": round(sum(x["too_short"] or x["too_long"] for x in ok) / max(1, len(ok)), 3),
            "latency_p50_s": round(statistics.median([x["latency_s"] for x in ok]), 1) if ok else None,
        }
    OUT.write_text(json.dumps({"sample_size": len(sample), "summary": summary, "rows": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
