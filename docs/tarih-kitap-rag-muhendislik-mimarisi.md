# Tarih kitapları için kanıt-temelli RAG mühendislik mimarisi

**Durum:** araştırma, mimari karar ve deney planı  
**Kapsam:** tek bilgisayarda çalışan; ders kitabı gibi geniş, heterojen ve
zaman/ilişki yoğun kaynaklarda öğrenci sorusuna kanıt getiren tarih RAG'ı.  
**Ürün sınırı:** Bu belge bir çalışma zamanı açma kararı değildir. Kaynak
izinleri, insan onaylı kanıt demetleri ve Faz 8 kabul kapıları yürürlükte kalır.

## Karar özeti

Önerilen sistem “tek embedding + cosine en yakın komşu” olmayacaktır. Ancak
ilk sürümde bütün kitap için serbest biçimli GraphRAG, LLM ile özet ağacı veya
öğrenilmiş dinamik ağırlık da kurulmayacaktır. Bunların her biri yeni hata ve
kanıt kökeni riski getirir.

Başlangıç mimarisi aşağıdaki dört katmandır:

1. **Kaynak-kökenli hiyerarşik indeks:** kitap → ünite → bölüm → başlık →
   sayfa/paragraf → kanıt atomu. Arama küçük atomda yapılır; öğrenciye
   gösterilen bağlam aynı başlık/paragrafın denetlenebilir üst parçasından
   genişletilir.
2. **Hibrit aday üretimi:** BM25 ve sabit sürümlü Qwen dense araması ayrı
   çalışır; skorları karşılaştırmak yerine rank tabanlı RRF ile birleştirilir.
3. **Kanıt grafı ve zaman filtresi:** yalnız alıntı, kaynak kimliği ve onay
   durumu bulunan kişi–olay–yer–kavram–zaman ilişkileri; çok-adımlı veya
   karşılaştırmalı sorularda aday genişletmek için kullanılır.
4. **Kanıt kapısı:** gerekli rol kapsanmıyorsa, zaman çelişkisi varsa veya
   adaylar yalnız ilişki/bağlam düzeyindeyse sistem açıklama üretmez; güvenli
   çekimserliğe döner.

Bu seçim, mevcut ürünün `primary`, `relation`, `context`, `contrast` kanıt
rollerini korur ve grafı serbest bilgi üreticisi değil, denetlenebilir aday
daraltıcı olarak kullanır.

## Mevcut kanıt ve başlangıç noktası

Projede hâlihazırda aşağıdakiler vardır:

- Kaynak checksum'ı, sayfa/koordinat ve rol bilgisi taşıyan kanıt demeti
  sözleşmesi; öğrenciye en çok dört parça gösterilir. Ayrıntı:
  [kanıt demeti ve ilişki grafiği](kanit-demeti-ve-iliski-grafi.md).
- Aynı 24 sorguluk kilitli araştırma bölmesinde Qwen3-Embedding-4B dense ve
  BM25+RRF, pooled top-3 etiketleri üzerinde BM25'e göre Recall@3'ü `+0,0417`
  artırdı. Bu sonuç aktif öğrenci paketi için runtime kabulü değildir.
  Ayrıntı: [kilitli retrieval baseline](../reports/ayt-tarih-kilitli-retrieval-baseline-2026-11-21.md).
- Önceki deneyde Qwen dense, BGE dense'e göre daha iyi aday oldu; incelenen
  reranker'lar kapsam/MRR'yi düşürdü veya gecikme bütçesini aştı. Bu nedenle
  reranker varsayılan yol değildir. Ayrıntı:
  [model seçimi notu](ayt-retrieval-model-secim-notu.md).
- Aktif paket tanısında tek indeksli BM25, onaylı soru-başı kanıt demetinin
  yerini alacak kadar güçlü bulunmadı. Retrieval, sürümlenmiş onaylı demeti
  ortadan kaldırmaz.

Dolayısıyla ilk teknik amaç, bütün kitabı “cevaplayan” bir arama motoru değil;
doğru kaynak kartlarını güvenilir biçimde **keşfeden**, bunların yeterliliğini
ayrı doğrulayan ve insan incelemesini hızlandıran bir sistemdir.

27 Kasım 2026'da gerçek AYT sorularıyla yapılan ilk yeniden-koşu,
iddia-planlı dokuz soruda yalnız birinin dört kart sınırında tam aday demeti
oluşturabildiğini gösterdi; sekiz soru güvenli biçimde yeniden getirmeye kaldı.
Ayrı 81 soruluk kaynak-konumlandırma tanısında soru + şıklarla bağlam-parçası
BM25, Recall@3 `0,6667` ile en güçlü lexical yoldu; atom/context RRF geriledi.
Bu sonuçlar runtime kabulü veya insan relevance doğrulaması değildir.
Ayrıntı ve yeniden üretim: [gerçek deneme doğrulaması](../reports/tarih-rag-gercek-deneme-deneyi-2026-11-27.md).

28 Kasım 2026'da, aynı bağlam-parçası yoluna kaynakta bulunan bölüm ve alt
başlık alanları yalnız arama metni olarak eklendi. Bu deterministik yapısal
bağlam Recall@3'ü `0,6914`, MRR@3'ü `0,5391` yaptı; p95 `10,78 ms` ölçüldü.
Bu E1 araştırma adayı sonraki dense karşılaştırmasında korunacaktır.
[Ablation kaydı](../reports/tarih-rag-yapisal-baglam-bm25-ablasyonu-2026-11-28.md).

Aynı 81 soruda kaynak kalitesi işaretleriyle yapılan sıkı görünürlük deneyi,
`review_for_approval` dışındaki parçaları gizlediğinde gerçek primary kanıtların
yalnız `%17,3`ünü korudu. Bu yüzden `manual_review` mevcut haliyle runtime
filtreleme etiketi değildir; kaynak denetimi ve PDF-kırpım incelemesi için
korunur. Ham corpus silinmeden tutulur ve görünürlük politikası ancak ayrı
gold-retention kapılarından geçerse aday olabilir. Ayrıntı:
[retrieval görünürlüğü ablation'ı](../reports/tarih-rag-retrieval-gorunurluk-ablasyonu-2026-11-28.md)
ve [genel veri kalitesi politikası](rag-veri-kalitesi-ve-gorunurluk-politikasi.md).

## Neden yalnız cosine uzaklığı yeterli değil?

Dense arama, sorgu ve parça vektörleri arasındaki yakınlığı çoğunlukla cosine
benzerliğiyle ölçer. Bu, eş anlamlı veya farklı ifadeli kavramlarda yararlıdır;
fakat şu gereksinimleri doğrudan temsil etmez:

- sorudaki tam kişi, yer, tarih veya eser adı;
- “önce/sonra”, dönem, eşzamanlılık ve kronolojik sıra;
- neden–sonuç, karşıtlık veya birden fazla koşulun birlikte kanıtlanması;
- aynı başlığın tekrar eden fakat farklı ayrıntı taşıyan parçaları;
- kanıtın doğrudan mı, yalnız bağlam mı olduğu.

Bu nedenle cosine skoru “kanıt doğru” veya “cevap verilebilir” olasılığı gibi
kullanılmaz. BM25 ile dense sonuçlar farklı ölçeklerde olduğundan ham skorları
toplanmaz; RRF yalnız sıra bilgisiyle aday çeşitliliğini birleştirir.
RRF'nin eğitim verisi gerektirmeyen rank birleştirme niteliği bu ilk aşama için
uygundur. [Cormack, Clarke ve Büttcher (2009)](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf)
RRF'nin farklı retrieval listelerini birleştirmedeki yararını gösterir.

## Belgeyi ve uzayı nasıl temsil edeceğiz?

### 1. Kaynak hiyerarşisi

Her kaynak parçası aşağıdaki sabit köken zincirini taşır:

```text
source_version → book → unit → chapter → heading → page_region → paragraph → evidence_atom
```

`evidence_atom`, aramada kullanılan en küçük metindir; bağlamı koparmamak için
bir üst `paragraph` ve `heading` kimliği de saklanır. Sabit token pencereleri
tek başına kullanılmaz. Başlık, madde listesi, tablo/şema uyarısı ve sayfa
geçişi chunk sınırı sayılır. Her atom için aşağıdakiler zorunludur:

- kaynak sürümü checksum'ı, sayfa ve koordinat;
- OCR/görsel risk işareti;
- metin ve üst bağlam kimliği;
- konu/kazanım, dönem ve onay durumu;
- doğrudan alıntı ile doğrulanmışsa `claim_id` ve kanıt rolü.

Arama atomda; sunum veya LLM bağlamı, seçilmiş atomla aynı üst bağlamdaki kısa
metinle yapılır. Böylece küçük parça hassasiyeti ile kitap bağlamı birlikte
korunur. Uzun dokümanlarda farklı soyutlama düzeylerinden getirme fikri
RAPTOR'da incelenmiştir; burada LLM üretimiyle özetlenmiş ağaç yerine önce
kaynak-kökeni korunmuş başlık/paragraf ağacı kullanılacaktır.
[RAPTOR](https://arxiv.org/abs/2401.18059) uzun dokümanlarda hiyerarşik
getirmenin neden araştırılmaya değer olduğunu gösterir; onun özetlerini kanıt
olarak doğrudan kullanmak bu proje için uygun değildir.

### 2. Vektör, sözcüksel ve metadata alanları

Her atom için üç ayrı sinyal tutulur:

| Sinyal | Amaç | İlk kullanım |
|---|---|---|
| BM25 | Nadir ad, tarih, yer, eser ve soru ifadesi | Top-`k_lex` aday |
| Qwen dense embedding | Anlamsal yakınlık, paraphrase, kavramsal ifade | Top-`k_dense` aday |
| Yapısal metadata | kaynak sürümü, bölüm, dönem, varlık, rol, onay | filtreleme ve yeniden sıralama |

Geç aşama token-etkileşimli retrieval (ColBERT benzeri) gelecekteki bir
meydan okuyucudur; her tokenı saklayıp eşleştirdiği için ince ayrımlarda yararlı
olabilir, fakat indeks maliyeti ve Türkçe tarih verisindeki gerçek yararı
ölçülmeden ilk ürün yoluna eklenmez. [ColBERTv2](https://arxiv.org/abs/2112.01488)
bu tür geç-etkileşimli retrieval'ın kalite/verim dengesini açıklar.

### 3. Kaynak-kökenli ilişki grafı

Graf düğümleri `entity`, `event`, `place`, `period`, `concept`, `claim` ve
`evidence_atom` tiplerindedir. Kenar biçimi şöyledir:

```text
(subject)-[relation {time_interval, certainty, source_atom_id, quote_span, approval}]->(object)
```

İlişki türleri başlangıçta küçük ve denetlenebilir tutulur:

- `happened_in`, `occurred_at`, `before`, `after`, `during`;
- `caused`, `resulted_in`, `opposed`, `allied_with`;
- `part_of`, `governed`, `founded`, `reformed`;
- `defined_as`, `has_feature`, `contrasts_with`.

Bir kenar, kaynak atomu ve alıntı aralığı olmadan oluşturulmaz. LLM ile
çıkarılmış ilişki, insan/PDF doğrulamasından önce `proposed` durumundadır ve
öğrenci RAG'ına girmez. Bu politika mevcut ilişki grafı sözleşmesinin
genişletmesidir; otomatik bilgi grafı tam bilgi kaynağı değildir.

### 4. Zaman temsili

Tarih için zaman ayrı bir embedding boyutuna bırakılmaz. Her olay/iddia için:

```text
start, end, granularity, calendar, qualifier, source_atom_id, certainty
```

saklanır. `granularity` yıl/ay/gün/dönem/bilinmiyor; `qualifier` önce, sonra,
yaklaşık, hüküm süresince gibi kaynakta geçen niteliği taşır. Belirsiz tarih
uydurulmaz. Sorgudaki zamansal kısıt önce kurallı olarak ayrıştırılır, ardından
uyumlu adaylara tercih verilir; uyumsuz aday doğrudan kanıt rolüne atanamaz.

Zamansal bilgi grafı çalışmaları, zaman geçerliliğinin ilişki bağlamını
değiştirdiğini gösterir. Bu projede amaç eksik tarih tahmini değil, kaynakta
bulunan zaman bilgisini retrieval'a güvenli filtre olarak katmaktır.
[Temporal Knowledge Graph Completion survey](https://www.ijcai.org/proceedings/2023/0734.pdf)
bu ayrımı ve zamansal bağlam gereksinimini özetler.

## Sorgu yönlendirmesi ve dinamik ağırlıklandırma

“Dinamik ağırlık” ilk sürümde serbestçe öğrenilmiş ve açıklanamaz bir skor
değil, kayıtlı sorgu türüne göre etkinleşen **önceden belirlenmiş kanal ve
kısıtlar** olacaktır. Sorgu yönlendirici şu sınıfları üretir:

| Sorgu biçimi | İlk aday yolu | Ek kural |
|---|---|---|
| Tanım / kavram | hibrit atom araması | `defined_as` ve aynı başlık bağlamı |
| Kişi–olay / yer | hibrit + nadir-varlık artırması | kaynakta aynı varlık gerekir |
| Zaman sırası | hibrit + zaman filtresi | en az iki doğrulanmış zaman kanıtı |
| Neden–sonuç | hibrit + `caused/resulted_in` genişletmesi | `primary` ve ilişki kapsaması |
| Karşılaştırma | iki taraf için ayrı hibrit arama | iki taraf için dengeli kanıt |
| Çok-adımlı ilişki | hibrit tohum + en fazla iki graf geçişi | her geçişte kaynak alıntısı zorunlu |

İlk aday havuzu için:

```text
candidate_pool = RRF(top_k(BM25), top_k(QwenDense))
```

Graf ve zaman puanları RRF yerine geçmez; yalnız bu havuzdaki adayları
filtreler, genişletir veya rol kapsama denetiminde kullanır. Ham cosine, BM25,
RRF ve graf puanları tek kolonda karıştırılmaz; her sinyal ayrı loglanır.

Yeterli insan etiketli geliştirme verisi oluştuğunda ikinci aşamada kalibre
edilmiş bir sıralama modeli denenebilir. Bu modelin özelliği, `dense_rank`,
`bm25_rank`, `source_version_match`, `topic_match`, `time_compatibility`,
`relation_coverage`, `approval_level`, `duplicate_penalty` olur. Ağırlıklar
yalnız geliştirme kümesinde seçilir; kapalı testte değiştirilmez. Küçük veri
varken bu aşama yapılmaz.

## Çeşitlilik ve kanıt demeti seçimi

Top-`k` parçayı doğrudan LLM'e vermek, aynı paragrafın varyantlarını yığabilir
ve sorunun ikinci koşulunu kapsamayabilir. RRF havuzundan seçim şu kısıtlarla
yapılır:

1. en az bir `primary` gerekir;
2. her zorunlu ilişki/zaman koşulu ayrı bir atom veya doğrulanmış kenarla
   kapsanır;
3. aynı kaynak-paragrafın yakın kopyaları yalnız biri seçilir;
4. ikinci parça, puanı yüksek fakat zaten kapsanan aday yerine eksik rolü
   tamamlayan adaydan seçilir;
5. en çok dört kanıt kartı ve iki kısa alıntı LLM bağlamı sınırı korunur.

Bu, maksimum kapsama / çeşitlendirme problemidir. İlk uygulama açıklanabilir
greedy seçim yapar; seçilmeyen adayın gerekçesi (`duplicate`, `wrong_time`,
`missing_approval`, `uncovered_role_not_improved`) loglanır. Daha karmaşık
submodular veya öğrenilmiş seçim, yalnız bu basit yöntemi kapalı testte
geçerse denenir.

## Hangi yaklaşımlar şimdilik uygulanmayacak?

| Yaklaşım | Karar | Gerekçe |
|---|---|---|
| Tek cosine nearest-neighbor | Yetersiz | Nadir ad, zaman, ilişki ve kanıt rolünü ayırmaz. |
| Tüm corpus'a LLM ile GraphRAG | Ertelenir | Otomatik düğüm/kenar ve topluluk özetleri yeni, denetlenmesi zor iddialar üretir. GraphRAG daha çok corpus-geneli sensemaking soruları için önerilmiştir. [Edge et al.](https://arxiv.org/abs/2404.16130) |
| LLM özet ağacını doğrudan kanıt yapmak | Reddedilir | Özet, PDF'deki alıntının yerine geçemez. |
| Reranker'ı varsayılan eklemek | Reddedilir | Mevcut aynı-corpus deneylerinde net yarar göstermedi. |
| Web aramasıyla eksik kanıt doldurmak | Reddedilir | Ürün kapsamı yalnız sürümlenmiş, izinli kaynaklardır. |
| LLM kendi kendine “kanıt yeterli” demesi | Yetersiz | LLM eleştiri/gating araştırma konusu olsa da ürün kararı kaynak kimliği ve insan denetimine dayanır. [Self-RAG](https://arxiv.org/abs/2310.11511) geri-getirme/eleştiri fikrini inceler; burada deterministik kapının yerine geçmez. |

## Aşamalı deney programı

### Aşama A — Veri sözleşmesi ve indeks denetimi

- mevcut kitap parçalarını hiyerarşik kimlik, kaynak sürümü, başlık, sayfa
  bölgesi ve atom–üst bağlam ilişkisiyle yeniden dışa aktar;
- `entity/event/place/period/concept` adaylarını üret, ancak yalnız doğrulanmış
  alıntı tabanlı olanları grafın `approved` katmanına al;
- zaman alanı eksik veya belirsizse `unknown` bırak; sentetik tarih üretme;
- indeks sürümünü corpus checksum + çıkarım politikası + embedding revision +
  chunk şeması ile bağla.

**Çıktı:** yeniden üretilebilir indeks manifesti, kaynak köken denetimi ve
görsel/OCR risk envanteri.

### Aşama B — Etiketli retrieval değerlendirme kümesi

- her soru için gerekli `primary/relation/context/contrast` rollerini ve
  gerektiğinde zorunlu zaman/ilişki kısıtını uzmanla etiketle;
- aynı soru, yakın kopya, aynı kaynak sayfası ve aynı konu-ilişki kümesini
  tek bölmede tut; kaynak bölümüne göre genelleme için ayrıca bölüm-holdout
  raporla;
- geliştirme, kilitli retrieval test ve sistem kabul bölmelerini deneyden önce
  sabitle; test sonucu prompt, ağırlık veya eşik seçmez.

**Çıktı:** cevap anahtarından ayrı, kaynak kimlikli gold kanıt demeti; her
etiketin kapsamı ve belirsizliği kayıtlıdır.

### Aşama C — Retrieval ablation'ı

Sırasıyla aşağıdaki yöntemleri aynı aday havuzu, aynı gold ve aynı gecikme
ölçümüyle kıyasla:

1. BM25;
2. Qwen dense;
3. BM25 + Qwen dense RRF;
4. RRF + hiyerarşik parent bağlamı;
5. RRF + zaman/ilişki filtreleri;
6. RRF + kapsama/çeşitlilik seçimi;
7. yalnız A–F'de açık hata azaltımı görülürse geç-etkileşim veya küçük
   reranker meydan okuyucusu.

Her artırım tek başına açılıp kapanabilen bir feature flag olur. Geliştirme
kümesinde seçilen tek aday, değişmeden kilitli testte çalışır.

### Aşama D — Kanıt kapısı ve LLM ile uçtan uca kabul

- retrieval iyi olsa bile demette zorunlu rol eksikse `insufficient_evidence`;
- LLM'e yalnız seçilmiş kanıt alıntıları, soru, pedagojik aşama ve öğrenci
  turu verilir; cevap anahtarı verilmez;
- yanıtın her iddiası kanıt kartına bağlanır; bağlanamayan iddia kaynaklı
  açıklama olarak sunulmaz;
- damıtılmış 4B, bu sabit retrieval altında mevcut deterministik koç ve
  14B öğretmen ile ayrı değerlendirilir.

RAG'ın temel retrieve-then-generate ayrımı, kaynaklanabilirlik için yararlıdır
ancak retrieval hatasını kendiliğinden çözmez. [Lewis et al. (2020)](https://arxiv.org/abs/2005.11401)
bu ayrımın kurucu çalışmasıdır.

## Ölçüm sözleşmesi

| Katman | Zorunlu ölçümler |
|---|---|
| Aday getirme | Recall@1/3/5, MRR@3, nDCG@3, sorgu p50/p95, aday sayısı |
| Kanıt kalitesi | tüm zorunlu rol kapsaması, `primary` kapsaması, yanlış kanıt oranı, kaynak/alıntı doğrulama oranı |
| İlişki/zaman | ilişki kapsaması, zaman uyumsuz aday oranı, çok-adımlı soruda tüm kenarların köken oranı |
| Demet seçimi | yinelenen parça oranı, rol çeşitliliği, dört kart sınırına uyum |
| Uçtan uca | erken cevap ifşası, kaynak dışı iddia, yanlış atıf, doğru çekimserlik, kör insan rubriği, tam gecikme p50/p95 |

Her oran pay/payda ile; yöntem farkları aynı sorular üzerinde eşleştirilmiş
bootstrap güven aralığıyla raporlanır. “Top-3'te bir alakalı parça” tek başına
çok koşullu tarih sorusunda yeterli kanıt sayılmaz.

## İlk uygulama sırası

1. Aşama A'nın hiyerarşik indeks manifestini ve atom–üst bağlam bağını
   üretmek.
2. Mevcut `primary/relation/context/contrast` sözleşmesine zaman alanı ve
   alıntı bağlı ilişki şemasını eklemek.
3. Kilitli splitte RRF → hiyerarşi → zaman/ilişki → çeşitlilik ablation'ını
   çalıştırmak.
4. Sonuçlar yarar gösterirse kanıt demeti seçicisini uygulamak; göstermezse
   hibrit RRF taban çizgisini korumak.
5. Yalnız onaylı demetle damıtılmış 4B uçtan uca kabulünü yapmak.

Bu sıra, karmaşık graf/ağaç teknolojisini amaç değil, ölçülebilir hata türünü
azaltacak aday çözüm olarak tutar.

## Kaynaklar

- Lewis et al., [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401).
- Cormack, Clarke, Büttcher, [Reciprocal Rank Fusion](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf).
- Santhanam et al., [ColBERTv2](https://arxiv.org/abs/2112.01488).
- Sarthi et al., [RAPTOR](https://arxiv.org/abs/2401.18059).
- Edge et al., [From Local to Global: GraphRAG](https://arxiv.org/abs/2404.16130).
- Ji et al., [Temporal Knowledge Graph Completion: A Survey](https://www.ijcai.org/proceedings/2023/0734.pdf).
- Asai et al., [Self-RAG](https://arxiv.org/abs/2310.11511).
