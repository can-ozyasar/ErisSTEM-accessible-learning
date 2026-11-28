"""Score an answer-free active-pack dense ablation locally.

The GPU ranking contains document IDs only.  This module rebinds them to the
local checksum-bound corpus and evaluates the same source/page/bbox proxy used
by the BM25 diagnostic.  It is an offline research evaluator, never runtime.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from .diagnose_active_ayt_pack_retrieval import (
    CORPUS_SCHEMA,
    PACK_SCHEMA,
    _canonical_sha256,
    _evaluate_method,
    _same_evidence_box,
)
from .prepare_active_ayt_contextual_dense_ablation import (
    INDEX_KIND,
    _document_id,
    _document_manifest_sha256,
)
from .prepare_active_ayt_contextual_dense_ablation import SCHEMA as INPUT_SCHEMA

SCHEMA = "active-ayt-contextual-dense-ablation-evaluation-v1"
RANKING_SCHEMA = "active-ayt-contextual-dense-ablation-rankings-v1"
METHODS = ("bm25_raw", "bm25_structural", "qwen_dense_raw", "qwen_dense_structural")
TOP_K = 24
EVALUATION_K = 3
SAFETY_FLAGS = ("answer_key_accessed", "worked_explanation_accessed", "runtime_enabled", "qlora_enabled")


def _assert_false(payload: dict) -> None:
    for key in SAFETY_FLAGS:
        if payload.get(key) is not False:
            raise ValueError(f"{key} false olmalı")


def _rows(corpus: dict) -> dict[str, dict]:
    rows = {}
    seen_exact_rows = set()
    for book in corpus["books"]:
        for item in book.get("index", {}).get(INDEX_KIND, []):
            if not isinstance(item.get("id"), str) or not isinstance(item.get("text"), str):
                continue
            exact_row_key = _canonical_sha256({
                "source_checksum": book["source_checksum"], "page": item["page"],
                "bbox": item["bbox"], "text": item["text"],
            })
            if exact_row_key in seen_exact_rows:
                continue
            seen_exact_rows.add(exact_row_key)
            row_id = _document_id(book["source_checksum"], item["id"])
            if row_id in rows:
                raise ValueError("Corpus bağlam parçası kimliği çakışıyor")
            rows[row_id] = {**item, "source_name": book["source_name"], "bboxes": [item["bbox"]]}
    if not rows:
        raise ValueError("Bağlam parçası corpus'u boş")
    return rows


def _latencies(payload: dict, method: str, question_count: int) -> list[float]:
    values = payload.get("latencies_by_method_ms", {}).get(method)
    if not isinstance(values, list) or len(values) != question_count:
        raise ValueError(f"{method} için her sorguya ait gecikme gerekli")
    if any(not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0 for value in values):
        raise ValueError(f"{method} gecikmesi geçersiz")
    return [float(value) for value in values]


def _top3_hit(question: dict, ranking: list[dict], *, threshold: float) -> bool:
    primary = [item for item in question["evidence"] if item.get("role") == "primary"]
    return any(_same_evidence_box(candidate, evidence, threshold=threshold)
               for candidate in ranking[:EVALUATION_K] for evidence in primary)


def _paired_comparison(left: str, right: str, questions: list[dict], rankings: dict,
                       *, threshold: float) -> dict:
    wins = losses = ties = 0
    for question in questions:
        left_hit = _top3_hit(question, rankings[left][question["id"]], threshold=threshold)
        right_hit = _top3_hit(question, rankings[right][question["id"]], threshold=threshold)
        if left_hit and not right_hit:
            wins += 1
        elif right_hit and not left_hit:
            losses += 1
        else:
            ties += 1
    count = len(questions)
    return {
        "left": left,
        "right": right,
        "evaluation_k": EVALUATION_K,
        "left_only_hits": wins,
        "right_only_hits": losses,
        "ties": ties,
        "recall_at_3_delta_left_minus_right": round((wins - losses) / count, 4) if count else 0.0,
    }


def build(discovery: dict, rankings: dict, pack: dict, corpus: dict, *, bbox_coverage: float = 0.8) -> dict:
    if discovery.get("schema") != INPUT_SCHEMA:
        raise ValueError("Aktif contextual dense girdi şeması gerekli")
    if rankings.get("schema") != RANKING_SCHEMA:
        raise ValueError("Aktif contextual dense sıralama şeması gerekli")
    if pack.get("schema") != PACK_SCHEMA or corpus.get("schema") != CORPUS_SCHEMA:
        raise ValueError("Etkin paket ve corpus gerekli")
    if not 0 < bbox_coverage <= 1:
        raise ValueError("BBox eşiği 0-1 arasında olmalı")
    _assert_false(discovery)
    _assert_false(rankings)
    if rankings.get("input_sha256") != _canonical_sha256(discovery):
        raise ValueError("Sıralama doğru ablation girdisine bağlı değil")
    if discovery.get("active_pack_sha256") != _canonical_sha256(pack):
        raise ValueError("Deneme paketi checksum'ı girdiyle eşleşmiyor")
    if discovery.get("corpus_checksum") != corpus.get("corpus_checksum") or rankings.get("corpus_checksum") != corpus.get("corpus_checksum"):
        raise ValueError("Corpus checksum'ı eşleşmiyor")
    if discovery.get("document_manifest_sha256") != _document_manifest_sha256(discovery.get("documents", [])):
        raise ValueError("Ablation belge manifesti bozulmuş")

    rows_by_id = _rows(corpus)
    if set(rows_by_id) != {row.get("id") for row in discovery.get("documents", [])}:
        raise ValueError("Yerel corpus ve GPU belgesi aynı değil")
    questions = pack.get("questions", [])
    question_ids = {question.get("id") for question in questions}
    if question_ids != {query.get("id") for query in discovery.get("queries", [])}:
        raise ValueError("GPU sorguları etkin paketle eşleşmiyor")
    if rankings.get("document_manifest_sha256") != discovery["document_manifest_sha256"]:
        raise ValueError("Sıralama belge manifestiyle eşleşmiyor")
    if rankings.get("query_count") != len(questions) or rankings.get("document_count") != len(rows_by_id):
        raise ValueError("Sıralama sayımları girdiyle eşleşmiyor")

    serialized = rankings.get("rankings")
    if not isinstance(serialized, dict) or set(serialized) != question_ids:
        raise ValueError("Sıralama soru kimlikleri etkin paketle tam eşleşmeli")
    restored: dict[str, dict[str, list[dict]]] = {method: {} for method in METHODS}
    for question_id, ranking in serialized.items():
        if not isinstance(ranking, dict) or set(ranking) != set(METHODS):
            raise ValueError(f"{question_id} için dört sabit yöntem gerekli")
        for method in METHODS:
            ids = ranking[method]
            if not isinstance(ids, list) or len(ids) != TOP_K or len(ids) != len(set(ids)):
                raise ValueError(f"{question_id} {method} top-{TOP_K} sıralaması geçersiz")
            if any(item_id not in rows_by_id for item_id in ids):
                raise ValueError(f"{question_id} {method} corpus dışı aday içeriyor")
            restored[method][question_id] = [rows_by_id[item_id] for item_id in ids[:EVALUATION_K]]

    results = []
    for method in METHODS:
        latency = _latencies(rankings, method, len(questions))
        representation = "structural_context_v1" if method.endswith("structural") else "raw_quote_v1"
        ranker = "qwen_dense_4b" if method.startswith("qwen") else "bm25_okapi"
        results.append(_evaluate_method(
            method, list(rows_by_id.values()), questions, restored[method],
            threshold=bbox_coverage, latency_ms=latency,
            representation=representation,
            ranker=ranker,
            retrieval_depth_reported=TOP_K,
            evaluation_depth=EVALUATION_K,
        ))
    return {
        "schema": SCHEMA,
        "active_pack_sha256": _canonical_sha256(pack),
        "corpus_checksum": corpus["corpus_checksum"],
        "document_manifest_sha256": discovery["document_manifest_sha256"],
        "input_sha256": _canonical_sha256(discovery),
        "question_count": len(questions),
        "document_count": len(rows_by_id),
        "bbox_coverage_threshold": bbox_coverage,
        "candidate_limit": EVALUATION_K,
        "gpu_run": {
            key: rankings.get(key) for key in (
                "embedding_model", "embedding_model_revision", "query_instruction",
                "max_length", "batch_size", "gpu", "torch_version", "transformers_version",
            )
        },
        "answer_key_accessed": False,
        "worked_explanation_accessed": False,
        "runtime_enabled": False,
        "results": results,
        "paired_comparisons": [
            _paired_comparison("bm25_structural", "bm25_raw", questions, restored, threshold=bbox_coverage),
            _paired_comparison("qwen_dense_structural", "qwen_dense_raw", questions, restored, threshold=bbox_coverage),
            _paired_comparison("qwen_dense_structural", "bm25_structural", questions, restored, threshold=bbox_coverage),
        ],
        "notice": (
            "Offline source/page/bbox localization diagnostic only. The four methods share one "
            "answer-free input, document IDs, queries, top-24 export and top-3 evaluation budget. "
            "Metrics are not human relevance, historical correctness or runtime acceptance."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--discovery", type=Path, required=True)
    parser.add_argument("--rankings", type=Path, required=True)
    parser.add_argument("--pack", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    load = lambda path: json.loads(path.read_text(encoding="utf-8"))
    result = build(load(args.discovery), load(args.rankings), load(args.pack), load(args.corpus))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"questions": result["question_count"], "results": result["results"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
