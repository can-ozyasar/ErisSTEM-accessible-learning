#!/usr/bin/env python3
"""
Kaggle T4 Head-to-Head Intent Router Benchmark for ErişSTEM:
  Model A: BERTurk (dbmdz/bert-base-turkish-cased, 110M) -> Fine-tuned + ONNX Dynamic INT8
  Model B: Yerli TÜBİTAK BİLGEM (BILGEM-AI/Bilge-embedding-1B) -> LoRA + Mean-Pool Classifier

Measures on identical, leak-free Turkish splits (test_heldout=509, test_hard_freeform=23):
  - Top-1 Accuracy & Macro-F1
  - Abstain (`none`) recall & False Actions (false positives on ambient/negated speech)
  - Calibrated confidence threshold tuning (minimizing false actions to 0)
  - Disk size (MB) & CPU single-query latency (p50 / p95 ms)
"""

from __future__ import annotations

import argparse
import gc
import inspect
import json
import os
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import accuracy_score, f1_score
from torch.utils.data import DataLoader, Dataset
from transformers import AutoConfig, AutoModel, AutoModelForSequenceClassification, AutoTokenizer, get_cosine_schedule_with_warmup


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


class IntentDataset(Dataset):
    def __init__(self, rows: list[dict[str, Any]], tokenizer: Any, max_len: int = 64) -> None:
        self.rows = rows
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, idx: int) -> dict[str, Any]:
        row = self.rows[idx]
        enc = self.tokenizer(
            row["input"],
            truncation=True,
            max_length=self.max_len,
            padding="max_length",
            return_tensors="pt",
        )
        return {
            "input_ids": enc["input_ids"].squeeze(0),
            "attention_mask": enc["attention_mask"].squeeze(0),
            "labels": torch.tensor(row["label_id"], dtype=torch.long),
        }


def compute_metrics_with_threshold(
    probs: np.ndarray,
    y_true: np.ndarray,
    none_id: int,
    threshold: float,
) -> dict[str, Any]:
    pred_ids = np.argmax(probs, axis=1)
    max_probs = np.max(probs, axis=1)
    final_preds = np.where((pred_ids != none_id) & (max_probs < threshold), none_id, pred_ids)

    acc = float(accuracy_score(y_true, final_preds))
    macro_f1 = float(f1_score(y_true, final_preds, average="macro", zero_division=0))

    none_mask = y_true == none_id
    pos_mask = ~none_mask
    n_none = int(np.sum(none_mask))
    n_pos = int(np.sum(pos_mask))
    false_actions = int(np.sum(final_preds[none_mask] != none_id)) if n_none else 0
    abstain_correct = int(np.sum(final_preds[none_mask] == none_id)) if n_none else 0
    pos_acc = float(np.mean(final_preds[pos_mask] == y_true[pos_mask])) if n_pos else 0.0

    return {
        "threshold": round(threshold, 2),
        "accuracy": round(acc, 4),
        "positive_accuracy": round(pos_acc, 4),
        "macro_f1": round(macro_f1, 4),
        "abstain_ok": f"{abstain_correct}/{n_none}",
        "false_actions": false_actions,
    }


def tune_threshold(val_probs: np.ndarray, val_y: np.ndarray, none_id: int) -> float:
    best_th = 0.55
    best_key = (-1, -1.0)
    for th in np.linspace(0.35, 0.90, 23):
        m = compute_metrics_with_threshold(val_probs, val_y, none_id, float(th))
        # Prioritize zero false actions, then highest overall accuracy
        key = (1 if m["false_actions"] == 0 else -m["false_actions"], m["accuracy"])
        if key > best_key:
            best_key = key
            best_th = float(th)
    return round(best_th, 2)


@torch.no_grad()
def predict_probs_torch(model: nn.Module, loader: DataLoader, device: torch.device, is_custom: bool = False) -> np.ndarray:
    model.eval()
    all_probs = []
    for batch in loader:
        input_ids = batch["input_ids"].to(device)
        attention_mask = batch["attention_mask"].to(device)
        with torch.amp.autocast("cuda", enabled=(device.type == "cuda")):
            out = model(input_ids=input_ids, attention_mask=attention_mask)
            logits = out if is_custom else out.logits
        probs = torch.softmax(logits.float(), dim=-1).cpu().numpy()
        all_probs.append(probs)
    return np.concatenate(all_probs, axis=0)


def train_and_eval_berturk(
    data_dir: Path,
    out_dir: Path,
    meta: dict[str, Any],
    device: torch.device,
    epochs: int = 6,
    batch_size: int = 32,
) -> dict[str, Any]:
    model_name = "dbmdz/bert-base-turkish-cased"
    print(f"\n=== [Model A] Training {model_name} ===")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=meta["num_labels"],
        id2label={int(k): v for k, v in meta["id2label"].items()},
        label2id=meta["label2id"],
    ).to(device)

    train_rows = load_jsonl(data_dir / "train.jsonl")
    val_rows = load_jsonl(data_dir / "val.jsonl")
    heldout_rows = load_jsonl(data_dir / "test_heldout.jsonl")
    hard_rows = load_jsonl(data_dir / "test_hard_freeform.jsonl")

    train_loader = DataLoader(IntentDataset(train_rows, tokenizer), batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(IntentDataset(val_rows, tokenizer), batch_size=64, shuffle=False)
    heldout_loader = DataLoader(IntentDataset(heldout_rows, tokenizer), batch_size=64, shuffle=False)
    hard_loader = DataLoader(IntentDataset(hard_rows, tokenizer), batch_size=32, shuffle=False)

    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-5, weight_decay=0.01)
    total_steps = len(train_loader) * epochs
    scheduler = get_cosine_schedule_with_warmup(optimizer, int(total_steps * 0.1), total_steps)
    scaler = torch.amp.GradScaler("cuda", enabled=(device.type == "cuda"))
    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)

    val_y = np.array([r["label_id"] for r in val_rows])
    heldout_y = np.array([r["label_id"] for r in heldout_rows])
    hard_y = np.array([r["label_id"] for r in hard_rows])
    none_id = meta["label2id"]["none"]

    best_f1 = -1.0
    best_dir = out_dir / "berturk_best"
    t0 = time.time()

    for ep in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for batch in train_loader:
            optimizer.zero_grad()
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)
            with torch.amp.autocast("cuda", enabled=(device.type == "cuda")):
                logits = model(input_ids=input_ids, attention_mask=attention_mask).logits
                loss = criterion(logits, labels)
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
            total_loss += float(loss.item())

        val_probs = predict_probs_torch(model, val_loader, device)
        val_f1 = float(f1_score(val_y, np.argmax(val_probs, axis=1), average="macro", zero_division=0))
        print(f"[BERTurk] Epoch {ep}/{epochs} | loss={total_loss/len(train_loader):.4f} | val_macro_f1={val_f1:.4f}")
        if val_f1 > best_f1:
            best_f1 = val_f1
            best_dir.mkdir(parents=True, exist_ok=True)
            model.save_pretrained(best_dir)
            tokenizer.save_pretrained(best_dir)

    train_secs = round(time.time() - t0, 1)
    model = AutoModelForSequenceClassification.from_pretrained(best_dir).to(device)

    val_probs = predict_probs_torch(model, val_loader, device)
    best_th = tune_threshold(val_probs, val_y, none_id)
    heldout_probs = predict_probs_torch(model, heldout_loader, device)
    hard_probs = predict_probs_torch(model, hard_loader, device)

    result: dict[str, Any] = {
        "model_name": model_name,
        "train_seconds": train_secs,
        "best_val_macro_f1": round(best_f1, 4),
        "tuned_threshold": best_th,
        "fp32_heldout": compute_metrics_with_threshold(heldout_probs, heldout_y, none_id, best_th),
        "fp32_hard_freeform": compute_metrics_with_threshold(hard_probs, hard_y, none_id, best_th),
    }

    # Export to ONNX FP32 + Dynamic INT8 and benchmark CPU latency
    onnx_dir = out_dir / "berturk_onnx_int8"
    onnx_dir.mkdir(parents=True, exist_ok=True)
    fp32_path = onnx_dir / "model_fp32.onnx"
    int8_path = onnx_dir / "model_int8.onnx"

    model_cpu = model.to("cpu").eval()
    dummy = tokenizer("[ekran: ana_menu] ayarları aç", return_tensors="pt", max_length=64, padding="max_length", truncation=True)
    export_kwargs: dict[str, Any] = {
        "input_names": ["input_ids", "attention_mask"],
        "output_names": ["logits"],
        "dynamic_axes": {"input_ids": {0: "batch", 1: "seq"}, "attention_mask": {0: "batch", 1: "seq"}, "logits": {0: "batch"}},
        "opset_version": 17,
    }
    if "dynamo" in inspect.signature(torch.onnx.export).parameters:
        export_kwargs["dynamo"] = False
    torch.onnx.export(
        model_cpu,
        (dummy["input_ids"], dummy["attention_mask"]),
        str(fp32_path),
        **export_kwargs,
    )

    try:
        import onnxruntime as ort
        from onnxruntime.quantization import QuantType, quantize_dynamic

        quantize_dynamic(str(fp32_path), str(int8_path), weight_type=QuantType.QInt8)
        tokenizer.save_pretrained(onnx_dir)
        (onnx_dir / "router_meta.json").write_text(
            json.dumps({"threshold": best_th, "none_id": none_id, "id2label": meta["id2label"], "label2id": meta["label2id"]}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        # Remove heavy fp32 onnx after verifying int8
        sess_opts = ort.SessionOptions()
        sess_opts.intra_op_num_threads = min(4, os.cpu_count() or 4)
        sess = ort.InferenceSession(str(int8_path), sess_options=sess_opts, providers=["CPUExecutionProvider"])

        def run_ort(rows: list[dict[str, Any]]) -> tuple[np.ndarray, list[float]]:
            probs_list = []
            lats = []
            for r in rows:
                enc = tokenizer(r["input"], truncation=True, max_length=64, return_tensors="np")
                t_s = time.perf_counter()
                logits = sess.run(["logits"], {
                    "input_ids": enc["input_ids"].astype(np.int64),
                    "attention_mask": enc["attention_mask"].astype(np.int64),
                })[0]
                lats.append((time.perf_counter() - t_s) * 1000.0)
                ex = np.exp(logits - np.max(logits, axis=-1, keepdims=True))
                probs_list.append(ex / np.sum(ex, axis=-1, keepdims=True))
            return np.concatenate(probs_list, axis=0), lats

        # Warmup
        _ = run_ort(hard_rows[:5])
        int8_held_probs, lats = run_ort(heldout_rows)
        int8_hard_probs, _ = run_ort(hard_rows)
        lats_arr = np.array(lats)
        result["onnx_int8_size_mb"] = round(int8_path.stat().st_size / (1024 * 1024), 1)
        result["onnx_int8_cpu_ms"] = {
            "p50": round(float(np.percentile(lats_arr, 50)), 2),
            "p95": round(float(np.percentile(lats_arr, 95)), 2),
        }
        result["onnx_int8_heldout"] = compute_metrics_with_threshold(int8_held_probs, heldout_y, none_id, best_th)
        result["onnx_int8_hard_freeform"] = compute_metrics_with_threshold(int8_hard_probs, hard_y, none_id, best_th)
        fp32_path.unlink(missing_ok=True)
    except Exception as exc:
        result["onnx_error"] = str(exc)

    del model, model_cpu
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return result


class BilgeClassifier(nn.Module):
    def __init__(self, encoder: nn.Module, hidden_size: int, num_labels: int) -> None:
        super().__init__()
        self.encoder = encoder
        self.dropout = nn.Dropout(0.1)
        self.head = nn.Linear(hidden_size, num_labels)

    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
        out = self.encoder(input_ids=input_ids, attention_mask=attention_mask)
        hidden = out.last_hidden_state
        mask = attention_mask.unsqueeze(-1).type_as(hidden)
        pooled = (hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1e-6)
        return self.head(self.dropout(pooled))


def train_and_eval_bilge_1b(
    data_dir: Path,
    out_dir: Path,
    meta: dict[str, Any],
    device: torch.device,
    epochs: int = 5,
    batch_size: int = 16,
) -> dict[str, Any]:
    model_name = "BILGEM-AI/Bilge-embedding-1B"
    print(f"\n=== [Model B] Training {model_name} (LoRA + Mean-Pool Head) ===")
    try:
        from peft import LoraConfig, get_peft_model

        tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token or tokenizer.unk_token

        config = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
        if hasattr(config, "use_cache"):
            config.use_cache = False
        base_encoder = AutoModel.from_pretrained(
            model_name,
            config=config,
            trust_remote_code=True,
            torch_dtype=torch.float16 if device.type == "cuda" else torch.float32,
        )
        if hasattr(base_encoder, "gradient_checkpointing_enable"):
            base_encoder.gradient_checkpointing_enable()

        # Auto-detect attention linear module names across Qwen/Llama/Gemma/BERT/ModernBERT architectures
        linear_leaf_names = {
            name.split(".")[-1]
            for name, mod in base_encoder.named_modules()
            if isinstance(mod, nn.Linear)
        }
        candidate_groups = [
            ["q_proj", "k_proj", "v_proj", "o_proj"],
            ["query", "key", "value", "dense"],
            ["qkv_proj", "o_proj"],
            ["Wqkv", "Wo"],
            ["c_attn", "c_proj"],
        ]
        target_modules = next(
            ([m for m in grp if m in linear_leaf_names] for grp in candidate_groups if any(m in linear_leaf_names for m in grp)),
            sorted(linear_leaf_names)[:4],
        )
        print(f"[Bilge-1B] Auto-detected LoRA target_modules: {target_modules}")

        lora_cfg = LoraConfig(
            r=16,
            lora_alpha=32,
            lora_dropout=0.05,
            target_modules=target_modules,
            bias="none",
        )
        encoder = get_peft_model(base_encoder, lora_cfg)
        hidden_size = getattr(config, "hidden_size", None) or getattr(config, "d_model", 1536)
        model = BilgeClassifier(encoder, hidden_size, meta["num_labels"]).to(device)

        train_rows = load_jsonl(data_dir / "train.jsonl")
        val_rows = load_jsonl(data_dir / "val.jsonl")
        heldout_rows = load_jsonl(data_dir / "test_heldout.jsonl")
        hard_rows = load_jsonl(data_dir / "test_hard_freeform.jsonl")

        train_loader = DataLoader(IntentDataset(train_rows, tokenizer), batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(IntentDataset(val_rows, tokenizer), batch_size=32, shuffle=False)
        heldout_loader = DataLoader(IntentDataset(heldout_rows, tokenizer), batch_size=32, shuffle=False)
        hard_loader = DataLoader(IntentDataset(hard_rows, tokenizer), batch_size=16, shuffle=False)

        trainable_params = [p for p in model.parameters() if p.requires_grad]
        optimizer = torch.optim.AdamW(trainable_params, lr=2e-4, weight_decay=0.01)
        total_steps = len(train_loader) * epochs
        scheduler = get_cosine_schedule_with_warmup(optimizer, int(total_steps * 0.1), total_steps)
        scaler = torch.amp.GradScaler("cuda", enabled=(device.type == "cuda"))
        criterion = nn.CrossEntropyLoss(label_smoothing=0.05)

        val_y = np.array([r["label_id"] for r in val_rows])
        heldout_y = np.array([r["label_id"] for r in heldout_rows])
        hard_y = np.array([r["label_id"] for r in hard_rows])
        none_id = meta["label2id"]["none"]

        best_f1 = -1.0
        best_state = None
        t0 = time.time()

        for ep in range(1, epochs + 1):
            model.train()
            total_loss = 0.0
            for batch in train_loader:
                optimizer.zero_grad()
                input_ids = batch["input_ids"].to(device)
                attention_mask = batch["attention_mask"].to(device)
                labels = batch["labels"].to(device)
                with torch.amp.autocast("cuda", enabled=(device.type == "cuda")):
                    logits = model(input_ids=input_ids, attention_mask=attention_mask)
                    loss = criterion(logits, labels)
                scaler.scale(loss).backward()
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(trainable_params, 1.0)
                scaler.step(optimizer)
                scaler.update()
                scheduler.step()
                total_loss += float(loss.item())

            val_probs = predict_probs_torch(model, val_loader, device, is_custom=True)
            val_f1 = float(f1_score(val_y, np.argmax(val_probs, axis=1), average="macro", zero_division=0))
            print(f"[Bilge-1B] Epoch {ep}/{epochs} | loss={total_loss/len(train_loader):.4f} | val_macro_f1={val_f1:.4f}")
            if val_f1 > best_f1:
                best_f1 = val_f1
                best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items() if "lora" in k or k.startswith("head.")}

        train_secs = round(time.time() - t0, 1)
        if best_state is not None:
            model.load_state_dict(best_state, strict=False)

        val_probs = predict_probs_torch(model, val_loader, device, is_custom=True)
        best_th = tune_threshold(val_probs, val_y, none_id)
        heldout_probs = predict_probs_torch(model, heldout_loader, device, is_custom=True)
        hard_probs = predict_probs_torch(model, hard_loader, device, is_custom=True)

        # Save LoRA adapter + classification head
        save_dir = out_dir / "bilge_1b_lora"
        save_dir.mkdir(parents=True, exist_ok=True)
        model.encoder.save_pretrained(save_dir)
        tokenizer.save_pretrained(save_dir)
        torch.save(model.head.state_dict(), save_dir / "classifier_head.pt")

        # Measure realistic CPU single-query latency (15 queries)
        model_cpu = model.to("cpu").float().eval()
        lats = []
        with torch.no_grad():
            for r in hard_rows[:15]:
                enc = tokenizer(r["input"], truncation=True, max_length=64, return_tensors="pt")
                t_s = time.perf_counter()
                _ = model_cpu(enc["input_ids"], enc["attention_mask"])
                lats.append((time.perf_counter() - t_s) * 1000.0)
        lats_arr = np.array(lats[2:])  # drop 2 warmup runs
        param_bytes = sum(p.numel() * 1 for p in model_cpu.parameters())  # estimated INT8 size

        res = {
            "model_name": model_name,
            "train_seconds": train_secs,
            "best_val_macro_f1": round(best_f1, 4),
            "tuned_threshold": best_th,
            "fp16_heldout": compute_metrics_with_threshold(heldout_probs, heldout_y, none_id, best_th),
            "fp16_hard_freeform": compute_metrics_with_threshold(hard_probs, hard_y, none_id, best_th),
            "est_int8_size_mb": round(param_bytes / (1024 * 1024), 1),
            "cpu_fp32_ms": {
                "p50": round(float(np.percentile(lats_arr, 50)), 2),
                "p95": round(float(np.percentile(lats_arr, 95)), 2),
            },
        }
        del model, model_cpu
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        return res
    except Exception as exc:
        return {"model_name": model_name, "error": str(exc)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path(__file__).resolve().parent / "data")
    parser.add_argument("--out-dir", type=Path, default=Path("./intent_router_out"))
    parser.add_argument("--berturk-epochs", type=int, default=6)
    parser.add_argument("--bilge-epochs", type=int, default=5)
    parser.add_argument("--skip-bilge", action="store_true")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device} | CUDA available: {torch.cuda.is_available()}")
    meta = json.loads((args.data_dir / "metadata.json").read_text(encoding="utf-8"))
    args.out_dir.mkdir(parents=True, exist_ok=True)

    berturk_res = train_and_eval_berturk(args.data_dir, args.out_dir, meta, device, epochs=args.berturk_epochs)
    bilge_res = {"skipped": True} if args.skip_bilge else train_and_eval_bilge_1b(args.data_dir, args.out_dir, meta, device, epochs=args.bilge_epochs)

    report = {
        "dataset": meta["counts"],
        "num_labels": meta["num_labels"],
        "baselines": {
            "intent_engine_ts_tier1": {"heldout_acc": 0.991, "false_actions": 0, "cpu_p95_ms": 3.9},
            "ollama_qwen2_5_1_5b_base": {"hard_freeform_acc": 0.261, "false_actions": 1, "cpu_p50_ms": 1624.0},
        },
        "berturk_110m": berturk_res,
        "bilge_embedding_1b": bilge_res,
    }
    report_path = args.out_dir / "comparison_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== FINAL COMPARISON REPORT ===")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
