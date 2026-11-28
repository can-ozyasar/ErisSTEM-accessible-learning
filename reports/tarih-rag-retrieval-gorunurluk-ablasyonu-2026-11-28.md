# Tarih RAG retrieval görünürlüğü ablation'ı

**Tarih:** 28 Kasım 2026  
**Durum:** çevrim dışı kalite deneyi; çalışma zamanında etkin değildir.

## Karar sorusu

Kaynak corpus'undaki belirsiz (`manual_review`) parçaları öğrenci yolundan
gizleyerek aday havuzunu küçültmek, gerçek AYT Tarih sorularında daha kaliteli
retrieval sağlar mı?

Bu, kaynak silme deneyi değildir. Ham PDF, OCR çıktısı, bağlam parçası ve
atomlar değişmeden kalır. Deney, mevcut indeks üzerinde ayrı bir görünürlük
görünümü kurar.

## Veri ve yöntem

Aynı 81 gerçek, kaynak/sayfa/bbox bağlı soru; aynı dört kitap; aynı top-3
bütçesi kullanıldı. Sorgu `soru + beş şık`tır; cevap anahtarı, açıklama,
öğrenci verisi ve dış servis kullanılmadı.

| Görünüm | Dahil edilenler |
| --- | --- |
| Yapısal bağlam taban çizgisi | 2.991 temiz ve uyarısız bağlam parçasının tamamı |
| Sıkı yüksek-güven görünümü | yalnız `review_for_approval`, temiz, uyarısız ve görsel/yönerge/OCR riski olmayan parçalar |

Her iki yol da yalnız kaynak corpus'undan gelen `bölüm + alt başlık + metin`
arama temsilini kullanır. Öğrenciye gösterilen alıntı değişmez.

Etiket, paketteki `primary` kanıtın aynı kaynak/sayfa ve en az `%80` bbox
örtüşmesidir. Bu, kaynak konumlandırma vekil metriğidir; insan relevance,
tarihsel doğruluk veya uçtan uca yanıt kalitesi değildir.

## Sonuç

| Yol | Aday | Primary bbox korunumu | R@1 | R@3 | MRR@3 | p50 / p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Yapısal bağlam taban çizgisi | 2.991 | 77 / 81 (%95,1) | **0,4321** | **0,6914** | **0,5391** | 7,72 / 10,83 ms |
| Sıkı yüksek-güven görünümü | 584 | 14 / 81 (%17,3) | 0,1111 | 0,1605 | 0,1337 | 1,57 / 2,44 ms |

Sıkı görünüm gecikmeyi düşürür, ancak 67 gerçek kanıtı daha retrieval
başlamadan erişilemez yapar. Bu nedenle hız kazanımı ürün kalitesi için kabul
edilemez.

## Bulgular

- Aktif bağlam parçalarının 2.991'i de mevcut kalite işaretlerinde `clean` ve
  uyarısızdır. Kaynak indeksleme aşaması, görsel açıklaması ve etkinlik
  yönergesi gibi açıkça kanıt olmayan blokları zaten dışarıda tutmuştur.
- `review_for_approval` / `manual_review` ayrımı, doğrudan ders kanıtı
  olmanın güvenilir vekili değildir. Bbox ile eşleşebilen 77 gerçek kanıtın
  63'ü `manual_review` etiketindedir.
- Bu yüzden mevcut ön-inceleme kararı bir **kaynak denetim sinyali**dir;
  öğrenci retrieval'ında sert eleme kuralı olamaz.

## Alınan karar

`high_confidence_lesson_prose_v1` **reddedildi**. Runtime'da açılmayacak,
ham corpus veya mevcut kanıt demetleri değiştirilmeyecektir.

Kalıcı bir görünürlük politikasının kabul edilebilmesi için, kapalı ve
cevaptan bağımsız bir değerlendirmede aşağıdakilerin tamamı sağlanmalıdır:

1. `primary` bbox korunumu en az `%95` olmalı.
2. Aynı top-k bütçesinde taban çizgisi Recall@3 düşmemeli.
3. Yanlış/tekrarlı bağlam ve doğru çekimserlik, ayrı insan değerlendirmesinde
   iyileşmeli.
4. Kural; corpus checksum'ı, politika sürümü ve dışarıda bırakma nedenleriyle
   yeniden üretilebilir olmalı.

Bu eşikler sağlanana kadar `manual_review` parçaları kaynaktan silinmez veya
genel retrieval yolundan gizlenmez. İyileştirme odağı, corpus geneli sert
temizlik değil; soru-bağlamlı aday sıralaması, iddia kapsamı ve PDF-kırpımıyla
denetimli kanıt demeti olmalıdır.

## Yeniden üretim

Ölçüm çıktısı private alandadır:

`data/private/yks-ayt-source-v1/rag-evaluations-2026-11-28/active-81-retrieval-visibility-ablation-v1.json`

```bash
PYTHONPATH=apps/api apps/api/.venv/bin/python -m app.pipeline.diagnose_active_ayt_pack_retrieval \
  --pack data/private/ayt-history-exam/ogm-ai-reviewed-local-pilot-v2.json \
  --corpus data/private/ayt-history-exam/multi-history-rag-v3.json \
  --output data/private/yks-ayt-source-v1/rag-evaluations-2026-11-28/active-81-retrieval-visibility-ablation-v1.json
```
