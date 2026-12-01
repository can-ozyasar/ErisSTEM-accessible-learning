# Masaüstü pilot kabuğu ve ses uyandırma sınırı

## Karar

ErişSTEM'in ilk masaüstü dağıtımı Electron tabanlı, Linux odaklı bir yerel
pilot kabuğudur. Kabuğun tek görevi mevcut yerel uygulamayı kontrol etmek ve
yalnız `http://127.0.0.1:5173` arayüzünü göstermektir. Öğrenci arayüzü React
olarak kalır; API/TTS/veritabanı Docker Compose sağlık sözleşmesini korur.

Kabuğun web içeriğine Node, dosya sistemi, kabuk veya Docker yetkisi verilmez.
Kabuğun başlatabildiği tek işlem, doğrulanmış proje kökündeki sabit
`baslat.sh baslat` komutudur. Kamera izni kapalıdır; mikrofon yalnız loopback
originin sesli-komut isteğinde ve işletim sistemi izniyle kullanılır.

## Gerekçe

Masaüstü kabuğu, yerel ses çıkışı ve mikrofon izni akışını tarayıcı sekmesine
göre daha denetlenebilir hale getirir. Bununla birlikte mevcut Python, Piper,
PostgreSQL ve özel veri dizinlerini tek bir pakete sıkıştırmak ilk pilot için
güvenli bir dağıtım veya güncelleme yolu değildir.

Bu çalışma alanında Tauri için gereken güncel Rust/WebKit geliştirme araçları
kurulu değildir. Node 22 zaten web arayüzünün desteklenen aracı olduğundan,
ilk doğrulanabilir kabuk Electron ile sağlanır. Gelecekteki platformlar arası
paketleme kararı pilot sonuçları ve bakım maliyetiyle yeniden değerlendirilir.

## Uyandırma sözcüğü

Siri benzeri davranış tek bir ses frekansı değildir; cihaz içinde çalışan,
ses akışından bir uyandırma ifadesini ayıran sürekli bir sınıflandırıcıdır.
Tarayıcı/Electron mikrofon izni bunu kendiliğinden güvenli veya erişilebilir
yapmaz. Bu nedenle sürekli dinleme varsayılan kapalıdır ve ilk masaüstü
pilotunun kapsamı dışındadır.

Bir sonraki aşama ancak aşağıdaki koşullarla açılır:

1. Türkçe için cihaz içi uyandırma modeli ve yanlış-uyandırma ölçümü;
2. görünür ve sesli açık/kapalı bildirim, fiziksel mikrofon durumu;
3. sesin ağ üzerinden gönderilmediğinin teknik denetimi;
4. gürültü, ekran okuyucu ve kulaklık koşullarında izinli kullanıcı testi;
5. pil/CPU sınırı ve tek tuşla devre dışı bırakma.
