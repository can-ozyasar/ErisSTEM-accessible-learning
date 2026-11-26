from fastapi.testclient import TestClient

from app.main import app


def headers(role: str):
    return {"X-Role": role}


def create(client: TestClient):
    return client.post("/v1/teacher/kaggle-llm/jobs", headers=headers("teacher"), json={
        "prompt": "Yalnız kısa bir soru üret.", "max_tokens": 48,
        "external_processing_confirmed": True,
    })


def test_bridge_is_disabled_without_explicit_local_configuration(monkeypatch):
    monkeypatch.delenv("KAGGLE_LLM_BRIDGE_ENABLED", raising=False)
    monkeypatch.delenv("KAGGLE_LLM_WORKER_TOKEN", raising=False)
    with TestClient(app) as client:
        assert create(client).status_code == 503


def test_teacher_can_create_and_delete_a_job_without_prompt_in_status(monkeypatch):
    monkeypatch.setenv("KAGGLE_LLM_BRIDGE_ENABLED", "true")
    monkeypatch.setenv("KAGGLE_LLM_WORKER_TOKEN", "test-worker-token")
    with TestClient(app) as client:
        created = create(client)
        assert created.status_code == 201
        job = created.json()
        assert job["status"] == "queued"
        assert "prompt" not in job
        read = client.get(f"/v1/teacher/kaggle-llm/jobs/{job['id']}", headers=headers("teacher"))
        assert read.status_code == 200
        assert "prompt" not in read.json()
        assert client.delete(f"/v1/teacher/kaggle-llm/jobs/{job['id']}", headers=headers("teacher")).status_code == 204


def test_worker_requires_token_and_can_complete_leased_job(monkeypatch):
    monkeypatch.setenv("KAGGLE_LLM_BRIDGE_ENABLED", "true")
    monkeypatch.setenv("KAGGLE_LLM_WORKER_TOKEN", "test-worker-token")
    with TestClient(app) as client:
        job_id = create(client).json()["id"]
        assert client.get("/v1/kaggle-llm/worker/jobs/next").status_code == 403
        pulled = client.get("/v1/kaggle-llm/worker/jobs/next", headers={"X-Kaggle-Worker-Token": "test-worker-token"})
        assert pulled.status_code == 200
        lease = pulled.json()
        assert lease["id"] == job_id
        assert lease["prompt"] == "Yalnız kısa bir soru üret."
        completed = client.post(f"/v1/kaggle-llm/worker/jobs/{job_id}/result", headers={"X-Kaggle-Worker-Token": "test-worker-token"}, json={
            "lease_token": lease["lease_token"], "text": "Kaynağa göre hangi ayrıntı önemli?",
            "model": "test/qwen", "first_token_ms": 12, "full_response_ms": 45,
        })
        assert completed.status_code == 204
        status = client.get(f"/v1/teacher/kaggle-llm/jobs/{job_id}", headers=headers("teacher")).json()
        assert status["status"] == "succeeded"
        assert status["text"] == "Kaynağa göre hangi ayrıntı önemli?"


def test_job_creation_requires_explicit_external_processing_confirmation(monkeypatch):
    monkeypatch.setenv("KAGGLE_LLM_BRIDGE_ENABLED", "true")
    monkeypatch.setenv("KAGGLE_LLM_WORKER_TOKEN", "test-worker-token")
    with TestClient(app) as client:
        response = client.post("/v1/teacher/kaggle-llm/jobs", headers=headers("teacher"), json={
            "prompt": "Yalnız kısa bir soru üret.", "external_processing_confirmed": False,
        })
        assert response.status_code == 422
