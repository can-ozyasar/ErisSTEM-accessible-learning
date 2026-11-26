# ErişSTEM — kontrollü yerel pilot teslimi

Tarih: 26 Kasım 2026. Kapsam, proje sahibinin seçimiyle tek bilgisayarda
kontrollü yerel pilottur. Bu kayıt önceki araştırma raporlarını değiştirmez.

## Çalıştırma

Proje kökünde Docker Engine ve Compose çalışırken:

```bash
./baslat.sh
./baslat.sh durum
```

Adres: http://localhost:5173. Sınav: http://localhost:5173/?mode=student&view=exam.
Başlatıcı API, PostgreSQL, Piper ve web sağlık kontrollerini bekler;
kontroller başarısızsa komut hata verir. Worker ve bakım servisleri için
Compose yalnız çalışır durumda olmayı kontrol eder.

```bash
./baslat.sh loglar
./baslat.sh durdur
```

`durdur` veritabanını ve ses cache'ini silmez. Tekrar `./baslat.sh` ile açılır.
Servislerde `unless-stopped` kullanılır: açık bırakılmış servisler Docker
yeniden başladığında açılır; elle durdurulan servisler kapalı kalır.
`docker compose down -v` PostgreSQL verisini ve ses cache'ini siler; kullanılmamalıdır.

Yerel pilot, Git dışında bulunan `data/meb`, `data/private/ayt-history-exam`
ve diğer özel veri bağlarına dayanır. Yalnız Git kopyası 81 soruluk paketi
taşımaz. Başka bilgisayara teslimde izinli kaynakların, özel paketlerin ve
veritabanı yedeğinin kontrollü aktarımı ayrıca gerekir.

## Yapılan değişiklikler

- API testleri toplama aşamasından önce geçici SQLite veritabanına yönlendirildi;
  model servisleri test ortamında varsayılan kapalı. Değişiklik sonrası tam test
  koşusunda iki mevcut geliştirme veritabanının SHA-256 değerleri değişmedi.
- Node 22.23.4 `.nvmrc`, Docker ve CI arasında eşlendi. Web geliştirme sunucusu
  yalnız `127.0.0.1` üzerinde dinler. Paket Node sürüm gereksinimini bildirir.
- API runtime/test bağımlılıkları Linux/Python 3.12 için
  `apps/api/constraints-pilot.txt` ile sabitlendi; Docker ve CI bunu kullanır.
  Bu bir paket sürüm kısıt dosyasıdır; imaj/işletim sistemi için tam hash kilidi değildir.
- Web CI işine E2E sunucusunun ihtiyaç duyduğu Python sanal ortamı eklendi.
- API lint bulguları giderildi. Dört mevcut `ValueError` sözleşmesi, çağıran kodu
  değiştirmemek için gerekçeli yerel lint istisnasıyla korundu.
- Özel QLoRA veri/modeli gerektiren iki test, dosyalar yoksa açık gerekçeyle atlanır.
  Deneyin veri doğrulaması veya kabul kapıları gevşetilmedi.
- Docker build kapsamından sanal ortamlar, yerel veritabanları ve cache çıkarıldı.
  Oluşturulan build/cache/araç klasörleri Git dışında tutuldu.
- Servislerin yeniden başlatma politikaları eşlendi, web→API sağlık kontrolü
  eklendi; başlatıcı farklı çalışma dizininden de proje kökünü bulur.

## Doğrulama

- API: **869 geçti, 5 atlandı**. Beş test eksik özel ek deneme PDF'sine bağlıdır.
  Bir Starlette/httpx kullanımdan kaldırma uyarısı mevcut; test hatası değildir.
- API Ruff: başarılı.
- Gerçek 81 soruluk paket E2E: **4/4 başarılı**; 100 oturum, tekrar yazma reddi,
  idempotent teslim, kanıtsız beş soruda çekimserlik ve klavye akışı dahil.
  Bu testler ayrı geçici SQLite üzerinde çalışır; PostgreSQL yük testi değildir.
- Docker: altı servis başlatıldı. API, PostgreSQL, Piper ve web sağlık kontrolleri
  başarılı; worker ve bakım çalışır durumda. Başlatma sonrası yeniden başlama
  sayıları sıfır. Bakım kaydı: sıfır silinen/süresi dolan oturum.
- Canlı Nginx/API: ana sayfa, OpenAPI ve rol başlıklı sağlık isteği HTTP 200;
  rol başlıksız sağlık isteği HTTP 401.
- Canlı Docker/Nginx/PostgreSQL/Piper kabulü: geçici kontrol oturumlarında
  81 soru, aktif oturumda cevap anahtarı/açıklama gizliliği, seçim değişimi ve
  yenileme, teslim sonrası yazma reddi (`409`), sonuç ekranı, kanıtlı soruda
  iki turlu koçluk ve ilk turda cevap gizliliği doğrulandı. Son kanıtı
  doğrulanmamış beş soru güvenli çekimser döndü; kaynaklı koçluk/çözüm açılmadı.
  Bir soru kökü ve bir şık için Piper yanıtı `audio/wav` olarak geçerli ve boş
  olmayan taşıyıcı döndürdü. Headless Chromium ile klavye gezinmesi, görünür
  odak, ses durdurma ve arayüzden oturum silme doğrulandı. Tüm kontrol
  oturumları silindi; bu otomatik ses denetimi insan telaffuz kabulü değildir.

Web bağımlılık güncellemesi sonrası 26 Kasım 2026 doğrulaması Node 22.23.4
üzerinde temiz `npm ci` ile tamamlandı: ESLint ve TypeScript/Vite build geçti;
16 birim testi geçti; standart Playwright koşusunda 21 test geçti ve özel paket
verilmediği için tasarlanmış 4 test atlandı. Gerçek 81 soruluk özel paketle
ayrı Playwright koşusunda 4/4 kabul senaryosu geçti. `npm audit --json` kritik,
yüksek, orta, düşük ve toplamda 0 bulgu verdi. Bu web E2E testleri geçici
SQLite kullanır; PostgreSQL yük testi değildir.

Güncel kaynakla Docker imajları da 26 Kasım 2026'da yeniden oluşturuldu ve
`./baslat.sh` API, PostgreSQL, Piper ve web sağlık kontrollerini bekleyerek
başarıyla tamamlandı. Altı servis çalışır durumda, yeniden başlatma sayıları
sıfırdı. Proje container'larında yalnız web `127.0.0.1:5173` host portunu
yayımlıyor; API, proje PostgreSQL'i ve Piper host portu yayımlamıyor. Ana sayfa,
OpenAPI ve rol başlıklı sağlık kontrolü 200; rol başlıksız sağlık kontrolü 401
döndü. Bakım servisi iki boş temizlik turu kaydetti. Geçersiz veya eksik onaylı
özel paketin sessizce sentetik içeriğe dönmek yerine 503 ile kapanmasını sınayan
iki hedefli API testi geçti.

## Yedek ve geri yükleme

Değişiklik öncesi PostgreSQL custom-format yedeği:
`data/private/local-pilot-backups/before-pilot-update-20261126T111730Z.dump`.
Dosya erişimi 0600; Git dışındadır. Ayrı, geçici bir veritabanına
`pg_restore --exit-on-error` ile geri yükleme başarılı; yedi public tablo
doğrulandı, yalnız test için oluşturulan veritabanı kaldırıldı.

Bu aynı diskteki yerel dönüş noktasıdır; disk arızasına karşı yedek değildir.
Düzenli şifreli yedekleme komutu ve özel kaynak dosyalarının ayrı yedeği
[işletim kılavuzunda](../docs/tam-uygulama-isletim.md) açıklanır.
Geri yükleme önce ayrı bir veritabanında sınanmalı; mevcut pilot veritabanının
üzerine doğrudan yazılmamalıdır.

Docker yeniden oluşturma öncesinde alınan güncel dönüş noktası:
`data/private/local-pilot-backups/before-phase3-20261126T124058Z.dump`.
Dosya 367.414 bayt, erişimi `0600`, SHA-256 değeri
`573b8328de05e489fa0eb8a1f7d2adb40b3a9719eac296b1ff24381e22cc3674`.

Faz 5 öncesinde alınan dönüş noktası:
`data/private/local-pilot-backups/before-phase5-20261126T133850Z.dump`.
Dosya 367.414 bayt, erişimi `0600`, SHA-256 değeri
`3751c83aa23aa653f1149ad002d04cce965dc3008a7197ec6b98fb23cdce3a7d`.
Bu yedek ayrı geçici `eristem_phase5_restore` veritabanına
`pg_restore --exit-on-error` ile başarıyla geri yüklendi; yedi public tablo ve
`learning_records` doğrulandı, geçici veritabanı kaldırıldı. Canlı veritabanına
geri yükleme yapılmadı.

Kontrollü stop/start sonrası tam süreli geçici sınav oturumu, kaydedilmiş yanıtı
ile devam etti; Piper WAV yanıtı bayt düzeyinde aynı kaldı. `tts_audio_cache`
volume'ü 405 dosya ve 108.118.940 bayt olarak korundu. Kontrol oturumu silindi
ve sonrasında erişilemez olduğu doğrulandı. Bakımın süresi dolan oturumun ham
yanıtını silme ve eski kaydı kaldırma davranışı izole testte geçti; canlı bakım
servisi boş turlarda `removed: 0, expired: 0` yazdı.

## Tekrarlanabilir geliştirici kontrolleri

API için proje kökünden:

```bash
python3.12 -m venv apps/api/.venv
apps/api/.venv/bin/python -m pip install -c apps/api/constraints-pilot.txt -e './apps/api[dev]'
cd apps/api
.venv/bin/ruff check .
.venv/bin/python -m pytest -q -rs
```

Web için ayrı terminalde proje kökünden:

```bash
nvm install
nvm use
cd apps/web
npm ci
npm run lint
npm run build
npm test
npx playwright install chromium
npm run test:e2e
E2E_PRIVATE_PILOT_PACK="$PWD/../../data/private/ayt-history-exam/ogm-ai-reviewed-local-pilot-v2.json" npm run test:e2e -- private-pilot-acceptance.spec.ts
```

Son komut izinli özel paket ve PDF'ler mevcutsa çalışır. Varsayılan E2E
koşusunda dört özel paket testi atlanır. Uzak GitHub Actions çalıştırılmadı;
yerel test başarısı uzak CI sonucuyla eş tutulmamalıdır.

## Pilot açılış kontrol listesi ve kalan kabul işleri

- [x] Yalnız localhost portu; API ve veritabanı host portu dışarı açılmıyor.
- [x] Başlatma ve otomatik sağlık kontrolleri.
- [x] Veritabanı yedeği ve ayrı veritabanına geri yükleme.
- [x] Aktif sınavda cevap gizliliği, özel paket akışı ve veri silme.
- [x] Yerel Piper sesinin canlı kontrolü.
- [x] Stop/start sürekliliği ve ayrı geçici veritabanına geri yükleme.
- [x] İnsan kabul koşu paketi: ekran okuyucu, katılımcı, uzman ve V5 kararları için private kanıt biçimi hazır.
- [ ] NVDA/Firefox ve TalkBack/Chrome görevlerinin gerçek cihazlarda tamamlanması.
- [ ] Görme engelli yetişkin katılımcıyla rızalı görev gözlemleri.
- [ ] İnsan alan uzmanı içerik/kanıt kabulü; AI incelemesi bu onayın yerine geçmez.
- [ ] V5 aday seslerin dinleyici ve lisans kabulü; tamamlanana kadar Piper sürer.
- [ ] Düzenli, ayrı ortamda şifreli yedekleme sorumlusunun ve sıklığının belirlenmesi.

## İnsan kabulü durumu

İnsan kabul koşu paketi [Faz 6 belgesinde](../docs/faz6-insan-kabul-kosu-paketi.md)
hazırlandı. NVDA+Firefox ve TalkBack+Chrome A1–A7 görevleri, rızalı görme
engelli yetişkin katılımcı gözlemleri, insan tarih alan uzmanı kaynak/kanıt
kararı ve V5 dinleyici/lisans kabulü henüz yapılmadı. Bu makinede Firefox,
Chrome, Orca ve ADB mevcut; NVDA yok, ADB'ye bağlı Android cihaz yoktur. Orca
ve otomatik axe/Playwright sonuçları istenen insan kabulünün yerine sayılmaz.

V5 kör dinleme paketleri private alanda bulunur; yanıt manifesti ve lisans
kararı yoktur. Bu nedenle V5 etkinleştirilmedi, aktif öğrenci sesi Piper olarak
kalır. İnsan kabul işleri tamamlanana kadar uygulama için erişilebilirlik,
kullanıcı başarısı veya insan öğretmen onayı iddia edilmez.

## Faz 7 teknik teslim durumu

26 Kasım 2026 son kontrolünde çalışan imajlar: API `53c220a9…`, web
`89ec921c…`, worker `6def5aa0…`, bakım `693ad467…`, Piper TTS `2c533b65…`
ve PostgreSQL `e013e867…`. Altı servis çalışıyordu; API, PostgreSQL, Piper ve
web sağlıklıydı. Yalnız web `127.0.0.1:5173` host portunu yayımlar.

Teslim kapsamı güncel kaynak çalışma ağacı ve Git dışında tutulan izinli yerel
verilerden oluşur. `data/private/`, `data/meb/` ve `.env` Git tarafından
yok sayılır; bu dosyalar teslim/commit kapsamına alınmadı. Çalışma ağacındaki
sahipliği belirsiz dosya ve mevcut araştırma/deney değişiklikleri korunmuştur;
temizleme veya toplu geri alma yapılmadı. `git diff --check`, Compose
yapılandırması ve başlatıcı kabuk denetimi son kontrolde başarılıdır.

Teknik yerel pilot teslimi hazırdır. Bunu genel üretim yayınına dönüştürmek
için OIDC kimlik doğrulaması, LAN/Internet yayın kararı, insan kabul işleri ve
ayrı ortamda şifreli yedek operasyonu ayrıca tamamlanmalıdır.

QLoRA eğitim/çıkarım işleri yeniden başlatılmadı. DeepSeek ve harici kaynak
işleme kapıları açılmadı. Beş kanıtsız soruda kaynaklı koçluk kapalı kalır.
Gerçek oturum açma yerine geliştirme rolleri kullanıldığından bu yapı LAN'a
veya internete açılmamalıdır. İnsan kabul işleri tamamlanmadan erişilebilirlik
ve öğrenme başarısının doğrulandığı iddia edilmez.
