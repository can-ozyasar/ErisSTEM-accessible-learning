# Aktif 81 soru için contextual dense retrieval ablation protokolü

**Durum:** private Kaggle T4 koşumu için hazır; sonuç bekleniyor.  
**Amaç:** Yapısal bağlamın Qwen dense retrieval'a katkısını, ham temsil ve
BM25 ile aktif pilotun aynı 81 sorusunda adil biçimde karşılaştırmak.

## Sabit deney sözleşmesi

| Alan | Sabit değer |
| --- | --- |
| Soru kümesi | Aktif, kaynak/bbox bağlı 81 AYT Tarih sorusu |
| Sorgu | Soru kökü + beş şık; cevap anahtarı ve açıklama yok |
| Corpus | Dört kaynaklı `multi-history-rag-v3`, context chunk görünümü |
| Belge sayısı | 2.990; tam aynı kaynak/sayfa/bbox/metin olan tek kopya çıkarıldı |
| Retrieval bütçesi | Her yöntem top-24 aday döndürür; aynı top-3 ile skorlanır |
| Gold | Yalnız yerelde tutulan `primary` kaynak/sayfa/en az `%80` bbox örtüşmesi |
| Dense model | `Qwen/Qwen3-Embedding-4B@5cf2132abc99cad020ac570b19d031efec650f2b` |
| Dense sorgu | Sabit İngilizce retrieval instruction |
| Donanım | Aynı private Kaggle T4 oturumunda dört kol |
| Runtime | Kapalı |

Tekilleştirme yalnız birebir aynı `source_checksum + page + bbox + text`
kaydı içindir. Başlık ve metni benzer olan farklı kaynak/parçalar korunur.

## Dört karşılaştırma kolu

| Yöntem | Belge temsili |
| --- | --- |
| `bm25_raw` | Ham kaynak alıntısı |
| `bm25_structural` | Bölüm + alt başlık + ham alıntı |
| `qwen_dense_raw` | Ham kaynak alıntısı |
| `qwen_dense_structural` | Bölüm + alt başlık + ham alıntı |

RRF, reranker, soru yeniden yazımı veya ek metadata bu koşumda yoktur. Böylece
tek değişken temsil ve ranker olur; sonuç sonradan seçilmiş eşik veya
bileşimden etkilenmez.

## Köken ve güvenlik

Private girdi:

`data/private/active-ayt-contextual-dense-ablation-v1/input.json`

Girdi; corpus checksum `6a286b9387faefad5a3f87afe536c4cf1247589e683ee218787113d8710a4440`,
aktif paket canonical SHA-256
`1473534fc7b14277435a81c0c86c5367a0bb66d6cb24bb95f160c8076eb00a82` ve
belge manifest SHA-256
`0effbbe3d4457fedba009cd516b3d38e0818ea510b325fb5cef6720480cbdb81` ile
bağlıdır.

GPU’ya soru+şık retrieval sorgusu ve kaynak parça arama temsili gider. Cevap,
çözüm, `primary` etiketi, bbox, PDF yolu ve ham PDF yerelde kalır. GPU çıktısı
yalnız aday kimlikleri, gecikme, paket sürümleri ve donanım bilgisidir.

Yerel evaluator; yanlış input/corpus checksum'ını, belge manifestini, sorgu
kimliğini, aday kimliğini, top-24 uzunluğunu veya cevap erişimi beyanını
reddeder.

## Çalıştırma

Kaggle CLI kimliği yapılandırıldıktan sonra bu komutlar uzak private kaynağı
değiştirir ve koşumu başlatır:

```bash
PYTHONPATH=apps/api apps/api/.venv/bin/python experiments/kaggle/kaggle_ops.py upload-dataset \
  --source-dir data/private/active-ayt-contextual-dense-ablation-v1 \
  --handle muhammedcanozyasar/eristem-active-ayt-contextual-dense-ablation-v1 \
  --version-notes "Private answer-free active 81 contextual dense ablation input v1" --apply

PYTHONPATH=apps/api apps/api/.venv/bin/python experiments/kaggle/kaggle_ops.py push-notebook \
  --package-dir data/private/kaggle-notebooks/muhammedcanozyasar/eristem-active-ayt-contextual-dense-ablation-v3 \
  --kernel muhammedcanozyasar/eristem-active-ayt-contextual-dense-ablation-v3 \
  --dataset muhammedcanozyasar/eristem-active-ayt-contextual-dense-ablation-v1 --apply
```

Notebook tamamlandığında yalnız şu dosya private alana indirilir:

```bash
kaggle kernels output muhammedcanozyasar/eristem-active-ayt-contextual-dense-ablation-v3 \
  --path data/private/kaggle-notebook-outputs/eristem-active-ayt-contextual-dense-ablation-v3 \
  --file-pattern active-ayt-contextual-dense-ablation-rankings-v1.json --force --quiet
```

Yerel skorlamanın tek geçerli komutu:

```bash
PYTHONPATH=apps/api apps/api/.venv/bin/python -m app.pipeline.evaluate_active_ayt_contextual_dense_ablation \
  --discovery data/private/active-ayt-contextual-dense-ablation-v1/input.json \
  --rankings data/private/kaggle-notebook-outputs/eristem-active-ayt-contextual-dense-ablation-v3/active-ayt-contextual-dense-ablation-rankings-v1.json \
  --pack data/private/ayt-history-exam/ogm-ai-reviewed-local-pilot-v2.json \
  --corpus data/private/ayt-history-exam/multi-history-rag-v3.json \
  --output data/private/yks-ayt-source-v1/rag-evaluations-2026-11-28/active-81-contextual-dense-ablation-v1.json
```

## Karar kuralı

Bu tek koşum model veya instruction seçmek için tuning verisi değildir. Sonuçta
R@1, R@3, MRR@3, mappable soru sayısı, p50/p95 ve eşleşmeyen top-3 farkları
birlikte raporlanır. `qwen_dense_structural` ancak yapısal BM25'e göre kaynak
konumlandırmasını iyileştirir ve gecikme bedeli açıkça kabul edilebilirse sonraki
kapalı değerlendirme için aday olur. Bu koşum tek başına runtime açmaz.

Qwen model kartı, dense sorgular için task instruction kullanılmasını ve çok
dilli kullanımda İngilizce instruction tercih edilmesini önerir. Bu nedenle
instruction iki dense kolda da sabittir; sonuçtan sonra değiştirilmez.
[Qwen model kartı](https://huggingface.co/Qwen/Qwen3-Embedding-4B)
