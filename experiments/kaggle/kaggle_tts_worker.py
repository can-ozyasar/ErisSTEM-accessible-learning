"""Serve approved TTS jobs from a private Kaggle GPU notebook.

Attach ``muhammedcanozyasar/eristem-tts-v5-grouped-quality`` as a private
kernel source. The runner refuses to start unless it finds its checksum-bound
V5 weight, then reconstructs the immutable base checkpoint at the recorded
revision. No student endpoint is exposed through this worker.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import requests

KERNEL_SOURCE = "muhammedcanozyasar/eristem-tts-v5-grouped-quality"
MODEL_REPOSITORY = "ResembleAI/chatterbox"
MODEL_REVISION = "5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18"
CHATTERBOX_COMMIT = "5de7a54aa4e5e2baadb0182dde554908b48b85c2"
VOICE_REPOSITORY = "omersaidd/tts_nisan_kumru_tur"
VOICE_REVISION = "678712b026da89058feb010886de23983cc8563b"
MODEL_FILES = ("ve.pt", "t3_mtl23ls_v3.safetensors", "s3gen.pt", "grapheme_mtl_merged_expanded_v1.json", "conds.pt", "Cangjie5_TC.json")
TRAINED_OUTPUT_DIR = "eristem-private-chatterbox-v3-finetune-v5"
EXPECTED_MODEL_SHA256 = "8ec3a3312b9586a8650c38d2c8e8e8b6214851f13afbaa935ed4c9d598af8503"
VOICE_VERSION = "eristem-tts-v5-grouped-quality"
MAX_CHUNK_CHARS = 220
MAX_AUDIO_BYTES = 8 * 1024 * 1024


def secret(name: str) -> str:
    value = os.getenv(name, "").strip()
    if value:
        return value
    try:
        from kaggle_secrets import UserSecretsClient

        return UserSecretsClient().get_secret(name).strip()
    except Exception as error:
        raise RuntimeError(f"Kaggle Secret gerekli: {name}") from error


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def install_runtime() -> None:
    commands = (
        [sys.executable, "-m", "pip", "install", "--quiet", "--upgrade", "pip"],
        [sys.executable, "-m", "pip", "uninstall", "--yes", "torchvision", "peft"],
        [sys.executable, "-m", "pip", "install", "--quiet", "--upgrade", "datasets==3.6.0", "transformers==4.52.4", "accelerate==1.7.0", "soundfile>=0.12", "librosa>=0.10", "safetensors"],
        [sys.executable, "-m", "pip", "install", "--quiet", f"git+https://github.com/resemble-ai/chatterbox.git@{CHATTERBOX_COMMIT}"],
    )
    for command in commands:
        subprocess.run(command, check=True)


def trained_weight() -> Path:
    paths = [path for path in Path("/kaggle/input").rglob("t3_mtl23ls_v3.safetensors") if path.parent.name == TRAINED_OUTPUT_DIR]
    if len(paths) != 1:
        raise RuntimeError("verified_v5_t3_weight_not_found")
    weight = paths[0]
    manifests, metadata = list(weight.parent.glob("artifact_manifest.json")), list(weight.parent.glob("run_metadata.json"))
    if len(manifests) != 1 or len(metadata) != 1:
        raise RuntimeError("verified_v5_t3_metadata_not_found")
    try:
        manifest = json.loads(manifests[0].read_text(encoding="utf-8"))
        run = json.loads(metadata[0].read_text(encoding="utf-8"))
        item = manifest["files"][0]
    except (OSError, KeyError, IndexError, TypeError, json.JSONDecodeError) as error:
        raise RuntimeError("verified_v5_t3_metadata_invalid") from error
    if (run.get("candidate") != "chatterbox-multilingual-v3-t3-cross-reference-v5-grouped-quality"
            or item.get("path") != weight.name or item.get("bytes") != weight.stat().st_size
            or item.get("sha256") != EXPECTED_MODEL_SHA256 or sha256(weight) != EXPECTED_MODEL_SHA256):
        raise RuntimeError("verified_v5_t3_checksum_mismatch")
    return weight


def reference_waveform():
    import librosa
    import numpy as np
    from datasets import load_dataset

    source = load_dataset(VOICE_REPOSITORY, split="train", streaming=True, revision=VOICE_REVISION)
    for position, row in enumerate(source, start=1):
        if position > 128:
            break
        if position == 1:
            continue
        audio = row.get("audio") if isinstance(row, dict) else None
        if not isinstance(audio, dict) or not isinstance(audio.get("sampling_rate"), int):
            continue
        samples = np.asarray(audio.get("array"), dtype=np.float32)
        if samples.ndim == 2:
            samples = samples.mean(axis=1)
        rate = audio["sampling_rate"]
        if samples.ndim != 1 or rate <= 0 or not 8 <= len(samples) / rate <= 12:
            continue
        peak, rms = float(np.max(np.abs(samples))), float(np.sqrt(np.mean(samples * samples)))
        clipping = float(np.mean(np.abs(samples) >= 0.999))
        if not 0.005 <= rms <= 0.5 or peak <= 0.02 or clipping > 0.002:
            continue
        if rate != 24_000:
            samples = librosa.resample(samples, orig_sr=rate, target_sr=24_000)
        return samples
    raise RuntimeError("verified_reference_not_found")


def chunks(text: str) -> list[str]:
    values, current = [], ""
    for word in text.split():
        if len(word) > MAX_CHUNK_CHARS:
            raise ValueError("text_word_too_long")
        candidate = f"{current} {word}" if current else word
        if len(candidate) > MAX_CHUNK_CHARS:
            values.append(current)
            current = word
        else:
            current = candidate
    if current:
        values.append(current)
    if not values:
        raise ValueError("text_empty")
    return values


def load():
    import soundfile as sf
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    from huggingface_hub import snapshot_download

    if not torch.cuda.is_available():
        raise RuntimeError("cuda_required")
    tuned = trained_weight()
    checkpoint = Path(snapshot_download(repo_id=MODEL_REPOSITORY, revision=MODEL_REVISION, allow_patterns=list(MODEL_FILES)))
    if any(not (checkpoint / name).is_file() for name in MODEL_FILES):
        raise RuntimeError("pinned_base_checkpoint_incomplete")
    temporary = Path(tempfile.mkdtemp(prefix="eristem-tts-worker-", dir="/kaggle/working"))
    reference = temporary / "reference.wav"
    sf.write(reference, reference_waveform(), 24_000, subtype="PCM_16")
    model_dir = temporary / "checkpoint"
    model_dir.mkdir()
    for name in MODEL_FILES:
        (model_dir / name).symlink_to(tuned if name == "t3_mtl23ls_v3.safetensors" else checkpoint / name)
    return ChatterboxMultilingualTTS.from_local(str(model_dir), device="cuda", t3_model="v3"), reference, temporary


def synthesize(model, reference: Path, job: dict) -> bytes:
    import numpy as np
    import soundfile as sf
    import torch

    if job.get("voice_version") != VOICE_VERSION:
        raise RuntimeError("unsupported_voice_version")
    seed = int(hashlib.sha256(str(job["id"]).encode()).hexdigest()[:8], 16)
    waves = []
    for position, text in enumerate(chunks(str(job["text"]))):
        random.seed(seed + position)
        np.random.seed(seed + position)
        torch.manual_seed(seed + position)
        torch.cuda.manual_seed_all(seed + position)
        with torch.inference_mode():
            samples = model.generate(text, language_id="tr", audio_prompt_path=str(reference)).detach().float().cpu().numpy().squeeze()
        if samples.ndim != 1 or not samples.size or not np.isfinite(samples).all():
            raise RuntimeError("invalid_audio")
        if waves:
            waves.append(np.zeros(int(model.sr * 0.12), dtype=np.float32))
        waves.append(samples * 0.60)
    output = io.BytesIO()
    sf.write(output, np.concatenate(waves), model.sr, format="WAV", subtype="PCM_16")
    wav = output.getvalue()
    if len(wav) > MAX_AUDIO_BYTES:
        raise RuntimeError("audio_too_large")
    return wav


def main() -> None:
    bridge, token = secret("ERISTEM_TTS_BRIDGE_URL").rstrip("/"), secret("ERISTEM_TTS_WORKER_TOKEN")
    install_runtime()
    model, reference, temporary = load()
    headers = {"X-Kaggle-Tts-Worker-Token": token}
    try:
        while True:
            response = requests.get(f"{bridge}/v1/kaggle-tts/worker/jobs/next", headers=headers, timeout=35)
            if response.status_code == 204:
                time.sleep(2)
                continue
            response.raise_for_status()
            job, started = response.json(), time.monotonic()
            wav = synthesize(model, reference, job)
            result = {"lease_token": job["lease_token"], "wav_base64": base64.b64encode(wav).decode(), "model": f"chatterbox-v3-t3-v5@{EXPECTED_MODEL_SHA256[:12]}", "synthesis_ms": int((time.monotonic() - started) * 1000)}
            requests.post(f"{bridge}/v1/kaggle-tts/worker/jobs/{job['id']}/result", headers=headers, json=result, timeout=65).raise_for_status()
    finally:
        shutil.rmtree(temporary, ignore_errors=True)


if __name__ == "__main__":
    main()
