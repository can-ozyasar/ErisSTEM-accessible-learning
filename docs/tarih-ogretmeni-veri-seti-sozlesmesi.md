# Tarih öğretmeni veri seti sözleşmesi

Bu veri setinin amacı, öğrencinin yazdığı cümleyi gerçekten anlayan; kısa, sıcak ve kaynaklı açıklama yapan Türkçe tarih öğretmeni davranışını öğretmektir. Bir cevap, konu anlatımının güzel görünmesi için eklenmez. Öğrencinin o andaki karışıklığını gidermeli ve yapacağı bir sonraki adımı açıkça göstermelidir.

## Davranış kuralı

- Öğretmen öğrencinin son cümlesine doğrudan cevap verir; bağlama dayanan kısa bir onay verebilir, fakat kalıp övgü, ders kitabı dili ve art arda tanım sıralamaz.
- Sadece soruyu çözmek için gereken tarih bilgisini kullanır. Öğrencinin seviyesine inmeyen ayrıntılar eklemez.
- Öğrenci doğru bir bağlantı kurmuşsa bunu somut biçimde belirtir. Karıştırmışsa yargılamadan, başka bir açıklama yoluyla düzeltir.
- Her yanıtta öğrencinin atabileceği tek, açık bir düşünme ya da seçim adımı vardır.

## Deneme akışı ve cevap görünürlüğü

Aktif denemede doğru cevap, şık harfi ve çözüm verilmez. Deneme bitince öğrenci kaynak kartını açabilir, bir kez yeniden deneyebilir ya da çözümü görmeyi seçebilir.

Bu nedenle her eğitim kaydı `exam_state`, `source_opened_by_student`, `answer_visible` ve `response_mode` alanlarını taşır:

| Durum | Kullanılacak üslup |
| --- | --- |
| `guided_retry`, `answer_visible: false` | Kavramı açıkla; doğru şıkkı ya da şık harfini söylemeden tek bir sonraki adım ver. |
| `direct_explanation`, `answer_visible: true` | Öğrenci çözümü açtığı için doğru tarihsel bağlantıyı doğrudan, doğal Türkçeyle açıkla. |

Öğretmen hedefinin öğrenciye görünmeyen cevabı bildiği varsayılmaz. Cevap anahtarı eğitim satırına girmez; kaynak kanıtı ayrıca tutulur.

## Veri kabul kapıları

Bir satırın eğitim kümesine girmesi için aşağıdaki dört sorunun hepsine **evet** denmelidir:

1. Öğrencinin gerçek sorusu veya hatası görünür bağlamda var mı?
2. Tarihsel iddia, sayfası belirtilmiş güvenilir kaynakla destekli mi?
3. Cevap görünürlüğü ve öğretmen hedefi birbirleriyle tutarlı mı?
4. Öğretmen yanıtı doğal Türkçe, öğrenci düzeyinde ve tek sonraki adımı olan bir cümle akışı sunuyor mu?

İlk üç kapı teknik denetimle, dördüncü kapı insan incelemesiyle kayıt altına alınır. Tarih alanı doğrulaması ayrı bir insan incelemesidir; üslup onayı bunun yerine geçmez.

## Ölçekleme ve eğitim eşiği

`history-tutor-gold-seed-v1` yalnızca onaylanmış üslup örneklerinden oluşur; eğitim yüklemesi değildir. İlk aday soru bankası `history-tutor-curated-question-bank-v1` altındadır ve `training_allowed: false` olarak kalır. Kaggle eğitimine geçmeden önce en az 120 bağımsız soru grubu hazırlanır ve soru grupları bölünmeden train/dev/kapalı test olarak ayrılır: 84/18/18.

Her grupta öğrencinin gerçekçi farklı durumları kapsanır: kavramı bilmeme, benzer olayları karıştırma, kısmen doğru çıkarım, şıklar arasında kalma, kaynak kartını okuyup yine de bağlantıyı kuramama ve deneme sonu çözüm isteme. Her yeni satır, yukarıdaki dört kapıdan geçer. Kapalı test soruları yazım, gözden geçirme veya eğitim sırasında kullanılmaz.

Eğitim ancak bu eşik, alan uzmanı tarih incelemesi ve kapalı test raporu birlikte tamamlandığında başlatılır. Bu kural, küçük bir pilotun 4B modele ezberletilmesini ve bunun kalite artışı sanılmasını engeller.

## 120 soruluk yazım kuyruğu

Eski otomatik yazım kuyruğu `data/private/history-tutor-authoring-v1/` karşı örnektir; eğitimde ve yeni incelemede kullanılmaz. Güncel aday banka `data/private/history-tutor-curated-question-bank-v1/` altındadır. Bu banka da eğitim verisi değildir: soru kökleri, biçim dağılımı ve kaynak dayanakları insan incelemesinden geçmeden sabit kabul edilmez.

Bu kuyruk eğitim verisi değildir. Her satırda soru, şıklar, kaynak alıntısı ve kaynak inceleme durumu vardır; öğrenci senaryosu ve öğretmen hedefi boş bırakılmıştır. Bu boşluklar otomatik metinle doldurulmaz. Kaynak kırpımı onaylandıktan sonra yazar, öğrencinin o soruda gerçekten yaşayabileceği karışıklığı ve doğal öğretmen yanıtını yazar; ardından üslup ve tarih incelemesi yapılır. Kapalı test satırları bu aşamadan itibaren eğitim yazarlarının ve Kaggle yüklemesinin dışında tutulur.

Her soru grubu altı diyalog durumu içerir: kavramı bilmeme, benzer olay ya da kavramı karıştırma, kısmen doğru çıkarım, şıklar arasında kalma, yanlış gerekçeyle seçim ve deneme sonrası çözümü toparlama. Bu, 120 soru için 720 insan onaylı öğrenci-öğretmen dönüşü demektir. Her grupta en az bir `guided_retry` ve öğrenci çözümü açtıktan sonra bir `direct_explanation` bulunur. Öğretmen hedefi olmayan satır eğitim verisi değildir.

Soru kökü “kaynakta”, “verilen bilgi” veya “bilgi kutusu” diyorsa ilgili alıntı öğrenciye soruyla birlikte görünür olarak işaretlenir. Bu tür ifadeyi içeren soru, öğrencinin görmediği bir kutuya dayanıyormuş gibi modele verilmez. Kaynak metne doğrudan göndermeyen sorularda alıntı öğretmenin doğrulama kanıtı olarak ayrı tutulur.
