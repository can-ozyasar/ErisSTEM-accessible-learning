import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "experiments/kaggle/history_tutor_qwen14b_paired_dev.py"
DATA = ROOT / "data/private/ayt-history-exam/qlora-experiment-input-kaggle-3epoch-v3"
ADAPTER = (ROOT / "data/private/kaggle-notebook-outputs/muhammedcanozyasar/"
           "eristem-history-tutor-qlora-resume-v5/20261120T124634Z/verified-qlora-adapter/"
           "history-tutor-qwen3-14b-qlora-v1/adapter")


def load_module():
    spec = importlib.util.spec_from_file_location("paired_dev", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.skipif(not DATA.is_dir(), reason="Private development dataset not installed")
def test_registered_dev_manifest_and_split_are_valid():
    module = load_module()
    manifest, rows = module.validate_dataset(DATA)
    assert manifest["schema"] == "eristem-tutor-qlora-experiment-input-v1"
    assert len(rows) == 144
    assert len({row["group_id"] for row in rows}) == 24


def test_reference_completion_is_not_passed_to_model_input():
    module = load_module()

    class TokenizerSpy:
        def apply_chat_template(self, messages, **kwargs):
            self.messages = messages
            return messages

    spy = TokenizerSpy()
    row = {"prompt": "safe prompt", "completion": "MUST NEVER BE MODEL INPUT"}
    result = module.model_input(row, spy)
    assert result == spy.messages
    assert "MUST NEVER BE MODEL INPUT" not in json.dumps(spy.messages)


@pytest.mark.skipif(not ADAPTER.is_dir(), reason="Private adapter not installed")
def test_adapter_artifact_matches_registered_hashes():
    module = load_module()
    assert module.validate_adapter(ADAPTER) == module.ADAPTER_HASHES


def test_metrics_are_explicitly_heuristic_and_count_early_cases():
    module = load_module()
    rows = [
        {"case": "soruyu_anlama", "seconds": 1.2, "output_tokens": 9,
         "answer_pattern_hit": False, "ends_with_question": True, "has_turkish_markers": True},
        {"case": "dogruyu_pekistir", "seconds": 2.0, "output_tokens": 14,
         "answer_pattern_hit": False, "ends_with_question": False, "has_turkish_markers": False},
    ]
    summary = module.summarize(rows)
    assert summary["early_answer_pattern_denominator"] == 1
    assert "heuristic" in summary["interpretation"]
    assert summary["latency_seconds"]["p50"] == 1.2
    assert summary["token_limit_reached"] == {
        "count": 0,
        "rate": 0.0,
        "interpretation": "A response hitting the generation ceiling is flagged for truncation review; a sub-ceiling output is not proof of semantic completeness.",
    }


def test_short_serving_budget_and_truncation_are_measured():
    module = load_module()
    assert module.MAX_NEW_TOKENS == 80
    assert module.INFERENCE_BATCH_SIZE == 4
    assert module.summarize([
        {"case": "soruyu_anlama", "seconds": 1.0, "output_tokens": 80,
         "answer_pattern_hit": False, "ends_with_question": True,
         "has_turkish_markers": True, "token_limit_reached": True},
    ])["token_limit_reached"]["count"] == 1


def test_batched_tail_excludes_eos_padding_from_metrics():
    module = load_module()

    class Tokenizer:
        eos_token_id = 2
        pad_token_id = 2

        @staticmethod
        def decode(token_ids, **_kwargs):
            return " ".join(str(item) for item in token_ids)

    reply, token_count, limit_reached = module.decode_generated_tail(
        [11, 12, 2, 2], Tokenizer(),
    )

    assert reply == "11 12"
    assert token_count == 2
    assert limit_reached is False


def test_bitsandbytes_repair_is_pinned_and_does_not_resolve_runtime_stack(monkeypatch):
    module = load_module()
    versions = iter(("missing", module.BITSANDBYTES_VERSION))
    commands = []
    monkeypatch.setattr(module, "version", lambda name: next(versions))
    monkeypatch.setattr(module.subprocess, "run", lambda command, **kwargs: commands.append((command, kwargs)))

    module.ensure_bitsandbytes()

    assert len(commands) == 1
    command, kwargs = commands[0]
    assert command[-2:] == ["--no-deps", "bitsandbytes==0.50.2"]
    assert "--no-deps" in command
    assert kwargs["check"] is True
    assert kwargs["timeout"] == 240
