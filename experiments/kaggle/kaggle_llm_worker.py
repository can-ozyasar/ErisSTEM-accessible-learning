"""Run inside a private Kaggle GPU notebook as a leased ErişSTEM LLM worker.

Set ERISTEM_BRIDGE_URL and ERISTEM_WORKER_TOKEN as Kaggle Secrets.  The URL
must be a temporary HTTPS tunnel to only the bridge routes; a Kaggle notebook
cannot call a localhost address on the pilot machine directly.
"""
from __future__ import annotations

import os
import time
from queue import Empty
from threading import Thread
from pathlib import Path

import requests


MODEL_ID = "Qwen/Qwen3-14B"
# The adapter was trained and evaluated against this exact base revision.  An
# unpinned download can silently change model behaviour between Kaggle runs.
MODEL_REVISION = "40c069824f4251a91eefaf281ebe4c544efd3e18"
# The paired development evaluation found a p95 of 53 output tokens for the
# adapted short coaching turn.  Eighty leaves useful headroom without allowing
# the 192-token base-model behaviour that caused avoidable latency.
SERVING_MAX_NEW_TOKENS = 80


def secret(name: str) -> str:
    value = os.getenv(name, "").strip()
    if value:
        return value
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret(name).strip()
    except Exception as error:
        raise RuntimeError(f"Kaggle Secret gerekli: {name}") from error


def bounded_max_tokens(value: int) -> int:
    """Keep a bridge job within the measured short-turn serving contract."""
    return min(max(value, 1), SERVING_MAX_NEW_TOKENS)


def generate(model, tokenizer, prompt: str, max_tokens: int) -> tuple[str, int | None, int]:
    import torch
    from transformers import TextIteratorStreamer

    inputs = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], tokenize=True, add_generation_prompt=True,
        enable_thinking=False, return_dict=True, return_tensors="pt",
    ).to("cuda:0")
    streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True, timeout=300)
    generation_error: list[BaseException] = []

    def run_generation() -> None:
        try:
            with torch.inference_mode():
                model.generate(**inputs, max_new_tokens=bounded_max_tokens(max_tokens), do_sample=False,
                               use_cache=True, pad_token_id=tokenizer.eos_token_id, streamer=streamer)
        except BaseException as error:  # Re-raise model errors in the polling thread.
            generation_error.append(error)

    torch.cuda.synchronize()
    started = time.monotonic()
    thread = Thread(target=run_generation, daemon=True)
    thread.start()
    pieces: list[str] = []
    first_token_ms: int | None = None
    try:
        for piece in streamer:
            if first_token_ms is None:
                first_token_ms = int((time.monotonic() - started) * 1000)
            pieces.append(piece)
    except Empty as error:
        # TextIteratorStreamer cannot itself surface an exception raised in the
        # generation thread.  Prefer that original error when available.
        thread.join()
        if generation_error:
            raise generation_error[0] from error
        raise RuntimeError("LLM üretimi ilk çıktı için zaman aşımına uğradı") from error
    thread.join()
    if generation_error:
        raise generation_error[0]
    torch.cuda.synchronize()
    elapsed = int((time.monotonic() - started) * 1000)
    return "".join(pieces).strip(), first_token_ms, elapsed


def load_model(model_id: str, revision: str, adapter_dir: Path):
    """Load the pinned teacher and adapter in the evaluated one-T4 NF4 mode."""
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    if not torch.cuda.is_available():
        raise RuntimeError("Kaggle GPU gerekli; CPU üzerinde LLM işçisi başlatılamaz")
    if not (adapter_dir / "adapter_config.json").is_file():
        raise RuntimeError(f"Eğitilmiş LoRA adaptörü bulunamadı: {adapter_dir}")
    quantization = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16,
    )
    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
    base = AutoModelForCausalLM.from_pretrained(
        model_id, revision=revision, quantization_config=quantization,
        device_map={"": 0}, dtype=torch.float16,
    )
    return tokenizer, PeftModel.from_pretrained(base, str(adapter_dir), is_trainable=False).eval()


def main() -> None:
    bridge = secret("ERISTEM_BRIDGE_URL").rstrip("/")
    token = secret("ERISTEM_WORKER_TOKEN")
    model_id = os.getenv("ERISTEM_MODEL_ID", MODEL_ID)
    revision = os.getenv("ERISTEM_MODEL_REVISION", MODEL_REVISION)
    adapter_dir = Path(os.getenv(
        "ERISTEM_ADAPTER_DIR",
        "/kaggle/input/history-tutor-qlora-final-adapter-v1",
    ))
    headers = {"X-Kaggle-Worker-Token": token}
    tokenizer, model = load_model(model_id, revision, adapter_dir)
    served_model = f"{model_id}@{revision[:12]}+history-tutor-qlora-v1-nf4"
    while True:
        response = requests.get(f"{bridge}/v1/kaggle-llm/worker/jobs/next", headers=headers, timeout=35)
        if response.status_code == 204:
            time.sleep(2)
            continue
        response.raise_for_status()
        job = response.json()
        text, first_token_ms, full_response_ms = generate(model, tokenizer, job["prompt"], job["max_tokens"])
        result = {"lease_token": job["lease_token"], "text": text[:1000], "model": served_model,
                  "first_token_ms": first_token_ms, "full_response_ms": full_response_ms}
        posted = requests.post(f"{bridge}/v1/kaggle-llm/worker/jobs/{job['id']}/result",
                               headers=headers, json=result, timeout=35)
        posted.raise_for_status()


if __name__ == "__main__":
    main()
