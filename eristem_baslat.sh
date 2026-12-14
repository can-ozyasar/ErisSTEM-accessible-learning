#!/usr/bin/env bash
# ErişSTEM Tek-Tık Yerel Sistem Başlatıcısı (Docker + Ağ + Masaüstü Uygulaması)
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "=========================================="
echo "  ErişSTEM Yerel Sistem Başlatılıyor..."
echo "=========================================="

# 1. Docker dış ağ (DeepSeek / Colab tünelleri) için ip_forward kontrolü
if [ -r /proc/sys/net/ipv4/ip_forward ] && [ "$(cat /proc/sys/net/ipv4/ip_forward)" != "1" ]; then
  echo "⚠ Linux ip_forward kapalı (0). Docker'ın DeepSeek ve Colab'a ulaşması için açılıyor..."
  sudo sysctl -w net.ipv4.ip_forward=1 || echo "⚠ ip_forward açılamadı; el ile 'sudo sysctl -w net.ipv4.ip_forward=1' çalıştırın."
fi

# 2. Docker servislerini (Colab + DeepSeek dış ağ katmanıyla) ayağa kaldır
echo "▶ Docker servisleri başlatılıyor..."
docker compose -f docker-compose.yml -f docker-compose.colab.yml up -d --wait --wait-timeout 120

# 3. Eski Electron penceresi varsa kapat, yenisini bağımsız başlat
echo "▶ ErişSTEM masaüstü uygulaması açılıyor..."
pkill -f "apps/desktop/node_modules/[e]lectron/dist/electron" 2>/dev/null || true
sleep 1

cd "$ROOT_DIR/apps/desktop"
setsid -f env -u ELECTRON_RUN_AS_NODE ./node_modules/.bin/electron . >/tmp/eristem-desktop.log 2>&1
sleep 2

echo
echo "✅ ErişSTEM hazır!"
echo "   - Web arayüzü : http://localhost:5173"
echo "   - Masaüstü    : Açıldı (log: /tmp/eristem-desktop.log)"
echo "   - Colab bağla : ./colab_bagla.sh"
echo
