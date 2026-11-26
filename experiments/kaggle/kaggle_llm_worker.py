"""Run inside a private Kaggle GPU notebook as a leased ErişSTEM LLM worker.

Set ERISTEM_BRIDGE_URL and ERISTEM_WORKER_TOKEN as Kaggle Secrets.  The URL
must be a temporary HTTPS tunnel to only the bridge routes; a Kaggle notebook
cannot call a localhost address on the pilot machine directly.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import requests


def secret(name: str) -> str:
    value = os.getenv(name, "").strip()
    if value:
        return value
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret(name).strip()
    except Exception as error:
        raise RuntimeError(f"Kaggle Secret gerekli: {name}") from error


def generate(model, tokenizer, prompt: str, max_tokens: int) -> tuple[str, int, int]:
    import torch

    inputs = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], tokenize=True, add_generation_prompt=True,
        enable_thinking=False, return_tensors="pt",
    ).to(model.device)
    started = time.monotonic()
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=max_tokens, do_sample=False,
                                pad_token_id=tokenizer.eos_token_id)
    elapsed = int((time.monotonic() - started) * 1000)
    tail = output[0, inputs["input_ids"].shape[-1]:]
    return tokenizer.decode(tail, skip_special_tokens=True).strip(), elapsed, elapsed


def main() -> None:
    bridge = secret("ERISTEM_BRIDGE_URL").rstrip("/")
    token = secret("ERISTEM_WORKER_TOKEN")
    model_id = os.getenv("ERISTEM_MODEL_ID", "Qwen/Qwen3-14B")
    adapter_dir = Path(os.getenv(
        "ERISTEM_ADAPTER_DIR",
        "/kaggle/input/history-tutor-qlora-final-adapter-v1",
    ))
    headers = {"X-Kaggle-Worker-Token": token}
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16,
                                                  device_map="auto")
    if not (adapter_dir / "adapter_config.json").is_file():
        raise RuntimeError(f"Eğitilmiş LoRA adaptörü bulunamadı: {adapter_dir}")
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, str(adapter_dir), is_trainable=False)
    model.eval()
    served_model = f"{model_id}+history-tutor-qlora-v1"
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
