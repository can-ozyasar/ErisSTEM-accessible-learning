"""Opt-in, private Kaggle TTS batch bridge; never a student realtime endpoint."""
from __future__ import annotations

import base64
import binascii
import hashlib
import os
import secrets
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import delete, select

from .auth import Role, require_roles
from .learning_operations import LearningRecord

KIND = "kaggle_tts"
MODULE_ID = "kaggle-tts-bridge-v1"
LEASE_SECONDS = 20 * 60
MAX_WAV_BYTES = 8 * 1024 * 1024


class StrictInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class TtsJobCreate(StrictInput):
    text: str = Field(min_length=1, max_length=1_200)
    voice_version: str = Field(min_length=1, max_length=120, pattern=r"^[A-Za-z0-9._-]+$")
    external_processing_confirmed: bool


class TtsWorkerResult(StrictInput):
    lease_token: str = Field(min_length=32, max_length=128)
    wav_base64: str = Field(min_length=60, max_length=12_000_000)
    model: str = Field(min_length=1, max_length=160)
    synthesis_ms: int = Field(ge=0, le=3_600_000)


def _now() -> datetime:
    return datetime.now(UTC)


def _stamp(value: datetime) -> str:
    return value.isoformat()


def _read_time(value: object) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


class KaggleTtsStore:
    def __init__(self, sessions):
        self.sessions = sessions

    @staticmethod
    def enabled() -> bool:
        return os.getenv("KAGGLE_TTS_BRIDGE_ENABLED", "").casefold() in {"1", "true", "yes"}

    @staticmethod
    def worker_token() -> str:
        return os.getenv("KAGGLE_TTS_WORKER_TOKEN", "").strip()

    @staticmethod
    def root() -> Path:
        root = Path(os.getenv("KAGGLE_TTS_OUTPUT_ROOT", "/private/tts-cache/kaggle")).resolve()
        root.mkdir(parents=True, exist_ok=True)
        return root

    def _require_enabled(self) -> None:
        if not self.enabled() or not self.worker_token():
            raise HTTPException(503, "Kaggle TTS köprüsü yerel yapılandırmada etkin değil")

    @staticmethod
    def public(record: LearningRecord) -> dict:
        payload = record.payload
        return {"id": record.id, "status": payload["status"], "voice_version": payload["voice_version"],
                "created_at": payload["created_at"], "updated_at": payload["updated_at"],
                "model": payload.get("model"), "synthesis_ms": payload.get("synthesis_ms"),
                "audio_available": "audio_sha256" in payload, "audio_sha256": payload.get("audio_sha256"),
                "error_code": payload.get("error_code"), "revision": record.revision}

    def create(self, item: TtsJobCreate) -> dict:
        self._require_enabled()
        if item.external_processing_confirmed is not True:
            raise HTTPException(422, "Kaggle'a gönderim için dış işleme onayı gerekli")
        now = _now()
        record = LearningRecord(id=f"ktts:{uuid4().hex}", kind=KIND, module_id=MODULE_ID,
            payload={"status": "queued", "text": item.text, "voice_version": item.voice_version,
                     "created_at": _stamp(now), "updated_at": _stamp(now)}, revision=1)
        with self.sessions() as session:
            session.add(record); session.commit(); session.refresh(record)
            return self.public(record)

    def get(self, job_id: str) -> LearningRecord:
        with self.sessions() as session:
            record = session.get(LearningRecord, job_id)
            if record is None or record.kind != KIND or record.module_id != MODULE_ID:
                raise HTTPException(404, "Kaggle TTS işi bulunamadı")
            session.expunge(record)
            return record

    def list(self, limit: int = 20) -> list[dict]:
        """Return recent job metadata only; submitted text stays private."""
        with self.sessions() as session:
            rows = list(session.scalars(select(LearningRecord).where(
                LearningRecord.kind == KIND, LearningRecord.module_id == MODULE_ID
            )))
            rows.sort(key=lambda row: str(row.payload.get("created_at", "")), reverse=True)
            rows = rows[:limit]
            return [self.public(row) for row in rows]

    def delete(self, job_id: str) -> None:
        record = self.get(job_id)
        filename = record.payload.get("audio_file")
        with self.sessions() as session:
            session.execute(delete(LearningRecord).where(LearningRecord.id == job_id)); session.commit()
        if isinstance(filename, str):
            (self.root() / filename).unlink(missing_ok=True)

    def _verify(self, token: str | None) -> None:
        self._require_enabled()
        if not token or not secrets.compare_digest(token, self.worker_token()):
            raise HTTPException(403, "Kaggle TTS işçi kimliği geçersiz")

    def next_for_worker(self, token: str | None) -> dict | None:
        self._verify(token); now = _now()
        with self.sessions.begin() as session:
            rows = list(session.scalars(select(LearningRecord).where(LearningRecord.kind == KIND, LearningRecord.module_id == MODULE_ID).order_by(LearningRecord.id).with_for_update(skip_locked=True)))
            for row in rows:
                if row.payload.get("status") == "running" and (_read_time(row.payload.get("lease_expires_at")) or now) <= now:
                    row.payload = {**row.payload, "status": "queued", "lease_token": None, "lease_expires_at": None, "error_code": "worker_lease_expired", "updated_at": _stamp(now)}
            row = next((item for item in rows if item.payload.get("status") == "queued"), None)
            if row is None: return None
            lease = secrets.token_urlsafe(32)
            row.payload = {**row.payload, "status": "running", "lease_token": lease, "lease_expires_at": _stamp(now + timedelta(seconds=LEASE_SECONDS)), "updated_at": _stamp(now), "error_code": None}; row.revision += 1
            return {"id": row.id, "text": row.payload["text"], "voice_version": row.payload["voice_version"], "lease_token": lease}

    def complete(self, job_id: str, token: str | None, result: TtsWorkerResult) -> None:
        self._verify(token)
        try: audio = base64.b64decode(result.wav_base64, validate=True)
        except (ValueError, binascii.Error) as error: raise HTTPException(422, "Geçersiz WAV kodlaması") from error
        if not 44 <= len(audio) <= MAX_WAV_BYTES or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
            raise HTTPException(422, "Geçersiz veya sınırı aşan WAV")
        now = _now()
        with self.sessions.begin() as session:
            row = session.get(LearningRecord, job_id, with_for_update=True)
            if row is None or row.kind != KIND or row.payload.get("status") != "running" or not secrets.compare_digest(str(row.payload.get("lease_token") or ""), result.lease_token): raise HTTPException(409, "Kaggle TTS işi geçerli kiralamada değil")
            name = f"{job_id[5:]}-{hashlib.sha256(audio).hexdigest()[:16]}.wav"; target = self.root() / name
            with NamedTemporaryFile(dir=self.root(), prefix=".ktts-", suffix=".tmp", delete=False) as temp: temp.write(audio); Path(temp.name).replace(target)
            row.payload = {**row.payload, "status": "succeeded", "lease_token": None, "lease_expires_at": None, "updated_at": _stamp(now), "model": result.model, "synthesis_ms": result.synthesis_ms, "audio_file": name, "audio_sha256": hashlib.sha256(audio).hexdigest()}; row.revision += 1


def kaggle_tts_router(sessions) -> APIRouter:
    store = KaggleTtsStore(sessions); router = APIRouter(prefix="/v1", tags=["kaggle-tts"]); teacher = Depends(require_roles(Role.TEACHER, Role.ADMIN))
    @router.post("/teacher/kaggle-tts/jobs", status_code=201)
    def create(item: TtsJobCreate, _: Role = teacher): return store.create(item)
    @router.get("/teacher/kaggle-tts/jobs")
    def list_jobs(_: Role = teacher): return store.list()
    @router.get("/teacher/kaggle-tts/jobs/{job_id}")
    def get(job_id: str, _: Role = teacher): return store.public(store.get(job_id))
    @router.get("/teacher/kaggle-tts/jobs/{job_id}/audio")
    def audio(job_id: str, _: Role = teacher):
        record = store.get(job_id); name = record.payload.get("audio_file")
        if record.payload.get("status") != "succeeded" or not isinstance(name, str): raise HTTPException(409, "TTS sesi henüz hazır değil")
        body = (store.root() / name).read_bytes(); return Response(body, media_type="audio/wav", headers={"Cache-Control": "no-store"})
    @router.delete("/teacher/kaggle-tts/jobs/{job_id}", status_code=204)
    def delete_job(job_id: str, _: Role = teacher): store.delete(job_id); return Response(status_code=204)
    @router.get("/kaggle-tts/worker/jobs/next")
    def next_job(x_kaggle_tts_worker_token: str | None = Header(default=None)): return Response(status_code=204) if (job := store.next_for_worker(x_kaggle_tts_worker_token)) is None else job
    @router.post("/kaggle-tts/worker/jobs/{job_id}/result", status_code=204)
    def complete(job_id: str, result: TtsWorkerResult, x_kaggle_tts_worker_token: str | None = Header(default=None)): store.complete(job_id, x_kaggle_tts_worker_token, result); return Response(status_code=204)
    return router
