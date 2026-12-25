# Weight Upload from Google Colab Drive (`canoz3/eristem-history-coach-14b-v52-sft`)

The Model Card, LICENSE, Modelfile, `prompt_contract.py`, inference scripts, and verified `eval_summary.json` are already published at:
`https://huggingface.co/canoz3/eristem-history-coach-14b-v52-sft`

To attach the trained weights directly from Google Drive without downloading 15.7 GB locally, run this **single cell in Google Colab**:

```python
!pip install -q huggingface_hub
from google.colab import drive
from huggingface_hub import HfApi, login

drive.mount("/content/drive")
login()  # Paste your HF write token

REPO_ID = "canoz3/eristem-history-coach-14b-v52-sft"
api = HfApi()

# 1) Upload verified SFT DoRA+rsLoRA adapter (~265 MB, ~10 seconds)
api.upload_folder(
    folder_path="/content/drive/MyDrive/eristem/history-coach-14b-v52/sft_adapter",
    path_in_repo="sft_adapter",
    repo_id=REPO_ID,
    repo_type="model",
    ignore_patterns=["_COMPLETE.json"],
)
print("✅ sft_adapter/ uploaded!")

# 2) Upload Q8_0 GGUF (15.7 GB, ~2-3 min on Colab network) for 1-click llama.cpp / Ollama serving
api.upload_file(
    path_or_fileobj="/content/drive/MyDrive/eristem/history-coach-14b-v52/history-coach-sft-q8_0.gguf",
    path_in_repo="history-coach-sft-q8_0.gguf",
    repo_id=REPO_ID,
    repo_type="model",
)
print("✅ All weights live at:", f"https://huggingface.co/{REPO_ID}")
```
