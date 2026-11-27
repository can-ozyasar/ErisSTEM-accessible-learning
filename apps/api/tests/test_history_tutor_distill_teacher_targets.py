import importlib.util
import json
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


def test_feedback_stage_can_be_a_short_support_statement_but_early_stage_cannot():
    module = load_module()

    class Tokenizer:
        @staticmethod
        def encode(text, **_kwargs):
            return text.split()

    module.validate_target({"case": "dogruyu_pekistir"}, "Bu bağlantıyı kurman çok iyi.", Tokenizer())
    with pytest.raises(ValueError, match="Socratic question"):
        module.validate_target({"case": "kanitla_bag_kur"}, "Bu bağlantıyı kurman çok iyi.", Tokenizer())


def test_partial_resume_must_bind_the_exact_teacher_and_source_hashes(tmp_path):
    module = load_module()
    row = "{\"group_id\":\"g\",\"case\":\"soruyu_anlama\",\"error_type\":\"x\",\"prompt\":\"p\",\"completion\":\"Soru?\"}\n"
    target = tmp_path / "train.jsonl"
    target.write_text(row, encoding="utf-8")
    target_hash = module.sha256(target)
    (tmp_path / "resume_manifest.json").write_text(json.dumps({
        "schema": "eristem-history-tutor-distillation-resume-v1",
        "teacher": {"model": module.MODEL, "revision": module.REVISION,
                    "adapter_sha256": module.EXPECTED_ADAPTER_HASHES["adapter_model.safetensors"]},
        "source_manifest_sha256": module.EXPECTED_INPUT_MANIFEST_SHA256,
        "source_files": module.EXPECTED_FILES,
        "files": {"train.jsonl": target_hash},
    }), encoding="utf-8")
    module.validate_resume_manifest(tmp_path)
    target.write_text(row + row, encoding="utf-8")
    with pytest.raises(ValueError, match="checksum"):
        module.validate_resume_manifest(tmp_path)
