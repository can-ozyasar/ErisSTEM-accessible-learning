import pytest

from app.pipeline.diagnose_active_ayt_pack_retrieval import _canonical_sha256
from app.pipeline.evaluate_active_ayt_contextual_dense_ablation import build as evaluate
from app.pipeline.prepare_active_ayt_contextual_dense_ablation import build as prepare


def _inputs():
    source_checksum = "a" * 64
    context_rows = []
    for index in range(24):
        context_rows.append({
            "id": f"chunk-{index}", "page": index + 1,
            "bbox": [0.0, 0.0, 100.0, 100.0],
            "text": "TBMM Ankara'da açıldı." if index == 0 else f"Tarih bağlam parçası {index}",
            "section_title": "Millî Mücadele", "heading": "TBMM",
        })
    pack = {
        "schema": "ayt-history-exam-pack-v1",
        "sources": [{"id": "meb.pdf", "source_checksum": source_checksum}],
        "questions": [{
            "id": "q1", "question": "TBMM nerede açıldı?", "choices": ["Ankara", "Sivas", "Erzurum", "İzmir", "İstanbul"],
            "evidence": [{"source_id": "meb.pdf", "source_checksum": source_checksum,
                          "page": 1, "bbox": [0.0, 0.0, 100.0, 100.0], "role": "primary"}],
        }],
    }
    corpus = {
        "schema": "multi-history-rag-v1", "corpus_checksum": "corpus-v1",
        "books": [{"source_name": "meb.pdf", "source_checksum": source_checksum,
                   "index": {"context_chunks": context_rows}}],
    }
    return pack, corpus


def _rankings(discovery):
    ids = [row["id"] for row in discovery["documents"]]
    methods = ("bm25_raw", "bm25_structural", "qwen_dense_raw", "qwen_dense_structural")
    return {
        "schema": "active-ayt-contextual-dense-ablation-rankings-v1",
        "input_sha256": _canonical_sha256(discovery),
        "corpus_checksum": discovery["corpus_checksum"],
        "document_manifest_sha256": discovery["document_manifest_sha256"],
        "embedding_model": "Qwen/Qwen3-Embedding-4B", "embedding_model_revision": "a" * 40,
        "query_instruction": "retrieve", "max_length": 2048, "batch_size": 2,
        "document_count": len(ids), "query_count": 1,
        "rankings": {"q1": {method: ids for method in methods}},
        "latencies_by_method_ms": {method: [1.0] for method in methods},
        "answer_key_accessed": False, "worked_explanation_accessed": False,
        "runtime_enabled": False, "qlora_enabled": False,
    }


def test_prepared_gpu_input_excludes_answer_and_local_evidence_labels():
    pack, corpus = _inputs()

    result = prepare(pack, corpus)

    assert result["document_count"] == 24
    assert result["query_count"] == 1
    assert result["answer_key_accessed"] is False
    assert "evidence" not in str(result["documents"])
    assert result["documents"][0]["structural_search_text"].startswith("Bölüm:")


def test_local_evaluator_binds_id_only_rankings_to_active_pack_and_uses_top_three():
    pack, corpus = _inputs()
    discovery = prepare(pack, corpus)
    rankings = _rankings(discovery)

    result = evaluate(discovery, rankings, pack, corpus)

    dense = next(row for row in result["results"] if row["method"] == "qwen_dense_structural")
    assert dense["candidate_count"] == 24
    assert dense["recall_3_all_questions"] == 1.0
    assert result["paired_comparisons"][2]["left"] == "qwen_dense_structural"
    assert result["runtime_enabled"] is False


def test_evaluator_rejects_rankings_that_claim_answer_access():
    pack, corpus = _inputs()
    discovery = prepare(pack, corpus)
    rankings = _rankings(discovery)
    rankings["answer_key_accessed"] = True

    with pytest.raises(ValueError, match="answer_key_accessed"):
        evaluate(discovery, rankings, pack, corpus)


def test_evaluator_rejects_a_ranking_bound_to_another_input():
    pack, corpus = _inputs()
    discovery = prepare(pack, corpus)
    rankings = _rankings(discovery)
    rankings["input_sha256"] = "b" * 64

    with pytest.raises(ValueError, match="doğru ablation girdisine"):
        evaluate(discovery, rankings, pack, corpus)
