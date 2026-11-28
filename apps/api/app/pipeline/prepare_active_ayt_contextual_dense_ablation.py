"""Export an answer-free, checksum-bound dense retrieval ablation input.

The active pilot's evidence labels deliberately stay local.  Kaggle receives
only question-plus-choice retrieval queries and source-bound context text; it
returns document IDs which are evaluated locally against page/bbox labels.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .diagnose_active_ayt_pack_retrieval import (
    CORPUS_SCHEMA,
    PACK_SCHEMA,
    _canonical_sha256,
    _structural_search_text,
)

SCHEMA = "active-ayt-contextual-dense-ablation-input-v1"
INDEX_KIND = "context_chunks"
FORBIDDEN_FIELDS = {
    "answer", "answer_key", "answer_label", "correct_choice", "worked_explanation",
    "evidence", "pdf_path", "raw_pdf",
}


def _document_id(source_checksum: str, chunk_id: str) -> str:
    return f"{source_checksum}:{chunk_id}"


def _document_manifest_sha256(documents: list[dict]) -> str:
    return _canonical_sha256({
        "documents": [{key: row[key] for key in (
            "id", "source_checksum", "source_name", "page", "raw_search_text", "structural_search_text",
        )} for row in documents]
    })


def build(pack: dict, corpus: dict) -> dict:
    if pack.get("schema") != PACK_SCHEMA or not pack.get("questions"):
        raise ValueError("Aktif AYT deneme paketi gerekli")
    if corpus.get("schema") != CORPUS_SCHEMA or not corpus.get("books"):
        raise ValueError("Çok kaynaklı Tarih corpus'u gerekli")
    pack_sources = {row.get("id"): row.get("source_checksum") for row in pack.get("sources", [])}
    books = {book.get("source_name"): book for book in corpus["books"]}
    if not pack_sources or any(books.get(name, {}).get("source_checksum") != checksum
                               for name, checksum in pack_sources.items()):
        raise ValueError("Paket ve corpus kaynak checksum'ları eşleşmiyor")

    documents = []
    seen_exact_rows = set()
    duplicate_rows_removed = 0
    for book in sorted(corpus["books"], key=lambda item: item["source_name"]):
        for item in book.get("index", {}).get(INDEX_KIND, []):
            if not isinstance(item.get("id"), str) or not isinstance(item.get("text"), str):
                continue
            if not isinstance(item.get("bbox"), list) or not isinstance(item.get("page"), int):
                continue
            exact_row_key = _canonical_sha256({
                "source_checksum": book["source_checksum"], "page": item["page"],
                "bbox": item["bbox"], "text": item["text"],
            })
            if exact_row_key in seen_exact_rows:
                duplicate_rows_removed += 1
                continue
            seen_exact_rows.add(exact_row_key)
            documents.append({
                "id": _document_id(book["source_checksum"], item["id"]),
                "source_checksum": book["source_checksum"],
                "source_name": book["source_name"],
                "page": item["page"],
                "raw_search_text": item["text"],
                "structural_search_text": _structural_search_text(item),
            })
    documents.sort(key=lambda row: row["id"])
    if not documents or len({row["id"] for row in documents}) != len(documents):
        raise ValueError("Benzersiz ve kaynak bağlı bağlam parçaları gerekli")

    queries = []
    for question in sorted(pack["questions"], key=lambda item: item["id"]):
        if not isinstance(question.get("question"), str) or len(question.get("choices", [])) != 5:
            raise ValueError("Her soru kökü ve beş şıkkı taşımalı")
        if any(not isinstance(choice, str) for choice in question["choices"]):
            raise ValueError("Soru şıkları metin olmalı")
        queries.append({
            "id": question["id"],
            "query": " ".join([question["question"], *question["choices"]]),
        })
    if len({row["id"] for row in queries}) != len(queries):
        raise ValueError("Soru kimlikleri benzersiz olmalı")

    result = {
        "schema": SCHEMA,
        "corpus_checksum": corpus["corpus_checksum"],
        "active_pack_sha256": _canonical_sha256(pack),
        "source_checksums": {key: value for key, value in sorted(pack_sources.items())},
        "index_kind": INDEX_KIND,
        "query_policy": "question_plus_five_choices_answer_free_v1",
        "representations": ["raw_search_text", "structural_search_text"],
        "document_count": len(documents),
        "exact_duplicate_rows_removed": duplicate_rows_removed,
        "document_deduplication": "exact_source_checksum_page_bbox_text_v1",
        "query_count": len(queries),
        "documents": documents,
        "queries": queries,
        "document_manifest_sha256": _document_manifest_sha256(documents),
        "answer_key_accessed": False,
        "worked_explanation_accessed": False,
        "runtime_enabled": False,
        "qlora_enabled": False,
        "notice": (
            "Private answer-free retrieval input. Primary evidence labels, page bounding boxes, "
            "answers and explanations remain local and are never sent to the GPU run."
        ),
    }
    if FORBIDDEN_FIELDS & set(result):
        raise AssertionError("Yasak alan dışa aktarım sonucuna sızdı")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    load = lambda path: json.loads(path.read_text(encoding="utf-8"))
    result = build(load(args.pack), load(args.corpus))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"documents": result["document_count"], "queries": result["query_count"]}))


if __name__ == "__main__":
    main()
