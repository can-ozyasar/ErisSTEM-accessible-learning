import pytest

from app.pipeline.prepare_locked_ayt_retrieval_review_cases import build


def _inputs():
    identifiers = [f"q-{index}" for index in range(24)]
    candidate = {"schema": "ayt-history-original-question-candidate-pack-v1", "candidate_checksum": "a" * 64,
                 "corpus_checksum": "b" * 64}
    split = {"schema": "ayt-history-candidate-split-v1", "candidate_checksum": "a" * 64,
             "records": [{"id": identifier, "split": "retrieval_test"} for identifier in identifiers]}
    methods = ("bm25_raw", "qwen3_4b_raw", "bge_m3_raw")
    ranking = {"schema": "ayt-locked-retrieval-model-ablation-rankings-v1", "source_checksum": "a" * 64,
               "corpus_checksum": "b" * 64, "query_count": 24, "top_k": 24,
               "rankings": {identifier: {method: [f"{method}-{index}" for index in range(24)] for method in methods}
                            for identifier in identifiers}}
    return candidate, split, ranking


def test_projects_one_sealed_method_to_three_blind_review_cards():
    result = build(*_inputs(), "bge_m3_raw")
    assert result["challenger_method"] == "bge_m3_raw"
    assert len(result["cases"]) == 24
    assert len(result["cases"][0]["retrieved_atom_ids"]) == 3
    assert result["answer_key_accessed"] is False


def test_rejects_nonsealed_or_incomplete_ranking():
    candidate, split, ranking = _inputs()
    ranking["rankings"]["q-0"]["bge_m3_raw"] = ["only-one"]
    with pytest.raises(ValueError, match="24 tekil"):
        build(candidate, split, ranking, "bge_m3_raw")
    with pytest.raises(ValueError, match="Yalnız sabit"):
        build(candidate, split, ranking, "made_up")
