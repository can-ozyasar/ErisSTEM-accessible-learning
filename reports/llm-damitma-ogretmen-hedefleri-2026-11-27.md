# Damıtma öğretmen-hedef üretimi — 27 Kasım 2026

Bu kayıt, daha küçük öğrenci adayının eğitimi öncesinde tamamlanan,
çıkarım-temelli öğretmen hedefi üretimini belgeler. Eğitim yapılmadı ve kapalı
test kullanılmadı.

## Koşum kimliği

| Alan | Değer |
| --- | --- |
| Kaggle koşumu | `muhammedcanozyasar/eristem-history-tutor-distill-targets-v1`, sürüm 2 |
| Öğretmen | `Qwen/Qwen3-14B` revision `40c069…3e18` + doğrulanmış tarih-koçu LoRA |
| Öğretmen adaptörü SHA-256 | `05bd6e…89fd1` |
| Çıkarım | NF4 4-bit, fp16 hesaplama, Tesla T4 |
| Paketler | bitsandbytes `0.50.2`, PEFT `0.22.0` |
| Süre | 2.254,09 sn (yaklaşık 37,6 dk) |
| En yüksek GPU belleği | 10.300.585.984 bayt |

## Veri bütünlüğü

Öğretmenin girdisi, önceden kayıtlı answer-key-free QLoRA geliştirme
verisiydi. Eğitim ve geliştirme soru grupları ayrık kaldı; cevap anahtarı,
kapalı test ve öğrenci verisi koşuma eklenmedi.

| Bölme | Grup | Örnek | SHA-256 |
| --- | ---: | ---: | --- |
| Eğitim hedefleri | 71 | 426 | `e38c6841…46f2cf` |
| Geliştirme hedefleri | 24 | 144 | `51431f9f…1da0d` |

Çıktı manifesti, kaynak girdi manifesti ve her iki dosya özetini bağlar.
Private Kaggle veri kümesi `history-tutor-distillation-input-v1` olarak
sürümlenmiştir. Ham istemler ve hedefler bu rapora alınmamıştır.

## Davranış kapıları

- Erken koçluk aşamalarında yüzeysel cevap/şık ifşası: **0**.
- Erken koçluk aşamalarında soru ile biten hedef: **tamamı**.
- Toplam biçim yeniden denemesi: **1**.
- Boş hedef, token bütçesini aşan hedef veya hash uyuşmazlığı: **yok**.

İlk deneme 108 hedeften sonra, geç geri bildirim aşamalarına yanlışlıkla da
soru biçimi zorlandığı için durdu. Doğrulanmış 108 kayıt checksum-bağlı private
ara veri olarak taşındı; sürüm 2 kalan kayıtları tamamladı. Bu hata model veya
GPU hatası değildi ve eğitim girdisine kusurlu kayıt alınmadı.

## Karar

Öğretmen hedef verisi, 4B öğrenci QLoRA adayının eğitimi için **hazırdır**.
Bu, öğrencinin kabul edildiği anlamına gelmez. Öğrenci; temel 4B, mevcut 14B
öğretmen ve kalite/güvenlik gecikme kapılarıyla eşli geliştirme değerlendirmesi
geçmeden üründe varsayılan model olmayacaktır.
