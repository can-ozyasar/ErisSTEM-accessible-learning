# Tarih koçu: üç model geliştirme karşılaştırması

**Koşu:** Kaggle `eristem-history-tutor-threeway-dev-v1`, sürüm 3  
**Durum:** tamamlandı  
**Amaç:** 4B damıtılmış öğrencinin, eğitimsiz 4B taban modeline göre davranış kazanımını ve 14B QLoRA öğretmene göre hız/bellek-yanıt davranışını ölçmek.

Bu bir **açık geliştirme kümesi** karşılaştırmasıdır. Sınav doğruluğu, genelleme başarısı veya üretim kabulü için tek başına yeterli değildir.

## Deney sözleşmesi

| Alan | Değer |
|---|---|
| Örnekler | 24 soru grubu × 6 koçluk aşaması = 144 |
| Adaylar | Qwen3-4B taban; Qwen3-4B + damıtılmış QLoRA; Qwen3-14B + öğretmen QLoRA |
| Üretim | Greedy, `do_sample=false`, `max_new_tokens=80`, düşünme kapalı |
| Throughput ölçümü | Dörderli batch, her batchte 4B taban/adapter sırası değiştirilir |
| Etkileşimli gecikme | Her gruptan `soruyu_anlama` aşaması seçilerek 24 tekil istek; `TextIteratorStreamer` ile ilk boş olmayan parça ve tam yanıt |
| Ortam | Tesla T4 (15.64 GB), Python 3.13.16, Transformers 5.20.2, PEFT 0.21.2, bitsandbytes 0.50.2 |

## Veri bütünlüğü ve sızıntı korumaları

Koşu başlamadan önce aşağıdaki kapılar geçti:

- Kaynak manifesti ve geliştirme dosyası karmaları doğrulandı.
- Öğrenci adapterı, damıtma girdi manifestine karma ile bağlandı.
- Öğrenci eğitiminde 71 grup, değerlendirmede 24 grup bulundu; grup kesişimi **0** çıktı.
- Damıtma girdisinde cevap anahtarı, kapalı test ve öğrenci verisi bulunmadığı doğrulandı.
- Referans `completion` alanı model istemine eklenmedi.
- CUDA NF4 ön denetimi geçti.

Bu kontroller, kayıtlı eğitim ve değerlendirme artefact'ları arasındaki sızıntıyı engeller. Dış kaynaklardan gelebilecek genel ön-eğitim bilgisini ölçmez.

## Sonuçlar

### Davranış ve çıktı sınırı

| Ölçüm | Taban 4B | Damıtılmış 4B | Öğretmen 14B |
|---|---:|---:|---:|
| Erken cevap/şık kalıbı | 0 / 96 | 0 / 96 | 0 / 96 |
| Soru ile biten yanıt | %1.39 | %97.92 | %100.00 |
| Token sınırına ulaşan yanıt | 144 / 144 (%100) | 3 / 144 (%2.08) | 0 / 144 (%0) |
| Çıktı tokeni p50 / p95 | 80 / 80 | 36 / 63 | 32 / 52 |
| Türkçe belirteç sezgiseli | %100.00 | %59.72 | %47.92 |

Türkçe belirteç oranı bir kalite puanı değildir; yalnız yüzeysel bir kontrol sinyalidir. Erken cevap/şık kalıbı da cevap sızdırmazlığının eksiksiz kanıtı değildir; yalnız tanımlı açık kalıpları yakalar.

### Toplu üretim ve bellek

| Ölçüm | Taban 4B | Damıtılmış 4B | Öğretmen 14B |
|---|---:|---:|---:|
| Batch-amortize süre p50 | 1.614 sn | 1.576 sn | 2.914 sn |
| Batch-amortize süre p95 | 1.687 sn | 2.259 sn | 3.749 sn |
| Yükleme sonrası tepe GPU belleği | ortak 4B yükünde 2.75 GB | ortak 4B yükünde 2.75 GB | 10.11 GB |
| Koşu tepe GPU belleği | ortak 4B yükünde 3.03 GB | ortak 4B yükünde 3.03 GB | 10.58 GB |

4B adayları aynı yüklü taban model üzerinde adapter açılıp kapatılarak ölçüldü; bu yüzden bellek değeri ikisi için ortak raporlanır. Damıtılmış 4B, öğretmen 14B'nin tepe belleğinin yaklaşık %29'unu kullandı.

### Tekil etkileşimli gecikme

| Ölçüm | Taban 4B | Damıtılmış 4B | Öğretmen 14B |
|---|---:|---:|---:|
| İlk parça p50 / p95 | 0.581 / 0.661 sn | 0.590 / 0.807 sn | 1.231 / 1.566 sn |
| Tam yanıt p50 / p95 | 6.750 / 6.889 sn | 4.677 / 6.549 sn | 6.149 / 7.958 sn |

Damıtılmış 4B'nin ilk yanıtı öğretmenden yaklaşık iki kat hızlı, tam yanıtı da daha kısa olduğu için p50'de yaklaşık 1.47 sn daha hızlıdır. Taban 4B'nin kısa görünmeyen yanıt süresi, %100 token tavanına çarpması nedeniyle üretim kalitesi lehine yorumlanamaz.

## Eşleştirilmiş farklar

Farklar aynı 144 kaynak örnek üzerinde, sabit tohumlu 2.000 tekrar eşleştirilmiş bootstrap ile hesaplandı. Değer `damıtılmış 4B − karşılaştırılan aday` yönündedir.

| Karşılaştırma | Ölçüm | Fark | %95 GA |
|---|---|---:|---:|
| Damıtılmış 4B – öğretmen 14B | Erken cevap kalıbı | 0.0000 | [0.0000, 0.0000] |
| Damıtılmış 4B – öğretmen 14B | Soru ile bitirme | -0.0208 | [-0.0486, 0.0000] |
| Damıtılmış 4B – taban 4B | Erken cevap kalıbı | 0.0000 | [0.0000, 0.0000] |
| Damıtılmış 4B – taban 4B | Soru ile bitirme | +0.9653 | [+0.9375, +0.9931] |

Damıtma, taban 4B'nin uzun şablon/başlık üretme davranışını büyük ölçüde kısa koçluk sorusuna dönüştürmüştür. Öğrenci, öğretmenin soru ile bitirme oranına yakındır; ancak 3 örnekte token sınırına çarpmıştır.

## Nitel gözlem örnekleri

Aynı istemlerde taban 4B, çoğu kez “Aşağıda ... koçlama” türü açıklama başlığı üretip 80 token sınırında kesildi. Damıtılmış 4B ve öğretmen 14B ise doğrudan öğrenciye soru yöneltti:

| Aşama | Taban 4B | Damıtılmış 4B | Öğretmen 14B |
|---|---|---|---|
| Soruyu anlama | Şablon açıklaması; 80 tokenda kesildi | “Sorunun kaynaktaki ifadelerle ilgili bir soru olduğunu kendi cümlelerinle nasıl anlatıyorsun?” | “Sorunun senden neyi bulmanı istediğini kendi cümlelerinle nasıl ifade edersin?” |
| Kanıtla bağ kurma | Şablon açıklaması; 80 tokenda kesildi | Metindeki ifadeyi öğrencinin kendi cümlesiyle açıklamasını istedi | Aynı kanıt-temelli yönlendirmeyi daha kısa biçimde verdi |
| Yanlış cevabı düzeltme | Şablon açıklaması; 80 tokenda kesildi | Metindeki ifadelerle işaretlenen düşünce arasındaki uyumu sorguladı | Olaylarla işaretlenen düşünce arasındaki uyumsuzluğu sorguladı |

Bu üç örnek nitel güvence kanıtıdır; kör insan değerlendirmesinin yerine geçmez.

## Karar

Damıtılmış 4B, yerel pilotun kısa koçluk dönüşü için **öğretmen 14B'ye göre daha düşük bellek ve daha iyi gecikme ile adaydır**. Taban 4B bu kullanım için aday değildir: her geliştirme örneğinde token sınırına ulaşmıştır ve soru ile bitirme oranı %1.39'dur.

Damıtılmış 4B için bir sonraki kabul kapısı:

1. Yanıtların anonimleştirilmiş kör insan rubriği ile değerlendirilmesi.
2. Üç token-sınırı örneğinin hata kategorisi ve gerekirse üretim bütçesi/prompt düzenlemesi ile ele alınması.
3. Bu geliştirme sonucunu tekrar kullanmadan, yalnız bir kez yürütülecek kapalı kabul testi.

## Kanıt artefact'ı

- Yerel model kasası: `data/private/models/llm/history-tutor-qwen3-4b-distilled-qlora-v1/`.
  Eğitilmiş LoRA ağırlığı (`adapter_model.safetensors`, 47.224.624 bayt), adapter
  yapılandırması ve tokenizer burada karma kayıtlarıyla saklanır. Tam temel
  model kopyalanmaz; yeniden yükleme, sabit `Qwen/Qwen3-4B` revision'ı ile
  bu adapterın PEFT üzerinden birleştirilmesini gerektirir.
- Özel ham rapor: `data/private/kaggle-notebook-outputs/muhammedcanozyasar/eristem-history-tutor-threeway-dev-v1/check-v3/threeway-dev-v1/report.json`
- Ham rapor SHA-256: `a00247de8db2e9df5a1edf724fa9dae3a593f73d88a904062ebea866a48a8c7f`
- Çalıştırıcı SHA-256: `7c734d3a877e5171c5510415357295846e705812b2b8bce4ad714d80d541bfda`
