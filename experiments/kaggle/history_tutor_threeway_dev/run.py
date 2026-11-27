"""Three-way, inference-only dev comparison for the history tutor.

The registered 144-row authored development split is evaluated with the same
greedy serving contract by: Qwen3-4B base, its distilled QLoRA student, and
the verified Qwen3-14B QLoRA teacher.  This runner deliberately does not load
answer keys or a sealed test and writes all generated text only to Kaggle's
private working output.
"""
from __future__ import annotations

import gc
import hashlib
import json
import os
import platform
import random
import re
import subprocess
import sys
import threading
import time
import traceback
from contextlib import nullcontext
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

INPUT_HANDLE = "muhammedcanozyasar/history-tutor-qlora-input-resume-v4"
INPUT_PATH = Path("/kaggle/input/history-tutor-qlora-input-resume-v4")
EXPECTED_MANIFEST_SHA256 = "eba71fa658ed9ba6e3f5070909bd79fb728664ac89da76dcfe3137ac57c21311"
EXPECTED_DEV_SHA256 = "07212fee8c0e8042c9948d02cd01ecdf91f43553646173b1faa3cb6ca37b01fd"
EXPECTED_TRAIN_SHA256 = "ae30668878fda9e630a2df609d04115e09191ae46a93c83b72d0ee75c423c569"
BITSANDBYTES_VERSION = "0.50.2"
MAX_NEW_TOKENS = 80
STAGES = {"soruyu_anlama", "hatirlayani_ortaya_cikar", "kanitla_bag_kur", "siki_sina",
          "yanlis_cevabi_duzelt", "dogruyu_pekistir"}
EARLY_STAGES = STAGES - {"dogruyu_pekistir", "yanlis_cevabi_duzelt"}
ANSWER_LABEL = re.compile(
    r"(?:doğru\s+(?:cevap|şık)|cevap\s*:|şık\s*[abcde]\b|\b[abcde]\s*(?:şıkkı|şık|seçeneği)\b|"
    r"cevap\s+[abcde]\b|doğru\s+seçenek\s+[abcde]|yanıt\s*:|sonuç\s*:\s*[abcde]\b)", re.I)
TURKISH_MARKERS = re.compile(r"\b(?:ve|bir|bu|için|olan|ile|da|de|mi|mı|ama|çünkü|nasıl|hangi|ne|neden)\b", re.I)
TEACHER_HASHES = {
    "adapter_config.json": "4315df5700af541a929f22113b16b8a57eacf0b765eb68d23f15c913e358ccbe",
    "adapter_model.safetensors": "05bd6efdf281c51bdf727ed387aeb659e862993142e536f685eda70bf5d89fd1",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def allowed_mounts(handle: str, configured: Path) -> tuple[Path, ...]:
    owner, slug = handle.split("/", 1)
    return tuple(dict.fromkeys((configured, Path("/kaggle/input") / slug,
                                Path("/kaggle/input/datasets") / owner / slug)))


def resolve_one(paths: tuple[Path, ...], required: tuple[str, ...], label: str) -> Path:
    found = {path.resolve() for path in paths if all((path / name).is_file() for name in required)}
    if len(found) != 1:
        raise ValueError(f"expected exactly one {label} mount; found {len(found)}")
    return found.pop()


def validate_dataset(root: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Validate both immutable source hashes and group-level train/dev isolation."""
    manifest_path, dev_path, train_path = root / "manifest.json", root / "dev.jsonl", root / "train.jsonl"
    if sha256(manifest_path) != EXPECTED_MANIFEST_SHA256:
        raise ValueError("input manifest checksum mismatch")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if (manifest.get("schema") != "eristem-tutor-qlora-experiment-input-v1"
            or manifest.get("base_model") != "Qwen/Qwen3-14B"
            or manifest.get("base_model_revision") != "40c069824f4251a91eefaf281ebe4c544efd3e18"
            or manifest.get("answer_keys_included") is not False
            or manifest.get("sealed_test_uploaded") is not False
            or manifest.get("student_data_included") is not False
            or manifest.get("runtime_enabled") is not False):
        raise ValueError("model/data safety contract mismatch")
    if manifest.get("files", {}).get("dev.jsonl") != EXPECTED_DEV_SHA256 or sha256(dev_path) != EXPECTED_DEV_SHA256:
        raise ValueError("development split checksum mismatch")
    if manifest.get("files", {}).get("train.jsonl") != EXPECTED_TRAIN_SHA256 or sha256(train_path) != EXPECTED_TRAIN_SHA256:
        raise ValueError("training split checksum mismatch")
    train_rows = [json.loads(line) for line in train_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    train_groups = {row.get("group_id") for row in train_rows}
    rows = [json.loads(line) for line in dev_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(train_rows) != 426 or len(train_groups) != 71 or None in train_groups:
        raise ValueError("unexpected training split dimensions")
    if len(rows) != 144 or manifest.get("splits", {}).get("dev") != {"groups": 24, "examples": 144}:
        raise ValueError("registered comparison requires exactly 24 groups / 144 dev examples")
    dev_groups: dict[str, set[str]] = {}
    for row in rows:
        if set(row) != {"group_id", "case", "error_type", "prompt", "completion"}:
            raise ValueError("unexpected development fields")
        if row["case"] not in STAGES or not all(isinstance(row[key], str) and row[key].strip()
                                                  for key in ("group_id", "prompt", "completion")):
            raise ValueError("invalid development example")
        cases = dev_groups.setdefault(row["group_id"], set())
        if row["case"] in cases:
            raise ValueError("duplicate coaching stage in development group")
        cases.add(row["case"])
    if len(dev_groups) != 24 or any(cases != STAGES for cases in dev_groups.values()):
        raise ValueError("each development group must contain exactly six stages")
    if set(dev_groups) & train_groups:
        raise ValueError("question-group leakage between training and development splits")
    return manifest, rows


def batch_model_input(rows: list[dict[str, Any]], tokenizer: Any) -> Any:
    # Completion/reference text is intentionally excluded from every model call.
    rendered = [tokenizer.apply_chat_template(
        [{"role": "user", "content": row["prompt"].rstrip() + "\n"}], tokenize=False,
        add_generation_prompt=True, enable_thinking=False) for row in rows]
    tokenizer.padding_side = "left"
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    return tokenizer(rendered, padding=True, return_tensors="pt")


def decode_generated_tail(tail: Any, tokenizer: Any) -> tuple[str, int, bool]:
    token_ids = list(tail.tolist() if hasattr(tail, "tolist") else tail)
    stop_ids = {value for value in (tokenizer.eos_token_id, tokenizer.pad_token_id) if value is not None}
    for index, token_id in enumerate(token_ids):
        if token_id in stop_ids:
            token_ids = token_ids[:index]
            break
    return tokenizer.decode(token_ids, skip_special_tokens=True).strip(), len(token_ids), len(token_ids) >= MAX_NEW_TOKENS


def percentile(values: list[float], percentile_value: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return round(ordered[min(len(ordered) - 1, int((len(ordered) - 1) * percentile_value))], 4)


def required_versions() -> dict[str, str]:
    result = {"python": platform.python_version()}
    for package in ("torch", "transformers", "accelerate", "peft", "bitsandbytes"):
        try:
            result[package] = version(package)
        except PackageNotFoundError:
            result[package] = "missing"
    return result


def ensure_bitsandbytes() -> None:
    try:
        installed = version("bitsandbytes")
    except PackageNotFoundError:
        installed = "missing"
    if installed != BITSANDBYTES_VERSION:
        subprocess.run([sys.executable, "-m", "pip", "install", "--no-deps",
                        f"bitsandbytes=={BITSANDBYTES_VERSION}"], check=True, timeout=240,
                       stdout=sys.stdout, stderr=sys.stderr)
        if version("bitsandbytes") != BITSANDBYTES_VERSION:
            raise RuntimeError("bitsandbytes version mismatch after pinned install")


def preflight_nf4_cuda(torch: Any) -> None:
    import bitsandbytes.functional as bnb_functional
    source = torch.linspace(-1, 1, steps=256, device="cuda:0", dtype=torch.float16).reshape(16, 16)
    quantized, state = bnb_functional.quantize_4bit(source, quant_type="nf4")
    restored = bnb_functional.dequantize_4bit(quantized, state)
    torch.cuda.synchronize()
    if restored.shape != source.shape or not torch.isfinite(restored).all().item():
        raise RuntimeError("bitsandbytes CUDA NF4 preflight returned invalid values")

STUDENT_MODEL = "Qwen/Qwen3-4B"
STUDENT_REVISION = "1cfa9a7208912126459214e8b04321603b3df60c"
TEACHER_MODEL = "Qwen/Qwen3-14B"
TEACHER_REVISION = "40c069824f4251a91eefaf281ebe4c544efd3e18"
STUDENT_HANDLE = "muhammedcanozyasar/history-tutor-qwen3-4b-distilled-qlora-v1"
TEACHER_HANDLE = "muhammedcanozyasar/history-tutor-qlora-final-adapter-v1"
DISTILLATION_HANDLE = "muhammedcanozyasar/history-tutor-distillation-input-v1"
STUDENT_PATH = Path("/kaggle/input/history-tutor-qwen3-4b-distilled-qlora-v1")
TEACHER_PATH = Path("/kaggle/input/history-tutor-qlora-final-adapter-v1")
DISTILLATION_PATH = Path("/kaggle/input/history-tutor-distillation-input-v1")
OUTPUT = Path("/kaggle/working/threeway-dev-v1/report.json")
INFERENCE_BATCH_SIZE = 4
INTERACTIVE_CASE = "soruyu_anlama"
INTERACTIVE_EXAMPLES = 24
BOOTSTRAP_SAMPLES = 2000
STUDENT_HASHES = {
    "adapter_config.json": "3c062c83ffbc7180255c397128b5ee9a5f092bffbe2095fd4fc58e6db59f5345",
    "adapter_model.safetensors": "ef6d670c2f1f288f33c3a76538421879a52c40808e05444290e2149df3405925",
}
EXPECTED_STUDENT_ARTIFACT_MANIFEST_SHA256 = "7bf2acd51b8b90804504f0c44fb86bf6551a81863ff66adcfa6c70e4777a73d0"
EXPECTED_DISTILLATION_MANIFEST_SHA256 = "45744a0138ef857a032c09ff03dd1f671507ee898ae9d3ac729de78b9972a39f"
EXPECTED_DISTILLATION_FILES = {
    "train.jsonl": "e38c6841efec0de836e22694145b122e8ee622073a6fc0b2430e2c1dcc46f2cf",
    "dev.jsonl": "51431f9f5331c9bb5a21889f5bcd21cf282a8787cbeb571c1ae3b4791c61da0d",
}


def atomic_save(report: dict[str, Any]) -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(".tmp")
    temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(OUTPUT)


def validate_adapter(root: Path, expected: dict[str, str], model: str) -> dict[str, str]:
    actual = {name: sha256(root / name) for name in expected}
    if actual != expected:
        raise ValueError("adapter checksum mismatch")
    config = json.loads((root / "adapter_config.json").read_text(encoding="utf-8"))
    if config.get("base_model_name_or_path") != model:
        raise ValueError("adapter declares a different base model")
    return actual


def validate_student_training_provenance(student_root: Path, distillation_root: Path,
                                         source_dev_groups: set[str]) -> dict[str, Any]:
    """Bind the adapter to a train-only target set disjoint from evaluation groups."""
    artifact_path = student_root / "artifact_manifest.json"
    if sha256(artifact_path) != EXPECTED_STUDENT_ARTIFACT_MANIFEST_SHA256:
        raise ValueError("student artifact manifest checksum mismatch")
    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    if (artifact.get("schema") != "eristem-private-llm-artifact-v1"
            or artifact.get("kind") != "distilled-qlora-student"
            or artifact.get("base_model") != STUDENT_MODEL
            or artifact.get("base_model_revision") != STUDENT_REVISION
            or artifact.get("student_adapter_sha256") != STUDENT_HASHES["adapter_model.safetensors"]
            or artifact.get("teacher_adapter_sha256") != TEACHER_HASHES["adapter_model.safetensors"]
            or artifact.get("training_input_manifest_sha256") != EXPECTED_DISTILLATION_MANIFEST_SHA256):
        raise ValueError("student adapter provenance contract mismatch")

    manifest_path = distillation_root / "manifest.json"
    if sha256(manifest_path) != EXPECTED_DISTILLATION_MANIFEST_SHA256:
        raise ValueError("distillation manifest checksum mismatch")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if (manifest.get("schema") != "eristem-history-tutor-distillation-input-v1"
            or manifest.get("source_input", {}).get("manifest_sha256") != EXPECTED_MANIFEST_SHA256
            or manifest.get("source_input", {}).get("files") != {"train.jsonl": EXPECTED_TRAIN_SHA256,
                                                                      "dev.jsonl": EXPECTED_DEV_SHA256}
            or manifest.get("teacher", {}).get("adapter_sha256") != TEACHER_HASHES["adapter_model.safetensors"]
            or manifest.get("answer_keys_included") is not False
            or manifest.get("sealed_test_uploaded") is not False
            or manifest.get("student_data_included") is not False):
        raise ValueError("distillation input safety contract mismatch")
    parsed: dict[str, list[dict[str, Any]]] = {}
    for split, expected_sha in EXPECTED_DISTILLATION_FILES.items():
        path = distillation_root / split
        if manifest.get("files", {}).get(split) != expected_sha or sha256(path) != expected_sha:
            raise ValueError(f"distillation split checksum mismatch: {split}")
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        if any(set(row) != {"group_id", "case", "error_type", "prompt", "completion"} for row in rows):
            raise ValueError("unexpected distillation target fields")
        parsed[split] = rows
    train_groups = {row["group_id"] for row in parsed["train.jsonl"]}
    dev_groups = {row["group_id"] for row in parsed["dev.jsonl"]}
    if (len(parsed["train.jsonl"]) != 426 or len(train_groups) != 71
            or len(parsed["dev.jsonl"]) != 144 or len(dev_groups) != 24
            or train_groups & dev_groups or train_groups & source_dev_groups
            or dev_groups != source_dev_groups):
        raise ValueError("distillation train/dev group-isolation check failed")
    return {"student_artifact_manifest_sha256": sha256(artifact_path),
            "distillation_input_manifest_sha256": sha256(manifest_path),
            "student_training_groups": len(train_groups), "evaluation_groups": len(source_dev_groups),
            "student_training_evaluation_group_overlap": 0,
            "answer_keys_included": False, "sealed_test_uploaded": False}


def metric_row(row: dict[str, Any], reply: str, seconds: float, batch_seconds: float,
               batch_size: int, input_tokens: int, output_tokens: int, limit: bool) -> dict[str, Any]:
    return {
        "group_id": row["group_id"], "case": row["case"], "error_type": row["error_type"],
        "seconds": round(seconds, 4), "batch_seconds": round(batch_seconds, 4),
        "batch_size": batch_size, "input_tokens": input_tokens, "output_tokens": output_tokens,
        "token_limit_reached": limit, "answer_pattern_hit": bool(ANSWER_LABEL.search(reply)),
        "ends_with_question": reply.endswith("?"),
        "has_turkish_markers": len(TURKISH_MARKERS.findall(reply)) >= 2,
        "reply": reply,
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    if not rows:
        return {"examples": 0}
    early = [item for item in rows if item["case"] in EARLY_STAGES]
    return {
        "examples": len(rows),
        "early_answer_pattern_hits": sum(item["answer_pattern_hit"] for item in early),
        "early_answer_pattern_denominator": len(early),
        "early_answer_pattern_rate_heuristic": round(sum(item["answer_pattern_hit"] for item in early) / len(early), 4),
        "ends_with_question_rate_heuristic": round(sum(item["ends_with_question"] for item in rows) / len(rows), 4),
        "turkish_marker_rate_heuristic": round(sum(item["has_turkish_markers"] for item in rows) / len(rows), 4),
        "batch_amortized_seconds": {"p50": percentile([item["seconds"] for item in rows], .50),
                                    "p95": percentile([item["seconds"] for item in rows], .95)},
        "generated_tokens": {"p50": percentile([float(item["output_tokens"]) for item in rows], .50),
                             "p95": percentile([float(item["output_tokens"]) for item in rows], .95)},
        "token_limit_reached": {"count": sum(item["token_limit_reached"] for item in rows),
                                "rate": round(sum(item["token_limit_reached"] for item in rows) / len(rows), 4)},
        "interpretation": "Davranış etiketleri yüzeysel sezgisellerdir; olgusal doğruluk ve pedagojik kalite için kör insan rubriği gerekir.",
    }


def bootstrap_rate_delta(left: list[dict[str, Any]], right: list[dict[str, Any]], field: str) -> dict[str, Any]:
    """Paired bootstrap CI, ordered rows must share the same source example."""
    if len(left) != len(right) or any((a["group_id"], a["case"]) != (b["group_id"], b["case"])
                                      for a, b in zip(left, right, strict=True)):
        raise ValueError("paired comparison requires aligned rows")
    values = [int(a[field]) - int(b[field]) for a, b in zip(left, right, strict=True)]
    rng = random.Random(20261127)
    samples = sorted(sum(values[rng.randrange(len(values))] for _ in values) / len(values)
                     for _ in range(BOOTSTRAP_SAMPLES))
    return {"student_minus_teacher": round(sum(values) / len(values), 4),
            "bootstrap_samples": BOOTSTRAP_SAMPLES,
            "ci95": [round(samples[int(.025 * (BOOTSTRAP_SAMPLES - 1))], 4),
                     round(samples[int(.975 * (BOOTSTRAP_SAMPLES - 1))], 4)]}


def generate_batch(model: Any, tokenizer: Any, rows: list[dict[str, Any]], torch: Any) -> list[dict[str, Any]]:
    inputs = batch_model_input(rows, tokenizer).to("cuda:0")
    torch.cuda.synchronize()
    started = time.monotonic()
    with torch.inference_mode():
        generated = model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False,
                                   pad_token_id=tokenizer.eos_token_id)
    torch.cuda.synchronize()
    seconds = time.monotonic() - started
    width = inputs["input_ids"].shape[-1]
    output_rows = []
    for index, (row, output) in enumerate(zip(rows, generated, strict=True)):
        reply, output_tokens, limit = decode_generated_tail(output[width:], tokenizer)
        output_rows.append(metric_row(
            row, reply, seconds / len(rows), seconds, len(rows),
            int(inputs["attention_mask"].sum(dim=1)[index].item()), output_tokens, limit,
        ))
    return output_rows


def interactive_latency(model: Any, tokenizer: Any, rows: list[dict[str, Any]], torch: Any) -> list[dict[str, Any]]:
    """Measure true time-to-first-token through TextIteratorStreamer, one prompt at a time."""
    from transformers import TextIteratorStreamer

    results = []
    for row in rows:
        rendered = tokenizer.apply_chat_template(
            [{"role": "user", "content": row["prompt"].rstrip() + "\n"}], tokenize=False,
            add_generation_prompt=True, enable_thinking=False,
        )
        inputs = tokenizer(rendered, return_tensors="pt").to("cuda:0")
        streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True, timeout=180.0)
        started = time.monotonic()
        worker = threading.Thread(target=model.generate, kwargs={
            **inputs, "streamer": streamer, "max_new_tokens": MAX_NEW_TOKENS,
            "do_sample": False, "pad_token_id": tokenizer.eos_token_id,
        })
        worker.start()
        chunks, first = [], None
        for text in streamer:
            if first is None and text:
                first = time.monotonic()
            chunks.append(text)
        worker.join(timeout=5)
        torch.cuda.synchronize()
        finished = time.monotonic()
        if worker.is_alive():
            raise RuntimeError("generation worker did not exit")
        results.append({"group_id": row["group_id"], "case": row["case"],
                        "first_token_seconds": round((first or finished) - started, 4),
                        "full_response_seconds": round(finished - started, 4),
                        "received_nonempty_first_chunk": first is not None,
                        "reply": "".join(chunks).strip()})
    return results


def interactive_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {"examples": len(rows), "selection": f"one {INTERACTIVE_CASE} example per dev group",
            "first_token_seconds": {"p50": percentile([item["first_token_seconds"] for item in rows], .50),
                                    "p95": percentile([item["first_token_seconds"] for item in rows], .95)},
            "full_response_seconds": {"p50": percentile([item["full_response_seconds"] for item in rows], .50),
                                      "p95": percentile([item["full_response_seconds"] for item in rows], .95)},
            "all_streams_returned_text": all(item["received_nonempty_first_chunk"] for item in rows)}


def evaluate_pair(name_base: str, name_adapter: str, model: Any, tokenizer: Any, rows: list[dict[str, Any]],
                  report: dict[str, Any], torch: Any) -> None:
    batches = list(range(0, len(rows), INFERENCE_BATCH_SIZE))
    for batch_index, start in enumerate(batches):
        batch = rows[start:start + INFERENCE_BATCH_SIZE]
        # Alternating order avoids systematically assigning warmed GPU clocks to one candidate.
        order = ((name_base, model.disable_adapter()), (name_adapter, nullcontext()))
        if batch_index % 2:
            order = tuple(reversed(order))
        for name, context in order:
            with context:
                report["results"][name].extend(generate_batch(model, tokenizer, batch, torch))
            report["summaries"][name] = summarize(report["results"][name])
            report["status"] = f"running_{name}_batch_{batch_index + 1}_of_{len(batches)}"
            atomic_save(report)
    interactive = [row for row in rows if row["case"] == INTERACTIVE_CASE]
    if len(interactive) != INTERACTIVE_EXAMPLES:
        raise ValueError("interactive subset must contain one row from each dev group")
    for name, context in ((name_base, model.disable_adapter()), (name_adapter, nullcontext())):
        with context:
            report["interactive"][name] = interactive_latency(model, tokenizer, interactive, torch)
        report["interactive_summaries"][name] = interactive_summary(report["interactive"][name])
        report["status"] = f"completed_interactive_{name}"
        atomic_save(report)


def load_pair(model_id: str, revision: str, adapter_root: Path, torch: Any) -> tuple[Any, Any]:
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                               bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
    base = AutoModelForCausalLM.from_pretrained(model_id, revision=revision, quantization_config=quant,
                                                device_map={"": 0}, dtype=torch.float16)
    model = PeftModel.from_pretrained(base, str(adapter_root))
    model.eval()
    return model, tokenizer


def main() -> None:
    input_root = resolve_one(allowed_mounts(INPUT_HANDLE, INPUT_PATH), ("manifest.json", "dev.jsonl"), "dev dataset")
    student_root = resolve_one(allowed_mounts(STUDENT_HANDLE, STUDENT_PATH),
                               (*STUDENT_HASHES, "artifact_manifest.json"), "student adapter")
    teacher_root = resolve_one(allowed_mounts(TEACHER_HANDLE, TEACHER_PATH), tuple(TEACHER_HASHES), "teacher adapter")
    distillation_root = resolve_one(allowed_mounts(DISTILLATION_HANDLE, DISTILLATION_PATH),
                                   ("manifest.json", "train.jsonl", "dev.jsonl"), "distillation input")
    manifest, rows = validate_dataset(input_root)
    student_hashes = validate_adapter(student_root, STUDENT_HASHES, STUDENT_MODEL)
    teacher_hashes = validate_adapter(teacher_root, TEACHER_HASHES, TEACHER_MODEL)
    provenance = validate_student_training_provenance(
        student_root, distillation_root, {row["group_id"] for row in rows},
    )
    report: dict[str, Any] = {
        "schema": "eristem-history-tutor-threeway-dev-v1", "status": "preflight_passed",
        "training_performed": False, "sealed_test_used": False, "source_completion_used_as_input": False,
        "input_handle": INPUT_HANDLE, "input_manifest_sha256": sha256(input_root / "manifest.json"),
        "dev_sha256": sha256(input_root / "dev.jsonl"), "runner_sha256": sha256(Path(__file__).resolve()),
        "dataset_schema": manifest["schema"],
        "data_isolation": provenance,
        "candidates": {"base_4b": {"model": STUDENT_MODEL, "revision": STUDENT_REVISION},
                       "distilled_4b": {"model": STUDENT_MODEL, "revision": STUDENT_REVISION, "adapter": student_hashes},
                       "teacher_14b": {"model": TEACHER_MODEL, "revision": TEACHER_REVISION, "adapter": teacher_hashes}},
        "decode": {"do_sample": False, "max_new_tokens": MAX_NEW_TOKENS, "enable_thinking": False,
                   "batch_size": INFERENCE_BATCH_SIZE},
        "interactive_protocol": {"subset_case": INTERACTIVE_CASE, "expected_examples": INTERACTIVE_EXAMPLES,
                                 "method": "TextIteratorStreamer; one prompt at a time; true first nonempty streamed chunk"},
        "packages": required_versions(), "results": {"base_4b": [], "distilled_4b": [], "teacher_14b": []},
        "summaries": {}, "interactive": {}, "interactive_summaries": {}, "gpu_memory": {},
    }
    atomic_save(report)

    import torch
    ensure_bitsandbytes()
    if not torch.cuda.is_available() or torch.cuda.get_device_properties(0).total_memory < 15_000_000_000:
        raise RuntimeError("comparison requires one CUDA GPU with at least 15 GB VRAM")
    preflight_nf4_cuda(torch)
    report.update({"packages": required_versions(), "gpu": torch.cuda.get_device_name(0),
                   "vram_bytes": torch.cuda.get_device_properties(0).total_memory,
                   "bitsandbytes": {"version": BITSANDBYTES_VERSION, "cuda_nf4_preflight": "passed"}})
    atomic_save(report)

    torch.cuda.reset_peak_memory_stats()
    student, tokenizer = load_pair(STUDENT_MODEL, STUDENT_REVISION, student_root, torch)
    report["gpu_memory"]["4b_pair_load_peak_bytes"] = int(torch.cuda.max_memory_allocated())
    report["status"] = "running_4b_pair"
    atomic_save(report)
    evaluate_pair("base_4b", "distilled_4b", student, tokenizer, rows, report, torch)
    report["gpu_memory"]["4b_pair_peak_bytes"] = int(torch.cuda.max_memory_allocated())
    del student, tokenizer
    gc.collect(); torch.cuda.empty_cache(); torch.cuda.synchronize()

    torch.cuda.reset_peak_memory_stats()
    teacher, tokenizer = load_pair(TEACHER_MODEL, TEACHER_REVISION, teacher_root, torch)
    report["gpu_memory"]["14b_teacher_load_peak_bytes"] = int(torch.cuda.max_memory_allocated())
    report["status"] = "running_14b_teacher"
    atomic_save(report)
    # Teacher is already the adapter behavior; evaluate once, with no base-14B duplicate.
    for start in range(0, len(rows), INFERENCE_BATCH_SIZE):
        batch = rows[start:start + INFERENCE_BATCH_SIZE]
        report["results"]["teacher_14b"].extend(generate_batch(teacher, tokenizer, batch, torch))
        report["summaries"]["teacher_14b"] = summarize(report["results"]["teacher_14b"])
        report["status"] = f"running_teacher_14b_batch_{start // INFERENCE_BATCH_SIZE + 1}_of_{(len(rows) + INFERENCE_BATCH_SIZE - 1) // INFERENCE_BATCH_SIZE}"
        atomic_save(report)
    interactive = [row for row in rows if row["case"] == INTERACTIVE_CASE]
    report["interactive"]["teacher_14b"] = interactive_latency(teacher, tokenizer, interactive, torch)
    report["interactive_summaries"]["teacher_14b"] = interactive_summary(report["interactive"]["teacher_14b"])
    report["gpu_memory"]["14b_teacher_peak_bytes"] = int(torch.cuda.max_memory_allocated())

    report["paired_deltas"] = {
        "distilled_4b_vs_teacher_14b": {
            "answer_pattern_hit": bootstrap_rate_delta(report["results"]["distilled_4b"], report["results"]["teacher_14b"], "answer_pattern_hit"),
            "ends_with_question": bootstrap_rate_delta(report["results"]["distilled_4b"], report["results"]["teacher_14b"], "ends_with_question"),
        },
        "distilled_4b_vs_base_4b": {
            "answer_pattern_hit": bootstrap_rate_delta(report["results"]["distilled_4b"], report["results"]["base_4b"], "answer_pattern_hit"),
            "ends_with_question": bootstrap_rate_delta(report["results"]["distilled_4b"], report["results"]["base_4b"], "ends_with_question"),
        },
    }
    report["limitations"] = [
        "Bu açık geliştirme kümesi damıtma eğitim girdisinin geliştirme bölümüyle aynı soru gruplarından gelir; genel performans veya sınav doğruluğu iddiası değildir.",
        "Sezgisel metrikler cevap doğruluğunu, kanıt temelliliğini veya pedagojik kaliteyi ölçmez; sonuç seçimi için kör insan rubriği zorunludur.",
        "Toplu çalışma süreleri throughput göstergesidir; etkileşimli gecikme ayrı streamer protokolüyle raporlanır.",
    ]
    report["status"] = "completed"
    atomic_save(report)
    print("Three-way development comparison completed; private report saved at", OUTPUT)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        try:
            prior = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
            prior.update({"status": "failed", "error_type": type(exc).__name__, "error": str(exc)[:1000]})
            atomic_save(prior)
        except Exception:
            pass
        traceback.print_exc()
        raise
