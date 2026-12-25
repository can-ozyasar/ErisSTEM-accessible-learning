"""Standalone verified inference for ErişSTEM Chatterbox Multilingual V3 Turkish T3 (`v5`).

Requires:
- Pinned official Chatterbox repo (`5de7a54aa4e5e2baadb0182dde554908b48b85c2`)
- Base files from `ResembleAI/chatterbox` (`5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18`):
  `ve.pt`, `s3gen.pt`, `grapheme_mtl_merged_expanded_v1.json`, `conds.pt`, `Cangjie5_TC.json`
- Fine-tuned `t3_mtl23ls_v3.safetensors` placed in the same directory
- Your own permitted >=6s reference WAV file (`--ref-wav`)
"""
from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

EXPECTED_V5_T3_SHA256 = "8ec3a3312b9586a8650c38d2c8e8e8b6214851f13afbaa935ed4c9d598af8503"
MAX_CHUNK_CHARS = 240
OUTPUT_GAIN = 0.60

_ONES = ("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz")
_TENS = ("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")


def number_to_turkish(n: int) -> str:
    """Spell out an integer 0..9999 in natural Turkish for accurate TTS pronunciation."""
    if n == 0:
        return "sıfır"
    parts: list[str] = []
    thousands, rem = divmod(n, 1000)
    if thousands == 1:
        parts.append("bin")
    elif thousands > 1:
        parts.append(f"{_ONES[thousands]} bin")
    hundreds, rem = divmod(rem, 100)
    if hundreds == 1:
        parts.append("yüz")
    elif hundreds > 1:
        parts.append(f"{_ONES[hundreds]} yüz")
    tens, ones = divmod(rem, 10)
    if tens:
        parts.append(_TENS[tens])
    if ones:
        parts.append(_ONES[ones])
    return " ".join(parts)


def normalize_turkish_history_text(text: str) -> str:
    """Expand explicit Turkish historical era abbreviations (MÖ/MS) and 4-digit years."""
    out = re.sub(r"\bM\.?\s*Ö\.?\s*(\d{1,4})\b", lambda m: f"milattan önce {number_to_turkish(int(m.group(1)))}", text)
    out = re.sub(r"\bM\.?\s*S\.?\s*(\d{1,4})\b", lambda m: f"milattan sonra {number_to_turkish(int(m.group(1)))}", out)
    out = re.sub(r"\b(1\d{3}|20\d{2})\b", lambda m: number_to_turkish(int(m.group(1))), out)
    return re.sub(r"\s+", " ", out).strip()


def split_chunks(text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """Split long Turkish passages on sentence boundaries (<=240 chars per T3 call)."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    chunks: list[str] = []
    buf = ""
    for sent in sentences:
        if buf and len(buf) + 1 + len(sent) > max_chars:
            chunks.append(buf)
            buf = sent
        else:
            buf = f"{buf} {sent}".strip() if buf else sent
    if buf:
        chunks.append(buf)
    return chunks or [text.strip()]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def synthesize(
    text: str,
    *,
    model_dir: Path,
    ref_wav: Path,
    output_wav: Path,
    device: str = "cuda",
    verify_sha256: bool = True,
) -> Path:
    t3_path = model_dir / "t3_mtl23ls_v3.safetensors"
    if not t3_path.is_file():
        raise FileNotFoundError(f"Missing fine-tuned T3 checkpoint: {t3_path}")
    if verify_sha256:
        actual = sha256_file(t3_path)
        if actual != EXPECTED_V5_T3_SHA256:
            raise ValueError(f"SHA-256 mismatch for {t3_path}: expected {EXPECTED_V5_T3_SHA256}, got {actual}")

    import numpy as np
    import soundfile as sf
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS  # type: ignore[import-not-found]

    model = ChatterboxMultilingualTTS.from_local(model_dir, device=device)
    normalized = normalize_turkish_history_text(text)
    chunks = split_chunks(normalized)

    sr = int(getattr(model, "sr", 24_000))
    pause = np.zeros(int(sr * 0.16), dtype=np.float32)
    segments: list[np.ndarray] = []
    for chunk in chunks:
        wav_tensor = model.generate(chunk, language_id="tr", audio_prompt_path=str(ref_wav))
        arr = wav_tensor.squeeze().detach().cpu().numpy().astype(np.float32)
        segments.append(arr)
        segments.append(pause)

    audio = np.concatenate(segments[:-1]) if len(segments) > 1 else segments[0]
    audio = np.clip(audio * OUTPUT_GAIN, -0.99, 0.99)
    output_wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(output_wav), audio, sr, subtype="PCM_16")
    return output_wav


def main() -> None:
    parser = argparse.ArgumentParser(description="ErişSTEM Chatterbox V5 Turkish T3 inference")
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--ref-wav", type=Path, required=True, help="Permitted >=6s Turkish reference WAV")
    parser.add_argument("--text", required=True)
    parser.add_argument("--output", type=Path, default=Path("out_tr_v5.wav"))
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--skip-checksum", action="store_true")
    args = parser.parse_args()

    out = synthesize(
        args.text,
        model_dir=args.model_dir,
        ref_wav=args.ref_wav,
        output_wav=args.output,
        device=args.device,
        verify_sha256=not args.skip_checksum,
    )
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
