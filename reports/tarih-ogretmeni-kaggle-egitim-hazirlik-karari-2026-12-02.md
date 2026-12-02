# Tarih öğretmeni modeli: Kaggle eğitim hazırlığı kararı

**Tarih:** 2 Aralık 2026  
**Karar:** Eğitim için Kaggle GPU kullanılacak. Mevcut diyalog v2 girdisiyle 14B hedef üretimi ve 4B eğitimi henüz başlatılmayacak; önce eğitim hedefi ve veri kalitesi düzeltilecek. Yerel makine veri denetimi ve hafif değerlendirme içindir.

## Doğrulanan durum

- Kaggle CLI, hesaptaki özel notebook ve veri kümelerini listeleyebiliyor. Önceki üçlü 4B taban / 4B adaptör / 14B öğretmen koşusu Kaggle T4 üzerinde tamamlanmış; bu koşu yalnız eski, tek turlu geliştirme örneklerini ölçüyor.
- Yeni v2 istek paketinin manifesti `data/private/kaggle-dataset-staging/history-tutor-dialogue-v2-requests/manifest.json`; SHA-256: `ee3da83484c7c3fef819d0efb403ff99de723bd3651d9cf6ff795c8eddc85d7e`. Eğitimde 71 soru grubundan 2.556, geliştirmede 24 gruptan 864 istek var. Bunlar **yanıtlı eğitim örneği değil**, 14B öğretmene sorulmak üzere hazırlanmış isteklerdir. `teacher_targets_generated=false` ve `runtime_enabled=false`.
- Her iki bölmede yalnız **altı farklı öğrenci konuşma kuyruğu** var. Eğitimde her biri 426, geliştirmede her biri 144 kez tekrar ediyor. Öğrenci belirli bir tarih kavramını, küçük bir yanılgısını veya iki gerçek şıkkı kendi sözleriyle açıklamıyor. Bu yüzden 3.420 sayısı konuşma çeşitliliğini temsil etmiyor.
- Hazır 14B hedef üreticisi tüm isteklerde en fazla üç kısa cümle ve erken çözümü her durumda yasaklayan aynı öğretim biçimini kullanıyor. Hazır 4B eğiticisi hedeflerin kaynak doğruluğunu, öğrencinin hatasını teşhis etmesini veya doğal Türkçesini denetlemiyor; yalnız biçimsel alanları, uzunluğu ve bazı cevap kalıplarını kontrol ediyor. Bu kapılar, mevcut kalite sorununu çözmek için yetersiz.
- Onaylanmış 30 diyalog vakası `data/private/history-tutor-dialogue-eval-dev-v2/` altında **yalnız değerlendirme** amaçlıdır (`training_allowed=false`). Dört vaka sadece tanısal; karşılaştırma paydası 26 vakadır. Bu vakalar eğitim girdisine veya öğretmen hedefi üretimine katılmayacak.

## Kaggle eğitimi için kapılar

1. **Hedef davranış:** Kavramı sade açıklama, özgül yanılgıyı düzeltme, kısmen doğru gerekçeyi tanıma, öğrencinin zorlanmasına uygun destek, iki şık arasında kanıtla ayrım, doğru çözüm sonrası açıklama ve doğal kapanış için ayrı örnekler hazırlanır. Her turda zorunlu soru ve bütün durumlarda zorunlu cevap gizleme kaldırılır; cevap gösterme aşaması açıkça işaretlenir.
2. **Veri:** Gerçek soru kökü, şıklar, doğrulanmış kaynak alıntısı ve önceki konuşma ile öğrenciye özgü doğal ifadeler kullanılır. Kaynak/şık kusurları olan gruplar düzeltilmeden eğitimde kullanılmaz. Aynı öğrenci cümlesinin yüzlerce kez kopyalanması önlenir. Yeni veri, değerlendirme paketindeki 14 soru grubundan ayrı tutulur.
3. **Öğretmen hedefleri:** Kaggle GPU üzerinde 14B ile küçük bir pilot hedef kümesi üretilir. Tarih doğruluğu, kaynak atfı, pedagojik hamle, doğal Türkçe, uygun övgü ve erken cevap sınırı insanlar tarafından örnek bazında incelenir. Zayıf veya kalıp yanıtlar hedef olarak kabul edilmez. 14B adaptörünün önceki üslup kusurları sürüyorsa, onu otomatik etiketleyici olarak kullanmak yerine hedefler yeniden yazılır veya daha iyi aday karşılaştırılır.
4. **Karşılaştırma:** Değerlendirme v2'nin 26 karşılaştırma vakasında 4B taban, mevcut 4B adaptör ve 14B öğretmen aynı kanıtla çalıştırılır. Yanıtlar anonimleştirilip en az iki bağımsız değerlendirici tarafından puanlanır. Dört tanısal vaka ayrı raporlanır. Bu veri model seçmek ve hata türlerini belirlemek içindir; eğitime sızdırılmaz.
5. **4B aday eğitimi:** Yalnız kabul edilmiş hedeflerden, sabit model/adaptör sürümü ve kayıtlı veri karmalarıyla Kaggle'da QLoRA çalıştırılır. Öğrenme oranı, örnek ağırlıkları ve durdurma kararı küçük pilot ile seçilir; büyük koşu varsayılan iki epoch diye otomatik başlamaz. Eğitim kaybı öğretmenlik kalitesinin yerine geçmez.
6. **Kabul:** Eğitilmiş aday aynı kör diyalog rubriğiyle ve ayrı kapalı setle sınanır; kaynak dışı iddia, yanlış atıf ve erken cevap ifşası vaka örnekleriyle incelenir. Ardından gerçek öğrencilerin kısa öğrenme görevleriyle anlamaya etkisi ölçülür. Bunlar tamamlanmadan uygulamadaki mevcut güvenli çalışma yolu değiştirilmez.

## Bugünkü sonuç

Kaggle erişimi doğrulandı; **yeni eğitim koşusu yapılmadı ve yeni model üretilmedi**. Mevcut v2 isteğini olduğu gibi Kaggle'a yükleyip 4B eğitmek bilimsel olarak savunulabilir bir sonraki adım değil. Öncelikli somut iş, değerlendirme v2 ile mevcut adayların yanıtlarını toplamak ve insan incelemesi için körleştirmek; bununla birlikte özgül öğrenci durumlarından küçük, kaynak denetimli eğitim pilotu hazırlamaktır. İnsan puanları gelene kadar kalite üstünlüğü veya başarı iddiası kurulmaz.

**İlgili kayıtlar:** `reports/tarih-ogretmeni-diyalog-degerlendirme-v2-inceleme-2026-12-02.md`, `reports/tarih-ogretmeni-deneyimi-ve-mevcut-sistem-tanisi-2026-12-02.md`, `reports/llm-damitma-uc-model-karsilastirma-2026-11-27.md`.
