"""Private Kaggle V5 TTS worker. Attach the verified V5 model and reference WAV."""
from __future__ import annotations
import base64, io, os, time
from pathlib import Path
import requests

def secret(name: str) -> str:
    value=os.getenv(name, "").strip()
    if value: return value
    from kaggle_secrets import UserSecretsClient
    return UserSecretsClient().get_secret(name).strip()

def load():
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model_dir=Path(os.environ.get("ERISTEM_V5_MODEL_DIR", "/kaggle/input/eristem-v5-model"))
    reference=Path(os.environ.get("ERISTEM_V5_REFERENCE_WAV", "/kaggle/input/eristem-v5-reference/reference.wav"))
    if not torch.cuda.is_available() or not model_dir.is_dir() or not reference.is_file(): raise RuntimeError("verified_v5_model_and_reference_required")
    return ChatterboxMultilingualTTS.from_local(str(model_dir), device="cuda", t3_model="v3"), reference

def main():
    import numpy as np, soundfile as sf, torch
    bridge, token=secret("ERISTEM_TTS_BRIDGE_URL").rstrip("/"), secret("ERISTEM_TTS_WORKER_TOKEN")
    model, reference=load(); headers={"X-Kaggle-Tts-Worker-Token":token}
    while True:
        response=requests.get(f"{bridge}/v1/kaggle-tts/worker/jobs/next",headers=headers,timeout=35)
        if response.status_code==204: time.sleep(2); continue
        response.raise_for_status(); job=response.json(); started=time.monotonic()
        with torch.inference_mode(): samples=model.generate(job["text"],language_id="tr",audio_prompt_path=str(reference)).detach().float().cpu().numpy().squeeze()
        if samples.ndim!=1 or not samples.size or not np.isfinite(samples).all(): raise RuntimeError("invalid_audio")
        output=io.BytesIO(); sf.write(output, samples*0.60, model.sr, format="WAV", subtype="PCM_16")
        result={"lease_token":job["lease_token"],"wav_base64":base64.b64encode(output.getvalue()).decode(),"model":"chatterbox-v3-t3-v5","synthesis_ms":int((time.monotonic()-started)*1000)}
        requests.post(f"{bridge}/v1/kaggle-tts/worker/jobs/{job['id']}/result",headers=headers,json=result,timeout=65).raise_for_status()
if __name__ == "__main__": main()
