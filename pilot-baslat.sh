#!/usr/bin/env bash
# Start the complete local pilot. Optional Kaggle workers remain independently
# short-lived; this script only starts their narrow local ingress.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

secret_root="data/private/kaggle-bridge"
if [[ -f "$secret_root/worker.env" ]]; then source "$secret_root/worker.env"; fi
if [[ -f "$secret_root/tts-worker.env" ]]; then source "$secret_root/tts-worker.env"; fi
export KAGGLE_LLM_BRIDGE_ENABLED="${KAGGLE_LLM_BRIDGE_ENABLED:-false}"
export KAGGLE_TTS_BRIDGE_ENABLED="${KAGGLE_TTS_BRIDGE_ENABLED:-false}"
# Values read with `source` are shell variables. Export worker credentials as
# well, otherwise Docker Compose substitutes empty strings in the API service.
export KAGGLE_LLM_WORKER_TOKEN="${KAGGLE_LLM_WORKER_TOKEN:-}"
export KAGGLE_TTS_WORKER_TOKEN="${KAGGLE_TTS_WORKER_TOKEN:-}"
LOCAL_UID="$(id -u)" LOCAL_GID="$(id -g)" docker compose -f docker-compose.yml -f docker-compose.kaggle.yml up -d --build --wait --wait-timeout 180
curl -fsS -H 'X-Role: student' http://127.0.0.1:5173/api/health >/dev/null
echo "Yerel pilot hazır: http://127.0.0.1:5173"
echo "Kaggle LLM bridge: $KAGGLE_LLM_BRIDGE_ENABLED | Kaggle TTS bridge: $KAGGLE_TTS_BRIDGE_ENABLED"
echo "Kaggle işçileri, kendi notebook oturumları çalışırken kuyruktaki işleri alır."
