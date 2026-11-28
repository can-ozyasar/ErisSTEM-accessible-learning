# Tarih RAG gecikme ve kalite iyileştirme planı

**Durum:** sabit soru lookup yolu etkin; dinamik RAG için model gecikme/kalite
ablasyonu tamamlandı.
**Kapsam:** yerel pilotta dinamik tarih sorusu için kaynak getirme. Sabit deneme
soruları bu yolun dışında, önceden doğrulanmış kanıt demeti lookup'ı ile açılır.

## Mevcut bulgu

Aktif 81 soruluk aynı deneyde, 2.990 context chunk üzerinde Qwen3-Embedding-4B
ile dense query + tam sıralama p95'i `249,08 ms` (ham) ve `251,18 ms`
(yapısal) olarak ölçüldü. Dense R@3 `0,7160–0,7284`, contextual-BM25 R@3 ise
`0,5309` oldu. Ayrıntılı sonuç:
[aktif 81 contextual dense ablation raporu](../reports/tarih-rag-aktif81-contextual-dense-ablasyonu-2026-11-28.md).

Bu süre T4 üzerindeki **sıcak**, tek sorgulu araştırma ölçümüdür. Model
indirme/yükleme, API ağı, PDF kesiti, LLM, TTS, eşzamanlı kullanıcı yükü ve
yerel Ryzen cihazı dahil değildir. Bu yüzden ürünün uçtan uca gecikmesi veya
yerel p95'i olarak sunulamaz.

## Kök neden ve uygulanmayacak yanlış çözüm

Qwen 4B modelinin sorgu encoder geçişi, bu corpus'ta esas maliyettir. 2.990 ×
2.560 boyutlu tam vektör taraması yaklaşık 7,7 milyon skaler çarpımdır; model
forward'ına göre küçüktür. Belgeler sorgu öncesinde embed edilmiştir; belge
embedding süresi p95'e dahil değildir.

Bu nedenle şu anda HNSW/IVF/PQ eklemek doğru ilk adım değildir:

- yaklaşıksal indeks, 3 bin adayda küçük olan arama maliyetini hedefler;
- recall kaybı ve yeni indeks ayarları getirir;
- Qwen sorgu encoder süresini azaltmaz.

Faiss'in exact `IndexFlatIP` indeksi bu ölçekte kesin sonucu verir; HNSW/IVF
ancak aday sayısı büyüdüğünde ve exact taramanın ölçülmüş bir darboğaz olduğu
görüldüğünde yeniden değerlendirilir. [Faiss index seçme rehberi](https://github.com/facebookresearch/faiss/wiki/Guidelines-to-choose-an-index)

Embedding çıktısını int8/PQ ile sıkıştırmak da ilk çözüm değildir: bellek ve
arama maliyetini azaltabilir, fakat encoder forward süresini azaltmaz. Aynı
şekilde MRL boyut kesmesi yalnız vektör aramasını/depoyu küçültür; model seçimi
deneyi olmadan kalite kazancı varsayılmaz.

## Hedef mimari

```mermaid
flowchart LR
    Q[Soru] --> K{Sabit deneme sorusu mu?}
    K -- Evet --> L[Checksum bağlı kanıt demeti lookup]
    K -- Hayır --> B[Contextual BM25]
    B --> U{Belirsiz mi?}
    U -- Hayır --> E[Kanıt kapsama seçicisi]
    U -- Evet --> D[Kalıcı süreçte dense query]
    D --> F[Exact cosine / IndexFlatIP]
    F --> E
    E --> G{Kanıt yeterli mi?}
    G -- Evet --> C[En çok 4 kaynak kartı]
    G -- Hayır --> A[insufficient_evidence]
```

1. **Sabit soru yolu:** Kullanıcının çözdüğü önceden yüklenmiş deneme sorusu
   `question_id` ile doğrulanmış kanıt demetine gider. Dense retrieval, LLM ve
   web çağrısı yapılmaz. Bu hem en hızlı hem kaynak kökeni en güçlü yoldur.
2. **Dinamik soru hızlı yolu:** Önce hazır structural-BM25 çalışır. BM25'nin
   aday kalitesi açıksa dense çağrılmaz.
3. **Belirsiz dinamik soru:** Dense model kalıcı worker belleğinde bir kez
   yüklenir; önceden üretilmiş belge vektörleri ve exact indeks bellektedir.
   Her istekte model veya belge embedding'i yüklenmez/üretilmez.
4. **Yanıt kapısı:** Top-k benzerliği tek başına cevap verme izni değildir.
   Kanıt kapsama eksikse `insufficient_evidence` döner.

Belirsizlik yönlendiricisi ilk sürümde öğrenilmiş kara kutu olmayacak. BM25
ilk iki skor farkı, soru parmak izi (zaman/karşılaştırma/neden-sonuç), zorunlu
iddia kapsaması ve kaynak çeşitliliği gibi loglanabilir sinyaller kullanır.
Yönlendirme yalnız dense maliyetini azaltmak için değil, dense'in getirdiği
kanıt kazancını gerekli sorularda korumak için değerlendirilir.

## Öncelik sırası

### P1 — Ölçümü ürün koşuluna yaklaştır

Önce kod hızlandırılmaz. Aynı checksum-bağlı 81 geliştirme sorgusunda ve ayrı
kilitli sette aşağıdaki süreler ayrıştırılır:

| Bileşen | Ölçüm | Neden |
| --- | --- | --- |
| Tokenization | p50/p95 | soru uzunluğunun etkisini ayırmak |
| Encoder forward | p50/p95 | gerçek model maliyetini görmek |
| Exact vector search | p50/p95 | ANN gerekip gerekmediğini kanıtlamak |
| BM25 + karar | p50/p95 | hızlı yol bütçesini görmek |
| Worker soğuk başlatma | ayrı süre | kullanıcı isteğine karıştırmamak |
| Uçtan uca retrieval | p50/p95 | gerçek servis kabulü |
| RAM/VRAM | tepe ve sabit | yerel pilotta sığma ve kararlılık |

Her model koşumu önce en az beş warm-up ile ısıtılır, sonra aynı sorgular
rastgele sırayla üç tur ölçülür. Önceden üretilmiş belge vektörü her turda
aynı kalır. Yerel pilot kabulü, Kaggle T4 yerine hedef bilgisayar üzerinde
ayrıca raporlanır.

### P2 — Küçük model kalite/gecikme ablation'ı

Qwen3-Embedding-0.6B, aynı ailede 0.6B parametre, 1.024'e kadar vektör boyutu,
instruction ve MRL desteği sunar; 4B modelin yerine geçip geçemeyeceği yalnız
aynı kapalı retrieval sözleşmesiyle ölçülebilir. Model kartı 0.6B ve 4B
arasında genel benchmark farkı gösterdiği için kalite eşitliği varsayılmaz.
[Qwen3-Embedding-0.6B model kartı](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)

Adil koşullar:

- aynı 81 geliştirme sorusu, sonra hiç ayar yapılmadan kilitli soru seti;
- aynı 2.990 belge, aynı query instruction, aynı top-24/top-3;
- `Qwen3-Embedding-4B` tam boyutlu baseline;
- `Qwen3-Embedding-0.6B` önce tam 1.024 boyutta;
- BGE-M3 yalnız aynı aktif-81 sözleşmesinde yeni bir baseline olarak;
- her adayda R@1/R@3/MRR@3, eşleştirilmiş kazanım-kayıp, kanıt kapsaması,
  yanlış kanıt ve bileşen bazlı sıcak/soğuk gecikme.

0.6B kazansa bile MRL boyutları (`1024 → 512 → 256` gibi) ayrı ablation'dır.
Boyut kesmesi ile model küçültme aynı değişken değildir; ikisi aynı koşuda
değiştirilmez.

### P3 — Yerel işlem altyapısı

Kazanmış küçük model için belge vektörleri, normlar, `chunk_id`, corpus
checksum, model revision, instruction ve temsil sürümü tek bir read-only
artefakta yazılır. Corpus veya model değişirse artefakt geçersizleşir ve
offline yeniden kurulur.

Yerel CPU hedefinde önce ONNX Runtime/OpenVINO backend'i, ardından uygun
int8 export ölçülür. Sentence Transformers, ONNX ve OpenVINO backend'lerini
destekler; belgeleri, CPU int8 quantization'ın hız için kullanılabildiğini ve
export edilmiş yapıtın tekrar export edilmeden saklanmasını önerir.
[Sentence Transformers verimlilik belgeleri](https://www.sbert.net/docs/sentence_transformer/usage/efficiency.html)

GPU varsa PyTorch fp16 baseline korunur. ONNX'nin GPU'da faydası; export,
graph optimizasyonu ve doğruluk karşılaştırmasıyla kanıtlanmadan varsayılmaz.
T4 gibi Tensor Core GPU'larda fp16/graph optimizasyonu adaydır; ONNX Runtime
da bunu bir benchmark ve doğrulama işi olarak tanımlar.
[ONNX Runtime transformer optimizasyonu](https://onnxruntime.ai/docs/performance/transformers-optimization.html)

### P4 — Kontrollü dense yönlendirme ablation'ı

P2'de seçilen dense model, bütün sorgulara zorunlu olarak çalıştırılmaz.
BM25-only, dense-all ve kurallı-router üç yolu aynı kilitli sette kıyaslanır.
Rapor aşağıdakileri ayrı verir:

- dense'e giden sorgu oranı;
- tüm sorgularda ve dense'e yönlenen alt kümede Recall/MRR/kanıt kapsaması;
- BM25 ile dense'in tek başına isabet ettiği sorular;
- tüm sorguların ve yalnız zor sorguların p95'i;
- yanlış `insufficient_evidence` ve yanlış cevap vermeme oranı.

Router, dense kalitesini gizlemek için kullanılamaz: dense'in tek başına
bulduğu gold kanıtı router'ın BM25 yolu kaçırıyorsa bu hata olarak yazılır.

## Şimdilik yapılmayacaklar

- 3 bin belge için HNSW/IVF/PQ'yu “hızlı görünür” diye runtime'a eklemek;
- 4B modeli önce quantize edip kalite ölçmeden ürün varsayılanı yapmak;
- sadece Kaggle T4 p95'ini yerel ürün p95'i kabul etmek;
- sabit deneme sorularında yeniden retrieval veya LLM çalıştırmak;
- aynı 81 geliştirme sorusunda model, instruction, boyut ve router eşiğini
  tekrar tekrar ayarlayıp sonucu genel başarı diye sunmak.

## Bu aşamadaki karar

Mevcut `~250 ms` T4 sıcak dense p95'i tek başına kabul edilemez değildir;
ancak yerel tek-bilgisayar pilot için yeterli kanıt da değildir. İlk teknik
hedef ANN eklemek değil, sabit soru lookup'ını kullanmak ve 0.6B/BGE-M3
adaylarını aynı aktif-81 + kilitli değerlendirme sözleşmesinde ölçmektir.
Runtime varsayılanı, kalite kaybı ve yerel uçtan uca gecikme birlikte
görülmeden değiştirilmez.

## 28 Kasım 2026 — aktif 81 gecikme/model ablation sonucu

Sabit checksum'lı 81 soruda, aynı 2.990 aday chunk ve top-24/top-3 sözleşmesi
ile dört yol çalıştırıldı. Çıktı; 81 soru kimliği, corpus checksum'ı, belge
manifesti ve üç tekrar gecikme dizisi yerel evaluator tarafından doğrulandı.
Sorgu girdisinde cevap anahtarı, açıklama ve gold kanıt bulunmadı.

| Yol | R@1 | R@3 | MRR@3 | T4 sıcak p50 / p95 |
| --- | ---: | ---: | ---: | ---: |
| Structural BM25 | 0,3210 | 0,5309 | 0,4198 | 31,76 / 65,31 ms |
| Qwen3-Embedding-0.6B, raw | 0,3210 | 0,5556 | 0,4218 | 65,83 / 69,31 ms |
| BGE-M3, raw | 0,3580 | 0,6173 | 0,4753 | **34,54 / 37,91 ms** |
| Qwen3-Embedding-4B, raw | **0,4444** | **0,7160** | **0,5658** | 145,98 / 246,85 ms |

Qwen 4B, 0.6B karşısında R@3'te 16 tekil kazanım ve 3 tekil kayıp
(`+0,1605`); BGE-M3 karşısında 13 kazanım ve 5 kayıp (`+0,0988`) verdi.
Dolayısıyla 0.6B, bu corpus'ta 4B yerine kaliteyi koruyan bir küçültme
değildir. BGE-M3 anlamlı bir hız/kalite ara adayıdır; ancak 4B'nin R@3'ünün
`0,0988` gerisindedir. Bu çalışma T4 üzerindeki sıcak retrieval bileşenini
ölçer; yerel CPU, model yükleme, ağ, LLM, TTS veya uçtan uca öğrenci gecikmesi
değildir.

Belge embedding ilk kurulum süreleri 4B/0.6B/BGE-M3 için sırasıyla
292,14 s / 58,41 s / 19,72 s idi ve sorgu gecikmesine katılmadı. 4B yolunda
exact vektör araması, query encoder'dan küçüktür; bu sonuç HNSW/IVF/PQ'nun
öncelikli çözüm olmadığı kararını güçlendirir.

**Karar:** 81 sabit deneme sorusu kaynaklı koçlukta retrieval yerine
[checksum bağlı kanıt demeti lookup'ı](ayt-sabit-soru-kanit-paketi-ve-dinamik-rag.md)
kullanılır. Dinamik soru yolunda Qwen 4B kalite referansı olarak korunur;
BGE-M3, belirsizlik yönlendiricisi veya yerel hedef cihaz ablation'ı için
hız adayıdır. Hiçbiri henüz dinamik runtime varsayılanı değildir: sonraki
adım, eşik ayarı yapmadan ayrı kilitli sette ve hedef bilgisayarda BM25-only,
BGE, Qwen4 ve router'ı karşılaştırmaktır.

Doğrulanmış değerlendirme:
`data/private/yks-ayt-source-v1/rag-evaluations-2026-11-28/active-81-latency-model-ablation-v1.json`.
Private Kaggle çıktısı:
`data/private/kaggle-notebook-outputs/muhammedcanozyasar/eristem-active-ayt-latency-model-ablation-v1/20261128T112900Z/active-ayt-latency-model-ablation-rankings-v1.json`.
