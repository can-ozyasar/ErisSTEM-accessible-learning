# NotebookLM kalitesine yaklaşan yerel Tarih RAG araştırma programı

**Tarih:** 28 Kasım 2026  
**Durum:** mimari karar ve ölçümlü deney programı  
**Kapsam:** tek bilgisayarda yerel pilot; MEB kitapları ve önceden bilinen
deneme soruları önceliklidir.

## Problem doğru tanımlandığında

Öğrencinin deneme sorularında ihtiyacı “kitaba benzeyen üç paragraf” değildir.
Sistem aşağıdakileri birlikte yapmalıdır:

1. Soru kökünün hangi olguyu, kişi–olay bağını, zaman sırasını, neden–sonucu
   veya şık ayırımını istediğini ayırmak.
2. Kitabın doğru bölümünü bulmak; küçük bir alıntının başlık, dönem ve özne
   bağlamını kaybetmemek.
3. Soru için gereken bütün kanıtları, tekrar eden genel bilgilerle bağlamı
   şişirmeden seçmek.
4. Kanıt yoksa veya koşullar eksikse tahmin üretmemek.
5. Kullanıcı deneme sorusunu açtığında bunu düşük ve öngörülebilir gecikmeyle
   yapmak.

Bu, yalnız cosine yakın komşu problemi değildir. Aynı zamanda yapısal bağlam,
Türkçe sözcük biçimleri, nadir özel adlar, tarihsel ilişki, kanıt kapsaması ve
ürün gecikmesi problemidir.

## Ürün için temel mimari kararı

Sistem iki ayrı yol taşımalıdır.

| Yol | Kullanım | Gecikme yaklaşımı | Kanıt kaynağı |
| --- | --- | --- | --- |
| **Sabit soru yolu** | Uygulamadaki deneme ve soru bankası soruları | Sorguda retrieval yok; soru kimliğinden onaylı demet okunur | Sürümlü, PDF-kırpımı doğrulanmış demet |
| **Keşif yolu** | Yeni soru, öğretmen incelemesi veya kitap içinde serbest arama | Hızlı aday getirme, gerekirse seçici ikinci aşama | Kaynak-kökenli aday corpus ve çekimserlik kapısı |

Deneme soruları önceden bilindiği için, öğrenci çalışma anında NotebookLM gibi
bütün kitabı yeniden taramak kalite veya hız için doğru ana tasarım değildir.
RAG bu üründe önce **çevrim dışı kanıt keşif ve denetim motoru** olmalıdır.
Doğrulanmış demetler sonra sabit soru yolunda doğrudan kullanılmalıdır. Bu
tasarım, çalışma zamanı gecikmesini arama kalitesinden ayırır; kaliteyi de
tekrar üretilebilir PDF incelemesine bağlar.

Keşif yolu yine önemlidir: yeni soruların kanıtını bulur, insan incelemesini
hızlandırır ve sabit soru demetini oluşturur. Ancak onun önerisi tek başına
öğrenciye gösterilen bilgi değildir.

## Mevcut ölçümün söylediği şey

Gerçek sorularla son koşu iki ayrı problemi görünür yaptı:

- Dokuz gerçek AYT Tarih-2 sorusundaki 22 zorunlu kanıt iddiasının yalnız beşi
  adayla kapsandı; yalnız bir soru dört kartta `primary` içeren tamam aday
  demeti kurdu. Buradaki ana açık, LLM yanıt kalitesi değil **çok koşullu
  kanıt kapsamı**dır.
- 81 gerçek kaynak-kartı bağlı soruda soru + şıklar ile bağlam-parçası BM25
  Recall@3 `0,6667` değerine ulaştı. Atom/context RRF `0,4198` ile daha kötü
  kaldı. Bu, herhangi bir hibrit birleşimin ölçmeden varsayılan yapılamayacağını
  gösterir.

Ayrıntılı sonuç, checksum zinciri ve yeniden üretim komutları:
[gerçek deneme doğrulaması](../reports/tarih-rag-gercek-deneme-deneyi-2026-11-27.md).

## Araştırmadan alınacak, fakat doğrudan kopyalanmayacak fikirler

### Yapısal bağlamlı retrieval

Küçük chunk'lar, ait oldukları ünitenin veya olayın öznesini kaybedebilir.
Late Chunking, bağlamı token temsiline chunk havuzlamasından önce katma
fikrini ortaya koyar. [Günther et al.](https://arxiv.org/abs/2409.04701)
Anthropic'in Contextual Retrieval yaklaşımı da chunk'a indeksleme öncesi kısa
bağlam ekleyip bunu hem embedding hem BM25 için kullanır.
[Anthropic araştırması](https://www.anthropic.com/research/contextual-retrieval)

Bu proje için ilk sürüm LLM'in ürettiği açıklama olmayacaktır. Kaynak dışı
iddia eklememek ve maliyeti sıfırda tutmak için, PDF'den çıkarılmış yapısal
alanlar deterministik biçimde eklenecektir:

```text
ders/sınıf + kitap adı + ünite/bölüm yolu + bölüm başlığı + yakın alt başlık + ham alıntı
```

Bu dize yalnız arama alanıdır. Öğrenci ve LLM'e gösterilen alıntı ham PDF
metninden gelir; yapısal ön ek kanıt veya yeni tarihsel iddia sayılmaz.
İlk ablation'da ham BM25 ile `contextual-BM25` aynı 81 soruda karşılaştırılır.
Anlamlı ve gecikme bütçesine uygun fayda görülürse aynı bağlam dense embedding
alanına da verilir.

### Hızlı, çok dilli dense retrieval

Qwen3 Embedding ailesi `0.6B`, `4B` ve `8B` boyutlarında, 100'den fazla dil,
talimatlı sorgu ve değiştirilebilir embedding boyutu sunar.
[Qwen 0.6B model kartı](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)
Bu, mevcut 4B dense deneyinin yerine doğrudan geçme kararı değildir. `0.6B`,
Türkçe tarih corpus'unda düşük maliyetli meydan okuyucu olarak değerlendirilir:

- aynı kaynak ve aynı kapalı splitte BM25 ile karşılaştırılır;
- Qwen'in önerdiği İngilizce retrieval instruction sabitlenir ve sürümlenir;
- 1024, 512 ve 256 boyutları kalite, RAM/disk ve gecikme ile ölçülür;
- yalnız en iyi boyut, BM25 veya mevcut 4B dense'i kapalı testte geçerse
  kalıcı indeks olur.

BGE-M3 de dense, sparse ve multi-vector retrieval'ı tek çok dilli modelde
birleştiren güçlü bir meydan okuyucudur.
[BGE-M3 makalesi](https://arxiv.org/abs/2402.03216) İlk ürün yoluna üç
indeksi birden eklemek yerine onu aynı deney sözleşmesinde tek alternatif
olarak tutmak daha güvenlidir.

### İnce ayrımlar için geç etkileşim

Kişi adı, tarih, antlaşma, kurum veya olumsuzluk gibi küçük ayrımlar tek
vektörde kaybolabilir. ColBERTv2, token düzeyi geç etkileşim ve sıkıştırma ile
bu ayrımı hedefler. [ColBERTv2](https://arxiv.org/abs/2112.01488) Yakın tarihli
Türkçe benchmark da geç etkileşimli modellerin alan bağımlı Türkçe retrieval'da
iyi bir kalite/hız dengesi sunabildiğini raporlar.
[TurkColBERT](https://arxiv.org/abs/2511.16528)

Bunun maliyeti indeks karmaşıklığıdır. Dolayısıyla geç etkileşim ilk yol değil,
contextual-BM25 + küçük dense yolunun yanlış bıraktığı kapalı test sorularında
denenecek üçüncü aşamadır. Kazanç, disk/RAM ve p95 bedelini aşmıyorsa ürün
yoluna alınmaz.

### Seçici ikinci aşama, her sorguda reranker değil

Reranker her sorguda çalışırsa özellikle yerel CPU'da gecikmeyi büyütür; mevcut
corpus deneyleri de varsayılan reranker için açık yarar göstermedi. Yeni
yaklaşım yalnız şu koşullarda küçük reranker veya geç-etkileşim çağırır:

- lexical ve dense ilk adayları farklıysa;
- ilk iki adayın birleşik sırası yeterince yakınsa;
- soru zaman, neden–sonuç, karşılaştırma veya iki varlık ilişkisi içeriyorsa;
- ilk aşama zorunlu iddiaların birini kapsayamıyorsa.

Bu, query-routing araştırmalarının kalite/gecikme değiş tokuşuyla uyumludur;
ancak yönlendirme kararları ilk sürümde öğrenilmiş kara kutu değil, loglanan
ve test edilebilir eşikler olacaktır. [RAGServe](https://arxiv.org/abs/2412.10543)
ve [Query Routing for Retrieval-Augmented Language Models](https://arxiv.org/abs/2505.23052)
bu değiş tokuşu inceler.

## Hedef keşif yolu

```mermaid
flowchart LR
    Q[Soru] --> F[Soru parmak izi\nvarlık • tarih • ilişki • karşılaştırma]
    F --> L[Contextual BM25\nTop 24]
    F --> D[Dense retrieval\nTop 24]
    L --> C[Aday havuzu ve tekilleştirme]
    D --> C
    C --> G{Belirsiz veya\nçok koşullu mu?}
    G -- Hayır --> E[Kanıt kapsama seçicisi\nmax 4]
    G -- Evet --> R[Seçici rerank /\n1-2 kaynak-kökenli graf geçişi]
    R --> E
    E --> V{Primary + zorunlu\niddialar tamam mı?}
    V -- Evet --> A[Kaynaklı kanıt demeti]
    V -- Hayır --> X[insufficient_evidence]
```

### Soru parmak izi

İlk sürümde küçük bir üretici modelle her soruya serbest “plan” yazdırılmaz.
Türkçe soru kalıplarından açıklanabilir alanlar çıkarılır:

| İşaret | Çıkarılan kısıt | Retrieval davranışı |
| --- | --- | --- |
| yıl, yüzyıl, önce/sonra | zaman | tarih alanı uyumsuz adayı `primary` yapma |
| kim, hangi devlet, nerede | varlık/yer | nadir varlık eşleşmesini koru |
| neden, sonuç, etkisi | nedensellik | iki uçlu iddia kapsaması iste |
| hangisi söylenemez/değildir | contrast | ilk demete ekleme; seçimden sonra ayırıcı olarak kullan |
| karşılaştırma, ortak özellik | iki taraf | iki taraf için ayrı aday havuzu ve dengeli kanıt |

Bu parmak izi yalnız retrieval yönlendirmesidir; tarihsel ilişkiyi kendisi
üretmez. Kaynakta alıntılı ilişki veya insan onaylı kenar olmadan graf geçişi
yapılmaz.

### Kanıt seçimi

Yeni minimal demet seçicisi, her kartın açıkta kalan zorunlu bir iddiayı
kapatmasını ister. Tekrar eden yüksek skorlu bağlam kartı boş yer olduğu için
eklenmez. Bu sorun, çok-adımlı RAG benchmark'larının gösterdiği gibi yalnız
ilk kanıtı değil bütün destek zincirini bulmayı gerektirir.
[MultiHop-RAG](https://arxiv.org/abs/2401.15391)

Değerlendirme de yalnız Recall@3 değildir. RAGChecker'ın retrieval context
precision ve claim coverage ayrımına paralel olarak `primary_coverage`,
zorunlu ilişki/zaman kapsaması, yanlış kanıt, tekrar oranı, doğru çekimserlik
ve uçtan uca kaynak-bağlı yanıt ölçülür.
[RAGChecker](https://arxiv.org/abs/2408.08067)

## Ölçümlü uygulama sırası

| Deney | Değişken | Aynı kalanlar | Kabul ölçütü |
| --- | --- | --- | --- |
| E1 | ham BM25 ↔ contextual-BM25 | 81 soru, bbox gold, top-3 | R@3 düşmeyecek; p95 artışı açıkça raporlanacak |
| E2 | Qwen dense contextual ablation | Aktif 81 soru, E1 context chunk, aynı top-24/top-3 ve cevap-anahtarsız sorgu | Ham dense ve yapısal BM25'e göre kaynak-konumlandırma yararı; p95 açıkça raporlanmalı |
| E3 | BM25 + dense RRF | E2'nin seçilmiş dense'i | Her iki tek yolu kapalı testte geçmeli |
| E4 | seçici rerank veya geç etkileşim | yalnız E3 belirsiz sorguları | Tam kanıt/yanlış kanıt iyileşmeli; tüm sorgu p95'i bozulmamalı |
| E5 | ilişki/zaman yönlendirme | kilitli iddia planı | çok koşullu kapsama ve doğru çekimserlik artmalı |
| E6 | sabit soru demeti | PDF-kırpım ve insan incelemesi | her öğrenci kartı checksum, alıntı ve rol doğrulamasından geçmeli |

E2'nin sabit model sürümü, dört yöntemli karşılaştırması ve yerel gold bağlama
sözleşmesi [aktif 81 contextual dense ablation protokolünde](aktif-81-contextual-dense-ablasyon-protokolu.md)
kaydedilmiştir. Her deney önce geliştirme bölmesinde karar verir; eşik, instruction, `k`,
model boyutu veya router kuralı kilitli test sonucuna bakarak değiştirilmez.
Çalışma zamanına yalnız E6 sonrası alınır.

### E2 sonucu — 28 Kasım 2026

E2, aynı 81 cevap-anahtarından bağımsız soru ve 2.990 tekilleştirilmiş context
chunk üzerinde tamamlandı. Qwen3-Embedding-4B dense retrieval, en iyi
lexical kol olan contextual-BM25'e karşı Recall@3'ü `0,5309`dan `0,7284`e
yükseltti. Dense temsil içinde ham metin R@1 (`0,4444`) ve MRR@3 (`0,5658`)
açısından çok az daha iyi; yapısal dense ise R@3'te (`0,7284`e karşı `0,7160`)
yalnız bir net ek isabet sağladı. Bu nedenle dense yol E3 hibrit deneyine aday
oldu; ham/yapısal dense seçimi ve runtime kabulü kilitli değerlendirme öncesi
yapılmayacaktır. Ayrıntı:
[aktif 81 contextual dense ablation raporu](../reports/tarih-rag-aktif81-contextual-dense-ablasyonu-2026-11-28.md).

### E2.1 sonucu — model boyutu ve gecikme — 28 Kasım 2026

Aynı aktif 81 soru, 2.990 chunk ve cevap-anahtarsız sözleşmede Qwen 4B,
Qwen 0.6B, BGE-M3 ve contextual-BM25 tekrar karşılaştırıldı. Qwen 4B R@3'te
`0,7160` ile kalite lideridir; BGE-M3 `0,6173`, Qwen 0.6B `0,5556` ve BM25
`0,5309` aldı. T4 sıcak p95 sırasıyla `246,85`, `37,91`, `69,31` ve
`65,31 ms` oldu. Qwen 0.6B, 4B'nin kaliteyi koruyan küçük alternatifi değil;
BGE-M3 ise dinamik yol için hız/kalite adayıdır.

Bu sonuç, sabit deneme sorularında retrieval çalıştırmak için gerekçe değildir:
oradaki ürün yolu checksum bağlı kanıt demeti lookup'ıdır. Dinamik yol için
runtime varsayılanı da bu geliştirme setiyle seçilmez; kilitli set ve hedef
bilgisayarda router ablation'ı gerekir. Ayrıntılı karar ve doğrulanmış çıktı:
[gecikme ve kalite iyileştirme planı](tarih-rag-gecikme-ve-kalite-iyilestirme-plani.md).

### E1 sonucu — 28 Kasım 2026

E1 aynı 81 gerçek kaynak-kartı bağlı soruda çalıştırıldı. Soru + şıklar ile
bağlam-parçası BM25 için yapısal temsil, Recall@3'ü `0,6667`den `0,6914`e ve
MRR@3'ü `0,5103`ten `0,5391`e yükseltti; p95 `8,96 ms`den `10,78 ms`ye çıktı.
Bu, yalnız kaynakta bulunan bölüm/alt başlık bağlamının faydalı bir lexical
sinyal olduğunu gösterir. Sonuç runtime kabulü değildir; araştırma adayı E2
dense deneyinde korunacaktır. Ayrıntı:
[yapısal bağlam BM25 ablation'ı](../reports/tarih-rag-yapisal-baglam-bm25-ablasyonu-2026-11-28.md).

## Gecikme sözleşmesi

- Sabit soru yolu: retrieval yapılmaz; kanıt demeti lookup ve arayüz hazırlığı
  için yerel p95 hedefi `50 ms`dir.
- Dinamik keşif: contextual-BM25 her sorguda çalışır. Küçük dense model ikinci
  kanal olarak ölçülür; model yükleme sorgu yolunda olamaz.
- Rerank/geç etkileşim yalnız router seçerse çalışır. Eşik seçimi ortalama
  süreye göre değil bütün dinamik sorguların p95 gecikmesine göre yapılır.
- LLM yalnız seçilmiş en çok dört kanıt kartını görür. Top-20 aday havuzu
  retrieval kalitesini ölçmek için kullanılabilir; bu yirmi parça üretici
  modele verilmez.

## Şimdilik yapılmayacaklar

- Tüm kitaptan LLM ile otomatik GraphRAG topluluk özeti üretmek;
- denetlenmemiş LLM bağlam açıklamasını kaynak alıntısı veya ilişki saymak;
- gerçek deneme sorusunun cevabını/çözümünü retrieval sorgusuna katmak;
- mevcut ölçümde zayıf kalan atom/context RRF'yi varsayılan yapmak;
- yeni bir modeli benchmark veya kilitli test olmadan ürün yoluna almak.

Bu programın ilk uygulanabilir işi E1'dir: mevcut 81 soruda, kaynak metnini
değiştirmeden yalnız yapısal indeks ön eki eklenmiş contextual-BM25 ablation'ı.
Bu deney hem hızlıdır hem de NotebookLM-benzeri bağlam anlayışının hangi
kısmının gerçekten fayda verdiğini ölçer.
