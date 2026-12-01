"""Generate resumable 14B teacher targets for ErişSTEM dialogue distillation v2.

Mount only the v2 request dataset and the already reviewed 14B adapter.  The
sealed set, answer keys and student conversations are intentionally excluded.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

MODEL = "Qwen/Qwen3-14B"
REVISION = "40c069824f4251a91eefaf281ebe4c544efd3e18"
INPUT = Path(os.getenv("TUTOR_DIALOGUE_REQUESTS", "/kaggle/input/history-tutor-dialogue-v2-requests"))
ADAPTER = Path(os.getenv("TUTOR_TEACHER_ADAPTER", "/kaggle/input/history-tutor-qlora-final-adapter-v1"))
OUT = Path("/kaggle/working/history-tutor-dialogue-v2-targets")
ANSWER = re.compile(r"(?:doğru\s*(?:cevap|şık)|cevap\s*(?:[a-e]|:)|şık\s*[a-e]|[a-e]\s*şıkkı)", re.I)
MAX_NEW_TOKENS = 160


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_requests(split: str) -> list[dict]:
    rows = [json.loads(line) for line in (INPUT / f"{split}_requests.jsonl").read_text(encoding="utf-8").splitlines() if line]
    required = {"id", "group_id", "source_case", "behaviour", "messages"}
    if not rows or any(set(row) != required for row in rows):
        raise ValueError("v2 öğretmen istek sözleşmesi geçersiz")
    if any(not isinstance(row["messages"], list) or not row["messages"] for row in rows):
        raise ValueError("konuşma geçmişi eksik")
    return rows


def validate_input() -> dict:
    manifest = json.loads((INPUT / "manifest.json").read_text(encoding="utf-8"))
    if (manifest.get("schema") != "eristem-history-tutor-dialogue-distillation-requests-v2"
            or manifest.get("answer_keys_included") is not False
            or manifest.get("student_data_included") is not False
            or manifest.get("teacher_targets_generated") is not False):
        raise ValueError("yalnız cevap-anahtarsız v2 istek paketi kullanılabilir")
    for name, expected in manifest.get("files", {}).items():
        if sha256(INPUT / name) != expected:
            raise ValueError(f"istek checksum uyuşmuyor: {name}")
    return manifest


def existing(split: str, requests: list[dict]) -> list[dict]:
    path = OUT / f"{split}_targets.jsonl"
    if not path.exists():
        return []
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    expected = [row["id"] for row in requests]
    if [row.get("id") for row in rows] != expected[:len(rows)]:
        raise ValueError("kısmi hedef sırası değişmiş")
    return rows


def valid(request: dict, text: str) -> str:
    compact = " ".join(text.split())
    if not 2 <= len(compact) <= 520 or ANSWER.search(compact):
        raise ValueError("öğretmen yanıtı güvenlik sözleşmesine uymuyor")
    if request["behaviour"] == "gratitude" and not any(word in compact.casefold() for word in ("rica", "sevind", "iyi", "harika", "memnun")):
        raise ValueError("teşekkür yanıtı doğal değil")
    return compact


def generate(model, tokenizer, messages: list[dict]) -> str:
    import torch
    inputs = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True,
                                           enable_thinking=False, return_dict=True, return_tensors="pt").to("cuda")
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False,
                                pad_token_id=tokenizer.eos_token_id, eos_token_id=tokenizer.eos_token_id)
    return tokenizer.decode(output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)


def persist(split: str, rows: list[dict]) -> None:
    temporary = OUT / f"{split}_targets.jsonl.tmp"
    temporary.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    temporary.replace(OUT / f"{split}_targets.jsonl")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = validate_input()
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--upgrade", "transformers>=4.51,<6", "peft==0.22.0", "bitsandbytes==0.50.2", "accelerate>=1.4,<2"], check=True)
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    if not torch.cuda.is_available() or torch.cuda.get_device_properties(0).total_memory < 15_000_000_000:
        raise RuntimeError("14B öğretmen hedef üretimi için en az 15 GB GPU gerekir")
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                               bnb_4bit_compute_dtype=torch.float16)
    base = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION, quantization_config=quant, device_map={"": 0})
    model = PeftModel.from_pretrained(base, ADAPTER).eval()
    report = {"schema": "eristem-history-tutor-dialogue-teacher-targets-v2", "status": "started", "model": MODEL,
              "revision": REVISION, "request_manifest_sha256": sha256(INPUT / "manifest.json"),
              "answer_keys_included": False, "student_data_included": False}
    try:
        for split in ("train", "dev"):
            requests = read_requests(split); targets = existing(split, requests)
            for request in requests[len(targets):]:
                text = valid(request, generate(model, tokenizer, request["messages"]))
                targets.append({"id": request["id"], "completion": text})
                persist(split, targets)
            report[f"{split}_targets"] = len(targets)
        report["files"] = {f"{split}_targets.jsonl": sha256(OUT / f"{split}_targets.jsonl") for split in ("train", "dev")}
        report["status"] = "completed"
    except Exception as error:
        report.update({"status": "failed", "error_type": type(error).__name__, "error": str(error)[:400]})
        raise
    finally:
        (OUT / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
