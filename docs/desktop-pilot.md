# ErişSTEM masaüstü pilotu

Masaüstü pilotu, mevcut öğrenci web arayüzünü yeniden yazmaz. Electron kabuğu
yalnızca `127.0.0.1:5173` adresindeki yerel ErişSTEM uygulamasını açar ve
gerekirse proje kökündeki sabit `baslat.sh baslat` komutuyla Docker servislerini
hazırlar. API, veritabanı, Piper TTS ve kaynak verileri uygulamanın yerel
sınırında kalır; masaüstü kabuğu bunlara doğrudan erişim vermez.

## Neden bu ilk dağıtım biçimi?

- React arayüzü ve `/api` aynı-origin sözleşmesi korunur.
- Mevcut Docker sağlık denetimleri masaüstü sürümünde de geçerlidir.
- Electron yalnız uygulamanın loopback originine gider; başka bir siteye
  yönlendirme, yeni pencere, Node API'leri ve web içeriğinden Docker erişimi
  kapalıdır.
- Mikrofon izni yalnız loopback uygulamasının sesli komut isteği için verilir.
  Kamera izni verilmez.

Bu, tek dosyalık ve Docker'sız bir ürün paketi değildir. O aşama; Python API,
Piper ses modeli, PostgreSQL veri geçişi, güncelleme ve geri dönüş senaryoları
ayrı ayrı gerçek cihazlarla doğrulanmadan yapılmamalıdır.

## Geliştirme

Node 22 seçiliyken:

```bash
nvm use
cd apps/desktop
npm install
cd ../..
./scripts/run-desktop.sh
```

Kabuk hizmetleri başlatır, sağlık kontrolünü bekler ve sonra öğrenci arayüzünü
açar. Çalışan servisleri kapatmak için proje kökünde `./baslat.sh durdur`
kullanın.

## Linux paketi

```bash
nvm use
./scripts/package-desktop-linux.sh
```

Oluşan `.deb`, Electron kabuğunu içerir. İlk açılışta **ErişSTEM klasörünü
seç** düğmesiyle `baslat.sh` bulunan proje kökü seçilir; seçim kullanıcıya özel
ayar alanında saklanır. İstenirse uygulama `ERISTEM_PROJECT_ROOT` ortam
değişkeniyle de başlatılabilir. Pilot bilgisayarda Docker Engine/Compose kurulu
ve çalışır durumda olmalıdır.

## Sesli erişim ve uyandırma sözcüğü

`Alt+Y` ilerleme asistanını açar; sayfayı seslendirir ve seslendirme
tamamlanınca tek komut için mikrofonu açar. Bu, uygulamanın kendi sesini komut
diye algılamasını önler. Ses tanıma için önce cihaz içi Türkçe destek denenir;
tarayıcı sağlayıcısına olası uzak işleme için uygulama otomatik geçmez.

Sürekli dinleyen “ErişSTEM” uyandırma sözcüğü bu pakette bilinçli olarak yoktur.
Bu özellik ancak cihaz içi bir uyandırma modeli, görünür açık/kapalı durumu,
mikrofon LED'i, pil etkisi testi ve görme engelli katılımcılarla izinli pilot
değerlendirmesi tamamlandığında eklenebilir. Ses kaydı veya ses metni varsayılan
olarak saklanmaz.
