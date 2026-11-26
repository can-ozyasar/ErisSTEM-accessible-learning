# Yerel Qwen3-14B koç servisi

Bu servis GPU profiliyle çalışır. API, yalnız cevap anahtarı içermeyen sınırlı
istem gönderir. PDF, soru bankası ve öğrenci verisi bu kapsayıcıya bağlanmaz.

`data/private/tutor-models/qwen3-14b-v1/manifest.json` örneği:

```json
{
  "model_id": "Qwen/Qwen3-14B",
  "revision": "40c069824f4251a91eefaf281ebe4c544efd3e18",
  "model_path": "/models/base",
  "tokenizer_path": "/models/base",
  "adapter_path": "/models/adapter",
  "quantization": "nf4-4bit-fp16",
  "training_data_summary": {"examples": 504, "short_reviewed_evidence_included": true, "answer_keys_included": false}
}
```

Model ve adaptör yolları yerel dosya sistemine aittir. Manifestteki sürüm,
tokenizer, NF4 ayarı ve eğitim özeti birlikte saklanır. GPU yoksa API
deterministik koçluk metnine geri döner; mevcut erişilebilirlik özellikleri
çalışmaya devam eder.

## Çalışma zamanı kabul kapısı

`LOCAL_TUTOR_LLM_SERVE=true` tek başına modeli etkinleştirmez.
`LOCAL_TUTOR_LLM_ACCEPTANCE_MANIFEST` yalnız private bir kabul kaydını
göstermelidir. API, aşağıdaki koşulların tamamını doğrulamadıkça LLM'e istek
göndermez ve deterministik koçu kullanır:

- `schema`: `eristem-tutor-runtime-acceptance-v1`
- aday adı ve 64 karakterli adaptör SHA-256 değeri
- `runtime_enabled: true` ve `decision: accepted_for_local_pilot`
- tamamlanmış, insan etiketli kapalı değerlendirmede erken cevap ifşası,
  kaynak dışı iddia ve yanlış kaynak atfı oranlarının sıfır olması
- tarih alan uzmanı kabulü

Kaggle eğitim çıktısı, geliştirme karşılaştırması veya AI incelemesi bu kabul
kaydının yerine geçmez.
