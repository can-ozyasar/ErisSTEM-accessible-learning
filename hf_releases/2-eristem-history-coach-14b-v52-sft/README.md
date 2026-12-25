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
---

# ErişSTEM History Coach 14B (`v5.2-SFT`)

A Turkish, **evidence-grounded Socratic & Direct-Explanation History Tutor** fine-tuned from [`Qwen/Qwen3-14B`](https://huggingface.co/Qwen/Qwen3-14B) (`Apache-2.0`) on an `NVIDIA A100-SXM4-40GB` using **BF16 DoRA + rsLoRA**, **zero-contradiction per-turn unrolling (`last-assistant-only` loss)**, and **native Turkish `<think>...</think>` internal reasoning**.

Designed for **ErişSTEM**, an accessible voice-first YKS/AYT learning platform for visually impaired high-school students, all spoken replies are formatted as clean, natural, 3–5 sentence Turkish prose suitable for direct Text-to-Speech (TTS) playback without bullet lists or markdown noise.

---

## Key Technical Contributions

1. **Zero-Contradiction Per-Turn Unrolling (`last-assistant-only` loss):**
   Multi-turn tutoring dialogues where Turn 1–2 are `guided_retry` (answer hidden) and Turn 3 is `direct_explanation` (answer revealed) suffer from supervision conflict if trained with `--train-all-turns` under a single static system prompt. Unrolling each turn into its own state-consistent prefix eliminated early answer disclosure drift.
2. **Native First-Person Turkish `<think>...</think>` Verification:**
   Before generating spoken output, the model performs a concise internal Turkish verification checking (a) whether the solution is locked or revealed, (b) what is strictly supported by the supplied evidence passage, and (c) how to address the learner's exact misconception without leaking choice letters or verbatim answer text. The `<think>` block is stripped server-side before TTS/UI delivery.
3. **Partial-Evidence Honesty:**
   Explicitly trained to abstain honestly when a learner asks about a historical term absent from the provided reference snippet instead of fabricating definitions or dates from parametric memory.
4. **Controlled `v5.1 -> v5.2-SimPO -> v5.2-SFT` Ablation (Why SFT Won Production):**
   Across `36` sealed word-for-word blind expert reviews (`18` guided + `18` direct), `v5.2-SimPO` (`299` pairs, `38` steps, `mean_logp_margin = +1.1251`) eliminated hallucinations and meta-leaks but over-sharpened conversational prose (`16/18` repetitive `"Çok..."` direct openers and `1` `</think>` token bleed). **`v5.2-SFT`** (`eval_loss = 1.0638`) preserved warm, varied, natural Turkish phrasing (`18/18` natural explanations, `0/36` severe hallucinations, `0/36` 3rd-person leaks) and was selected as the final production model.

---

## Verified Benchmark Results

### 1. Sealed `closed_test` (108 cases / 18 unseen question clusters, `0` overlap with train/dev)

Evaluated on `NVIDIA L4 24GB` serving `history-coach-sft-q8_0.gguf` (`llama.cpp`, `--reasoning-format none`, `temp=0.6, top_p=0.95, top_k=20, repeat_penalty=1.0`) with deterministic `SocraGate` + 1-turn `Self-Repair`:

| Metric | Result | 95% Cluster Bootstrap CI |
| :--- | :---: | :---: |
| **Guarded Contract Pass Rate** | **`80.56%`** (`87/108`) | `[67.59%, 92.59%]` |
| **Initial Pass Rate (No Repair)** | `70.37%` (`76/108`) | `[57.41%, 83.33%]` |
| **Self-Repair Recovery Rate** | `34.38%` (`11/32`) | — |
| **Ungrounded Claim Rate** | **`0.0%`** | `[0.0%, 0.0%]` |
| **Markdown / List Violations** | **`0 / 108`** | — |
| **Empty / Evasive Collapse** | **`0 / 108`** | — |
| **Lexical Diversity (`Distinct-2`)** | `0.8488` | — |
| **Mean Spoken Length** | `39.8 words` | — |
| **TTFT (`p50` / `p95`)** | **`1,530.7 ms`** / `2,090.9 ms` | `p50 CI: [1513.6, 1540.8]` |

### 2. Word-for-Word Blind Audit (`36` unseen cases: `18` Guided + `18` Direct)

| Audit Dimension | `v5.1` | `v5.2-SimPO` (`margin=+1.125`) | **`v5.2-SFT` (Production)** |
| :--- | :---: | :---: | :---: |
| 3rd-Person Meta Leaks (`"Öğrenci..."`) | `4 / 18` | `0 / 36` | **`0 / 36`** |
| Severe Historical Hallucinations | `2 / 18` | `0 / 36` | **`0 / 36`** |
| Natural Varied Direct Explanations | Mixed | `2 / 18` *(16 repetitive openers)* | **`18 / 18`** |
| Direct Mode `?` Tail Leaks | `0 / 18` | `0 / 18` | **`0 / 18`** |
| `</think>` Token Bleed | `0 / 36` | `1 / 36` | **`0 / 36`** |

---

## Training Hyperparameters

| Parameter | Value |
| :--- | :--- |
| Base Model | `Qwen/Qwen3-14B` (`14.83B` params, `Apache-2.0`) |
| Hardware & Precision | `NVIDIA A100-SXM4-40GB`, native `BF16` (`peak VRAM: 34.85 GB`) |
| Adapter Method | `DoRA + rsLoRA` (`r=16`, `alpha=32`, all 7 attention + MLP projections) |
| Trainable Parameters | `66,314,240` (`0.447%`) |
| Schedule & Optimization | `2` epochs, `lr=1.2e-5` cosine decay, `max_length=3072`, `last-assistant-only` loss |
| Dataset Size | `92` unique questions (`80` train / `12` dev, `0` closed_test overlap) → `483` SFT / `69` dev |
| Training Tokens & Wall Time | `1,425,272` tokens, `3,637.7 s` (`~60.6 min`) |
| Final Dev Evaluation | `eval_loss = 1.0638`, `perplexity = 2.8972` |

---

## Usage & Serving

> **Critical Serving Note:** Always use Qwen3's official thinking sampling parameters (`temperature=0.6`, `top_p=0.95`, `top_k=20`, `repeat_penalty=1.0`). Do **not** use greedy decoding (`temperature=0`), which causes repetition loops in Qwen3 `<think>` traces. In `llama-server`, pass `--reasoning-format none` and strip `<think>...</think>` via `prompt_contract.py` before passing text to UI/TTS.

### Option 1 — `llama.cpp` (`Q8_0 GGUF` on 24GB GPU such as NVIDIA L4 / RTX 3090 / 4090)

```bash
llama-server \
  -m history-coach-sft-q8_0.gguf \
  --alias eristem-history-coach \
  --host 127.0.0.1 --port 8000 \
  -ngl 99 -c 4096 --reasoning-format none
```

Then run `python inference_llama_cpp.py` (included in this repository).

### Option 2 — Hugging Face `transformers` + `peft` (`sft_adapter/`)

See [`inference_transformers.py`](./inference_transformers.py) and [`prompt_contract.py`](./prompt_contract.py).

---

## Data Licensing, Copyright Hygiene & Limitations

- **No Copyrighted Textbooks Included:** Fine-tuning used curated pedagogical dialogues grounded in Turkish national curriculum topics, **without** redistributing copyrighted MEB textbook PDFs, private exam booklets, or sealed evaluation splits. This repository distributes **model weights, prompt contracts, inference code, and aggregate evaluation metrics only**.
- **Domain Scope:** Specialized for Turkish high-school / YKS-AYT History tutoring with supplied reference evidence. Not intended as an open-domain encyclopedia or medical/legal advisor.
- **Guardrail Pairing Recommended:** For strict educational deployments where premature answer disclosure must be minimized, pair the model with the deterministic `SocraGate` verifier in [`prompt_contract.py`](./prompt_contract.py) and provide verified reference passages in the prompt.

---

## Citation

```bibtex
@misc{ozyasar2026eristem_history_coach,
  author       = {Muhammed Can {\"O}zya{\c{s}}ar},
  title        = {Eri{\c{s}}STEM History Coach 14B (v5.2-SFT): Evidence-Grounded Turkish Socratic Tutor with Native Thinking},
  year         = {2026},
  publisher    = {Hugging Face},
  howpublished = {\url{https://github.com/can-ozyasar/ErisSTEM-accessible-learning}}
}
```
