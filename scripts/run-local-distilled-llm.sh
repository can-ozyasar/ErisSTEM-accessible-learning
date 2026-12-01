#!/usr/bin/env bash
# Start a CPU-only OpenAI-compatible llama.cpp server with ErişSTEM's own
# distilled student adapter. Keep context intentionally bounded for 13 GB RAM.
set -euo pipefail

root="$(cd -- "$(dirname -- "$0")/.." && pwd)"
runtime="$root/data/private/local-distilled-llm-v1"
model="$runtime/base/Qwen3-4B-Q4_K_M.gguf"
lora="$runtime/history-tutor-qwen3-4b-distilled-qlora-v1.f16.gguf"
server="$runtime/llama.cpp/build/bin/llama-server"

[[ -x "$server" && -f "$model" && -f "$lora" ]] ||
    { echo "Önce scripts/setup-local-distilled-llm.sh çalıştırılmalı." >&2; exit 1; }

exec "$server" --model "$model" --lora "$lora" --host 127.0.0.1 --port 8081 \
    --ctx-size 1536 --parallel 1 --threads 8 --jinja --no-warmup
