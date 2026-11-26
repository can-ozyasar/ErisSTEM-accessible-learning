"""Stage Tarih-1 questions from OGM's released AYT question compilations.

The released EA and SÖZ books have a different layout from the 15-deneme PDF.
This extractor identifies printed Tarih-1 pages from their own page furniture,
keeps source coordinates and exam year, and never reads or infers an answer
key.  It produces private staging data, not a student exam pack.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import pymupdf

from ..question_bank_extract import QUESTION_START, extract_page
from ..question_scope import visual_dependency_reasons

YEAR = re.compile(r"\b(201[89]|202[0-6])-AYT\b", re.IGNORECASE)


def _fold(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold().replace("ı", "i"))
    return "".join(char for char in value if not unicodedata.combining(char))


def _history_question_page(page: pymupdf.Page) -> bool:
    """Recognise a printed Tarih-1 question page, excluding contents pages."""
    lines = [line.strip() for line in page.get_text("text").splitlines() if line.strip()]
    text = _fold(" ".join(lines))
    return (
        "tarih-1" in text
        and "yks cikmis sorular" in text
        and "cevap anahtari" not in text
        and any(QUESTION_START.match(line) for line in lines)
    )


def _question_text(question: dict) -> str:
    parts = [part.get("text", "") for part in question.get("parts", [])]
    parts.extend(choice.get("text", "") for choice in question.get("choices", []))
    return " ".join(parts)


def build(source: Path, *, source_kind: str) -> dict:
    raw = source.read_bytes()
    checksum = hashlib.sha256(raw).hexdigest()
    rows: list[dict] = []
    review_queue: list[dict] = []
    history_pages: list[int] = []
    with pymupdf.open(stream=raw, filetype="pdf") as pdf:
        for page_number, page in enumerate(pdf, 1):
            if not _history_question_page(page):
                continue
            history_pages.append(page_number)
            for item in extract_page(page, page_number, checksum):
                question = item["question"]
                question_text = _question_text(question)
                years = sorted(set(YEAR.findall(question_text)))
                visual_reasons = visual_dependency_reasons(question, item["issues"])
                payload = {
                    "candidate_id": (
                        f"ogm-released-ayt:{checksum[:12]}:p{page_number}:"
                        f"c{question['source']['bbox'][0]:.0f}:q{question['number']}"
                    ),
                    "source_kind": source_kind,
                    "source_checksum": checksum,
                    "source_name": source.name,
                    "page": page_number,
                    "printed_section": "Tarih-1",
                    "exam_year": int(years[0]) if len(years) == 1 else None,
                    "question": question,
                    "issues": item["issues"],
                    "scope_reasons": visual_reasons,
                    "transcription_status": "private_pdf_review_required",
                    "answer_key_accessed": False,
                    "worked_explanation_accessed": False,
                }
                if item["issues"] or visual_reasons or len(years) != 1:
                    review_queue.append(payload)
                else:
                    rows.append(payload)
    return {
        "schema": "ogm-released-ayt-history-candidates-v1",
        "source_name": source.name,
        "source_kind": source_kind,
        "source_checksum": checksum,
        "history_pages": history_pages,
        "rows": rows,
        "candidate_count": len(rows),
        "review_queue": review_queue,
        "review_count": len(review_queue),
        "answer_key_accessed": False,
        "worked_explanation_accessed": False,
        "runtime_enabled": False,
        "notice": (
            "Question staging only. A checksum-bound answer key and final pack "
            "assembly are required before student scoring is enabled."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--source-kind", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build(args.source, source_kind=args.source_kind)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "candidate_count": result["candidate_count"],
        "review_count": result["review_count"],
        "history_pages": result["history_pages"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
