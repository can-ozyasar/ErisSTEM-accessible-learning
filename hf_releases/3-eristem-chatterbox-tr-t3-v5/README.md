---
language:
  - tr
license: other
license_name: mit-code-non-commercial-voice-research
license_link: LICENSE
pipeline_tag: text-to-speech
base_model: ResembleAI/chatterbox
tags:
  - turkish
  - text-to-speech
  - tts
  - chatterbox
  - accessibility
  - research-preview
  - eristem
---

# ErişSTEM Chatterbox Multilingual V3 — Turkish T3 Fine-Tune (`v5-grouped`, Research Preview)

> **Release Status — Transparent Research Preview:** This checkpoint is an experimental Turkish **T3** adaptation of [`ResembleAI/chatterbox`](https://huggingface.co/ResembleAI/chatterbox) (`Multilingual V3`) built for **ErişSTEM** to synthesize educational Turkish history content for visually impaired students. We publish it with **full, honest A/B listening outcomes** (including where base V3 remained competitive) and strict voice-rights safeguards.

---

## Engineering Summary (`V1 -> V5` Progression)

During development we identified and solved three concrete fine-tuning failure modes in Chatterbox Multilingual V3 T3 training:
- **V1 (Failed — noise):** Same-position target alignment broke autoregressive generation.
- **V2 (Fixed alignment, self-conditioning leak):** Corrected next-token target shifting, but conditioning each utterance on its own waveform created train–inference mismatch.
- **V3–V4 (Cross-reference conditioning):** Conditioned every target utterance on a *different* `>= 6 s` recording from the same speaker, matching real reference-audio inference.
- **V5 (`v5-grouped`, this checkpoint):** Added **transitive grouped splitting** (keeping normalized text/audio duplicates in the same split to prevent data leakage) and trained for `1,500` T3 updates on `1,602` acoustically filtered Turkish utterances (`11,703.85 s`, `~3 h 15 m`; `1,478` train / `124` validation), leaving the voice encoder (`ve.pt`) and vocoder (`s3gen.pt`) frozen.

---

## Honest Evaluation Results

We report **all** measured results transparently — including small-sample caveats:

1. **Acoustic & Convergence Telemetry (`eristem-tts-v5-grouped-quality`):**
   - Filtered corpus: `1,602` utterances (`3 h 15 m`), `1.2–15.0 s`, RMS `[-42, -12] dBFS`, active speech `>= 55%`, clip fraction `<= 0.1%`.
   - Monitor loss (16-utterance probe): `6.0272` → **`4.9295`** at step `1,500`; validation mean loss (`124` held-out utterances): **`5.0380`**.
2. **Blind A/B Set #1 — 14 Turkish History Dev Prompts (Single Listener + Whisper Audit):**
   - Blind listener preference: **V5 `10`**, Base V3 `3`, Tie `1` (`28/28` clean syntheses, `0` failures).
   - Whisper character accuracy: Base V3 `93.47%` vs. **V5 `93.98%` (`+0.51 pp`)**.
3. **Blind A/B Set #2 — 8 New History Prompts (After Adding Turkish Year/Number Normalization, Single Listener):**
   - Adding Turkish MÖ/MS and year verbalization fixed numerical mispronunciations (`546`, `753`, `509`, `27`) for **both** models.
   - Blind listener preference on these 8 unseen prompts: **Base V3 `5`**, V5 `3`.
   - **Takeaway:** V5 does **not** claim universal superiority over base V3 on every unseen text; it is an experimental Turkish T3 adaptation best evaluated alongside base V3 and Turkish text normalization (`inference.py`).
4. **Latency & Batch Stability (`Tesla T4`):**
   - Median RTF (13 samples, excluding cold start): Base V3 `0.9923` vs. Fine-tuned `1.0016` (not streaming first-audio latency).
   - Production batch verification: `255+` Turkish history units synthesized with **`0` synthesis failures**.

---

## Artifact Integrity

- **Weight File:** `t3_mtl23ls_v3.safetensors` (`2,143,989,752` bytes)
- **SHA-256:** `8ec3a3312b9586a8650c38d2c8e8e8b6214851f13afbaa935ed4c9d598af8503`
- **Pinned Base Checkpoint:** `ResembleAI/chatterbox` @ `5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18`
- **Pinned Chatterbox Code:** `resemble-ai/chatterbox` @ `5de7a54aa4e5e2baadb0182dde554908b48b85c2`

---

## Quickstart

1. Download the frozen companion files (`ve.pt`, `s3gen.pt`, `grapheme_mtl_merged_expanded_v1.json`, `conds.pt`, `Cangjie5_TC.json`) from `ResembleAI/chatterbox` at revision `5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18` into a local folder and drop this repo's `t3_mtl23ls_v3.safetensors` into that folder.
2. Provide your **own permitted `>= 6 s` Turkish reference WAV** (no reference speaker audio is bundled here).
3. Run:

```bash
python inference.py \
  --model-dir ./chatterbox_v5_local \
  --ref-wav ./my_permitted_reference.wav \
  --text "MÖ 753 yılında Roma kuruldu ve 1923 yılında Cumhuriyet ilan edildi." \
  --output sample_tr.wav
```

---

## Ethical Considerations, Voice Rights & Limitations

- **Research-Only / Non-Commercial Caution:** The T3 weights were adapted from filtered speech streamed from `omersaidd/tts_nisan_kumru_tur` (revision `678712b026da89058feb010886de23983cc8563b`). While downstream community mirrors list MIT metadata, single-speaker Turkish speech corpora require respecting original voice-actor rights. **Do not** use this checkpoint for impersonation, unauthorized voice cloning, or commercial voice products.
- **No Raw Audio Redistributed:** Zero training audio, transcripts, or reference speaker WAVs are included in this repository.
- **Numbers & Abbreviations:** Like base Chatterbox V3, raw Arabic years and historical era markers (`MÖ`, `MS`, Roman centuries) must be verbalized in Turkish before synthesis (helper included in [`inference.py`](./inference.py)).

---

## Citation

```bibtex
@misc{ozyasar2026eristem_chatterbox_tr_v5,
  author       = {Muhammed Can {\"O}zya{\c{s}}ar},
  title        = {Eri{\c{s}}STEM Chatterbox Multilingual V3 Turkish T3 Adaptation (v5-grouped, Research Preview)},
  year         = {2026},
  publisher    = {Hugging Face},
  howpublished = {\url{https://github.com/can-ozyasar/ErisSTEM-accessible-learning}}
}
```
