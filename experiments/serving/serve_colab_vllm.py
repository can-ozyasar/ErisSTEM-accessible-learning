"""Launch a vLLM OpenAI-compatible server with Automatic Prefix Caching for Colab L4/A100 demos."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from _tunnel_utils import supervise_tunnel, wait_http_ready

DEFAULT_SPECULATIVE_MODELS: dict[str, str] = {
    "eagle3": "RedHatAI/Qwen3-14B-speculator.eagle3",
    "draft_model": "Qwen/Qwen3-0.6B",
}


def build_vllm_cmd(
    *,
    model_dir: str,
    port: int,
    served_model_name: str = "eristem-history-coach",
    max_model_len: int = 2048,
    quantization: str = "auto",
    gpu_memory_utilization: float = 0.90,
    speculative_method: str = "none",
    speculative_model: str = "",
    num_speculative_tokens: int = 3,
) -> list[str]:
    """Build hardware-appropriate vLLM server args with APC and optional EAGLE-3 / draft decoding."""
    cmd = [
        sys.executable,
        "-m",
        "vllm.entrypoints.openai.api_server",
        "--model",
        model_dir,
        "--served-model-name",
        served_model_name,
        "--host",
        "0.0.0.0",
        "--port",
        str(port),
        "--max-model-len",
        str(max_model_len),
        "--enable-prefix-caching",
        "--gpu-memory-utilization",
        f"{gpu_memory_utilization:.2f}",
    ]
    resolved_quant = quantization
    if resolved_quant == "auto":
        try:
            import torch

            if torch.cuda.is_available():
                major, minor = torch.cuda.get_device_capability(0)
                total_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
                # Ada (L4 sm_89) runs FP8 cleanly for 14B (~14.5 GB) leaving headroom for APC KV cache.
                if (major > 8 or (major == 8 and minor >= 9)) and total_gb < 35:
                    resolved_quant = "fp8"
                elif total_gb < 20:
                    resolved_quant = "bitsandbytes"
                else:
                    resolved_quant = "none"
        except Exception:
            resolved_quant = "none"

    if resolved_quant == "fp8":
        # Keep KV cache in BF16/auto; uncalibrated FP8 KV cache degrades Turkish morphology & factual accuracy.
        cmd.extend(["--quantization", "fp8"])
    elif resolved_quant not in {"none", "auto"}:
        cmd.extend(["--quantization", resolved_quant])

    if speculative_method != "none":
        resolved_spec_model = speculative_model.strip() or DEFAULT_SPECULATIVE_MODELS.get(speculative_method, "")
        if not resolved_spec_model:
            raise ValueError(f"Speculative decoding için geçerli model gerekli: {speculative_method}")
        spec_cfg = {
            "method": speculative_method,
            "model": resolved_spec_model,
            "num_speculative_tokens": int(num_speculative_tokens),
        }
        cmd.extend(["--speculative-config", json.dumps(spec_cfg, ensure_ascii=False)])
    return cmd


def _wait_ready(port: int, timeout_s: int = 600, proc: subprocess.Popen[Any] | None = None) -> None:
    deadline = time.monotonic() + timeout_s
    url = f"http://127.0.0.1:{port}/health"
    while time.monotonic() < deadline:
        if proc is not None and proc.poll() is not None:
            raise RuntimeError(f"vLLM süreci erken sonlandı (çıkış kodu: {proc.returncode})")
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(2)
    raise TimeoutError(f"vLLM {timeout_s} saniyede hazır olmadı")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", required=True)
    parser.add_argument("--served-model-name", default="eristem-history-coach")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--max-model-len", type=int, default=2048)
    parser.add_argument("--quantization", default="auto", choices=("auto", "none", "fp8", "awq", "bitsandbytes"))
    parser.add_argument("--gpu-memory-utilization", type=float, default=0.90)
    parser.add_argument(
        "--speculative-method",
        default="none",
        choices=("none", "eagle3", "draft_model"),
        help="Optional speculative decoding method for lower TPOT on Colab L4/A100",
    )
    parser.add_argument(
        "--speculative-model",
        default="",
        help="Override EAGLE-3 head or small draft model HF ID",
    )
    parser.add_argument("--num-speculative-tokens", type=int, default=3)
    parser.add_argument("--ready-timeout", type=int, default=600, help="Seconds to wait for vLLM engine readiness")
    parser.add_argument("--tunnel", action="store_true", help="Expose temporary HTTPS URL via cloudflared (auto-reconnects)")
    parser.add_argument("--registry-file", type=Path, help="Optional JSON file to publish active tunnel URL")
    args = parser.parse_args()

    cmd = build_vllm_cmd(
        model_dir=args.model_dir,
        port=args.port,
        served_model_name=args.served_model_name,
        max_model_len=args.max_model_len,
        quantization=args.quantization,
        gpu_memory_utilization=args.gpu_memory_utilization,
        speculative_method=args.speculative_method,
        speculative_model=args.speculative_model,
        num_speculative_tokens=args.num_speculative_tokens,
    )
    if "--quantization" in cmd:
        q_idx = cmd.index("--quantization")
        q_mode = cmd[q_idx + 1] if q_idx + 1 < len(cmd) else "unknown"
        print(
            f"⚠️ UYARI: GPU belleği nedeniyle model orijinal 16-bit BF16 yerine '{q_mode}' quantize modda açılıyor "
            "(KV önbelleği BF16 korunuyor). Sıfır kayıplı final doğrulama için A100 40GB (BF16) kullanın.",
            flush=True,
        )
    print("Başlatılıyor:", " ".join(cmd), flush=True)
    vllm_proc = subprocess.Popen(cmd)
    try:
        wait_http_ready(args.port, timeout_s=args.ready_timeout, proc=vllm_proc, label="vLLM")
        print(f"vLLM hazır: http://127.0.0.1:{args.port}/v1/chat/completions", flush=True)
        if args.tunnel:
            def _print_llm_env(public_url: str) -> None:
                print(
                    "\nYerel bağlama tek komutu:\n"
                    f"python3 scripts/connect_remote_servers.py --llm-url {public_url}/v1/chat/completions --verify-live\n\n"
                    "Veya .env için:\n"
                    f"LOCAL_TUTOR_LLM_URL={public_url}/v1/chat/completions\n"
                    "LOCAL_TUTOR_LLM_FORMAT=openai\n"
                    f"LOCAL_TUTOR_LLM_MODEL={args.served_model_name}\n"
                    "LOCAL_TUTOR_DIALOGUE_V2=1\n",
                    flush=True,
                )

            supervise_tunnel(
                server_proc=vllm_proc,
                port=args.port,
                on_url=_print_llm_env,
                registry_path=args.registry_file,
                registry_key="llm",
                registry_extra={"model": args.served_model_name},
            )
        else:
            vllm_proc.wait()
    finally:
        if vllm_proc.poll() is None:
            vllm_proc.terminate()


if __name__ == "__main__":
    main()
