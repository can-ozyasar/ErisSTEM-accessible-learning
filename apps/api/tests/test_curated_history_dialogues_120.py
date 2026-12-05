"""Contract tests for the 120-question (720-turn) curated history tutor dialogue dataset."""
from __future__ import annotations

import json
import re
from pathlib import Path

from app.pipeline.build_curated_history_dialogues_120 import build_dataset
from app.pipeline.calibration_120 import VALID_SITUATIONS, load_answer_lookup

REPO_ROOT = Path(__file__).resolve().parents[3]
DATASET_DIR = REPO_ROOT / "data/private/history-tutor-curated-dialogues-v1"
ANSWER_LETTER_LEAK_RE = re.compile(r"(?:\b[A-E]\s*[).:-]|\b[A-E]\s+şıkk\w*)", re.I)


def test_build_120_question_dataset_contract() -> None:
    items, manifest = build_dataset(REPO_ROOT)

    assert len(items) == 720
    assert manifest["question_groups"] == 120
    assert manifest["records"] == 720
    assert manifest["guided_retry_count"] == 600
    assert manifest["direct_explanation_count"] == 120
    assert manifest["training_allowed"] is False
    assert manifest["review_required"] is True
    assert manifest["split_group_counts"] == {"train": 84, "dev": 18, "closed_test": 18}
    assert manifest["split_record_counts"] == {"train": 504, "dev": 108, "closed_test": 108}

    # Global uniqueness and zero answer-key schema leaks.
    assert len({row["id"] for row in items}) == 720
    assert len({row["learner_message"] for row in items}) == 720
    assert len({row["teacher_target"] for row in items}) == 720

    answers = load_answer_lookup(REPO_ROOT)
    by_qid: dict[str, list[dict]] = {}
    for row in items:
        serialized = json.dumps(row, ensure_ascii=False)
        assert '"correct_label"' not in serialized
        assert '"answer_key"' not in serialized
        assert '"explanation"' not in serialized
        assert row["teacher_only_evidence"]
        by_qid.setdefault(row["question_group_id"], []).append(row)

        if row["response_mode"] == "guided_retry":
            assert row["answer_visible"] is False
            for turn in [m["content"] for m in row["history"] if m["role"] == "assistant"] + [row["teacher_target"]]:
                assert not ANSWER_LETTER_LEAK_RE.search(turn), row["id"]
        else:
            assert row["response_mode"] == "direct_explanation"
            assert row["answer_visible"] is True
            assert row["source_opened_by_student"] is True
            assert row["scenario_situation"] == "cozum_toparlama"

    assert len(by_qid) == 120
    for qid, rows in by_qid.items():
        assert qid in answers
        assert len(rows) == 6
        assert {r["scenario_situation"] for r in rows} == set(VALID_SITUATIONS)
        assert len({r["split"] for r in rows}) == 1


def test_emitted_artifacts_match_contract() -> None:
    manifest = json.loads((DATASET_DIR / "manifest.json").read_text(encoding="utf-8"))
    items = [json.loads(line) for line in (DATASET_DIR / "items.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    train = [json.loads(line) for line in (DATASET_DIR / "train.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    dev = [json.loads(line) for line in (DATASET_DIR / "dev.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    closed = [json.loads(line) for line in (DATASET_DIR / "closed_test.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]

    assert manifest["training_allowed"] is False
    assert len(items) == 720
    assert len(train) == 504
    assert len(dev) == 108
    assert len(closed) == 108

    # Zero group leakage across splits.
    assert not ({r["question_group_id"] for r in train} & {r["question_group_id"] for r in dev})
    assert not ({r["question_group_id"] for r in train} & {r["question_group_id"] for r in closed})
    assert not ({r["question_group_id"] for r in dev} & {r["question_group_id"] for r in closed})
