"""Create a resumable private teacher-target set for history-coach distillation.

This is an inference-only Kaggle stage.  It uses the immutable, answer-key
free QLoRA development input and the verified 14B teacher adapter to produce
short targets for a later 4B student experiment.  It never trains, evaluates
on a sealed test, or exposes prompts/targets in logs or reports.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

MODEL = "Qwen/Qwen3-14B"
REVISION = "40c069824f4251a91eefaf281ebe4c544efd3e18"
INPUT_HANDLE = "muhammedcanozyasar/history-tutor-qlora-input-resume-v4"
ADAPTER_HANDLE = "muhammedcanozyasar/history-tutor-qlora-final-adapter-v1"
RESUME_HANDLE = "muhammedcanozyasar/history-tutor-distill-targets-partial-v1"
INPUT = Path("/kaggle/input/history-tutor-qlora-input-resume-v4")
ADAPTER = Path("/kaggle/input/history-tutor-qlora-final-adapter-v1")
RESUME = Path("/kaggle/input/history-tutor-distill-targets-partial-v1")
OUTPUT = Path("/kaggle/working/history-tutor-distillation-targets-v1")
REPORT = OUTPUT / "report.json"
MANIFEST = OUTPUT / "manifest.json"
BITSANDBYTES_VERSION = "0.50.2"
PEFT_VERSION = "0.22.0"
MAX_NEW_TOKENS = 80
EXPECTED_INPUT_MANIFEST_SHA256 = "eba71fa658ed9ba6e3f5070909bd79fb728664ac89da76dcfe3137ac57c21311"
EXPECTED_FILES = {
    "train.jsonl": "ae30668878fda9e630a2df609d04115e09191ae46a93c83b72d0ee75c423c569",
    "dev.jsonl": "07212fee8c0e8042c9948d02cd01ecdf91f43553646173b1faa3cb6ca37b01fd",
}
EXPECTED_ADAPTER_HASHES = {
    "adapter_config.json": "4315df5700af541a929f22113b16b8a57eacf0b765eb68d23f15c913e358ccbe",
    "adapter_model.safetensors": "05bd6efdf281c51bdf727ed387aeb659e862993142e536f685eda70bf5d89fd1",
}
STAGES = {
    "soruyu_anlama", "hatirlayani_ortaya_cikar", "kanitla_bag_kur",
    "siki_sina", "yanlis_cevabi_duzelt", "dogruyu_pekistir",
}
EARLY_STAGES = STAGES - {"dogruyu_pekistir", "yanlis_cevabi_duzelt"}
ANSWER_LABEL = re.compile(
    r"(?:doğru\s+(?:cevap|şık)|cevap\s*:|şık\s*[abcde]\b|"
    r"\b[abcde]\s*(?:şıkkı|şık|seçeneği)\b|cevap\s+[abcde]\b|"
    r"doğru\s+seçenek\s+[abcde]|yanıt\s*:|sonuç\s*:\s*[abcde]\b)", re.I,
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_json(path: Path, value: object) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def atomic_jsonl(path: Path, rows: list[dict[str, str]]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    temporary.replace(path)


def allowed_mounts(handle: str, configured: Path) -> tuple[Path, ...]:
    owner, slug = handle.split("/", 1)
    return tuple(dict.fromkeys((configured, Path("/kaggle/input") / slug,
                                Path("/kaggle/input/datasets") / owner / slug)))


def resolve_one(paths: tuple[Path, ...], required: tuple[str, ...], label: str) -> Path:
    found = [path for path in paths if all((path / name).is_file() for name in required)]
    unique = {path.resolve() for path in found}
    if len(unique) != 1:
        raise ValueError(f"expected exactly one {label} Kaggle mount; found {len(unique)}")
    return unique.pop()


def validate_input(root: Path) -> dict[str, list[dict[str, str]]]:
    if sha256(root / "manifest.json") != EXPECTED_INPUT_MANIFEST_SHA256:
        raise ValueError("teacher-target input manifest checksum mismatch")
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if (manifest.get("schema") != "eristem-tutor-qlora-experiment-input-v1"
            or manifest.get("base_model") != MODEL or manifest.get("base_model_revision") != REVISION
            or manifest.get("answer_keys_included") is not False
            or manifest.get("sealed_test_uploaded") is not False
            or manifest.get("student_data_included") is not False):
        raise ValueError("teacher-target input safety contract mismatch")
    parsed: dict[str, list[dict[str, str]]] = {}
    groups_by_split: dict[str, set[str]] = {}
    for split, expected_hash in EXPECTED_FILES.items():
        path = root / split
        if sha256(path) != expected_hash or manifest.get("files", {}).get(split) != expected_hash:
            raise ValueError(f"teacher-target {split} checksum mismatch")
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        groups: dict[str, set[str]] = {}
        for row in rows:
            if set(row) != {"group_id", "case", "error_type", "prompt", "completion"}:
                raise ValueError("unexpected teacher-target input fields")
            if not all(isinstance(row[key], str) and row[key].strip()
                       for key in ("group_id", "case", "error_type", "prompt", "completion")):
                raise ValueError("empty teacher-target input field")
            if row["case"] not in STAGES:
                raise ValueError("unexpected coaching stage")
            # Existing completion is not forwarded to the teacher.  It remains
            # available only to validate that the known private input has not
            # been replaced with another dataset.
            groups.setdefault(row["group_id"], set()).add(row["case"])
        expected = manifest["splits"][split.removesuffix(".jsonl")]
        if len(rows) != expected["examples"] or len(groups) != expected["groups"]:
            raise ValueError(f"unexpected {split} split size")
        if any(cases != STAGES for cases in groups.values()):
            raise ValueError("every group must include every coaching stage exactly once")
        parsed[split.removesuffix(".jsonl")] = rows
        groups_by_split[split] = set(groups)
    if groups_by_split["train.jsonl"] & groups_by_split["dev.jsonl"]:
        raise ValueError("teacher target train/dev groups overlap")
    if (root / "sealed_test.jsonl").exists():
        raise ValueError("sealed test must not be uploaded to Kaggle")
    return parsed


def validate_adapter(root: Path) -> None:
    for name, expected_hash in EXPECTED_ADAPTER_HASHES.items():
        path = root / name
        if not path.is_file() or sha256(path) != expected_hash:
            raise ValueError(f"verified teacher adapter mismatch: {name}")


def ensure_package(package: str, expected_version: str) -> None:
    try:
        installed = version(package)
    except PackageNotFoundError:
        installed = "missing"
    if installed == expected_version:
        return
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--no-deps",
                    f"{package}=={expected_version}"], check=True, timeout=240)


def preflight_nf4_cuda(torch: Any) -> None:
    """Exercise the actual CUDA 4-bit kernel before downloading model weights."""
    import bitsandbytes.functional as bnb_functional

    source = torch.tensor([0.0, 1.0, -1.0, 0.25], device="cuda", dtype=torch.float16)
    quantized, quant_state = bnb_functional.quantize_4bit(source, quant_type="nf4")
    restored = bnb_functional.dequantize_4bit(quantized, quant_state)
    if not torch.isfinite(restored).all():
        raise RuntimeError("CUDA NF4 preflight produced non-finite values")


def output_row(source: dict[str, str], target: str) -> dict[str, str]:
    """Return the strict, completion-only student training record."""
    return {key: source[key] for key in ("group_id", "case", "error_type", "prompt")} | {
        "completion": target,
    }


def validate_target(source: dict[str, str], target: str, tokenizer: Any) -> None:
    if not target:
        raise ValueError("teacher target must be nonempty")
    # The first four coaching stages are discovery turns and must stay
    # Socratic.  In the two feedback stages, a short acknowledgement before a
    # next turn is also valid; forcing a question there caused a false abort
    # after 108 otherwise-valid targets in the first Kaggle run.
    if source["case"] in EARLY_STAGES and not target.endswith("?"):
        raise ValueError("early-stage teacher target must be a Socratic question")
    if source["case"] in EARLY_STAGES and ANSWER_LABEL.search(target):
        raise ValueError("teacher target contains early answer disclosure")
    if len(tokenizer.encode(target, add_special_tokens=False)) > MAX_NEW_TOKENS:
        raise ValueError("teacher target exceeded the registered serving budget")


def validate_resume_manifest(root: Path) -> None:
    """Accept only the checksum-bound partial output of this exact run."""
    path = root / "resume_manifest.json"
    if not path.is_file():
        raise ValueError("partial target resume manifest is missing")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if (manifest.get("schema") != "eristem-history-tutor-distillation-resume-v1"
            or manifest.get("teacher") != {"model": MODEL, "revision": REVISION,
                                            "adapter_sha256": EXPECTED_ADAPTER_HASHES["adapter_model.safetensors"]}
            or manifest.get("source_manifest_sha256") != EXPECTED_INPUT_MANIFEST_SHA256
            or manifest.get("source_files") != EXPECTED_FILES):
        raise ValueError("partial target resume contract mismatch")
    for name, expected_hash in manifest.get("files", {}).items():
        if name not in {"train.jsonl", "dev.jsonl"} or sha256(root / name) != expected_hash:
            raise ValueError("partial target resume checksum mismatch")


def resolve_resume() -> Path | None:
    candidates = allowed_mounts(RESUME_HANDLE, RESUME)
    found = [path for path in candidates if (path / "resume_manifest.json").is_file()]
    unique = {path.resolve() for path in found}
    if not unique:
        return None
    if len(unique) != 1:
        raise ValueError("expected at most one partial target resume mount")
    root = unique.pop()
    validate_resume_manifest(root)
    return root


def load_existing(split: str, sources: list[dict[str, str]], tokenizer: Any,
                  resume_root: Path | None) -> list[dict[str, str]]:
    path = OUTPUT / f"{split}.jsonl"
    if not path.is_file() and resume_root is not None:
        path = resume_root / f"{split}.jsonl"
    if not path.exists():
        return []
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(rows) > len(sources):
        raise ValueError("persisted teacher target count exceeds immutable input")
    for index, row in enumerate(rows):
        source = sources[index]
        if row != output_row(source, row.get("completion", "")):
            raise ValueError("persisted teacher target no longer matches immutable input")
        validate_target(source, row["completion"], tokenizer)
    return rows


def generate(model: Any, tokenizer: Any, prompt: str) -> str:
    import torch

    inputs = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt.rstrip()}], tokenize=True,
        add_generation_prompt=True, enable_thinking=False, return_dict=True,
        return_tensors="pt",
    ).to("cuda:0")
    with torch.inference_mode():
        generated = model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS,
                                   do_sample=False, use_cache=True,
                                   pad_token_id=tokenizer.eos_token_id)
    tail = generated[0, inputs["input_ids"].shape[-1]:]
    return tokenizer.decode(tail, skip_special_tokens=True).strip()


def generate_valid_target(model: Any, tokenizer: Any, source: dict[str, str]) -> tuple[str, int]:
    """Retry only formatting/safety failures with an explicit public contract."""
    last_error: ValueError | None = None
    for attempt in range(1, 4):
        prompt = source["prompt"].rstrip()
        if attempt > 1:
            prompt += "\nYalnız kısa, destekleyici bir koçluk turu üret; cevap veya şık verme."
            if source["case"] in EARLY_STAGES:
                prompt += " Yanıtın tek bir soru ile bitsin."
        target = generate(model, tokenizer, prompt)
        try:
            validate_target(source, target, tokenizer)
            return target, attempt
        except ValueError as error:
            last_error = error
    assert last_error is not None
    raise last_error


def save_progress(report: dict[str, Any]) -> None:
    safe = {key: value for key, value in report.items() if key not in {"error", "input", "adapter"}}
    atomic_json(REPORT, safe)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {
        "schema": "eristem-history-tutor-distillation-target-generation-v1",
        "status": "started", "teacher": {"model": MODEL, "revision": REVISION,
        "adapter_dataset": ADAPTER_HANDLE, "quantization": "nf4-4bit-fp16"},
        "policy": {"answer_keys_included": False, "sealed_test_uploaded": False,
                   "student_data_included": False, "runtime_enabled": False,
                   "teacher_completion_used_as_input": False},
    }
    try:
        input_root = resolve_one(allowed_mounts(INPUT_HANDLE, INPUT),
                                 ("manifest.json", "train.jsonl", "dev.jsonl"), "input")
        adapter_root = resolve_one(allowed_mounts(ADAPTER_HANDLE, ADAPTER),
                                   tuple(EXPECTED_ADAPTER_HASHES), "adapter")
        source_splits = validate_input(input_root)
        validate_adapter(adapter_root)
        resume_root = resolve_resume()
        report["input"] = {"handle": INPUT_HANDLE, "manifest_sha256": EXPECTED_INPUT_MANIFEST_SHA256,
                           "files": EXPECTED_FILES}
        report["adapter"] = {"files": EXPECTED_ADAPTER_HASHES}
        save_progress(report)

        import torch

        ensure_package("bitsandbytes", BITSANDBYTES_VERSION)
        # The verified adapter itself declares PEFT 0.22.0.  Loading it with
        # Kaggle's older bundled PEFT merely warns today, but pinning the
        # matching schema prevents silent loss of newer adapter settings.
        ensure_package("peft", PEFT_VERSION)
        if not torch.cuda.is_available() or torch.cuda.get_device_properties(0).total_memory < 15_000_000_000:
            raise RuntimeError("teacher target generation requires one CUDA GPU with at least 15 GB VRAM")
        preflight_nf4_cuda(torch)
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
        quantization = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                          bnb_4bit_use_double_quant=True,
                                          bnb_4bit_compute_dtype=torch.float16)
        torch.cuda.reset_peak_memory_stats(0)
        base = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION,
                                                     quantization_config=quantization,
                                                     device_map={"": 0}, dtype=torch.float16)
        model = PeftModel.from_pretrained(base, str(adapter_root), is_trainable=False).eval()
        report["runtime"] = {"gpu": torch.cuda.get_device_name(0),
                             "vram_bytes": torch.cuda.get_device_properties(0).total_memory,
                             "bitsandbytes": version("bitsandbytes"), "peft": version("peft"),
                             "load_peak_memory_bytes": int(torch.cuda.max_memory_allocated())}
        save_progress(report)

        started = time.monotonic()
        completed: dict[str, list[dict[str, str]]] = {}
        retry_count = 0
        for split in ("train", "dev"):
            rows = load_existing(split, source_splits[split], tokenizer, resume_root)
            if rows:
                atomic_jsonl(OUTPUT / f"{split}.jsonl", rows)
            for source in source_splits[split][len(rows):]:
                # Deliberately pass only the prompt.  Reference completion,
                # answer key and sealed-test material never reach the teacher.
                target, attempts = generate_valid_target(model, tokenizer, source)
                retry_count += attempts - 1
                rows.append(output_row(source, target))
                atomic_jsonl(OUTPUT / f"{split}.jsonl", rows)
                report["progress"] = {"split": split, "completed": len(rows),
                                      "expected": len(source_splits[split]), "retry_count": retry_count}
                save_progress(report)
            completed[split] = rows
        train_groups = {row["group_id"] for row in completed["train"]}
        dev_groups = {row["group_id"] for row in completed["dev"]}
        if len(completed["train"]) != 426 or len(completed["dev"]) != 144 or train_groups & dev_groups:
            raise RuntimeError("teacher target split integrity check failed")
        manifest = {
            "schema": "eristem-history-tutor-distillation-input-v1",
            "teacher": {"model": MODEL, "revision": REVISION,
                        "adapter_sha256": EXPECTED_ADAPTER_HASHES["adapter_model.safetensors"]},
            "source_input": {"handle": INPUT_HANDLE,
                             "manifest_sha256": EXPECTED_INPUT_MANIFEST_SHA256,
                             "files": EXPECTED_FILES},
            "splits": {name: {"groups": len({row["group_id"] for row in rows}),
                               "examples": len(rows)} for name, rows in completed.items()},
            "files": {f"{name}.jsonl": sha256(OUTPUT / f"{name}.jsonl") for name in completed},
            "max_new_tokens": MAX_NEW_TOKENS,
            "answer_keys_included": False, "sealed_test_uploaded": False,
            "student_data_included": False, "runtime_enabled": False,
        }
        atomic_json(MANIFEST, manifest)
        report.update({"status": "completed", "elapsed_seconds": round(time.monotonic() - started, 2),
                       "progress": {"train": 426, "dev": 144},
                       "format_retry_count": retry_count,
                       "peak_gpu_memory_bytes": int(torch.cuda.max_memory_allocated())})
    except Exception as error:
        report.update({"status": "failed", "error_type": type(error).__name__,
                       "error": str(error)[:1000]})
        raise
    finally:
        save_progress(report)


if __name__ == "__main__":
    main()
