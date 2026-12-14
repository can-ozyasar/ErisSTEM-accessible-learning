#!/usr/bin/env python3
"""Deneme Kitabı 1-5 (49 soru) için gürültü kanıtları ayıklayıp MEB RAG korpusundan eksik kavram kanıtlarını tamamlar.

- Orijinal packs/deneme-kitabi-01..05.json dosyalarına DOKUNMAZ (V5 önceden kayıtlı ses hash'leri bozulmaz).
- Çıktı: apps/api/app/data/evidence_curated_deneme_1_5.json (salt gerçek MEB ders kitabı pasajları).
"""
from __future__ import annotations

import json
import math
import os
import re
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "data/private/ayt-history-exam/packs"
CORPUS = ROOT / "data/private/ayt-history-exam/rag-corpus-v4.json"
AUDIT = ROOT / "reports/deneme_1_5_audit.json"
OUT = ROOT / "data/private/ayt-history-exam/curated-evidence-deneme-1-5.json"

STOP = set(
    "aşağıdakilerden hangisi hangileri kesin olarak söylenebilir değildir bulunmaktadır yapılmıştır olmuştur "
    "ile için gibi daha çok bir bu şu ve ya veya ancak fakat ise kadar sonra önce göre ilgili olan yer almaz "
    "yukarıda verilen bilgilere göre dönemi dönemindeki tarihi hakkında".split()
)


def tr_tokens(text: str) -> list[str]:
    low = text.replace("İ", "i").replace("I", "ı").casefold()
    return [w[:5] for w in re.findall(r"[a-zçğıöşüâîû0-9]{3,}", low) if w not in STOP]


def load_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("DEEPSEEK_API_KEY="):
            return line.split("=", 1)[1].strip()
    return os.environ.get("DEEPSEEK_API_KEY", "")


def build_bm25(passages: list[dict]):
    docs = [tr_tokens(f"{p.get('section_title','')} {p.get('heading','')} {p.get('text','')}") for p in passages]
    n_docs = len(docs)
    avgdl = sum(len(d) for d in docs) / max(1, n_docs)
    df: Counter[str] = Counter()
    tfs: list[Counter[str]] = []
    for d in docs:
        c = Counter(d)
        tfs.append(c)
        for tok in c:
            df[tok] += 1
    idf = {tok: math.log((n_docs - freq + 0.5) / (freq + 0.5) + 1.0) for tok, freq in df.items()}

    def search(query: str, *, exclude_quotes: set[str], top_k: int = 10) -> list[dict]:
        qtoks = tr_tokens(query)
        scored: list[tuple[float, int]] = []
        for idx, tf in enumerate(tfs):
            qtxt = passages[idx].get("text", "").strip()
            if len(qtxt) < 40 or qtxt in exclude_quotes:
                continue
            dl = sum(tf.values())
            score = 0.0
            for tok in qtoks:
                f = tf.get(tok, 0)
                if f:
                    score += idf.get(tok, 0.0) * (f * 2.2) / (f + 1.2 * (1 - 0.75 + 0.75 * dl / avgdl))
            if score > 0:
                # Prefer non-window concise textbook chunks slightly when tied
                if not passages[idx].get("is_summary"):
                    score *= 1.05
                scored.append((score, idx))
        scored.sort(reverse=True)
        out = []
        seen_pages: set[tuple[str, int, str]] = set()
        for _, idx in scored:
            p = passages[idx]
            sig = (p["source_id"], int(p["page"]), p["text"][:80])
            if sig in seen_pages:
                continue
            seen_pages.add(sig)
            out.append(p)
            if len(out) >= top_k:
                break
        return out

    return search


def select_supplements(key: str, q: dict, label: str, missing: list[str], candidates: list[dict]) -> list[dict]:
    if not candidates:
        return []
    letters = "ABCDE"
    payload = {
        "soru": q["question"],
        "secenekler": {letters[i]: c for i, c in enumerate(q["choices"])},
        "dogru_harf": label,
        "eksik_kavramlar": missing,
        "aday_meb_pasajlari": [
            {
                "aday_idx": i,
                "kaynak": f"{c['source_id']} s.{c['page']} ({c.get('section_title','')})",
                "metin": c["text"][:900],
            }
            for i, c in enumerate(candidates)
        ],
    }
    prompt = (
        "Bir AYT Tarih sorusu ve öğrencinin takıldığı noktaları açıklamak için MEB ders kitaplarından aday pasajlar seçildi. "
        "Yalnız 'eksik_kavramlar'ı ve doğru/yanlış şıkları açıklamak için GERÇEKTEN yardımcı olan en fazla 2 pasajın 'aday_idx' numarasını seç. "
        "İlgisiz pasajları KESİNLİKLE seçme; hiçbiri uygun değilse boş liste döndür. "
        'Yalnız JSON: {"selected_indices":[0, ...]}\n' + json.dumps(payload, ensure_ascii=False)
    )
    body = {
        "model": "deepseek-chat",
        "temperature": 0,
        "max_tokens": 120,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                chosen = json.loads(json.loads(resp.read())["choices"][0]["message"]["content"]).get("selected_indices", [])
            picked = []
            for idx in chosen[:2]:
                if isinstance(idx, int) and 0 <= idx < len(candidates):
                    c = candidates[idx]
                    picked.append({
                        "source_checksum": c["source_checksum"],
                        "page": int(c["page"]),
                        "bbox": [float(x) for x in c["bbox"]],
                        "source_id": c["source_id"],
                        "source_kind": "meb_textbook",
                        "quote": c["text"][:1950].strip(),
                        "role": "supplement",
                    })
            return picked
        except Exception:  # noqa: BLE001
            pass
    return []


def main() -> None:
    key = load_key()
    assert key, "DEEPSEEK_API_KEY bulunamadı"
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    search = build_bm25(corpus["passages"])
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    audit_by_id = {r["id"]: r for r in audit["results"]}

    questions: list[dict] = []
    for i in range(1, 6):
        p = PACKS / f"deneme-kitabi-0{i}.json"
        questions.extend(json.loads(p.read_text(encoding="utf-8"))["questions"])

    curated: dict[str, list[dict]] = {}
    todo: list[tuple[dict, str, list[str], list[dict], list[dict]]] = []

    for q in questions:
        qid = q["id"]
        ar = audit_by_id.get(qid, {})
        verdicts = {ev["idx"]: ev.get("verdict") for ev in ar.get("evidence_verdicts", [])}
        orig = list(q.get("evidence") or [])
        kept = [ev for idx, ev in enumerate(orig) if verdicts.get(idx) != "irrelevant"]
        dropped = len(orig) - len(kept)

        if ar.get("overall_evidence") == "sufficient" and dropped == 0:
            continue

        label = q.get("correct_label") or "ABCDE"[q.get("correct", 0)]
        missing = [str(x) for x in ar.get("missing_concepts", []) if x]
        existing_quotes = {e.get("quote", "").strip() for e in kept}
        query = " ".join([q["question"], *q["choices"], *missing])
        cands = search(query, exclude_quotes=existing_quotes, top_k=10)
        todo.append((q, label, missing, kept, cands))

    print(f"Güncellenecek soru sayısı: {len(todo)} / {len(questions)}", flush=True)

    def _work(item):
        q, label, missing, kept, cands = item
        added = select_supplements(key, q, label, missing, cands)
        merged = kept + added
        return q["id"], merged, len(q.get("evidence") or []), len(kept), len(added)

    with ThreadPoolExecutor(6) as pool:
        done = list(pool.map(_work, todo))

    added_total = 0
    dropped_total = 0
    for qid, merged, n_orig, n_kept, n_added in done:
        if merged:
            curated[qid] = merged
        dropped_total += n_orig - n_kept
        added_total += n_added

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "schema": "eristem-curated-evidence-v1",
                "scope": "deneme-kitabi-01..05",
                "questions_upgraded": len(curated),
                "irrelevant_chunks_removed": dropped_total,
                "meb_supplements_added": added_total,
                "evidence_by_question": curated,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Tamamlandı -> {OUT} | updated={len(curated)} | dropped={dropped_total} | added={added_total}")


if __name__ == "__main__":
    main()
