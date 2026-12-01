"""Train the local 4B dialogue tutor v2 from validated 14B teacher targets."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

MODEL = "Qwen/Qwen3-4B"
REVISION = "1cfa9a7208912126459214e8b04321603b3df60c"
INPUT = Path(os.getenv("TUTOR_DIALOGUE_INPUT", "/kaggle/input/history-tutor-dialogue-v2-input"))
OUT = Path("/kaggle/working/history-tutor-qwen3-4b-dialogue-v2")
CONTRACT = {"epochs": 2, "max_length": 1536, "learning_rate": 8e-5, "batch": 1, "accumulation": 16,
            "adapter": {"r": 32, "alpha": 64, "dropout": 0.05,
                        "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj"]}}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(split: str) -> list[dict]:
    rows = [json.loads(line) for line in (INPUT / f"{split}.jsonl").read_text(encoding="utf-8").splitlines() if line]
    required = {"id", "group_id", "behaviour", "prompt", "completion"}
    if not rows or any(set(row) != required for row in rows):
        raise ValueError("v2 eğitim satırı sözleşmesi geçersiz")
    if any(not all(isinstance(row[key], str) and row[key].strip() for key in required) for row in rows):
        raise ValueError("boş v2 eğitim alanı")
    return rows


def validate_input() -> tuple[list[dict], list[dict], dict]:
    manifest = json.loads((INPUT / "manifest.json").read_text(encoding="utf-8"))
    if (manifest.get("schema") != "eristem-history-tutor-dialogue-distillation-input-v2"
            or manifest.get("answer_keys_included") is not False or manifest.get("student_data_included") is not False):
        raise ValueError("yalnız doğrulanmış cevap-anahtarsız v2 giriş kabul edilir")
    for name, expected in manifest.get("files", {}).items():
        if sha256(INPUT / name) != expected:
            raise ValueError(f"v2 girdi checksum uyuşmuyor: {name}")
    train, dev = load("train"), load("dev")
    if {row["group_id"] for row in train} & {row["group_id"] for row in dev}:
        raise ValueError("train/dev soru grupları çakışıyor")
    return train, dev, manifest


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    report = {"schema": "eristem-history-tutor-dialogue-student-v2", "status": "started", "model": MODEL,
              "answer_keys_included": False, "student_data_included": False, "runtime_enabled": False}
    try:
        train, dev, manifest = validate_input()
        report["input_manifest_sha256"] = sha256(INPUT / "manifest.json")
        report["examples"] = {"train": len(train), "dev": len(dev)}
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--upgrade", "transformers>=4.51,<6", "accelerate>=1.4,<2", "peft==0.22.0", "bitsandbytes==0.50.2", "trl>=0.15,<1", "datasets>=3.2,<5"], check=True)
        import torch
        from datasets import Dataset
        from peft import LoraConfig
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        from trl import SFTConfig, SFTTrainer
        if not torch.cuda.is_available() or torch.cuda.get_device_properties(0).total_memory < 15_000_000_000:
            raise RuntimeError("v2 QLoRA için en az 15 GB GPU gerekir")
        tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
        model = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION, quantization_config=quant, device_map={"": 0}, torch_dtype=torch.float16)
        model.config.use_cache = False
        for _, parameter in model.named_parameters():
            parameter.requires_grad = False
        model.enable_input_require_grads(); model.gradient_checkpointing_enable()
        peft = LoraConfig(r=CONTRACT["adapter"]["r"], lora_alpha=CONTRACT["adapter"]["alpha"], lora_dropout=CONTRACT["adapter"]["dropout"], target_modules=CONTRACT["adapter"]["target_modules"], task_type="CAUSAL_LM")
        args = SFTConfig(output_dir=str(OUT / "checkpoints"), num_train_epochs=CONTRACT["epochs"], per_device_train_batch_size=CONTRACT["batch"], per_device_eval_batch_size=1, gradient_accumulation_steps=CONTRACT["accumulation"], gradient_checkpointing=True, learning_rate=CONTRACT["learning_rate"], logging_steps=10, eval_strategy="epoch", save_strategy="epoch", fp16=True, max_length=CONTRACT["max_length"], completion_only_loss=True, report_to="none", seed=42, optim="paged_adamw_8bit")
        trainer = SFTTrainer(model=model, args=args, train_dataset=Dataset.from_list(train), eval_dataset=Dataset.from_list(dev), processing_class=tokenizer, peft_config=peft)
        for parameter in trainer.model.parameters():
            if parameter.requires_grad and parameter.dtype != torch.float32:
                parameter.data = parameter.data.to(torch.float32)
        trainer.train(); metrics = trainer.evaluate()
        adapter = OUT / "adapter"; trainer.model.save_pretrained(adapter)
        tokenizer.save_pretrained(OUT / "tokenizer")
        report.update({"status": "completed", "eval": {k: float(v) for k, v in metrics.items() if isinstance(v, (float, int))}, "contract": CONTRACT, "adapter": str(adapter), "decision": "blocked_pending_dialogue_eval_and_blind_review"})
    except Exception as error:
        report.update({"status": "failed", "error_type": type(error).__name__, "error": str(error)[:500]})
        raise
    finally:
        (OUT / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
