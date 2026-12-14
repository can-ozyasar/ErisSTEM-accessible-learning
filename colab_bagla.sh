#!/usr/bin/env bash
# Colab'dan çıkan LLM ve/veya TTS adreslerini .env dosyasına bağlar, API'yi yeniler ve canlı test eder.
# Kullanım:
#   ./colab_bagla.sh --llm-url https://.../v1/chat/completions
#   ./colab_bagla.sh --tts-url https://.../ --tts-token ...
#   ./colab_bagla.sh   (argümansız çalıştırılırsa interaktif sorar)
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if [ $# -gt 0 ]; then
  python3 scripts/connect_remote_servers.py "$@" --verify-live
  docker compose -f docker-compose.yml -f docker-compose.colab.yml up -d --force-recreate --wait api
  exit 0
fi

echo "=== ErişSTEM Colab Sunucu Bağlama ==="
echo "(Değiştirmek istemediğin alanı boş bırakıp Enter'a basabilirsin)"
read -r -p "Colab LLM URL (https://.../v1/chat/completions): " LLM_URL
read -r -p "Colab TTS URL (https://.../ veya boş): " TTS_URL
TTS_TOKEN=""
if [ -n "$TTS_URL" ]; then
  read -r -p "Colab TTS Token: " TTS_TOKEN
fi

ARGS=()
[ -n "$LLM_URL" ] && ARGS+=(--llm-url "$LLM_URL")
[ -n "$TTS_URL" ] && ARGS+=(--tts-url "$TTS_URL")
[ -n "$TTS_TOKEN" ] && ARGS+=(--tts-token "$TTS_TOKEN")

if [ ${#ARGS[@]} -eq 0 ]; then
  echo "Hiç adres girilmedi, çıkılıyor."
  exit 0
fi

python3 scripts/connect_remote_servers.py "${ARGS[@]}" --verify-live
docker compose -f docker-compose.yml -f docker-compose.colab.yml up -d --force-recreate --wait api
