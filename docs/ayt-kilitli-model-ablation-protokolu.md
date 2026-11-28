# AYT Tarih kilitli retrieval model karşılaştırma protokolü

Bu protokol, aktif 81 soruluk yerel pilot paketinden ayrı tutulan 24 özgün
araştırma sorusunda BM25, Qwen3 Embedding 4B ve BGE-M3'ü karşılaştırır. Amaç
bir runtime seçimi yapmak değil, sonraki kanıt incelemesi için eşit koşullu
aday sıralamaları üretmektir.

## Sabit veri sözleşmesi

- Aday paket: `original-question-candidate-pack-v2.json`
- Dondurulmuş split: `candidate-split-v1.json`, yalnız `retrieval_test`teki
  24 soru
- Atom corpus checksum: `6a286b9387faefad5a3f87afe536c4cf1247589e683ee218787113d8710a4440`
- Answer-free input SHA-256:
  `a223342160aae196aa7b244468e92f0f29ae5f867df9b8903281c7b62f9f5c14`
- Sorgular, soru kökü ve beş şıktan oluşur; cevap anahtarı, çözüm, PDF ve
  relevance etiketi koşu girdisinde yer almaz.

Kaynak-bölüm grupları splitler arasında bölünmediği için test soruları
development ve system-acceptance sorularından ayrıdır. Bu düzen, anlamsal
yakın kopya bulunmadığını kanıtlamaz; önceki rapordaki lexical inceleme sınırı
aynen geçerlidir.

## Karşılaştırma koşulları

| Yöntem | Temsil | Sabit sürüm |
| --- | --- | --- |
| BM25 | Atomun ham alıntısı | `rank_bm25` Okapi |
| Qwen3 Embedding 4B | Ham alıntı + Türkçe tarih retrieval instruction | `5cf2132abc99cad020ac570b19d031efec650f2b` |
| BGE-M3 | Ham alıntı | `5617a9f61b028005a4858fdac845db406aefb181` |

Her yoğun model ayrı yüklenir ve serbest bırakılır. Corpus embedding süresi
sorgu gecikmesinden ayrıdır. Beş ısınma sorgusundan sonra her soru üç kez
ölçülür; rapor p50 ve p95'i bu 72 ölçümden hesaplar. Tüm sıralamalar exact
cosine ile elde edilir ve top-24 atom kimliğiyle sınırlıdır.

## Kabul kapıları

1. Yerel doğrulayıcı input checksum, 24 sorgu, 3.011 atom, top-24 tamlığı,
   cevap-yok bayrakları ve üç tekrarın tümünü doğrular.
2. Her modelin top-3 kartı, sıralama-kör PDF kırpımı incelemesine ayrı ayrı
   aktarılır. Yeni BGE kartları önceki Qwen etiket havuzuyla doğrudan
   puanlanmaz.
3. Birleşik havuzdaki çelişkiler çözülmeden Recall@k, MRR veya nDCG ile model
   seçimi yapılmaz.
4. Bu ölçümden çıkan bir model, tek başına öğrenci runtime'ını açamaz. Aktif
   81 soruda sürümlenmiş kanıt demeti ve kanıt yetersizliğinde çekimserlik
   korunur.

## Koşu kaydı

- Kaggle private kernel:
  `muhammedcanozyasar/eristem-locked-ayt-retrieval-model-ablation-v1`
- T4 ile başlatıldı: 28 Kasım 2026
- Kaggle durumu: `COMPLETE`
- Ranking çıktısı SHA-256:
  `137b398a4fe4d6e873fd5927fcbe702a46c534a8cf422d049375492388129010`
- Yerel doğrulama çıktısı SHA-256:
  `14c2303238e50499350f93474e4c2bcd0dd56bd059c4bd150d139c2939741a10`

Yerel provenance kapısı 24 sorgu, 3.011 atom, dondurulmuş input checksum'ı,
sabit model revision'ları ve her yöntem için 72 gecikme örneğini doğruladı.

| Yöntem | p50 (ms) | p95 (ms) | Örnek |
| --- | ---: | ---: | ---: |
| BM25 | 25,301 | 38,503 | 72 |
| BGE-M3 | 35,031 | 36,456 | 72 |
| Qwen3 Embedding 4B | 150,269 | 184,002 | 72 |

BGE-M3, bu T4 ve bu corpus üzerinde BM25'e yakın p95 ile Qwen-4B'den belirgin
biçimde hızlıdır. Bu **kalite kararı değildir**: üç yöntem arasında top-3
örtüşmesi tam değildir (soru başına ortalama BGE–Qwen 1,708 kart). Bu nedenle
her yöntem için 24 soru × 3 kartlık ayrı sıralama-kör PDF inceleme kuyruğu
oluşturuldu. Ortak etiket havuzu tamamlanmadan varsayılan retriever veya router
seçilmeyecektir.

Kör kanıt incelemesi tamamlandığında bu belgeye ortak-havuz metrikleri ve
gerekçeli seçim kararı eklenecektir.

## Karar: yerel pilot ve sonraki dinamik arama

**Yerel pilotta aktif 81 soru için retrieval açılmayacak.** Soru başına
sürümlenmiş kanıt demeti, kaynak gösterimi ve kanıt yetersizliğinde
çekimserlik mevcut ürün davranışı olarak korunur. Bu karar, ölçümün henüz
öğrenci çalışma yolundaki açık uçlu aramayı temsil etmemesinden kaynaklanır.

Özgün 24 soruda ikinci bir kaynak-localization kontrolü yapıldı. Soru
üretilirken kaydedilen `source_checksum:atom_id` hedefi BM25, BGE-M3 ve
Qwen-4B ile sırasıyla top-1/top-3'te **24/24** bulundu. Bu cevap anahtarıyla
değil, sorunun oluşturulma kaynağıyla yapılan bir kontrolüdür. Soruların
doğrudan bu atomlardan yazılmış olması nedeniyle sonuç relevance kalitesinde
üç modeli ayırmaz; yalnız hiçbir modelin bu dondurulmuş contract'ta kaynak
bağını kaybetmediğini gösterir.

Bu nedenle, ileride yalnız yeni ve kanıtı önceden paketlenmemiş kitap soruları
için açılacak dinamik yolun **birinci aşama retriever adayı BGE-M3** olarak
belirlendi:

1. BGE-M3 ham alıntı corpus'unda top-24 aday üretir.
2. Kanıt seçimi yalnız kaynak alıntısı, sayfa ve bbox ile birlikte çalışır;
   yeterli kanıt yoksa yanıt üretmek yerine çekimser kalır.
3. Qwen-4B varsayılan çağrı değildir. BGE adayları yetersizse veya ileride
   kör relevance ölçümü Qwen'in anlamlı kalite artışı gösterirse kontrollü
   escalation/reference modeli olarak değerlendirilir.

Bu seçim, BGE-M3'ün aynı source-atom localization sonucunda Qwen-4B'den
yaklaşık beş kat düşük p95 gecikme vermesine dayanır. Yeni dinamik endpoint
veya otomatik model router bu belgeyle etkinleşmez; bunlar açık uçlu soru
kümesi ve ortak kör relevance metrikleriyle ayrıca kabul edilmelidir.
