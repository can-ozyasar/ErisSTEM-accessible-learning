# Tarih RAG gerçek deneme sorusu doğrulaması

**Tarih:** 27 Kasım 2026  
**Durum:** çevrim dışı tanı; öğrenci çalışma zamanını etkinleştirmez.

## Amaç

Yeni minimal kanıt-demeti seçicisinin, gerçek yayımlanmış AYT Tarih-2
sorularında genel bağlamı kanıt diye eklemeden ne kadar tam kanıt
bulabildiğini görmek. Bunun yanında, mevcut kaynak-kartı bağlı gerçek soru
paketinde hangi ilk-aşama lexical retrieval yolunun daha güçlü olduğunu tekrar
ölçmek.

Bu iki ölçüm birbirinden ayrıdır. İlk ölçüm iddia planı olan dokuz soruda
demet kapısını, ikinci ölçüm 81 soruda kaynak-bbox bulma başarımını inceler.
İkinci ölçüm yeni seçicinin uçtan uca başarımı değildir; 81 soru için henüz
cevaptan bağımsız, kilitli iddia planı yoktur.

## Deney A — iddia-planlı gerçek AYT Tarih-2 soruları

### Girdi ve sızıntı denetimi

- Soru havuzu: `ayt-tarih2-candidates-v2.json`; iddia planının kapsadığı
  dokuz gerçek soru 2022, 2023, 2024, 2025 ve 2026 sınav yıllarındandır.
- Kaynak corpus: dört MEB tarih kitabından oluşan
  `multi-history-rag-v2.json`.
- Plan: `ayt-evidence-plans-priority-agent-patched-v1.json`.
- Sorgu yolu yalnız soru metni, şıklar ve cevap içermeyen iddia planını
  kullanır. Cevap anahtarı, çözüm veya öğrenci yanıtı okunmadı.
- Soru ve corpus checksum'ları planla doğrulandı; önce yanlışlıkla kullanılan
  `candidates-v1` dosyasında dokuz sorunun yalnız dördü `bound` idi. Bu
  uyumsuz sürüm fail-closed biçimde reddedildi; geçerli koşu `v2` ile yapıldı.

### Sonuç

| Ölçüm | Sonuç |
| --- | ---: |
| Gerçek soru | 9 |
| Zorunlu kanıt iddiası | 22 |
| Adayla kapsanan zorunlu iddia | 5 / 22 (`%22,73`) |
| Dört kart içinde `primary` ile tam kanıt adayı | 1 / 9 (`%11,11`) |
| Yeniden getirme gereken soru | 8 / 9 |
| İnceleme önerisi | 48 |
| Kısmi keşif önerisi | 46 |
| Öğrenci kullanımına onaylanan kaynak | 0 |

Bir tek soru, bir kaynak kartının iki zorunlu iddiayı birlikte doğrudan
taşıması sayesinde dört kart sınırında tamamlandı. Diğer sekiz soru için
seçici; eksik ilişkiyi bağlamla doldurmak, kısmi adayları tam kanıt saymak
veya `primary` olmadan açıklama üretmek yerine `reretrieve_required` döndürdü.

Bu ölçümde `%11,11` ürün başarısı değildir. İddia planı agent taslağıdır ve
önerilerde insan PDF-kırpım onayı yoktur. Buna karşılık, seçicinin istenen
güvenlik davranışı doğrudan gözlenmiştir: yetersiz kanıt, “ilgili görünüyor”
gerekçesiyle öğrenci demetine girmemiştir.

## Deney B — 81 gerçek kaynak-kartı bağlı soru için retrieval tanısı

Bu koşu, `ogm-ai-reviewed-local-pilot-v2.json` içindeki 81 gerçek soru ve
aynı dört kitabın `multi-history-rag-v3.json` corpus'u üzerinde çalıştı.
Değerlendirme etiketi, her sorudaki `primary` kanıtın aynı kaynak, sayfa ve
en az `%80` bbox örtüşmesidir. Bu nedenle metrik, tarihsel doğruluk veya insan
relevance kararı değil, kaynak konumlandırma vekil metriğidir. Sorgu cevabı,
açıklamayı veya öğrenci verisini kullanmadı.

| Yöntem | R@1 | R@3 | MRR@3 | p50 / p95 |
| --- | ---: | ---: | ---: | ---: |
| Bağlam parçası, yalnız soru kökü | 0,2469 | 0,4444 | 0,3374 | 5,91 / 8,49 ms |
| Bağlam parçası, soru + şıklar | 0,3951 | **0,6667** | 0,5103 | 6,63 / 8,95 ms |
| Kanıt atomu, soru + şıklar | 0,3333 | 0,4938 | 0,4012 | 5,04 / 6,33 ms |
| Atom + bağlam, tam-metin tekilleştirme | **0,4198** | 0,6296 | **0,5123** | 8,56 / 11,72 ms |
| Atom + bağlam RRF | 0,2840 | 0,4198 | 0,3416 | 12,43 / 16,44 ms |

Bağlam parçasında 77, atomda 55 soru bbox ile eşleşebilirdi; tabloda bütün 81
soru paydada tutulur. Atom + bağlam satırları 81 sorunun tamamında en az bir
bbox eşleşmesi kurulabilen birleşik havuzdur.

### Karar

- Bu corpus ve bu ölçümde, ilk üç aday için **soru + şıklar ile bağlam
  parçası BM25** en yüksek Recall@3 değerini verdi.
- Atom + bağlam tekilleştirmesi top-1 ve MRR'de çok az daha iyi, ancak
  Recall@3'te daha düşük ve daha yavaştır. Bu nedenle tek başına varsayılan
  yapılmaz; aday havuzu meydan okuyucusu olarak kalır.
- Atom/context RRF açıkça geriledi. RRF genel olarak reddedilmiş değildir;
  burada test edilen iki lexical indeksin birleşimidir. Ayrı kilitli kümedeki
  BM25 + Qwen dense RRF sonucu ile aynı deney değildir.

## Yeniden üretim

Özel çıktı dosyaları `data/private` altında tutulur ve Git'e alınmaz:

- `data/private/yks-ayt-source-v1/rag-evaluations-2026-11-27/priority-plan-minimal-slate-v1.json`
- `data/private/yks-ayt-source-v1/rag-evaluations-2026-11-27/priority-plan-minimal-slate-summary-v1.json`
- `data/private/yks-ayt-source-v1/rag-evaluations-2026-11-27/active-81-bm25-diagnostic-rerun-v1.json`

Komutlar:

```bash
PYTHONPATH=apps/api apps/api/.venv/bin/python -m app.pipeline.ayt_evidence_bundle \
  --questions data/private/yks-ayt-source-v1/ayt-tarih2-candidates-v2.json \
  --corpus data/private/yks-ayt-source-v1/multi-history-rag-v2.json \
  --plan data/private/yks-ayt-source-v1/ayt-evidence-plans-priority-agent-patched-v1.json \
  --output data/private/yks-ayt-source-v1/rag-evaluations-2026-11-27/priority-plan-minimal-slate-v1.json

PYTHONPATH=apps/api apps/api/.venv/bin/python -m app.pipeline.diagnose_active_ayt_pack_retrieval \
  --pack data/private/ayt-history-exam/ogm-ai-reviewed-local-pilot-v2.json \
  --corpus data/private/ayt-history-exam/multi-history-rag-v3.json \
  --output data/private/yks-ayt-source-v1/rag-evaluations-2026-11-27/active-81-bm25-diagnostic-rerun-v1.json
```

## Sonraki doğrulanabilir adım

81 soruluk gerçek paketin değerlendirme bilgisi kaynak-bbox düzeyinde var,
fakat seçicinin ihtiyaç duyduğu cevap-anahtarından bağımsız zorunlu iddia
planı yok. Bir sonraki deney, bu soruların kilitli bir alt kümesi için planı
yalnız soru metninden oluşturup PDF-kırpımıyla değerlendirmektir. Böylece
`primary/relation/context` kapsaması, yanlış kanıt ve doğru çekimserlik yeni
seçici için doğrudan ölçülebilir; mevcut `%11,11` sonucu daha geniş pakete
genellenmez.
