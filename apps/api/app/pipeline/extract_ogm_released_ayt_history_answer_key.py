"""Extract the printed Tarih-1 answer key from an OGM released AYT PDF."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import pymupdf

from ..question_bank_extract import _all_page_lines

ANSWER = re.compile(r"^(\d{1,3})\.\s*([A-E])$")
SECTION = re.compile(r"^(?:TAR[İI]H-[12]|COĞRAFYA-[12]|FELSEFE|MANTIK|PSİKOLOJİ|SOSYOLOJİ)$")


def _fold(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold().replace("ı", "i"))
    return "".join(char for char in value if not unicodedata.combining(char))


def extract(source: Path) -> tuple[int, dict[int, str]]:
    """Return the only printed Tarih-1 answer-key block in ``source``."""
    with pymupdf.open(source) as pdf:
        matches = []
        for page_number, page in enumerate(pdf, 1):
            lines = _all_page_lines(page)
            if "cevap anahtari" not in _fold(" ".join(line.text for line in lines)):
                continue
            headings = [line for line in lines if _fold(line.text.strip()) == "tarih-1"]
            for heading in headings:
                end = min((line.bbox[1] for line in lines
                           if line.bbox[1] > heading.bbox[1] + 5
                           and SECTION.fullmatch(line.text.strip())), default=float("inf"))
                records = {}
                for line in lines:
                    if not heading.bbox[1] < line.bbox[1] < end:
                        continue
                    parsed = ANSWER.fullmatch(line.text.strip())
                    if parsed:
                        number, choice = parsed.groups()
                        records[int(number)] = choice
                if records:
                    matches.append((page_number, records))
    if len(matches) != 1:
        raise ValueError("Tek bir Tarih-1 cevap anahtarı bölümü bulunamadı")
    page, records = matches[0]
    if sorted(records) != list(range(1, len(records) + 1)):
        raise ValueError("Tarih-1 cevap anahtarı ardışık değil")
    return page, records


def build(source: Path, candidate_path: Path) -> dict:
    raw = source.read_bytes()
    checksum = hashlib.sha256(raw).hexdigest()
    candidates = json.loads(candidate_path.read_text(encoding="utf-8"))
    if candidates.get("source_checksum") != checksum:
        raise ValueError("Aday paketi ve cevap anahtarı PDF checksum'ı uyuşmuyor")
    page, answers = extract(source)
    by_number: dict[int, list[dict]] = {}
    for group in ("rows", "review_queue"):
        for item in candidates.get(group, []):
            number = item.get("question", {}).get("number")
            if isinstance(number, int):
                by_number.setdefault(number, []).append(item)
    records = []
    unmatched = []
    for number, answer in answers.items():
        matches = by_number.get(number, [])
        # A malformed text-layer fragment can imitate a question number.  A
        # real released question always carries exactly one printed exam year;
        # keep an ambiguous fragment out of the answer-key binding.
        eligible = [item for item in matches if isinstance(item.get("exam_year"), int)]
        if len(eligible) != 1:
            unmatched.append({"question_number": number,
                              "candidate_ids": [item["candidate_id"] for item in matches]})
            continue
        records.append({"candidate_id": eligible[0]["candidate_id"],
                        "question_number": number, "correct_choice": answer})
    return {
        "schema": "ogm-released-ayt-history-answer-key-v1",
        "source_name": source.name,
        "source_checksum": checksum,
        "answer_key_page": page,
        "records": records,
        "record_count": len(records),
        "unmatched_answer_records": unmatched,
        "runtime_enabled": False,
        "notice": "Printed PDF answer key only; final student-pack assembly remains separate.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build(args.source, args.candidate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"answer_key_page": result["answer_key_page"],
                      "record_count": result["record_count"],
                      "unmatched": len(result["unmatched_answer_records"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
