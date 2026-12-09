"""Shared cloudflared auto-installer, health waiter, Drive registry, and tunnel watchdog."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
import urllib.request
from collections import deque
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Callable

CLOUDFLARED_URL = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"


def ensure_cloudflared() -> str:
    """Return cloudflared executable path, downloading it cleanly when absent."""
    existing = shutil.which("cloudflared")
    if existing:
        return existing
    fallback = Path("/tmp/cloudflared")
    if fallback.is_file() and os.access(fallback, os.X_OK):
        return str(fallback)
    tmp = fallback.with_name(f".cloudflared.tmp.{os.getpid()}")
    urllib.request.urlretrieve(CLOUDFLARED_URL, tmp)  # nosec B310
    tmp.chmod(0o755)
    os.replace(tmp, fallback)
    return str(fallback)


def wait_http_ready(
    port: int,
    *,
    timeout_s: int = 600,
    proc: subprocess.Popen[Any] | None = None,
    path: str = "/health",
    label: str = "Sunucu",
) -> None:
    """Poll local server health endpoint while failing fast on unexpected process exit."""
    deadline = time.monotonic() + timeout_s
    url = f"http://127.0.0.1:{port}{path}"
    while time.monotonic() < deadline:
        if proc is not None and proc.poll() is not None:
            raise RuntimeError(f"{label} erken sonlandı (çıkış kodu: {proc.returncode})")
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:  # nosec B310
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(2)
    raise TimeoutError(f"{label} {timeout_s} saniyede hazır olmadı")


def publish_registry(registry_path: Path, service_key: str, payload: dict[str, Any]) -> None:
    """Atomically publish live endpoint URL/token into a shared JSON file (e.g. Drive)."""
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    current: dict[str, Any] = {}
    if registry_path.is_file():
        try:
            loaded = json.loads(registry_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                current = loaded
        except (OSError, json.JSONDecodeError):
            current = {}
    current[service_key] = {**payload, "updated_at_utc": datetime.now(UTC).isoformat()}
    tmp = registry_path.with_name(f".{registry_path.name}.tmp.{os.getpid()}")
    tmp.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, registry_path)


def supervise_tunnel(
    *,
    server_proc: subprocess.Popen[Any],
    port: int,
    on_url: Callable[[str], None],
    registry_path: Path | None = None,
    registry_key: str = "",
    registry_extra: dict[str, Any] | None = None,
) -> None:
    """Keep a cloudflared Quick Tunnel alive across drops without restarting the GPU model."""
    cf = ensure_cloudflared()
    fail_streak = 0
    while server_proc.poll() is None:
        tunnel_proc = subprocess.Popen(
            [cf, "tunnel", "--no-autoupdate", "--protocol", "http2", "--url", f"http://127.0.0.1:{port}"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        announced = False
        tail_lines: deque[str] = deque(maxlen=5)
        try:
            assert tunnel_proc.stdout is not None
            for line in tunnel_proc.stdout:
                if server_proc.poll() is not None:
                    break
                stripped = line.strip()
                if stripped:
                    tail_lines.append(stripped)
                match = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
                if match and not announced:
                    announced = True
                    fail_streak = 0
                    public_url = match.group(0)
                    if registry_path and registry_key:
                        publish_registry(
                            registry_path,
                            registry_key,
                            {"url": public_url, **(registry_extra or {})},
                        )
                    on_url(public_url)
            tunnel_proc.wait()
        finally:
            if tunnel_proc.poll() is None:
                tunnel_proc.terminate()
        if server_proc.poll() is None:
            fail_streak += 1
            delay_s = min(30, 3 * fail_streak) if not announced else 2
            if not announced and tail_lines:
                print(f"Tünel alınamadı ({tail_lines[-1][:180]}); {delay_s} sn sonra yeniden deneniyor...", flush=True)
            else:
                print(f"Tünel bağlantısı koptu; GPU modeli kapanmadan {delay_s} sn içinde yenileniyor...", flush=True)
            time.sleep(delay_s)
