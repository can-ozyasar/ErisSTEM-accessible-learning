# ErişSTEM

MEB STEM kaynaklarını, kaynak konumu ve öğretmen denetimini koruyarak erişilebilir öğrenme materyaline dönüştürmek için monorepo.

Bu depoda **MEB PDF'si, sayfa görüntüsü veya dönüştürülmüş gerçek kitap içeriği bulunmaz**. Yetkili olarak edinilen MEB kaynakları yalnızca yerelde `data/meb/` altında işlenebilir; PDF'ler ve türetilmiş EPUB/BRF çıktıları Git tarafından yok sayılır ve GitHub'a gönderilmez. Demo, telif açısından güvenli sentetik bir geometri örneğidir.

## İlk dikey dilim

- Kaynak koordinatlı belge öğeleri (`page`, `bbox`, `checksum`, işlem adımı).
- Güven kuralları: formül şema/render denetimi geçmeden yayımlanamaz.
- Öğrenci okuyucusu: yayımlanmış belge seçimi, semantik metin ve tablo, doğrulanmış metin için sesli okuma ve Türkçe 1. derece Braille; matematiksel erişim henüz kapalı. Yerel kurulumda Docker iç ağındaki Piper Türkçe motoru kullanılır; ayrıntılar [yerel TTS notunda](docs/yerel-tts.md).
- Öğrenme atölyesi: kümeler, çember ve uçak için ön bilgi yoklaması, katmanlı kavram açıklaması, isteğe bağlı nesne/liste keşfi, rehberli çalışma, yeni sorularla yardımsız deneme ve 24 saat sonra farklı sorularla tekrar. İlk yanıt, kullanılan yardım ve geçilen sorular ayrı tutulur. İçerikler sentetiktir; uzman ve kullanıcı değerlendirmesi bekler.
- Öğretmen kuyruğu: düşük güvenli formülü düzeltme, sürüm/audit kaydı, onaylayıcıyla yayın.
- Öğrenme kalite yönetimi: sürüme bağlı uzman kontrolleri, rızalı yetişkin pilotu, görev gözlemleri, kritik hata engeli ve ayrı yayın kararı.
- Ürün yönü: MEB veya tek okul seviyesiyle sınırlı olmayan, Türkçe görme yetersizliği bağlamında öğrenme görevlerine odaklanan araştırma ve mimari çerçeve [ürün vizyonunda](docs/urun-vizyonu-ve-arastirma-programi.md).
- AYT Tarih erişilebilir yerel pilotu: 81 metin tabanlı aday soru, 63 lisans-kaydı bağlı ve 18 AI kaynak incelemeli soru; AI incelemesi öğretmen onayı değildir, beş soruda kanıtlı koçluk güvenli biçimde kapalıdır. DeepSeek ancak proje düzeyinde harici kaynak işleme yetkisi ve öğrencinin ayrı rızası varsa, deneme sonrasında soru/yanlış seçim/öğrenci gerekçesi/onaylı kanıtı alır; aktif sınav cevabı ve anahtar gönderilmez. 486 kök/şık WAV birimi yerel Piper cache'iyle doğrulandı; NVDA/TalkBack manuel testi ve görme engelli katılımcı çalışması hâlâ bekliyor. Ayrıntılar [işletim kılavuzunda](docs/tam-uygulama-isletim.md) ve [pilot kabul raporunda](reports/ayt-private-pilot-acceptance-v1.json).
- Tarih soru bankasında [konu bazlı MEB RAG ve rehberli çözüm](docs/tarih-rag-ve-rehberli-cozum.md): çevrimdışı kitap dizini, öğretmen kaynak onayı, soruyla eşleşen kanıt, cevabı erken söylemeyen destekçi ve yerel ses. Kaggle ince ayar runner'ı değerlendirme için hazırdır; eğitilmiş model henüz canlı öğrenci yolunda değildir.

## Çalıştırma

Teslim hedefi tek bilgisayarda kontrollü yerel pilottur. Güncel doğrulama,
yedekleme ve kabul listesi: [yerel pilot teslim raporu](reports/yerel-pilot-teslim-2026-11-26.md).
Başlatıcı servis sağlık kontrollerini bekler; başarısızsa hazır mesajı vermez.


En kolay yol, proje kökünde:

```bash
./baslat.sh
```

İlk çalıştırmada imajların indirilmesi ve derlenmesi birkaç dakika sürebilir.
Ardından tarayıcıdan `http://localhost:5173` adresini açın. Servisleri
durdurmak için `./baslat.sh durdur`, durumlarını görmek için
`./baslat.sh durum`, canlı günlükleri izlemek için `./baslat.sh loglar`
kullanın.

Ana girişte **Öğrenci** ve **Öğretmen** alanları seçilir. Öğrenci alanındaki
**Soru çöz** akışı `?mode=student&view=question-bank`, öğretmen içerik
denetimi `?mode=teacher` adresinden de açılır. Soruda temel eylemler dinleme
ve birlikte çözmedir; ek okuma ve not araçları ayrıntılar içindedir. Ses
kısa bölümler halinde yerel Piper ile üretilir; aynı oturumda dinlenen ses
ve açılan sorular tarayıcı belleğinde tutulur. Rol seçimi yalnız yerel demo
içindir ve gerçek oturum açma yerine geçmez.

Script kullanmadan, aynı sağlık bekleme davranışıyla:

```bash
LOCAL_UID=$(id -u) LOCAL_GID=$(id -g) docker compose up -d --build --wait --wait-timeout 180
docker compose ps
```

Linux'ta `LOCAL_UID` ve `LOCAL_GID`, worker'ın türetilmiş private dosyalarını
yerel kullanıcıya ait tutar. Sağlık kontrolleri tamamlanmadan uygulamayı hazır
saymayın; normal kullanımda `./baslat.sh` tercih edilir.

Web: `http://localhost:5173` · Geliştirme API dokümantasyonu: `http://localhost:5173/api/docs`

Sınav provası `?view=exam`, uzman incelemesi `?mode=learning-review`, kullanıcı
pilotu `?mode=pilot`, öğrenme yayın kontrolü `?mode=learning-release` adreslerinde
açılır. Birlikte çalışma, veri saklama ve resmî profil sınırları
[işletim kılavuzunda](docs/tam-uygulama-isletim.md) açıklanır.

Öğrenme atölyesi doğrudan `http://localhost:5173/?view=practice` adresinden de açılır. Uygulanan kapsam ve test komutları [atölye uygulama notunda](docs/ogrenme-atolyesi-uygulama.md), kullanıcı görüşmesi ve görevler [pilot protokolünde](docs/ogrenme-atolyesi-pilot.md) açıklanır. Ürün kararlarının araştırma dayanağı [kullanıcı anlayışı ve öğrenme tasarımında](docs/kullanici-anlayisi-ve-ogrenme-tasarimi.md) bulunur.

Web uygulaması API'ye aynı origin üzerinden `/api` ile ulaşır. API container'ı doğrudan dışa açılmaz ve geliştirme web portu yalnız `127.0.0.1` adresine bağlanır; `X-Role` başlığı gerçek kimlik doğrulama değildir. Bu kurulum telefon/LAN erişimine veya üretime açılmamalıdır.

Yerelde:

```bash
cd apps/api && python -m venv .venv && . .venv/bin/activate && pip install -c constraints-pilot.txt -e '.[dev]' && uvicorn app.main:app --reload
nvm use  # repository root: .nvmrc selects Node 22.23.4
cd apps/web && npm ci && npm run dev
```

Demo yetkileri API'de yalnızca geliştirme amacıyla `X-Role` başlığıyla seçilir: `student`, `teacher`, `reviewer`, `admin`. Üretimde OIDC doğrulanmış claim'leri bu bağımlılığı beslemelidir.

Mobil öğrencinin menü/geri akışı ve cihazın Braille klavyesiyle yazı girişi
[mobil erişilebilirlik sözleşmesinde](docs/mobil-erisebilirlik.md) anlatılır.

Öğrenci Braille uç noktası sistem Python'undaki Liblouis ve `tr-g1.ctb`
tablosunu kullanır. Docker imajı bağımlılıkları kurar. Yerel API çalıştırırken
Debian/Ubuntu'da ayrıca `python3-louis` ve `liblouis-data` kurulu olmalıdır;
kurulu değilse dönüşüm 503 ile güvenli şekilde kapanır. Yalnız doğrulanmış
başlık/paragraf çevrilir; formül veya matematik sembolü edebî Braille tablosuna
zorlanmaz. Unicode hücre görünümü, fiziksel Braille ekranı ile kullanıcı
doğrulamasının yerine geçmez.

Yetkili yerel PDF'nin metin katmanını çıkarmak için (çıktı `data/derived/` altında kalır):

```bash
cd apps/api
python -m app.pipeline.worker --input ../../data/meb/kitap.pdf --source-root ../../data/meb --output-dir ../../data/derived
```

Kuyruğa alınmış tek işi işlemek için (worker yalnız yönetici tarafından oluşturulmuş işleri tüketir):

```bash
cd apps/api
python -m app.pipeline.queue_worker --source-root ../../data/meb --output-dir ../../data/derived
```

Yetkili operatör bir kaynağı checksum ve öğretmen tarafından seçilmiş sayfa kapsamıyla kuyruğa ekler; öğrenci bu işlemi yapamaz. Aynı kaynak, pipeline sürümü ve sayfa seti tekrar eklenirse mevcut iş döner; farklı sayfa seti ayrı bir taslak oluşturur:

```bash
python -m app.pipeline.enqueue_source --input ../../data/meb/kitap.pdf --source-root ../../data/meb --pages 13,16,37
```

Önce tüm kitabı dönüştürmek yerine private sayfa envanteri çıkarın; seçilecek sayfalar bu envanter ve öğretmen kapsam kararına göre kuyruğa alınacaktır:

```bash
python -m app.pipeline.inventory --input ../../data/meb/kitap.pdf --source-root ../../data/meb --output ../../data/derived/kitap-inventory.json
```

## Sınırlar

- Öğrencinin dosya yükleme endpoint'i yoktur.
- Belge işleme taslağı `worker` sınırında kalır; gerçek PDF ayrıştırıcıları ağsız, limitli worker içine eklenecektir.
- OCR/VLM/model seçimi benchmark olmadan sabitlenmez.

İlgili kararlar [ADR dizininde](docs/adr) ve ilk uygulama notu [burada](docs/uygulanabilirlik-notu.md).

---

# ErişSTEM — English

A monorepo for transforming MEB STEM sources into accessible learning material while preserving source location and teacher oversight.

This repository contains **no MEB PDFs, page images, or converted real textbook content**. Authorised MEB sources may be processed locally only under `data/meb/`; PDFs and derived EPUB/BRF outputs are ignored by Git and must never be pushed to GitHub. The demo uses copyright-safe synthetic geometry content.

## First vertical slice

- Source-coordinate document blocks (`page`, `bbox`, `checksum`, processing step).
- Safety rules: a formula cannot be published before schema and render validation.
- Student reader: published-document selection, semantic text/tables, verified-text speech, and Turkish Grade 1 literary Braille; mathematical access remains gated.
- Teacher queue: correct a low-confidence formula, preserve revision/audit history, then publish through an approver.

## Run

```bash
LOCAL_UID=$(id -u) LOCAL_GID=$(id -g) docker compose up -d --build --wait --wait-timeout 180
docker compose ps
```

On Linux, `LOCAL_UID` and `LOCAL_GID` keep worker-generated private files owned
by the local user. Do not consider the application ready until health checks
finish; use `./baslat.sh` for normal operation.

Web: `http://localhost:5173` · Development API docs: `http://localhost:5173/api/docs`

The web app reaches the API through the same-origin `/api` path. The API container is not directly exposed, and the development web port binds only to `127.0.0.1`; `X-Role` is not authentication. Do not expose this setup to a phone/LAN or production.

For local development:

```bash
cd apps/api && python -m venv .venv && . .venv/bin/activate && pip install -c constraints-pilot.txt -e '.[dev]' && uvicorn app.main:app --reload
nvm use  # repository root: .nvmrc selects Node 22.23.4
cd apps/web && npm ci && npm run dev
```

The API accepts `X-Role` only for development demonstrations: `student`, `teacher`, `reviewer`, and `admin`. Production must supply these roles from verified OIDC claims.

To extract the text layer of an authorised local PDF (output remains under `data/derived/`):

```bash
cd apps/api
python -m app.pipeline.worker --input ../../data/meb/book.pdf --source-root ../../data/meb --output-dir ../../data/derived
```

To process one queued job (the worker consumes only administrator-created jobs):

```bash
cd apps/api
python -m app.pipeline.queue_worker --source-root ../../data/meb --output-dir ../../data/derived
```

An authorised operator queues a local source with its checksum and teacher-selected page scope; students cannot perform this action. Re-submitting the same source, pipeline version, and page set reuses the job, while a different page set creates a separate draft:

```bash
python -m app.pipeline.enqueue_source --input ../../data/meb/book.pdf --source-root ../../data/meb --pages 13,16,37
```

Before converting an entire book, generate a private page inventory. Selected pages will be queued after teacher scope review:

```bash
python -m app.pipeline.inventory --input ../../data/meb/book.pdf --source-root ../../data/meb --output ../../data/derived/book-inventory.json
```

## Boundaries

- Students have no source-PDF upload endpoint.
- The document-processing boundary is intentionally isolated; production parsers must run in network-restricted, resource-limited workers.
- OCR/VLM/model selection is never fixed before benchmark evidence.

See the [ADR directory](docs/adr) and the initial [implementation note](docs/uygulanabilirlik-notu.md).
