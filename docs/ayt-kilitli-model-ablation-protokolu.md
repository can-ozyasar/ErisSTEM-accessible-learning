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
- Durum: sonuç indirilip yerel kapıdan geçirilene kadar **karar bekliyor**.

Sonuç geldiğinde bu belgeye yalnız doğrulanmış gecikme değerleri, kör kanıt
incelemesinin ortak-havuz metrikleri ve gerekçeli seçim kararı eklenecektir.
