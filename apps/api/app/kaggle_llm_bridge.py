"""Opt-in asynchronous bridge for a private Kaggle GPU notebook.

Kaggle notebooks are short-lived workers, not a stable inference server.  The
bridge therefore exposes a lease-based queue: a notebook polls for a job and
posts one bounded result.  It is disabled unless the local operator configures
both the feature flag and a secret worker token.
"""
from __future__ import annotations

import os
import secrets
import time
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import delete, select

from .auth import Role, require_roles
from .learning_operations import LearningRecord

KIND = "kaggle_llm"
MODULE_ID = "kaggle-llm-bridge-v1"
LEASE_SECONDS = 15 * 60


class StrictInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class KaggleLlmJobCreate(StrictInput):
    prompt: str = Field(min_length=1, max_length=6000)
    max_tokens: int = Field(default=96, ge=16, le=192)
    external_processing_confirmed: bool


class KaggleLlmWorkerResult(StrictInput):
    lease_token: str = Field(min_length=32, max_length=128)
    text: str = Field(min_length=1, max_length=1000)
    model: str = Field(min_length=1, max_length=160)
    first_token_ms: int | None = Field(default=None, ge=0, le=3_600_000)
    full_response_ms: int = Field(ge=0, le=3_600_000)


def _now() -> datetime:
    return datetime.now(UTC)


def _stamp(value: datetime) -> str:
    return value.isoformat()


def _read_time(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=UTC)


class KaggleLlmBridgeStore:
    def __init__(self, sessions):
        self.sessions = sessions

    @staticmethod
    def enabled() -> bool:
        return os.getenv("KAGGLE_LLM_BRIDGE_ENABLED", "").casefold() in {"1", "true", "yes"}

    @staticmethod
    def worker_token() -> str:
        return os.getenv("KAGGLE_LLM_WORKER_TOKEN", "").strip()

    def _require_enabled(self) -> None:
        if not self.enabled() or not self.worker_token():
            raise HTTPException(503, "Kaggle LLM köprüsü yerel yapılandırmada etkin değil")

    @staticmethod
    def public(record: LearningRecord) -> dict:
        payload = record.payload
        return {
            "id": record.id,
            "status": payload["status"],
            "created_at": payload["created_at"],
            "updated_at": payload["updated_at"],
            "max_tokens": payload["max_tokens"],
            "model": payload.get("model"),
            "first_token_ms": payload.get("first_token_ms"),
            "full_response_ms": payload.get("full_response_ms"),
            "result_available": "text" in payload,
            "error_code": payload.get("error_code"),
            "revision": record.revision,
        }

    def create(self, item: KaggleLlmJobCreate) -> dict:
        self._require_enabled()
        if item.external_processing_confirmed is not True:
            raise HTTPException(422, "Kaggle'a gönderim için dış işleme onayı gerekli")
        now = _now()
        record = LearningRecord(
            id=f"kllm:{uuid4().hex}", kind=KIND, module_id=MODULE_ID,
            payload={"status": "queued", "prompt": item.prompt, "max_tokens": item.max_tokens,
                     "created_at": _stamp(now), "updated_at": _stamp(now)}, revision=1,
        )
        with self.sessions() as session:
            session.add(record)
            session.commit()
            session.refresh(record)
            return self.public(record)

    def get(self, job_id: str, *, include_result: bool = False) -> dict:
        with self.sessions() as session:
            record = session.get(LearningRecord, job_id)
            if record is None or record.kind != KIND or record.module_id != MODULE_ID:
                raise HTTPException(404, "Kaggle LLM işi bulunamadı")
            response = self.public(record)
            if include_result and record.payload.get("status") == "succeeded":
                response["text"] = record.payload["text"]
            return response

    def wait_for_result(self, job_id: str, timeout_seconds: float = 55) -> dict | None:
        """Keep one browser request open while an already-warm GPU responds.

        This avoids making the learner's browser poll a saved job every few
        seconds.  A timeout still permits the normal asynchronous fallback.
        """
        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            result = self.get(job_id, include_result=True)
            if result["status"] == "succeeded":
                return result
            time.sleep(0.25)
        return None

    def delete(self, job_id: str) -> None:
        with self.sessions() as session:
            removed = session.execute(delete(LearningRecord).where(
                LearningRecord.id == job_id, LearningRecord.kind == KIND,
                LearningRecord.module_id == MODULE_ID,
            ))
            session.commit()
        if removed.rowcount != 1:
            raise HTTPException(404, "Kaggle LLM işi bulunamadı")

    def _verify_worker(self, supplied: str | None) -> None:
        self._require_enabled()
        if not supplied or not secrets.compare_digest(supplied, self.worker_token()):
            raise HTTPException(403, "Kaggle işçi kimliği geçersiz")

    def next_for_worker(self, supplied_token: str | None) -> dict | None:
        self._verify_worker(supplied_token)
        now = _now()
        with self.sessions.begin() as session:
            records = list(session.scalars(select(LearningRecord).where(
                LearningRecord.kind == KIND, LearningRecord.module_id == MODULE_ID,
            ).order_by(LearningRecord.id).with_for_update(skip_locked=True)))
            for record in records:
                lease_until = _read_time(record.payload.get("lease_expires_at"))
                if record.payload.get("status") == "running" and lease_until and lease_until <= now:
                    record.payload = {**record.payload, "status": "queued", "lease_token": None,
                                      "lease_expires_at": None, "updated_at": _stamp(now),
                                      "error_code": "worker_lease_expired"}
            candidate = next((item for item in records if item.payload.get("status") == "queued"), None)
            if candidate is None:
                return None
            lease_token = secrets.token_urlsafe(32)
            payload = {**candidate.payload, "status": "running", "lease_token": lease_token,
                       "lease_expires_at": _stamp(now + timedelta(seconds=LEASE_SECONDS)),
                       "updated_at": _stamp(now), "error_code": None}
            candidate.payload = payload
            candidate.revision += 1
            return {"id": candidate.id, "prompt": payload["prompt"], "max_tokens": payload["max_tokens"],
                    "lease_token": lease_token}

    def complete(self, job_id: str, supplied_token: str | None, result: KaggleLlmWorkerResult) -> None:
        self._verify_worker(supplied_token)
        now = _now()
        with self.sessions.begin() as session:
            record = session.get(LearningRecord, job_id, with_for_update=True)
            if record is None or record.kind != KIND or record.module_id != MODULE_ID:
                raise HTTPException(404, "Kaggle LLM işi bulunamadı")
            if record.payload.get("status") != "running" or not secrets.compare_digest(
                str(record.payload.get("lease_token") or ""), result.lease_token,
            ):
                raise HTTPException(409, "Kaggle LLM işi geçerli bir işçi kiralamasında değil")
            lease_until = _read_time(record.payload.get("lease_expires_at"))
            if lease_until is None or lease_until < now:
                raise HTTPException(409, "Kaggle LLM işçi kiralaması sona erdi")
            record.payload = {**record.payload, "status": "succeeded", "text": result.text,
                              "model": result.model, "first_token_ms": result.first_token_ms,
                              "full_response_ms": result.full_response_ms, "lease_token": None,
                              "lease_expires_at": None, "updated_at": _stamp(now)}
            record.revision += 1


def kaggle_llm_router(sessions) -> APIRouter:
    store = KaggleLlmBridgeStore(sessions)
    router = APIRouter(prefix="/v1", tags=["kaggle-llm"])
    teacher = Depends(require_roles(Role.TEACHER, Role.ADMIN))

    @router.post("/teacher/kaggle-llm/jobs", status_code=201)
    def create_job(item: KaggleLlmJobCreate, _: Role = teacher):
        return store.create(item)

    @router.get("/teacher/kaggle-llm/jobs/{job_id}")
    def get_job(job_id: str, _: Role = teacher):
        return store.get(job_id, include_result=True)

    @router.delete("/teacher/kaggle-llm/jobs/{job_id}", status_code=204)
    def delete_job(job_id: str, _: Role = teacher):
        store.delete(job_id)
        return Response(status_code=204)

    @router.get("/kaggle-llm/worker/jobs/next", status_code=200)
    def next_job(x_kaggle_worker_token: str | None = Header(default=None)):
        job = store.next_for_worker(x_kaggle_worker_token)
        return Response(status_code=204) if job is None else job

    @router.post("/kaggle-llm/worker/jobs/{job_id}/result", status_code=204)
    def complete_job(job_id: str, result: KaggleLlmWorkerResult,
                     x_kaggle_worker_token: str | None = Header(default=None)):
        store.complete(job_id, x_kaggle_worker_token, result)
        return Response(status_code=204)

    return router
