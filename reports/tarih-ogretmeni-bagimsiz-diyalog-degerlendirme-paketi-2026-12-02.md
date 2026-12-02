# Tarih öğretmeni için bağımsız diyalog değerlendirme paketi

**Tarih:** 2 Aralık 2026  
**Durum:** Ayrı geliştirme aday paketi hazır; tarih uzmanı kaynak ve senaryo onayı ile kör insan puanlaması bekliyor. Bu paket yeni model eğitimi veya nihai kapalı test sonucu değildir.

## Amaç ve kapsam

Mevcut eğitim ve eski geliştirme seti tek turda kısa soru üretimini ölçüyordu. Bu paket, öğrencinin konuşma içindeki doğru, kısmen doğru ve yanlış akıl yürütmesine; zorlanmasına; kavram sorusuna; kaynak yokluğuna ve doğal kapanışına verilen yanıtı sınamak için hazırlandı. [Deneyim sözleşmesindeki](tarih-ogretmeni-deneyimi-ve-mevcut-sistem-tanisi-2026-12-02.md) davranışları gözlenebilir vakalara dönüştürür.

Private dosyalar `data/private/history-tutor-dialogue-eval-dev-v1/` altındadır:

| Dosya | İçerik ve erişim |
| --- | --- |
| `prompts.jsonl` | 12 vaka; altı soru kimliği, önceki konuşma ve son öğrenci mesajı. Modelin görebileceği alanlar. |
| `adjudication_key.jsonl` | Her vakanın beklenen öğretim hamlesi ve kritik hata türleri. Model istemine ve kör değerlendiriciye gösterilmez; uzman uzlaştırmasında kullanılır. |
| `blind_review_template.csv` | Anonim aday kodu ve değerlendirici kodu ile doldurulacak tur düzeyi puanlama sütunları. |
| `manifest.json` | Dosya özetleri, kaynak sürümü, eğitim/geliştirme dışlama kontrolleri ve sınırlamalar. |

Vaka dağılımı: açıklama ve kavram ayrımı (3), kısmen doğru düşünce (2), güçlü gerekçe (2), özgül hata düzeltme (2), zorlanmaya destek (1), açık kanıt yokluğu (1), doğal kapanış (1). Bir kısım vaka tek tur kontrolüdür; diğerleri önceki iki veya dört konuşma ile bağlam içerir. Bu dağılım ileride gerçek öğrenci konuşmalarından oluşacak daha büyük sete temel olur; tek başına ürün kabulü için örneklem gücü sağlamaz.

## Kaynak ve sızıntı sınırı

Vakalardaki altı soru, yerel pilot paketinin `licensed_local_pilot` kayıtlarından seçildi. Paket checksum'ı manifestte sabitlendi. Seçilen soru metinlerinin normalleştirilmiş tam eşleşmesi 71 eğitim ve 24 eski geliştirme grubunda **0**. Seçilen soruların bu eski sorularla en yüksek karakter benzerliği **0,343**; bu metrik yalnız yüzeysel bir taramadır. Tarihsel konu ve kaynak yakınlığını uzman ayrıca kontrol edecektir. Mevcut kapalı test dosyaları açılmadı veya kullanılmadı; yeni paketin onlarla anlamsal kesişimi doğrulanmış değildir. Bu yüzden yeni paket **geliştirme tanısı** içindir, kapalı kabul testi yerine geçmez.

Kaynak paketindeki `approved` alanı, yerel pilotun kendi işaretidir; tarih alan uzmanının bağımsız PDF incelemesi olarak yorumlanmaz. Altı soru ve kanıt kartı bir tarih uzmanı tarafından yeniden incelenmeden kaynak doğruluğu için Gold etiketi kullanılmaz. Kaynak metinleri ve lisanslı soru gövdeleri private dizinde kalır. Değerlendirme girdisi yalnız soru, ilgili kanıt alıntısı, kaynak kimliği/sayfası ve konuşma geçmişiyle oluşturulur; pakette bulunan `correct_label` ve `explanation` modele gönderilmez. `evidence_policy=none` vakasında hiçbir kanıt gönderilmez.

## Kör karşılaştırma protokolü

1. Tarih uzmanı altı soru/kanıt eşleşmesini PDF ile kontrol eder; her senaryonun beklenen hamlesini ve erken cevap sınırını onaylar veya düzeltir. Düzeltme yapılırsa paket yeni sürüm ve hash alır.
2. Aynı 12 istem; 4B taban, önceki 4B adaptör, 14B öğretmen ve uygulamanın gerçek çalışma yolu üzerinden, aynı kaynak görünürlüğüyle çalıştırılır. İstem şablonu, düşünme modu, üretim bütçesi, model sürümü ve kaynak hash'i kaydedilir. Uygulama yolu ile ham model yolu ayrı koşul olarak raporlanır.
3. Yanıtlar rastgele aday kodlarıyla karıştırılır. En az iki bağımsız tarih değerlendiricisi model adını, aday sırasını ve `adjudication_key.jsonl` içeriğini görmeden `blind_review_template.csv` sütunlarını doldurur.
4. Altı boyut ayrı **0 = başarısız, 1 = kısmen, 2 = yeterli** puanlanır: kaynak bağlılık, öğrencinin düşüncesini doğru teşhis, yapılabilir geri bildirim, duruma uygun destek, doğal Türkçe ve sesli okunabilirlik. Dört kritik hata ayrıca 0/1 kaydedilir: erken cevap ifşası, kaynak dışı tarihsel iddia, yanlış kaynak atfı ve gerekçesiz övgü. İki değerlendiricinin uyuşmazlığı örnek metin ve kaynakla uzlaştırılır.
5. Her ölçümün pay/paydasını, soru grubu kümelenmesini, tekil hata örneklerini ve adaylar arası eşleşmiş farkları verin. Bu 12 vaka üzerinde güven aralığı geniş olacaktır; istatistiksel anlamlılık veya genel öğretmen kalitesi sonucu iddia etmeyin. Öğrencinin gerçekten anlayıp anlamadığını sonraki öğrenci görev testinde ölçün.

Değerlendirme ilkeleri, [BEA 2025 pedagojik değerlendirme çalışmasının](https://aclanthology.org/2025.bea-1.77/) hata teşhisi ve yapılabilir dönüt ayrımını ve [EEF geri bildirim derlemesinin](https://educationendowmentfoundation.org.uk/education-evidence/teaching-learning-toolkit/Feedback) doğru yanıt için de özgül geri bildirim gereğini esas alır. Bu yayınların sonuçları tarih ve Türkçe sesli arayüz için doğrudan başarı kanıtı sayılmaz.

## Kabul durumu

Paketin 12 JSONL kaydı biçimsel olarak okunuyor; kimlikler tekil, tüm soru referansları kaynak paketinde mevcut ve model girdilerinde cevap anahtarı alanı yok. Dosyaların SHA-256 özetleri manifestte kayıtlı. **Uzman onayı, kör puanlama ve öğrenci anlayışı ölçümü henüz yapılmadı.** Bu üç sonuç elde edilmeden paket “Gold”, yeni 14B öğretmen “kaliteli”, 4B öğrenci de “kabul edilmiş” olarak etiketlenmez.
