import base64

from fastapi.testclient import TestClient

from app.main import app


def _wav():
    return b"RIFF" + (36).to_bytes(4, "little") + b"WAVEfmt " + b"\0" * 32


def test_tts_bridge_requires_opt_in_and_validates_worker_wav(monkeypatch, tmp_path):
    monkeypatch.setenv("KAGGLE_TTS_OUTPUT_ROOT", str(tmp_path))
    monkeypatch.setenv("KAGGLE_TTS_BRIDGE_ENABLED", "true")
    monkeypatch.setenv("KAGGLE_TTS_WORKER_TOKEN", "token")
    with TestClient(app) as client:
        created = client.post("/v1/teacher/kaggle-tts/jobs", headers={"X-Role": "teacher"}, json={"text": "Onaylı metin.", "voice_version": "eristem-tts-v5-grouped-quality", "external_processing_confirmed": True})
        assert created.status_code == 201
        job_id = created.json()["id"]
        assert client.get("/v1/kaggle-tts/worker/jobs/next").status_code == 403
        lease = client.get("/v1/kaggle-tts/worker/jobs/next", headers={"X-Kaggle-Tts-Worker-Token": "token"}).json()
        result = {"lease_token": lease["lease_token"], "wav_base64": base64.b64encode(_wav()).decode(), "model": "test/tts", "synthesis_ms": 10}
        assert client.post(f"/v1/kaggle-tts/worker/jobs/{job_id}/result", headers={"X-Kaggle-Tts-Worker-Token": "token"}, json=result).status_code == 204
        assert client.get(f"/v1/teacher/kaggle-tts/jobs/{job_id}", headers={"X-Role": "teacher"}).json()["audio_available"] is True
        recent = client.get("/v1/teacher/kaggle-tts/jobs", headers={"X-Role": "teacher"})
        assert recent.status_code == 200 and recent.json()[0]["id"] == job_id
        assert "text" not in recent.json()[0]
        audio = client.get(f"/v1/teacher/kaggle-tts/jobs/{job_id}/audio", headers={"X-Role": "teacher"})
        assert audio.status_code == 200 and audio.content[:4] == b"RIFF"


def test_tts_bridge_rejects_invalid_base64(monkeypatch, tmp_path):
    monkeypatch.setenv("KAGGLE_TTS_OUTPUT_ROOT", str(tmp_path))
    monkeypatch.setenv("KAGGLE_TTS_BRIDGE_ENABLED", "true")
    monkeypatch.setenv("KAGGLE_TTS_WORKER_TOKEN", "token")
    with TestClient(app) as client:
        created = client.post("/v1/teacher/kaggle-tts/jobs", headers={"X-Role": "teacher"}, json={"text": "Onaylı metin.", "voice_version": "eristem-tts-v5-grouped-quality", "external_processing_confirmed": True})
        job_id = created.json()["id"]
        lease = client.get("/v1/kaggle-tts/worker/jobs/next", headers={"X-Kaggle-Tts-Worker-Token": "token"}).json()
        result = {"lease_token": lease["lease_token"], "wav_base64": "!" * 60, "model": "test/tts", "synthesis_ms": 10}
        assert client.post(f"/v1/kaggle-tts/worker/jobs/{job_id}/result", headers={"X-Kaggle-Tts-Worker-Token": "token"}, json=result).status_code == 422
