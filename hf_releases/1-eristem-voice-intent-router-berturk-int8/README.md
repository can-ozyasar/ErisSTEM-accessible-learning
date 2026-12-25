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

# ErişSTEM Türkçe Sesli Komut Yönlendirici — BERTurk 110M (ONNX INT8)

> **Dil / Language:** [Türkçe](#-türkçe) · [English](#-english)

![License: MIT](https://img.shields.io/badge/License-MIT-10b981.svg)
![Runtime: ONNX INT8](https://img.shields.io/badge/ONNX_INT8-106.3_MB-0ea5e9.svg)
![CPU Latency: 33.7 ms](https://img.shields.io/badge/CPU_p50-33.7_ms-6366f1.svg)
![Held-out: 97.3%](https://img.shields.io/badge/Held--out-97.30%25-f59e0b.svg)

![Benchmark Özeti](./assets/benchmark_chart.svg)

---

## 🇹🇷 Türkçe

### Ne İşe Yarar?
Görme engelli kullanıcıların uygulamaları ekrana bakmadan (**eyes-free**) ve **tamamen çevrimdışı** yönetebilmesi için [`dbmdz/bert-base-turkish-cased`](https://huggingface.co/dbmdz/bert-base-turkish-cased) tabanından eğitilip **ONNX Dynamic INT8 (`106.3 MB`)** biçimine dönüştürülmüş, ekran bağlamlı **60 sınıflı Türkçe sesli komut sınıflandırıcısıdır**.

- **Sıfır PyTorch · Sıfır GPU · Sıfır Bulut:** Yalnızca `onnxruntime` + `tokenizers` ile sıradan bir dizüstü CPU'da **`33.7 ms` p50** (`35.6 ms` p95) gecikme ve **`205 MB`** RAM ile çalışır.
- **Üretken LLM'e Karşı Kanıtlı Hız & Doğruluk:** Aynı CPU'da (`AMD Ryzen 7 5700U`) çalışan `qwen2.5:1.5b` (Ollama) modeline göre **`22.4×` hızlı p50**, **`200×` hızlı p95**, **`~5×` daha az RAM** ve zor serbest Türkçe cümlelerde **`%26.1 → %65.2–%73.9`** doğruluk artışı sağlar.
- **Güvenli Reddetme (`none`):** Ortam konuşmaları (*"annem yemeğe çağırıyor"*) ve olumsuz komutlar (*"denemeyi açma"*) istemsiz aksiyon tetiklemez (`th=0.55` ile **`0/3` yanlış aksiyon**, `th=0.75` ile **`41/41` tam reddetme**).

### Başka Projelerde Kullanılabilir mi?
**Evet.** `60` sınıfın yaklaşık yarısı **evrensel Türkçe erişilebilirlik ve gezinme komutlarıdır**. Kendi uygulamanızda `allowed_kinds=[...]` parametresiyle yalnızca ihtiyacınız olan komutları aktif edebilirsiniz:

| Kapsam | Etiketler (`allowed_kinds`) |
| :--- | :--- |
| **Evrensel Erişilebilirlik & Ses (18)** | `where_am_i`, `read_screen`, `read_selected`, `repeat_last`, `stop_audio`, `speech_faster`, `speech_slower`, `speech_normal`, `text_larger`, `text_smaller`, `toggle_dark`, `toggle_contrast`, `open_settings`, `close_settings`, `enable_explore`, `disable_explore`, `enable_assistant`, `disable_assistant` |
| **Evrensel Gezinme & Okuma (14)** | `back`, `help`, `confirm`, `reject`, `small_talk`, `enable_wake`, `disable_wake`, `next_page`, `previous_page`, `go_page`, `next_unit`, `previous_unit`, `select_region`, `none` |
| **Not & Eğitim / Sınav (28)** | `open_writing`, `focus_writing`, `read_written`, `open_exam`, `open_bank`, `open_history`, `start_exam`, `finish_exam`, `restart_exam`, `exam_progress`, `read_time`, `read_summary`, `next_question`, `previous_question`, `next_unanswered`, `next_wrong`, `go_question`, `show_choices`, `read_choice`, `select_choice`, `clear_answer`, `flag_question`, `open_coach`, `close_coach`, `ask_hint`, `explain_answer`, `open_source`, `enter_student` |

### 30 Saniyede Çalıştır (PyTorch Gerekmez)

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

> **Girdi Biçimi:** `[ekran: <ekran_etiketi>] <komut>` (`giris`, `ana_menu`, `deneme_kurulum`, `deneme_aktif`, `deneme_sonuc`, `soru_bankasi`, `tarih_kitabi`, `yazma_alani`).

### Kıyaslama Tablosu (`AMD Ryzen 7 5700U` & Colab L4)

| Model | Boyut / RAM | CPU `p50` / `p95` | Held-out (`n=519`) | Zor Set (`n=23`) | Yanlış Aksiyon |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `qwen2.5:1.5b` (Ollama `Q4_K_M`) | `986 MB` / `~1.1 GB` | `755 ms` / `7,123 ms` | — | `%26.1` (`6/23`) | `1/3` |
| `BILGEM-AI/Bilge-embedding-1B` (LoRA) | `~1,213 MB` | `346 ms` / `515 ms` *(Colab)* | `%96.72` (`F1: 0.959`) | `%69.6` (`16/23`) | `0/3` |
| **BERTurk 110M ONNX INT8 (`th=0.55`)** | **`106.3 MB` / `205 MB`** | **`33.7 ms` / `35.6 ms`** | **`%97.30` (`F1: 0.947`)** | **`%65.2` (`15/23`)** | **`0/3`** |
| **BERTurk 110M ONNX INT8 (`th=0.35`)** | **`106.3 MB` / `205 MB`** | **`33.7 ms` / `35.6 ms`** | **`%97.30` (`F1: 0.930`)** | **`%73.9` (`17/23`)** | `1/3` |

**Eşik (Threshold) Önerisi:** Üretimde **`0.55`**, sıfır yanlış tetikleme gereken ultra-güvenli modda **`0.75`** (`41/41` ortam reddi).  
**Veri & Sınırlar:** `4,165` eğitim / `534` doğrulama / `519` held-out / `23` zor serbest set (`0` veri sızıntısı, `0` kişisel veri). Çok dolaylı/mecazi ifadeler güvenlik gereği `none` olarak reddedilebilir; hassas ayarlar (`toggle_dark`, `disable_assistant`) `inference.py` içinde `0.88` eşiğiyle korunur.

---

## 🇬🇧 English

### Overview
An offline, screen-context-aware **60-class Turkish voice command intent router** (`59` eyes-free accessibility & study actions + `1` calibrated `none` abstention class), fine-tuned from [`dbmdz/bert-base-turkish-cased`](https://huggingface.co/dbmdz/bert-base-turkish-cased) and quantized to **ONNX Dynamic INT8 (`106.3 MB`)**.

- **Zero PyTorch, Zero GPU, Zero Cloud:** Runs on standard laptop CPUs via `onnxruntime` + `tokenizers` in **`33.7 ms` p50** (`35.6 ms` p95, `204.9 MB` RSS, `377.7 ms` cold load).
- **22.4× Faster & 2.5× More Accurate than a Local 1.5B LLM:** On the exact same CPU (`AMD Ryzen 7 5700U`, `AC=1`, `performance` governor), outperforms `qwen2.5:1.5b` (`755 ms` p50 / `7,123 ms` p95, `26.1%` hard free-form) with **`65.2%–73.9%` hard free-form accuracy**, **`97.30%` held-out accuracy (`Macro-F1: 0.947`)**, and **`0/3` false actions** at `th=0.55`.
- **Reusable Beyond ErişSTEM:** Over 30 labels cover universal Turkish accessibility, audio control, and reading navigation (`where_am_i`, `read_screen`, `stop_audio`, `speech_faster`, `text_larger`, `toggle_dark`, `go_page`, `back`, `help`, `none`, etc.) — filterable per screen with `allowed_kinds`.

### Threshold Calibration (`AMD Ryzen 7 5700U`)

| Threshold | Held-out Acc (`n=519`) | Macro-F1 | Held-out Abstain (`none`) | Hard Free-Form (`n=23`) | Hard False Actions |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0.35` | `97.30%` | `0.9301` | `35/41` | `73.91%` | `1/3` |
| **`0.55` (Default)** | **`97.30%`** | **`0.9470`** | `37/41` | **`65.22%`** | **`0/3`** |
| **`0.75` (Ultra-Safe)** | `95.76%` | `0.9141` | **`41/41`** | `52.17%` | **`0/3`** |

### Provenance, Integrity & Limitations
- **Leak-Free Splits:** `4,165` train / `534` val / `519` held-out / `23` hard free-form (`train ∩ test = 0`). Zero PII, zero real user audio, zero copyrighted textbook text.
- **SHA-256 (`model_int8.onnx`):** `7d89454f76316efd8f0c4240804556ba2a304479dbb641cd4634bb4d78ca6d1b`
- **Limitations:** Indirect figurative phrases (e.g., *"gözlerim yoruluyor ekran çok parlak"* scoring `0.531`) intentionally abstain at `th=0.55` to prevent accidental actions; sensitive toggles enforce `0.88` in `inference.py`.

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
