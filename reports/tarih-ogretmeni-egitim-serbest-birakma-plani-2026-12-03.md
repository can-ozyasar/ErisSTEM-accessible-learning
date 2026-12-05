# Tarih öğretmeni modeli: eğitim serbest bırakma planı

**Durum: 3 Aralık 2026 — eğitim kapalı.** Bu belge, Kaggle eğitiminin hangi somut kanıtlarla başlatılacağını tanımlar.

## Mevcut doğrulanmış durum

| Alan | Kanıt | Karar |
| --- | --- | --- |
| Öğretmen dili | 12 çok turlu kalibrasyon taslağı; kalıp onay açılışları yasak | İnsan incelemesi bekliyor |
| Deneme akışı | Bitmiş denemede kaynak açma, yeniden deneme ve çözüm görme ayrıldı | Uygulama kodunda hazır |
| Soru kökü | 120 aday soru; öğrenciye görünür kökte kaynak/metin atfı yok | Biçim dengesi yetersiz |
| Eğitim satırı | Onaylı altın tohum dışında üretim yok | Eğitim için kapalı |

## Bugünkü kalite kapısı

120 soru grubu aşağıdaki alt sınırları sağlamadan diyalog yazımına geçmez:

| Soru biçimi | Alt sınır | Amaç |
| --- | ---: | --- |
| Uzun kök | 30 | Öğrencinin ayrıntı ayıklamasını çalışmak |
| Öncüllü | 25 | Birden çok yargıyı karşılaştırmak |
| Neden-sonuç / yorum | 20 | Tarihsel bağlantı kurmak |
| Kısa bilgi-kavram | En çok 45 | Salt bilgi yoklamasının baskınlaşmasını önlemek |

Bu kota, yalnız kök uzunluğuna bakılarak etiketlenmez. Her yeni soru için kaynak dayanağı, öğrenciye görünür metin ve doğru seçeneğin değişmediği tarih alanı incelemesi kayda geçer.

## Diyalog üretim kuralı

Her onaylı soru grubu altı ayrı öğrenci durumu taşır: kavramı bilmemek, benzer kavramı karıştırmak, kısmen doğru bağlantı kurmak, iki şık arasında kalmak, yanlış gerekçeyle seçim yapmak ve deneme sonu çözümü istemek.

Bu altı durum, tek tip cevapla doldurulmaz. Her grupta en az bir kayıt `guided_retry` olur: çözüm gizlidir ve öğretmen tek sonraki düşünme adımını verir. Öğrenci çözümü açtıktan sonraki ayrı kayıt `direct_explanation` olur: doğru bağlantı doğal biçimde açıklanır. Böylece model hem sınav anındaki sınırı hem de deneme sonrasındaki öğretmenliği öğrenir.

## Kaggle'a girecek paket

1. 120 soru grubu soru biçimi ve tarih alanı bakımından onaylanır.
2. 720 diyalog kaydı üslup, kanıt, cevap görünürlüğü ve öğrenci gerçekçiliği bakımından ayrı ayrı onaylanır.
3. Soru grupları sızmayacak biçimde 84/18/18 train/dev/kapalı test olarak ayrılır.
4. Kapalı testte kaynak doğruluğu, cevap ifşası, doğal dil ve öğretmen davranışı birlikte raporlanır.
5. Ancak bu dört dosya imzalı olduğunda Kaggle eğitim not defteri veri paketini kabul eder.

Bu kapı, kötü öğretmen üslubunu çok sayıda otomatik kayıtla büyütmeyi engeller. 4B modelin eğitimi bu belgenin yerine geçmez; model seçimi ve hiperparametreler ancak kapı geçildikten sonra anlamlı biçimde karşılaştırılabilir.
