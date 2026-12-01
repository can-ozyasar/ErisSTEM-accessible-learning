#!/usr/bin/env bash
# Produce the Linux .deb desktop-pilot package after its dependencies are locked.
set -euo pipefail

root="$(cd -- "$(dirname -- "$0")/.." && pwd)"
desktop="$root/apps/desktop"
node_major="$(node --version | sed -E 's/^v([0-9]+).*/\1/')"

if [[ "$node_major" -lt 22 ]]; then
  echo "Node 22 gerekli. Önce 'nvm use' çalıştırın." >&2
  exit 1
fi
cd "$desktop"
npm ci
npm run check
npm run package:linux
