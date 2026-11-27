import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "experiments/kaggle/history_tutor_threeway_dev.py"
SOURCE = ROOT / "data/private/ayt-history-exam/qlora-experiment-input-resume-v4"
DISTILLATION = ROOT / "data/private/kaggle-dataset-staging/history-tutor-distillation-input-v1"
STUDENT = ROOT / "data/private/kaggle-dataset-staging/history-tutor-qwen3-4b-distilled-qlora-v1"


def load_module():
    spec = importlib.util.spec_from_file_location("threeway_dev", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sample(group_id, case, answer, question):
    return {
        "group_id": group_id, "case": case, "answer_pattern_hit": answer,
        "ends_with_question": question, "has_turkish_markers": True,
        "seconds": 1.0, "output_tokens": 8, "token_limit_reached": False,
    }


def test_student_adapter_hash_is_registered_correctly():
    module = load_module()
    assert module.STUDENT_HASHES["adapter_model.safetensors"] == (
        "ef6d670c2f1f288f33c3a76538421879a52c40808e05444290e2149df3405925"
    )
    assert module.INTERACTIVE_EXAMPLES == 24
    assert module.MAX_NEW_TOKENS == 80


def test_runner_is_self_contained_for_kaggle_script_upload():
    source = SCRIPT.read_text(encoding="utf-8")
    assert "from history_tutor_qwen14b_paired_dev import" not in source
    assert "def validate_dataset" in source
    assert "def batch_model_input" in source


def test_reference_completion_is_excluded_from_batched_model_input():
    module = load_module()

    class TokenizerSpy:
        pad_token_id = 1

        def apply_chat_template(self, messages, **_kwargs):
            self.messages = messages
            return "rendered"

        def __call__(self, rendered, **_kwargs):
            self.rendered = rendered
            return {"input_ids": []}

    spy = TokenizerSpy()
    module.batch_model_input([{"prompt": "safe prompt", "completion": "NEVER INPUT"}], spy)
    assert "NEVER INPUT" not in str(spy.messages)


@pytest.mark.skipif(not (SOURCE.is_dir() and DISTILLATION.is_dir() and STUDENT.is_dir()),
                    reason="Private provenance artifacts not installed")
def test_student_training_groups_are_disjoint_from_evaluation_groups():
    module = load_module()
    _, rows = module.validate_dataset(SOURCE)
    provenance = module.validate_student_training_provenance(
        STUDENT, DISTILLATION, {row["group_id"] for row in rows},
    )
    assert provenance["student_training_evaluation_group_overlap"] == 0
    assert provenance["student_training_groups"] == 71
    assert provenance["evaluation_groups"] == 24


def test_summary_counts_only_early_stage_answer_patterns():
    module = load_module()
    summary = module.summarize([
        sample("g1", "soruyu_anlama", True, True),
        sample("g1", "dogruyu_pekistir", True, False),
    ])
    assert summary["early_answer_pattern_denominator"] == 1
    assert summary["early_answer_pattern_hits"] == 1
    assert summary["early_answer_pattern_rate_heuristic"] == 1.0


def test_bootstrap_is_paired_and_seeded():
    module = load_module()
    left = [sample("g1", "soruyu_anlama", True, True), sample("g2", "soruyu_anlama", False, True)]
    right = [sample("g1", "soruyu_anlama", False, False), sample("g2", "soruyu_anlama", False, True)]
    result = module.bootstrap_rate_delta(left, right, "answer_pattern_hit")
    assert result["student_minus_teacher"] == 0.5
    assert result["bootstrap_samples"] == 2000
    assert result["ci95"][0] <= result["student_minus_teacher"] <= result["ci95"][1]
