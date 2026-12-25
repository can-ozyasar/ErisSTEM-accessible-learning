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
          - type: initial_pass_rate
            value: 0.7037
            name: Initial Pass Rate (Before Self-Repair)
          - type: distinct_2
            value: 0.8488
            name: Lexical Diversity (Distinct-2)
---

# ErişSTEM History Coach 14B (`v5.2-SFT`)

> **Language / Dil:** [English](#english-documentation) · [Türkçe](#türkçe-dokümantasyon)

A Turkish, **evidence-grounded Socratic & Direct-Explanation History Tutor** fine-tuned from [`Qwen/Qwen3-14B`](https://huggingface.co/Qwen/Qwen3-14B) (`Apache-2.0`) on an `NVIDIA A100-SXM4-40GB` using **BF16 DoRA + rsLoRA**, **zero-contradiction per-turn unrolling (`last-assistant-only` loss)**, and **native first-person Turkish `<think>...</think>` internal reasoning**.

Built for **ErişSTEM**, an accessible voice-first learning platform for visually impaired high-school (YKS/AYT) students, every spoken response is crafted as calm, natural, 3–5 sentence Turkish prose ready for direct Text-to-Speech (TTS) playback — with zero markdown, zero bullet lists, and **`0.0%` ungrounded claims** on the 108-case sealed evaluation suite.

---

<a id="english-documentation"></a>
## English Documentation

### Why `v5.2-SFT`? Key Engineering Findings Across 5 Generations

This release documents a complete, empirical fine-tuning journey (`v2 -> v3 -> v4 -> v5.1 -> v5.2-SimPO -> v5.2-SFT`) on the **exact same 108-case sealed `closed_test` split** (`18` unseen question clusters, `0%` overlap with train/dev):

1. **Why Paper Metrics Alone Mislead (`v2`):** `v2-SimPO` reached `96.30%` surface contract pass, **but suffered `11.11%` ungrounded hallucinations** (`10.19%` even guarded) and low lexical diversity (`Distinct-2 = 0.77`).
2. **Why Over-Constraining Destroys Pedagogy (`v3`):** Tightening format rules drove ungrounded claims to `0.0%`, **but collapsed the tutor into robotic question-asking (`98.15%` question-mark ratio)** regardless of what the student actually asked.
3. **Why Multi-Turn `--train-all-turns` Leaks Answers (`v4`):** Training all assistant turns under one static system prompt caused state contradiction between hidden-answer turns (`guided_retry`) and revealed-answer turns (`direct_explanation`), dropping pass rate to `58.33%` with `14/18` early answer leaks in blind review.
4. **The `v5` Architectural Fix:** Unrolling every dialogue turn into its own state-consistent prefix (`last-assistant-only` loss) + native first-person Turkish `<think>...</think>` verification + partial-evidence honesty.
5. **Why `v5.2-SFT` Beat `v5.2-SimPO`:** In `36` word-for-word blind audits (`18` guided + `18` direct), `v5.2-SimPO` (`299` pairs, `38` steps, `mean_logp_margin = +1.1251`) over-sharpened conversational Turkish (`16/18` repetitive `"Çok..."` openers and `1` `</think>` token bleed). **`v5.2-SFT`** (`eval_loss = 1.0638`) kept `0/36` hallucinations, `0/36` 3rd-person leaks, **`18/18` natural varied direct explanations**, and the **highest lexical diversity (`Distinct-2 = 0.8488`)** of any run.

---

### Quantitative Model Evolution & Ablation Benchmarks

#### 1. Sealed `closed_test` (`n = 108` cases / `18` unseen question clusters, `0` train/dev overlap)

| Model Generation | Mode / Serving | Contract Pass | Ungrounded Rate | Question `?` Ratio | Lexical Diversity (`Distinct-2`) | TTFT `p50` | Key Diagnosis |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `14B v2-SFT` | Non-thinking (`vLLM`) | `90.74%` | `6.48%` | `34.26%` | `0.7227` | `693 ms` | Hallucinated dates/facts |
| `14B v2-SimPO` | Non-thinking (`vLLM FP8`) | `96.30%` | `11.11%` | `52.78%` | `0.7707` | `473 ms` | High surface pass, high ungrounded rate |
| `14B v2-SimPO` (Guarded) | Non-thinking + Guard | `87.96%` | `10.19%` | `46.30%` | `0.7741` | `555 ms` | Guard alone couldn't eliminate `v2` hallucinations |
| `8B v3` (`Q8_0`) | Non-thinking (`llama.cpp`) | `75.93%` | **`0.0%`** | `98.15%` | `0.8468` | `484 ms` | Robotic forced question endings |
| `14B v3` (`Q4_K_M`) | Non-thinking (`llama.cpp`) | `73.15%` | **`0.0%`** | `97.22%` | `0.8406` | `540 ms` | Robotic forced question endings |
| `14B v3` (`Q8_0`) | Non-thinking (`llama.cpp`) | `75.00%` | **`0.0%`** | `98.15%` | `0.8420` | `635 ms` | Robotic forced question endings |
| `14B v4` (`Q8_0`) | `--train-all-turns` | `58.33%` | **`0.0%`** | `12.96%` | `0.8294` | `550 ms` | Multi-turn state contradiction → early leaks |
| **`14B v5.2-SFT` (Production)** | **Native `<think>` + `Q8_0` + SocraGate** | **`80.56%`** *(CI: `[67.6%, 92.6%]`)* | **`0.0%`** *(CI: `[0.0%, 0.0%]`)* | **`32.41%`** *(balanced)* | **`0.8488`** *(highest)* | **`1,531 ms`** | **Best balance: zero hallucinations + natural prose + zero leaks** |

*`v5.2-SFT` guarded breakdown (`n=108`): Initial pass `70.37%` (`76/108`), Self-Repair triggered `32` times with `34.38%` recovery (`+11` → `87/108 = 80.56%`), `0/108` markdown/list violations, `0/108` empty collapses, mean spoken length `39.8 words`.*

#### 2. Word-for-Word Blind Expert Audit (`n = 36` unseen cases: `18` Guided + `18` Direct)

| Audit Dimension | `v5.1` | `v5.2-SimPO` (`margin=+1.125`) | **`v5.2-SFT` (Production Winner)** |
| :--- | :---: | :---: | :---: |
| 3rd-Person Meta Leaks (`"Öğrenci..."`) | `4 / 18` | `0 / 36` | **`0 / 36`** |
| Severe Historical Hallucinations | `2 / 18` | `0 / 36` | **`0 / 36`** |
| Natural Varied Direct Explanations | Mixed | `2 / 18` *(16 repetitive `"Çok..."` openers)* | **`18 / 18`** |
| Direct Mode `?` Tail Leaks | `0 / 18` | `0 / 18` | **`0 / 18`** |
| `</think>` Token Bleed | `0 / 36` | `1 / 36` | **`0 / 36`** |

---

### Training Hyperparameters

| Parameter | Value |
| :--- | :--- |
| Base Model | [`Qwen/Qwen3-14B`](https://huggingface.co/Qwen/Qwen3-14B) (`14.83B` params, `Apache-2.0`) |
| Hardware & Precision | `NVIDIA A100-SXM4-40GB`, native `BF16` (`peak VRAM: 34.85 GB`) |
| Adapter Architecture | `DoRA + rsLoRA` (`r=16`, `alpha=32`, `q/k/v/o/gate/up/down_proj`) |
| Trainable Parameters | `66,314,240` (`0.447%`) |
| Optimization | `2` epochs, `lr=1.2e-5` cosine schedule, `max_length=3072`, `last-assistant-only` loss |
| Dataset Scope | `92` unique questions (`80` train / `12` dev, `0` closed_test overlap) → `483` SFT / `69` dev |
| Training Tokens & Wall Time | `1,425,272` tokens, `3,637.7 s` (`~60.6 min`) |
| Final Dev Evaluation | `eval_loss = 1.0638`, `perplexity = 2.8972` |

---

### Quickstart & Serving

> **Critical Qwen3 Thinking Rule:** Always use `temperature=0.6`, `top_p=0.95`, `top_k=20`, `repeat_penalty=1.0`. Never use greedy decoding (`temperature=0`) with `<think>`. In `llama-server`, pass `--reasoning-format none` and strip `<think>...</think>` via [`prompt_contract.py`](./prompt_contract.py) before TTS/UI display.

#### Option 1 — `llama.cpp` (`Q8_0 GGUF` on 24 GB GPU: L4 / RTX 3090 / 4090)

```bash
llama-server \
  -m history-coach-sft-q8_0.gguf \
  --alias eristem-history-coach \
  --host 127.0.0.1 --port 8000 \
  -ngl 99 -c 4096 --reasoning-format none
```

Then run [`inference_llama_cpp.py`](./inference_llama_cpp.py).

#### Option 2 — Hugging Face `transformers` + `peft` (`sft_adapter/`)

```python
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer
from prompt_contract import build_tutor_messages_v5, strip_thinking_block

base_id = "Qwen/Qwen3-14B"
tokenizer = AutoTokenizer.from_pretrained(base_id)
base = AutoModelForCausalLM.from_pretrained(base_id, torch_dtype=torch.bfloat16, device_map="auto")
model = PeftModel.from_pretrained(base, "canoz3/eristem-history-coach-14b-v52-sft", subfolder="sft_adapter")
```

See the full runnable script in [`inference_transformers.py`](./inference_transformers.py).

---

### Copyright Hygiene & Limitations

- **Zero Copyrighted Textbooks or Private Questions Redistributed:** This repository publishes **only** model weights, prompt contracts, inference code, and aggregate benchmark metrics. No copyrighted MEB textbook PDFs or sealed exam items are included.
- **Intended Scope:** Turkish high-school / YKS-AYT History tutoring grounded in a supplied reference passage. Pair with `check_socra_gate` in [`prompt_contract.py`](./prompt_contract.py) for strict production deployments.

---

<a id="türkçe-dokümantasyon"></a>
## Türkçe Dokümantasyon

### Bu Model Ne İşe Yarar?

**ErişSTEM Tarih Öğretmeni 14B (`v5.2-SFT`)**, görme engelli ve lise/YKS düzeyindeki öğrenciler için **verilen kaynak kanıtına sadık kalan**, cevabı hemen ifşa etmeden rehberlik eden (Sokratik `guided_retry`) ve çözüm açıldığında akıcı, sesli okumaya (TTS) uygun 3–5 cümlelik Türkçe açıklamalar sunan açık ağırlıklı bir öğretmen modelidir.

### Neden `v5.2-SFT` Seçildi? (`v2 → v5.2` Evrim Özeti)

Aynı `108` vakalık kilitli kapalı testte (`closed_test`, eğitim/doğrulama ile `0` çakışma):
- **`v2-SimPO`:** Yüzey geçişi `%96.30` görünse de **`%11.11` kanıtsız uydurma** yaptı.
- **`v3` (`8B/14B`):** Kanıtsız uydurma `%0.0`'a indi ancak model robotik biçimde **`%98.15` oranında soru işaretiyle biten kalıba** sıkıştı.
- **`v4`:** Çok turlu tek sistem istemi çelişkisi nedeniyle geçiş oranı `%58.33`'e düştü ve erken cevap ifşası arttı.
- **`v5.2-SimPO`:** `margin=+1.1251` ile aşırı hizalandığı için doğrudan anlatımlarda `16/18` tekrarlı açılış ve `1` adet `</think>` sızıntısı oluşturdu.
- **`v5.2-SFT` (Final Üretim Modeli):** Sıfır çelişkili tur bazlı unrolling (`last-assistant-only` kayıp) ve yerleşik Türkçe `<think>...</think>` iç kontrolüyle **`%80.56` korumalı geçiş**, **`%0.0` kanıtsız uydurma**, tüm serilerdeki en yüksek dil çeşitliliği (**`Distinct-2 = 0.8488`**) ve `36` kör uzman denetiminde **`0/36` halüsinasyon, `0/36` 3. şahıs sızıntısı, `18/18` doğal Türkçe açıklama** elde etti.

### Telif ve Kullanım Kuralları

- Bu Hugging Face deposu yalnızca **eğitilmiş model ağırlıklarını (`sft_adapter/` ve `Q8_0 GGUF`)**, açık prompt sözleşmesini ([`prompt_contract.py`](./prompt_contract.py)), çıkarım örneklerini ve toplu ölçüm metriklerini içerir; telifli MEB ders kitapları veya kapalı sınav soruları **paylaşılmaz**.
- `llama.cpp` ile sunarken mutlaka `--reasoning-format none` ve resmi Qwen3 örneklemesi (`temperature=0.6`, `top_p=0.95`, `top_k=20`, `repeat_penalty=1.0`) kullanın; `<think>...</think>` bloğunu `strip_thinking_block` ile ayıklayıp TTS'e temiz Türkçe metin gönderin.

---

## Citation / Atıf

```bibtex
@misc{ozyasar2026eristem_history_coach,
  author       = {Muhammed Can {\"O}zya{\c{s}}ar},
  title        = {Eri{\c{s}}STEM History Coach 14B (v5.2-SFT): Evidence-Grounded Turkish Socratic Tutor with Native Thinking},
  year         = {2026},
  publisher    = {Hugging Face},
  howpublished = {\url{https://huggingface.co/canoz3/eristem-history-coach-14b-v52-sft}}
}
```
