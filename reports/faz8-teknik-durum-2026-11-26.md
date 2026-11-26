# Faz 8 teknik durum kaydı

Tarih: 26 Kasım 2026  
Kapsam: tek bilgisayarda kontrollü yerel pilot

## Doğrulanan teknik davranışlar

- Localhost üzerinden öğrenci soru kitabı kataloğu HTTP 200 döndü ve 15
  kaynak-denetimli soru döndürdü. Bu sayı kaynak hakkı veya insan kabulü
  anlamına gelmez.
- F8.2 teknik kapısı eklendikten sonra aynı katalog HTTP 200 ve görünür soru
  sayısı 0 döndü: eski kaynak onaylarında ayrı kullanım hakkı kaydı yoktu.
  Soru, kaynak checksum'ına bağlı kullanım hakkı kaydı olmadan öğrenciye
  açılmaz.
- Öğretmen inceleme ekranında bu kayıt için hak sahibi/yetkili kurum,
  yetki referansı, not ve gerçek inceleme beyanı alanları eklendi.
- Kaynak sürümüne bağlı tarih alan uzmanı kabul kaydı da eklendi. Kapsam,
  MEB kanıt sınırları ve koçluk sınırları birlikte doğrulanmadan bu kapı
  açılmaz.
- Canlı denetimde uzman kabulü `false/not_recorded` ve öğrenciye yayımlanan
  soru sayısı 0 bulundu; sistem bu eksik kabulde kapalı kaldı.
- Soru kitabı; soru seçimi, önceki/sonraki gezinme, görünür metin, bölüm bazlı
  yerel ses, ses durdurma, klavye/sesli komut ve kaynaklı asistan akışını
  içerir.
- Ham koçluk mesajı kalıcı kayda yazılmaz. Faz 8 kapsamında eklenen
  **Konuşmayı sil** işlemi, yalnız ilgili geçici koçluk durumunu kaldırır.
- Güncel Docker imajlarıyla canlı localhost doğrulamasında katalog 200,
  koçluk oturumu oluşturma 200 ve aynı oturumun silinmesi 204 döndü. Test
  oturumu doğrulamadan hemen sonra silindi.
- Yerel fine-tune LLM uç noktası yapılandırılmamıştır. Uygulama bu durumda
  cevap anahtarından yalıtılmış deterministik koçluğa geri döner.
- Çalışma zamanı koçluk özeti 15 kaynak-denetimli soru, 0 onaylı eğitim örneği
  ve `120 tam onaylı soru grubu gerekli` kapısını bildirdi. İlk envanterde gözden
  kaçan Kaggle Qwen3-14B LoRA adaptörleri ve kabul raporları private depoda
  mevcuttur. Son kabul raporu kapalı yerel değerlendirme bekler; artefakt manifesti
  `runtime_enabled: false` işaretlidir. Bu nedenle çalışma zamanı yapılandırmasında
  doğrulanmış model paketi yoktur ve GPU/LLM profili etkin değildir.
- Nisan Kumru fine-tune sesi için kullanım hakkı ve dinleyici kabulü
  doğrulanmadığından etkin değildir; mevcut yerel pilotta Piper kullanılır.
  V5 ses yolu, manifestte çalışma zamanı etkinliği ve dinleyici incelemesinin
  tamamlanmasını birlikte zorunlu kılar.
- `LOCAL_TUTOR_LLM_SERVE` artık tek başına model çağrısı başlatamaz. API,
  private kabul manifestinde adayın SHA-256 değeri, insan etiketli tamamlanmış
  kapalı değerlendirmede üç kritik hata oranının sıfır olması ve alan uzmanı
  kabulü birlikte doğrulanmadıkça deterministik koçluğu korur.
- Kaggle'dan alınmış eşli davranış geliştirme değerlendirmeleri de denetlendi:
  temel model ve adaptör kayıtları `external_ai_screen` kökenli geliştirme
  değerlendirmesidir; ikisi de `not_accepted` durumundadır. Bulunan tek
  `is_human_teacher_approval: true` kaydı ise adında da belirtildiği gibi bir
  onay şablonudur. Bu kayıtlar çalışma zamanı kabulü yerine geçirilmemiştir.

## Test kanıtı

- `apps/api`: soru kitabı, koçluk, QLoRA hazırlık, AYT koçluk, kullanım hakkı
  kapısı ve silme davranışı testleri: **55 geçti**, 1 bilinen Starlette/httpx kullanımdan kaldırma
  uyarısı.
- `apps/web`: Node 22.23.4 ile lint başarılı; soru erişilebilirliği ve sesli
  gezinme Playwright koşusu: **5 geçti**.
- `git diff --check`: başarılı.
- Son çalışma zamanı kapısı doğrulaması: koçluk/LLM ve QLoRA değerlendirme
  koşusunda **26**, ses kabul kapısı koşusunda **12** test geçti. Ruff, Compose
  yapılandırması, API imajı yeniden oluşturma ve localhost OpenAPI sağlık
  kontrolü başarılı.

## Açık kabul kapıları

Bu kayıt F8.2–F8.5, F8.7–F8.9 için insan/hak kabulü yerine geçmez. F8.2 için
teknik engel çalışır, ancak gerçek soru ve MEB kanıtı kullanım kaydı ile alan
uzmanı onayı yoktur. Fine-tune LLM kapalı testi,
Nisan Kumru kullanım/lisans ve dinleyici kabulü, NVDA/TalkBack ve rızalı
katılımcı görevleri tamamlanmadan bu bileşenler öğrenci yoluna alınmayacaktır.
