"""Static contracts for the Kaggle-only worker source.

The model itself is intentionally not loaded in API tests: it needs a Kaggle
GPU and the private adapter mount.  These tests protect the serving contract
that the notebook executes there.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
WORKER = ROOT / "experiments/kaggle/kaggle_llm_worker.py"


def load_worker():
    spec = importlib.util.spec_from_file_location("kaggle_llm_worker", WORKER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_worker_uses_the_evaluated_pinned_nf4_serving_contract():
    worker = load_worker()
    assert worker.MODEL_ID == "Qwen/Qwen3-14B"
    assert worker.MODEL_REVISION == "40c069824f4251a91eefaf281ebe4c544efd3e18"
    assert worker.SERVING_MAX_NEW_TOKENS == 80
    assert worker.bounded_max_tokens(192) == 80
    assert worker.bounded_max_tokens(48) == 48


def test_worker_does_not_report_full_latency_as_first_token_latency():
    source = WORKER.read_text(encoding="utf-8")
    assert "TextIteratorStreamer" in source
    assert "first_token_ms: int | None = None" in source
    assert '"first_token_ms": first_token_ms' in source
