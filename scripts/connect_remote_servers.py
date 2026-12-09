"""Wire remote Colab/Kaggle LLM & Chatterbox V5 TTS endpoints into .env, verify latency, and start."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ENV_PATH = ROOT / ".env"
DEFAULT_DOCKER_MANIFEST = "/private/expert-review/acceptance_manifest.json"


def update_env_values(env_path: Path, updates: dict[str, str]) -> dict[str, str]:
    """Safely update or append KEY=VALUE entries in .env while preserving existing unrelated keys."""
    lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.is_file() else []
    remaining = dict(updates)
    new_lines: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in line:
            new_lines.append(line)
            continue
        key, _val = line.split("=", 1)
        clean_key = key.strip()
        if clean_key in remaining:
            new_lines.append(f"{clean_key}={remaining.pop(clean_key)}")
        else:
            new_lines.append(line)
    for key, val in remaining.items():
        new_lines.append(f"{key}={val}")
    env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    return updates


def probe_llm(llm_url: str, *, model: str = "eristem-history-coach") -> dict[str, Any]:
    """Measure live LLM TTFT + total latency on a tiny streaming Socratic check."""
    base = llm_url.removesuffix("/v1/chat/completions").rstrip("/")
    with urlopen(Request(f"{base}/v1/models", method="GET"), timeout=15) as r:  # nosec B310
        models_payload = json.loads(r.read().decode("utf-8"))
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Sen Türkçe tarih koçusun. Tek kısa cümleyle sor."},
            {"role": "user", "content": "Pencik nedir?"},
        ],
        "max_tokens": 48,
        "temperature": 0.2,
        "stream": True,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    started = time.monotonic()
    first_token_ms = 0.0
    chunks: list[str] = []
    req = Request(
        llm_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(req, timeout=30) as resp:  # nosec B310
        for raw in resp:
            line = raw.decode("utf-8", errors="ignore").strip()
            if not line.startswith("data:"):
                continue
            body = line[5:].strip()
            if body == "[DONE]":
                break
            delta = (json.loads(body).get("choices") or [{}])[0].get("delta", {}).get("content", "")
            if delta:
                if not chunks:
                    first_token_ms = (time.monotonic() - started) * 1000.0
                chunks.append(delta)
    total_ms = (time.monotonic() - started) * 1000.0
    text = "".join(chunks).strip()
    return {
        "models": [m.get("id") for m in models_payload.get("data", [])],
        "ttft_ms": round(first_token_ms, 1),
        "total_ms": round(total_ms, 1),
        "sample_text": text,
    }


def probe_tts(tts_url: str, *, text: str, auth_token: str = "") -> dict[str, Any]:
    """Measure live Chatterbox V5 TTS WAV generation latency and validate RIFF/WAVE bytes."""
    base = tts_url.rstrip("/")
    with urlopen(Request(f"{base}/health", method="GET"), timeout=15) as r:  # nosec B310
        health = json.loads(r.read().decode("utf-8"))
    headers = {"Content-Type": "application/json", "Accept": "audio/wav"}
    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"
    started = time.monotonic()
    req = Request(
        f"{base}/",
        data=json.dumps({"text": text}, ensure_ascii=False).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urlopen(req, timeout=90) as resp:  # nosec B310
        wav = resp.read(16 * 1024 * 1024)
    tts_ms = (time.monotonic() - started) * 1000.0
    is_wav = len(wav) >= 44 and wav[:4] == b"RIFF" and wav[8:12] == b"WAVE"
    if not is_wav:
        raise RuntimeError("TTS yanıtı geçerli RIFF/WAVE döndürmedi")
    return {
        "health": health,
        "tts_ms": round(tts_ms, 1),
        "wav_bytes": len(wav),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Configure & verify Colab/Kaggle LLM + V5 TTS endpoints")
    parser.add_argument("--env-file", type=Path, default=DEFAULT_ENV_PATH)
    parser.add_argument("--registry-file", type=Path, help="Optional live_endpoints.json to read URLs/tokens")
    parser.add_argument("--llm-url", default="", help="vLLM /v1/chat/completions URL")
    parser.add_argument("--tts-url", default="", help="Chatterbox V5 base URL (https://.../)")
    parser.add_argument("--tts-token", default="", help="Optional V5 Bearer token")
    parser.add_argument("--model", default="eristem-history-coach")
    parser.add_argument("--verify-live", action="store_true", help="Benchmark LLM + V5 TTS end-to-end")
    parser.add_argument("--start", action="store_true", help="Launch ./baslat.sh colab-baslat after syncing")
    args = parser.parse_args()

    llm_url = args.llm_url.strip()
    tts_url = args.tts_url.strip()
    tts_token = args.tts_token.strip()
    if args.registry_file and args.registry_file.is_file():
        reg = json.loads(args.registry_file.read_text(encoding="utf-8"))
        llm_url = llm_url or str((reg.get("llm") or {}).get("url", "")).rstrip("/")
        if llm_url and not llm_url.endswith("/v1/chat/completions"):
            llm_url = f"{llm_url}/v1/chat/completions"
        tts_url = tts_url or str((reg.get("tts") or {}).get("url", "")).rstrip("/") + "/"
        tts_token = tts_token or str((reg.get("tts") or {}).get("auth_token", ""))

    updates: dict[str, str] = {}
    if llm_url:
        updates.update(
            {
                "LOCAL_TUTOR_LLM_URL": llm_url,
                "LOCAL_TUTOR_LLM_FORMAT": "openai",
                "LOCAL_TUTOR_LLM_MODEL": args.model,
                "LOCAL_TUTOR_DIALOGUE_V2": "1",
                "LOCAL_TUTOR_BRIDGE_HINTS": "1",
                "LOCAL_TUTOR_LLM_PREWARM": "1",
                "LOCAL_TUTOR_LLM_ACCEPTANCE_MANIFEST": DEFAULT_DOCKER_MANIFEST,
            }
        )
    if tts_url:
        normalized_tts = tts_url if tts_url.endswith("/") else f"{tts_url}/"
        updates.update(
            {
                "LOCAL_TTS_URL": normalized_tts,
                "LOCAL_TTS_ALLOW_HTTPS": "1" if normalized_tts.startswith("https://") else "0",
                "LOCAL_TTS_AUTH_TOKEN": tts_token,
                "LOCAL_TTS_FALLBACK_URL": "http://tts:5000/synthesize",
                "LOCAL_TTS_VOICE_CACHE_VERSION": "chatterbox-v5-8ec3a331",
                "LOCAL_TTS_PREWARM": "1",
                "LOCAL_TTS_TIMEOUT_SECONDS": "45",
            }
        )

    if updates:
        update_env_values(args.env_file, updates)
        print(f"Güncellenen {args.env_file}: {', '.join(sorted(updates))}", flush=True)

    report: dict[str, Any] = {}
    sample_text = "Osmanlı ordusundaki Pencik ve Devşirme uygulamalarını hangi yönüyle ayırabiliriz?"
    if args.verify_live and llm_url:
        llm_res = probe_llm(llm_url, model=args.model)
        report["llm"] = llm_res
        if llm_res.get("sample_text"):
            sample_text = llm_res["sample_text"]
    if args.verify_live and tts_url:
        report["tts"] = probe_tts(tts_url, text=sample_text, auth_token=tts_token)
    if report:
        print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)

    if args.start:
        subprocess.run([str(ROOT / "baslat.sh"), "colab-baslat"], check=True)


if __name__ == "__main__":
    main()
