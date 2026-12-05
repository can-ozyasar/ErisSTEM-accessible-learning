from pathlib import Path

from app.pipeline.build_history_teacher_calibration_v2 import build_items, validate_items

REPO_ROOT = Path(__file__).resolve().parents[3]


def test_calibration_v2_covers_12_questions_and_6_contract_scenarios() -> None:
    items = build_items(REPO_ROOT)
    assert len(items) == 72
    assert len({row["question_group_id"] for row in items}) == 12
    assert sum(1 for row in items if row["response_mode"] == "guided_retry") == 60
    assert sum(1 for row in items if row["response_mode"] == "direct_explanation") == 12
    validate_items(items)


def test_calibration_v2_items_are_idempotent_across_evidence() -> None:
    first = build_items(REPO_ROOT)
    for row in first:
        quotes = [ev["quote"] for ev in row["teacher_only_evidence"]]
        assert len(quotes) == len(set(quotes))
