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

# ErişSTEM Tarih Öğretmeni 14B (`v5.2-SFT`)

[Türkçe](#türkçe) · [English](#english)

---

<a id="türkçe"></a>
## Türkçe

Görme engelli ve lise/YKS düzeyindeki öğrenciler için [`Qwen/Qwen3-14B`](https://huggingface.co/Qwen/Qwen3-14B) (`Apache-2.0`) tabanından `NVIDIA A100` üzerinde **BF16 DoRA + rsLoRA** ile eğitilmiş, **verilen kaynak kanıtına bağlı Türkçe Sokratik ve Doğrudan Anlatım Tarih Öğretmenidir**.

Çözüm kapalıyken (`guided_retry`) doğru şıkkı ifşa etmeden kavramı netleştirip öğrenciyi düşündürür; çözüm açıldığında (`direct_explanation`) kanıta dayalı, sesli okumaya (TTS) uygun 3–5 cümlelik akıcı düz Türkçe açıklama üretir. Yanıt üretmeden önce yerleşik `<think>...</think>` bloğunda kanıt ve sızıntı kontrolü yapar; sorulan kavram verilen kanıtta yer almıyorsa uydurmak yerine bunu dürüstçe belirtir.

![Model Evrimi ve Kör Uzman Denetimi](./assets/ablation_tr.svg)

### Sürüm Karşılaştırması (`closed_test`, `n=108` · 0 Sızıntı)

| Sürüm | Yöntem / Sunum | Sözleşme Geçişi | Kanıtsız Uydurma | Soru `?` Oranı | Çeşitlilik (`D2`) | TTFT `p50` | Temel Bulgu |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `14B v2-SimPO` | Non-thinking (`vLLM FP8`) | `%96.30` | `%11.11` | `%52.78` | `0.7707` | `473 ms` | Yüzey geçişi yüksek, uydurma yüksek |
| `14B v3` (`Q8_0`) | Non-thinking (`llama.cpp`) | `%75.00` | **`%0.0`** | `%98.15` | `0.8420` | `635 ms` | Robotik zorunlu soru işareti kalıbı |
| `14B v4` (`Q8_0`) | `--train-all-turns` | `%58.33` | **`%0.0`** | `%12.96` | `0.8294` | `550 ms` | Çok turlu durum çelişkisi ve erken ifşa |
| **`14B v5.2-SFT`** | **Yerleşik `<think>` + `Q8_0` + SocraGate** | **`%80.56`** *(87/108)* | **`%0.0`** *(0/108)* | **`%32.41`** | **`0.8488`** | **`1,531 ms`** | **Sıfır uydurma, doğal dil, sıfır sızıntı** |

`36` kelimesi kelimesine kör uzman denetiminde `v5.2-SimPO` (`margin=+1.125`) doğrudan anlatımları aşırı sertleştirerek `16/18` tekrarlı açılış ve `1/36` `</think>` sızıntısı üretti; **`v5.2-SFT`** (`eval_loss=1.0638`) ise **`0/36` halüsinasyon**, **`0/36` 3. şahıs sızıntısı** ve **`18/18` doğal Türkçe açıklama** ile final üretim modeli olarak seçildi.

### Hızlı Başlangıç

Qwen3 `<think>` kararlılığı için mutlaka `temperature=0.6`, `top_p=0.95`, `top_k=20`, `repeat_penalty=1.0` kullanın (`temperature=0` tekrar döngüsüne yol açar). `llama-server` üzerinde `--reasoning-format none` verin ve `<think>...</think>` bloğunu TTS/arayüz öncesi [`prompt_contract.py`](./prompt_contract.py) ile ayıklayın.

**1) `llama.cpp` (`Q8_0 GGUF`, 24 GB GPU):**
```bash
llama-server -m history-coach-sft-q8_0.gguf --alias eristem-history-coach \
  --host 127.0.0.1 --port 8000 -ngl 99 -c 4096 --reasoning-format none
python inference_llama_cpp.py
```

**2) `transformers` + `peft` (`sft_adapter/`):**
```python
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM

base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-14B", torch_dtype=torch.bfloat16, device_map="auto")
model = PeftModel.from_pretrained(base, "canoz3/eristem-history-coach-14b-v52-sft", subfolder="sft_adapter")
```

Tam örnekler: [`inference_transformers.py`](./inference_transformers.py) · [`inference_llama_cpp.py`](./inference_llama_cpp.py) · [`Modelfile`](./Modelfile).

### Eğitim ve Telif Hijyeni
- **Eğitim:** `NVIDIA A100-SXM4-40GB` (`34.85 GB` VRAM), `BF16 DoRA+rsLoRA` (`r=16`, `alpha=32`, 7 projeksiyon, `%0.447` eğitilebilir parametre), `2 epoch`, `lr=1.2e-5`, `max_length=3072`, `last-assistant-only` kayıp, `92` benzersiz soru (`483` SFT / `69` doğrulama, `closed_test` ile `0` çakışma).
- **Telif:** Depoda yalnızca eğitilmiş ağırlıklar, prompt sözleşmesi, çıkarım kodları ve toplu metrikler bulunur; telifli MEB ders kitapları veya kapalı sınav soruları paylaşılmaz.

---

<a id="english"></a>
## English

An **evidence-grounded Turkish Socratic and Direct-Explanation History Tutor** fine-tuned from [`Qwen/Qwen3-14B`](https://huggingface.co/Qwen/Qwen3-14B) (`Apache-2.0`) on an `NVIDIA A100-SXM4-40GB` using **BF16 DoRA + rsLoRA**, **zero-contradiction per-turn unrolling (`last-assistant-only` loss)**, and **native first-person Turkish `<think>...</think>` verification**.

Designed for **ErişSTEM** (a voice-first learning platform for visually impaired students), it produces clean 3–5 sentence TTS-ready Turkish prose without markdown or bullet lists, achieving **`80.56%` guarded contract compliance** (`CI95: [67.6%, 92.6%]`) and **`0.0%` ungrounded hallucinations** across `108` sealed test cases.

![Model Evolution and Blind Expert Audit](./assets/ablation_en.svg)

### Empirical Progression (`v2` to `v5.2-SFT`)
- **`v2-SimPO`:** Reached `96.30%` surface compliance but produced **`11.11%` ungrounded claims**, illustrating why surface format gates alone miss factual drift.
- **`v3` (`8B/14B`):** Reduced ungrounded claims to `0.0%`, but over-constrained the tutor into **`98.15%` forced question endings**.
- **`v4` (`--train-all-turns`):** Supervising hidden-answer and revealed-answer turns under one static system prompt caused state contradiction (`58.33%` pass rate, early answer leaks).
- **`v5.2-SFT` vs. `v5.2-SimPO` (`n=36` blind audit):** Per-turn unrolling and native Turkish `<think>` eliminated hallucinations (`0/36`) and 3rd-person meta leaks (`0/36`). While `v5.2-SimPO` (`margin=+1.125`) over-sharpened phrasing (`16/18` repetitive openers and `1/36` `</think>` bleed), **`v5.2-SFT`** delivered **`18/18` natural varied explanations** and the highest **`Distinct-2` (`0.8488`)**.

### Serving & Limitations
- Use official Qwen3 thinking sampling (`temperature=0.6`, `top_p=0.95`, `top_k=20`, `repeat_penalty=1.0`), pass `--reasoning-format none` in `llama-server`, and strip `<think>...</think>` via [`prompt_contract.py`](./prompt_contract.py) before UI/TTS.
- Specialized for Turkish high-school History tutoring grounded in supplied reference passages; pair with `check_socra_gate` for strict no-leak deployments. No copyrighted textbooks or sealed exam items are redistributed.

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
