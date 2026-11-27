import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "experiments/kaggle/history_tutor_distill_student.py"
INPUT = ROOT / "data/private/kaggle-dataset-staging/history-tutor-distillation-input-v1"


def load_module():
    spec = importlib.util.spec_from_file_location("distilled_student", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.mark.skipif(not INPUT.is_dir(), reason="Private distilled student input not installed")
def test_student_training_accepts_only_the_registered_teacher_targets():
    module = load_module()
    manifest = module.input_manifest(INPUT)
    train = module.rows("train", manifest, INPUT)
    dev = module.rows("dev", manifest, INPUT)
    assert module.MODEL == "Qwen/Qwen3-4B"
    assert module.REVISION == "1cfa9a7208912126459214e8b04321603b3df60c"
    assert len(train) == 426
    assert len(dev) == 144
    assert not (module.group_ids(train) & module.group_ids(dev))


def test_student_contract_uses_checkpointing_and_completion_only_loss():
    module = load_module()
    assert module.TRAINING_CONTRACT["completion_only_loss"] is True
    assert module.TRAINING_CONTRACT["quantization"] == {
        "load_in_4bit": True, "type": "nf4", "double_quant": True, "compute_dtype": "float16",
    }
    assert module.TRAINING_CONTRACT["epochs"] == 3
    assert module.requested_stop_epoch(module.TRAINING_CONTRACT, has_resume_checkpoint=False) is None
