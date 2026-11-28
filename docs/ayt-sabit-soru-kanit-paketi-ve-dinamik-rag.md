# AYT sabit soru kanıt paketi ve dinamik RAG sınırı

**Durum:** yerel pilotun 81 sabit sorusu için etkin tasarım ve dinamik soru
RAG'ı için sonraki uygulama sınırı.

## Karar

Yerel pilotta kullanıcıya gösterilen 81 deneme sorusu değişmez. Bu nedenle
her soru, paket hazırlanırken doğrulanmış 1–3 kaynak kartıyla doğrudan
eşleştirilir. Öğrencinin deneme sonrası koçluk isteği `question_id` ile bu
kartlara gider; çalışma anında BM25, dense embedding, web araması veya LLM
ile kaynak seçimi yapılmaz.

Bu bir retrieval başarısı ölçümü değildir. Ürün için önceden doğrulanmış
içerik teslimidir. “Tüm kitaptan kaynak bulma” değerlendirmesi, aynı
soruların kanıt kartlarını bilmeden çalışan ayrı offline deney olarak kalır.

```mermaid
flowchart LR
    Q[Soru isteği] --> K{Paket sorusu ve geçerli kanıt demeti mi?}
    K -- Evet --> B[question_id ile checksum bağlı demet lookup]
    B --> C[En çok üç kaynak kartı]
    C --> T[Kaynaklı koçluk]
    K -- Hayır --> D[Dinamik retrieval hizmeti]
    D --> G{Kanıt yeterli mi?}
    G -- Evet --> C
    G -- Hayır --> I[insufficient_evidence]
```

## Etkin sabit soru yolu

`data/private/ayt-history-exam/ogm-ai-reviewed-local-pilot-v2.json` paketi
81 soru taşır. Her soruda en az bir `primary` kart vardır: toplam 165 kart,
81 `primary` ve 84 `context`. Demet büyüklükleri 21 soruda bir, 36 soruda iki
ve 24 soruda üç karttır. Paket SHA-256 değeri
`a36ffb0331cc42d4ad138a996cee722bec62cd73ac92bbb6093e349f2fd052e3`.

Her kartta kaynak PDF özeti, kaynak kimliği, sayfa, bbox, alıntı ve rol
vardır. `AytHistoryExamPack` kaynak kataloğu ile kart eşleşmesini denetler;
`verify_pack_sources` ise yereldeki PDF baytlarının SHA-256 değerini, sayfa
sayısını ve bbox'ın sayfada kaldığını denetler. Kaynak dosya veya paket
değişirse paket fail-closed biçimde açılmaz.

`ExamStore.coach` bu yolu artık yanıtında açıkça bildirir:

- Doğrulanmış demette `evidence_route: "preverified_bundle_lookup"` ve
  `retrieval_performed: false` döner.
- Demet yoksa `evidence_route: "insufficient_evidence"` döner. Sabit sınav
  sorusu sessizce kitaptan aramaya düşmez.

Bu yol aktif sınav sırasında kaynak veya cevabı göstermez. Sadece deneme
tamamlandıktan sonra, yanlış cevap için iki aşamalı kaynaklı koçlukta kullanılır.

## Hile ve leakage sınırı

Demeti cevap anahtarından veya çözüm metninden çalışma anında seçmek leakage
olur. Mevcut pakette kartlar, soru paketi oluşturulurken kaynak konumu olarak
saklanır; request-time seçiminde cevap anahtarı sorgulanmaz. Bununla birlikte
sabit paket üzerinden elde edilen kaynak kapsaması, genel RAG Recall@k olarak
raporlanmaz.

Offline retrieval deneyinde soru kökü ve şıklar sorgu olur; cevap anahtarı,
çözüm, `primary` etiketi, bbox ve kanıt kartları retrieval girdisine girmez.
Sonuçlar yalnız kaynak konumlandırma vekili olarak raporlanır. Böylece
“ürün içeriği hazır” sonucu ile “yeni bir soruda kaynak arama gücü” sonucu
ayrışır.

## Dinamik soru yolu

Kullanıcının serbest yazdığı, düzenlediği veya paket kimliği olmayan soru
ayrı bir endpoint üzerinden gelecektir. İlk sürümde:

1. Soru metniyle structural BM25 çalışır.
2. Belirsizlik sinyali yüksekse bellekte hazır dense worker çağrılır.
3. En fazla dört kart, iddia kapsama kapısından geçerse koça verilir.
4. Kanıt eksikse sistem yanıt üretmek yerine `insufficient_evidence` döner.

Bu endpoint sabit deneme yoluna bağlanmayacak; kaynak, model ve corpus
checksum'ları sorgu günlüğüne yazılacaktır. Böylece dinamik RAG değişirse
sabit 81 sorunun kaynaklı koçluğu değişmez.

## Ölçüm ve ürün kararı

Sabit soru lookup'ı için retrieval p95 ölçülmez; bellek içi kimlik eşlemesi
ve küçük kart serileştirmesi ölçülür. Dinamik yol için model kalitesi ve
gecikmesi ayrı raporlanır. Son kararlar ve son ablation sonuçları
[gecikme ve kalite raporunda](tarih-rag-gecikme-ve-kalite-iyilestirme-plani.md)
bulunur.
