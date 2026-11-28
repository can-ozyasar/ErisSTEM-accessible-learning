# Aktif 81 soru contextual dense retrieval ablation'ı

**Tarih:** 28 Kasım 2026  
**Durum:** tamamlandı; çevrim dışı retrieval değerlendirmesi, runtime kabulü değildir.

## Karar sorusu

Qwen dense retrieval, aynı gerçek AYT Tarih sorularında lexical BM25'e göre
kaynak konumlandırmasını iyileştiriyor mu? Bölüm ve alt başlığı belge metnine
eklemek, dense yolunda da yarar sağlıyor mu?

## Sabit ve denetlenmiş deney düzeni

Deney, aktif paketteki 81 sorunun tamamında, tekilleştirilmiş 2.990 context
chunk üzerinde çalıştı. Sorgu yalnız soru kökü ve beş şıktır. Cevap anahtarı,
çözüm, `primary` etiketi, bbox, PDF ve öğrenci verisi GPU girdisine girmedi.

Her kol aynı top-24 adayı üretti; skorlamada yalnız ilk üç aday kullanıldı.
Gold, yerelde tutulan aynı kaynak/sayfa ve en az `%80` bbox örtüşmeli
`primary` kanıttır. Bu metrik kaynak konumlandırma vekilidir; uçtan uca cevap
doğruluğu veya insan relevance ölçümü değildir.

| Sabit | Değer |
| --- | --- |
| Dense model | `Qwen/Qwen3-Embedding-4B@5cf2132abc99cad020ac570b19d031efec650f2b` |
| Donanım | Kaggle Tesla T4 |
| Sorgu instruction'ı | İki dense kolda aynı İngilizce retrieval instruction'ı |
| Maksimum dizi | 2.048 |
| Dense batch | 2 |
| Runtime / QLoRA | kapalı / kapalı |

Yerel evaluator; input checksum'ını, corpus checksum'ını, belge manifestini,
81 soru kimliğini, top-24 aday sözleşmesini ve cevap erişimi beyanlarını
doğruladı. Kaggle çıktısı bu denetimden geçmiştir.

## Sonuç

| Yöntem | Temsil | R@1 | R@3 | MRR@3 | p50 / p95 sorgu |
| --- | --- | ---: | ---: | ---: | ---: |
| `bm25_raw` | ham alıntı | 0,3210 | 0,5062 | 0,4033 | 30,99 / 59,78 ms |
| `bm25_structural` | bölüm + alt başlık + alıntı | 0,3210 | 0,5309 | 0,4198 | 31,67 / 63,78 ms |
| `qwen_dense_raw` | ham alıntı | **0,4444** | 0,7160 | **0,5658** | **146,81 / 249,08 ms** |
| `qwen_dense_structural` | bölüm + alt başlık + alıntı | 0,4198 | **0,7284** | 0,5638 | 150,55 / 251,18 ms |

Sorgu gecikmesi, model zaten T4 belleğine yüklendikten sonraki tek-sorgu
encode ve 2.990 belge arasında sıralamayı kapsar. İndeksleme sorgu yolunda
çalışmaz; iki belge temsili için ayrı encoding süreleri sırasıyla `312,03 s`
ve `374,85 s` oldu.

## Eşleştirilmiş yorum

- Yapısal BM25, ham BM25'e göre üç ek soruda isabet edip bir soruda kaybetti:
  `R@3 +0,0247`.
- Yapısal dense, ham dense'e göre dört soruda isabet edip üç soruda kaybetti:
  `R@3 +0,0123` — 81 soruda yalnız bir net ek isabet.
- Yapısal dense, yapısal BM25'e göre 26 soruda tek başına isabet ederken
  BM25'in tek başına isabet ettiği soru sayısı 10: `R@3 +0,1975`.

Bu nedenle dense retrieval, sonraki hibrit çalışmasının güçlü adayıdır. Buna
karşın ham dense; R@1, MRR@3 ve gecikmede yapısal dense'den az farkla daha
iyidir. Yapısal dense'in R@3 üstünlüğü de yalnız bir net sorudur. Bu 81 soru
aynı deneyde temsil seçimi yapmak için tekrar kullanılmayacak; ham/yapısal
dense seçimi kilitli değerlendirme olmadan runtime varsayılanına alınmaz.

## Karar ve sonraki adım

`qwen_dense_4b`, contextual-BM25 ile birlikte E3 hibrit retrieval deneyine
aday olarak geçer. E3'te RRF birleşimi, aynı aday bütçesiyle hem `dense_raw`
hem `dense_structural` için kapalı değerlendirmede karşılaştırılmalıdır.
Reranker, LLM yanıt üretimi, query rewrite veya eşik ayarı bu sonucu takip
eden aynı 81 soruda eklenmeyecektir.

Bu deney öğrenci çalışma zamanını açmaz. Yerel pilotta dense runtime için
kalıcı karar; modelin önceden yüklenmesi, bellek/kuyruk davranışı, uçtan uca
p95, doğru çekimserlik ve kilitli soru demetindeki kanıt kalitesi birlikte
ölçüldükten sonra verilir.

## Yeniden üretim

Private GPU çıktısı:

`data/private/kaggle-notebook-outputs/muhammedcanozyasar/eristem-active-ayt-contextual-dense-ablation-v3/20261128T104100Z/active-ayt-contextual-dense-ablation-rankings-v1.json`

Yerel, doğrulanmış değerlendirme:

`data/private/yks-ayt-source-v1/rag-evaluations-2026-11-28/active-81-contextual-dense-ablation-v1.json`

Protokol ve tekrar çalıştırma komutları:
[aktif 81 contextual dense ablation protokolü](../docs/aktif-81-contextual-dense-ablasyon-protokolu.md).
