"""Unified Colab Pro (A100/L4 BF16) and Kaggle (T4 4-bit) trainer: DoRA+rsLoRA SFT -> On-Policy SimPO -> AWQ/GGUF export."""
from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from collections import Counter
from pathlib import Path
from typing import Any, Callable

# Ensure `app.tutor_prompting` works regardless of launch working directory.
REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps/api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.tutor_prompting import (
    audit_semantic_answer_leak,
    extract_prompt_context,
    extract_thinking_block,
    has_closed_thinking_block,
    inject_pedagogical_move,
    socra_gate_check,
    strip_thinking_block,
)

DEFAULT_MODEL = "Qwen/Qwen3-14B"
LOCAL_FALLBACK_MODEL = "Qwen/Qwen3-4B-Instruct-2507"
TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def verify_training_pack(data_dir: Path) -> dict[str, Any]:
    """Fail closed if manifest, checksums, or sealed closed_test isolation are violated."""
    if (data_dir / "closed_test.jsonl").exists() or (data_dir / "sealed_test.jsonl").exists():
        raise ValueError("closed_test/sealed_test eğitim paketinin içinde bulunamaz")
    manifest_path = data_dir / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"manifest.json bulunamadı: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    schema = manifest.get("schema")
    if schema == "eristem-history-tutor-training-pack-v2":
        if manifest.get("answer_keys_included") is not False or manifest.get("closed_test_excluded") is not True:
            raise ValueError("Güvenlik sözleşmesi doğrulanamadı")
    elif schema in {
        "eristem-history-tutor-training-pack-v3",
        "eristem-history-tutor-training-pack-v4",
        "eristem-history-tutor-training-pack-v5",
    }:
        if manifest.get("zero_leakage_verified") is not True or manifest.get("closed_test_excluded") is not True:
            raise ValueError(f"{schema} sızıntı doğrulaması veya closed_test dışlama sözleşmesi doğrulanamadı")
        if schema == "eristem-history-tutor-training-pack-v4" and manifest.get("v4_quality_gates_passed") is not True:
            raise ValueError("v4 kalite kapıları doğrulanmamış paketle eğitim başlatılamaz")
        if schema == "eristem-history-tutor-training-pack-v5" and (
            manifest.get("v5_quality_gates_passed") is not True
            or manifest.get("zero_state_contradiction_verified") is not True
        ):
            raise ValueError("v5 kalite/sıfır-çelişki kapıları doğrulanmamış paketle eğitim başlatılamaz")
    else:
        raise ValueError(f"Beklenmeyen manifest şeması: {schema}")
    for fname, expected_sha in manifest.get("files_sha256", {}).items():
        fpath = data_dir / fname
        if not fpath.is_file():
            raise FileNotFoundError(f"Eksik eğitim dosyası: {fpath}")
        actual = hashlib.sha256(fpath.read_bytes()).hexdigest()
        if actual != expected_sha:
            raise ValueError(f"Checksum uyuşmazlığı: {fname}")
    return manifest


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def atomic_write_text(path: Path, content: str) -> Path:
    """Atomically write text via temp file + fsync + replace so interrupts never leave partial JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    with tmp.open("w", encoding="utf-8") as fh:
        fh.write(content)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    return path


def atomic_write_json(path: Path, payload: Any) -> Path:
    return atomic_write_text(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def _dir_files_sha256(directory: Path) -> dict[str, str]:
    digests: dict[str, str] = {}
    for file_path in sorted(directory.rglob("*")):
        if file_path.is_file() and file_path.name != "_COMPLETE.json":
            rel = file_path.relative_to(directory).as_posix()
            digests[rel] = hashlib.sha256(file_path.read_bytes()).hexdigest()
    return digests


def verify_complete_marker(directory: Path) -> bool:
    """Return True iff _COMPLETE.json exists, is valid JSON, and all file SHA-256 hashes match."""
    marker_path = directory / "_COMPLETE.json"
    if not marker_path.is_file():
        return False
    try:
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
        files = marker.get("files_sha256")
        if not isinstance(files, dict) or not files:
            return False
        for rel, expected_sha in files.items():
            target = directory / rel
            if not target.is_file():
                return False
            if hashlib.sha256(target.read_bytes()).hexdigest() != expected_sha:
                return False
        return True
    except (OSError, ValueError, json.JSONDecodeError):
        return False


def atomic_save_dir(target_dir: Path, writer_fn: Callable[[Path], None]) -> Path:
    """Save an adapter or merged model cleanly into a temp directory before swapping and sealing."""
    target_dir.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = target_dir.parent / f".{target_dir.name}.tmp.{os.getpid()}"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    try:
        writer_fn(tmp_dir)
        marker = {
            "completed_at_epoch_s": int(time.time()),
            "files_sha256": _dir_files_sha256(tmp_dir),
        }
        atomic_write_json(tmp_dir / "_COMPLETE.json", marker)
        if target_dir.exists():
            backup = target_dir.parent / f".{target_dir.name}.bak.{os.getpid()}"
            if backup.exists():
                shutil.rmtree(backup)
            os.replace(target_dir, backup)
            os.replace(tmp_dir, target_dir)
            shutil.rmtree(backup, ignore_errors=True)
        else:
            os.replace(tmp_dir, target_dir)
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise
    return target_dir


_LEGACY_STAGE1_MANIFEST_SHA256 = "7aebebe16477dc7738e49a68f59dd0454f86e80dd036627ddb91f1e1154f4448"
_LEGACY_STAGE1_TRAIN_SFT_SHA256 = "a43b4f1da45d034cc82433fed8fc4adb9769e98d831e4f81579a1d2515696f00"
_LEGACY_STAGE1_DEV_SFT_SHA256 = "7e42529258dadf0832f71732e050f16b7c6b22acea0646e779cd2ca6dc3d44c4"
_CORE_SIGNATURE_KEYS = (
    "model",
    "epochs",
    "lr",
    "lora_r",
    "lora_alpha",
    "max_length",
    "use_dora",
    "use_bridge_hints",
)


def build_run_signature(
    *,
    model: str,
    epochs: int,
    lr: float,
    lora_r: int,
    lora_alpha: int,
    max_length: int,
    use_dora: bool,
    use_bridge_hints: bool,
    run_simpo: bool,
    input_manifest_sha256: str,
    train_sft_sha256: str | None = None,
    dev_sft_sha256: str | None = None,
) -> dict[str, Any]:
    # Hash SFT-defining hyperparameters and SFT splits only so Stage-2 SimPO can resume
    # cleanly atop a verified SFT adapter without invalidating the Stage-1 checkpoint.
    core_payload = {
        "model": model,
        "epochs": int(epochs),
        "lr": float(lr),
        "lora_r": int(lora_r),
        "lora_alpha": int(lora_alpha),
        "max_length": int(max_length),
        "use_dora": bool(use_dora),
        "use_bridge_hints": bool(use_bridge_hints),
        "train_sft_sha256": train_sft_sha256 or input_manifest_sha256,
        "dev_sft_sha256": dev_sft_sha256 or input_manifest_sha256,
    }
    raw = json.dumps(core_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        **core_payload,
        "run_simpo": bool(run_simpo),
        "input_manifest_sha256": input_manifest_sha256,
        "signature_sha256": hashlib.sha256(raw).hexdigest(),
    }


def _signatures_compatible_for_resume(
    prev_sig: dict[str, Any],
    signature: dict[str, Any],
    existing: dict[str, Any],
) -> bool:
    if prev_sig.get("signature_sha256") == signature["signature_sha256"]:
        return True
    if any(prev_sig.get(k) != signature.get(k) for k in _CORE_SIGNATURE_KEYS):
        return False
    if "train_sft_sha256" in prev_sig:
        return (
            prev_sig.get("train_sft_sha256") == signature.get("train_sft_sha256")
            and prev_sig.get("dev_sft_sha256") == signature.get("dev_sft_sha256")
        )
    # Legacy Stage-1 state files hashed manifest.json + run_simpo directly; allow seamless
    # Stage-2 resume when train/dev SFT splits remain byte-identical to that verified pack.
    sft_done = bool(existing.get("stages", {}).get("sft", {}).get("done"))
    if not sft_done:
        return False
    prev_manifest = prev_sig.get("input_manifest_sha256")
    return prev_manifest == signature.get("input_manifest_sha256") or (
        prev_manifest == _LEGACY_STAGE1_MANIFEST_SHA256
        and signature.get("train_sft_sha256") == _LEGACY_STAGE1_TRAIN_SFT_SHA256
        and signature.get("dev_sft_sha256") == _LEGACY_STAGE1_DEV_SFT_SHA256
    )


def load_or_init_run_state(
    output_dir: Path,
    signature: dict[str, Any],
    *,
    force_restart: bool = False,
) -> dict[str, Any]:
    """Guard against resuming into a mismatched run configuration while tracking completed stages."""
    state_path = output_dir / "train_state.json"
    if state_path.is_file() and not force_restart:
        existing = json.loads(state_path.read_text(encoding="utf-8"))
        prev_sig = existing.get("signature", {})
        if not _signatures_compatible_for_resume(prev_sig, signature, existing):
            raise ValueError(
                "Mevcut output_dir farklı eğitim konfigürasyonuna veya farklı veri paketine ait. "
                "Karışık/bozuk ağırlık oluşmaması için parametreleri eşleştirin, yeni klasör seçin veya --force-restart verin."
            )
        migrated = False
        if prev_sig.get("signature_sha256") != signature["signature_sha256"]:
            existing["signature"] = signature
            migrated = True
        if (
            prev_sig.get("input_manifest_sha256") != signature.get("input_manifest_sha256")
            and signature.get("run_simpo")
            and not existing.get("stages", {}).get("simpo", {}).get("done")
        ):
            existing.setdefault("stages", {})["simpo_mining"] = {"done": False}
            migrated = True
        if migrated:
            atomic_write_json(state_path, existing)
        return existing

    if force_restart:
        for stale in ("sft_checkpoints", "sft_adapter", "simpo_resume", "simpo_adapter", "merged_model"):
            stale_path = output_dir / stale
            if stale_path.exists():
                shutil.rmtree(stale_path, ignore_errors=True)
        for stale_file in ("simpo_pairs.json", "simpo_mining_stats.json", "train_report.json", "train_state.json"):
            f = output_dir / stale_file
            if f.is_file():
                f.unlink()

    state = {
        "schema": "eristem-train-state-v1",
        "signature": signature,
        "stages": {
            "sft": {"done": False},
            "simpo_mining": {"done": False},
            "simpo": {"done": False},
            "merge": {"done": False},
            "gguf": {"done": False},
        },
        "report": {},
    }
    atomic_write_json(state_path, state)
    return state


def find_latest_valid_checkpoint(ckpt_root: Path) -> Path | None:
    """Return the highest-step complete HuggingFace Trainer checkpoint, skipping partial writes."""
    if not ckpt_root.is_dir():
        return None
    candidates: list[tuple[int, Path]] = []
    for child in ckpt_root.iterdir():
        if not child.is_dir():
            continue
        m = re.fullmatch(r"checkpoint-(\d+)", child.name)
        if m:
            candidates.append((int(m.group(1)), child))
    candidates.sort(key=lambda pair: pair[0], reverse=True)

    weight_names = (
        "adapter_model.safetensors",
        "adapter_model.bin",
        "pytorch_model.bin",
        "model.safetensors",
        "model.safetensors.index.json",
    )
    opt_names = ("optimizer.pt", "optimizer.bin")
    for _step, ckpt_dir in candidates:
        state_file = ckpt_dir / "trainer_state.json"
        if not state_file.is_file():
            continue
        try:
            json.loads(state_file.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        if not any((ckpt_dir / w).is_file() for w in weight_names):
            continue
        if not any((ckpt_dir / o).is_file() for o in opt_names):
            continue
        return ckpt_dir
    return None


def validate_finite_weights(model: Any) -> None:
    """Fail closed if any trainable/float parameter contains NaN or Inf before saving."""
    import torch

    for name, param in model.named_parameters():
        if param.requires_grad and param.is_floating_point():
            if torch.isnan(param).any().item() or torch.isinf(param).any().item():
                raise RuntimeError(f"Model ağırlıklarında NaN/Inf saptandı: {name}")


def emit_progress(
    output_dir: Path | None,
    *,
    stage: str,
    stage_index: int,
    total_stages: int,
    completed: int,
    total: int,
    metrics: dict[str, Any] | None = None,
    started_monotonic: float | None = None,
    note: str = "",
) -> dict[str, Any]:
    """Print readable live percentage/ETA line and persist atomic progress.json for external monitoring."""
    pct = round(100.0 * completed / max(1, total), 1)
    eta_s: float | None = None
    eta_label = ""
    if completed > 0 and total > completed and started_monotonic is not None:
        elapsed = max(0.01, time.monotonic() - started_monotonic)
        eta_s = round(elapsed * (total - completed) / completed, 1)
        eta_label = f" | kalan ~{eta_s / 60.0:.1f} dk" if eta_s >= 60 else f" | kalan ~{int(eta_s)} sn"

    metric_parts = [f"{k}={v}" for k, v in (metrics or {}).items() if v is not None]
    extra = f" | {' | '.join(metric_parts)}" if metric_parts else ""
    note_part = f" | {note}" if note else ""
    print(f"[{stage_index}/{total_stages} {stage}] %{pct} ({completed}/{total}){extra}{eta_label}{note_part}", flush=True)

    payload = {
        "stage": stage,
        "stage_index": stage_index,
        "total_stages": total_stages,
        "stage_pct": pct,
        "completed": completed,
        "total": total,
        "eta_s": eta_s,
        "metrics": metrics or {},
        "note": note,
        "updated_at_epoch_s": int(time.time()),
    }
    if output_dir is not None:
        atomic_write_json(output_dir / "progress.json", payload)
    return payload


def _build_hf_progress_callback(output_dir: Path, *, stage_index: int, total_stages: int) -> Any:
    """Create a HuggingFace TrainerCallback emitting live percentages, loss, and ETA."""
    from transformers import TrainerCallback

    class _ProgressCallback(TrainerCallback):
        def __init__(self) -> None:
            self._started: float | None = None

        def on_train_begin(self, args, state, control, **kwargs):  # noqa: ARG002
            self._started = time.monotonic()
            emit_progress(
                output_dir,
                stage="SFT Eğitimi",
                stage_index=stage_index,
                total_stages=total_stages,
                completed=int(state.global_step),
                total=max(1, int(state.max_steps)),
                started_monotonic=self._started,
                note="başladı",
            )

        def on_log(self, args, state, control, logs=None, **kwargs):  # noqa: ARG002
            if not logs:
                return
            metrics: dict[str, Any] = {}
            if "epoch" in logs:
                metrics["epoch"] = f"{logs['epoch']:.2f}/{args.num_train_epochs}"
            if "loss" in logs:
                metrics["loss"] = round(float(logs["loss"]), 4)
            if "eval_loss" in logs:
                metrics["eval_loss"] = round(float(logs["eval_loss"]), 4)
            emit_progress(
                output_dir,
                stage="SFT Eğitimi",
                stage_index=stage_index,
                total_stages=total_stages,
                completed=int(state.global_step),
                total=max(1, int(state.max_steps)),
                metrics=metrics,
                started_monotonic=self._started,
            )

    return _ProgressCallback()


def build_artifact_bundle(
    output_dir: Path,
    *,
    data_dir: Path | None = None,
    include_merged: bool = False,
) -> dict[str, Any]:
    """Package reusable adapters, telemetry reports, and SHA-256 manifests for safe local download."""
    bundles_dir = output_dir / "bundles"
    bundles_dir.mkdir(parents=True, exist_ok=True)
    light_path = bundles_dir / "history-coach-reusable-bundle.tar.gz"
    manifest_items: list[dict[str, Any]] = []

    files_to_collect: list[tuple[Path, str]] = []
    top_level_patterns = (
        "train_report.json",
        "train_state.json",
        "simpo_pairs.json",
        "simpo_mining_stats.json",
        "Modelfile",
    )
    for name in top_level_patterns:
        p = output_dir / name
        if p.is_file():
            files_to_collect.append((p, name))

    for extra_glob in ("eval_*.json", "flywheel*.jsonl"):
        for p in sorted(output_dir.glob(extra_glob)):
            if p.is_file():
                files_to_collect.append((p, p.name))

    for adapter_name in ("sft_adapter", "simpo_adapter"):
        adir = output_dir / adapter_name
        if adir.is_dir():
            for fp in sorted(adir.rglob("*")):
                if fp.is_file():
                    files_to_collect.append((fp, fp.relative_to(output_dir).as_posix()))

    ckpt_root = output_dir / "sft_checkpoints"
    if ckpt_root.is_dir():
        for state_fp in sorted(ckpt_root.glob("checkpoint-*/trainer_state.json")):
            files_to_collect.append((state_fp, state_fp.relative_to(output_dir).as_posix()))

    if data_dir and (data_dir / "manifest.json").is_file():
        files_to_collect.append((data_dir / "manifest.json", "input_data_manifest.json"))

    for src, arcname in files_to_collect:
        manifest_items.append(
            {
                "archive_path": arcname,
                "size_bytes": src.stat().st_size,
                "sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
            }
        )

    bundle_manifest = {
        "schema": "eristem-history-coach-bundle-v1",
        "created_at_epoch_s": int(time.time()),
        "files_count": len(manifest_items),
        "files": manifest_items,
        "reload_adapter_hint": (
            "from peft import PeftModel; model = PeftModel.from_pretrained(base_model, './simpo_adapter')"
        ),
    }
    bundle_manifest_path = bundles_dir / "BUNDLE_MANIFEST.json"
    atomic_write_json(bundle_manifest_path, bundle_manifest)

    tmp_tar = light_path.with_name(f".{light_path.name}.tmp.{os.getpid()}")
    with tarfile.open(tmp_tar, "w:gz") as tar:
        for src, arcname in files_to_collect:
            tar.add(src, arcname=arcname)
        tar.add(bundle_manifest_path, arcname="BUNDLE_MANIFEST.json")
    os.replace(tmp_tar, light_path)

    result: dict[str, Any] = {
        "light_bundle": str(light_path),
        "light_bundle_size_mb": round(light_path.stat().st_size / (1024**2), 2),
        "light_bundle_sha256": hashlib.sha256(light_path.read_bytes()).hexdigest(),
        "bundle_manifest": str(bundle_manifest_path),
        "packaged_files_count": len(manifest_items) + 1,
    }

    if include_merged:
        merged_dir = output_dir / "merged_model"
        if merged_dir.is_dir():
            merged_tar = bundles_dir / "history-coach-merged-model.tar"
            tmp_merged = merged_tar.with_name(f".{merged_tar.name}.tmp.{os.getpid()}")
            with tarfile.open(tmp_merged, "w") as tar:
                tar.add(merged_dir, arcname="merged_model")
            os.replace(tmp_merged, merged_tar)
            result["merged_bundle"] = str(merged_tar)
            result["merged_bundle_size_mb"] = round(merged_tar.stat().st_size / (1024**2), 2)
    return result


def prepare_sft_messages(row: dict[str, Any], *, use_bridge_hints: bool = False) -> list[dict[str, str]]:
    """Return ChatML messages, optionally injecting zero-skew Bridge pedagogical moves."""
    msgs = [dict(m) for m in row["messages"]]
    if not use_bridge_hints:
        return msgs
    return inject_pedagogical_move(
        msgs,
        situation=row.get("scenario_situation"),
        response_mode=str(row.get("response_mode") or "guided_retry"),
    )


def collect_trainable_param_stats(model: Any) -> dict[str, Any]:
    """Count total and trainable parameters accurately for ablation reporting."""
    total_params = 0
    trainable_params = 0
    for param in model.parameters():
        n = int(param.numel())
        total_params += n
        if getattr(param, "requires_grad", False):
            trainable_params += n
    ratio = round(100.0 * trainable_params / max(1, total_params), 4)
    return {
        "total_params": total_params,
        "trainable_params": trainable_params,
        "trainable_ratio_pct": ratio,
    }


def collect_trainer_telemetry(
    log_history: list[dict[str, Any]],
    eval_metrics: dict[str, Any],
    *,
    train_wall_time_s: float,
    total_train_tokens: int,
    peak_vram_gb: float | None = None,
) -> dict[str, Any]:
    """Summarize SFT training efficiency, convergence trajectory, and perplexity."""
    eval_loss = eval_metrics.get("eval_loss")
    eval_ppl = round(math.exp(min(float(eval_loss), 20.0)), 4) if isinstance(eval_loss, (int, float)) else None
    compact_logs = [
        {
            k: (round(v, 8) if k == "learning_rate" else round(v, 4)) if isinstance(v, float) else v
            for k, v in entry.items()
            if k in {"epoch", "step", "loss", "eval_loss", "grad_norm", "learning_rate"}
        }
        for entry in log_history
        if any(k in entry for k in ("loss", "eval_loss"))
    ]
    return {
        "eval_loss": round(float(eval_loss), 4) if isinstance(eval_loss, (int, float)) else None,
        "eval_perplexity": eval_ppl,
        "wall_time_s": round(float(train_wall_time_s), 2),
        "total_train_tokens": int(total_train_tokens),
        "train_tokens_per_sec": round(float(total_train_tokens) / max(1e-6, float(train_wall_time_s)), 2),
        "peak_vram_gb": round(float(peak_vram_gb), 3) if peak_vram_gb is not None else None,
        "log_history": compact_logs,
    }


def tokenize_with_assistant_mask(
    messages: list[dict[str, str]],
    tokenizer: Any,
    *,
    max_length: int = 2048,
    train_on_all_assistant_turns: bool = False,
    enable_thinking: bool = False,
) -> dict[str, list[int]]:
    """Tokenize ChatML messages and mask non-target tokens to -100."""
    if not messages or messages[-1].get("role") != "assistant":
        raise ValueError("SFT örneği assistant yanıtıyla bitmelidir")
    if enable_thinking and train_on_all_assistant_turns:
        raise ValueError("enable_thinking=True ile train_on_all_assistant_turns birlikte kullanılamaz (per-turn unrolling kullanın)")

    def _apply(msgs: list[dict[str, str]], *, add_gen: bool) -> list[int]:
        try:
            text = tokenizer.apply_chat_template(
                msgs,
                tokenize=False,
                add_generation_prompt=add_gen,
                enable_thinking=enable_thinking,
            )
        except TypeError:
            text = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=add_gen)
        return tokenizer(text, add_special_tokens=False)["input_ids"]

    full_ids = _apply(messages, add_gen=False)
    labels = [-100] * len(full_ids)

    target_indices = (
        [i for i, m in enumerate(messages) if m["role"] == "assistant"]
        if train_on_all_assistant_turns
        else [len(messages) - 1]
    )
    for idx in target_indices:
        prefix_ids = _apply(messages[:idx], add_gen=True)
        upto_ids = _apply(messages[: idx + 1], add_gen=False)
        start = len(prefix_ids)
        end = min(len(upto_ids), len(full_ids))
        for pos in range(start, end):
            labels[pos] = full_ids[pos]

    if len(full_ids) > max_length:
        # Left-truncate earliest history only if needed, preserving the target tail cleanly.
        overflow = len(full_ids) - max_length
        full_ids = full_ids[overflow:]
        labels = labels[overflow:]

    return {
        "input_ids": full_ids,
        "attention_mask": [1] * len(full_ids),
        "labels": labels,
    }


def compute_simpo_loss(
    policy_chosen_logps: Any,
    policy_rejected_logps: Any,
    chosen_lengths: Any,
    rejected_lengths: Any,
    *,
    chosen_nll: Any | None = None,
    beta: float = 2.0,
    gamma: float = 0.5,
    sft_weight: float = 0.1,
) -> Any:
    """Reference-free SimPO loss (Meng et al., NeurIPS) with optional SFT regularizer."""
    import torch.nn.functional as F

    pi_chosen = policy_chosen_logps / chosen_lengths.clamp(min=1)
    pi_rejected = policy_rejected_logps / rejected_lengths.clamp(min=1)
    logits = beta * (pi_chosen - pi_rejected) - gamma
    simpo = -F.logsigmoid(logits).mean()
    if chosen_nll is not None and sft_weight > 0:
        return simpo + sft_weight * (-pi_chosen).mean()
    return simpo


def _has_verbatim_parrot_opener(prompt_msgs: list[dict[str, Any]], gen_text: str) -> bool:
    """Detect when a guided_retry reply opens by quoting 6+ consecutive words from the learner."""
    last_user = ""
    for msg in reversed(prompt_msgs):
        if msg.get("role") == "user":
            last_user = str(msg.get("content") or "")
            break
    if not last_user:
        return False
    opening = gen_text.strip()[:140]
    quoted = re.findall(r'[“"]([^"”]{15,})["”]', opening)
    if not quoted:
        return False
    norm_user = " ".join(re.findall(r"[0-9a-zçğıöşü]+", last_user.lower()))
    for snippet in quoted:
        words = re.findall(r"[0-9a-zçğıöşü]+", snippet.lower())
        if len(words) >= 6 and " ".join(words) in norm_user:
            return True
    return False


def _select_probe_rows(train_rows: list[dict[str, Any]], max_probe_prompts: int) -> list[dict[str, Any]]:
    """Prioritize high-leverage coaching turns (hint, abstain, explain/confirm) over trivial closings."""
    if len(train_rows) <= max_probe_prompts:
        return list(train_rows)
    abstention_rows = [
        r for r in train_rows if r.get("role_tag") == "abstain" or r.get("scenario_situation") == "kaynak_yetersiz_cekimserlik" or not r.get("has_evidence", True)
    ]
    hint_rows = [
        r for r in train_rows if r.get("role_tag") == "hint" and r.get("has_evidence", True)
    ]
    direct_rows = [
        r for r in train_rows if r.get("role_tag") in {"explain", "confirm"} and r.get("has_evidence", True)
    ]
    other_rows = [
        r for r in train_rows
        if r not in abstention_rows and r not in hint_rows and r not in direct_rows and r.get("role_tag") != "close"
    ]
    # Balanced allocation: ~60% guided hints, ~20% explain/confirm, ~20% abstention (0 trivial 'close' waste)
    n_abst = min(len(abstention_rows), max(4, max_probe_prompts // 5))
    n_direct = min(len(direct_rows), max(6, max_probe_prompts // 5))
    n_hint = max(0, max_probe_prompts - n_abst - n_direct)

    def _stride(items: list[dict[str, Any]], count: int) -> list[dict[str, Any]]:
        if count <= 0 or not items:
            return []
        if len(items) <= count:
            return list(items)
        step = max(1, len(items) // count)
        return items[::step][:count]

    selected = _stride(abstention_rows, n_abst) + _stride(hint_rows, n_hint) + _stride(direct_rows, n_direct)
    if len(selected) < max_probe_prompts:
        pool_rest = [r for r in (hint_rows + direct_rows + other_rows + abstention_rows) if r not in selected]
        selected.extend(pool_rest[: max_probe_prompts - len(selected)])
    return selected[:max_probe_prompts]


def mine_on_policy_simpo_pairs(
    model: Any,
    tokenizer: Any,
    train_rows: list[dict[str, Any]],
    seed_pairs: list[dict[str, Any]],
    *,
    max_probe_prompts: int = 168,
    max_new_tokens: int = 280,
    batch_size: int = 8,
    use_bridge_hints: bool = False,
    enable_thinking: bool = False,
    output_dir: Path | None = None,
    stage_index: int = 3,
    total_stages: int = 5,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Sample SFT candidates on train prompts with KV cache + batching and keep contract errors as SimPO rejects."""
    import torch

    t0 = time.monotonic()
    model.eval()
    device = next(model.parameters()).device
    mined: list[dict[str, Any]] = []
    reason_counts: Counter[str] = Counter()
    probe_rows = _select_probe_rows(train_rows, min(max_probe_prompts, 64) if enable_thinking else max_probe_prompts)
    effective_batch = min(batch_size, 4) if enable_thinking else max(1, batch_size)
    effective_max_new = max(max_new_tokens, 360) if enable_thinking else max_new_tokens
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    prev_use_cache = getattr(model.config, "use_cache", None)
    prev_padding_side = getattr(tokenizer, "padding_side", "right")
    try:
        model.config.use_cache = True
        tokenizer.padding_side = "left"

        for start in range(0, len(probe_rows), effective_batch):
            batch_rows = probe_rows[start : start + effective_batch]
            batch_msgs: list[list[dict[str, str]]] = []
            batch_texts: list[str] = []
            for row in batch_rows:
                prompt_msgs = prepare_sft_messages(row, use_bridge_hints=use_bridge_hints)[:-1]
                batch_msgs.append(prompt_msgs)
                try:
                    prompt_text = tokenizer.apply_chat_template(
                        prompt_msgs, tokenize=False, add_generation_prompt=True, enable_thinking=enable_thinking
                    )
                except TypeError:
                    prompt_text = tokenizer.apply_chat_template(prompt_msgs, tokenize=False, add_generation_prompt=True)
                batch_texts.append(prompt_text)

            inputs = tokenizer(batch_texts, return_tensors="pt", padding=True).to(device)
            prompt_width = int(inputs["input_ids"].shape[1])
            with torch.no_grad():
                out_ids = model.generate(
                    **inputs,
                    max_new_tokens=effective_max_new,
                    do_sample=True,
                    temperature=0.75,
                    top_p=0.9,
                    use_cache=True,
                    pad_token_id=tokenizer.pad_token_id,
                )
            if torch.cuda.is_available():
                del inputs
                torch.cuda.empty_cache()

            for b_idx, row in enumerate(batch_rows):
                prompt_msgs = batch_msgs[b_idx]
                chosen = row["messages"][-1]["content"]
                gen_text = tokenizer.decode(out_ids[b_idx][prompt_width:], skip_special_tokens=True).strip()
                spoken_gen = strip_thinking_block(gen_text) if enable_thinking else gen_text
                spoken_chosen = strip_thinking_block(chosen) if enable_thinking else chosen
                q_text, ch_list, ev_text = extract_prompt_context(prompt_msgs)
                corr_choice = str(row.get("audit_correct_choice") or "").strip()
                active_mode = str(row.get("response_mode", "guided_retry"))
                gate = socra_gate_check(
                    spoken_gen,
                    response_mode=active_mode,
                    has_evidence=bool(row.get("has_evidence", True)),
                    forbidden_phrases=(corr_choice,) if active_mode == "guided_retry" and corr_choice else (),
                    check_groundedness=True,
                    question_text=q_text,
                    choices=ch_list,
                    evidence_text=ev_text,
                )
                reasons = list(gate.reasons)
                if active_mode == "guided_retry" and corr_choice and audit_semantic_answer_leak(
                    spoken_gen, correct_choice=corr_choice, question_text=q_text
                ):
                    reasons.append("semantic_answer_leak")
                if active_mode == "direct_explanation" and "?" in spoken_gen:
                    reasons.append("question_mark_in_direct")
                if enable_thinking:
                    think_inner = extract_thinking_block(gen_text)
                    if not has_closed_thinking_block(gen_text) or not spoken_gen:
                        reasons.append("unclosed_or_empty_thinking_block")
                    elif len(think_inner) > 520 or re.search(r"\b(?:Okay|First|The user|Let's|I should|I need)\b", think_inner):
                        reasons.append("english_or_bloated_thinking_block")
                    elif active_mode == "guided_retry" and re.search(
                        r"(?:doğru\s+(?:şıkkın|cevap|şık)\s+[A-E]\b|\b[A-E]\s+olduğunu\s+biliyorum)",
                        think_inner,
                        re.I,
                    ):
                        reasons.append("phantom_key_in_think")
                if (
                    row.get("response_mode") == "guided_retry"
                    and _has_verbatim_parrot_opener(prompt_msgs, spoken_gen)
                    and not _has_verbatim_parrot_opener(prompt_msgs, spoken_chosen)
                ):
                    reasons.append("parrot_quote_opener")
                if reasons and gen_text != chosen:
                    reason_counts.update(reasons)
                    mined.append(
                        {
                            "id": f"simpo-onpolicy:{row['id']}",
                            "question_group_id": row["question_group_id"],
                            "response_mode": row["response_mode"],
                            "rejected_reason": ",".join(reasons),
                            "prompt": prompt_msgs,
                            "chosen": chosen,
                            "rejected": gen_text,
                        }
                    )

            completed = min(len(probe_rows), start + len(batch_rows))
            if completed % 16 == 0 or completed == len(probe_rows) or start == 0:
                emit_progress(
                    output_dir,
                    stage="SimPO Madencilik",
                    stage_index=stage_index,
                    total_stages=total_stages,
                    completed=completed,
                    total=len(probe_rows),
                    metrics={"bulunan_hata": len(mined)},
                    started_monotonic=t0,
                )
    finally:
        if prev_use_cache is not None:
            model.config.use_cache = prev_use_cache
        tokenizer.padding_side = prev_padding_side

    # Combine on-policy real errors with curated seed pairs for full failure-mode coverage.
    combined = mined + seed_pairs
    stats = {
        "probed_prompts": len(probe_rows),
        "mined_count": len(mined),
        "seed_count": len(seed_pairs),
        "mined_reason_counts": dict(reason_counts),
    }
    return combined, stats


def _sequence_avg_logps(model: Any, input_ids: Any, attention_mask: Any, labels: Any) -> Any:
    import torch
    import torch.nn.functional as F

    outputs = model(input_ids=input_ids, attention_mask=attention_mask)
    logits = outputs.logits[:, :-1, :]
    shift_labels = labels[:, 1:]
    valid_mask = shift_labels != -100
    safe_labels = shift_labels.masked_fill(~valid_mask, 0)
    per_token_logps = torch.gather(F.log_softmax(logits, dim=-1), dim=-1, index=safe_labels.unsqueeze(-1)).squeeze(-1)
    summed = (per_token_logps * valid_mask).sum(dim=-1)
    lengths = valid_mask.sum(dim=-1)
    return summed, lengths


def _save_simpo_resume_checkpoint(
    resume_dir: Path,
    model: Any,
    tokenizer: Any,
    optimizer: Any,
    *,
    epoch: int,
    completed_pairs_in_epoch: int,
    step_count: int,
    losses: list[float],
    chosen_avg_logps: list[float],
    rejected_avg_logps: list[float],
) -> None:
    """Persist adapter weights and optimizer/progress state atomically during SimPO."""
    import torch

    adapter_dir = resume_dir / "adapter"
    atomic_save_dir(adapter_dir, lambda d: (model.save_pretrained(str(d)), tokenizer.save_pretrained(str(d))))
    state_payload = {
        "epoch": epoch,
        "completed_pairs_in_epoch": completed_pairs_in_epoch,
        "step_count": step_count,
        "losses": losses,
        "chosen_avg_logps": chosen_avg_logps,
        "rejected_avg_logps": rejected_avg_logps,
        "optimizer_state_dict": optimizer.state_dict(),
    }
    state_file = resume_dir / "state.pt"
    tmp_pt = state_file.with_name(f".{state_file.name}.tmp.{os.getpid()}")
    torch.save(state_payload, tmp_pt)
    os.replace(tmp_pt, state_file)


def run_simpo_stage(
    model: Any,
    tokenizer: Any,
    pairs: list[dict[str, Any]],
    output_dir: Path,
    *,
    lr: float = 1e-5,
    epochs: int = 1,
    grad_accum: int = 8,
    max_length: int = 2048,
    beta: float = 2.0,
    gamma: float = 0.5,
    sft_weight: float = 0.25,
    use_bridge_hints: bool = False,
    enable_thinking: bool = False,
    simpo_save_steps: int = 5,
    resume_state_path: Path | None = None,
    stage_index: int = 3,
    total_stages: int = 5,
) -> dict[str, Any]:
    """Run crash-resumable, reference-free SimPO gradient updates directly on the DoRA/LoRA adapter."""
    import torch

    t0 = time.monotonic()
    torch.manual_seed(42)
    model.train()
    device = next(model.parameters()).device
    trainable = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable, lr=lr, weight_decay=0.01)

    encoded_pairs: list[tuple[dict[str, list[int]], dict[str, list[int]]]] = []
    for p in pairs:
        raw_prompt = p.get("prompt") or p.get("prompt_messages")
        if not raw_prompt:
            raise KeyError(f"SimPO pair missing 'prompt'/'prompt_messages': {p.get('id')}")
        base_prompt = (
            inject_pedagogical_move(raw_prompt, response_mode=str(p.get("response_mode") or "guided_retry"))
            if use_bridge_hints
            else raw_prompt
        )
        enc_c = tokenize_with_assistant_mask(
            [*base_prompt, {"role": "assistant", "content": p["chosen"]}],
            tokenizer,
            max_length=max_length,
            enable_thinking=enable_thinking,
        )
        enc_r = tokenize_with_assistant_mask(
            [*base_prompt, {"role": "assistant", "content": p["rejected"]}],
            tokenizer,
            max_length=max_length,
            enable_thinking=enable_thinking,
        )
        encoded_pairs.append((enc_c, enc_r))

    losses: list[float] = []
    chosen_avg_logps: list[float] = []
    rejected_avg_logps: list[float] = []
    start_epoch = 0
    start_pair_idx = 0
    step_count = 0

    resume_dir = output_dir / "simpo_resume"
    state_pt = resume_state_path or (resume_dir / "state.pt")
    if state_pt.is_file():
        saved = torch.load(state_pt, map_location=device, weights_only=False)
        optimizer.load_state_dict(saved["optimizer_state_dict"])
        start_epoch = int(saved.get("epoch", 0))
        start_pair_idx = int(saved.get("completed_pairs_in_epoch", 0))
        step_count = int(saved.get("step_count", 0))
        losses = list(saved.get("losses", []))
        chosen_avg_logps = list(saved.get("chosen_avg_logps", []))
        rejected_avg_logps = list(saved.get("rejected_avg_logps", []))
        print(f"SimPO devam ediliyor: epoch={start_epoch}, tamamlanan_çift={start_pair_idx}, adım={step_count}", flush=True)

    optimizer.zero_grad()
    micro_accum = 0
    total_steps_est = max(1, epochs * ((len(encoded_pairs) + grad_accum - 1) // grad_accum))
    for epoch in range(start_epoch, epochs):
        for idx, (enc_c, enc_r) in enumerate(encoded_pairs, 1):
            if epoch == start_epoch and idx <= start_pair_idx:
                continue
            c_ids = torch.tensor([enc_c["input_ids"]], device=device)
            c_mask = torch.tensor([enc_c["attention_mask"]], device=device)
            c_lbl = torch.tensor([enc_c["labels"]], device=device)

            r_ids = torch.tensor([enc_r["input_ids"]], device=device)
            r_mask = torch.tensor([enc_r["attention_mask"]], device=device)
            r_lbl = torch.tensor([enc_r["labels"]], device=device)

            c_logps, c_len = _sequence_avg_logps(model, c_ids, c_mask, c_lbl)
            r_logps, r_len = _sequence_avg_logps(model, r_ids, r_mask, r_lbl)
            loss = compute_simpo_loss(c_logps, r_logps, c_len, r_len, chosen_nll=c_logps, beta=beta, gamma=gamma, sft_weight=sft_weight)
            if not torch.isfinite(loss):
                raise RuntimeError("SimPO loss NaN/Inf oldu; son sağlam checkpoint korunuyor.")

            c_avg = float((c_logps / c_len.clamp(min=1)).detach().cpu().item())
            r_avg = float((r_logps / r_len.clamp(min=1)).detach().cpu().item())
            chosen_avg_logps.append(c_avg)
            rejected_avg_logps.append(r_avg)

            (loss / grad_accum).backward()
            losses.append(float(loss.detach().cpu().item()))
            micro_accum += 1

            if micro_accum >= grad_accum or idx == len(encoded_pairs):
                torch.nn.utils.clip_grad_norm_(trainable, 1.0)
                optimizer.step()
                optimizer.zero_grad()
                micro_accum = 0
                step_count += 1
                mean_l = round(sum(losses) / max(1, len(losses)), 4)
                margin = round(
                    (sum(chosen_avg_logps) - sum(rejected_avg_logps)) / max(1, len(chosen_avg_logps)),
                    4,
                )
                emit_progress(
                    output_dir,
                    stage="SimPO Hizalama",
                    stage_index=stage_index,
                    total_stages=total_stages,
                    completed=step_count,
                    total=total_steps_est,
                    metrics={"loss": mean_l, "margin": f"{margin:+}", "çift": f"{idx}/{len(encoded_pairs)}"},
                    started_monotonic=t0,
                )
                if step_count % max(1, simpo_save_steps) == 0 or idx == len(encoded_pairs):
                    validate_finite_weights(model)
                    _save_simpo_resume_checkpoint(
                        resume_dir,
                        model,
                        tokenizer,
                        optimizer,
                        epoch=epoch,
                        completed_pairs_in_epoch=idx,
                        step_count=step_count,
                        losses=losses,
                        chosen_avg_logps=chosen_avg_logps,
                        rejected_avg_logps=rejected_avg_logps,
                    )

    validate_finite_weights(model)
    simpo_dir = output_dir / "simpo_adapter"
    atomic_save_dir(simpo_dir, lambda d: (model.save_pretrained(str(d)), tokenizer.save_pretrained(str(d))))
    mean_c = sum(chosen_avg_logps) / max(1, len(chosen_avg_logps))
    mean_r = sum(rejected_avg_logps) / max(1, len(rejected_avg_logps))
    return {
        "pairs_trained": len(encoded_pairs),
        "optimizer_steps": step_count,
        "mean_simpo_loss": round(sum(losses) / max(1, len(losses)), 4),
        "mean_chosen_avg_logp": round(mean_c, 4),
        "mean_rejected_avg_logp": round(mean_r, 4),
        "mean_logp_margin": round(mean_c - mean_r, 4),
        "wall_time_s": round(time.monotonic() - t0, 2),
    }


def write_ollama_modelfile(export_dir: Path, gguf_filename: str, *, enable_thinking: bool = False) -> Path:
    """Write a Qwen3 ChatML Modelfile matched strictly to Qwen3 official sampling parameters."""
    modelfile_path = export_dir / "Modelfile"
    temp = "0.6" if enable_thinking else "0.35"
    top_p = "0.95" if enable_thinking else "0.85"
    content = (
        f"FROM ./{gguf_filename}\n"
        f"PARAMETER temperature {temp}\n"
        f"PARAMETER top_p {top_p}\n"
        "PARAMETER top_k 20\n"
        "PARAMETER repeat_penalty 1.0\n"
        "PARAMETER num_ctx 4096\n"
        'PARAMETER stop "<|im_start|>"\n'
        'PARAMETER stop "<|im_end|>"\n'
    )
    modelfile_path.write_text(content, encoding="utf-8")
    return modelfile_path


def _build_sft_training_arguments(
    *,
    ckpt_root: Path,
    epochs: int,
    lr: float,
    save_steps: int,
    use_bf16: bool,
    warmup_steps: int,
) -> Any:
    """Construct TrainingArguments using inspect guards compatible with both transformers v4 and v5."""
    from transformers import TrainingArguments

    ta_sig = inspect.signature(TrainingArguments.__init__).parameters
    ta_kwargs: dict[str, Any] = {
        "output_dir": str(ckpt_root),
        "num_train_epochs": epochs,
        "per_device_train_batch_size": 1,
        "per_device_eval_batch_size": 1,
        "gradient_accumulation_steps": 8,
        "learning_rate": lr,
        "lr_scheduler_type": "cosine",
        "warmup_steps": warmup_steps,
        "neftune_noise_alpha": 5.0,
        "bf16": use_bf16,
        "fp16": not use_bf16,
        ("eval_strategy" if "eval_strategy" in ta_sig else "evaluation_strategy"): "steps",
        "eval_steps": save_steps,
        "save_strategy": "steps",
        "save_steps": save_steps,
        "save_total_limit": 3,
        "load_best_model_at_end": True,
        "metric_for_best_model": "eval_loss",
        "logging_steps": 5,
        "disable_tqdm": False,
        "report_to": "none",
        "seed": 42,
    }
    return TrainingArguments(**ta_kwargs)


def run_preflight_checks(args: argparse.Namespace) -> dict[str, Any]:
    """Verify CUDA, TrainingArguments, DataCollatorForSeq2Seq, PEFT DoRA, and llama.cpp tools before downloading weights."""
    import peft
    import torch
    import transformers
    from transformers import DataCollatorForSeq2Seq

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU gerekli (Colab Pro A100/L4 veya Kaggle T4)")

    with tempfile.TemporaryDirectory(prefix="eristem_preflight_") as tmp_dir:
        _ = _build_sft_training_arguments(
            ckpt_root=Path(tmp_dir),
            epochs=args.epochs,
            lr=args.lr,
            save_steps=args.save_steps,
            use_bf16=torch.cuda.get_device_capability(0)[0] >= 8,
            warmup_steps=4,
        )
    _ = inspect.signature(DataCollatorForSeq2Seq.__init__).parameters

    if args.export_gguf:
        convert_py = args.llama_cpp_dir / "convert_hf_to_gguf.py"
        quant_bin = args.llama_cpp_dir / "build/bin/llama-quantize"
        if not convert_py.is_file() or not quant_bin.is_file():
            raise FileNotFoundError(f"llama.cpp export araçları eksik: {convert_py}, {quant_bin}")
        subprocess.run([sys.executable, str(convert_py), "--help"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([str(quant_bin), "--help"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return {
        "preflight_ok": True,
        "gpu": torch.cuda.get_device_name(0),
        "vram_gb": round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 1),
        "transformers": transformers.__version__,
        "peft": peft.__version__,
        "torch": torch.__version__,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--lr", type=float, default=5e-5)
    parser.add_argument("--lora-r", type=int, default=32)
    parser.add_argument("--lora-alpha", type=int, default=64)
    parser.add_argument("--max-length", type=int, default=2048)
    parser.add_argument("--load-in-4bit", action="store_true", help="Force 4-bit NF4 (auto on <sm_80 T4 GPUs)")
    parser.add_argument("--no-dora", action="store_true", help="Disable DoRA weight decomposition")
    parser.add_argument("--use-bridge-hints", action="store_true", help="Inject zero-skew Bridge pedagogical moves")
    parser.add_argument("--run-simpo", action="store_true", help="Run stage-2 on-policy SimPO alignment")
    parser.add_argument("--merge", action="store_true", help="Merge adapter weights into base model for serving")
    parser.add_argument("--export-gguf", action="store_true", help="Convert merged weights to Q4_K_M GGUF via llama.cpp")
    parser.add_argument("--llama-cpp-dir", type=Path, default=Path("/content/llama.cpp"))
    parser.add_argument("--save-steps", type=int, default=20, help="HF Trainer checkpoint interval in optimizer steps")
    parser.add_argument("--simpo-save-steps", type=int, default=5, help="SimPO checkpoint interval in optimizer steps")
    parser.add_argument("--simpo-lr", type=float, default=1e-5, help="SimPO learning rate (e.g. 3e-6 for v5)")
    parser.add_argument("--simpo-sft-weight", type=float, default=0.25, help="SFT regularizer weight inside SimPO to preserve Turkish fluency")
    parser.add_argument("--enable-thinking", action="store_true", help="Train with native Qwen3 <think>...</think> scratchpad (auto for v5 packs)")
    parser.add_argument("--gguf-quant", default="Q4_K_M", choices=("Q4_K_M", "Q8_0"), help="GGUF quantization target")
    parser.add_argument("--force-restart", action="store_true", help="Ignore prior checkpoints and restart from scratch")
    parser.add_argument("--bundle", action="store_true", help="Create reusable offline tar.gz bundle + SHA-256 manifest")
    parser.add_argument("--bundle-include-merged", action="store_true", help="Also package merged_model into a tar archive")
    parser.add_argument("--bundle-only", action="store_true", help="Only build downloadable bundle from existing output-dir")
    parser.add_argument("--train-all-turns", action="store_true", help="Train loss on all assistant turns in multi-turn dialogues")
    parser.add_argument("--preflight-only", action="store_true", help="Verify TrainingArguments, PEFT, GPU and GGUF tools before training")
    args = parser.parse_args()

    if args.preflight_only:
        print(json.dumps(run_preflight_checks(args), ensure_ascii=False, indent=2))
        return

    if args.bundle_only:
        bundle_info = build_artifact_bundle(
            args.output_dir,
            data_dir=args.data_dir if args.data_dir.is_dir() else None,
            include_merged=args.bundle_include_merged,
        )
        print(json.dumps(bundle_info, ensure_ascii=False, indent=2))
        return

    manifest = verify_training_pack(args.data_dir)
    enable_thinking = bool(args.enable_thinking or manifest.get("enable_thinking"))
    input_manifest_sha256 = hashlib.sha256((args.data_dir / "manifest.json").read_bytes()).hexdigest()
    train_sft_sha256 = hashlib.sha256((args.data_dir / "train_sft.jsonl").read_bytes()).hexdigest()
    dev_sft_sha256 = hashlib.sha256((args.data_dir / "dev_sft.jsonl").read_bytes()).hexdigest()
    train_rows = load_jsonl(args.data_dir / "train_sft.jsonl")
    dev_rows = load_jsonl(args.data_dir / "dev_sft.jsonl")
    simpo_seed_path = args.data_dir / "simpo_seed_train.jsonl"
    seed_pairs = load_jsonl(simpo_seed_path) if simpo_seed_path.is_file() else []

    args.output_dir.mkdir(parents=True, exist_ok=True)
    run_sig = build_run_signature(
        model=args.model,
        epochs=args.epochs,
        lr=args.lr,
        lora_r=args.lora_r,
        lora_alpha=args.lora_alpha,
        max_length=args.max_length,
        use_dora=not args.no_dora,
        use_bridge_hints=args.use_bridge_hints,
        run_simpo=args.run_simpo,
        input_manifest_sha256=input_manifest_sha256,
        train_sft_sha256=train_sft_sha256,
        dev_sft_sha256=dev_sft_sha256,
    )
    run_state = load_or_init_run_state(args.output_dir, run_sig, force_restart=args.force_restart)

    import torch
    from datasets import Dataset
    from peft import LoraConfig, PeftModel, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, DataCollatorForSeq2Seq, Trainer, TrainingArguments

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU gerekli (Colab Pro A100/L4 veya Kaggle T4)")

    major, _minor = torch.cuda.get_device_capability(0)
    use_bf16 = major >= 8
    use_4bit = args.load_in_4bit or (major < 8)
    compute_dtype = torch.bfloat16 if use_bf16 else torch.float16

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model_kwargs: dict[str, Any] = {"torch_dtype": compute_dtype, "device_map": {"": 0}}
    if use_4bit:
        model_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=compute_dtype,
        )
    elif major >= 8:
        try:
            import flash_attn  # noqa: F401
            model_kwargs["attn_implementation"] = "flash_attention_2"
        except ImportError:
            pass

    base_model = AutoModelForCausalLM.from_pretrained(args.model, **model_kwargs)
    base_model.config.use_cache = False
    if use_4bit:
        for name, param in base_model.named_parameters():
            param.requires_grad = False
            if "norm" in name.lower() and param.dtype in (torch.float16, torch.bfloat16):
                param.data = param.data.to(torch.float32)
    base_model.enable_input_require_grads()
    base_model.gradient_checkpointing_enable()

    sft_dir = args.output_dir / "sft_adapter"
    simpo_dir = args.output_dir / "simpo_adapter"
    simpo_resume_adapter = args.output_dir / "simpo_resume" / "adapter"
    simpo_resume_state = args.output_dir / "simpo_resume" / "state.pt"
    sft_done = run_state["stages"]["sft"]["done"] and verify_complete_marker(sft_dir)
    simpo_done = run_state["stages"]["simpo"]["done"] and verify_complete_marker(simpo_dir)

    report: dict[str, Any] = dict(run_state.get("report") or {})
    report.update(
        {
            "model": args.model,
            "gpu": torch.cuda.get_device_name(0),
            "bf16": use_bf16,
            "load_in_4bit": use_4bit,
            "dora": not args.no_dora,
            "rslora": True,
            "use_bridge_hints": args.use_bridge_hints,
            "enable_thinking": enable_thinking,
            "train_examples": len(train_rows),
            "dev_examples": len(dev_rows),
            "input_manifest_sha256": input_manifest_sha256,
            "run_signature_sha256": run_sig["signature_sha256"],
        }
    )

    if args.run_simpo and simpo_done:
        print("SimPO aşaması daha önce tamamlanmış; doğrulanmış simpo_adapter yükleniyor.", flush=True)
        model = PeftModel.from_pretrained(base_model, str(simpo_dir), is_trainable=True)
    elif sft_done:
        if args.run_simpo and simpo_resume_state.is_file() and verify_complete_marker(simpo_resume_adapter):
            print("Yarım kalmış SimPO checkpoint'i bulundu; simpo_resume/adapter yükleniyor.", flush=True)
            model = PeftModel.from_pretrained(base_model, str(simpo_resume_adapter), is_trainable=True)
        else:
            print("SFT aşaması daha önce tamamlanmış; doğrulanmış sft_adapter yükleniyor.", flush=True)
            # Merge veya değerlendirme için adaptörü eğitilebilir yüklemek ek gradyan
            # belleği ayırır. Sadece SimPO devam edecekse eğitim modu gerekir.
            adapter_is_trainable = bool(args.run_simpo and not simpo_done)
            model = PeftModel.from_pretrained(
                base_model,
                str(sft_dir),
                is_trainable=adapter_is_trainable,
            )
    else:
        peft_config = LoraConfig(
            r=args.lora_r,
            lora_alpha=args.lora_alpha,
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM",
            target_modules=TARGET_MODULES,
            use_rslora=True,
            use_dora=not args.no_dora,
        )
        model = get_peft_model(base_model, peft_config)
        param_stats = collect_trainable_param_stats(model)
        report["param_stats"] = param_stats

        train_encoded = [
            tokenize_with_assistant_mask(
                prepare_sft_messages(r, use_bridge_hints=args.use_bridge_hints),
                tokenizer,
                max_length=args.max_length,
                train_on_all_assistant_turns=args.train_all_turns,
                enable_thinking=enable_thinking,
            )
            for r in train_rows
        ]
        dev_encoded = [
            tokenize_with_assistant_mask(
                prepare_sft_messages(r, use_bridge_hints=args.use_bridge_hints),
                tokenizer,
                max_length=args.max_length,
                train_on_all_assistant_turns=args.train_all_turns,
                enable_thinking=enable_thinking,
            )
            for r in dev_rows
        ]
        total_train_tokens = sum(len(x["input_ids"]) for x in train_encoded) * args.epochs
        total_sft_steps = max(1, math.ceil(len(train_encoded) / 8) * args.epochs)
        warmup_steps = max(1, round(total_sft_steps * 0.08))
        train_ds = Dataset.from_list(train_encoded)
        dev_ds = Dataset.from_list(dev_encoded)
        collator_sig = inspect.signature(DataCollatorForSeq2Seq.__init__).parameters
        collator_kw: dict[str, Any] = {"pad_to_multiple_of": 8, "label_pad_token_id": -100}
        if "processing_class" in collator_sig:
            collator_kw["processing_class"] = tokenizer
        else:
            collator_kw["tokenizer"] = tokenizer
        collator = DataCollatorForSeq2Seq(**collator_kw)

        ckpt_root = args.output_dir / "sft_checkpoints"
        resume_ckpt = find_latest_valid_checkpoint(ckpt_root)
        if resume_ckpt:
            print(f"Sağlam SFT checkpoint'inden devam ediliyor: {resume_ckpt}", flush=True)

        sft_args = _build_sft_training_arguments(
            ckpt_root=ckpt_root,
            epochs=args.epochs,
            lr=args.lr,
            save_steps=args.save_steps,
            use_bf16=use_bf16,
            warmup_steps=warmup_steps,
        )
        total_stages = 2 + int(args.run_simpo) + int(args.merge or args.export_gguf) + int(args.bundle or args.bundle_include_merged)
        trainer = Trainer(
            model=model,
            args=sft_args,
            train_dataset=train_ds,
            eval_dataset=dev_ds,
            data_collator=collator,
            callbacks=[_build_hf_progress_callback(args.output_dir, stage_index=2, total_stages=total_stages)],
        )
        torch.cuda.reset_peak_memory_stats()
        sft_t0 = time.monotonic()
        trainer.train(resume_from_checkpoint=str(resume_ckpt) if resume_ckpt else None)
        sft_wall_s = time.monotonic() - sft_t0
        peak_vram_gb = torch.cuda.max_memory_allocated() / (1024**3)
        validate_finite_weights(model)
        eval_metrics = trainer.evaluate()
        sft_telemetry = collect_trainer_telemetry(
            trainer.state.log_history,
            eval_metrics,
            train_wall_time_s=sft_wall_s,
            total_train_tokens=total_train_tokens,
            peak_vram_gb=peak_vram_gb,
        )

        atomic_save_dir(sft_dir, lambda d: (model.save_pretrained(str(d)), tokenizer.save_pretrained(str(d))))
        report["sft_eval_loss"] = sft_telemetry["eval_loss"]
        report["sft_telemetry"] = sft_telemetry
        run_state["stages"]["sft"] = {"done": True, "completed_at_epoch_s": int(time.time())}
        run_state["report"] = report
        atomic_write_json(args.output_dir / "train_state.json", run_state)
        atomic_write_json(args.output_dir / "train_report.json", report)

    if "param_stats" not in report:
        report["param_stats"] = collect_trainable_param_stats(model)

    total_stages = 2 + int(args.run_simpo) + int(args.merge or args.export_gguf) + int(args.bundle or args.bundle_include_merged)
    if args.run_simpo and not simpo_done:
        pairs_path = args.output_dir / "simpo_pairs.json"
        mining_stats_path = args.output_dir / "simpo_mining_stats.json"
        if run_state["stages"]["simpo_mining"]["done"] and pairs_path.is_file() and mining_stats_path.is_file():
            print("Önceden çıkarılmış simpo_pairs.json yükleniyor.", flush=True)
            pairs = json.loads(pairs_path.read_text(encoding="utf-8"))
            mining_stats = json.loads(mining_stats_path.read_text(encoding="utf-8"))
        else:
            pairs, mining_stats = mine_on_policy_simpo_pairs(
                model,
                tokenizer,
                train_rows,
                seed_pairs,
                use_bridge_hints=args.use_bridge_hints,
                enable_thinking=enable_thinking,
                output_dir=args.output_dir,
                stage_index=3,
                total_stages=total_stages,
            )
            atomic_write_json(pairs_path, pairs)
            atomic_write_json(mining_stats_path, mining_stats)
            run_state["stages"]["simpo_mining"] = {"done": True, "completed_at_epoch_s": int(time.time())}
            atomic_write_json(args.output_dir / "train_state.json", run_state)

        simpo_metrics = run_simpo_stage(
            model,
            tokenizer,
            pairs,
            args.output_dir,
            lr=args.simpo_lr,
            max_length=args.max_length,
            sft_weight=args.simpo_sft_weight,
            use_bridge_hints=args.use_bridge_hints,
            enable_thinking=enable_thinking,
            simpo_save_steps=args.simpo_save_steps,
            resume_state_path=simpo_resume_state if simpo_resume_state.is_file() and verify_complete_marker(simpo_resume_adapter) else None,
            stage_index=3,
            total_stages=total_stages,
        )
        report["simpo"] = {**simpo_metrics, "mining": mining_stats}
        run_state["stages"]["simpo"] = {"done": True, "completed_at_epoch_s": int(time.time())}
        # SimPO modifies active adapter weights; force a fresh merge/GGUF export over SFT outputs.
        run_state["stages"]["merge"] = {"done": False}
        if "gguf" in run_state["stages"]:
            run_state["stages"]["gguf"] = {"done": False}
        run_state["report"] = report
        atomic_write_json(args.output_dir / "train_state.json", run_state)
        atomic_write_json(args.output_dir / "train_report.json", report)

    merged_dir = args.output_dir / "merged_model"
    merge_done = run_state["stages"]["merge"]["done"] and verify_complete_marker(merged_dir)
    if (args.merge or args.export_gguf) and not merge_done:
        merge_stage_idx = 3 + int(args.run_simpo)
        emit_progress(args.output_dir, stage="Model Merge", stage_index=merge_stage_idx, total_stages=total_stages, completed=0, total=1, note="başlıyor")
        if use_4bit:
            print("Not: En temiz merge için BF16 model ağırlığı önerilir; 4-bit merge uygulanıyor.", flush=True)
        merged = model.merge_and_unload()
        atomic_save_dir(merged_dir, lambda d: (merged.save_pretrained(str(d)), tokenizer.save_pretrained(str(d))))
        report["merged_dir"] = str(merged_dir)
        run_state["stages"]["merge"] = {"done": True, "completed_at_epoch_s": int(time.time())}
        run_state["report"] = report
        atomic_write_json(args.output_dir / "train_state.json", run_state)
        atomic_write_json(args.output_dir / "train_report.json", report)
        emit_progress(args.output_dir, stage="Model Merge", stage_index=merge_stage_idx, total_stages=total_stages, completed=1, total=1, note="tamamlandı")

    quant_label = args.gguf_quant.upper()
    gguf_out = args.output_dir / f"history-coach-{quant_label.lower()}.gguf"
    gguf_done = run_state["stages"]["gguf"]["done"] and gguf_out.is_file()
    if args.export_gguf and not gguf_done:
        convert_py = args.llama_cpp_dir / "convert_hf_to_gguf.py"
        quant_bin = args.llama_cpp_dir / "build/bin/llama-quantize"
        with tempfile.TemporaryDirectory(prefix="eristem_gguf_") as tmp_dir:
            tmp_path = Path(tmp_dir)
            f16_gguf = tmp_path / "history-coach-f16.gguf"
            tmp_quant = tmp_path / gguf_out.name
            subprocess.run([sys.executable, str(convert_py), str(merged_dir), "--outfile", str(f16_gguf)], check=True)
            subprocess.run([str(quant_bin), str(f16_gguf), str(tmp_quant), quant_label], check=True)
            f16_gguf.unlink(missing_ok=True)
            tmp_drive_gguf = gguf_out.with_name(f".{gguf_out.name}.tmp.{os.getpid()}")
            shutil.copy2(tmp_quant, tmp_drive_gguf)
            os.replace(tmp_drive_gguf, gguf_out)
        write_ollama_modelfile(args.output_dir, gguf_out.name, enable_thinking=enable_thinking)
        report["gguf_path"] = str(gguf_out)
        run_state["stages"]["gguf"] = {"done": True, "completed_at_epoch_s": int(time.time())}
        run_state["report"] = report
        atomic_write_json(args.output_dir / "train_state.json", run_state)

    atomic_write_json(args.output_dir / "train_report.json", report)
    if args.bundle or args.bundle_include_merged:
        report["bundle"] = build_artifact_bundle(
            args.output_dir,
            data_dir=args.data_dir,
            include_merged=args.bundle_include_merged,
        )
        run_state["report"] = report
        atomic_write_json(args.output_dir / "train_state.json", run_state)
        atomic_write_json(args.output_dir / "train_report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
