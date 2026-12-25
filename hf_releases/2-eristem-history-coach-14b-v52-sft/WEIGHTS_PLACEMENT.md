# Weight Placement & Direct Colab Upload Guide (`v5.2-SFT`)

The trained weights of **`eristem-history-coach-14b-v52-sft`** are stored in Google Drive from the A100 training run:

- **PEFT DoRA+rsLoRA Adapter (~265 MB, recommended for fast HF Hub upload):**
  `/content/drive/MyDrive/eristem/history-coach-14b-v52/sft_adapter/`
- **Quantized GGUF for `llama.cpp` / Ollama (`15.7 GB`):**
  `/content/drive/MyDrive/eristem/history-coach-14b-v52/history-coach-sft-q8_0.gguf`

> **Copyright Hygiene:** Never upload `data/private/`, `eristem-colab-package-*.tar.gz`, `simpo_pairs.json`, or raw `eval_closed_test_*.json` files containing copyrighted textbook passages or exam questions. Only upload model weights (`sft_adapter/` and/or `history-coach-sft-q8_0.gguf`) alongside the files already prepared in this directory.

## Option A — Publish Directly from Google Colab (Fastest, Zero Local Download)

Run this cell in Google Colab with Drive mounted:

```python
!pip install -q huggingface_hub
from google.colab import drive
from huggingface_hub import HfApi, login

drive.mount("/content/drive")
login()  # Paste your HF write token

REPO_ID = "<YOUR_HF_USERNAME>/eristem-history-coach-14b-v52-sft"
api = HfApi()
api.create_repo(repo_id=REPO_ID, repo_type="model", exist_ok=True)

# 1) Upload documentation & inference scripts from GitHub repo
!git clone --depth 1 https://github.com/can-ozyasar/ErisSTEM-accessible-learning.git /content/eristem_repo
api.upload_folder(
    folder_path="/content/eristem_repo/hf_releases/2-eristem-history-coach-14b-v52-sft",
    repo_id=REPO_ID,
    repo_type="model",
    ignore_patterns=["WEIGHTS_PLACEMENT.md"],
)

# 2) Upload verified SFT DoRA+rsLoRA adapter (~265 MB)
api.upload_folder(
    folder_path="/content/drive/MyDrive/eristem/history-coach-14b-v52/sft_adapter",
    path_in_repo="sft_adapter",
    repo_id=REPO_ID,
    repo_type="model",
    ignore_patterns=["_COMPLETE.json"],
)

# 3) Optional: Upload Q8_0 GGUF (15.7 GB) for 1-click llama.cpp / Ollama serving
api.upload_file(
    path_or_fileobj="/content/drive/MyDrive/eristem/history-coach-14b-v52/history-coach-sft-q8_0.gguf",
    path_in_repo="history-coach-sft-q8_0.gguf",
    repo_id=REPO_ID,
    repo_type="model",
)
print("✅ Published:", f"https://huggingface.co/{REPO_ID}")
```

## Option B — Upload from Local Machine

1. Copy `sft_adapter/` (and optionally `history-coach-sft-q8_0.gguf`) into this folder.
2. Run from repository root:
   ```bash
   python3 hf_releases/upload_to_hub.py --model llm --repo-id <YOUR_HF_USERNAME>/eristem-history-coach-14b-v52-sft
   ```
