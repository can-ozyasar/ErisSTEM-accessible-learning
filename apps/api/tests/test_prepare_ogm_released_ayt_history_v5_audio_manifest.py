from app.pipeline.prepare_ogm_released_ayt_history_v5_audio_manifest import build


def test_builds_six_fixed_units_per_clean_answer_key_question():
    candidates = {"schema": "ogm-released-ayt-history-candidates-v1", "source_checksum": "a" * 64,
                  "rows": [{"candidate_id": "q1", "question": {"parts": [{"text": "Soru kökü nedir?"}],
                           "choices": [{"label": x, "text": f"{x} seçeneği"} for x in "ABCDE"]}}]}
    answers = {"schema": "ogm-released-ayt-history-answer-key-v1", "source_checksum": "a" * 64,
               "records": [{"candidate_id": "q1", "correct_choice": "A"}]}
    result = build(candidates, answers)
    assert result["summary"]["questions"] == 1
    assert result["summary"]["static_units"] == 6
    assert [item["static_role"] for item in result["items"]] == ["question_stem", *["choice"] * 5]
