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


def test_v3_prompt_contract_and_semantic_leak_audit():
    from app.tutor_prompting import audit_semantic_answer_leak, build_tutor_messages_v3

    msgs = build_tutor_messages_v3(
        question_text="Aşağıdakilerden hangisi bu dönemde yer almaz?",
        choices=["A1", "B1", "C1"],
        evidence=[{"source_id": "inkilap.pdf", "page": 10, "quote": "1924 yılında düzenleme yapıldı."}],
        response_mode="guided_retry",
        correct_letter="B",
        learner_message="anlamadım",
    )
    sys_msg = msgs[0]["content"]
    assert "Soru yönü: OLUMSUZ" in sys_msg
    assert "Doğru şık B" not in sys_msg
    assert "guided_retry" in sys_msg
    assert audit_semantic_answer_leak(
        "Göç ederken yanlarında taşınabilir eşyalar yapmışlardır.",
        correct_choice="Göç ederken yanlarında taşıyabilme kolaylığı",
        question_text="Türk sanatı hakkında ne söylenebilir?",
    ) is True
    assert audit_semantic_answer_leak(
        "Konargöçer yaşamın günlük eşyalara etkisini düşün.",
        correct_choice="Göç ederken yanlarında taşıyabilme kolaylığı",
        question_text="Türk sanatı hakkında ne söylenebilir?",
    ) is False


def test_tutor_coach_v3_runtime_prompt_parity(monkeypatch):
    from app import tutor_coach
    from app.tutor_prompting import extract_prompt_context

    ctx = tutor_coach.CoachContext(
        question_id="q-v3",
        question_text="Aşağıdakilerden hangisi bu dönemde yer almaz?",
        choice_text="Seçenek A",
        section_title="Deneme",
        source_ids=["inkilap.pdf"],
        evidence="1924 yılında önemli bir düzenleme yapıldı.",
        error_type="knowledge_gap",
        choices=["Seçenek A", "Seçenek B", "Seçenek C"],
        correct_letter="C",
        response_mode="guided_retry",
    )

    monkeypatch.delenv("LOCAL_TUTOR_PROMPT_VERSION", raising=False)
    v2_msgs = tutor_coach._context_messages(ctx, "Neden böyle?", pedagogical_move="Kavrama odaklan")
    assert "Soru yönü:" not in v2_msgs[0]["content"]
    assert "Pedagojik hamle:" in v2_msgs[0]["content"]

    monkeypatch.setenv("LOCAL_TUTOR_PROMPT_VERSION", "v3")
    v3_msgs = tutor_coach._context_messages(ctx, "Neden böyle?", pedagogical_move="Kavrama odaklan")
    assert "Soru yönü: OLUMSUZ" in v3_msgs[0]["content"]
    assert "Doğru şık C" not in v3_msgs[0]["content"]
    assert "Pedagojik hamle:" not in v3_msgs[0]["content"]
    q_ext, choices_ext, ev_ext = extract_prompt_context(v3_msgs)
    assert "yer almaz" in q_ext
    assert choices_ext == ["Seçenek A", "Seçenek B", "Seçenek C"]
    assert "1924 yılında" in ev_ext

    direct_ctx = tutor_coach.CoachContext(
        question_id="q-v3-direct",
        question_text="Aşağıdakilerden hangisi bu dönemde yer almaz?",
        choice_text="Seçenek A",
        section_title="Deneme",
        source_ids=["inkilap.pdf"],
        evidence="1924 yılında önemli bir düzenleme yapıldı.",
        error_type="knowledge_gap",
        choices=["Seçenek A", "Seçenek B", "Seçenek C"],
        correct_letter="C",
        response_mode="direct_explanation",
    )
    direct_msgs = tutor_coach._context_messages(direct_ctx, "açıkla")
    assert "Mod: direct_explanation" in direct_msgs[0]["content"]
    assert "Doğru şık C" in direct_msgs[0]["content"]


def test_v4_natural_teacher_contract():
    from app.tutor_prompting import build_tutor_messages_v4, is_text_comprehension_question

    assert is_text_comprehension_question("Bu parçaya göre aşağıdakilerden hangisine ulaşılamaz?") is True
    assert is_text_comprehension_question("Hz. Ömer Dönemi düzenlemelerinden hangisi değildir?") is False

    hint_msgs = build_tutor_messages_v4(
        question_text="Hz. Ömer Dönemi düzenlemelerinden hangisi değildir?",
        choices=["A1", "B1", "C1", "D1"],
        evidence=[{"source_id": "tarih.pdf", "page": 10, "quote": "Divan kuruldu."}],
        answer_revealed=False,
        correct_letter="D",
        learner_message="A ile D arasında kaldım",
    )
    assert "Doğru şık D" not in hint_msgs[0]["content"]
    assert "çözüm henüz kapalı" in hint_msgs[0]["content"]

    confirmed_msgs = build_tutor_messages_v4(
        question_text="Hz. Ömer Dönemi düzenlemelerinden hangisi değildir?",
        choices=["A1", "B1", "C1", "D1"],
        evidence=[{"source_id": "tarih.pdf", "page": 10, "quote": "Divan kuruldu."}],
        answer_revealed=False,
        student_guess_correct=True,
        correct_letter="D",
        learner_message="Bence cevap D",
    )
    assert "Doğru şık D" in confirmed_msgs[0]["content"]
    assert "Çözüm açık" in confirmed_msgs[0]["content"]

    text_msgs = build_tutor_messages_v4(
        question_text="Bu parçaya göre aşağıdakilerden hangisine ulaşılamaz?",
        choices=["A1", "B1"],
        evidence=[{"source_id": "tarih.pdf", "page": 10, "quote": "Ek not."}],
        answer_revealed=True,
        correct_letter="B",
        learner_message="anlat",
    )
    assert "Metne dayalı mantık" in text_msgs[0]["content"]
    assert "Destekleyici MEB notu (ikincil):" in text_msgs[0]["content"]


def test_v4_balanced_router_and_antirepeat():
    from app.tutor_prompting import (
        build_tutor_messages_v4,
        detect_student_letter_guess,
        is_near_duplicate_reply,
        should_reveal_answer,
    )

    # Letter guess detection catches natural Turkish phrasing, ignores comparisons
    assert detect_student_letter_guess("e yaptım bence bu doğrudur") == "E"
    assert detect_student_letter_guess("bence bariz bir şekilde b şıkkı hatalı gibi") == "B"
    assert detect_student_letter_guess("A ile B arasında kaldım") is None

    # Turn 1 "bilmiyorum" stays guided (needs_teaching), does NOT dump the answer immediately
    rev, ok, intent = should_reveal_answer(
        "ben bu genelgeleri hep karıştırıyorum bilmiyorum ki",
        answer_revealed=False,
        correct_letter="C",
        guided_turns=0,
    )
    assert rev is False and ok is None and intent == "needs_teaching"

    # Right guess immediately confirms
    rev, ok, intent = should_reveal_answer(
        "e yaptım bence bu doğrudur",
        answer_revealed=False,
        correct_letter="E",
        guided_turns=0,
    )
    assert rev is True and ok is True and intent == "correct_guess"

    # Explicit answer request or Turn 3+ "yani hangisi" reveals
    rev, _, intent = should_reveal_answer("cevap ne", answer_revealed=False, correct_letter="D", guided_turns=0)
    assert rev is True and intent == "explicit_reveal"
    rev, _, intent = should_reveal_answer("yani hangisi", answer_revealed=False, correct_letter="D", guided_turns=2)
    assert rev is True and intent == "after_guidance_reveal"

    # Anti-repeat guard catches verbatim loop
    hist = [{"role": "assistant", "content": "Laikliğin toplumun kaynaşmasıyla doğrudan ilişkisi olmasa da soruda geçen tanıma bakabilirsin."}]
    assert is_near_duplicate_reply(
        "Evet, laikliğin toplumun kaynaşmasıyla doğrudan ilişkisi olmasa da soruda geçen tanıma bakabilirsin.",
        hist,
    ) is True
    assert is_near_duplicate_reply("Aslında laiklik farklı inançtaki yurttaşların eşitlik içinde kaynaşmasını sağlar.", hist) is False

    # Teacher rationale is injected in both guided and revealed modes
    guided = build_tutor_messages_v4(
        question_text="Amasya Genelgesi sorusu",
        choices=["Yalnız I", "Yalnız II", "Yalnız III"],
        answer_revealed=False,
        correct_letter="C",
        teacher_rationale="III. madde millî egemenliğe vurgu yapar.",
        student_intent="needs_teaching",
        learner_message="bilmiyorum",
    )
    assert "Gizli öğretmen bilgi notu" in guided[0]["content"]
    assert "önce konunun temel mantığını 1-2 somut cümleyle kısaca öğret" in guided[0]["content"]


def test_v5_prompt_thinking_helpers_and_zero_contradiction():
    from app.tutor_prompting import (
        build_tutor_messages_v5,
        extract_thinking_block,
        has_closed_thinking_block,
        socra_gate_check,
        strip_thinking_block,
    )

    raw = "<think>\nSoru olumsuz; çözüm kapalı, şıkkı söyleme.\n</think>\n\nKabotaj kavramı deniz taşımacılığını ifade eder."
    assert has_closed_thinking_block(raw) is True
    assert "Soru olumsuz" in extract_thinking_block(raw)
    spoken = strip_thinking_block(raw)
    assert spoken == "Kabotaj kavramı deniz taşımacılığını ifade eder."
    assert "<think>" not in spoken
    assert strip_thinking_block("<think>\nyarım kaldı...") == ""
    assert socra_gate_check(spoken, response_mode="guided_retry").ok is True

    guided = build_tutor_messages_v5(
        question_text="Aşağıdakilerden hangisi bu dönemde yer almaz?",
        choices=["A1", "B1", "C1"],
        evidence=[{"source_id": "tarih.pdf", "page": 12, "quote": "1924 yılında düzenleme yapıldı."}],
        answer_revealed=False,
        correct_letter="B",
        history=[
            {"role": "user", "content": "İlk tur"},
            {"role": "assistant", "content": "<think>\nİç not.\n</think>\n\nTemiz önceki yanıt."},
        ],
        learner_message="A ile B arasında kaldım",
    )
    assert "İç kontrol:" in guided[0]["content"]
    assert "Durum: Rehberli öğretim (çözüm kapalı)" in guided[0]["content"]
    assert "Doğru şık B" not in guided[0]["content"]
    # Prior assistant history is stripped of <think> blocks
    assert guided[2]["content"] == "Temiz önceki yanıt."

    revealed = build_tutor_messages_v5(
        question_text="Aşağıdakilerden hangisi bu dönemde yer almaz?",
        choices=["A1", "B1", "C1"],
        evidence=[{"source_id": "tarih.pdf", "page": 12, "quote": "1924 yılında düzenleme yapıldı."}],
        answer_revealed=True,
        correct_letter="B",
        learner_message="cevabı açıkla",
    )
    assert "Durum: Çözüm açık" in revealed[0]["content"]
    assert "Öğretmen anahtarı: Doğru şık B" in revealed[0]["content"]
    assert "hafızandan tanım uydurma" in guided[0]["content"]
    assert "third_person_meta_leak" in socra_gate_check(
        "Öğrenci doğru şıkkı buldu, kısa bir onayla konuyu kapatıyorum.",
        response_mode="direct_explanation",
    ).reasons

