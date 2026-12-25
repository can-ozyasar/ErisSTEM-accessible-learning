---
language:
  - tr
license: mit
library_name: onnxruntime
pipeline_tag: text-classification
base_model: dbmdz/bert-base-turkish-cased
tags:
  - turkish
  - intent-classification
  - voice-commands
  - accessibility
  - blind-accessibility
  - assistive-technology
  - onnx
  - int8
  - edge-ai
  - berturk
  - eristem
metrics:
  - accuracy
  - f1
model-index:
  - name: eristem-voice-intent-router-berturk-int8
    results:
      - task:
          type: text-classification
          name: Turkish Screen-Aware Voice Intent Classification (60 classes)
        dataset:
          name: ErişSTEM Leak-Free Turkish Voice Intent Held-Out Split
          type: custom
          split: test_heldout (n=519)
        metrics:
          - type: accuracy
            value: 0.9730
            name: Accuracy (th=0.55)
          - type: f1
            value: 0.9470
            name: Macro-F1 (th=0.55)
          - type: accuracy
            value: 0.9769
            name: Accuracy (th=0.45)
---

# ErişSTEM Voice Intent Router — BERTurk 110M (ONNX INT8)

> **Language / Dil:** [English](#english-documentation) · [Türkçe](#türkçe-dokümantasyon)

An offline, ultra-low-latency, screen-context-aware **Turkish voice command intent classifier** (`60` classes: `59` eyes-free accessibility & learning actions + `1` calibrated `none` abstention class) fine-tuned from [`dbmdz/bert-base-turkish-cased`](https://huggingface.co/dbmdz/bert-base-turkish-cased) and quantized to **ONNX Dynamic INT8 (`106.3 MB`)**.

Runs completely offline on standard laptop CPUs with **zero PyTorch, zero GPU, and zero cloud dependency** — delivering **`33.7 ms` p50** (`35.6 ms` p95) latency and **`~205 MB` RAM**, making it **`22.4×` faster at p50 (`200×` at p95)** and **`2.5×` more accurate** on hard free-form Turkish speech than a local `qwen2.5:1.5b` generative baseline on the exact same CPU.

---

<a id="english-documentation"></a>
## English Documentation

### Why This Model Exists

Hands-free and eyes-free applications for visually impaired users require voice command routing that is:
1. **Instant (`< 50 ms` on CPU)** — no multi-second LLM pauses.
2. **Flexible** — understands natural Turkish paraphrases (*"ekran gözümü alıyor koyulaştırır mısın"*, *"elli üçüncü sayfaya bakmak istiyorum"*) and realistic Whisper/Vosk STT corruptions.
3. **Safe against false triggers** — background conversation (*"annem yemeğe çağırıyor"*) and negated commands (*"denemeyi açma"*) must safely abstain (`none`).
4. **100% offline & lightweight** — runs on any student laptop without cloud APIs or GPUs.

By formulating eyes-free voice control as **screen-conditioned 60-class intent classification** (`[ekran: <screen_tag>] <utterance>`) paired with deterministic Turkish slot extraction (`A–E`, `1–300`) and active-screen action whitelisting, this `106.3 MB` ONNX INT8 model outperforms a `1.5B` generative LLM on accuracy, latency, memory, and safety simultaneously.

---

### Quickstart (3 Lines, Zero PyTorch)

```bash
pip install onnxruntime tokenizers numpy huggingface_hub
```

```python
from huggingface_hub import hf_hub_download
import importlib.util

# Load the standalone inference helper directly from this repo (or clone the repo)
inf_path = hf_hub_download("canoz3/eristem-voice-intent-router-berturk-int8", "inference.py")
spec = importlib.util.spec_from_file_location("eristem_intent", inf_path)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

router = mod.EristemIntentRouter.from_hub("canoz3/eristem-voice-intent-router-berturk-int8", threshold=0.55)

print(router.predict("cevap seçeneklerini baştan duymak istiyorum", screen="deneme_aktif"))
# IntentPrediction(matched=True, kind='show_choices', confidence=0.808, slot_label=None, slot_number=None)

print(router.predict("yedinci soruya atlayalım", screen="deneme_aktif"))
# IntentPrediction(matched=True, kind='go_question', confidence=0.939, slot_label=None, slot_number=7)

print(router.predict("elli üçüncü sayfaya bakmak istiyorum", screen="tarih_kitabi"))
# IntentPrediction(matched=True, kind='go_page', confidence=0.912, slot_label=None, slot_number=53)

print(router.predict("annem yemeğe çağırıyor", screen="deneme_aktif"))
# IntentPrediction(matched=False, kind='none', confidence=0.974, slot_label=None, slot_number=None)
```

---

### Can I Use This Outside ErişSTEM? (60-Class Taxonomy)

**Yes!** Roughly half of the 60 classes are **universal Turkish accessibility, audio, reading, and navigation intents** that work plug-and-play in any Turkish voice-driven app (e-readers, assistive tools, desktop/web apps) by passing `allowed_kinds=[...]` to `router.predict(...)`. The remaining classes specialize in exams, quizzes, and AI tutoring.

| Category | Intent Labels (`allowed_kinds`) |
| :--- | :--- |
| **Universal Accessibility & Speech (18)** | `where_am_i`, `read_screen`, `read_selected`, `repeat_last`, `stop_audio`, `speech_faster`, `speech_slower`, `speech_normal`, `text_larger`, `text_smaller`, `toggle_dark`, `toggle_contrast`, `open_settings`, `close_settings`, `enable_explore`, `disable_explore`, `enable_assistant`, `disable_assistant` |
| **Universal Navigation, Reading & Control (14)** | `back`, `help`, `confirm`, `reject`, `small_talk`, `enable_wake`, `disable_wake`, `next_page`, `previous_page`, `go_page`, `next_unit`, `previous_unit`, `select_region`, `none` |
| **Notes & Writing (3)** | `open_writing`, `focus_writing`, `read_written` |
| **Education, Exam & AI Tutoring (25)** | `enter_student`, `open_exam`, `open_bank`, `open_history`, `start_exam`, `finish_exam`, `restart_exam`, `exam_progress`, `read_time`, `read_summary`, `next_question`, `previous_question`, `next_unanswered`, `next_wrong`, `go_question`, `show_choices`, `read_choice`, `select_choice`, `clear_answer`, `flag_question`, `open_coach`, `close_coach`, `ask_hint`, `explain_answer`, `open_source` |

**Input format:** `[ekran: <screen_tag>] <turkish_utterance>`  
Supported screen tags: `giris`, `ana_menu`, `deneme_kurulum`, `deneme_aktif`, `deneme_sonuc`, `soru_bankasi`, `tarih_kitabi`, `yazma_alani`.

---

### Benchmark Results

#### 1. Paired Same-CPU Comparison (`AMD Ryzen 7 5700U`, `AC=1`, `performance` governor, 4 ORT threads)

| Model | Runtime | Disk / RAM | Latency (`p50` / `p95`) | Held-out (`n=519`) | Hard Free-Form (`n=23`) | Hard False Actions |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `qwen2.5:1.5b` (`Q4_K_M`, baseline) | Ollama CPU | `986 MB` / `~1.1 GB` | `755.0 ms` / `7,123 ms` | — | `26.1%` (`6/23`) | `1/3` |
| **BERTurk 110M ONNX INT8 (`th=0.55`, prod)** | **ONNX Runtime CPU** | **`106.3 MB` / `204.9 MB`** | **`33.7 ms` / `35.6 ms`** | **`97.30%` (`F1: 0.9470`)** | **`65.22%` (`15/23`)** | **`0/3`** |
| **BERTurk 110M ONNX INT8 (`th=0.35`)** | **ONNX Runtime CPU** | **`106.3 MB` / `204.9 MB`** | **`33.7 ms` / `35.6 ms`** | **`97.30%` (`F1: 0.9301`)** | **`73.91%` (`17/23`)** | `1/3` |

#### 2. Head-to-Head vs. Turkish-Native `BILGEM-AI/Bilge-embedding-1B` (Colab L4 Training)

| Model | Train Time (L4) | Est. INT8 Size | Colab CPU (`p50` / `p95`) | Held-out (`n=519`) | Macro-F1 | Hard Set (`n=23`) | Abstain (`none`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `BILGEM-AI/Bilge-embedding-1B` (LoRA `r=16`) | `282.7 s` | `~1,213 MB` | `345.95 ms` / `514.52 ms` *(FP32)* | `96.72%` | **`0.9588`** | `69.57%` | **`40/41`** |
| **BERTurk 110M (ONNX INT8, `th=0.35`)** | **`89.6 s`** | **`106.3 MB`** | **`7.53 ms` / `8.55 ms`** | **`97.69%`** | `0.9336` | **`73.91%`** | `36/41` |

#### 3. Confidence Threshold Calibration (`Ryzen 7 5700U`)

| Threshold (`th`) | Held-out Acc (`n=519`) | Held-out Macro-F1 | Held-out Abstain (`none`) | Hard Free-Form Acc (`n=23`) | Hard False Actions |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0.35` | `97.30%` | `0.9301` | `35/41` | `73.91%` | `1/3` |
| `0.45` | `97.69%` | `0.9485` | `37/41` | `65.22%` | `1/3` |
| **`0.55` (Production Default)** | **`97.30%`** | **`0.9470`** | `37/41` | **`65.22%`** | **`0/3`** |
| `0.60` | `96.34%` | `0.9155` | `39/41` | `65.22%` | **`0/3`** |
| **`0.75` (Ultra-Safe Mode)** | `95.76%` | `0.9141` | **`41/41`** | `52.17%` | **`0/3`** |

---

### Training Details, Integrity & Limitations

- **Dataset (Zero Leakage Verified):** `4,165` train (`>= 48` rows/class) · `534` val · `519` unseen held-out (including `41` negative/ambient/negated utterances) · `23` hard free-form utterances. Verified `train ∩ test_heldout = 0` and `train ∩ test_hard_freeform = 0`. Zero PII, zero real user audio, zero copyrighted textbook text.
- **Quantization:** ONNX export (`opset 17`) + ONNX Runtime Dynamic INT8 (`QInt8`), `max_length=64`. Cold load: `377.7 ms`.
- **SHA-256 Checksums:**
  - `model_int8.onnx`: `7d89454f76316efd8f0c4240804556ba2a304479dbb641cd4634bb4d78ca6d1b`
  - `tokenizer.json`: `99cae2a27ddda0c72c61479ec859e2c38d4a420fcc85170aeae08725ca697b82`
  - `router_meta.json`: `ea4c1e6232231126bec9c03fe90928cd8e8d2e734ec5323c02ef10140ee71b11`
- **Limitations:** Very indirect figurative utterances (e.g., *"gözlerim yoruluyor ekran çok parlak"* scoring `0.531`) may safely abstain at `th=0.55` rather than risk triggering an unwanted UI change. Sensitive toggles (`toggle_dark`, `disable_assistant`, etc.) enforce `sensitive_threshold=0.88` in `inference.py`.

---

<a id="türkçe-dokümantasyon"></a>
## Türkçe Dokümantasyon

### Bu Model Ne İşe Yarar?

**ErişSTEM Sesli Komut Niyet Yönlendirici**, görme engelli ve az gören bireylerin ekranı görmeden (eyes-free) Türkçe uygulamaları tamamen sesle yönetebilmesi için geliştirilmiş, **tamamen çevrimdışı** çalışan **`106.3 MB`** boyutunda bir **BERTurk 110M ONNX INT8** sınıflandırıcısıdır.

- **Sıfır PyTorch, Sıfır GPU, Sıfır Bulut:** Yalnızca `onnxruntime` + `tokenizers` ile ortalama bir dizüstü CPU'sunda (`AMD Ryzen 7 5700U`) **`33.7 ms` p50 (`35.6 ms` p95)** gecikme ve **`204.9 MB`** RAM ile çalışır.
- **Üretken LLM'e Karşı Ölçümlü Üstünlük:** Aynı CPU'da çalışan `qwen2.5:1.5b` (Ollama) tabanına göre **`22.4×` daha hızlı p50**, **`200×` daha hızlı p95**, **`~5×` daha az RAM** ve zor serbest Türkçe cümlelerde **`%26.1 → %65.2–%73.9`** doğruluk artışı sağlar (`th=0.55` ile **`0/3` yanlış aksiyon**).
- **STT Hatalarına ve Ortam Sesine Dayanıklı:** Whisper/Vosk yazım bozulmalarını anlar; ortam konuşmalarında (*"annem yemeğe çağırıyor"*) veya olumsuz komutlarda (*"denemeyi açma"*) güvenli biçimde reddeder (`none`).

### Başka Projelerde Kullanılabilir mi?

**Evet.** Modeldeki `60` sınıfın yaklaşık yarısı **evrensel Türkçe erişilebilirlik, sesli okuma ve arayüz kontrol komutlarıdır** (`where_am_i`, `read_screen`, `stop_audio`, `speech_faster`, `text_larger`, `toggle_dark`, `toggle_contrast`, `next_page`, `go_page`, `back`, `help`, `confirm`, `reject`, `none` vb.). Kendi Türkçe sesli/erişilebilir masaüstü, web veya e-kitap uygulamanızda `router.predict(..., allowed_kinds=[...])` parametresiyle yalnızca ihtiyacınız olan evrensel komutları aktif ederek doğrudan kullanabilirsiniz.

### Hızlı Başlangıç (Türkçe Örnek)

```python
from inference import EristemIntentRouter

router = EristemIntentRouter.from_hub(
    "canoz3/eristem-voice-intent-router-berturk-int8",
    threshold=0.55,
)

# 1. Evrensel erişilebilirlik / sayfa komutu
print(router.predict("elli üçüncü sayfaya bakmak istiyorum", screen="tarih_kitabi"))
# -> matched=True, kind='go_page', confidence=0.912, slot_number=53

# 2. Ortam konuşması -> güvenli reddetme (yanlış aksiyon yok)
print(router.predict("annem yemeğe çağırıyor", screen="deneme_aktif"))
# -> matched=False, kind='none', confidence=0.974
```

### Eşik (Threshold) Seçimi

- **`0.55` (Önerilen Üretim Varsayılanı):** Held-out **`%97.30`** (`F1: 0.9470`), zor serbest sette **`0/3` yanlış aksiyon**.
- **`0.75` (Ultra-Güvenli Mod):** Held-out'ta **`41/41` (`%100`)** ortam/olumsuz reddetme, sıfır yanlış tetikleme.

---

## Citation / Atıf

```bibtex
@misc{ozyasar2026eristem_intent_router,
  author       = {Muhammed Can {\"O}zya{\c{s}}ar},
  title        = {Eri{\c{s}}STEM Voice Intent Router: Offline Screen-Aware Turkish BERTurk ONNX INT8},
  year         = {2026},
  publisher    = {Hugging Face},
  howpublished = {\url{https://huggingface.co/canoz3/eristem-voice-intent-router-berturk-int8}}
}
```
