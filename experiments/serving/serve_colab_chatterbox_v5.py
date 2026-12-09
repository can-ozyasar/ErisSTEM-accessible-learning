"""Prepare verified V5 weights/reference audio and serve Chatterbox V5 TTS on Colab T4/L4."""
from __future__ import annotations

import argparse
import hashlib
import os
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

from _tunnel_utils import supervise_tunnel, wait_http_ready

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps/api"

EXPECTED_MODEL_SHA256 = "8ec3a3312b9586a8650c38d2c8e8e8b6214851f13afbaa935ed4c9d598af8503"
MODEL_NAME = "t3_mtl23ls_v3.safetensors"
KAGGLE_KERNEL_SOURCE = "muhammedcanozyasar/eristem-tts-v5-grouped-quality"
MODEL_REPOSITORY = "ResembleAI/chatterbox"
MODEL_REVISION = "5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18"
CHATTERBOX_COMMIT = "5de7a54aa4e5e2baadb0182dde554908b48b85c2"
VOICE_REPOSITORY = "omersaidd/tts_nisan_kumru_tur"
VOICE_REVISION = "678712b026da89058feb010886de23983cc8563b"
BASE_MODEL_FILES = (
    "ve.pt",
    "s3gen.pt",
    "grapheme_mtl_merged_expanded_v1.json",
    "conds.pt",
    "Cangjie5_TC.json",
)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def install_chatterbox_runtime() -> None:
    """Install pinned Chatterbox runtime deps cleanly for Colab T4/L4 GPUs."""
    commands = (
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "-q",
            "--upgrade",
            "datasets==3.6.0",
            "transformers==4.52.4",
            "accelerate==1.7.0",
            "diffusers==0.33.1",
            "soundfile>=0.12",
            "librosa>=0.10",
            "safetensors",
            "huggingface-hub",
            "conformer==0.3.2",
            "omegaconf",
            "einops",
            "onnx",
            "pyloudnorm",
            "resemble-perth @ git+https://github.com/resemble-ai/Perth.git@master",
        ],
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "-q",
            "--no-deps",
            "s3tokenizer",
            f"git+https://github.com/resemble-ai/chatterbox.git@{CHATTERBOX_COMMIT}",
        ],
    )
    for cmd in commands:
        subprocess.run(cmd, check=True)


def ensure_v5_weight(
    model_dir: Path,
    *,
    weight_path: Path | None = None,
    kaggle_kernel: str = KAGGLE_KERNEL_SOURCE,
    kaggle_pull: bool = False,
) -> Path:
    """Resolve and SHA-256 verify the fine-tuned V5 T3 weight."""
    model_dir.mkdir(parents=True, exist_ok=True)
    target = model_dir / MODEL_NAME
    if target.is_file() and file_sha256(target) == EXPECTED_MODEL_SHA256:
        return target

    if weight_path and weight_path.is_file():
        if file_sha256(weight_path) != EXPECTED_MODEL_SHA256:
            raise RuntimeError(f"V5 ağırlık SHA-256 uyuşmuyor: {weight_path}")
        shutil.copy2(weight_path, target)
        return target

    # On Kaggle notebooks, attached output datasets sit directly under /kaggle/input.
    kaggle_input = Path("/kaggle/input")
    if kaggle_input.is_dir():
        for cand in kaggle_input.rglob(MODEL_NAME):
            if cand.is_file() and file_sha256(cand) == EXPECTED_MODEL_SHA256:
                shutil.copy2(cand, target)
                return target

    if kaggle_pull:
        tmp_dl = model_dir / "_kaggle_pull"
        tmp_dl.mkdir(parents=True, exist_ok=True)
        subprocess.run(["kaggle", "kernels", "output", kaggle_kernel, "-p", str(tmp_dl)], check=True)
        candidates = [p for p in tmp_dl.rglob(MODEL_NAME) if p.is_file()]
        for cand in candidates:
            if file_sha256(cand) == EXPECTED_MODEL_SHA256:
                shutil.copy2(cand, target)
                shutil.rmtree(tmp_dl, ignore_errors=True)
                return target
        shutil.rmtree(tmp_dl, ignore_errors=True)
        raise RuntimeError(f"Kaggle çıktısında doğrulanan V5 ağırlığı bulunamadı: {kaggle_kernel}")

    raise FileNotFoundError(
        f"{target} bulunamadı veya SHA-256 eşleşmiyor ({EXPECTED_MODEL_SHA256[:12]}...). "
        "--weight-path ile dosya yolunu verin ya da --kaggle-pull ekleyin."
    )


def ensure_base_chatterbox_files(model_dir: Path) -> None:
    """Download frozen ResembleAI/chatterbox base artifacts (never overwrites trained T3)."""
    from huggingface_hub import hf_hub_download

    model_dir.mkdir(parents=True, exist_ok=True)
    for filename in BASE_MODEL_FILES:
        dst = model_dir / filename
        if dst.is_file() and dst.stat().st_size > 0:
            continue
        downloaded = hf_hub_download(
            repo_id=MODEL_REPOSITORY,
            revision=MODEL_REVISION,
            filename=filename,
            local_dir=str(model_dir),
        )
        src = Path(downloaded)
        if src.resolve() != dst.resolve() and not dst.exists():
            shutil.copy2(src, dst)


def ensure_reference_wav(ref_path: Path) -> Path:
    """Prepare the verified >=6s Turkish female reference waveform if not yet cached."""
    if ref_path.is_file() and ref_path.stat().st_size > 44:
        return ref_path
    import librosa
    import numpy as np
    import soundfile as sf
    from datasets import load_dataset

    ref_path.parent.mkdir(parents=True, exist_ok=True)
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
        sf.write(str(ref_path), samples, 24_000, format="WAV", subtype="PCM_16")
        return ref_path
    raise RuntimeError("İzinli referans veri setinde uygun WAV bulunamadı")


def build_v5_env(
    *,
    model_dir: Path,
    reference_wav: Path,
    host: str,
    port: int,
    device: str,
    auth_token: str | None = None,
) -> dict[str, str]:
    env = dict(os.environ)
    existing_pp = env.get("PYTHONPATH", "").strip()
    env["PYTHONPATH"] = f"{API_ROOT}:{existing_pp}" if existing_pp else str(API_ROOT)
    env["ERISTEM_V5_MODEL_DIR"] = str(model_dir)
    env["ERISTEM_V5_REFERENCE_WAV"] = str(reference_wav)
    env["ERISTEM_V5_HOST"] = host
    env["ERISTEM_V5_PORT"] = str(port)
    env["ERISTEM_V5_DEVICE"] = device
    if auth_token:
        env["ERISTEM_V5_AUTH_TOKEN"] = auth_token
    return env


def main() -> None:
    parser = argparse.ArgumentParser(description="Chatterbox V5 Türkçe TTS GPU Sunucusu")
    parser.add_argument("--model-dir", type=Path, default=Path("/content/tts_v5_model"))
    parser.add_argument("--reference-wav", type=Path, default=Path("/content/tts_v5_model/reference_tr.wav"))
    parser.add_argument("--weight-path", type=Path, help="Yerel veya Drive'daki t3_mtl23ls_v3.safetensors yolu")
    parser.add_argument("--kaggle-kernel", default=KAGGLE_KERNEL_SOURCE)
    parser.add_argument("--kaggle-pull", action="store_true", help="V5 T3 ağırlığını Kaggle çıktısından indir")
    parser.add_argument("--install-deps", action="store_true", help="Chatterbox ve pinli bağımlılıkları kur")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--auth-token", default="", help="Bearer token; tünel açıkken boşsa otomatik üretilir")
    parser.add_argument("--ready-timeout", type=int, default=300)
    parser.add_argument("--tunnel", action="store_true", help="cloudflared HTTPS tüneli aç (otomatik yenilemeli)")
    parser.add_argument("--registry-file", type=Path, help="Canlı URL/token bilgisinin yazılacağı JSON yolu")
    args = parser.parse_args()

    if args.install_deps:
        install_chatterbox_runtime()

    ensure_v5_weight(
        args.model_dir,
        weight_path=args.weight_path,
        kaggle_kernel=args.kaggle_kernel,
        kaggle_pull=args.kaggle_pull,
    )
    ensure_base_chatterbox_files(args.model_dir)
    ensure_reference_wav(args.reference_wav)

    token = args.auth_token.strip() or (secrets.token_urlsafe(24) if args.tunnel else "")
    env = build_v5_env(
        model_dir=args.model_dir,
        reference_wav=args.reference_wav,
        host=args.host,
        port=args.port,
        device=args.device,
        auth_token=token or None,
    )
    cmd = [sys.executable, "-m", "app.chatterbox_v5_service"]
    print("V5 TTS başlatılıyor:", " ".join(cmd), f"({args.host}:{args.port})", flush=True)
    proc = subprocess.Popen(cmd, env=env)
    try:
        wait_http_ready(args.port, timeout_s=args.ready_timeout, proc=proc, label="Chatterbox V5")
        print(f"Chatterbox V5 TTS hazır (warmed up): http://127.0.0.1:{args.port}/health", flush=True)
        if args.tunnel:
            def _print_tts_env(public_url: str) -> None:
                print(
                    "\nYerel bağlama tek komutu:\n"
                    f"python3 scripts/connect_remote_servers.py --tts-url {public_url}/ --tts-token {token} --verify-live\n\n"
                    "Veya .env için:\n"
                    f"LOCAL_TTS_URL={public_url}/\n"
                    "LOCAL_TTS_ALLOW_HTTPS=1\n"
                    f"LOCAL_TTS_AUTH_TOKEN={token}\n"
                    "LOCAL_TTS_FALLBACK_URL=http://tts:5000/synthesize\n"
                    "LOCAL_TTS_VOICE_CACHE_VERSION=chatterbox-v5-8ec3a331\n"
                    "LOCAL_TTS_PREWARM=1\n"
                    "LOCAL_TTS_TIMEOUT_SECONDS=45\n",
                    flush=True,
                )

            supervise_tunnel(
                server_proc=proc,
                port=args.port,
                on_url=_print_tts_env,
                registry_path=args.registry_file,
                registry_key="tts",
                registry_extra={"auth_token": token, "voice_version": "chatterbox-v5-8ec3a331"},
            )
        else:
            proc.wait()
    finally:
        if proc.poll() is None:
            proc.terminate()


if __name__ == "__main__":
    main()
