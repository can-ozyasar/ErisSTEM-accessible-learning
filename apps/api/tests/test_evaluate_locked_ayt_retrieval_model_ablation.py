import pytest

from app.pipeline.evaluate_locked_ayt_retrieval_model_ablation import _canonical_sha256, build


def _inputs():
    queries = [{"id": f"q-{index}", "query": "soru"} for index in range(24)]
    documents = [{"id": f"a-{index}", "search_text": "kanıt"} for index in range(3011)]
    calibration = {"schema": "ogm-ayt-discovery-calibration-v1", "source_checksum": "a" * 64,
                   "corpus_checksum": "b" * 64, "queries": queries, "documents": documents,
                   "answer_key_accessed": False, "worked_explanation_accessed": False,
                   "runtime_enabled": False, "qlora_enabled": False}
    ids = [row["id"] for row in documents[:24]]
    methods = ("bm25_raw", "qwen3_4b_raw", "bge_m3_raw")
    metadata = {
        "bm25_raw": {"ranker": "bm25_okapi", "representation": "raw_quote_v1", "model_id": None, "model_revision": None},
        "qwen3_4b_raw": {"ranker": "dense_exact_cosine", "representation": "raw_quote_v1", "model_id": "Qwen/Qwen3-Embedding-4B", "model_revision": "5cf2132abc99cad020ac570b19d031efec650f2b"},
        "bge_m3_raw": {"ranker": "dense_exact_cosine", "representation": "raw_quote_v1", "model_id": "BAAI/bge-m3", "model_revision": "5617a9f61b028005a4858fdac845db406aefb181"},
    }
    rankings = {"schema": "ayt-locked-retrieval-model-ablation-rankings-v1", "input_sha256": _canonical_sha256(calibration),
                "source_checksum": "a" * 64, "corpus_checksum": "b" * 64, "query_count": 24, "document_count": 3011,
                "top_k": 24, "latency_repetitions": 3,
                "rankings": {query["id"]: {method: ids for method in methods} for query in queries},
                "latencies_by_method_ms": {method: [1.0] * 72 for method in methods},
                "timing_breakdown_ms": {method: {} for method in methods}, "method_metadata": metadata,
                "answer_key_accessed": False, "worked_explanation_accessed": False,
                "runtime_enabled": False, "qlora_enabled": False}
    return calibration, rankings


def test_validates_pinned_answer_free_locked_comparison():
    result = build(*_inputs())
    assert result["methods"] == ["bm25_raw", "qwen3_4b_raw", "bge_m3_raw"]
    assert result["latency_summary_ms"]["bge_m3_raw"]["sample_count"] == 72


def test_rejects_model_revision_drift():
    calibration, rankings = _inputs()
    rankings["method_metadata"]["qwen3_4b_raw"]["model_revision"] = "main"
    with pytest.raises(ValueError, match="model_revision"):
        build(calibration, rankings)


def test_rejects_answer_field_and_incomplete_samples():
    calibration, rankings = _inputs()
    calibration["answer"] = "A"
    with pytest.raises(ValueError, match="yasaklı"):
        build(calibration, rankings)
    calibration, rankings = _inputs()
    rankings["latencies_by_method_ms"]["bge_m3_raw"] = [1.0]
    with pytest.raises(ValueError, match="her sorgu"):
        build(calibration, rankings)
