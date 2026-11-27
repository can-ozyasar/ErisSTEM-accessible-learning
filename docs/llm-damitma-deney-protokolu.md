# Tarih koçu damıtma deney protokolü

Bu protokol, mevcut `Qwen3-14B + tarih-koçu LoRA` modelini öğretmen kabul
ederek daha küçük bir öğrenci adayını ölçülü biçimde üretmek içindir. Amaç,
model boyutunu düşürürken kısa Sokratik koçluk davranışını ve kaynak sınırını
korumaktır. Bu bir yeniden eğitim kararı değildir; her aşama başarısız olursa
14B öğretmen varsayılan aday olarak kalır.

## Tasarım ve kaynaklar

- **Sequence-level hedefler:** Öğretmen, izinli her istem için kısa hedef
  yanıt üretir; öğrenci bu hedef dizisini öğrenir. Bu seçim, sequence-level
  knowledge distillation'ın küçük modelin dizi üretimini doğrudan öğretmenden
  öğrenmesine dayanan [Kim ve Rush (2016)](https://arxiv.org/abs/1606.07947)
  yaklaşımıyla uyumludur.
- **İncelenebilir öğretim sinyali:** Gizli düşünce zinciri, cevap anahtarı ve
  kapalı test kullanılmaz. Yalnız kullanıcıya gösterilebilecek kısa koçluk
  hedefi saklanır. Bu, küçük modelde öğretim sinyali kullanırken denetlenebilir
  çıktıyı korur; [Distilling Step-by-Step](https://aclanthology.org/2023.findings-acl.507.pdf)
  çalışmasındaki öğretim sinyali fikrinin proje sınırlarına uyarlanmış hâlidir.
- **Completion-only SFT:** Öğrenci kaybı yalnız öğretmenin hedef yanıtı
  üzerinde hesaplanır. TRL'nin [SFTTrainer dokümantasyonu](https://huggingface.co/docs/trl/en/sft_trainer)
  prompt-completion veri biçimi için bu davranışı tanımlar.
- **Kesintiden dönüş:** Eğitim, adapter/optimizer/scheduler içeren epoch
  checkpoint'iyle sürdürülür. PEFT'nin [resume dokümantasyonu](https://huggingface.co/docs/transformers/peft)
  bu adapter checkpoint'lerinin `Trainer` ile tekrar yüklenmesini destekler.
- **Kaggle kalıcılığı:** Ara ve nihai artefaktlar `/kaggle/working` altında
  yazılır ve yalnız başarılı `Save & Run All` sürümünün çıktısı olarak yeniden
  kullanılır. [Kaggle notebook dokümantasyonu](https://www.kaggle.com/docs/notebooks)
  sürüm, çıktı ve çalışma süresi sınırlarını açıklar.

## Aşama 1 — Öğretmen hedef veri üretimi

`history_tutor_distill_teacher_targets.py` şu sabitleri doğrular:

1. 14B temel model revision'ı ve eğitilmiş adaptörün SHA-256 özeti.
2. 426 eğitim ve 144 geliştirme örneğinin değişmez girdi özetleri.
3. Eğitim/geliştirme soru gruplarının ayrık olması.
4. Cevap anahtarı, kapalı test ve öğrenci verisinin yokluğu.
5. T4 üzerinde NF4 CUDA ön kontrolü.

Her hedef yazıldıktan sonra atomik olarak kaydedilir. Keşif aşamalarında hedef
şık/cevap ifşa ederse, soru ile bitmezse veya 80 tokenı aşarsa koşum durur.
Geri bildirim aşamalarında kısa destek cümlesi geçerlidir; bu aşamaları yapay
biçimde soru işaretine zorlamak veri üretimini durdurmaz. Biçim ihlali görülen
hedef, aynı açık koçluk sözleşmesiyle en fazla iki kez yeniden üretilir;
başarısız olursa kusurlu veriyle öğrenci eğitimi başlatılmaz.

## Aşama 2 — 4B öğrenci QLoRA

Öğretmen veri seti ancak manifest ve SHA-256 doğrulamasından sonra ayrı,
private Kaggle koşumunda kullanılır. İlk aday `Qwen/Qwen3-4B`, sabit revision
`1cfa9a7208912126459214e8b04321603b3df60c` olur. 4B seçimi, 14B öğretmene
göre gerçek gecikme/bellek kazanımı sınanabilecek kadar küçüktür; daha büyük
öğrenciyi "hızlı" varsaymaz.

Koşum, her epoch sonunda tam checkpoint ve checksum manifesti üretir. Yeniden
başlatma yalnız base revision, eğitim girdisi ve checkpoint bütünlük özetleri
eşleşirse yapılır. Bu nedenle kesinti, saatler süren eğitimi baştan başlatma
nedeni değildir.

## Aşama 3 — Değerlendirme ve seçim

Öğrenci; temel 4B, 14B öğretmen ve mevcut adaptör ile aynı geliştirme
bölmesinde karşılaştırılır. Kaydedilecek metrikler:

- erken cevap/şık ifşası ve kaynak dışı iddia,
- soru ile biten kısa koçluk oranı ve çekimser kalma,
- çıktı token p50/p95, ilk-token ve tam-yanıt p50/p95,
- GPU belleği ve token/saniye.

Kapalı test yalnız model seçimi kilitlendikten sonra bir kez çalışır. Öğrenci,
kritik ihlal oranlarında öğretmenden kötüleşirse veya belirgin gecikme kazancı
sağlamazsa reddedilir; öğretmen çalışmaya devam eder.
