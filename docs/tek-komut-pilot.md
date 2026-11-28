# Tek komut yerel pilot

`./pilot-baslat.sh` API, web, PostgreSQL, yerel Piper TTS, RAG/kanıt paketi,
bakım işçisi ve dar Kaggle ingress'ini birlikte başlatır. `worker.env` LLM,
isteğe bağlı `tts-worker.env` ise TTS tokenını içerir; bu dosyalar Git'e girmez.

Kaggle LLM ve TTS işçileri kalıcı servis değildir. Notebook çalışırken model
bir kez yüklenir, sıradaki işleri alır ve sonuçları yerel API'ye yazar. LLM
için `ERISTEM_BRIDGE_URL`/`ERISTEM_WORKER_TOKEN`; TTS için
`ERISTEM_TTS_BRIDGE_URL`/`ERISTEM_TTS_WORKER_TOKEN` Secrets'larını ayarlayın.
TTS notebook'a doğrulanmış V5 model klasörü ve referans WAV bağlanmalıdır;
çalıştırılacak dosya `experiments/kaggle/kaggle_tts_worker.py`dir.

Kaggle işçisi yoksa öğrenci pilotu durmaz: kaynak-bağlı yerel koçluk ve Piper
seslendirme devam eder. Köprüler yalnız öğretmen işlemleri içindir.
