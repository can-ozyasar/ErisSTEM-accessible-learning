"""Stop the active Colab A100 only after the SFT artifacts are safely sealed."""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

SESSION = "eristem-history-sft"
OUT_DIR = "/content/drive/MyDrive/eristem/history-coach-14b-dora-simpo-v2"
STATUS_LOG = Path("reports/a100-sft-autostop.log")
POLL_SECONDS = 120

REMOTE_STATUS = f"""
import json, subprocess
from pathlib import Path
out = Path({OUT_DIR!r})
state_path = out / 'train_state.json'
bundle_manifest = out / 'bundles' / 'BUNDLE_MANIFEST.json'
state = json.loads(state_path.read_text(encoding='utf-8')) if state_path.is_file() else {{}}
stages = state.get('stages', {{}})
process = subprocess.run(
    ['bash', '-lc', "pgrep -f 'train_history_coach.py.*history-coach-14b-dora-simpo-v2' >/dev/null"],
    check=False,
).returncode == 0
ready = bool(
    stages.get('sft', {{}}).get('done')
    and stages.get('merge', {{}}).get('done')
    and bundle_manifest.is_file()
)
print(json.dumps({{'ready': ready, 'running': process, 'stages': stages}}, ensure_ascii=False))
"""


def remote_status() -> dict[str, object]:
    result = subprocess.run(
        ["colab", "--auth=oauth2", "exec", "--session", SESSION, "--timeout", "60"],
        input=REMOTE_STATUS,
        text=True,
        capture_output=True,
        check=False,
    )
    for line in reversed(result.stdout.splitlines()):
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict) and {"ready", "running"} <= set(parsed):
            return parsed
    raise RuntimeError((result.stderr or result.stdout or "Colab durumu okunamadı").strip())


def write_status(event: str, detail: dict[str, object] | str) -> None:
    STATUS_LOG.parent.mkdir(parents=True, exist_ok=True)
    record = {"epoch_s": int(time.time()), "event": event, "detail": detail}
    with STATUS_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def stop_session(event: str, detail: dict[str, object]) -> None:
    result = subprocess.run(
        ["colab", "--auth=oauth2", "stop", "--session", SESSION],
        text=True,
        capture_output=True,
        check=False,
    )
    detail = {**detail, "stop_returncode": result.returncode, "stop_output": (result.stdout + result.stderr).strip()}
    write_status(event, detail)
    if result.returncode:
        raise RuntimeError(detail["stop_output"])


def main() -> None:
    while True:
        try:
            status = remote_status()
        except Exception as exc:  # transient CLI/DNS failures must not stop training
            write_status("status_retry", str(exc))
            time.sleep(POLL_SECONDS)
            continue
        write_status("status", status)
        if status["ready"]:
            stop_session("stopped_after_verified_success", status)
            return
        if not status["running"]:
            stop_session("stopped_after_incomplete_run", status)
            return
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
