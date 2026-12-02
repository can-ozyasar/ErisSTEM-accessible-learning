#!/usr/bin/env bash
# Open the Electron desktop shell during local development. The shell itself
# starts the bounded local Docker pilot; it never exposes services on the LAN.
set -euo pipefail

root="$(cd -- "$(dirname -- "$0")/.." && pwd)"
desktop="$root/apps/desktop"
node_major="$(node --version | sed -E 's/^v([0-9]+).*/\1/')"

if [[ "$node_major" -lt 22 ]]; then
  echo "Node 22 gerekli. Önce 'nvm use' çalıştırın." >&2
  exit 1
fi
if [[ ! -x "$desktop/node_modules/.bin/electron" ]]; then
  echo "Masaüstü bağımlılıkları eksik. apps/desktop içinde npm ci çalıştırın." >&2
  exit 1
fi

unset ELECTRON_RUN_AS_NODE
export ERISTEM_PROJECT_ROOT="$root"
exec "$desktop/node_modules/.bin/electron" "$desktop"
