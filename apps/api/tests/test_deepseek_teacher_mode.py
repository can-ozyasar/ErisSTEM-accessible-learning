"""Teacher-mode DeepSeek coach: explanation switch, negative-root detection and date-fabrication gate."""
from __future__ import annotations

import json

import pytest

from app import deepseek_exam_coach as dsc
from app.tutor_coach import CoachContext


def _context() -> CoachContext:
    return CoachContext(
        question_id="q1",
        question_text="Aşağıdakilerden hangisi Lozan Antlaşması'nda yer almaz?",
        choice_text="Boğazlar komisyonu",
        section_title="AYT Tarih",
        source_ids=["s1"],
        evidence="primary: Lozan Antlaşması 1923 yılında imzalandı ve kapitülasyonlar kaldırıldı.",
        error_type="genel",
        choices=("Kapitülasyonların kaldırılması", "Sınırların belirlenmesi", "Boğazlar komisyonu"),
    )


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_COACH_ENABLED", "true")
    monkeypatch.setenv("DEEPSEEK_SOURCE_PROCESSING_AUTHORIZED", "true")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")


def _fake(text: str):
    def call(request, key, timeout):
        return {"choices": [{"message": {"content": json.dumps({"aciklama": text})}}]}
    return call


def test_explanation_request_detection():
    assert dsc.wants_explanation("bilmiyorum soruyu anlayamadım")
    assert dsc.wants_explanation("Açıkla lütfen")
    assert not dsc.wants_explanation("bence A şıkkı")


def test_negative_root_detected():
    assert dsc.question_direction("Hangisi Lozan'da yer almaz?").startswith("OLUMSUZ")
    assert dsc.question_direction("Hangisi Lozan'da yer alır?") == "OLUMLU"


def test_teach_accepts_grounded_explanation():
    text = ("Soru Lozan'da yer almayanı soruyor, yani doğru şık ifadenin yanlışı. Kaynağa göre 1923 yılında imzalanan "
            "antlaşmada kapitülasyonlar kaldırıldı. Bu yüzden sınırlar ve kapitülasyon doğru bilgi, boğazlar komisyonu "
            "ise bu soruda aradığımız şıktır. Şimdi bana kapitülasyon nedir, kısaca söyler misin?")
    assert dsc.teach(_context(), "bilmiyorum açıkla", 2, request_fn=_fake(text)) == text


def test_teach_rejects_fabricated_year():
    text = ("Soru Lozan'ı soruyor. Antlaşma 1920 yılında imzalandı ve kapitülasyonlar kaldırıldı. Bu yüzden doğru şık "
            "boğazlar komisyonudur. Şimdi kapitülasyon nedir, söyler misin bana kısaca açıklayarak?")
    diagnostic: dict = {}
    assert dsc.teach(_context(), "anlat", 2, request_fn=_fake(text), diagnostic=diagnostic) is None
    assert diagnostic["reason"] == "ungrounded_year"


def test_curated_deneme_1_5_evidence_replaces_noise():
    from app.exam_practice import _usable_evidence

    hz_omer = _usable_evidence({"id": "deneme-01-q27-00f81dad", "evidence": [{"quote": "Devletçilik"}]})
    assert hz_omer
    assert all("Devletçilik" not in item["quote"] for item in hz_omer)
    missing_before = _usable_evidence({"id": "ai-reviewed-9f865cf445108b98e2b8", "evidence": []})
    assert len(missing_before) >= 1
