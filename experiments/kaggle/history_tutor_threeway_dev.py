"""Three-way, inference-only dev comparison for the history tutor.

The registered 144-row authored development split is evaluated with the same
greedy serving contract by: Qwen3-4B base, its distilled QLoRA student, and
the verified Qwen3-14B QLoRA teacher.  This runner deliberately does not load
answer keys or a sealed test and writes all generated text only to Kaggle's
private working output.
"""
from __future__ import annotations

import gc
import json
import os
import random
import sys
import threading
import time
import traceback
from contextlib import nullcontext
from pathlib import Path
from typing import Any

# The Kaggle bundle keeps this runner and the reviewed paired-evaluation
# utilities side by side.  Add that directory explicitly so direct local
# importlib tests use the identical import contract.
_RUNNER_DIRECTORY = str(Path(__file__).resolve().parent)
if _RUNNER_DIRECTORY not in sys.path:
    sys.path.insert(0, _RUNNER_DIRECTORY)

from history_tutor_qwen14b_paired_dev import (
    ADAPTER_HASHES as TEACHER_HASHES,
    ANSWER_LABEL,
    BITSANDBYTES_VERSION,
    EARLY_STAGES,
    INPUT_HANDLE,
    INPUT_PATH,
    MAX_NEW_TOKENS,
    STAGES,
    TURKISH_MARKERS,
    allowed_mounts,
    batch_model_input,
    decode_generated_tail,
    ensure_bitsandbytes,
    percentile,
    preflight_nf4_cuda,
    required_versions,
    resolve_one,
    sha256,
    validate_dataset,
)

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

STUDENT_MODEL = "Qwen/Qwen3-4B"
STUDENT_REVISION = "1cfa9a7208912126459214e8b04321603b3df60c"
TEACHER_MODEL = "Qwen/Qwen3-14B"
TEACHER_REVISION = "40c069824f4251a91eefaf281ebe4c544efd3e18"
STUDENT_HANDLE = "muhammedcanozyasar/history-tutor-qwen3-4b-distilled-qlora-v1"
TEACHER_HANDLE = "muhammedcanozyasar/history-tutor-qlora-final-adapter-v1"
STUDENT_PATH = Path("/kaggle/input/history-tutor-qwen3-4b-distilled-qlora-v1")
TEACHER_PATH = Path("/kaggle/input/history-tutor-qlora-final-adapter-v1")
OUTPUT = Path("/kaggle/working/threeway-dev-v1/report.json")
INFERENCE_BATCH_SIZE = 4
INTERACTIVE_CASE = "soruyu_anlama"
INTERACTIVE_EXAMPLES = 24
BOOTSTRAP_SAMPLES = 2000
STUDENT_HASHES = {
    "adapter_config.json": "3c062c83ffbc7180255c397128b5ee9a5f092bffbe2095fd4fc58e6db59f5345",
    "adapter_model.safetensors": "ef6d670c2f1f288f33c3a76538421879a52c40808e05444290e2149df3405925",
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
    student_root = resolve_one(allowed_mounts(STUDENT_HANDLE, STUDENT_PATH), tuple(STUDENT_HASHES), "student adapter")
    teacher_root = resolve_one(allowed_mounts(TEACHER_HANDLE, TEACHER_PATH), tuple(TEACHER_HASHES), "teacher adapter")
    manifest, rows = validate_dataset(input_root)
    student_hashes = validate_adapter(student_root, STUDENT_HASHES, STUDENT_MODEL)
    teacher_hashes = validate_adapter(teacher_root, TEACHER_HASHES, TEACHER_MODEL)
    report: dict[str, Any] = {
        "schema": "eristem-history-tutor-threeway-dev-v1", "status": "preflight_passed",
        "training_performed": False, "sealed_test_used": False, "source_completion_used_as_input": False,
        "input_handle": INPUT_HANDLE, "input_manifest_sha256": sha256(input_root / "manifest.json"),
        "dev_sha256": sha256(input_root / "dev.jsonl"), "runner_sha256": sha256(Path(__file__).resolve()),
        "dataset_schema": manifest["schema"],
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
