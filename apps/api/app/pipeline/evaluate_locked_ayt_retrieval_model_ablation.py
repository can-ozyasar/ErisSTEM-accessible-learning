"""Validate a sealed, answer-free AYT retrieval model comparison.

This gate checks provenance and timing mechanics only.  It intentionally does
not report retrieval quality until the new candidates receive blind PDF-card
labels; scoring a new BGE candidate against the old Qwen-only label pool would
silently turn unjudged evidence into a model advantage or penalty.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

INPUT_SCHEMA = "ogm-ayt-discovery-calibration-v1"
RANKING_SCHEMA = "ayt-locked-retrieval-model-ablation-rankings-v1"
OUTPUT_SCHEMA = "ayt-locked-retrieval-model-ablation-validation-v1"
METHODS = ("bm25_raw", "qwen3_4b_raw", "bge_m3_raw")
MODEL_EXPECTATIONS = {
    "bm25_raw": {"ranker": "bm25_okapi", "representation": "raw_quote_v1", "model_id": None, "model_revision": None},
    "qwen3_4b_raw": {"ranker": "dense_exact_cosine", "representation": "raw_quote_v1", "model_id": "Qwen/Qwen3-Embedding-4B", "model_revision": "5cf2132abc99cad020ac570b19d031efec650f2b"},
    "bge_m3_raw": {"ranker": "dense_exact_cosine", "representation": "raw_quote_v1", "model_id": "BAAI/bge-m3", "model_revision": "5617a9f61b028005a4858fdac845db406aefb181"},
}
FORBIDDEN_FIELDS = {"answer", "answer_key", "answer_label", "correct_choice", "worked_explanation", "evidence", "pdf_path", "raw_pdf"}


def _canonical_sha256(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _percentile(values: list[float], ratio: float) -> float:
    ordered = sorted(values)
    return round(ordered[round((len(ordered) - 1) * ratio)], 3)


def _assert_answer_free(data: dict, label: str) -> None:
    if FORBIDDEN_FIELDS & set(data):
        raise ValueError(f"{label} yasaklı cevap veya PDF alanı taşıyor")
    for row_group in (data.get("queries", []), data.get("documents", [])):
        if any(not isinstance(row, dict) or FORBIDDEN_FIELDS & set(row) for row in row_group):
            raise ValueError(f"{label} satırında yasaklı cevap veya PDF alanı taşıyor")
    for key in ("answer_key_accessed", "worked_explanation_accessed", "runtime_enabled", "qlora_enabled"):
        if data.get(key) is not False:
            raise ValueError(f"{label}/{key} false olmalı")


def _latencies(rankings: dict, method: str, query_count: int) -> list[float]:
    repeats = rankings.get("latency_repetitions")
    values = rankings.get("latencies_by_method_ms", {}).get(method)
    if not isinstance(repeats, int) or repeats < 3:
        raise ValueError("En az üç gecikme tekrarı gerekli")
    if not isinstance(values, list) or len(values) != query_count * repeats:
        raise ValueError(f"{method} için her sorgu ve tekrarın gecikmesi gerekli")
    result = [float(value) for value in values]
    if any(not math.isfinite(value) or value < 0 for value in result):
        raise ValueError(f"{method} için geçersiz gecikme")
    return result


def build(calibration: dict[str, Any], rankings: dict[str, Any]) -> dict[str, Any]:
    if calibration.get("schema") != INPUT_SCHEMA or rankings.get("schema") != RANKING_SCHEMA:
        raise ValueError("Dondurulmuş AYT ablation sözleşmesi gerekli")
    _assert_answer_free(calibration, "Girdi")
    _assert_answer_free(rankings, "Çıktı")
    queries, documents = calibration.get("queries"), calibration.get("documents")
    if not isinstance(queries, list) or not isinstance(documents, list):
        raise TypeError("Sorgu ve atom listeleri gerekli")
    query_ids = {row.get("id") for row in queries}
    document_ids = {row.get("id") for row in documents}
    if len(query_ids) != 24 or len(document_ids) != 3011 or None in query_ids or None in document_ids:
        raise ValueError("Dondurulmuş 24 sorgu ve 3011 benzersiz atom gerekli")
    if rankings.get("input_sha256") != _canonical_sha256(calibration):
        raise ValueError("Sıralama doğru dondurulmuş girdiye bağlı değil")
    for key in ("source_checksum", "corpus_checksum"):
        if rankings.get(key) != calibration.get(key):
            raise ValueError(f"{key} calibration girdisiyle uyuşmuyor")
    if rankings.get("query_count") != len(query_ids) or rankings.get("document_count") != len(document_ids):
        raise ValueError("Sıralama sayımları dondurulmuş girdiyle uyuşmuyor")
    if rankings.get("top_k") != 24:
        raise ValueError("Kilitli karşılaştırma top-24 taşımalı")
    serialized = rankings.get("rankings")
    if not isinstance(serialized, dict) or set(serialized) != query_ids:
        raise ValueError("Sıralamalar kilitli sorgu kümesini eksiksiz kapsamalı")
    metadata = rankings.get("method_metadata")
    if not isinstance(metadata, dict) or set(metadata) != set(METHODS):
        raise ValueError("Yalnız sabit BM25, Qwen-4B ve BGE-M3 yöntemleri gerekli")
    for method in METHODS:
        for key, expected in MODEL_EXPECTATIONS[method].items():
            if metadata[method].get(key) != expected:
                raise ValueError(f"{method}/{key} sabit model sözleşmesiyle uyuşmuyor")
    for query_id, by_method in serialized.items():
        if not isinstance(by_method, dict) or set(by_method) != set(METHODS):
            raise ValueError(f"{query_id} için sabit yöntem kümesi gerekli")
        for method, ranked_ids in by_method.items():
            if not isinstance(ranked_ids, list) or len(ranked_ids) != 24 or len(set(ranked_ids)) != 24:
                raise ValueError(f"{query_id}/{method} tekil top-24 adayları taşımalı")
            if not set(ranked_ids) <= document_ids:
                raise ValueError(f"{query_id}/{method} corpus dışı aday taşıyor")
    timing = rankings.get("timing_breakdown_ms")
    if not isinstance(timing, dict) or set(timing) != set(METHODS):
        raise ValueError("Tüm yöntemler için gecikme bileşenleri gerekli")
    latency_summary = {}
    for method in METHODS:
        values = _latencies(rankings, method, len(query_ids))
        latency_summary[method] = {"p50_ms": _percentile(values, 0.5), "p95_ms": _percentile(values, 0.95), "sample_count": len(values)}
    return {"schema": OUTPUT_SCHEMA, "input_sha256": rankings["input_sha256"], "source_checksum": calibration["source_checksum"],
            "corpus_checksum": calibration["corpus_checksum"], "query_count": len(query_ids), "document_count": len(document_ids),
            "top_k": 24, "latency_repetitions": rankings["latency_repetitions"], "methods": list(METHODS),
            "method_metadata": metadata, "latency_summary_ms": latency_summary,
            "document_encoding_ms": rankings.get("document_encoding_ms"), "environment": rankings.get("environment"),
            "answer_key_accessed": False, "worked_explanation_accessed": False, "runtime_enabled": False, "qlora_enabled": False,
            "notice": "Mechanics and provenance validation only. Candidate quality must be judged in a new pooled blind PDF review before model selection."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--calibration", type=Path, required=True)
    parser.add_argument("--ranking", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    load = lambda path: json.loads(path.read_text(encoding="utf-8"))
    result = build(load(args.calibration), load(args.ranking))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"queries": result["query_count"], "latency_summary_ms": result["latency_summary_ms"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
