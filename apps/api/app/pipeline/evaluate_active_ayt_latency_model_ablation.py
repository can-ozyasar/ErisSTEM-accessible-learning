"""Validate and score the active-pack latency/model retrieval ablation locally."""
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
)
from .evaluate_active_ayt_contextual_dense_ablation import _assert_false, _paired_comparison, _rows
from .prepare_active_ayt_contextual_dense_ablation import SCHEMA as INPUT_SCHEMA
from .prepare_active_ayt_contextual_dense_ablation import _document_manifest_sha256

SCHEMA = "active-ayt-latency-model-ablation-evaluation-v1"
RANKING_SCHEMA = "active-ayt-latency-model-ablation-rankings-v1"
METHODS = ("bm25_structural", "qwen3_4b_raw", "qwen3_0_6b_raw", "bge_m3_raw")
TOP_K = 24
EVALUATION_K = 3


def _latencies(payload: dict, method: str, question_count: int) -> list[float]:
    values = payload.get("latencies_by_method_ms", {}).get(method)
    repeats = payload.get("latency_repetitions")
    if not isinstance(repeats, int) or repeats < 1:
        raise ValueError("Gecikme tekrar sayısı pozitif tam sayı olmalı")
    if not isinstance(values, list) or len(values) != question_count * repeats:
        raise ValueError(f"{method} için her tekrarın sorgu gecikmesi gerekli")
    if any(not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0 for value in values):
        raise ValueError(f"{method} gecikmesi geçersiz")
    return [float(value) for value in values]


def build(discovery: dict, rankings: dict, pack: dict, corpus: dict, *, bbox_coverage: float = 0.8) -> dict:
    if discovery.get("schema") != INPUT_SCHEMA or rankings.get("schema") != RANKING_SCHEMA:
        raise ValueError("Aktif latency ablation sözleşmesi gerekli")
    if pack.get("schema") != PACK_SCHEMA or corpus.get("schema") != CORPUS_SCHEMA:
        raise ValueError("Etkin paket ve corpus gerekli")
    _assert_false(discovery)
    _assert_false(rankings)
    if rankings.get("input_sha256") != _canonical_sha256(discovery):
        raise ValueError("Sıralama doğru answer-free girdiye bağlı değil")
    if discovery.get("active_pack_sha256") != _canonical_sha256(pack):
        raise ValueError("Paket checksum'ı girdiye bağlı değil")
    if discovery.get("corpus_checksum") != corpus.get("corpus_checksum") or rankings.get("corpus_checksum") != corpus.get("corpus_checksum"):
        raise ValueError("Corpus checksum'ı eşleşmiyor")
    if discovery.get("document_manifest_sha256") != _document_manifest_sha256(discovery.get("documents", [])):
        raise ValueError("Belge manifesti bozuk")
    if rankings.get("document_manifest_sha256") != discovery["document_manifest_sha256"]:
        raise ValueError("GPU belge manifesti eşleşmiyor")

    rows_by_id = _rows(corpus)
    questions = pack.get("questions", [])
    question_ids = {question.get("id") for question in questions}
    if set(rows_by_id) != {row.get("id") for row in discovery.get("documents", [])}:
        raise ValueError("GPU ve yerel corpus farklı")
    if question_ids != {query.get("id") for query in discovery.get("queries", [])}:
        raise ValueError("GPU sorguları etkin paketle eşleşmiyor")
    if rankings.get("document_count") != len(rows_by_id) or rankings.get("query_count") != len(questions):
        raise ValueError("GPU sayımları eşleşmiyor")

    serialized = rankings.get("rankings")
    if not isinstance(serialized, dict) or set(serialized) != question_ids:
        raise ValueError("Sıralama soru kimlikleri eksiksiz olmalı")
    restored: dict[str, dict[str, list[dict]]] = {method: {} for method in METHODS}
    for question_id, row in serialized.items():
        if not isinstance(row, dict) or set(row) != set(METHODS):
            raise ValueError(f"{question_id} için sabit yöntemler gerekli")
        for method in METHODS:
            ids = row[method]
            if not isinstance(ids, list) or len(ids) != TOP_K or len(ids) != len(set(ids)):
                raise ValueError(f"{question_id}/{method} top-{TOP_K} geçersiz")
            if any(item not in rows_by_id for item in ids):
                raise ValueError(f"{question_id}/{method} corpus dışı aday içeriyor")
            restored[method][question_id] = [rows_by_id[item] for item in ids[:EVALUATION_K]]

    method_metadata = rankings.get("method_metadata")
    if not isinstance(method_metadata, dict) or set(method_metadata) != set(METHODS):
        raise ValueError("Her yöntem için model ve temsil metadatası gerekli")
    result_rows = []
    for method in METHODS:
        metadata = method_metadata[method]
        if not isinstance(metadata, dict) or not isinstance(metadata.get("ranker"), str):
            raise TypeError(f"{method} metadata geçersiz")
        result_rows.append(_evaluate_method(
            method, list(rows_by_id.values()), questions, restored[method], threshold=bbox_coverage,
            latency_ms=_latencies(rankings, method, len(questions)),
            representation=metadata.get("representation"), ranker=metadata["ranker"],
            model_id=metadata.get("model_id"), model_revision=metadata.get("model_revision"),
            retrieval_depth_reported=TOP_K, evaluation_depth=EVALUATION_K,
        ))
    return {
        "schema": SCHEMA,
        "active_pack_sha256": _canonical_sha256(pack), "corpus_checksum": corpus["corpus_checksum"],
        "document_manifest_sha256": discovery["document_manifest_sha256"],
        "input_sha256": _canonical_sha256(discovery), "question_count": len(questions),
        "document_count": len(rows_by_id), "bbox_coverage_threshold": bbox_coverage,
        "candidate_limit": EVALUATION_K, "latency_repetitions": rankings["latency_repetitions"],
        "method_metadata": method_metadata, "timing_breakdown_ms": rankings.get("timing_breakdown_ms"),
        "document_encoding_ms": rankings.get("document_encoding_ms"), "environment": rankings.get("environment"),
        "answer_key_accessed": False, "worked_explanation_accessed": False, "runtime_enabled": False,
        "results": result_rows,
        "paired_comparisons": [
            _paired_comparison("qwen3_4b_raw", "qwen3_0_6b_raw", questions, restored, threshold=bbox_coverage),
            _paired_comparison("qwen3_4b_raw", "bge_m3_raw", questions, restored, threshold=bbox_coverage),
            _paired_comparison("qwen3_4b_raw", "bm25_structural", questions, restored, threshold=bbox_coverage),
        ],
        "notice": "Offline answer-free model/latency ablation; not runtime acceptance or answer quality.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    for name in ("discovery", "rankings", "pack", "corpus", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    load = lambda path: json.loads(path.read_text(encoding="utf-8"))
    result = build(load(args.discovery), load(args.rankings), load(args.pack), load(args.corpus))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"questions": result["question_count"], "results": result["results"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
