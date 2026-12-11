from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import question_bank_routes
from app.job_store import make_session_factory
from app.learning_operations import LearningOperationsStore

BOOK = Path(__file__).parents[3] / "data/soru_bankasi/vip-9-sinif-tarih-soru-bankasi.pdf"
pytestmark = pytest.mark.skipif(not BOOK.is_file(), reason="Local copyrighted source not installed")


def test_teacher_review_controls_student_release(tmp_path, monkeypatch):
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.setattr(question_bank_routes, "SOURCE", BOOK)
    store = LearningOperationsStore(make_session_factory(f"sqlite:///{tmp_path / 'review.db'}"))
    app = FastAPI()
    app.include_router(question_bank_routes.question_bank_router(store))
    client = TestClient(app)
    teacher = {"X-Role": "teacher"}
    student = {"X-Role": "student"}
    base = "/v1/question-bank"

    assert client.get(f"{base}/student/questions", headers=student).json() == []
    page = client.get(f"{base}/teacher/pages/10", headers=teacher).json()
    q7 = next(item for item in page["questions"] if item["question"]["number"] == 7)
    visual = {**q7["question"], "status": "approved"}
    denied = client.put(f"{base}/teacher/questions/{visual['id']}", headers=teacher,
                        json={"question": visual, "expected_revision": 0, "reason": "Kaynak karşılaştırıldı"})
    assert denied.status_code == 422
    without_visual = {**q7["question"], "visuals": [], "status": "approved"}
    deleted = client.put(f"{base}/teacher/questions/{visual['id']}", headers=teacher,
                         json={"question": without_visual, "expected_revision": 0,
                               "reason": "Görsel denetimini atlama girişimi"})
    assert deleted.status_code == 422

    q10 = next(item for item in page["questions"] if item["question"]["number"] == 10)
    approved = {**q10["question"], "status": "approved"}
    saved = client.put(f"{base}/teacher/questions/{approved['id']}", headers=teacher,
                       json={"question": approved, "expected_revision": 0,
                             "reason": "PDF metni ve seçenekler karşılaştırıldı"})
    assert saved.status_code == 200, saved.text
    assert client.get(f"{base}/student/questions", headers=student).json() == []
    missing_rights = client.put(f"{base}/teacher/questions/{approved['id']}/usage-rights", headers=teacher,
                                json={"approved": True, "source_usage_checked": False,
                                      "rights_holder": "Test hak sahibi", "authorization_reference": "test-only-rights",
                                      "reason": "Kullanım hakkı kaydı test ediliyor", "expected_revision": 0})
    assert missing_rights.status_code == 422
    rights = client.put(f"{base}/teacher/questions/{approved['id']}/usage-rights", headers=teacher,
                        json={"approved": True, "source_usage_checked": True,
                              "rights_holder": "Test hak sahibi", "authorization_reference": "test-only-rights",
                              "reason": "Kullanım hakkı kaydı test ediliyor", "expected_revision": 0})
    assert rights.status_code == 200, rights.text
    assert client.get(f"{base}/student/questions", headers=student).json() == []
    incomplete_expert = client.put(f"{base}/teacher/history-expert-acceptance", headers=teacher,
                                   json={"approved": True, "reviewer": "Test tarih uzmanı",
                                         "evidence_reference": "test-only-expert", "scope_checked": True,
                                         "evidence_boundaries_checked": False, "coaching_boundaries_checked": True,
                                         "note": "Kapsam ve koçluk sınırı incelendi", "expected_revision": 0})
    assert incomplete_expert.status_code == 422
    expert = client.put(f"{base}/teacher/history-expert-acceptance", headers=teacher,
                        json={"approved": True, "reviewer": "Test tarih uzmanı",
                              "evidence_reference": "test-only-expert", "scope_checked": True,
                              "evidence_boundaries_checked": True, "coaching_boundaries_checked": True,
                              "note": "Kapsam, kanıt ve koçluk sınırı incelendi", "expected_revision": 0})
    assert expert.status_code == 200, expert.text
    listing = client.get(f"{base}/student/questions", headers=student).json()
    assert [item["id"] for item in listing] == [approved["id"]]
    assert listing[0]["context"]["topic"] == "Tarih Öğrenmenin Faydaları, Tarihin Doğası"
    assert listing[0]["context"]["test_name"] == "VIP Testi"
    reading = client.get(f"{base}/student/questions/{approved['id']}", headers=student).json()
    assert "answer_label" not in reading["question"]
    assert "answer_source_checked" not in reading["question"]
    assert reading["audio_segments"]
    assert all(len(item["spoken_text"]) <= 80 for item in reading["audio_segments"])
    captured = []
    monkeypatch.setattr(question_bank_routes, "synthesize_history_text", lambda value: captured.append(value) or b"RIFF0000WAVE")
    first_segment = reading["audio_segments"][0]
    segment_audio = client.get(f"{base}/student/questions/{approved['id']}/audio/{first_segment['id']}", headers=student)
    assert segment_audio.status_code == 200
    assert captured[0] == first_segment["spoken_text"]
    fake_index = {"source_checksum": "a" * 64,
                  "sections": [{"id": "1.1", "title": "Tarih Öğrenmenin Faydaları"}],
                  "chunks": [{"id": "sample", "section_id": "1.1", "section_title": "Tarih Öğrenmenin Faydaları",
                              "page": 12, "bbox": [1, 2, 3, 4],
                              "text": "Tarih öğrenimi insanların ortak hafızasını ve toplumsal bağlarını güçlendirir. "
                                      + approved["parts"][0]["text"]}]}
    monkeypatch.setattr(question_bank_routes, "_rag_index", lambda: fake_index)
    store.save("rag:aaaaaaaaaaaa:sample", "rag", "a" * 16,
               {"chunk_id": "sample", "source_checksum": "a" * 64, "approved": True,
                "quality_checked": True}, 0)
    store.save(f"rag-evidence:{approved['id']}", "rag_evidence_review", approved["source"]["source_checksum"][:16],
               {"question_id": approved["id"], "source_ids": ["sample"], "approved": True,
                "evidence_quality": "direct", "visual_dependency": False, "source_checksum": "a" * 64}, 0)
    first_turn = client.post(f"{base}/student/questions/{approved['id']}/tutor", headers=student,
                             json={"message": "Bu soruyu nasıl çözebilirim?"})
    assert first_turn.status_code == 200
    assert first_turn.json()["stage"] == "soru_analizi"
    assert first_turn.json()["source_ids"] == ["sample"]
    assert not first_turn.json()["can_reveal_explanation"]
    draft_response = client.post(f"{base}/teacher/tutor/questions/{approved['id']}/drafts", headers=teacher)
    assert draft_response.status_code == 200, draft_response.text
    drafts = draft_response.json()["drafts"]
    assert len(drafts) == 6
    first_draft = drafts[0]
    agent = client.post(f"{base}/teacher/tutor/questions/{approved['id']}/cases/{first_draft['case']}/agent-review",
                        headers=teacher, json={"guide_response": first_draft["guide_response"]})
    assert agent.status_code == 200, agent.text
    review_payload = {"question_id": approved["id"], "case": first_draft["case"],
                      "error_type": first_draft["error_type"], "source_ids": first_draft["source_ids"],
                      "evidence_quotes": first_draft["evidence_quotes"], "learner_state": first_draft["learner_state"],
                      "coaching_goal": first_draft["coaching_goal"], "guide_response": first_draft["guide_response"],
                      "early_answer_disclosed": False, "grounded_in_source": True, "simple_turkish": True,
                      "age_appropriate": True, "reviewed_by": "Öğretmen", "approved": True, "expected_revision": 0}
    reviewed = client.put(f"{base}/teacher/tutor/reviews/{approved['id']}/{first_draft['case']}", headers=teacher,
                          json=review_payload)
    assert reviewed.status_code == 200, reviewed.text
    assert "answer_label" not in reviewed.text
    assert first_turn.json()["sources"][0]["page"] == 12
    assert "doğru cevap" not in first_turn.text.lower()
    assert [unit["label"] for unit in reading["units"]][-5:] == ["Şık A", "Şık B", "Şık C", "Şık D", "Şık E"]
    with_answer_key = {**approved, "parts": [
        {**approved["parts"][0], "text": approved["parts"][0]["text"] + " 1-C 2-A 3-D"},
        *approved["parts"][1:],
    ]}
    assert client.put(f"{base}/teacher/questions/{approved['id']}", headers=teacher,
                      json={"question": with_answer_key, "expected_revision": 1,
                            "reason": "Cevap anahtarı karışmış kaynak"}).status_code == 422

    page9 = client.get(f"{base}/teacher/pages/9", headers=teacher).json()
    clean_ids = [item["question"]["id"] for item in page9["questions"] if not item["issues"]]
    denied_batch = client.post(f"{base}/teacher/pages/9/approve-clean", headers=teacher,
                               json={"question_ids": clean_ids, "source_checked": True,
                                     "choices_checked": False, "reading_order_checked": True,
                                     "reason": "Tam sayfa kaynakla karşılaştırıldı"})
    assert denied_batch.status_code == 422
    approved_batch = client.post(f"{base}/teacher/pages/9/approve-clean", headers=teacher,
                                 json={"question_ids": clean_ids, "source_checked": True,
                                       "choices_checked": True, "reading_order_checked": True,
                                       "reason": "Tam sayfa kaynak ve okuma sırası karşılaştırıldı"})
    assert approved_batch.status_code == 200, approved_batch.text
    assert approved_batch.json()["approved_count"] == len(clean_ids)

    contaminated = {**approved, "parts": [
        {**approved["parts"][0], "text": approved["parts"][0]["text"] + " TARİH SORU BANKASI"},
        *approved["parts"][1:],
    ]}
    checksum = listing[0]["context"]["source"]["source_checksum"]
    store.save(question_bank_routes._record_id(checksum, approved["id"]), "qb", checksum[:16],
               {"question": contaminated, "reason": "Eski onaylı kayıttaki sayfa süsü"}, 1)
    updated = client.get(f"{base}/student/questions", headers=student).json()
    assert approved["id"] not in [item["id"] for item in updated]
    assert client.get(f"{base}/student/questions/{approved['id']}", headers=student).status_code == 404
    recheck = client.get(f"{base}/teacher/pages/10", headers=teacher).json()
    flagged = next(item for item in recheck["questions"] if item["question"]["id"] == approved["id"])
    assert "approved_page_furniture_review_required" in flagged["issues"]
    assert "TARİH SORU BANKASI" not in str(flagged["source_candidate"])


def test_yks_tag_endpoint_keeps_question_text_out_of_metadata(tmp_path, monkeypatch):
    monkeypatch.delenv("APP_ENV", raising=False)
    store = LearningOperationsStore(make_session_factory(f"sqlite:///{tmp_path / 'yks.db'}"))
    app = FastAPI()
    app.include_router(question_bank_routes.question_bank_router(store))
    client = TestClient(app)
    payload = {"exam_id": "tyt-2025-tarih-01", "year": 2025, "test": "TYT", "question_number": 1,
               "grade": 10, "unit_id": "10-1", "concept": "yerlesme", "relation_type": "neden_sonuc",
               "visual_dependency": False, "direct_evidence": True, "accessible": True,
               "reviewer": "Ogretmen", "approved": True, "expected_revision": 0}
    accepted = client.put("/v1/question-bank/teacher/yks/tags/tyt-2025-tarih-01",
                          headers={"X-Role": "teacher"}, json=payload)
    assert accepted.status_code == 200, accepted.text
    report = client.get("/v1/question-bank/teacher/yks/selection", headers={"X-Role": "teacher"})
    assert report.status_code == 200
    assert report.json()["grade_ranking"][0]["grade"] == 10
    leaked = {**payload, "exam_id": "tyt-2025-tarih-02", "question_text": "Bu alan yasak"}
    rejected = client.put("/v1/question-bank/teacher/yks/tags/tyt-2025-tarih-02",
                          headers={"X-Role": "teacher"}, json=leaked)
    assert rejected.status_code == 422


def test_tutor_capabilities_never_leak_secrets_and_gate_manual_deepseek(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from app import deepseek_exam_coach

    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "ds-secret-123")
    monkeypatch.setenv("DEEPSEEK_COACH_ENABLED", "true")
    monkeypatch.setenv("DEEPSEEK_SOURCE_PROCESSING_AUTHORIZED", "false")
    store = LearningOperationsStore(make_session_factory(f"sqlite:///{tmp_path / 'caps.db'}"))
    app = FastAPI()
    app.include_router(question_bank_routes.question_bank_router(store))
    client = TestClient(app)

    caps_off = client.get("/v1/question-bank/student/questions/tutor-capabilities", headers={"X-Role": "student"})
    assert caps_off.status_code == 200
    assert caps_off.json() == {"external_coach_configured": False, "local_llm_accepted": False}
    assert "ds-secret-123" not in caps_off.text

    monkeypatch.setenv("DEEPSEEK_SOURCE_PROCESSING_AUTHORIZED", "true")
    caps_on = client.get("/v1/question-bank/student/questions/tutor-capabilities", headers={"X-Role": "student"})
    assert caps_on.status_code == 200
    assert caps_on.json() == {"external_coach_configured": True, "local_llm_accepted": False}

    checksum = "a" * 64
    fake_book = {
        "source_checksum": checksum,
        "page_contexts": {1: {"topic": "Osmanlı"}},
    }
    fake_question = SimpleNamespace(
        id="q-demo-1",
        question_type="multiple_choice",
        source=SimpleNamespace(page=1),
        parts=[SimpleNamespace(text="Pençik sistemi nedir?")],
        choices=[SimpleNamespace(label="A", text="Orduya asker sağlamak")],
        answer_label="A",
        answer_source_checked=True,
    )
    monkeypatch.setattr(question_bank_routes, "_book", lambda: fake_book)
    monkeypatch.setattr(question_bank_routes, "_student_question", lambda *_a, **_k: fake_question)
    monkeypatch.setattr(
        question_bank_routes,
        "_rag_index",
        lambda: {
            "source_checksum": checksum,
            "chunks": [{"id": "src-1", "page": 1, "section_title": "Osmanlı", "section_id": "sec-1", "bbox": [0, 0, 1, 1], "text": "Savaş esirlerinin beşte biri Acemi Ocağına alınırdı."}],
        },
    )
    monkeypatch.setattr(question_bank_routes, "_approved_rag_ids", lambda *_a, **_k: {"src-1"})
    monkeypatch.setattr(question_bank_routes, "matching_sections", lambda *_a, **_k: ["sec-1"])
    store.save(
        question_bank_routes._bundle_id("q-demo-1"),
        "rag_evidence_bundle",
        checksum[:16],
        {
            "approved": True,
            "source_checksum": checksum,
            "cards": [{"source_id": "src-1", "role": "primary", "quote": "Savaş esirlerinin beşte biri Acemi Ocağına alınırdı."}],
        },
        0,
    )

    monkeypatch.setattr(deepseek_exam_coach, "hint", lambda *_a, **_k: (_ for _ in ()).throw(AssertionError("DeepSeek called without button")))
    default_resp = client.post(
        "/v1/question-bank/student/questions/q-demo-1/tutor",
        headers={"X-Role": "student"},
        json={"message": "Bu kavram nedir?"},
    )
    assert default_resp.status_code == 200, default_resp.text
    default_body = default_resp.json()
    assert default_body["provider"] == "deterministic"
    assert default_body["external_requested"] is False

    monkeypatch.setattr(
        deepseek_exam_coach,
        "hint",
        lambda *_a, **_k: "Savaş esirlerinin kaçta kaçı Acemi Ocağına ayrılırdı?",
    )
    manual_resp = client.post(
        "/v1/question-bank/student/questions/q-demo-1/tutor",
        headers={"X-Role": "student"},
        json={"message": "Bu kavram nedir?", "use_deepseek_api": True},
    )
    assert manual_resp.status_code == 200, manual_resp.text
    manual_body = manual_resp.json()
    assert manual_body["provider"] == "deepseek"
    assert manual_body["external_requested"] is True
    assert manual_body["external_fallback_reason"] is None
    assert "Acemi Ocağına" in manual_body["student_prompt"]

