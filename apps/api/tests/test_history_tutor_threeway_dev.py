import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "experiments/kaggle/history_tutor_threeway_dev.py"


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
