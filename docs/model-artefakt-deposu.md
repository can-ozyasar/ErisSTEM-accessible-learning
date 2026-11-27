# Yerel model artefakt deposu

Model dosyaları Git'e girmez; `data/private/models/` altında saklanır. Her
model sürümü kendi dizininde, değişmez bir kimlik ve bütünlük manifestiyle
tutulur. Deney çıktıları ile yeniden kullanılacak artefaktlar aynı yerde
karıştırılmaz.

```text
data/private/models/
├── llm/
│   └── history-tutor-qwen3-14b-qlora-v1/
│       ├── adapter/
│       ├── tokenizer/
│       └── manifest.json
└── tts/
    └── <gelecekteki-ses-modeli-sürümü>/
        ├── weights/
        └── manifest.json
```

## LLM saklama kuralı

Bir PEFT/LoRA adaptörü tam model değildir. Yeniden üretim için üç unsur
birlikte korunur:

1. `adapter_model.safetensors` ve `adapter_config.json`.
2. Eğitimin kullandığı tokenizer ve chat template.
3. Temel modelin kimliği ve sabit revision'ı.

`history-tutor-qwen3-14b-qlora-v1` için temel model
`Qwen/Qwen3-14B@40c069824f4251a91eefaf281ebe4c544efd3e18`'dir. Bu proje
diskinde tam temel model anlık görüntüsü yoktur; mevcut boş alan bunu güvenli
biçimde saklamak için yeterli değildir. Daha geniş bir diske tam snapshot
alınırsa aynı sürüm dizinine `base/` olarak eklenir ve manifest güncellenir.

## Doğrulama

Yeni bir makineye taşıma veya Kaggle'a yeniden yükleme öncesi manifestteki her
dosyanın SHA-256 özeti doğrulanır. Kimliği veya özeti değişen dosya yeni bir
model sürümü sayılır; eski sürümün üzerine yazılmaz. Kalite kaydı için
[QLoRA adaptör karşılaştırma raporuna](../reports/qlora-adaptor-karsilastirma-2026-11-27.md)
bakılır.

TTS ağırlıkları da aynı düzenle, ses modeli sürümü ve kaynak sürümü
manifestte belirtilerek `tts/` altına eklenir. Şu an bu depo, TTS için
yalnız kanonik hedef dizini hazırlar; ayrı deneylerden model ağırlığı
taşınmamıştır.
