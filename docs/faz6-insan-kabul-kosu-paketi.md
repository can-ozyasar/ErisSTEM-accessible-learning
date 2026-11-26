# Faz 6 — insan kabul koşu paketi

**Kapsam:** Tek bilgisayarda kontrollü yerel pilot.  
**Durum:** Hazır; insan değerlendirmesi henüz yapılmadı.  
**Kanıt ilkesi:** Otomatik test, teknik ön koşuldur; insan kabulü değildir.

Bu paket, gerçek cihaz ve kişiler hazır olduğunda Faz 6'yı aynı yöntemle
tekrarlanabilir yürütmek içindir. Soru metni, cevap anahtarı, öğrenci yanıtı,
ses dosyası, kimlik veya rıza belgesi bu dosyaya eklenmez. Gerçek kayıtlar
private saklama alanında tutulur ve Git'e alınmaz.

## Başlamadan önce

- Uygulamayı `./baslat.sh` ile başlat; `./baslat.sh durum` çıktısında API,
  PostgreSQL, Piper ve web sağlıklı olmalı.
- Her koşuda uygulama sürümü/çalışan imaj kimliği, tarih-saat, cihaz, işletim
  sistemi, tarayıcı, ekran okuyucu sürümü ve giriş yöntemi kaydedilmeli.
- Uygulama yalnız `127.0.0.1:5173` üzerinde kalmalı. Android deneyi için
  yalnız bağlı, güvenilen cihazda `adb reverse tcp:5173 tcp:5173` kullanılmalı;
  LAN'a açma veya `0.0.0.0` bağlama yapılmamalı. Test sonunda
  `adb reverse --remove tcp:5173` çalıştırılmalı.
- Katılımcı deneyi için yazılı/anlaşılır rıza, saklama süresi ve geri çekme
  yolu açıklanmadan uygulamada `participant` türünde kayıt açılmamalı.
- Otomatik testin veya prova oturumunun insan gözlemi yerine geçtiği
  söylenmemeli. Gerçek katılımcı kaydı yoksa yayın kontrolü açılmamalı.

## Koşu rolleri ve kanıt konumu

| Koşu | Sorumlu | Gerekli araç/kişi | Kanıt | Geçiş ölçütü |
| --- | --- | --- | --- | --- |
| NVDA + Firefox | Erişilebilirlik test sorumlusu | Windows, güncel NVDA ve Firefox | Private A1–A7 görev kaydı | Her görevde sonuç ve engel kaydı var |
| TalkBack + Chrome | Erişilebilirlik test sorumlusu | Android, TalkBack, Chrome, USB/ADB | Private A1–A7 görev kaydı | Her görevde sonuç ve engel kaydı var |
| Katılımcı gözlemi | Araştırmacı | Rızalı görme engelli yetişkin | Anonim görev gözlemi ve rıza referansı | Yardım/engel/atlama ayrılmış |
| İçerik ve kanıt | Tarih alan uzmanı | Aktif paket, private kanıt demeti/PDF kırpımı | Private uzman karar referansı | İnsan kararı ve kapsam açık |
| V5 ses adayı | Bağımsız dinleyiciler ve lisans sorumlusu | Private kör dinleme paketleri, lisans kaydı | Private yanıt manifesti ve lisans kararı | Eksiksiz yanıtlar, kritik artefact yok, kullanım hakkı açık |

Sorumlu kişi adı veya katılımcı kimliği bu dosyada yazılmaz. Her kanıt kaydı
takma kod, tarih ve private referansla ilişkilendirilir.

## Ekran okuyucu görevleri

Her iki ortamda da [AYT manuel kontrol listesi](erisilebilirlik-tasarim-ve-pilot.md)
içindeki A1–A7 görevleri aynen uygulanır:

1. Sınav düzenleme ekranını bulma ve başlatma onayı.
2. İlk sorunun başlık, kök, yanıt grubu ve seçeneklerini okuma.
3. Şık seçme, yenileme ve aktif sınavda cevap/çözümün gizli kaldığını doğrulama.
4. Soru gezinmesi, işaretleme ve süre bilgisini anlama.
5. Sonuç ekranı ve ilk koçluk ipucunda erken cevap ifşasının olmaması.
6. Gerekçe alanı ve ikinci koçluk turunda izin verilen açıklamanın okunması.
7. Prova verisini silme ve başlangıç durumuna dönüş.

Her görev için yalnız şu değerlerden biri kaydedilir: `tamamlandı`,
`yardımla_tamamlandı`, `başarısız`, `uygulanmadı`. Engel varsa hangi öğede
odak/duyuru sorunu olduğu ve beklenen-duyulan farkı yazılır; soru veya yanıt
metni yazılmaz. Kritik bir erişim engeli varsa akış açılmaz, sorun düzeltilir
ve aynı görev yeniden koşulur.

## Katılımcı oturumu

Katılımcıdan önce amaç, isteğe bağlı ses/ekran kaydı, anonim gözlem, saklama
süresi ve geri çekme yolu anlaşılır biçimde açıklanır. Katılımcı kendi erişim
aracını ve giriş yöntemini seçer; görevi geçebilir, mola verebilir veya
oturumu bitirebilir. Araştırmacı yardım verirse sayısı ve türü kaydedilir.

Gözlem şeması [öğrenme atölyesi pilotundaki](ogrenme-atolyesi-pilot.md)
anonim şablonu izler. Sonuçlar kişi/cihaz/görev bazında raporlanır; küçük
örneklemden genellenebilir başarı oranı çıkarılmaz. Prova kaydı, otomatik E2E
ve rıza referansı olmayan form insan katılımcı kanıtı değildir.

## İçerik ve V5 kararları

Tarih alan uzmanı, aktif paketin kaynak kullanım sınırlarını, kanıt
demetlerinin uygunluğunu ve insan onayının hangi soruları kapsadığını private
kayda bağlar. AI kaynak incelemesi insan öğretmen/alan uzmanı onayı değildir.
Beş son kanıtı doğrulanmamış soru için güvenli çekimserliğin korunması ayrıca
kontrol edilir.

V5 aday sesi varsayılan öğrenci yoluna alınmaz. Kör dinleme yanıtları,
artefact değerlendirmesi ve kullanım/lisans kararı tamamlanmadan Piper aktif
kalır. Ayrıntılı paket ve birleştirme yöntemi [TTS dinleme pilotunda](tts-dinleme-pilotu.md)
tanımlıdır.

## Kapanış kaydı

Her koşu sonunda aşağıdaki içeriksiz özet private kabul günlüğüne yazılır:

```text
Koşu kodu / tarih:
Uygulama sürümü ve ortam:
Görev sonuçları (A1–A7 veya ilgili gözlem görevleri):
Yardım sayısı ve kritik engel sayısı:
Tekrar test gereksinimi:
Private kanıt / rıza / uzman karar referansı:
Karar: kabul | düzeltme gerekli | kapsam dışı
```

Faz 6'nın insan kabul kutuları, yalnız ilgili koşular tamamlanıp private
kanıt referansları incelendikten sonra işaretlenir. Bu paket hazırlanmış
olması insan kabulünün tamamlandığı anlamına gelmez.
