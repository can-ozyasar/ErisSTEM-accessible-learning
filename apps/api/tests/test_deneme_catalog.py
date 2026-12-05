"""Tests for multi-deneme catalog resolution, fail-closed integrity, and session isolation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pymupdf
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.exam_practice import (
    AytHistoryExamPack,
    DenemeCatalog,
    ExamStore,
    _load_catalog,
)
from app.job_store import make_session_factory
from app.learning_operations import LearningOperationsStore
from app.learning_routes import learning_router


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _make_sourced_question(qid: str, stem: str, correct_label: str = "B", evidence: list | None = None) -> dict:
    return {
        "id": qid,
        "authorship": "licensed_local_pilot" if evidence else "sourced_deneme_local_pilot",
        "review_method": "license_bound_pdf_crop_review" if evidence else "source_pdf_answer_key_verified",
        "review_artifact_checksum": "c" * 64,
        "topic": "AYT Tarih-1",
        "outcome": "Deneme sorusu çözme",
        "split": "pilot",
        "question": stem,
        "spoken_question": stem,
        "choices": ["Birinci şık", "İkinci şık", "Üçüncü şık", "Dördüncü şık", "Beşinci şık"],
        "correct_label": correct_label,
        "explanation": "Kaynaklı açıklama iki koçluk turundan sonra açılır." if evidence else "Resmî PDF cevap anahtarına göre doğrulandı.",
        "evidence": evidence or [],
        "final_bundle_verified": bool(evidence),
        "visual_dependency": False,
        "visual_description_reviewed": False,
        "status": "approved",
    }


def _setup_catalog(tmp_path: Path, monkeypatch) -> tuple[TestClient, Path, Path]:
    meb_pdf = tmp_path / "meb-test.pdf"
    with pymupdf.open() as pdf:
        pdf.new_page(width=200, height=200)
        pdf.save(meb_pdf)
    meb_checksum = _sha256_bytes(meb_pdf.read_bytes())

    evidence = [{
        "source_checksum": meb_checksum,
        "page": 1,
        "bbox": [1.0, 1.0, 10.0, 10.0],
        "source_id": "meb-test-source",
        "source_kind": "meb_textbook",
        "quote": "Mondros Ateşkes Antlaşması sonrasında Anadolu işgal edildi.",
        "role": "primary",
    }]
    meb_source = {
        "id": "meb-test-source",
        "kind": "meb_textbook",
        "title": "MEB Tarih Test Kitabı",
        "canonical_url": "https://ogm.meb.gov.tr/kitap/test.pdf",
        "source_checksum": meb_checksum,
        "relative_path": meb_pdf.name,
        "page_count": 1,
    }

    pack1 = {
        "schema": "ayt-history-exam-pack-v1",
        "pack_id": "deneme-kitabi-01",
        "content_mode": "sourced_deneme_local_pilot",
        "licensed_question_source_checksum": "a" * 64,
        "question_source_name": "tum-dersler-deneme.pdf",
        "answer_key_checksum": "d" * 64,
        "category_id": "deneme_kitabi",
        "pack_title": "1. Deneme",
        "pack_subtitle": "Deneme Kitabı · Tarih-1",
        "student_publication_allowed": False,
        "sources": [meb_source],
        "questions": [
            _make_sourced_question("deneme-01-q01", "Mondros sonrası işgallere karşı ilk tepki ne olmuştur?", "B", evidence),
            _make_sourced_question("deneme-01-q02", "Amasya Genelgesi'nin temel amacı aşağıdakilerden hangisidir?", "A", None),
        ],
    }
    pack2 = {
        "schema": "ayt-history-exam-pack-v1",
        "pack_id": "tarama-01",
        "content_mode": "sourced_deneme_local_pilot",
        "licensed_question_source_checksum": "e" * 64,
        "question_source_name": "ayt-tarama-testi.pdf",
        "answer_key_checksum": "f" * 64,
        "category_id": "tarama_testleri",
        "pack_title": "Tarama Testi 1",
        "pack_subtitle": "Tarih ve Zaman",
        "student_publication_allowed": False,
        "sources": [],
        "questions": [
            _make_sourced_question("tarama-01-q01", "Tarih biliminin yöntem aşamalarından hangisi ilk sırada yer alır?", "C", None),
        ],
    }

    packs_dir = tmp_path / "packs"
    packs_dir.mkdir()
    p1_bytes = json.dumps(pack1, ensure_ascii=False).encode("utf-8")
    p2_bytes = json.dumps(pack2, ensure_ascii=False).encode("utf-8")
    (packs_dir / "deneme-kitabi-01.json").write_bytes(p1_bytes)
    (packs_dir / "tarama-01.json").write_bytes(p2_bytes)

    catalog = {
        "schema": "ayt-history-deneme-catalog-v1",
        "default_pack_id": "deneme-kitabi-01",
        "categories": [
            {"id": "deneme_kitabi", "title": "Deneme Kitabı", "description": "15 deneme"},
            {"id": "tarama_testleri", "title": "Tarama Testleri", "description": "26 tarama testi"},
        ],
        "packs": [
            {
                "pack_id": "deneme-kitabi-01",
                "category_id": "deneme_kitabi",
                "title": "1. Deneme",
                "subtitle": "Deneme Kitabı · Tarih-1",
                "relative_path": "packs/deneme-kitabi-01.json",
                "question_count": 2,
                "verified_evidence_count": 1,
                "pack_checksum": _sha256_bytes(p1_bytes),
            },
            {
                "pack_id": "tarama-01",
                "category_id": "tarama_testleri",
                "title": "Tarama Testi 1",
                "subtitle": "Tarih ve Zaman",
                "relative_path": "packs/tarama-01.json",
                "question_count": 1,
                "verified_evidence_count": 0,
                "pack_checksum": _sha256_bytes(p2_bytes),
            },
        ],
    }
    catalog_path = tmp_path / "deneme-catalog-v1.json"
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False), encoding="utf-8")

    monkeypatch.setenv("AYT_HISTORY_SOURCE_ROOT", str(tmp_path))
    monkeypatch.setenv("AYT_HISTORY_EXAM_CATALOG", str(catalog_path))
    monkeypatch.delenv("AYT_HISTORY_EXAM_PACK", raising=False)

    store = LearningOperationsStore(make_session_factory(f"sqlite:///{tmp_path / 'test.db'}"))
    exams = ExamStore(store)
    app = FastAPI()
    app.include_router(learning_router(store, exams))
    return TestClient(app), catalog_path, packs_dir


def test_catalog_availability_and_multi_pack_sessions(tmp_path, monkeypatch):
    from app import learning_routes

    client, _, _ = _setup_catalog(tmp_path, monkeypatch)
    headers = {"X-Role": "student"}

    avail = client.get("/v1/student/exams/availability", headers=headers)
    assert avail.status_code == 200
    body = avail.json()
    assert body["catalog_enabled"] is True
    assert body["total_pack_count"] == 2
    assert body["total_question_count"] == 3
    assert [p["pack_id"] for p in body["packs"]] == ["deneme-kitabi-01", "tarama-01"]
    assert "correct_label" not in json.dumps(body)

    # Start session for tarama-01 explicitly
    s_tarama = client.post("/v1/student/exams/sessions", headers=headers, json={
        "profile_id": "yks-reader-2026", "slot_id": "ayt",
        "arrangement_confirmed": True, "mode": "short", "short_minutes": 5,
        "pack_id": "tarama-01",
    })
    assert s_tarama.status_code == 201
    tarama_data = s_tarama.json()
    assert tarama_data["pack_id"] == "tarama-01"
    assert [q["id"] for q in tarama_data["questions"]] == ["tarama-01-q01"]

    # Audio resolves against the session's own pack_id (tarama-01), not default pack!
    spoken_texts = []
    monkeypatch.setattr(learning_routes, "synthesize_history_text", lambda text: spoken_texts.append(text) or b"RIFF" + b"\x00" * 40)
    audio_resp = client.get(f"/v1/student/exams/sessions/{tarama_data['id']}/questions/tarama-01-q01/audio/stem", headers=headers)
    assert audio_resp.status_code == 200
    assert "Tarih biliminin yöntem" in spoken_texts[0]

    # Unknown pack_id fails closed with 404
    missing = client.post("/v1/student/exams/sessions", headers=headers, json={
        "profile_id": "yks-reader-2026", "slot_id": "ayt",
        "arrangement_confirmed": True, "pack_id": "nonexistent-pack",
    })
    assert missing.status_code == 404

    # Start default pack (deneme-kitabi-01) and test mixed evidence/unverified finish & coaching
    s_deneme = client.post("/v1/student/exams/sessions", headers=headers, json={
        "profile_id": "yks-reader-2026", "slot_id": "ayt",
        "arrangement_confirmed": True,
    }).json()
    assert s_deneme["pack_id"] == "deneme-kitabi-01"
    assert len(s_deneme["questions"]) == 2

    # Wrong answers on both questions
    saved = client.put(f"/v1/student/exams/sessions/{s_deneme['id']}/answer", headers=headers, json={
        "revision": s_deneme["revision"], "question_id": "deneme-01-q01", "answer": "option-1",
    }).json()
    saved = client.put(f"/v1/student/exams/sessions/{s_deneme['id']}/answer", headers=headers, json={
        "revision": saved["revision"], "question_id": "deneme-01-q02", "answer": "option-2",
    }).json()

    finished = client.post(f"/v1/student/exams/sessions/{s_deneme['id']}/finish", headers=headers, json={
        "revision": saved["revision"],
    }).json()
    r1 = next(r for r in finished["results"] if r["question_id"] == "deneme-01-q01")
    r2 = next(r for r in finished["results"] if r["question_id"] == "deneme-01-q02")
    # Evidence-backed question hides the answer until the student requests it.
    assert r1["source_available"] is True
    assert r1["correct_answer"] is None
    source = client.post(
        f"/v1/student/exams/sessions/{s_deneme['id']}/review/deneme-01-q01/source",
        headers=headers, json={"revision": finished["revision"]},
    ).json()
    assert source["cards"][0]["source_title"] == "MEB Tarih Test Kitabı"
    assert source["cards"][0]["page"] == 1
    # Unverified-coaching deneme question reveals PDF answer key option after finish, with coaching closed
    assert r2["source_available"] is False
    assert r2["correct_answer"] == "Birinci şık"
    assert r2["explanation"] is None

    coach_unverified = client.post(
        f"/v1/student/exams/sessions/{s_deneme['id']}/review/deneme-01-q02/coach",
        headers=headers,
        json={"revision": source["exam"]["revision"], "turn": 1, "learner_response": ""},
    ).json()
    assert coach_unverified["reply"]["stage"] == "source_unavailable"
    assert coach_unverified["reply"]["retrieval_performed"] is False


def test_catalog_rejects_tampered_pack_checksum(tmp_path, monkeypatch):
    client, _, packs_dir = _setup_catalog(tmp_path, monkeypatch)
    (packs_dir / "tarama-01.json").write_text('{"tampered": true}', encoding="utf-8")
    resp = client.post("/v1/student/exams/sessions", headers={"X-Role": "student"}, json={
        "profile_id": "yks-reader-2026", "slot_id": "ayt",
        "arrangement_confirmed": True, "pack_id": "tarama-01",
    })
    assert resp.status_code == 503


def test_sourced_question_rejects_unverified_bundle_claim_and_visuals():
    bad = _make_sourced_question("bad-01", "Aşağıdaki haritaya göre hangi devlet daha güçlüdür?", "A", None)
    with pytest.raises(ValueError, match="Görsel veya tabloya bağımlı"):
        AytHistoryExamPack.model_validate({
            "schema": "ayt-history-exam-pack-v1",
            "pack_id": "bad-pack",
            "content_mode": "sourced_deneme_local_pilot",
            "licensed_question_source_checksum": "a" * 64,
            "answer_key_checksum": "b" * 64,
            "sources": [],
            "questions": [bad],
        })


def test_format_question_texts_separates_premises_and_bullets():
    from app.pipeline.build_deneme_catalog import _format_question_texts

    raw = (
        "Mustafa Kemal'in okuduğu okullar şunlardır:\n\n"
        "I. Selanik Şemsi Efendi Mektebi\n\n"
        "II. Manastır Askerî İdadisi\n\n"
        "Kronolojik sıra hangisidir?"
    )
    display, spoken = _format_question_texts(raw)
    assert "I. Selanik Şemsi Efendi Mektebi\nII. Manastır Askerî İdadisi" in display
    assert "Birinci öncül: Selanik Şemsi Efendi Mektebi." in spoken
    assert "İkinci öncül: Manastır Askerî İdadisi." in spoken

    bullet_raw = "Özellikler: • Birinci özellik • İkinci özellik\n\nHangisidir?"
    b_display, b_spoken = _format_question_texts(bullet_raw)
    assert "\n\n• Birinci özellik\n• İkinci özellik\n\nHangisidir?" in b_display
    assert "Özellikler: Birinci özellik. İkinci özellik. Hangisidir?" == b_spoken


def test_real_private_deneme_catalog_validates_if_present():
    catalog_path = Path(__file__).resolve().parents[3] / "data/private/ayt-history-exam/deneme-catalog-v1.json"
    if not catalog_path.exists():
        pytest.skip("Private deneme catalog not built in this environment.")
    loaded = _load_catalog(str(catalog_path))
    assert loaded is not None
    catalog, base = loaded
    assert isinstance(catalog, DenemeCatalog)
    assert len(catalog.packs) >= 50
    for entry in catalog.packs:
        pack_path = base.parent / entry.relative_path
        assert hashlib.sha256(pack_path.read_bytes()).hexdigest() == entry.pack_checksum
        pack = AytHistoryExamPack.model_validate_json(pack_path.read_bytes())
        assert len(pack.questions) == entry.question_count
