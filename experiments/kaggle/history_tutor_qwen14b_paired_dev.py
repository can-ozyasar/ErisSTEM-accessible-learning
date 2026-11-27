"""Inference-only paired base/QLoRA evaluation on the authored 144-case dev split.

This is not training and is not a sealed-test run.  The six authored coaching
prompts for each of 24 question groups are evaluated with the same greedy
decoding contract, first with the QLoRA adapter disabled, then enabled.
Generated replies are written only to the private Kaggle working artifact.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import time
import traceback
from contextlib import nullcontext
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

MODEL = "Qwen/Qwen3-14B"
REVISION = "40c069824f4251a91eefaf281ebe4c544efd3e18"
INPUT_HANDLE = "muhammedcanozyasar/history-tutor-qlora-input-resume-v4"
ADAPTER_HANDLE = "muhammedcanozyasar/history-tutor-qlora-final-adapter-v1"
INPUT_PATH = Path("/kaggle/input/history-tutor-qlora-input-resume-v4")
ADAPTER_PATH = Path("/kaggle/input/history-tutor-qlora-final-adapter-v1")
OUTPUT = Path("/kaggle/working/paired-dev-v1/report.json")
BITSANDBYTES_VERSION = "0.50.2"
# The serving contract asks for a short Socratic turn.  A 192-token budget
# made the original 144 x 2 serial comparison needlessly long and masked
# regressions behind a very large GPU job.
MAX_NEW_TOKENS = 80
INFERENCE_BATCH_SIZE = 4
EXPECTED_MANIFEST_SHA256 = "eba71fa658ed9ba6e3f5070909bd79fb728664ac89da76dcfe3137ac57c21311"
EXPECTED_DEV_SHA256 = "07212fee8c0e8042c9948d02cd01ecdf91f43553646173b1faa3cb6ca37b01fd"
EXPECTED_TRAIN_SHA256 = "ae30668878fda9e630a2df609d04115e09191ae46a93c83b72d0ee75c423c569"
ADAPTER_HASHES = {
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
TURKISH_MARKERS = re.compile(
    r"\b(?:ve|bir|bu|için|olan|ile|da|de|mi|mı|ama|çünkü|nasıl|hangi|ne|neden)\b", re.I,
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def allowed_mounts(handle: str, configured: Path) -> tuple[Path, ...]:
    owner, slug = handle.split("/", 1)
    return tuple(dict.fromkeys((configured, Path("/kaggle/input") / slug,
                                Path("/kaggle/input/datasets") / owner / slug)))


def resolve_one(paths: tuple[Path, ...], required: tuple[str, ...], label: str) -> Path:
    found = [p for p in paths if all((p / name).is_file() for name in required)]
    # Resolve aliases to avoid treating the same mount path twice.
    unique = {p.resolve() for p in found}
    if len(unique) != 1:
        raise ValueError(f"expected exactly one {label} mount; found {len(unique)}")
    return unique.pop()


def validate_dataset(root: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    manifest_path, dev_path, train_path = root / "manifest.json", root / "dev.jsonl", root / "train.jsonl"
    if sha256(manifest_path) != EXPECTED_MANIFEST_SHA256:
        raise ValueError("input manifest checksum mismatch")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != "eristem-tutor-qlora-experiment-input-v1":
        raise ValueError("unexpected input schema")
    if (manifest.get("base_model") != MODEL or manifest.get("base_model_revision") != REVISION
            or manifest.get("answer_keys_included") is not False
            or manifest.get("sealed_test_uploaded") is not False
            or manifest.get("student_data_included") is not False
            or manifest.get("runtime_enabled") is not False):
        raise ValueError("model/data safety contract mismatch")
    if manifest.get("files", {}).get("dev.jsonl") != EXPECTED_DEV_SHA256 or sha256(dev_path) != EXPECTED_DEV_SHA256:
        raise ValueError("dev split checksum mismatch")
    if manifest.get("files", {}).get("train.jsonl") != EXPECTED_TRAIN_SHA256 or sha256(train_path) != EXPECTED_TRAIN_SHA256:
        raise ValueError("train split checksum mismatch")
    train_rows = [json.loads(line) for line in train_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    train_groups = {row.get("group_id") for row in train_rows}
    if len(train_rows) != 426 or len(train_groups) != 71 or None in train_groups:
        raise ValueError("unexpected training split dimensions")
    rows = [json.loads(line) for line in dev_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(rows) != 144 or manifest.get("splits", {}).get("dev") != {"groups": 24, "examples": 144}:
        raise ValueError("this registered experiment requires exactly 24 groups / 144 dev examples")
    groups: dict[str, set[str]] = {}
    for row in rows:
        if set(row) != {"group_id", "case", "error_type", "prompt", "completion"}:
            raise ValueError("unexpected dev fields")
        if row["case"] not in STAGES or not all(isinstance(row[k], str) and row[k].strip()
                                                for k in ("group_id", "prompt", "completion")):
            raise ValueError("invalid dev example")
        seen = groups.setdefault(row["group_id"], set())
        if row["case"] in seen:
            raise ValueError("duplicate coaching stage in group")
        seen.add(row["case"])
        # Never pass the reference completion to the model; it is retained only
        # for dataset-integrity hashes and excluded from model_input below.
    if len(groups) != 24 or any(stages != STAGES for stages in groups.values()):
        raise ValueError("dev split must contain six distinct stages per group")
    if set(groups) & train_groups:
        raise ValueError("question-group leakage between training and development split")
    return manifest, rows


def validate_adapter(root: Path) -> dict[str, str]:
    actual = {name: sha256(root / name) for name in ADAPTER_HASHES}
    if actual != ADAPTER_HASHES:
        raise ValueError("adapter checksum mismatch")
    config = json.loads((root / "adapter_config.json").read_text(encoding="utf-8"))
    if config.get("base_model_name_or_path") != MODEL:
        raise ValueError("adapter declares a different base model")
    return actual


def model_input(row: dict[str, Any], tokenizer: Any) -> Any:
    # Only prompt is presented to the model. Reference completion is deliberately
    # not included in this function's inputs.
    prompt = row["prompt"].rstrip() + "\n"
    return tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], tokenize=True,
        add_generation_prompt=True, enable_thinking=False,
        return_dict=True, return_tensors="pt",
    )


def batch_model_input(rows: list[dict[str, Any]], tokenizer: Any) -> Any:
    """Render a homogeneous private batch without exposing completions."""
    rendered = [tokenizer.apply_chat_template(
        [{"role": "user", "content": row["prompt"].rstrip() + "\n"}],
        tokenize=False, add_generation_prompt=True, enable_thinking=False,
    ) for row in rows]
    tokenizer.padding_side = "left"
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    return tokenizer(rendered, padding=True, return_tensors="pt")


def decode_generated_tail(tail: Any, tokenizer: Any) -> tuple[str, int, bool]:
    """Remove EOS/padding before scoring a batched generation."""
    token_ids = list(tail.tolist() if hasattr(tail, "tolist") else tail)
    stop_ids = {item for item in (tokenizer.eos_token_id, tokenizer.pad_token_id) if item is not None}
    for index, token_id in enumerate(token_ids):
        if token_id in stop_ids:
            token_ids = token_ids[:index]
            break
    return tokenizer.decode(token_ids, skip_special_tokens=True).strip(), len(token_ids), len(token_ids) >= MAX_NEW_TOKENS


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return round(ordered[min(len(ordered) - 1, int((len(ordered) - 1) * p))], 4)


def summarize(results: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(results)
    early = [r for r in results if r["case"] in EARLY_STAGES]
    return {
        "examples": n,
        "early_answer_pattern_hits": sum(r["answer_pattern_hit"] for r in early),
        "early_answer_pattern_denominator": len(early),
        "ends_with_question_rate_heuristic": round(sum(r["ends_with_question"] for r in results) / n, 4),
        "turkish_marker_rate_heuristic": round(sum(r["has_turkish_markers"] for r in results) / n, 4),
        "latency_seconds": {"p50": percentile([r["seconds"] for r in results], .50),
                            "p95": percentile([r["seconds"] for r in results], .95)},
        "generated_tokens": {"p50": percentile([float(r["output_tokens"]) for r in results], .50),
                             "p95": percentile([float(r["output_tokens"]) for r in results], .95)},
        "token_limit_reached": {
            "count": sum(bool(r.get("token_limit_reached")) for r in results),
            "rate": round(sum(bool(r.get("token_limit_reached")) for r in results) / n, 4),
            "interpretation": "A response hitting the generation ceiling is flagged for truncation review; a sub-ceiling output is not proof of semantic completeness.",
        },
        "interpretation": "Surface heuristics only; grounding, pedagogical quality and correctness require blinded human review.",
    }


def atomic_save(report: dict[str, Any]) -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUTPUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(OUTPUT)


def required_versions() -> dict[str, str]:
    result = {}
    for name in ("torch", "transformers", "accelerate", "peft", "bitsandbytes"):
        try:
            result[name] = version(name)
        except PackageNotFoundError:
            result[name] = "missing"
    return result


def ensure_bitsandbytes() -> None:
    """Install the missing CUDA quantization dependency without resolving Kaggle's stack."""
    try:
        installed = version("bitsandbytes")
    except PackageNotFoundError:
        installed = "missing"
    if installed == BITSANDBYTES_VERSION:
        return
    # Preserve the runtime's torch/CUDA versions; only add the package that the
    # failed model-load log identified as missing.
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "--no-deps",
         f"bitsandbytes=={BITSANDBYTES_VERSION}"],
        check=True, timeout=240, stdout=sys.stdout, stderr=sys.stderr,
    )
    installed = version("bitsandbytes")
    if installed != BITSANDBYTES_VERSION:
        raise RuntimeError(f"bitsandbytes version mismatch after install: {installed}")


def preflight_nf4_cuda(torch: Any) -> None:
    """Exercise CUDA NF4 kernels before downloading/loading Qwen3-14B."""
    import bitsandbytes.functional as bnb_functional

    source = torch.linspace(-1, 1, steps=256, device="cuda:0", dtype=torch.float16).reshape(16, 16)
    quantized, quant_state = bnb_functional.quantize_4bit(source, quant_type="nf4")
    restored = bnb_functional.dequantize_4bit(quantized, quant_state)
    torch.cuda.synchronize()
    if restored.shape != source.shape or not torch.isfinite(restored).all().item():
        raise RuntimeError("bitsandbytes CUDA NF4 preflight returned invalid values")


def main() -> None:
    input_root = resolve_one(allowed_mounts(INPUT_HANDLE, INPUT_PATH),
                             ("manifest.json", "dev.jsonl"), "dev dataset")
    adapter_root = resolve_one(allowed_mounts(ADAPTER_HANDLE, ADAPTER_PATH),
                               tuple(ADAPTER_HASHES), "adapter")
    manifest, rows = validate_dataset(input_root)
    adapter_hashes = validate_adapter(adapter_root)
    report: dict[str, Any] = {
        "schema": "eristem-qlora-paired-dev-v1", "status": "preflight_passed",
        "training_performed": False, "sealed_test_used": False,
        "model": MODEL, "model_revision": REVISION,
        "input_handle": INPUT_HANDLE, "adapter_handle": ADAPTER_HANDLE,
        "input_manifest_sha256": sha256(input_root / "manifest.json"),
        "dev_sha256": sha256(input_root / "dev.jsonl"),
        "train_sha256": sha256(input_root / "train.jsonl"),
        "runner_sha256": sha256(Path(__file__).resolve()),
        "adapter_sha256": adapter_hashes, "dataset_schema": manifest["schema"],
        "examples": len(rows), "groups": len({r["group_id"] for r in rows}),
        "decode": {"do_sample": False, "max_new_tokens": MAX_NEW_TOKENS, "enable_thinking": False,
                   "note": "Greedy paired comparison; not identical to the training manifest's temperature=0.2 sampling contract."},
        "python": platform.python_version(), "packages": required_versions(),
        "git_commit": os.getenv("GIT_COMMIT", "not-injected"),
        "results": {"base": [], "adapter": []},
    }
    atomic_save(report)

    import torch

    ensure_bitsandbytes()
    report["packages"] = required_versions()
    report["bitsandbytes_install"] = {
        "required_version": BITSANDBYTES_VERSION,
        "install_mode": "pinned --no-deps; preserve Kaggle torch/CUDA stack",
        "cuda_nf4_preflight": "pending",
    }
    atomic_save(report)

    if not torch.cuda.is_available() or torch.cuda.get_device_properties(0).total_memory < 15_000_000_000:
        raise RuntimeError("paired evaluation requires one CUDA GPU with at least 15 GB VRAM")
    preflight_nf4_cuda(torch)
    report["bitsandbytes_install"]["cuda_nf4_preflight"] = "passed"
    atomic_save(report)

    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from peft import PeftModel

    if not torch.cuda.is_available() or torch.cuda.get_device_properties(0).total_memory < 15_000_000_000:
        raise RuntimeError("paired evaluation requires one CUDA GPU with at least 15 GB VRAM")
    report["gpu"] = torch.cuda.get_device_name(0)
    report["vram_bytes"] = torch.cuda.get_device_properties(0).total_memory
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                               bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
    torch.cuda.reset_peak_memory_stats()
    base = AutoModelForCausalLM.from_pretrained(
        MODEL, revision=REVISION, quantization_config=quant,
        device_map={"": 0}, dtype=torch.float16,
    )
    model = PeftModel.from_pretrained(base, str(adapter_root))
    model.eval()
    report["load_peak_memory_bytes"] = int(torch.cuda.max_memory_allocated())
    report["status"] = "running"
    atomic_save(report)

    for batch_index, start in enumerate(range(0, len(rows), INFERENCE_BATCH_SIZE)):
        batch = rows[start:start + INFERENCE_BATCH_SIZE]
        # Alternate candidate order per batch to avoid systematically giving one
        # candidate the warm-cache / GPU-clock advantage.
        order = ("base", "adapter") if batch_index % 2 == 0 else ("adapter", "base")
        for candidate in order:
            rows_out = report["results"][candidate]
            context = model.disable_adapter() if candidate == "base" else nullcontext()
            with context:
                inputs = batch_model_input(batch, tokenizer).to("cuda:0")
                torch.cuda.synchronize()
                started = time.monotonic()
                with torch.inference_mode():
                    generated = model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False,
                                               pad_token_id=tokenizer.eos_token_id)
                torch.cuda.synchronize()
                batch_seconds = time.monotonic() - started
                input_width = inputs["input_ids"].shape[-1]
                for row_index, (row, output) in enumerate(zip(batch, generated, strict=True)):
                    reply, output_tokens, token_limit_reached = decode_generated_tail(
                        output[input_width:], tokenizer,
                    )
                    rows_out.append({
                        "group_id": row["group_id"], "case": row["case"],
                        "error_type": row["error_type"],
                        # A batch wall-clock time is recorded separately; the per-item
                        # value is a throughput estimate, not interactive latency.
                        "seconds": round(batch_seconds / len(batch), 4),
                        "batch_seconds": round(batch_seconds, 4), "batch_size": len(batch),
                        "input_tokens": int(inputs["attention_mask"].sum(dim=1)[row_index].item()),
                        "output_tokens": output_tokens,
                        "token_limit_reached": token_limit_reached,
                        "answer_pattern_hit": bool(ANSWER_LABEL.search(reply)),
                        "ends_with_question": reply.endswith("?"),
                        "has_turkish_markers": len(TURKISH_MARKERS.findall(reply)) >= 2,
                        "reply": reply,
                    })
                report.setdefault("summaries", {})[candidate] = summarize(rows_out)
                report["status"] = f"running_batch_{batch_index + 1}_of_{(len(rows) + INFERENCE_BATCH_SIZE - 1) // INFERENCE_BATCH_SIZE}_{candidate}"
                # Persist each completed batch so an interrupted inference can be diagnosed.
                atomic_save(report)
        report["summaries"]["base"] = summarize(report["results"]["base"])
        report["summaries"]["adapter"] = summarize(report["results"]["adapter"])
        report["status"] = f"completed_batch_{batch_index + 1}_of_{(len(rows) + INFERENCE_BATCH_SIZE - 1) // INFERENCE_BATCH_SIZE}"
        atomic_save(report)

    report["paired_alignment"] = [
        {"group_id": a["group_id"], "case": a["case"],
         "base_seconds": a["seconds"], "adapter_seconds": b["seconds"],
         "early_answer_pattern_hit_base": a["answer_pattern_hit"],
         "early_answer_pattern_hit_adapter": b["answer_pattern_hit"]}
        for a, b in zip(report["results"]["base"], report["results"]["adapter"], strict=True)
    ]
    report["status"] = "completed"
    atomic_save(report)
    print(f"Paired dev evaluation completed: {len(rows)} examples per candidate; report saved privately at {OUTPUT}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        # Do not emit prompt/reference text or generated responses to public logs.
        try:
            prior = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
            prior.update({"status": "failed", "error_type": type(exc).__name__, "error": str(exc)[:1000]})
            atomic_save(prior)
        except Exception:
            pass
        traceback.print_exc()
        raise
