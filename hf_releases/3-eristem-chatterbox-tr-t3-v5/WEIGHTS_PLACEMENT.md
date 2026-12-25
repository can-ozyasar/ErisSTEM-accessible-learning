# Weight Placement & Voice-Rights Gate (`eristem-chatterbox-tr-t3-v5`)

> **Before Publishing Publicly on Hugging Face:**
> 1. Confirm that the voice source (`omersaidd/tts_nisan_kumru_tur`) licensing and non-commercial research notice align with your intended Hugging Face repo visibility (we strongly recommend setting **Gated Access** or **Research Preview / Non-Commercial** on Hugging Face).
> 2. **NEVER** upload any raw speaker reference WAV, training transcripts, or listener study files into the Hugging Face repository. Only upload the adapted `t3_mtl23ls_v3.safetensors` weight file plus the documentation and inference code already in this directory.

## Locating & Verifying the V5 T3 Weight File

The verified V5 T3 checkpoint was generated in the private Kaggle run `muhammedcanozyasar/eristem-tts-v5-grouped-quality`:

- **File:** `t3_mtl23ls_v3.safetensors`
- **Exact Size:** `2,143,989,752` bytes (`~2.00 GiB`)
- **Required SHA-256:** `8ec3a3312b9586a8650c38d2c8e8e8b6214851f13afbaa935ed4c9d598af8503`

```bash
# 1. Place the downloaded Kaggle artifact into this directory:
#    hf_releases/3-eristem-chatterbox-tr-t3-v5/t3_mtl23ls_v3.safetensors
# 2. Verify its SHA-256 before uploading:
echo "8ec3a3312b9586a8650c38d2c8e8e8b6214851f13afbaa935ed4c9d598af8503  hf_releases/3-eristem-chatterbox-tr-t3-v5/t3_mtl23ls_v3.safetensors" | sha256sum -c -

# 3. Upload (recommended: gated/private first, review card, then open):
python3 hf_releases/upload_to_hub.py --model tts --repo-id <YOUR_HF_USERNAME>/eristem-chatterbox-tr-t3-v5 --private
```
