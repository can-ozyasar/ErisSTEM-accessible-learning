"""Standalone Q4_K_M GGUF + Ollama Modelfile exporter from a merged HF model directory."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any


def write_ollama_modelfile(output_dir: Path, gguf_filename: str, *, system_hint: str = "") -> Path:
    """Write ChatML Qwen3 Modelfile with verified zero-skew inference defaults."""
    modelfile = output_dir / "Modelfile"
    sys_line = f'SYSTEM "{system_hint}"\n' if system_hint.strip() else ""
    content = (
        f"FROM ./{gguf_filename}\n"
        f"{sys_line}"
        "PARAMETER temperature 0.25\n"
        "PARAMETER top_p 0.85\n"
        "PARAMETER num_ctx 2048\n"
        "PARAMETER stop <|im_end|>\n"
    )
    modelfile.write_text(content, encoding="utf-8")
    return modelfile


def ensure_llama_cpp(llama_cpp_dir: Path) -> tuple[Path, Path]:
    """Ensure llama.cpp converter and llama-quantize binary exist (CPU build)."""
    convert_py = llama_cpp_dir / "convert_hf_to_gguf.py"
    quant_bin = llama_cpp_dir / "build/bin/llama-quantize"
    if convert_py.is_file() and quant_bin.is_file():
        return convert_py, quant_bin
    if not llama_cpp_dir.exists():
        subprocess.run(
            ["git", "clone", "--depth", "1", "https://github.com/ggml-org/llama.cpp", str(llama_cpp_dir)],
            check=True,
        )
    if not quant_bin.is_file():
        subprocess.run(["cmake", "-B", str(llama_cpp_dir / "build"), str(llama_cpp_dir)], check=True)
        subprocess.run(
            ["cmake", "--build", str(llama_cpp_dir / "build"), "-j", "--target", "llama-quantize"],
            check=True,
        )
    if not convert_py.is_file() or not quant_bin.is_file():
        raise FileNotFoundError(f"llama.cpp araçları hazır değil: {llama_cpp_dir}")
    return convert_py, quant_bin


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def export_gguf(
    *,
    model_dir: Path,
    output_dir: Path,
    llama_cpp_dir: Path,
    quant_type: str = "Q4_K_M",
    keep_f16: bool = False,
    setup_llama_cpp: bool = True,
) -> dict[str, Any]:
    """Convert merged HF model to quantized GGUF + Modelfile without needing GPU/re-training."""
    if not (model_dir / "config.json").is_file():
        raise FileNotFoundError(f"Geçerli merged HF modeli bulunamadı: {model_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    if setup_llama_cpp:
        convert_py, quant_bin = ensure_llama_cpp(llama_cpp_dir)
    else:
        convert_py = llama_cpp_dir / "convert_hf_to_gguf.py"
        quant_bin = llama_cpp_dir / "build/bin/llama-quantize"
        if not convert_py.is_file() or not quant_bin.is_file():
            raise FileNotFoundError(f"llama.cpp ikilileri eksik: {llama_cpp_dir}")

    f16_path = output_dir / "history-coach-f16.gguf"
    quant_slug = quant_type.lower()
    out_gguf = output_dir / f"history-coach-{quant_slug}.gguf"

    subprocess.run([sys.executable, str(convert_py), str(model_dir), "--outfile", str(f16_path)], check=True)
    subprocess.run([str(quant_bin), str(f16_path), str(out_gguf), quant_type], check=True)
    if not keep_f16 and f16_path.is_file():
        f16_path.unlink()

    modelfile = write_ollama_modelfile(output_dir, out_gguf.name)
    manifest = {
        "schema": "eristem-gguf-export-v1",
        "source_model_dir": str(model_dir),
        "quant_type": quant_type,
        "gguf_file": out_gguf.name,
        "gguf_size_gb": round(out_gguf.stat().st_size / (1024**3), 3),
        "gguf_sha256": _sha256_file(out_gguf),
        "modelfile": modelfile.name,
    }
    (output_dir / "gguf_export_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Merged HF model -> Q4_K_M GGUF + Ollama Modelfile")
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--llama-cpp-dir", type=Path, default=Path("/content/llama.cpp"))
    parser.add_argument("--quant-type", default="Q4_K_M")
    parser.add_argument("--keep-f16", action="store_true")
    parser.add_argument("--no-setup", action="store_true")
    args = parser.parse_args()

    info = export_gguf(
        model_dir=args.model_dir,
        output_dir=args.output_dir,
        llama_cpp_dir=args.llama_cpp_dir,
        quant_type=args.quant_type,
        keep_f16=args.keep_f16,
        setup_llama_cpp=not args.no_setup,
    )
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
