#!/usr/bin/env bash
# Maintain the narrow Kaggle worker ingress for a controlled local pilot.
# A quick tunnel gets a new URL after a restart; this script records that URL
# locally but never prints it into application or service logs.
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
secret_root="$root/data/private/kaggle-bridge"
log="$secret_root/cloudflared-current.log"
url_file="$secret_root/tunnel-url.txt"

mkdir -p "$secret_root"
umask 077
: > "$log"
# This pilot network blocks Cloudflare's UDP/QUIC port. Start directly on
# HTTP/2 so the public worker route is available without a prolonged fallback.
"$(command -v cloudflared)" --no-autoupdate tunnel --protocol http2 --url http://127.0.0.1:8787 >>"$log" 2>&1 &
cloudflared_pid=$!
trap 'kill "$cloudflared_pid" 2>/dev/null || true; wait "$cloudflared_pid" 2>/dev/null || true' EXIT INT TERM

while kill -0 "$cloudflared_pid" 2>/dev/null; do
    url="$(sed -nE 's#.*(https://[A-Za-z0-9.-]+\.trycloudflare\.com).*#\1#p' "$log" | tail -n 1)"
    if [[ -n "$url" ]]; then
        temporary="$url_file.tmp"
        printf '%s\n' "$url" > "$temporary"
        chmod 600 "$temporary"
        mv "$temporary" "$url_file"
        break
    fi
    sleep 1
done

wait "$cloudflared_pid"
