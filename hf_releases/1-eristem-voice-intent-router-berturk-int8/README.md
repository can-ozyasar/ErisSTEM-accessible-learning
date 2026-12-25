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

# ErişSTEM Türkçe Sesli Komut Yönlendirici (BERTurk 110M, ONNX INT8)

[Türkçe](#türkçe) · [English](#english)

---

<a id="türkçe"></a>
## Türkçe

Görme engelli ve az gören kullanıcıların uygulamaları ekrana bakmadan, tamamen çevrimdışı sesli komutlarla yönetebilmesi için [`dbmdz/bert-base-turkish-cased`](https://huggingface.co/dbmdz/bert-base-turkish-cased) tabanından eğitilip **ONNX Dynamic INT8 (`106.3 MB`)** biçimine dönüştürülmüş, ekran bağlamlı **60 sınıflı Türkçe niyet sınıflandırıcısıdır**.

PyTorch, GPU veya bulut API gerektirmez; yalnızca `onnxruntime` ve `tokenizers` ile sıradan bir dizüstü CPU'da (`AMD Ryzen 7 5700U`) **`33.7 ms` p50 (`35.6 ms` p95)** gecikme ve **`204.9 MB` RAM** ile çalışır. Aynı donanımda `qwen2.5:1.5b` (Ollama) modeline göre **`22.4×` daha hızlı p50**, **`200×` daha hızlı p95** ve zor serbest Türkçe komutlarda **`%26.1 → %65.2–%73.9`** doğruluk artışı sağlar.

![Yerel CPU Gecikme ve Doğruluk Kıyaslaması](./assets/benchmark_tr.svg)

### Başka Projelerde Kullanım
`60` sınıfın 32'si genel Türkçe erişilebilirlik, sesli okuma ve gezinme komutudur; kendi uygulamanızda `allowed_kinds` parametresiyle yalnızca gerekli etiketleri seçerek doğrudan kullanabilirsiniz.

| Grup | Etiketler (`allowed_kinds`) |
| :--- | :--- |
| **Evrensel Erişilebilirlik ve Ses (18)** | `where_am_i`, `read_screen`, `read_selected`, `repeat_last`, `stop_audio`, `speech_faster`, `speech_slower`, `speech_normal`, `text_larger`, `text_smaller`, `toggle_dark`, `toggle_contrast`, `open_settings`, `close_settings`, `enable_explore`, `disable_explore`, `enable_assistant`, `disable_assistant` |
| **Evrensel Gezinme ve Okuma (14)** | `back`, `help`, `confirm`, `reject`, `small_talk`, `enable_wake`, `disable_wake`, `next_page`, `previous_page`, `go_page`, `next_unit`, `previous_unit`, `select_region`, `none` |
| **Not, Sınav ve Öğrenme (28)** | `open_writing`, `focus_writing`, `read_written`, `open_exam`, `open_bank`, `open_history`, `start_exam`, `finish_exam`, `restart_exam`, `exam_progress`, `read_time`, `read_summary`, `next_question`, `previous_question`, `next_unanswered`, `next_wrong`, `go_question`, `show_choices`, `read_choice`, `select_choice`, `clear_answer`, `flag_question`, `open_coach`, `close_coach`, `ask_hint`, `explain_answer`, `open_source`, `enter_student` |

### Hızlı Başlangıç

```bash
pip install onnxruntime tokenizers numpy huggingface_hub
```

```python
import importlib.util
from huggingface_hub import hf_hub_download

inf = hf_hub_download("canoz3/eristem-voice-intent-router-berturk-int8", "inference.py")
spec = importlib.util.spec_from_file_location("eristem_intent", inf)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

router = mod.EristemIntentRouter.from_hub("canoz3/eristem-voice-intent-router-berturk-int8", threshold=0.55)

print(router.predict("elli üçüncü sayfaya bakmak istiyorum", screen="tarih_kitabi"))
# IntentPrediction(matched=True, kind='go_page', confidence=0.912, slot_number=53)

print(router.predict("annem yemeğe çağırıyor", screen="deneme_aktif"))
# IntentPrediction(matched=False, kind='none', confidence=0.974)
```

Girdi biçimi `[ekran: <ekran_etiketi>] <komut>` şeklindedir. Desteklenen ekran etiketleri: `giris`, `ana_menu`, `deneme_kurulum`, `deneme_aktif`, `deneme_sonuc`, `soru_bankasi`, `tarih_kitabi`, `yazma_alani`.

### Ölçüm Özeti (`AMD Ryzen 7 5700U` & Colab L4)

| Model | Boyut / RAM | CPU `p50` / `p95` | Held-out (`n=519`) | Zor Set (`n=23`) | Yanlış Aksiyon |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `qwen2.5:1.5b` (Ollama `Q4_K_M`) | `986 MB` / `~1.1 GB` | `755 ms` / `7,123 ms` | — | `%26.1` (`6/23`) | `1/3` |
| `BILGEM-AI/Bilge-embedding-1B` (LoRA) | `~1,213 MB` | `346 ms` / `515 ms` | `%96.72` (`F1: 0.959`) | `%69.6` (`16/23`) | `0/3` |
| **BERTurk 110M ONNX INT8 (`th=0.55`)** | **`106.3 MB` / `205 MB`** | **`33.7 ms` / `35.6 ms`** | **`%97.30` (`F1: 0.947`)** | **`%65.2` (`15/23`)** | **`0/3`** |
| **BERTurk 110M ONNX INT8 (`th=0.35`)** | **`106.3 MB` / `205 MB`** | **`33.7 ms` / `35.6 ms`** | **`%97.30` (`F1: 0.930`)** | **`%73.9` (`17/23`)** | `1/3` |

**Eşik seçimi ve sınırlar:** Üretim varsayılanı `0.55`, sıfır yanlış tetikleme gerektiren katı mod `0.75` (`41/41` ortam reddi). Veri seti `4,165` eğitim / `534` doğrulama / `519` held-out / `23` zor serbest örnekten oluşur (`0` veri sızıntısı, `0` kişisel veri). Çok dolaylı ifadeler güvenlik gereği `none` olarak reddedilebilir; hassas ayarlar (`toggle_dark`, `disable_assistant`) `inference.py` içinde `0.88` eşiğiyle korunur.

---

<a id="english"></a>
## English

An offline, screen-context-aware **60-class Turkish voice command intent classifier** (`59` eyes-free accessibility and study actions plus `1` calibrated `none` abstention class), fine-tuned from [`dbmdz/bert-base-turkish-cased`](https://huggingface.co/dbmdz/bert-base-turkish-cased) and quantized to **ONNX Dynamic INT8 (`106.3 MB`)**.

Requires zero PyTorch, zero GPU, and zero cloud services. Running solely on `onnxruntime` and `tokenizers` on a standard laptop CPU (`AMD Ryzen 7 5700U`), it delivers **`33.7 ms` p50 (`35.6 ms` p95)** latency and **`204.9 MB` RSS** (`377.7 ms` cold load) — **`22.4×` faster at p50 (`200×` at p95)** and **`2.5×` more accurate** on hard free-form Turkish commands than a local `qwen2.5:1.5b` generative baseline on the exact same machine.

![Local CPU Latency and Accuracy Benchmark](./assets/benchmark_en.svg)

### Reusability Outside ErişSTEM
32 of the 60 classes represent universal Turkish accessibility, audio playback, and reading navigation intents (`where_am_i`, `read_screen`, `stop_audio`, `speech_faster`, `text_larger`, `toggle_dark`, `go_page`, `back`, `help`, `none`, etc.). Any Turkish voice-enabled desktop, web, or e-reader app can use them directly by passing `allowed_kinds=[...]` to `router.predict(...)`.

### Threshold Calibration (`AMD Ryzen 7 5700U`)

| Threshold | Held-out Acc (`n=519`) | Macro-F1 | Held-out Abstain (`none`) | Hard Free-Form (`n=23`) | Hard False Actions |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0.35` | `97.30%` | `0.9301` | `35/41` | `73.91%` | `1/3` |
| `0.45` | `97.69%` | `0.9485` | `37/41` | `65.22%` | `1/3` |
| **`0.55` (Default)** | **`97.30%`** | **`0.9470`** | `37/41` | **`65.22%`** | **`0/3`** |
| **`0.75` (Strict)** | `95.76%` | `0.9141` | **`41/41`** | `52.17%` | **`0/3`** |

### Provenance, Integrity & Limitations
- **Zero-Leakage Splits:** `4,165` train / `534` val / `519` held-out / `23` hard free-form (`train ∩ test = 0`). Zero PII, zero real user audio, zero copyrighted textbook text.
- **SHA-256 (`model_int8.onnx`):** `7d89454f76316efd8f0c4240804556ba2a304479dbb641cd4634bb4d78ca6d1b`
- **Limitations:** Indirect figurative utterances (e.g., *"gözlerim yoruluyor ekran çok parlak"* scoring `0.531`) intentionally abstain at `th=0.55` to prevent accidental UI changes; sensitive toggles enforce `0.88` in `inference.py`.

---

## Atıf / Citation

```bibtex
@misc{ozyasar2026eristem_intent_router,
  author       = {Muhammed Can {\"O}zya{\c{s}}ar},
  title        = {Eri{\c{s}}STEM Voice Intent Router: Offline Screen-Aware Turkish BERTurk ONNX INT8},
  year         = {2026},
  publisher    = {Hugging Face},
  howpublished = {\url{https://huggingface.co/canoz3/eristem-voice-intent-router-berturk-int8}}
}
```
