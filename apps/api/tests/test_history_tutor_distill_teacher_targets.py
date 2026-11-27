import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "experiments/kaggle/history_tutor_distill_teacher_targets.py"
INPUT = ROOT / "data/private/ayt-history-exam/qlora-experiment-input-kaggle-3epoch-v3"
RESUME_INPUT = ROOT / "data/private/ayt-history-exam/qlora-experiment-input-resume-v4"


def load_module():
    spec = importlib.util.spec_from_file_location("teacher_targets", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.mark.skipif(not INPUT.is_dir(), reason="Private registered development input not installed")
def test_teacher_target_generator_accepts_only_the_registered_private_input():
    module = load_module()
    splits = module.validate_input(INPUT)
    assert len(splits["train"]) == 426
    assert len(splits["dev"]) == 144
    assert not ({row["group_id"] for row in splits["train"]} & {row["group_id"] for row in splits["dev"]})


@pytest.mark.skipif(not RESUME_INPUT.is_dir(), reason="Private resume development input not installed")
def test_teacher_target_generator_accepts_the_exact_kaggle_resume_input():
    module = load_module()
    splits = module.validate_input(RESUME_INPUT)
    assert len(splits["train"]) == 426
    assert len(splits["dev"]) == 144


def test_teacher_target_record_uses_prompt_and_teacher_target_only():
    module = load_module()
    source = {"group_id": "private-group", "case": "soruyu_anlama", "error_type": "none",
              "prompt": "safe prompt", "completion": "reference completion that must not be copied"}
    target = "Sence önce hangi ayrıntıyı karşılaştırmalısın?"
    assert module.output_row(source, target) == {
        "group_id": "private-group", "case": "soruyu_anlama", "error_type": "none",
        "prompt": "safe prompt", "completion": target,
    }


def test_teacher_target_gate_rejects_early_answer_disclosure():
    module = load_module()

    class Tokenizer:
        @staticmethod
        def encode(text, **_kwargs):
            return text.split()

    source = {"case": "soruyu_anlama"}
    with pytest.raises(ValueError, match="early answer disclosure"):
        module.validate_target(source, "Doğru cevap B şıkkı mı?", Tokenizer())
