# ErişSTEM — Fazlı Yerel Pilot Teslim Planı

**Plan tarihi:** 26 Kasım 2026  
**Teslim hedefi:** Tek bilgisayarda kontrollü yerel pilot  
**Durum:** Faz 0–7 teknik yerel pilot teslimi tamamlandı; Faz 8 ürün hedefi planlandı  
**Sıradaki iş:** Faz 8 için kaynak hakkı, insan kabulü ve model/ses aday kapılarını tamamlamak

> Bu dosyanın hazırlanması sırasında uygulama kodu değiştirilmez ve servis/test işlemleri yürütülmez. Aşağıdaki adımlar, kullanıcı uygulamaya geçilmesini istediğinde izlenecek çalışma planıdır.

## 1. Hedef ve kapsam

Amaç; mevcut ilerlemeyi ve kullanıcı verilerini koruyarak uygulamayı localhost üzerinde güvenilir biçimde çalıştırmak, son değişiklikleri doğrulamak ve başka bir kişinin takip edebileceği teslim kaydı oluşturmaktır.

- [x] Teslim kapsamı kullanıcı tarafından **tek bilgisayarda kontrollü yerel pilot** olarak seçildi.
- [ ] Güncel kaynak kodu ile çalışan Docker imajları eşleştirildi.
- [ ] Otomatik teknik kabul kontrolleri tamamlandı.
- [ ] İnsan değerlendirmesi gerektiren işler ve kullanım sınırları açıkça kaydedildi.
- [ ] Teslim raporu ve işletim adımları tamamlandı.

**Kapsam dışı:** İnternete/LAN'a açılma, kullanıcı hesabı/OIDC geliştirme, bulut dağıtımı, yeni model eğitimi, müfredat genişletme ve mimariyi yeniden yazma. Bunlar ayrı bir kapsam kararı olmadan eklenmez. DeepSeek, harici kaynak işleme ve kabul edilmemiş model/ses adayları etkinleştirilmez.

## 2. Bu plan nasıl kullanılacak?

1. Görevleri faz sırasıyla yürüt. Bir fazın kabul ölçütü sağlanmadan ona bağlı fazı tamamlanmış sayma.
2. Bir kutuyu yalnız iş gerçekten tamamlandığında ve doğrulama kanıtı bulunduğunda `[x]` yap.
3. Her faz sonunda aşağıdaki ilerleme günlüğüne tarih, sonuç ve kanıt konumu ekle. Başarısızlıkta hata ve sıradaki adımı yaz; kutuyu açık bırak.
4. Önceki test sonuçlarını yeni değişikliklerin doğrulaması gibi kullanma. Yeniden test kapsamını değişen bileşene göre seç; gerekçesiz tam test tekrarı yapma.
5. Atlanan testi başarılı sayma. Eksik özel veri, cihaz veya insan katılımını açıkça belirt.
6. Test çıktısına soru metni, cevap anahtarı, öğrenci kaydı, token veya `.env` içeriği ekleme. Raporda içerik yerine sayılar ve durum kodları kullan.
7. Kod değişikliklerini küçük ve gözden geçirilebilir tut. Sorunu gizleyen kapatma, geniş lint istisnası veya kabul eşiğini düşürme uygulama.
8. Her fazda kullanıcıya kısa bir güncelleme ver: **yapılan işlem → sonuç → sıradaki kritik adım**.

**Durumlar:** Bekliyor · Devam ediyor · Bloke · Tamamlandı. Bir iş bloke olduğunda nedeni ve gereken girdiyi yaz; bağımsız işler ilerleyebilir. Faz tamamlandı kutusu, içindeki zorunlu görevlerin yerine geçmez.

## 3. Devralma bilgisi — önceki oturumdan gelen kanıtlar

Bu bölüm geçmiş çalışma kaydıdır. Plan yazılırken yeniden test yapılmamıştır; aşağıdaki bilgiler gelecekteki güncel durum kontrolünün yerine geçmez.

| Alan | Son bilinen durum | Doğrulamanın sınırı |
| --- | --- | --- |
| Mimari | React/TypeScript/Vite, FastAPI/Python, PostgreSQL, PDF worker, bakım servisi, Piper TTS | Üretim kimlik doğrulaması bulunmuyor; yerel geliştirme rolleri kullanılıyor |
| API | 869 test geçti, 5 test atlandı; Ruff geçti | Atlananlar eksik özel ek PDF'ye bağlı; bir Starlette/httpx kullanımdan kaldırma uyarısı var |
| Standart web kontrolleri | Build, lint, 16 birim testi ve 21 standart E2E daha önce geçti | Son web bağımlılık güncellemesinden önceki sonuçlar |
| Özel paket E2E | 81 soruluk paket için 4/4 geçti | Son web bağımlılık güncellemesinden önce; ayrı geçici SQLite üzerinde |
| Docker | Altı servis çalıştı; API, DB, TTS ve web sağlık kontrolleri geçti | Son kontrol anına ait; worker/bakım için ayrı healthcheck yok |
| Canlı uygulama | 81 soru, cevap gizliliği, geçerli Piper WAV ve oturum silme doğrulandı | Tek kontrol oturumu ve tek ses isteği; tüm içerik için insan kabulü değil |
| Son web güncellemesi | Vite 8.4.0, ESLint 10.15.0, typescript-eslint 8.74.0; npm audit sıfır bulgu | Ardından build/lint/E2E ve Docker web rebuild yapılmadı |
| Yedek | PostgreSQL yedeği ayrı geçici DB'ye geri yüklendi; 7 public tablo doğrulandı | Aynı diskteki dönüş noktası; disk arızasına karşı ayrı yedek değil |

**En önemli açık:** Çalışan web imajı ile çalışma ağacındaki son web bağımlılıkları eşleşmiyor. Önce son bağımlılık güncellemesi test edilmeli, ardından imaj yenilenmeli.

**Mevcut değişiklikler:** Test DB izolasyonu, lint temizliği, Python bağımlılık kısıtları, Node eşleme, CI Python ortamı, Docker build filtreleri, servis yeniden başlatma politikaları ve sağlık kontrolünü bekleyen başlatıcı hazırlanmış durumda. Çalışma ağacında bunlardan önce var olan kullanıcı değişiklikleri ve Git'e eklenmemiş deney dosyaları da bulunuyor. Toplu reset/clean yapılmaz.

**Başvuru dosyaları:**

- [README](../README.md)
- [Taslak teslim raporu](../reports/yerel-pilot-teslim-2026-11-26.md)
- [İşletim kılavuzu](tam-uygulama-isletim.md)
- [Önceki pilot kabul kaydı](../reports/yerel-pilot-kabul-durumu-2026-11-25.md)
- [Deney ve rapor kaydı](deney-ve-rapor-kaydi.md)

## 4. Fazlar ve bağımlılıklar

| Faz | Amaç | Bağımlılık | Durum |
| --- | --- | --- | --- |
| 0 | Çalışmayı ve veriyi güvenle devralmak | Uygulamaya geçilmesi talimatı | Tamamlandı |
| 1 | Test ortamını ve bağımlılıkları doğrulamak | Faz 0 | Tamamlandı |
| 2 | Son web değişikliklerinin regresyon kontrolü | Faz 1 | Tamamlandı |
| 3 | Güncel Docker sürümünü ayağa kaldırmak | Faz 2 | Tamamlandı |
| 4 | Gerçek pilotun temel kullanıcı akışlarını doğrulamak | Faz 3 | Tamamlandı |
| 5 | Veri sürekliliği ve kurtarma yolunu doğrulamak | Faz 3; kapanış için Faz 4 | Tamamlandı |
| 6 | İnsan kabulünü ve kullanım sınırlarını kaydetmek | Görev planlaması Faz 0'dan sonra; uygulamalı kabul Faz 4 sonrası | Durum kaydı tamamlandı; insan kabulü bekliyor |
| 7 | Teknik teslimi ve açık işleri kapatmak | Faz 0–5 ve Faz 6 durum kaydı | Tamamlandı |
| 8 | Erişilebilir soru kitabı ve kaynaklı öğretmen asistanını ürün hedefi olarak gerçekleştirmek | Faz 0–7 teknik temel; B-01–B-03 ve yeni kabul kapıları | Planlandı |

### Faz 0 — Devralma ve mevcut veriyi koruma

**Amaç:** Ne değiştiğini, neyin çalıştığını ve nelerin korunması gerektiğini kesinleştirmek.

- [x] F0.1 — `git status` ve diff'leri incele; mevcut kullanıcı değişikliklerini, hazırlık değişikliklerini ve üretilmiş dosyaları ayırt et. Belirsiz dosya sahipliğinde dosyayı koru.
- [x] F0.2 — Bu planı, README'yi, Compose'u, CI'ı ve teslim raporunu karşılaştır; eski veya çelişen bilgileri listele.
- [x] F0.3 — Docker servislerinin durumunu ve imaj bilgilerini kaydet; henüz gereksiz restart/rebuild yapma.
- [x] F0.4 — Aktif özel paketin ve kaynak dosyalarının varlığını, paket kimliğini ve checksum'unu içerik dökmeden kontrol et.
- [x] F0.5 — Mevcut yedeğin varlığını ve erişim izinlerini kontrol et. Yedekten sonra yeni pilot verisi oluştuysa veri değiştiren işlemlerden önce yeni bir yedek al.
- [x] F0.6 — Tekrarlanmaması gereken başarısız model/Kaggle denemelerini kayıtlardan doğrula; bu teslim planının dışında tut.

**Mevcut yedek konumu:** `data/private/local-pilot-backups/before-pilot-update-20261126T111730Z.dump`.

**Kabul ölçütü:** Korunacak dosyalar/veriler, güncel servis durumu ve eksik doğrulamalar kayıtlı; değişiklik öncesi geri dönüş noktası mevcut.

- [x] **Faz 0 tamamlandı.** Kanıt / not: 26 Kasım 2026'da yalnız okunur devralma denetimi yapıldı; bu fazda servis yeniden başlatılmadı, imaj yeniden oluşturulmadı, test veya veri değiştiren işlem çalıştırılmadı.

#### Faz 0 kanıt ve açık notlar

- Çalışma ağacı kirli: 72 sürümlenmiş dosya değiştirilmiş, 12 dosya/dizin sürüm denetimi dışında. Değişikliklerin önemli bölümü API pipeline/testleri, web/Docker/CI hazırlığı, raporlar ve yeni QLoRA deney dosyalarıdır. Sahipliği belirsiz tüm dosyalar korundu; `reset`, `clean` veya silme yapılmadı.
- Plan, README, Compose, CI ve taslak teslim raporu kontrollü yerel pilot kapsamı ve localhost sınırında tutarlı. Açık durum: taslak teslim raporu son web bağımlılık güncellemesinden sonraki sonuçların ekleneceğini söylüyor; bu doğrulama Faz 2'nin işidir.
- Dokümantasyon farkı: `README` içindeki doğrudan `docker compose up --build` alternatifi sağlık kontrollerini beklemez; önerilen `./baslat.sh` bekler. Faz 5/Faz 7'de çalıştırma yönergeleri tek anlamlı hale getirilecek.
- Altı servis çalışıyor. API, DB, TTS ve web sağlıklı; worker ve bakım servisi çalışır durumda. Tüm container yeniden başlatma sayıları 0. Çalışan imaj kimlikleri Faz 0 günlüğünde kaydedildi.
- Aktif paket mevcut: `ayt-history-exam-pack-v1`, 81 soru, SHA-256 `a36ffb0331cc42d4ad138a996cee722bec62cd73ac92bbb6093e349f2fd052e3`. Kaynak içeriği okunmadı veya rapora alınmadı.
- Yerel dönüş yedeği mevcut: `before-pilot-update-20261126T111730Z.dump`, 367.414 bayt, izin `0600`, SHA-256 `d2d2bdddbf18970ae51b0bf4e2a3f54797b28b51830d6cbf58ee18a161b1115c`. Faz 0 veri değiştirmedi. Sonraki veri değiştiren fazdan önce yedek yaşını tekrar değerlendirmek gerekir.
- QLoRA/Kaggle denemeleri teslim kapsamı dışındadır: ilk sürüm kuyrukta, ikinci sürüm `bitsandbytes` yokluğunda model yüklenmeden hata verdi, üçüncü `--no-run` kayıt denemesi çalıştırma öncesinde script/notebook dönüşümünde hata verdi. Bu fazda uzak koşu başlatılmadı ya da iptal edilmedi.

### Faz 1 — Tekrarlanabilir ortam ve test izolasyonu

**Amaç:** Testlerin pilot verisine zarar vermeden aynı sürümlerle çalışmasını sağlamak.

- [x] F1.1 — `.nvmrc`, web paket motor şartı, Docker Node sürümü ve CI Node seçiminin tutarlılığını kontrol et.
- [x] F1.2 — Python 3.12 ortamını ve `apps/api/constraints-pilot.txt` kullanımını doğrula; ortam uyuşmazlığını uygulama hatasından ayır.
- [x] F1.3 — API testleri uygulama içe aktarılmadan önce geçici DB'ye yönleniyor mu kontrol et. Gerçek `DATABASE_URL` miras alınmamalı.
- [x] F1.4 — E2E'nin geçici DB kullandığını ve test sırasında harici model servislerinin kapalı olduğunu doğrula.
- [x] F1.5 — Özel veri/model gerektiren testlerin eksik dosyada anlaşılır gerekçeyle atlandığını; sentetik testlerin özel dosyalara gereksiz bağlanmadığını kontrol et.
- [x] F1.6 — CI'ın E2E için beklenen Python ortamını oluşturduğunu kontrol et. Uzak CI çalıştırılmadıysa bunu açıkça kaydet.
- [x] F1.7 — API'de değişiklik varsa ilgili testleri çalıştır; ortak test altyapısı/bağımlılık değiştiyse tam API suite ve Ruff çalıştır. Önceki sonuç kullanılacaksa hangi kaynak/ortamla eşleştiğini kaydet.

**Kabul ölçütü:** Test hedefleri açık; mevcut pilot DB'si test hedefi değil; sürüm ve kurulum yolu tutarlı; başarısız test veya açıklanmamış skip yok.

- [x] **Faz 1 tamamlandı.** Kanıt / not: 26 Kasım 2026'da izolasyon kanıtı, Ruff ve tam API paketi güncel test ortamında çalıştırıldı. Uzak GitHub Actions çalıştırılmadı.

#### Faz 1 kanıt ve açık notlar

- Node sürüm zinciri tutarlı: `.nvmrc` ve Docker `22.23.4`, paket motor aralığı `>=22.13.0 <23`, CI `.nvmrc` kullanıyor. Terminalin varsayılan Node sürümü `18.19.1`; `source ~/.nvm/nvm.sh && nvm use` sonrası doğrulanan sürüm `22.23.4`. Faz 2 web komutları bu seçimle çalıştırılacak.
- Her iki yerel Python ortamı `3.12.3`. `constraints-pilot.txt`, çalışma zamanı ve test bağımlılıklarını sabitliyor; Docker ile API CI işi bu dosyayı kullanıyor.
- API `conftest.py`, test modülü içe aktarılmadan önce geçici SQLite `DATABASE_URL` ayarlıyor; model/harici koç değişkenlerini kapatıyor. Geçersiz PostgreSQL adresi zorla verilerek çalıştırılan iki uygulama testi yine geçti; canlı veritabanına düşülmedi.
- Playwright geçici dizinde SQLite kullanıyor. Harici model/koç değişkenleri test sunucusunda artık açıkça boş veya `false`; ana süreç ortamından değer devralmıyor. Bu yapılandırma Faz 2 E2E koşusunda davranışsal olarak yeniden doğrulanacak.
- Özel QLoRA veri/adaptör testleri dosya yoksa neden yazan `skipif` korumasına sahip; mevcut ortamda dosyalar bulunduğu için bu testler çalıştı. Tam API koşusundaki yalnız beş skip, eksik özel ek deneme PDF'sine ait `test_extract_ayt_deneme_history_candidates.py` vakalarıdır.
- CI, web E2E'sinden önce Python 3.12 ile API sanal ortamını kuruyor. Uzak CI henüz çalıştırılmadı; yerel sonuç uzak CI sonucu değildir.
- Doğrulama: `apps/api/.venv/bin/ruff check .` başarılı. `apps/api/.venv/bin/python -m pytest -q -rs`: **869 geçti, 5 atlandı, 1 Starlette/httpx kullanımdan kaldırma uyarısı**, 62,66 sn.

### Faz 2 — Son web güncellemesinin doğrulanması

**Amaç:** Henüz doğrulanmamış bağımlılık güncellemesini kabul etmek veya küçük, gerekçeli düzeltmeyle tamamlamak.

- [x] F2.1 — Doğru Node sürümüyle `npm ci` çalıştır; `package.json` ve lock dosyasının uyumunu doğrula.
- [x] F2.2 — `npm run lint` başarılı.
- [x] F2.3 — `npm run build` başarılı; TypeScript ve paketleme hatası yok.
- [x] F2.4 — `npm test` başarılı; beklenen web birim testleri çalışmış.
- [x] F2.5 — Standart `npm run test:e2e` başarılı. Özel paket olmadan atlanan dört testi ayrı göster.
- [x] F2.6 — `E2E_PRIVATE_PILOT_PACK` ile özel paket E2E'sini çalıştır; dört senaryonun gerçekten çalışıp geçtiğini doğrula.
- [x] F2.7 — `npm audit` sonucunu kaydet. Yeni bulguda etkilenen kullanım yolunu ve düzeltmeyi değerlendir; körlemesine `--force` kullanma.
- [x] F2.8 — Sonuçları sürümler, tarih ve komutlarla kaydet; eski sonuçlarla karıştırma.

**Kabul ölçütü:** Güncel web bağımlılıklarıyla lint/build/birim/E2E kontrolleri başarılı. Başarısız veya atlanan testler gizlenmemiş; bağımlılık bulguları gerekçesiz açık bırakılmamış.

- [x] **Faz 2 tamamlandı.** Kanıt / not: 26 Kasım 2026'da Node 22.23.4 ve temiz `npm ci` kurulumu ile web regresyonları tekrar doğrulandı.

#### Faz 2 kanıt ve açık notlar

- `source ~/.nvm/nvm.sh && nvm use --silent` ile Node `22.23.4` ve npm `10.9.9` seçildi. `npm ci` kilit dosyasından başarıyla tamamlandı; 167 paket denetlendi ve kurulum sonunda audit bulgusu yoktu.
- `npm run lint` başarılı. `npm run build` başarılı; Vite `8.4.0`, 42 modül ve 436,78 kB (gzip 126,15 kB) ana JavaScript çıktısı üretti.
- `npm test`: **16 geçti, 0 başarısız/atlandı**.
- Standart `npm run test:e2e`: **21 geçti, 4 atlandı**. Atlanan dört vaka yalnız `E2E_PRIVATE_PILOT_PACK` verilmediğinde tasarlanmış özel paket kabul testleridir; hata değildir. Playwright'ın test ortamında service worker'ı engellemesine ilişkin beklenen uyarılar görüldü.
- `E2E_PRIVATE_PILOT_PACK` ile yalnız özel paket dosyası çalıştırıldı: **4 geçti**. Bu koşu; cevap gizliliği, son kanıtı doğrulanmamış sorularda çekimserlik, 100 oturumda benzersiz kimlik/tekrar yazma/idempotent teslim ve klavye→koçluk→silme akışını kapsadı. Test geçici SQLite üzerinde çalıştı; PostgreSQL yük testi değildir.
- `npm audit --json`: kritik/yüksek/orta/düşük/toplam bulgu **0**. `--force` veya otomatik kırıcı güncelleme kullanılmadı.

### Faz 3 — Güncel Docker kurulumu ve servis sağlığı

**Amaç:** Test edilen kaynak sürümünü çalışan yerel uygulamaya taşımak.

- [x] F3.1 — `docker compose config -q` ve `bash -n baslat.sh` başarılı.
- [x] F3.2 — Son kaynak ve kilit dosyalarıyla gerekli imajları yeniden oluştur; build çıktısını kontrol et.
- [x] F3.3 — `./baslat.sh` ile başlat; API/DB/TTS/web sağlık kontrolleri tamamlanmadan hazır mesajı verilmediğini doğrula.
- [x] F3.4 — Altı servisin çalıştığını, yeniden başlatma döngüsü olmadığını ve bakım işleminin en az bir tur tamamlandığını doğrula.
- [x] F3.5 — Yalnız `127.0.0.1:5173` host portu açık; API, PostgreSQL ve TTS host portları yayımlanmıyor.
- [x] F3.6 — Ana sayfa ve OpenAPI 200; rol başlıklı sağlık isteği 200, rol başlıksız istek beklenen yetki reddini veriyor.
- [x] F3.7 — Eksik/geçersiz özel paket davranışını mevcut testlerden veya izole ortamdan doğrula. Aktif kaynakları silerek deneme yapma.
- [x] F3.8 — Kaynak durumu, imaj kimlikleri ve doğrulama zamanını kaydet.

**Kabul ölçütü:** Son test edilen kaynak sürümü çalışıyor; servisler kararlı; erişim localhost ile sınırlı; startup hataları görünür.

- [x] **Faz 3 tamamlandı.** Kanıt / not: 26 Kasım 2026'da güncel, kirli çalışma ağacından imajlar yeniden oluşturuldu ve `./baslat.sh` sağlık kontrolleri tamamlandıktan sonra başarıyla döndü.

#### Faz 3 kanıt ve açık notlar

- Başlatma öncesi `docker compose config -q`, `bash -n baslat.sh` ve `git diff --check` başarılı. Bakım servisinin olası saklama işlemi öncesinde güncel PostgreSQL yedeği alındı: `data/private/local-pilot-backups/before-phase3-20261126T124058Z.dump`, 367.414 bayt, izin `0600`, SHA-256 `573b8328de05e489fa0eb8a1f7d2adb40b3a9719eac296b1ff24381e22cc3674`.
- `./baslat.sh` güncel API/worker/bakım/web imajlarını yeniden oluşturdu; web build Vite `8.4.0` ile tamamlandı. Başlatıcı, API/DB/TTS/web sağlık kontrolleri başarılı olmadan "Uygulama hazır" mesajı vermedi.
- Altı servis çalışıyor. API, DB, TTS ve web Docker healthcheck'leri sağlıklı; worker ve bakım servisleri Docker healthcheck tanımlamasa da çalışır durumda. Tüm container yeniden başlatma sayıları 0. Bakım günlüğünde iki tur `removed: 0, expired: 0` kaydı var; yeni hata kaydı yok.
- Container port bağları doğrulandı: yalnız web `80/tcp → 127.0.0.1:5173`; API, proje PostgreSQL'i, TTS, worker ve bakımda host port eşlemesi yok. Makinede ayrıca `0.0.0.0:5432` dinleyen proje dışı bir servis görünüyor; proje DB container'ı bu portu yayımlamıyor ve değiştirilmedi.
- Canlı Nginx/API kontrolü: `/` 200, `/api/openapi.json` 200, `X-Role: student` ile `/api/health` 200, rol başlıksız `/api/health` 401.
- Aktif paket silinmeden, geçersiz veya eksik onaylı paket yapılandırmasının güvenli hata vermesini ve görsel/özgünlük kuralını kapsayan iki hedefli API testi geçti. Kaynak yüklenemezse çalışma zamanı `503` ile kapanır; sentetik pakete sessiz dönüş yapmaz.
- Çalışan imajlar: API `53c220a9…`, web `89ec921c…`, worker `6def5aa0…`, bakım `693ad467…`, TTS `9b76690a…`, PostgreSQL `e013e867…`. Kaynak çalışma ağacı kirli olduğundan imajlar bir Git commit'iyle değil, bu Faz 2'de doğrulanan güncel çalışma ağacıyla eşlenmiştir.

### Faz 4 — Gerçek pilotun kullanıcı akışları

**Amaç:** Docker/Nginx/PostgreSQL/Piper birleşiminde temel kullanımın çalıştığını doğrulamak.

Kontroller için açıkça test amaçlı geçici oturum oluştur; gerçek katılımcı kaydı üretme. Başarısızlık halinde de bu oturumları temizle. SQLite E2E kanıtını PostgreSQL testi gibi sunma.

- [x] F4.1 — Öğrenci girişinden sınava ulaşma ve 81 sorunun yüklenmesi.
- [x] F4.2 — Seçenek seçme/değiştirme ve yenileme sonrası oturumun devamı.
- [x] F4.3 — Aktif sınav yanıtlarında cevap anahtarı/açıklama bulunmaması.
- [x] F4.4 — Sınav teslimi, teslim sonrası yazma engeli ve sonuç ekranı.
- [x] F4.5 — Kanıtlı soruda koçluğun iki tur davranışı; ilk turda erken cevap ifşası olmaması.
- [x] F4.6 — Son kanıtı doğrulanmamış beş soruda kaynaklı koçluğun güvenli çekimserliği.
- [x] F4.7 — Gerçek Piper soru/şık ses yanıtı, geçerli WAV ve durdurma davranışı. Otomatik doğrulamayı telaffuz onayından ayır.
- [x] F4.8 — Klavye ile temel gezinme, görünür odak ve kontrol oturumunun silinmesi.
- [x] F4.9 — Oluşturulan tüm kontrol oturumları temizlendi; günlüklerde yeni uygulama hatası yok.

**Kabul ölçütü:** Temel akışta veri kaybı, cevap sızıntısı veya tamamlamayı engelleyen hata yok; sonuçlar gerçek çalışma ortamına ait.

- [x] **Faz 4 tamamlandı.** Kanıt / not: 26 Kasım 2026'da canlı Docker/Nginx/PostgreSQL/Piper hattında geçici kontrol oturumları oluşturuldu ve tamamı silindi. Bu kanıt Playwright'ın geçici SQLite E2E'sinden ayrıdır.

#### Faz 4 kanıt ve açık notlar

- Canlı öğrenci oturumu `201` ile başladı ve 81 soru döndü. Aktif oturum ile yenileme yanıtlarında cevap anahtarı, doğru etiket ve açıklama alanları bulunmadı. Bir seçenek iki kez değiştirilip yenilendiğinde son seçim korundu.
- Teslim sonrasında sonuç ekranı üretildi; aktif sınava yanıt yazma isteği `409` ile reddedildi. Kanıt demeti bulunan yanlış bir soru için ilk koçluk turu kaynak kimlikleriyle ancak açıklama/cevap açmadan döndü; ikinci, öğrenci yanıtı içeren turda açıklama açıldı.
- Son kanıtı doğrulanmamış beş soru yanlış yanıtlandıktan sonra teslim edildi. Her birinde sonuç alanları gizli kaldı; koçluk `source_unavailable`, boş kaynak kimliği ve açıklama açma izni olmadan güvenli çekimser döndü.
- Piper'a canlı olarak bir soru kökü ve bir şık için istek yapıldı: ikisi de `audio/wav`, `X-Audio-Source: piper` ve geçerli, boş olmayan WAV taşıyıcısı döndürdü. Headless Chromium'da arayüzün ses isteği bu gerçek yanıtı aldı; oynatmayı durdur düğmesinin `pause()` çağrısı yaptığı denetlendi. Bu otomatik denetim telaffuzun insan kabulü değildir.
- Arayüzde sınav düzenleme ekranından yalnız Tab/Boşluk/Enter ile başlatma, seçim, teslim ve silme tamamlandı; seçenekte `:focus-visible` durumu görüldü. Rota doğrudan sınav düzenleme ekranını açıyor; eski özel E2E'deki "Deneme alanına geç" düğmesi çalışan rotada yer almıyor.
- Oluşturulan iki API ve bir arayüz kontrol oturumu `204` ile silindi; API kontrolleri sonrasında `404` ile yoklukları doğrulandı. İlk arayüz denemelerindeki kontrol oturumları korumalı geri dönüş silme yoluyla temizlendi. Son 15 dakikalık API/web/TTS/worker/bakım günlüklerinde yeni `error`, `exception`, `traceback`, `critical` veya `fatal` kaydı yok; altı servis çalışıyor, API/DB/TTS/web sağlıklı.

### Faz 5 — Veri sürekliliği, bakım ve kurtarma

**Amaç:** Uygulamayı durdurma/açma ve hata sonrası kurtarmanın veri kaybına yol açmaması.

- [x] F5.1 — Kontrollü durdur/başlat sonrasında test oturumunun devamını ve named volume'lerin korunduğunu doğrula; ardından test oturumunu sil.
- [x] F5.2 — Ses cache'inin korunmasını doğrula; yeniden üretilebilir cache ile kullanıcı verisinin yedeğini birbirinden ayır.
- [x] F5.3 — Güncel yedeğin ayrı geçici DB'ye geri yüklenmesini doğrula veya mevcut geri yükleme kanıtının neden yeterli olduğunu kaydet. Canlı DB üzerine yazma.
- [x] F5.4 — Bakım servisinin süresi dolan oturum ve saklama süresi davranışını izole test verileriyle doğrula; gerçek kayıtların tarihlerini değiştirme.
- [x] F5.5 — Başlatma, durdurma, durum, günlük ve kurtarma adımlarını dokümanda açıkla; veri silen komutları normal işletim akışına koyma.
- [x] F5.6 — Ayrı ortamda şifreli yedekleme sorumlusu/sıklığı açık operasyonel iş olarak kaydedildi. Harici aktarım başlatılmadı.

**Kabul ölçütü:** Veri sürekliliği ve ayrı DB'ye geri yükleme kanıtlı; operatörün izleyebileceği kurtarma yolu var. Aynı diskteki yedek, disk arızasına karşı yeterli diye sunulmuyor.

- [x] **Faz 5 tamamlandı.** Kanıt / not: 26 Kasım 2026'da canlı named volume sürekliliği, ayrı DB geri yükleme ve izole bakım davranışı doğrulandı. Ayrı şifreli yedek sorumlusu/sıklığı B-03'te açık operasyonel iştir.

#### Faz 5 kanıt ve açık notlar

- Veri değiştiren kontrolden önce yeni PostgreSQL custom-format dönüş yedeği alındı: `data/private/local-pilot-backups/before-phase5-20261126T133850Z.dump`, 367.414 bayt, izin `0600`, SHA-256 `3751c83aa23aa653f1149ad002d04cce965dc3008a7197ec6b98fb23cdce3a7d`.
- Tam süreli geçici sınav oturumu bir yanıt ve Piper ses yanıtı ile oluşturuldu. Tüm stack kontrollü durdurulup aynı container'lar sıralı olarak başlatıldı; oturum aktif ve yanıtı korunmuş halde döndü. Yeniden alınan Piper WAV'ın bayt sayısı ve SHA-256 değeri aynıydı. Oturum `204` ile silindi, sonraki okuma `404` verdi; işlem sonunda sınav kaydı sayısı sıfırdı.
- `tts_audio_cache` named volume'u stop/start boyunca korundu: 405 dosya, 108.118.940 bayt. Bu cache yeniden üretilebilir; PostgreSQL pilot verisinin yedeği değildir. `postgres_data` ve `tts_audio_cache` volume'leri aynı adla bağlı kaldı.
- Faz 5 yedeği yalnız geçici `eristem_phase5_restore` veritabanına `pg_restore --exit-on-error` ile geri yüklendi. Yedi public tablo ve `learning_records` varlığı doğrulandı; geçici DB silindi. Canlı `eristem` DB'sine geri yükleme yapılmadı.
- İzole bakım testi `test_maintenance_erases_abandoned_raw_answers_and_deletes_old_sessions` geçti. Canlı bakım servisi yeniden başlatma sonrasında boş turlarda `removed: 0, expired: 0` yazdı. Test, eski/bırakılmış oturumun ham yanıtını silme ve eski kaydı kaldırma davranışını kapsar; gerçek kayıtların tarihleri değiştirilmedi.
- İlk kısa süreli kontrol, uzun Compose sağlık beklemesi sırasında kendi beş dakikalık süresine ulaşıp tamamlandı; kayıt silindi ve aktif oturum sürekliliği kanıtı olarak kullanılmadı. Tam süreli ikinci kontrol yukarıdaki kabul ölçütünü sağladı.
- İşletim kılavuzu sağlık bekleyen başlatma, veriyi koruyan durdurma ve ayrı DB geri yükleme yoluyla güncellendi. Ayrı ortamda şifreli yedek için sorumlu, hedef dizin ve sıklık henüz atanmadı; B-03 kapanmadan aynı disk yedeği disk arızası koruması sayılmaz.

### Faz 6 — İnsan kabulü ve kullanım sınırları

**Amaç:** Otomatik teknik doğrulama ile insan tarafından kabulü ayrı ve izlenebilir tutmak.

- [x] F6.1 — Gerçek cihaz, ekran okuyucu, görev listesi, sorumlu ve kanıt kaydı biçimi belirlendi.
- [ ] F6.2 — NVDA + Firefox görevleri gerçek cihazda tamamlandı.
- [ ] F6.3 — TalkBack + Chrome görevleri gerçek cihazda tamamlandı. Yerel pilotun ağ sınırı için ayrı kontrollü test düzeni belirlenmeden LAN'a açılmadı.
- [ ] F6.4 — Rızalı görme engelli yetişkin katılımcıyla görev gözlemleri yapıldı; prova kaydı gerçek katılımcı kanıtı sayılmadı.
- [ ] F6.5 — İnsan alan uzmanı içerik/kanıt kabulü kaydedildi; AI incelemesi öğretmen onayı sayılmadı.
- [x] F6.6 — V5 için dinleyici/lisans kabulü ayrı aday işi olarak açık bırakıldı; tamamlanmamış aday etkinleştirilmedi.
- [x] F6.7 — Yapılamayan görevlerin nedeni, gereken kişi/cihaz ve pilot kullanımına etkisi teslim raporuna yazıldı.

**Kabul ayrımı:** İnsan kabulü eksikken teknik paket teslim edilebilir; ancak “erişilebilirlik ve kullanıcı başarısı doğrulandı” denemez. Katılımcıyla kullanıma geçişte kapsam, rıza ve engelleyici bulgular ayrıca değerlendirilir. V5 kabulü mevcut Piper ile teknik teslimin ön koşulu değildir.

- [x] **Faz 6 durum kaydı tamamlandı:** Yapılanlar ve bekleyenler kanıtlarıyla ayrıldı.
- [ ] **İnsan kabulü tamamlandı:** Yalnız gerekli insan değerlendirmeleri gerçekten tamamlandığında işaretle.

#### Faz 6 kanıt ve açık notlar

- [İnsan kabul koşu paketi](faz6-insan-kabul-kosu-paketi.md), NVDA+Firefox ve TalkBack+Chrome A1–A7 görevlerini; katılımcı rızası/anonim gözlem kaydını; alan uzmanı kanıt kararını; V5 dinleyici ve lisans kabulünü tek koşu biçiminde toplar. Kanıtlar private tutulur; paket içerik veya öğrenci verisi taşımaz.
- Yerel ön koşul denetiminde Firefox, Chrome, Orca ve ADB mevcut; NVDA yoktur. `adb devices` bağlı Android cihaz göstermedi. Bu nedenle F6.2 ve F6.3 çalıştırılmadı; Orca, NVDA'nın yerine kabul edilmedi. Android erişimi yalnız ADB reverse ile yapılabilir, LAN'a açma kabul edilmez.
- F6.4 için rızalı görme engelli yetişkin katılımcı ve uygun rıza/araştırma düzeni yoktur. Prova, Playwright veya otomatik axe kaydı gerçek katılımcı kanıtı sayılmadı.
- F6.5 için insan tarih alan uzmanının private kaynak/kanıt kabul kaydı yoktur. AI kaynak incelemesi öğretmen onayı sayılmadı.
- V5 kör dinleme paketleri private alanda mevcut; dinleyici yanıtları ve kullanım/lisans kararı yoktur. V5 etkinleştirilmedi; öğrenci yolunda Piper korunur.
- Canlı yerel stack bu durum kaydı sırasında sağlıklıydı: altı servis çalışıyor, öğrenci sağlık isteği `200`. Bu teknik hazır oluş insan kabulü değildir.

### Faz 7 — Teslim raporu ve son kontrol

**Amaç:** Yapılan işin başka bir kişi tarafından anlaşılabilir ve tekrar doğrulanabilir olması.

- [x] F7.1 — [Teslim raporu](../reports/yerel-pilot-teslim-2026-11-26.md) son sonuçlarla güncellendi; geçici notlar temizlendi.
- [x] F7.2 — Çalıştırma komutları, adres, ön koşullar ve özel veri bağımlılıkları açık.
- [x] F7.3 — Yapılan değişiklikler, test/build sonuçları, skip nedenleri ve çalıştırılmamış kontroller listeli.
- [x] F7.4 — Canlı imajların kaynak sürümüyle eşleşmesi ve geri dönüş/yedek konumu kayıtlı.
- [x] F7.5 — İnsan kabulü, kaynak kullanım hakları ve yerel rol sınırları doğru ifade edilmiş.
- [x] F7.6 — Git diff ve yeni dosyalar gözden geçirildi; özel kaynak/veri/anahtar teslim kapsamına yanlışlıkla alınmadı. Kullanıcının mevcut çalışmaları korunuyor.
- [x] F7.7 — `git diff --check` başarılı; README, plan ve teslim raporu birbiriyle tutarlı.
- [x] F7.8 — Kullanıcıya çalıştırma yöntemi, sonuçlar ve kalan zorunlu manuel işler kısa ve açık biçimde iletildi.

**Teknik teslimin bitiş koşulu:** Güncel sürüm localhost üzerinde kararlı, ilgili otomatik kontroller başarılı, veri koruma/kurtarma doğrulanmış ve manuel kabul sınırları yazılı. Sadece build'in geçmesi veya ana sayfanın açılması teslim sayılmaz.

- [x] **Teknik yerel pilot teslimi tamamlandı.** Kanıt / not: 26 Kasım 2026'da Faz 0–7 kanıtları, çalıştırma yolu, canlı servis/imaj durumu, geri yükleme yolu ve insan kabul sınırları teslim raporunda birleştirildi. B-01–B-03, teknik teslimi geçersiz kılmadan insan/operasyon kabulünü açık tutar.

#### Faz 7 kanıt ve açık notlar

- Teslim raporu Faz 4–6 canlı/geri yükleme/insan kabul sonuçlarıyla sonlandırıldı. README ve işletim kılavuzu `./baslat.sh` ile sağlık bekleyen çalıştırmayı, localhost sınırını, özel veri bağımlılıklarını ve ayrı DB geri yükleme yolunu açıklar.
- Son teknik kontroller: `git diff --check`, `docker compose config -q` ve `bash -n baslat.sh` başarılı. Altı servis çalışıyor; API, PostgreSQL, Piper ve web sağlıklı. Öğrenci sağlık isteği `200` döndü.
- Çalışan imaj kimlikleri teslim raporunda kaydedildi. Faz 5 yedeği `before-phase5-20261126T133850Z.dump` ayrı geçici DB'ye geri yüklenerek doğrulandı; canlı DB üzerine geri yükleme yapılmadı.
- Git incelemesinde değişmiş veya sürüm denetimi dışındaki dosyalarda `data/private/`, `data/meb/` veya `.env` yolu bulunmadı; bu alanlar `.gitignore` ile dışarıda tutuluyor. Sahipliği belirsiz `yapmı yapma mı` dosyası ve önceden var olan araştırma/deney değişiklikleri korunarak teslim kapsamına alınmadı. Anahtar benzeri değişken adları içerik/anahtar değeri olarak rapora dökülmedi.
- Teknik teslim yalnız bu bilgisayardaki kontrollü pilot içindir. `X-Role` geliştirme başlığı gerçek kimlik doğrulama değildir; OIDC olmadan LAN/Internet yayını yapılmaz. İnsan kabulü, kaynak hakları ve şifreli ayrı yedek sorumluluğu B-01–B-03'te bekler.

### Faz 8 — Erişilebilir soru kitabı, öğretmen asistanı ve Nisan Kumru sesi

**Ürün hedefi:** Kullanıcı, MEB'e dayalı soru kitabını açıp soruları tek tek çözebilmeli. Yanlış veya kararsız yanıtta öğretmen asistanı, fine-tune edilmiş LLM ile soruya bağlı MEB RAG kanıtını kullanarak kullanıcıyı çözüm adımlarına yönlendirmeli. Seslendirme, kabul edilmiş Nisan Kumru fine-tune sesiyle yapılmalı. Akış; görme engelli kullanıcının ekran okuyucu, klavye/dokunma, görünür metin ve isteğe bağlı sesli yönlendirmeyle bağımsız kullanabileceği biçimde tasarlanmalı.

Bu hedef mevcut Piper, deterministik koçluk ve kapalı model/ses adaylarının yerine geçtiği iddiası değildir. Faz 8 görevleri ve kabul kapıları gerçekten tamamlanana kadar mevcut güvenli akış korunur.

- [x] F8.1 — Ürün sözleşmesini yaz: soru kitabı gezinmesi, yanlış/kararsız yanıt tetikleyicisi, ilk ipucunda cevap gizliliği, ikinci tur açıklama, çekimserlik, silme ve geri dönüş davranışları. Aktif sınav ile çalışma/koçluk modlarını açıkça ayır. Kanıt: [Faz 8 ürün sözleşmesi](faz8-urun-sozlesmesi.md).
- [ ] F8.2 — Soru kitabına alınacak her soru için izin/kullanım kaydı, soru kimliği, konu, görsel erişilebilirlik durumu ve cevap anahtarı izolasyonunu doğrula. Görsel bağımlı veya kaynak hakkı belirsiz soruyu etkin akışa alma. Teknik kapı ve öğretmen kayıt formu tamamlandı: kaynak checksum'ına bağlı hak sahibi/yetki referansı kaydı olmayan soru öğrenci kataloğundan gizlenir. Gerçek hak kaydı ve uzman doğrulaması B-04 nedeniyle bekliyor.
- [ ] F8.3 — Her etkin soru için MEB kaynak checksum'ı, bölüm/sayfa-konum bilgisi ve insan onaylı kanıt demetini oluştur. RAG yalnız bu onaylı demetten getirsin; yeterli kanıt yoksa koçluk güvenli çekimser kalsın.
- [ ] F8.4 — Fine-tune LLM adayını cevap anahtarından yalıtılmış, kaynak bağlı öğretmen asistanı olarak değerlendir. Erken cevap ifşası, kaynak dışı iddia, yanlış kanıt, gereksiz çekimserlik, gecikme ve hata geri dönüşünü kapalı test ile ölç; başarısızlıkta mevcut deterministik koça dön. Kaggle'dan alınmış Qwen3-14B LoRA adaptörü ve kabul raporları private depoda vardır; son rapor kapalı yerel değerlendirme beklediğini, artefakt manifesti ise `runtime_enabled: false` olduğunu söyler. 27 Kasım'da açık geliştirme kümesinde taban 4B, damıtılmış 4B ve öğretmen 14B karşılaştırıldı: öğrenci 4B, tabana göre belirgin davranış kazanımı ve öğretmene göre daha düşük gecikme/bellek gösterdi; eğitim/değerlendirme grup kesişimi sıfır ve cevap anahtarı kullanımı sıfırdı. Bu sonuç kapalı test veya insan kabulü değildir; ayrıntı [üç model raporunda](../reports/llm-damitma-uc-model-karsilastirma-2026-11-27.md). Teknik çalışma zamanı kapısı tamamlandı: yalnız aday checksum'ı, insan etiketli kapalı değerlendirme sıfır kritik hata oranları ve uzman kabulü içeren private manifest LLM çağrısını açabilir. Geçerli kabul kaydı olmadığından deterministik koç etkin kalır.
- [ ] F8.5 — Nisan Kumru fine-tune sesinin kullanım hakkını, dinleyici kabulünü, telaffuz/doğallık kontrolünü ve gerçek soru kitabı metinleriyle erişilebilir oynatma davranışını doğrula. Bu kabul bitmeden Piper etkin kalır. V5 çalışma zamanı manifesti hem etkinlik hem dinleyici kabulü istemeden WAV sunmaz; Nisan Kumru için bu kanıtlar yoktur.
- [x] F8.6 — Soru kitabı ve öğretmen asistanını ekran okuyucu, klavye, dokunmatik, görünür odak, metin eşdeğeri ve ses durdurma/yineleme ile erişilebilir uygula. Ses, renk veya hareket hiçbir işlem için tek yol olamaz. Kanıt: Node 22.23.4 ile erişilebilirlik/sesli gezinme Playwright koşusu 5/5 geçti; ayrıntı [Faz 8 teknik durum kaydında](../reports/faz8-teknik-durum-2026-11-26.md).
- [ ] F8.7 — NVDA+Firefox, TalkBack+Chrome ve rızalı görme engelli yetişkinlerle uçtan uca görevleri gerçekleştir: kitabı açma, soru çözme, yanlış yanıttan koçluk alma, kaynak/çözüm aşamalarını ayırt etme, sesi durdurma ve veriyi silme. Kritik engelde ilgili akışı yayımlama.
- [ ] F8.8 — Tarih alan uzmanı; soru kapsamını, MEB kanıt demetlerini ve koçluk sınırlarını private kabul kaydıyla onaylasın. AI incelemesini insan uzman onayı yerine koyma. Teknik kapı ve öğretmen formu tamamlandı: kaynak sürümüne bağlı uzman kaydında kapsam, kanıt ve koçluk kontrollerinin tamamı olmadan öğrenci yayını açılmaz; gerçek uzman kabulü B-04 nedeniyle bekliyor.
- [ ] F8.9 — Yerel pilotta ölçülen başarı, hata, yardım ihtiyacı, ses ve erişilebilirlik bulgularını kişisel veri/soru metni/cevap anahtarı içermeden raporla; kabul edilen kapsamın dışındaki soru veya araçları etkinleştirme.

**Faz 8 kabul ölçütü:** Etkin her soru izinli ve insan onaylı MEB kanıtıyla izlenebilir; asistan cevap anahtarını erken açıklamaz ve yetersiz kanıtta çekimser kalır; kabul edilmiş Nisan Kumru sesi erişilebilir şekilde oynar; gerçek ekran okuyucu ve katılımcı görevlerinde kritik engel kalmaz. Bu ölçütler sağlanmadan fine-tune LLM, Nisan Kumru sesi veya yeni RAG kapsamı öğrenci çalışma yoluna alınmaz.

- [ ] **Faz 8 tamamlandı.** Kanıt / not: F8.1 ve F8.6 teknik olarak doğrulandı; geçici koçluk durumunun kullanıcı tarafından silinmesi eklendi. Kaggle/özel artefakt denetimi, model ve ses adaylarının depoda bulunduğunu doğruladı. F8.2–F8.5, F8.7–F8.9; insan kabulü, kapalı değerlendirme ve gerçek ekran okuyucu/katılımcı koşuları tamamlanmadığı için açıktır. Ayrıntı: [Faz 8 teknik durum kaydı](../reports/faz8-teknik-durum-2026-11-26.md).

## 5. Blokaj ve karar kaydı

Erişim veya kapsam kararı gerekiyorsa yalnız gerekli soruları toplu sor. Yanıt yokken kapsamı değiştirme. Dış bağımlılık nedeniyle bekleyen iş, başarılı sayılmaz.

| No | İlgili görev | Blokaj / karar | Gereken girdi veya kişi | Bağımsız devam edebilecek işler | Durum |
| --- | --- | --- | --- | --- | --- |
| B-01 | F6.2–F6.4 | Gerçek cihaz ve katılımcı kabulü | Uygun cihazlar, katılımcı ve rıza süreci | Teknik fazlar | Bekliyor |
| B-02 | F6.5–F6.6 | İnsan içerik/ses değerlendirmesi | Alan uzmanı; V5 kullanılacaksa dinleyici ve lisans kabulü | Piper ile teknik teslim | Bekliyor |
| B-03 | F5.6 | Ayrı ortamda şifreli yedek operasyonu | Proje sahibi: sorumlu, hedef ve sıklık | Yerel teknik fazlar | Bekliyor |
| B-04 | F8.2–F8.3 | Soru ve MEB kanıt demeti kullanım/onay kaydı | Kaynak hakkı sahibi ve tarih alan uzmanı | F8 ürün sözleşmesi ve kapalı değerlendirme | Bekliyor |
| B-05 | F8.4 | Fine-tune LLM'in öğrenci yoluna alınması | Kapalı test, güvenlik/kalite kabulü ve geri dönüş kararı | RAG kanıt hazırlığı ve erişilebilir arayüz | Bekliyor |
| B-06 | F8.5 | Nisan Kumru sesi kullanım hakkı ve dinleyici kabulü | Hak sahibi/lisans kaydı ve bağımsız dinleyiciler | Piper ile mevcut pilot | Bekliyor |

## 6. İlerleme günlüğü

Her çalışma sonunda bir satır ekle. Kanıt konumu içerik barındırmayan rapor/log yolu olabilir; özel dosyanın içeriğini buraya kopyalama.

| Tarih | Faz / görev | Yapılan işlem | Sonuç ve kanıt | Sıradaki kritik adım |
| --- | --- | --- | --- | --- |
| 26 Kasım 2026 | Plan | Önceki çalışma bilgileri fazlı kontrol listesine dönüştürüldü | Yalnız bu plan dosyası oluşturuldu; uygulama/test/servis işlemi yapılmadı | Uygulamaya geçilmesi istendiğinde Faz 0 |
| 26 Kasım 2026 | Faz 0 | Çalışma ağacı, belgelendirme, özel paket, yedek ve çalışır servisler yalnız okunur olarak devralındı | API `07aa4145…`, web `0053c4a3…`, worker `c415b31c…`, bakım `7f755901…`, TTS `2c533b65…`, PostgreSQL `e013e867…`; tüm container yeniden başlatma sayıları 0. Paket/yedek checksum'ları Faz 0 kanıt notunda | Faz 1: test ortamı ve bağımlılık izolasyonu |
| 26 Kasım 2026 | Faz 1 | Test DB/model izolasyonu, sürüm zinciri ve CI kurulumu incelendi; tam API doğrulaması çalıştırıldı | Geçersiz dış `DATABASE_URL` ile iki izolasyon testi geçti; Ruff temiz; API **869 geçti, 5 atlandı**. E2E harici model değişkenleri açıkça kapatıldı | Faz 2: Node 22 ile web lint/build/test/E2E ve audit |
| 26 Kasım 2026 | Faz 2 | Web bağımlılık güncellemesi temiz kurulumla regresyon testinden geçti | Node 22.23.4; lint/build; **16** birim testi; standart E2E **21 geçti/4 özel-paket atlandı**; özel paket E2E **4 geçti**; audit 0 bulgu | Faz 3: güncel kaynakla Docker imajlarını yeniden oluşturmak |
| 26 Kasım 2026 | Faz 3 | Güncel kaynakla Docker imajları yeniden oluşturuldu ve başlatıcıyla sağlık kontrolleri tamamlandı | Altı servis çalışıyor, yeniden başlatmalar 0; yalnız web `127.0.0.1:5173` yayımlı; HTTP kontrolleri 200/200/200/401; yeni Phase 3 DB yedeği alındı | Faz 4: gerçek pilot kullanıcı akışları |
| 26 Kasım 2026 | Faz 4 | Canlı Docker/Nginx/PostgreSQL/Piper hattında geçici öğrenci oturumları ve gerçek web arayüzü doğrulandı | 81 soru; aktif sınav gizliliği; seçim/yenileme; teslim sonrası `409`; iki turlu koçluk; 5 güvenli çekimserlik; 2 Piper WAV; klavye/odak/durdurma/silme geçti. Tüm kontrol oturumları silindi, son günlüklerde yeni uygulama hatası yok | Faz 5: veri sürekliliği ve kurtarma |
| 26 Kasım 2026 | Faz 5 | Named volume sürekliliği, ayrı DB geri yükleme ve bakım davranışı doğrulandı | Tam süreli test oturumu stop/start sonrası korundu ve silindi; Piper WAV değişmedi; cache 405 dosya/108.118.940 bayt; ayrı DB restore 7 tablo; izole bakım testi geçti | Faz 6: insan kabulü ve kullanım sınırları |
| 26 Kasım 2026 | Faz 6 | İnsan kabul koşu paketi ve kullanım sınırları kayıt altına alındı | NVDA/Android/katılımcı/alan uzmanı/dinleyici kabulü yok; otomatik kanıt insan kabulü sayılmadı; V5 kapalı kaldı | Faz 7: teknik teslim kaydı; insan kabul blokajları açık |
| 26 Kasım 2026 | Faz 7 | Teslim raporu, README ve son teknik denetim tamamlandı | `git diff --check`, Compose ve başlatıcı denetimi başarılı; 6 servis çalışıyor; özel veri/env teslim dışı; B-01–B-03 açık | İnsan/operasyon kabul girdileri |
| 26 Kasım 2026 | Faz 8 | Ürün hedefi ölçülebilir kabul kapılarına dönüştürüldü | Soru kitabı, MEB RAG, fine-tune LLM, Nisan Kumru sesi ve erişilebilirlik için F8.1–F8.9 planlandı; henüz etkinleştirme yok | B-04–B-06 ve insan kabul girdileri |
| 26 Kasım 2026 | Faz 8 | Soru kitabı/koçluk sözleşmesi, kullanıcı silme davranışı ve otomatik erişilebilirlik doğrulaması tamamlandı | İlgili API testleri 51 geçti; web lint başarılı; Node 22.23.4 ile soru erişilebilirliği/sesli gezinme E2E 5 geçti. F8.1/F8.6 kapandı; fine-tune LLM ve Nisan Kumru sesi etkinleştirilmedi | B-04–B-06, NVDA/TalkBack ve rızalı katılımcı kabulü |
| 26 Kasım 2026 | Faz 8 / F8.2 | Kullanım-hakkı kaydı öğrenci yayın kapısına bağlandı | Kaynak denetimli eski 15 soru, ayrı hak kaydı olmadığı için canlı katalogda 0 görünür soruya düştü; soru kitabı/API testleri 55 geçti, web lint/build ve ilgili E2E 5 geçti | B-04: gerçek hak kaydı ve tarih alan uzmanı onayı |
| 26 Kasım 2026 | Faz 8 / F8.2 | Hak sahibi, yetki referansı ve inceleme beyanı için öğretmen formu eklendi | Web lint/build ve ilgili E2E 5 geçti; onaysız kayıt yayın kapısını açmaz | B-04: gerçek hak kaydı ve tarih alan uzmanı onayı |
| 26 Kasım 2026 | Faz 8 / F8.4–F8.5 | Fine-tune LLM ve V5 ses çalışma zamanı kapıları içerik taşımadan denetlendi | İlk envanter eksikti: Kaggle Qwen3-14B LoRA adaptörleri ve kabul raporları ile V5 ses adayları private depoda bulundu. Son LLM kabul kararı kapalı yerel değerlendirme bekliyor; V5 manifestleri çalışma zamanını kapalı ve dinleyici incelemesini zorunlu işaretliyor | B-05, B-06 ve insan kabul girdileri |
| 26 Kasım 2026 | Faz 8 / F8.8 | Kaynak sürümüne bağlı tarih alan uzmanı kabul kapısı ve formu eklendi | Uzman kapsam/kanıt/koçluk kontrolleri olmadan soru yayınlanmaz; API 55 test, web lint/build ve ilgili E2E 5 geçti | B-04: gerçek tarih alan uzmanı kabulü |
| 26 Kasım 2026 | Faz 8 / F8.4 | LLM çalışma zamanı kabul kapısı eklendi | `LOCAL_TUTOR_LLM_SERVE` artık tek başına yeterli değil; private kabul manifestinde aday checksum'ı, kapalı değerlendirme ve uzman kabulü doğrulanmadan LLM çağrılmaz. API ilgili testleri 26 geçti; Ruff, Compose ve diff denetimi temiz | Kapalı değerlendirme ve uzman kabulü kaydı |
| 26 Kasım 2026 | Faz 8 / soru-ses hazırlığı | OGM 2018–2026 EA ve SÖZ çıkmış AYT PDF'leri private kaynak envanterine alındı; Tarih-1 bölümünden checksum bağlı aday ve cevap anahtarı artefaktları üretildi | Her kaynakta 89 cevap kaydı; EA birincil, SÖZ karşılaştırma kaynağı. 62 metin tabanlı aday ve 28 görsel/düzen inceleme kaydı ayrıldı. Kaynak/cevap çıkarım testleri 3 geçti | 62 metin tabanlı EA sorusu için Kaggle V5 üretim koşumu ve sonuç WAV'lerinin checksum doğrulaması |
| 26 Kasım 2026 | Faz 8 / statik ses hazırlığı | Çıkmış AYT Tarih-1 EA adayları için Kaggle V5 sabit ses manifesti üretildi | Private manifest 62 soru, 372 ses birimi ve 368 benzersiz metin içerir; mevcut koşucu sayı içeren 67 birimi ayrı telaffuz doğrulamasına bırakır. Manifest üretim testi geçti | Private Kaggle koşumu, indirilen WAV bütünlüğü ve dinleyici kabulü |
| 27 Kasım 2026 | Faz 8 / F8.4 | Taban 4B, damıtılmış 4B ve öğretmen 14B aynı açık geliştirme kümesinde karşılaştırıldı | 144 örnek; eğitim/değerlendirme grup kesişimi 0; cevap anahtarı ve kapalı test yok. Damıtılmış 4B %97,92 soru ile bitirme, 4,68 sn tam yanıt p50 ve 3,03 GB tepe GPU belleğiyle teknik aday oldu; ayrıntı [üç model raporunda](../reports/llm-damitma-uc-model-karsilastirma-2026-11-27.md) | Kör insan rubriği, kapalı kabul testi ve alan uzmanı kararı olmadan çalışma zamanını açmamak |

## 7. Sonraki modele kısa devir talimatı

Önce bu dosyayı ve mevcut diff'leri oku. Kullanıcının son talimatı planlamaysa kod yazma. Uygulama istendiyse açık Faz 8 görevini, B-01–B-06 girdilerini ve ilgili kabul kapılarını doğrula; tamamlanmış ve hâlâ geçerli kanıtları gerekçesiz yeniden üretme. Kapsamı kontrollü yerel pilot olarak koru; mevcut kullanıcı verilerini, araştırma sonuçlarını ve kapalı kabul kapılarını değiştirme.
