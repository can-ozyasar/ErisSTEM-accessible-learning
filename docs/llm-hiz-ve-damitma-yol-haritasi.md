# LLM hız ve damıtma yol haritası

Bu çalışma, mevcut `Qwen3-14B + tarih-koçu LoRA` adaptörünü korurken daha
hızlı bir aday üretmek içindir. Hedef, model boyutunu küçültmek uğruna koçluk
davranışını, kaynak sınırını veya erken cevap ifşası korumasını kaybetmek
değildir.

## Başlangıç noktası

Mevcut adaptör, temel modele karşı 144 örneklik eşli geliştirme koşumunda daha
kısa ve soru odaklı çıktı üretti. Ayrıntılar
[QLoRA karşılaştırma raporunda](../reports/qlora-adaptor-karsilastirma-2026-11-27.md)
bulunur. Bu adaptör öğretmen modeldir; yeni eğitim onun yerine değil, ancak
ölçülmüş bir öğrenci aday üstün gelirse yapılır.

## Karar sırası

```mermaid
flowchart TD
    A[14B + LoRA öğretmen] --> B[Servis benchmarkı]
    B --> C{4-bit sürüm kalite ve güvenlik kapılarını geçiyor mu?}
    C -->|Evet| D[NF4 14B öğretmeni kullan]
    C -->|Hayır| E[FP16 / mevcut güvenli yol]
    D --> F[Öğretmen-öğrenci veri üretimi]
    E --> F
    F --> G[4B veya 8B öğrenci LoRA]
    G --> H{Kapalı değerlendirmede kalite korunuyor ve gecikme düşüyor mu?}
    H -->|Evet| I[Öğrenciyi varsayılan, öğretmeni geri dönüş yolu yap]
    H -->|Hayır| J[Öğretmeni koru; veriyi veya hedefi iyileştir]
    I --> K[Kalıcı GPU varsa speculative decoding ve vLLM benchmarkı]
```

## Faz 1 — Ölçüm altyapısı

Önce aynı private geliştirme bölmesinde aşağıdaki adaylar karşılaştırılır:

| Aday | Amaç |
| --- | --- |
| 14B + LoRA, mevcut yükleme | Referans |
| 14B + LoRA, NF4 4-bit | Bellek ve gecikme optimizasyonu |
| 4B/8B öğrenci + LoRA | Damıtmanın gerçek hız adayı |

Her aday için aynı sabit revision, aynı tokenizer, aynı greedy decode ve en
fazla 80 yeni token kullanılır. Kaydedilecek metrikler: ilk token süresi,
tam yanıt süresi, token/saniye, GPU belleği, token sınırına ulaşma, erken
cevap ifşası, Sokratik soru oranı, kanıtsız durumda çekimser kalma, kaynak
dışı iddia ve yanlış kaynak atfıdır.

Bir aday, kritik güvenlik metriklerinden herhangi birinde sıfır olması gereken
oranı bozarsa hız kazancı ne olursa olsun elenir. Sonuçlar yalnız geliştirme
verisine göre karar vermez; kapalı test bir kez, model seçimi kilitlendikten
sonra kullanılır.

## Faz 2 — Önce servis optimizasyonu

1. **NF4 4-bit yükleme:** Temel model `BitsAndBytesConfig` ile NF4 olarak
   yüklenir, LoRA adaptörü bunun üstüne eklenir. Bu, model davranışını yeniden
   öğretmez; aynı ağırlıkları daha az GPU belleğiyle sunmayı dener.
2. **Kısa üretim bütçesi:** Mevcut adaptörün p95 çıktısı 53 token olduğundan
   80 token sınırı ölçülmüş bir üst sınırdır. Gereksiz uzun yanıtı ve gecikmeyi
   azaltır.
3. **Kalıcı işçi ve akış:** Kaggle işçisi modeli bir kez yükler. İlk token
   gelir gelmez istemciye iletmek, algılanan gecikmeyi azaltır; toplam üretim
   kalitesini değiştirmez.

4-bit nicemleme için Transformers/bitsandbytes desteği resmi olarak
mevcuttur. [Hugging Face dokümantasyonu](https://huggingface.co/docs/bitsandbytes/quickstart)
ve [nicemleme genel bakışı](https://huggingface.co/docs/transformers/quantization/overview)
uygulama ayrıntılarını açıklar.

## Faz 3 — Öğretmen–öğrenci damıtma

14B adaptör öğretmen, 4B veya 8B açık-ağırlıklı öğrenci model adayına yalnız
izinli ve kaynak-bağlı koçluk girdileri için kısa hedef yanıt üretir. Kapalı
test, cevap anahtarı, ham PDF ve öğrenci verisi eğitim paketine girmez.

Eğitim örneği şu bileşenleri taşır:

- kaynak kimliği ve kısa onaylı kanıt bağlamı,
- öğrenci durumu,
- öğretmenin kısa hedef koçluk yanıtı,
- kanıt yoksa açık çekimser kalma hedefi,
- erken cevap ifşası veya uydurma kaynak içeren reddedilmiş adaylar.

İlk deney, gizli düşünce zinciri toplamadan **sequence-level instruction
distillation + LoRA** olur. İkinci aşamada ancak güvenilir tercih çiftleri
oluşursa reddedilmiş adaylara karşı tercih eğitimi değerlendirilir. Bu, daha
küçük modelin öğretmen biçimini öğrenmesini sağlar; “küçük model her durumda
daha akıllıdır” varsayımı yapılmaz.

Bu yaklaşım, küçük modellerin öğretmen tarafından sağlanan ara öğretim
sinyalleriyle daha az veri kullanarak güçlenebileceğini gösteren
[Distilling Step-by-Step](https://aclanthology.org/2023.findings-acl.507.pdf)
çalışmasıyla uyumludur. Projede öğretim sinyali, gizli muhakeme yerine
gözden geçirilebilir kısa koçluk çıktısıdır.

## Faz 4 — İleri çıkarım optimizasyonu

**Speculative decoding**, küçük taslak modelin önerdiği tokenları 14B
öğretmenin doğrulamasıyla hızlandırır. Uyumlu taslak model ve yüksek kabul
oranı varsa hedef modelin üretim dağılımını değiştirmeden hız kazandırabilir;
aksi halde ek yük getirir. Bu nedenle öğrenci model benchmarkı başarıyla
bitmeden eklenmez. Temel yöntem [Leviathan, Kalman ve Matias (ICML
2023)](https://proceedings.mlr.press/v202/leviathan23a.html) tarafından
tanımlanmıştır.

Birden çok eşzamanlı kullanıcı için kalıcı GPU sunucusunda `vLLM` ayrıca
değerlendirilir. PagedAttention ve continuous batching, tek tek Kaggle
işlerinden çok eşzamanlı isteklerde throughput sağlar. [vLLM
dokümantasyonu](https://docs.vllm.ai/en/latest/) bu mekanizmaları açıklar.
Kaggle'ın geçici işçi modeli bu faz için nihai dağıtım ortamı değildir.

## Başarı ölçütü

Öğrenci yalnız şu koşullar birlikte sağlanırsa varsayılan model olur:

1. Kritik güvenlik kapılarında öğretmenden geriye düşmez.
2. Kapalı değerlendirmede önceden kaydedilmiş kalite eşiğini karşılar.
3. p50 ve p95 gecikmesinde ölçülebilir iyileşme gösterir.
4. Ağırlık, tokenizer, temel revision ve veri manifestleri yeniden üretilebilir
   biçimde sürümlenir.

Bu süreç CV için de yalnız “fine-tuning yaptım” değil; **ölçümlü
öğretmen–öğrenci damıtma, nicemleme, güvenlik kapıları ve gecikme optimizasyonu
tasarladım** demeyi sağlar.
