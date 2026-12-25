#!/usr/bin/env python3
"""Safe, integrity-checked Hugging Face Hub uploader for ErişSTEM model packages.

Enforces:
1. Forbidden/copyrighted/private file blocklist (never leaks .env, PDFs, WAVs, private JSONLs).
2. Valid Hugging Face YAML frontmatter in README.md.
3. Exact SHA-256 verification for known weight artifacts when present.
4. Supports `--dry-run` before touching Hugging Face Hub.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

MODEL_DIRS = {
    "intent": ROOT / "1-eristem-voice-intent-router-berturk-int8",
    "llm": ROOT / "2-eristem-history-coach-14b-v52-sft",
    "tts": ROOT / "3-eristem-chatterbox-tr-t3-v5",
}

EXPECTED_SHA256 = {
    "model_int8.onnx": "7d89454f76316efd8f0c4240804556ba2a304479dbb641cd4634bb4d78ca6d1b",
    "t3_mtl23ls_v3.safetensors": "8ec3a3312b9586a8650c38d2c8e8e8b6214851f13afbaa935ed4c9d598af8503",
}

FORBIDDEN_PATTERNS = (
    re.compile(r"(^|/)\.env(\.|$)", re.I),
    re.compile(r"\.(pdf|wav|mp3|flac|db|sqlite|pem|key)$", re.I),
    re.compile(r"(closed_test|sealed_test|train_sft|dev_sft|simpo_pairs|eval_closed_test_)", re.I),
)

IGNORE_UPLOAD = ["WEIGHTS_PLACEMENT.md", "__pycache__", "*.pyc", ".DS_Store", "_COMPLETE.json"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_package(pkg_dir: Path, model_key: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not pkg_dir.is_dir():
        return [f"Directory missing: {pkg_dir}"], warnings

    readme = pkg_dir / "README.md"
    if not readme.is_file():
        errors.append("Missing README.md Model Card")
    else:
        text = readme.read_text(encoding="utf-8")
        if not text.startswith("---\n") or "\n---\n" not in text[4:]:
            errors.append("README.md is missing valid Hugging Face YAML frontmatter (--- ... ---)")

    if not (pkg_dir / "LICENSE").is_file():
        errors.append("Missing LICENSE file")

    has_weights = False
    for path in sorted(pkg_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(pkg_dir).as_posix()
        for pat in FORBIDDEN_PATTERNS:
            if pat.search(rel):
                errors.append(f"FORBIDDEN private/copyrighted file detected: {rel}")
        if path.suffix in {".onnx", ".gguf", ".safetensors", ".bin"}:
            has_weights = True
        if path.name in EXPECTED_SHA256:
            actual = sha256_file(path)
            if actual != EXPECTED_SHA256[path.name]:
                errors.append(f"SHA-256 mismatch for {rel}: got {actual}, expected {EXPECTED_SHA256[path.name]}")

    if not has_weights:
        if model_key == "intent":
            errors.append("Missing model_int8.onnx in intent package")
        else:
            warnings.append(
                f"No weight binary found locally in {pkg_dir.name} yet. "
                f"Follow {pkg_dir.name}/WEIGHTS_PLACEMENT.md to attach weights (or upload directly from Colab/Kaggle)."
            )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Safely publish an ErişSTEM model package to Hugging Face Hub")
    parser.add_argument("--model", required=True, choices=tuple(MODEL_DIRS.keys()))
    parser.add_argument("--repo-id", required=True, help="Target HF repo, e.g. username/eristem-voice-intent-router-berturk-int8")
    parser.add_argument("--private", action="store_true", help="Create/keep repository private (recommended for initial check or TTS preview)")
    parser.add_argument("--dry-run", action="store_true", help="Run all safety, YAML, and checksum audits without uploading")
    args = parser.parse_args()

    pkg_dir = MODEL_DIRS[args.model]
    errors, warnings = audit_package(pkg_dir, args.model)

    print(f"=== Hugging Face Release Audit: {pkg_dir.name} ===")
    for w in warnings:
        print(f"WARN:  {w}")
    for e in errors:
        print(f"ERROR: {e}")

    if errors:
        print("FAILED: Resolve all errors above before uploading.")
        return 1

    if args.dry_run:
        print(f"DRY-RUN PASSED: {pkg_dir.name} is clean and ready for `{args.repo_id}`.")
        return 0

    if warnings:
        print("STOPPED: Weight binaries are not placed locally yet (see WARN above).")
        return 2

    try:
        from huggingface_hub import HfApi
    except ImportError:
        print("ERROR: Install huggingface_hub first: pip install huggingface_hub")
        return 1

    api = HfApi()
    api.create_repo(repo_id=args.repo_id, repo_type="model", private=args.private, exist_ok=True)
    api.upload_folder(
        folder_path=str(pkg_dir),
        repo_id=args.repo_id,
        repo_type="model",
        ignore_patterns=IGNORE_UPLOAD,
    )
    print(f"PUBLISHED: https://huggingface.co/{args.repo_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
