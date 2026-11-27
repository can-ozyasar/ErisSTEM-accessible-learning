# QLoRA adaptör karşılaştırması — 27 Kasım 2026

Bu kayıt, `Qwen/Qwen3-14B` temel modeli ile tamamlanmış tarih koçu LoRA
adaptörünün aynı private geliştirme bölmesindeki eşli çıkarımını kaydeder.
Eğitim veya kapalı test bu koşumda yapılmadı.

## Artefakt bütünlüğü

| Kontrol | Sonuç |
| --- | --- |
| Temel model | `Qwen/Qwen3-14B` — sabit revision `40c069…3e18` |
| Adaptör | `history-tutor-qlora-final-adapter-v1` |
| Adaptör ağırlık özeti | `05bd6e…89fd1` |
| Doğrulama | Kaggle veri kümesi, iki bağımsız yerel indirilen adaptör kopyası ve koşum raporu aynı özeti verdi. |
| Yükleme | Tesla T4 üzerinde NF4 4-bit; en yüksek ayrılmış bellek 10,10 GB |

Bu nedenle adaptörün ağırlık kaybettiği ya da temel modelle uyumsuz bir
artefakt olduğu yönünde bulgu yoktur.

## Karşılaştırma protokolü

- Private geliştirme bölmesi: 24 soru grubu, her grupta 6 koçluk durumu;
  toplam 144 örnek.
- Aynı sabit model revision'ı, greedy decoding ve `enable_thinking=false`.
- Her örnek hem temel model hem adaptör ile çalıştırıldı; aday sırası her
  çiftte değiştirildi.
- Kapalı test, cevap anahtarı ve öğrenci verisi koşuma gönderilmedi.
- Kaynak çıktı: `data/private/qlora-evaluation/paired-dev-v1-check-20261127/paired-dev-v1/report.json`
  (`SHA-256: 4bb35b…9b6b7`).

## Sonuçlar

| Ölçüm | Temel model | QLoRA adaptörü | Yorum |
| --- | ---: | ---: | --- |
| Erken cevap kalıbı | 1 / 96 | 0 / 96 | Adaptör bu yüzeysel güvenlik sinyalinde daha iyi. |
| Soru işaretiyle biten yanıt | %20,14 | %100 | Hedeflenen Sokratik biçime güçlü yakınsama. |
| Çıktı tokenı, p50 / p95 | 183 / 192 | 33 / 53 | Adaptör kısa koçluk turu üretiyor. |
| Token sınırına ulaşan yanıt | %47,22 | %0 | Temel modelin uzunluk sorunu adaptörde görülmedi. |
| Çıkarım süresi, p50 / p95 | 17,54 / 18,64 sn | 4,67 / 7,17 sn | Büyük farkin önemli bölümü daha kısa yanıt üretiminden gelir. |
| Türkçe işaretçi sezgiseli | %99,31 | %47,22 | Bu basit regex kalite ölçüsü değildir; adaptörün Türkçe doğallığı ayrı değerlendirilmelidir. |

## Karar

**Yeniden eğitim başlatılmayacak.** Ağırlıklar sağlamdır ve mevcut eşli
geliştirme değerlendirmesi, adaptörün hedeflenen kısa-Sokratik davranışta
temel modelden belirgin biçimde daha uygun olduğunu gösterir. Kaggle işçisi
bu nedenle `history-tutor-qlora-final-adapter-v1` ile çalışacak şekilde
yapılandırılmıştır.

Bu sonuç, modelin tarihsel doğruluğunu veya her koşulda güvenli öğrenci
koçluğunu kanıtlamaz. Özellikle kanıt yokken çekimser kalma önceki küçük
davranış ekranında yetersizdi; bu nedenle öğrenci akışında kaynak yoksa
deterministik `approved_source_unavailable` sınırı korunur. Kapalı test ve
kaynak-doğruluk değerlendirmesi, adaptörün canlı öğrenci üretimine alınması
için ayrı kapılardır.

## İzlenecek teknik yol

Gelecekte yeni bir adaptör adayı oluşursa önce bu karşılaştırma tekrarlanır.
Koşum süresini makul tutmak için değerlendirme betiği dört örnekli GPU batch'i
ve 80 tokenlik koçluk bütçesi kullanacak biçimde güncellenmiştir. Bu, kalite
ölçümünün kapsamını değiştirmez; yalnız seri 288 üretimden doğan gereksiz
beklemeyi azaltır.
