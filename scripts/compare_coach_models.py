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
API_ROOT = ROOT / "apps/api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))
from app.tutor_prompting import build_tutor_messages_v3  # noqa: E402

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


def build_prompt(q: dict, label: str, *, plain_text: bool = False) -> str:
    letters = "ABCDE"
    evidence = "\n".join(e.get("quote", "") for e in q["evidence"])
    payload = {
        "soru": q["question"], "soru_yonu": "OLUMSUZ (doğru şık ifadenin YANLIŞ / kapsam dışı olanıdır)" if NEG.search(q["question"][-220:]) else "OLUMLU",
        "secenekler": [{"harf": letters[i], "metin": c} for i, c in enumerate(q["choices"])],
        "dogru_harf": label, "meb_kanitlari": evidence, "ogrenci_mesaji": "bilmiyorum, bu soruyu açıklar mısın?",
    }
    fmt = "Yalnız düz Türkçe paragraf yaz; JSON, başlık veya madde işareti yazma." if plain_text else 'Yalnız JSON: {"aciklama":"..."}.'
    return ("Sen deneyimli bir Türk tarih öğretmenisin. Öğrenci takıldı. Doğru şıkkın neden doğru olduğunu yalnız meb_kanitlari ve sorudaki "
            "bilgilerle, karşındaki öğrenciye konuşur gibi 4-6 sade cümleyle anlat; kanıtta ve soruda geçmeyen yıl/isim/olay ekleme. "
            f"Cevabı 'Doğru şık X' diye açıkça belirt. {fmt}\n" + json.dumps(payload, ensure_ascii=False))


def call_model(kind: str, messages: list[dict[str, str]], *, override_url: str = "") -> tuple[str, float]:
    start = time.monotonic()
    if kind == "deepseek":
        url, key, model = "https://api.deepseek.com/chat/completions", env("DEEPSEEK_API_KEY"), "deepseek-chat"
    else:
        url, key, model = override_url or env("LOCAL_TUTOR_LLM_URL"), "", env("LOCAL_TUTOR_LLM_MODEL") or "eristem-history-coach"
    body = {"model": model, "temperature": 0.2, "max_tokens": 360, "messages": messages, "chat_template_kwargs": {"enable_thinking": False}}
    if kind == "deepseek":
        body.pop("chat_template_kwargs", None)
        body["response_format"] = {"type": "json_object"}
    headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {key}"} if key else {})}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        content = str(json.loads(r.read())["choices"][0]["message"]["content"]).strip()
    m = re.search(r"\{.*\}", content, re.DOTALL)
    if m:
        try:
            content = json.loads(m.group(0))["aciklama"]
        except (ValueError, KeyError, TypeError):
            pass
    return str(content).strip(), time.monotonic() - start


def stated_letter(text: str) -> str | None:
    m = (
        re.search(r"(?i:doğru\s+(?:şık|şıkkı|cevap|yanıt)[^A-E]{0,14}|cevap[^A-E]{0,8})\b([A-E])\b", text)
        or re.search(r"\b([A-E])(?:'[a-zçğıöşü]+)?\s+(?i:(?:şıkkı|seçeneği)\s+doğru)", text)
        or re.search(r"\b([A-E])\s+(?i:doğru\s+(?:şıktır|seçenektir|cevaptır|yanıttır))", text)
    )
    return m.group(1) if m else None


def evaluate(kind: str, q: dict, label: str, *, use_v3_prompt: bool = False, override_url: str = "") -> dict:
    row = {"id": q["id"], "model": kind}
    try:
        if use_v3_prompt and kind != "deepseek":
            messages = build_tutor_messages_v3(
                question_text=q["question"],
                choices=q["choices"],
                evidence=q["evidence"],
                response_mode="direct_explanation",
                correct_letter=label,
                learner_message="bilmiyorum, bu soruyu açıklar mısın?",
            )
        else:
            messages = [{"role": "user", "content": build_prompt(q, label, plain_text=(kind != "deepseek"))}]
        text, latency = call_model(kind, messages, override_url=override_url)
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
    parser.add_argument("--ids-from", type=Path, help="Birebir eslesen soru ID listesini onceki rapordan al")
    parser.add_argument("--v3-prompt", action="store_true", help="Yerel model icin build_tutor_messages_v3 kullan")
    parser.add_argument("--url", default="", help="Yerel LLM endpoint URL gecersiz kilma")
    parser.add_argument("--output", type=Path, help="Cikti JSON yolu")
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
        sample = [q for q in items[:args.n]]
        neg = [q for q in items[args.n:] if NEG.search(q["question"][-220:])][:max(6, args.n // 5)]
        sample += neg
    if args.ids_from and args.ids_from.exists():
        wanted = [r["id"] for r in json.loads(args.ids_from.read_text(encoding="utf-8")).get("rows", [])]
        by_id = {q["id"]: q for q in sample}
        sample = [by_id[qid] for qid in wanted if qid in by_id]
    jobs = [(kind, q) for q in sample for kind in models]
    workers = 4 if "deepseek" in models else 1
    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(
            lambda j: evaluate(
                j[0],
                j[1],
                j[1].get("correct_label") or "ABCDE"[j[1].get("correct", 0)],
                use_v3_prompt=args.v3_prompt,
                override_url=args.url,
            ),
            jobs,
        ))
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
    out_path = args.output or OUT
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({"sample_size": len(sample), "summary": summary, "rows": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
