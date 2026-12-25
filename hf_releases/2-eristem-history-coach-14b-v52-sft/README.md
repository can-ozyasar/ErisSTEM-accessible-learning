---
language:
  - tr
license: apache-2.0
library_name: peft
pipeline_tag: text-generation
base_model: Qwen/Qwen3-14B
tags:
  - turkish
  - education
  - socratic-tutor
  - history
  - accessibility
  - blind-accessibility
  - qwen3
  - dora
  - rslora
  - gguf
  - llama-cpp
  - eristem
metrics:
  - accuracy
model-index:
  - name: eristem-history-coach-14b-v52-sft
    results:
      - task:
          type: text-generation
          name: Evidence-Grounded Turkish Socratic History Tutoring (Guarded)
        dataset:
          name: ErişSTEM Sealed Closed-Test Split (0% overlap with train/dev)
          type: custom
          split: closed_test (n=108 cases / 18 question clusters)
        metrics:
          - type: contract_pass_rate
            value: 0.8056
            name: Guarded Contract Pass Rate (SocraGate + Self-Repair)
          - type: ungrounded_rate
            value: 0.0
            name: Ungrounded Hallucination Rate
          - type: distinct_2
            value: 0.8488
            name: Lexical Diversity (Distinct-2)
---

# ErişSTEM Tarih Öğretmeni 14B (`v5.2-SFT`) — Qwen3-14B

> **Dil / Language:** [Türkçe](#-türkçe) · [English](#-english)

![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-10b981.svg)
![Base: Qwen3-14B](https://img.shields.io/badge/Base-Qwen3--14B-0ea5e9.svg)
![Method: BF16 DoRA+rsLoRA](https://img.shields.io/badge/BF16-DoRA%2BrsLoRA-6366f1.svg)
![Hallucination: 0.0%](https://img.shields.io/badge/Ungrounded-0.0%25-10b981.svg)

![Ablasyon ve Kör Denetim Özeti](./assets/ablation_chart.svg)

---

## 🇹🇷 Türkçe

### Ne İşe Yarar?
Görme engelli ve lise/YKS düzeyindeki öğrenciler için [`Qwen/Qwen3-14B`](https://huggingface.co/Qwen/Qwen3-14B) (`Apache-2.0`) tabanından `A100` üzerinde **BF16 DoRA + rsLoRA** ile eğitilmiş, **kaynak kanıtına bağlı Türkçe Sokratik & Doğrudan Anlatım Tarih Öğretmenidir**.

- **İki Net Öğretim Modu:** Çözüm kapalıyken (`guided_retry`) doğru şıkkı ifşa etmeden kavramı netleştirip öğrenciyi düşündürür; çözüm açıldığında (`direct_explanation`) kanıta dayalı 3–5 cümlelik akıcı açıklama sunar.
- **Sesli Okuma (TTS) Odaklı Doğal Türkçe:** Madde işareti, yıldız veya markdown kullanmaz; doğrudan TTS'e gönderilebilecek duru Türkçe paragraflar üretir.
- **Yerleşik Türkçe `<think>` & Kısmi-Kanıt Dürüstlüğü:** Yanıt üretmeden önce `<think>...</think>` içinde kanıt ve sızıntı kontrolü yapar; sorulan kavram verilen kanıtta yoksa uydurmak yerine dürüstçe belirtir.

### 5 Nesillik Ölçümlü Ablasyon (`closed_test`, `n=108` · 0 Sızıntı)

| Sürüm | Sunum / Yöntem | Sözleşme Geçişi | Kanıtsız Uydurma | Soru `?` Oranı | Çeşitlilik (`D2`) | TTFT `p50` | Temel Teşhis |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `14B v2-SimPO` | Non-thinking (`vLLM FP8`) | `%96.30` | `%11.11` | `%52.78` | `0.7707` | `473 ms` | Yüzey geçişi yüksek, uydurma yüksek |
| `14B v3` (`Q8_0`) | Non-thinking (`llama.cpp`) | `%75.00` | **`%0.0`** | `%98.15` | `0.8420` | `635 ms` | Robotik zorunlu `?` kalıbı |
| `14B v4` (`Q8_0`) | `--train-all-turns` | `%58.33` | **`%0.0`** | `%12.96` | `0.8294` | `550 ms` | Çok turlu durum çelişkisi → erken ifşa |
| **`14B v5.2-SFT` (Final)** | **Yerleşik `<think>` + `Q8_0` + SocraGate** | **`%80.56`** *(87/108)* | **`%0.0`** *(0/108)* | **`%32.41`** *(dengeli)* | **`0.8488`** *(en yüksek)* | **`1,531 ms`** | **Sıfır uydurma + doğal dil + sıfır sızıntı** |

> **Neden `v5.2-SimPO` Yerine `v5.2-SFT`?** `36` kelimesi kelimesine kör uzman denetiminde `v5.2-SimPO` (`margin=+1.125`) doğrudan anlatımları aşırı sertleştirip `16/18` tekrarlı açılış ve `1` `</think>` sızıntısı üretti; **`v5.2-SFT`** (`eval_loss=1.0638`) **`0/36` halüsinasyon**, **`0/36` 3. şahıs sızıntısı** ve **`18/18` doğal Türkçe açıklama** ile final üretim modeli seçildi.

### Hızlı Başlangıç

> **Önemli Qwen3 `<think>` Kuralı:** Mutlaka `temperature=0.6`, `top_p=0.95`, `top_k=20`, `repeat_penalty=1.0` kullanın (`temperature=0` tekrar döngüsüne yol açar). `llama-server`'da `--reasoning-format none` verin ve TTS/UI öncesi `<think>...</think>` bloğunu [`prompt_contract.py`](./prompt_contract.py) ile ayıklayın.

**1) `llama.cpp` (`Q8_0 GGUF` — 24 GB GPU: L4 / RTX 3090 / 4090):**
```bash
llama-server -m history-coach-sft-q8_0.gguf --alias eristem-history-coach \
  --host 127.0.0.1 --port 8000 -ngl 99 -c 4096 --reasoning-format none
python inference_llama_cpp.py
```

**2) `transformers` + `peft` (`sft_adapter/`):**
```python
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-14B", torch_dtype=torch.bfloat16, device_map="auto")
model = PeftModel.from_pretrained(base, "canoz3/eristem-history-coach-14b-v52-sft", subfolder="sft_adapter")
```
Tam örnekler: [`inference_transformers.py`](./inference_transformers.py) · [`inference_llama_cpp.py`](./inference_llama_cpp.py) · [`Modelfile`](./Modelfile).

### Eğitim Özeti & Telif Hijyeni
- **Donanım & Ayarlar:** `NVIDIA A100-SXM4-40GB` (`34.85 GB` VRAM), `BF16 DoRA+rsLoRA` (`r=16`, `alpha=32`, 7 projeksiyon, `%0.447` eğitilebilir parametre), `2 epoch`, `lr=1.2e-5`, `max_length=3072`, `last-assistant-only` kayıp, `92` benzersiz soru (`483` SFT / `69` dev, `closed_test` ile `0` çakışma).
- **Telif Koruması:** Bu depoda **yalnızca** eğitilmiş model ağırlıkları, açık prompt sözleşmesi, çıkarım kodları ve toplu metrikler paylaşılır; telifli MEB kitap PDF'leri veya kapalı sınav soruları kesinlikle yer almaz.

---

## 🇬🇧 English

### Overview
An **evidence-grounded Turkish Socratic & Direct-Explanation History Tutor** fine-tuned from [`Qwen/Qwen3-14B`](https://huggingface.co/Qwen/Qwen3-14B) (`Apache-2.0`) on an `NVIDIA A100-SXM4-40GB` using **BF16 DoRA + rsLoRA**, **zero-contradiction per-turn unrolling (`last-assistant-only` loss)**, and **native first-person Turkish `<think>...</think>` verification**.

Built for **ErişSTEM** (a voice-first learning platform for visually impaired students), it outputs clean 3–5 sentence TTS-ready Turkish prose with zero markdown/lists and **`0.0%` ungrounded hallucinations** across `108` sealed test cases.

### Key Empirical Findings (`v2 → v5.2-SFT`)
1. **`v2` (`SimPO`):** High surface pass (`96.30%`), **but `11.11%` ungrounded claims** — demonstrating why surface gates alone miss factual drift.
2. **`v3` (`8B/14B`):** Eliminated ungrounded claims (`0.0%`), **but collapsed into `98.15%` forced question endings**.
3. **`v4` (`--train-all-turns`):** Training hidden-answer and revealed-answer turns under one static system prompt caused state contradiction (`58.33%` pass, early leaks).
4. **`v5.2-SFT` vs. `v5.2-SimPO` (`n=36` blind audit):** Per-turn unrolling + native Turkish `<think>` eliminated both hallucinations (`0/36`) and 3rd-person meta leaks (`0/36`). While `v5.2-SimPO` (`margin=+1.125`) over-sharpened phrasing (`16/18` repetitive openers + `1` `</think>` bleed), **`v5.2-SFT`** delivered **`18/18` natural varied explanations**, **`80.56%` guarded compliance** (`CI95: [67.6%, 92.6%]`), **`0.0%` ungrounded rate**, and the highest **`Distinct-2` (`0.8488`)**.

### Serving & Limitations
- Use official Qwen3 thinking sampling (`temperature=0.6`, `top_p=0.95`, `top_k=20`, `repeat_penalty=1.0`), pass `--reasoning-format none` in `llama-server`, and strip `<think>...</think>` with [`prompt_contract.py`](./prompt_contract.py) before UI/TTS.
- Specialized for Turkish high-school History tutoring with supplied reference passages; pair with `check_socra_gate` for strict no-leak educational deployments. No copyrighted textbooks or sealed evaluation items are redistributed.

---

## Atıf / Citation

```bibtex
@misc{ozyasar2026eristem_history_coach,
  author       = {Muhammed Can {\"O}zya{\c{s}}ar},
  title        = {Eri{\c{s}}STEM History Coach 14B (v5.2-SFT): Evidence-Grounded Turkish Socratic Tutor with Native Thinking},
  year         = {2026},
  publisher    = {Hugging Face},
  howpublished = {\url{https://huggingface.co/canoz3/eristem-history-coach-14b-v52-sft}}
}
```
