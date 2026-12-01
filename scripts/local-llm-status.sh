#!/usr/bin/env bash
# Show the local distilled LLM download and runtime state without modifying it.
set -euo pipefail

root="$(cd -- "$(dirname -- "$0")/.." && pwd)"
model="$root/data/private/local-distilled-llm-v1/base/Qwen3-4B-Q4_K_M.gguf"
total=2497280256

if [[ -f "$model" ]]; then
    bytes="$(stat -c '%s' "$model")"
else
    bytes=0
fi

python3 - "$bytes" "$total" <<'PY'
import sys
downloaded, total = map(int, sys.argv[1:])
print("ErişSTEM yerel distilled LLM durumu")
print(f"İndirilen: {downloaded / 1024**3:.2f} GiB / {total / 1024**3:.2f} GiB ({downloaded / total * 100:.1f}%)")
print(f"Kalan:     {max(0, total - downloaded) / 1024**3:.2f} GiB")
PY

if pgrep -f '[s]etup-local-distilled-llm.sh' >/dev/null; then
    echo "Kurulum:   indiriyor / hazırlıyor"
elif [[ -x "$root/data/private/local-distilled-llm-v1/llama.cpp/build/bin/llama-server" ]] \
    && [[ -f "$root/data/private/local-distilled-llm-v1/history-tutor-qwen3-4b-distilled-qlora-v1.f16.gguf" ]]; then
    echo "Kurulum:   tamamlandı"
else
    echo "Kurulum:   aktif indirme işlemi görünmüyor"
fi

if curl --silent --fail --max-time 2 http://127.0.0.1:8081/health >/dev/null; then
    echo "Sunucu:    hazır (127.0.0.1:8081)"
else
    echo "Sunucu:    henüz çalışmıyor"
fi

if curl --silent --fail --max-time 2 http://127.0.0.1:8082/health >/dev/null; then
    echo "Uygulama:  uyumluluk katmanı hazır (127.0.0.1:8082)"
else
    echo "Uygulama:  uyumluluk katmanı henüz çalışmıyor"
fi
