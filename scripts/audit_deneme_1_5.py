#!/usr/bin/env python3
"""Deneme Kitabı 1-5 (49 soru) için kapsamlı kalite denetimi:
1) Her bir MEB kanıt parçasını tek tek puanlar (relevant / partial / irrelevant)
2) Soruyu + çeldiricileri açıklamak için eksik kavramları tespit eder
3) Resmi cevap anahtarı ile soru mantığını çapraz kontrol eder (olası hatalı anahtarı bayraklar)
"""
from __future__ import annotations

import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "data/private/ayt-history-exam/packs"
OUT = ROOT / "reports/deneme_1_5_audit.json"


def load_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("DEEPSEEK_API_KEY="):
            return line.split("=", 1)[1].strip()
    return os.environ.get("DEEPSEEK_API_KEY", "")


def audit_question(key: str, pack_name: str, q: dict) -> dict:
    letters = "ABCDE"
    label = q.get("correct_label") or letters[q.get("correct", 0)]
    ev_list = [
        {"idx": i, "source_id": e.get("source_id"), "page": e.get("page"), "quote": e.get("quote", "")}
        for i, e in enumerate(q.get("evidence") or [])
    ]
    payload = {
        "soru": q["question"],
        "secenekler": {letters[i]: c for i, c in enumerate(q["choices"])},
        "kayitli_dogru_harf": label,
        "kanitlar": ev_list,
    }
    prompt = (
        "Sen bir AYT Tarih akademik denetmenisin. Bu soruyu ve ekli MEB kanıtlarını dikkatle incele:\n"
        "1) kanitlar içindeki HER BİR parça için karar ver: 'relevant' (soruyu/cevabı açıklamaya doğrudan yardım ediyor), "
        "'partial' (aynı ünite/konudan ama asıl kavram eksik) veya 'irrelevant' (bambaşka üniteden/alakasız gürültü).\n"
        "2) Öğretmenin bu soruyu ezber yapmadan anlatabilmesi için kanıtlarda EKSİK olan kritik bilgi/kavramları yaz.\n"
        "3) Tarih bilgine ve soru mantığına göre 'kayitli_dogru_harf' kesin doğru mu, yoksa başka bir şık daha doğru olabilir mi?\n"
        "Yalnız JSON döndür:\n"
        '{"evidence_verdicts":[{"idx":0,"verdict":"relevant|partial|irrelevant","note":"kısa"}],'
        '"overall_evidence":"sufficient|partial|missing_or_broken",'
        '"missing_concepts":["..."],'
        '"answer_key_check":"confirmed|suspect",'
        '"suggested_letter":"A|B|C|D|E",'
        '"answer_note":"kısa gerekçe"}\n'
        + json.dumps(payload, ensure_ascii=False)
    )
    body = {
        "model": "deepseek-chat",
        "temperature": 0,
        "max_tokens": 900,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    err = ""
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                out = json.loads(json.loads(resp.read())["choices"][0]["message"]["content"])
            return {
                "pack": pack_name,
                "id": q["id"],
                "correct_label": label,
                "question_preview": q["question"][:140].replace("\n", " "),
                "evidence_count": len(ev_list),
                **out,
            }
        except Exception as exc:  # noqa: BLE001
            err = f"{type(exc).__name__}: {exc}"
    return {"pack": pack_name, "id": q["id"], "error": err}


def main() -> None:
    key = load_key()
    assert key, "DEEPSEEK_API_KEY bulunamadı"
    jobs: list[tuple[str, dict]] = []
    for i in range(1, 6):
        p = PACKS / f"deneme-kitabi-0{i}.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        for q in data.get("questions", []):
            jobs.append((p.name, q))

    print(f"Denetleniyor: {len(jobs)} soru (Deneme 1-5)...", flush=True)
    with ThreadPoolExecutor(6) as pool:
        results = list(pool.map(lambda j: audit_question(key, j[0], j[1]), jobs))

    errors = [r for r in results if "error" in r]
    ok = [r for r in results if "error" not in r]
    irrel_chunks = sum(
        1 for r in ok for ev in r.get("evidence_verdicts", []) if ev.get("verdict") == "irrelevant"
    )
    suspect_keys = [r for r in ok if r.get("answer_key_check") == "suspect"]
    weak_overall = [r for r in ok if r.get("overall_evidence") != "sufficient"]

    summary = {
        "total": len(results),
        "errors": len(errors),
        "sufficient_evidence": sum(1 for r in ok if r.get("overall_evidence") == "sufficient"),
        "partial_evidence": sum(1 for r in ok if r.get("overall_evidence") == "partial"),
        "missing_or_broken_evidence": sum(1 for r in ok if r.get("overall_evidence") == "missing_or_broken"),
        "irrelevant_chunk_count": irrel_chunks,
        "suspect_answer_keys": len(suspect_keys),
    }
    OUT.write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if suspect_keys:
        print("\n=== ŞÜPHELİ CEVAP ANAHTARLARI ===")
        for r in suspect_keys:
            print(f"- {r['pack']} | {r['id']}: kayıtlı={r['correct_label']} öneri={r.get('suggested_letter')} | {r.get('answer_note')}")
    if weak_overall:
        print(f"\n=== YETERSİZ / BOZUK KANITLI SORULAR ({len(weak_overall)}) ===")
        for r in weak_overall[:15]:
            print(f"- {r['pack']} | {r['id']} [{r.get('overall_evidence')}] eksik={r.get('missing_concepts')}")


if __name__ == "__main__":
    main()
