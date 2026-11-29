# Tek komut yerel pilot

`./pilot-baslat.sh` API, web, PostgreSQL, yerel Piper TTS, RAG/kanıt paketi,
bakım işçisi ve dar Kaggle ingress'ini birlikte başlatır. `worker.env` LLM,
`tts-worker.env` ise TTS tokenını içerir; bu dosyalar Git'e girmez. Böylece
yerel pilotun iki köprülü tarafı tek komutla açılır:

```bash
./pilot-baslat.sh
```

Kaggle LLM ve TTS işçileri kalıcı servis değildir. Notebook çalışırken model
bir kez yüklenir, sıradaki işleri alır ve sonuçları yerel API'ye yazar. LLM
için `ERISTEM_BRIDGE_URL`/`ERISTEM_WORKER_TOKEN`; TTS için
`ERISTEM_TTS_BRIDGE_URL`/`ERISTEM_TTS_WORKER_TOKEN` Secrets'larını ayarlayın.
TTS için `muhammedcanozyasar/eristem-tts-worker-v1` private notebook'u,
`muhammedcanozyasar/eristem-tts-v5-grouped-quality` kernel kaynağını bağlar.
Çalıştırılan `experiments/kaggle/kaggle_tts_worker.py`, V5 T3 ağırlığını ve
eğitim raporunu beklenen SHA-256 ile doğrular; temel Chatterbox modeli ile
referans sesi sabit sürümlerden kurar. İşçi yalnız
`eristem-tts-v5-grouped-quality` ses sürümü için onaylı öğretmen işlerini
işler.

TTS notebook Secrets'ları şunlardır:

```text
ERISTEM_TTS_BRIDGE_URL=<data/private/kaggle-bridge/tunnel-url.txt içeriği>
ERISTEM_TTS_WORKER_TOKEN=<data/private/kaggle-bridge/tts-worker.env içeriğindeki token>
```

LLM ve TTS worker'ları Kaggle'da iki bağımsız GPU notebook oturumu olarak
çalışır. `pilot-baslat.sh` bu oturumlara yeniden model yükletmez; çalışan
oturumlar kuyruktan iş alır. TTS oturumu kapalıysa öğrenci tarafında yerel
Piper geri dönüşü devam eder.

`scripts/kaggle-quick-tunnel.sh`, sadece worker ingress'i için geçici HTTPS
tünelini kullanıcı oturumunda açık tutar ve güncel adresi
`data/private/kaggle-bridge/tunnel-url.txt` dosyasına yazar. Quick Tunnel
yeniden başlarsa adres değişir; bu durumda iki Kaggle URL Secret'ı
güncellenip worker sürümleri yeniden başlatılmalıdır. Sürekli kullanım için
sabit adresli, hesap bağlı bir Cloudflare named tunnel gerekir.

Kaggle işçisi yoksa öğrenci pilotu durmaz: kaynak-bağlı yerel koçluk ve Piper
seslendirme devam eder. Köprüler yalnız öğretmen işlemleri içindir.
