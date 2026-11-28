# Tarih RAG yapısal bağlamlı BM25 ablation'ı

**Tarih:** 28 Kasım 2026  
**Durum:** çevrim dışı retrieval tanısı; çalışma zamanını etkinleştirmez.

## Soru

Kitaptaki bir paragraf, bağlı olduğu bölüm veya alt başlıktaki kişi, olay ya da
dönem bilgisini tekrar etmeyebilir. Bu yapısal bağlamı LLM ile yeni açıklama
üretmeden, yalnız PDF'den çıkarılmış başlık alanlarını arama metnine eklemek
gerçek sorularda fayda sağlıyor mu?

## Yöntem

Aynı 81 gerçek kaynak-kartı bağlı soru, aynı dört kitaplı corpus ve aynı
top-3 bütçe kullanıldı. Sorgu biçimi iki kolda da `soru + beş şık`tır; cevap
anahtarı, açıklama veya öğrenci verisi sorguya katılmadı.

Karşılaştırılan temsil:

```text
ham:       alıntı metni
yapısal:   "Bölüm: <section_title>\nAlt başlık: <heading>\nMetin: <alıntı>"
```

Yapısal ön ek yalnız kaynak corpus'unda zaten bulunan bölüm/alt başlık
alanlarından oluşur. Bu dize öğrenciye gösterilen alıntıyı değiştirmez ve
tarihsel kanıt ya da LLM üretimi sayılmaz.

Etiket, mevcut paketteki `primary` kanıtın aynı kaynak/sayfa ve en az `%80`
bbox örtüşmesidir. Bu nedenle sonuçlar kaynak konumlandırma vekil metriğidir;
insan relevance ya da tarihsel doğruluk ölçümü değildir.

## Sonuç

| İndeks | Temsil | R@1 | R@3 | MRR@3 | p50 / p95 |
| --- | --- | ---: | ---: | ---: | ---: |
| Bağlam parçası | Ham | 0,3951 | 0,6667 | 0,5103 | 6,57 / 8,96 ms |
| Bağlam parçası | Yapısal bağlam | **0,4321** | **0,6914** | **0,5391** | 7,73 / 10,78 ms |
| Kanıt atomu | Ham | 0,3333 | 0,4938 | 0,4012 | 4,97 / 6,51 ms |
| Kanıt atomu | Yapısal bağlam | **0,3704** | **0,5309** | **0,4424** | 6,44 / 8,90 ms |

Bağlam-parçası yolunda değişim:

- Recall@1: `+0,0370`
- Recall@3: `+0,0247` (81 soruda iki ek kaynak-konumlandırma isabeti)
- MRR@3: `+0,0288`
- p95: `+1,82 ms`

Her iki indeks türünde de kalite arttı. Bağlam-parçası, hem en yüksek
Recall@3 hem de kapsadığı bbox sayısı nedeniyle sonraki deneylerin lexical
taban çizgisidir. p95 artışı küçük ve açıkça ölçülmüş olsa da bu tanı sonucu
öğrenci çalışma zamanını açmak için yeterli değildir.

## Karar

`structural_context_v1`, sonraki dense ve hibrit ablation'larda tutulacak
araştırma adayıdır. Henüz ürün varsayılanı değildir. Kalıcı indekse alınması
için aynı temsilin cevap-anahtarından bağımsız iddia kapsaması, yanlış kanıt
oranı ve kilitli test üzerindeki etkisi ayrıca ölçülmelidir.

## Yeniden üretim

Çıktı private alandadır:

`data/private/yks-ayt-source-v1/rag-evaluations-2026-11-28/active-81-contextual-bm25-ablation-v1.json`

```bash
PYTHONPATH=apps/api apps/api/.venv/bin/python -m app.pipeline.diagnose_active_ayt_pack_retrieval \
  --pack data/private/ayt-history-exam/ogm-ai-reviewed-local-pilot-v2.json \
  --corpus data/private/ayt-history-exam/multi-history-rag-v3.json \
  --output data/private/yks-ayt-source-v1/rag-evaluations-2026-11-28/active-81-contextual-bm25-ablation-v1.json
```
