import pytest

from app.pipeline.diagnose_active_ayt_pack_retrieval import _canonical_sha256
from app.pipeline.evaluate_active_ayt_latency_model_ablation import build
from app.pipeline.prepare_active_ayt_contextual_dense_ablation import build as prepare


def _inputs():
    checksum = "a" * 64
    chunks = [{"id": f"c{index}", "page": index + 1, "bbox": [0, 0, 10, 10],
               "text": "TBMM Ankara'da açıldı." if index == 0 else f"Tarih {index}",
               "section_title": "Milli Mücadele", "heading": "TBMM"} for index in range(24)]
    pack = {"schema": "ayt-history-exam-pack-v1", "sources": [{"id": "book.pdf", "source_checksum": checksum}],
            "questions": [{"id": "q", "question": "TBMM nerede açıldı?", "choices": ["Ankara", "Sivas", "Erzurum", "İzmir", "İstanbul"],
                           "evidence": [{"source_id": "book.pdf", "source_checksum": checksum, "page": 1, "bbox": [0, 0, 10, 10], "role": "primary"}]}]}
    corpus = {"schema": "multi-history-rag-v1", "corpus_checksum": "corpus", "books": [{"source_name": "book.pdf", "source_checksum": checksum, "index": {"context_chunks": chunks}}]}
    return pack, corpus


def _rankings(discovery):
    methods = ("bm25_structural", "qwen3_4b_raw", "qwen3_0_6b_raw", "bge_m3_raw")
    ids = [row["id"] for row in discovery["documents"]]
    return {"schema": "active-ayt-latency-model-ablation-rankings-v1", "input_sha256": _canonical_sha256(discovery),
            "corpus_checksum": discovery["corpus_checksum"], "document_manifest_sha256": discovery["document_manifest_sha256"],
            "document_count": len(ids), "query_count": 1, "latency_repetitions": 3,
            "rankings": {"q": {method: ids for method in methods}},
            "latencies_by_method_ms": {method: [1.0, 2.0, 3.0] for method in methods},
            "method_metadata": {method: {"ranker": method, "representation": "raw_quote_v1"} for method in methods},
            "answer_key_accessed": False, "worked_explanation_accessed": False, "runtime_enabled": False, "qlora_enabled": False}


def test_scores_all_models_with_repeated_latency_samples():
    pack, corpus = _inputs()
    discovery = prepare(pack, corpus)
    result = build(discovery, _rankings(discovery), pack, corpus)
    assert result["latency_repetitions"] == 3
    assert len(result["results"]) == 4
    assert result["results"][1]["recall_3_all_questions"] == 1.0


def test_rejects_missing_repeated_latency_samples():
    pack, corpus = _inputs()
    discovery = prepare(pack, corpus)
    rankings = _rankings(discovery)
    rankings["latencies_by_method_ms"]["bge_m3_raw"] = [1.0]
    with pytest.raises(ValueError, match="her tekrarın"):
        build(discovery, rankings, pack, corpus)
