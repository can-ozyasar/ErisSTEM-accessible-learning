#!/usr/bin/env python3
"""
Fair, same-machine local CPU benchmark for ErişSTEM BERTurk 110M ONNX INT8 intent router.
Measures true RSS RAM delta, single-query latency (p50/p95/p99 ms), and threshold-calibrated
accuracy / Macro-F1 / false_actions on test_heldout (519) and test_hard_freeform (23).
"""

from __future__ import annotations

import json
import os
import platform
import time
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "apps/desktop/models/intent-router"
DATA_DIR = ROOT / "experiments/intent_router/data"
OUT_PATH = ROOT / "reports/intent_router_local_cpu_fair.json"


def rss_mb() -> float:
    with open("/proc/self/status", "r", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("VmRSS:"):
                return round(int(line.split()[1]) / 1024.0, 2)
    return 0.0


def cpu_brand() -> str:
    try:
        with open("/proc/cpuinfo", "r", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def macro_f1(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    classes = np.unique(np.concatenate([y_true, y_pred]))
    f1s = []
    for c in classes:
        tp = int(np.sum((y_true == c) & (y_pred == c)))
        fp = int(np.sum((y_true != c) & (y_pred == c)))
        fn = int(np.sum((y_true == c) & (y_pred != c)))
        denom = 2 * tp + fp + fn
        f1s.append((2 * tp / denom) if denom > 0 else 0.0)
    return float(np.mean(f1s)) if f1s else 0.0


def eval_threshold(probs: np.ndarray, y_true: np.ndarray, none_id: int, th: float) -> dict[str, Any]:
    pred_ids = np.argmax(probs, axis=1)
    max_p = np.max(probs, axis=1)
    final = np.where((pred_ids != none_id) & (max_p < th), none_id, pred_ids)
    none_mask = y_true == none_id
    pos_mask = ~none_mask
    n_none = int(np.sum(none_mask))
    false_actions = int(np.sum(final[none_mask] != none_id)) if n_none else 0
    abstain_ok = int(np.sum(final[none_mask] == none_id)) if n_none else 0
    return {
        "threshold": round(th, 2),
        "accuracy": round(float(np.mean(final == y_true)), 4),
        "positive_accuracy": round(float(np.mean(final[pos_mask] == y_true[pos_mask])), 4),
        "macro_f1": round(macro_f1(y_true, final), 4),
        "abstain_ok": f"{abstain_ok}/{n_none}",
        "false_actions": false_actions,
    }


def main() -> None:
    meta = json.loads((MODEL_DIR / "router_meta.json").read_text(encoding="utf-8"))
    none_id = int(meta["none_id"])
    id2label = {int(k): v for k, v in meta["id2label"].items()}

    heldout = load_jsonl(DATA_DIR / "test_heldout.jsonl")
    hard = load_jsonl(DATA_DIR / "test_hard_freeform.jsonl")

    rss_before = rss_mb()
    t_load = time.perf_counter()
    tokenizer = Tokenizer.from_file(str(MODEL_DIR / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=64)

    sess_opts = ort.SessionOptions()
    sess_opts.intra_op_num_threads = min(4, os.cpu_count() or 4)
    sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    sess = ort.InferenceSession(str(MODEL_DIR / "model_int8.onnx"), sess_options=sess_opts, providers=["CPUExecutionProvider"])
    load_ms = round((time.perf_counter() - t_load) * 1000.0, 1)

    def run_set(rows: list[dict[str, Any]]) -> tuple[np.ndarray, list[float]]:
        probs_list = []
        lats = []
        for r in rows:
            t0 = time.perf_counter()
            enc = tokenizer.encode(r["input"])
            ids = np.array([enc.ids], dtype=np.int64)
            mask = np.array([enc.attention_mask], dtype=np.int64)
            logits = sess.run(["logits"], {"input_ids": ids, "attention_mask": mask})[0]
            lats.append((time.perf_counter() - t0) * 1000.0)
            ex = np.exp(logits - np.max(logits, axis=-1, keepdims=True))
            probs_list.append(ex / np.sum(ex, axis=-1, keepdims=True))
        return np.concatenate(probs_list, axis=0), lats

    # Warmup
    _ = run_set(hard[:5])
    rss_after = rss_mb()

    held_probs, held_lats = run_set(heldout)
    hard_probs, hard_lats = run_set(hard)

    held_y = np.array([int(r["label_id"]) for r in heldout])
    hard_y = np.array([int(r["label_id"]) for r in hard])
    all_lats = np.array(held_lats + hard_lats)

    sweep = []
    for th in [0.35, 0.45, 0.55, 0.60, 0.65, 0.70, 0.75]:
        sweep.append({
            "threshold": th,
            "heldout": eval_threshold(held_probs, held_y, none_id, th),
            "hard_freeform": eval_threshold(hard_probs, hard_y, none_id, th),
        })

    # Inspect hard_freeform predictions at th=0.60
    hard_details = []
    for i, r in enumerate(hard):
        pid = int(np.argmax(hard_probs[i]))
        conf = float(np.max(hard_probs[i]))
        pred = id2label[none_id] if (pid != none_id and conf < 0.60) else id2label[pid]
        hard_details.append({
            "screen": r["screen"],
            "text": r["text"],
            "expect": r["label"],
            "pred": pred,
            "conf": round(conf, 3),
            "ok": pred == r["label"],
        })

    report = {
        "machine": {
            "cpu": cpu_brand(),
            "logical_cores": os.cpu_count(),
            "ort_threads": sess_opts.intra_op_num_threads,
            "onnxruntime_version": ort.__version__,
        },
        "model": {
            "path": str(MODEL_DIR.relative_to(ROOT)),
            "disk_mb": round((MODEL_DIR / "model_int8.onnx").stat().st_size / (1024 * 1024), 2),
            "load_ms": load_ms,
            "rss_before_mb": rss_before,
            "rss_after_mb": rss_after,
            "rss_delta_mb": round(rss_after - rss_before, 2),
        },
        "latency_ms_local_cpu": {
            "samples": int(all_lats.size),
            "mean": round(float(np.mean(all_lats)), 2),
            "p50": round(float(np.percentile(all_lats, 50)), 2),
            "p95": round(float(np.percentile(all_lats, 95)), 2),
            "p99": round(float(np.percentile(all_lats, 99)), 2),
        },
        "threshold_sweep": sweep,
        "hard_freeform_at_0_60": hard_details,
    }
    OUT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "cpu": report["machine"]["cpu"],
        "disk_mb": report["model"]["disk_mb"],
        "rss_delta_mb": report["model"]["rss_delta_mb"],
        "load_ms": report["model"]["load_ms"],
        "latency_ms": report["latency_ms_local_cpu"],
    }, ensure_ascii=False, indent=2))
    print("\nThreshold sweep:")
    for row in sweep:
        h = row["heldout"]
        f = row["hard_freeform"]
        print(f"  th={row['threshold']:.2f} | heldout={h['accuracy']*100:.2f}% (F1={h['macro_f1']:.4f}, abstain={h['abstain_ok']}, FA={h['false_actions']}) | hard={f['accuracy']*100:.2f}% (abstain={f['abstain_ok']}, FA={f['false_actions']})")


if __name__ == "__main__":
    main()
