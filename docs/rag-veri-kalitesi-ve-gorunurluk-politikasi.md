# Kaynak tabanlı RAG için veri kalitesi ve retrieval görünürlüğü

**Durum:** genel tasarım ilkesi; yerel Tarih RAG deneyinden doğrulanmış kararlar içerir.

## Temel ayrım

Büyük belge koleksiyonlarında iki farklı problem vardır:

1. **Belge kalitesi:** bozuk OCR, görsel açıklaması, yönerge, yinelenen blok,
   kaynak dışı metin veya yetkisiz belge.
2. **Soruya yararlılık:** metin doğru ve temiz olsa bile sorunun istediği kişi,
   zaman, ilişki ya da karşılaştırma için işe yaramayabilir.

İlk problem corpus düzeyinde yönetilir. İkincisi sorgu ve kanıt iddiasına
bağlıdır. İkisini aynı sert filtreye koymak, doğru kanıtı da kaybetmenin en
yaygın nedenidir.

## Dört katmanlı model

```mermaid
flowchart TD
  A[Ham kaynak: PDF, OCR, checksum] --> B[Kanıt aday indeksi: metin, bbox, bölüm yolu]
  B --> C[Kalite ve görünürlük görünümleri: risk, kaynak türü, sürüm]
  C --> D[Soru-bağlamlı retrieval: lexical, dense, çeşitlilik]
  D --> E[İddia kapsama ve kaynak kapısı]
  E --> F[Onaylı kanıt demeti veya insufficient_evidence]
```

### Değişmez ham kaynak

Orijinal dosya, checksum, sayfa ve bbox korunur. Temizlik sonucu ham metnin
üzerine yazılmaz. Böylece sınıflandırma hatası geri alınabilir ve araştırma ile
öğrenci yolu aynı kaynak sürümüne bağlanabilir.

### Kanıt adayı indeksi

Her satır kaynak adı, checksum, sayfa, bbox, metin, bölüm/alt başlık ve
çıkarma politikasını taşır. Açıkça kanıt olmayan içerikler kaynak türü
gerekçesiyle ayrılabilir; şüpheli içerik silinmez, inceleme durumuna alınır.

### Görünürlük politikası

Görünürlük, ayrı ve sürümlü bir index view'dur. `raw`, `teacher_review` ve
`high_confidence` görünümleri aynı checksum'lı satırları farklı kurallarla
seçer. Hiçbiri kaynak gerçekliği veya tarihsel doğruluk iddiası değildir.

Bir politika öğrenci yoluna alınmadan önce aşağıdakilerin tamamı ölçülür:

| Kapı | Neden gerekli |
| --- | --- |
| Gold kanıt korunumu | filtre doğru kaynağı erişilemez yapmamalı |
| Sabit top-k retrieval | daha az aday, daha iyi retrieval anlamına gelmez |
| Yanlış bağlam / tekrar | Recall tek başına bağlam kalitesini ölçmez |
| Çekimserlik | kanıt eksikken güvenli biçimde durabilmeli |
| Sürüm, checksum ve neden kaydı | sonuç tekrar üretilebilir olmalı |

Tarih RAG'de sıkı `review_for_approval` görünümü 81 gerçek kanıttan yalnız
14'ünü koruduğu için kabul edilmedi. Bu, “daha az veri daha iyi” varsayımının
gerçek veriyle sınanması gerektiğini gösterir.

### Soru-bağlamlı kanıt seçimi

Temiz bir paragraf bile her soru için yararlı değildir. Bu yüzden asıl eleme
sorgudan sonra yapılır:

- bölüm ve alt başlıkla zenginleştirilmiş lexical ve dense aday getirme;
- kişi, kurum, yer, tarih, neden-sonuç ve karşılaştırma gibi zorunlu iddia
  alanlarına göre aday havuzunu çeşitlendirme;
- aynı iddiayı tekrar eden parçaları azaltma;
- her seçilen kartın açıkta kalan en az bir zorunlu iddiayı kapatmasını isteme;
- kaynak veya iddia eksikse yanıt üretmek yerine `insufficient_evidence`
  döndürme.

Bu katman, `manual_review` gibi corpus-geneli belirsizlik işaretlerini doğru
kanıtı silmek için değil, denetim ve seçici ikinci aşama için kullanır.

## Kalite sinyallerinin doğru kullanımı

| Sinyal | Uygun kullanım | Uygun olmayan kullanım |
| --- | --- | --- |
| OCR/görsel/yönerge riski | kaynak türü denetimi ve insan inceleme kuyruğu | doğru kanıtı ölçmeden kalıcı silme |
| `manual_review` | PDF kırpımı önceliği ve denetim kaydı | ders bilgisinin yanlış olduğu varsayımı |
| bölüm ve alt başlık | contextual retrieval arama alanı | kaynak dışı açıklama gibi öğrenciye gösterme |
| BM25/dense skoru | aday sıralama | tek başına doğruluk veya kanıt kararı |

## Genel projelere uyarlama

Bu yaklaşım ders kitabı dışında mevzuat, ürün dokümantasyonu, teknik kılavuz,
kurum içi bilgi bankası ve bilimsel literatür gibi sürümlü belgelerde de
kullanılabilir. Uyarlamada değişen şey kaynak türü politikası ve soru
parmak izidir; değişmeyen ilkeler kaynak kökeni, geri alınabilir görünürlük,
ölçülmüş gold-retention ve kanıt yetersizliğinde çekimserliktir.

## Araştırma dayanağı

Küçük parçalarda bağlamı koruma fikri, [Late Chunking](https://arxiv.org/abs/2409.04701)
ve [Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval)
çalışmalarıyla uyumludur. Ancak bağlamlı retrieval daha iyi bağlam seçildiğini
tek başına göstermez. Retrieval bağlamını kapsam, yanlış pozitif ve yanıt
sadakatiyle birlikte değerlendirme gereği [RAGChecker](https://arxiv.org/abs/2408.08067)
tarafından da vurgulanır.
