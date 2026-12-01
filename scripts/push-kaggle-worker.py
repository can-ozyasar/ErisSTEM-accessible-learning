#!/usr/bin/env python3
"""Push a private Kaggle worker without storing its bridge token in source.

Kaggle's CLI has no Secrets-management command.  This utility renders a
short-lived package in a temporary directory, injects only the least-privilege
worker token, uploads the private package, and deletes the local copy.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "data" / "private"
TUNNEL_URL_FILE = PRIVATE / "kaggle-bridge/tunnel-url.txt"
TUNNEL_LOG_FILE = PRIVATE / "kaggle-bridge/cloudflared-current.log"
WORKERS = {
    "tts": {
        "package": PRIVATE / "kaggle-notebooks/muhammedcanozyasar/eristem-tts-worker-v1",
        "env": PRIVATE / "kaggle-bridge/tts-worker.env",
        "key": "KAGGLE_TTS_WORKER_TOKEN",
        "marker": "__ERISTEM_TTS_WORKER_TOKEN__",
    },
    "llm": {
        "package": PRIVATE / "kaggle-notebooks/muhammedcanozyasar/eristem-kaggle-llm-worker-v1",
        "env": PRIVATE / "kaggle-bridge/worker.env",
        "key": "KAGGLE_LLM_WORKER_TOKEN",
        "marker": "__ERISTEM_LLM_WORKER_TOKEN__",
    },
}


def env_value(path: Path, key: str) -> str:
    if not path.is_file():
        raise RuntimeError(f"Eksik yerel işçi ayarı: {path}")
    for line in path.read_text(encoding="utf-8").splitlines():
        name, separator, value = line.partition("=")
        if separator and name.strip() == key and value.strip():
            return value.strip()
    raise RuntimeError(f"{path.name} içinde {key} bulunamadı")


def current_bridge_url() -> str:
    """Read the supervised tunnel's newest URL and persist it with 0600 mode."""
    deadline = time.monotonic() + 45
    pattern = re.compile(r"https://[A-Za-z0-9.-]+\.trycloudflare\.com")
    while time.monotonic() < deadline:
        if TUNNEL_LOG_FILE.is_file():
            urls = pattern.findall(TUNNEL_LOG_FILE.read_text(encoding="utf-8", errors="replace"))
            if urls:
                bridge = urls[-1]
                parsed = urlparse(bridge)
                if parsed.scheme == "https" and parsed.hostname and parsed.hostname.endswith(".trycloudflare.com"):
                    temporary = TUNNEL_URL_FILE.with_suffix(".txt.tmp")
                    temporary.write_text(bridge + "\n", encoding="utf-8")
                    temporary.chmod(0o600)
                    temporary.replace(TUNNEL_URL_FILE)
                    return bridge
        time.sleep(0.5)
    raise RuntimeError("Kaggle tüneli 45 saniye içinde hazır olmadı; kaggle-tunnel günlüklerini denetleyin")


def push(worker: str) -> None:
    config = WORKERS[worker]
    package = config["package"]
    token = env_value(config["env"], config["key"])
    bridge = current_bridge_url()
    source = package / "run.py"
    metadata = package / "kernel-metadata.json"
    if not source.is_file() or not metadata.is_file():
        raise RuntimeError(f"Geçersiz worker paketi: {package}")
    rendered = source.read_text(encoding="utf-8")
    marker = config["marker"]
    bridge_marker = "__ERISTEM_BRIDGE_URL__"
    if rendered.count(marker) != 1 or rendered.count(bridge_marker) != 1:
        raise RuntimeError("Token yer tutucusu beklenen kaynakta değil")
    with tempfile.TemporaryDirectory(prefix=f"eristem-{worker}-kaggle-") as temporary:
        destination = Path(temporary) / package.name
        shutil.copytree(package, destination)
        (destination / "run.py").write_text(rendered.replace(marker, token).replace(bridge_marker, bridge), encoding="utf-8")
        print(f"Özel {worker.upper()} işçisi Kaggle'a gönderiliyor.")
        subprocess.run([shutil.which("kaggle") or "kaggle", "kernels", "push", "-p", str(destination)], check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("worker", choices=sorted(WORKERS))
    push(parser.parse_args().worker)


if __name__ == "__main__":
    main()
