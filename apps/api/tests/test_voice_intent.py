from __future__ import annotations

from app.voice_intent import VoiceIntentRequest, resolve_voice_intent


def test_resolve_voice_intent_prefers_local_ollama(monkeypatch) -> None:
    monkeypatch.setenv("VOICE_INTENT_OLLAMA_URL", "http://host.docker.internal:11434/v1/chat/completions")
    monkeypatch.setenv("VOICE_INTENT_OLLAMA_MODEL", "qwen2.5:1.5b")
    monkeypatch.setattr(
        "app.voice_intent._call_openai_compat",
        lambda **kwargs: '{"kind": "back"}',
    )
    res = resolve_voice_intent(
        VoiceIntentRequest(
            transcript="ana menüye geri gitmek istiyorum",
            screen_id="exam",
            available_kinds=["back", "start_exam"],
        )
    )
    assert res.matched is True
    assert res.intent == {"kind": "back"}
    assert res.provider == "local_ollama"


def test_resolve_voice_intent_maps_natural_turkish_via_local_llm(monkeypatch) -> None:
    monkeypatch.setenv("VOICE_INTENT_OLLAMA_URL", "off")
    monkeypatch.setenv("LOCAL_TUTOR_LLM_URL", "http://127.0.0.1:8000/v1/chat/completions")
    monkeypatch.setenv("LOCAL_TUTOR_LLM_FORMAT", "openai")
    monkeypatch.setattr(
        "app.voice_intent._call_openai_compat",
        lambda **kwargs: '{"kind": "open_exam"}',
    )
    res = resolve_voice_intent(
        VoiceIntentRequest(
            transcript="deneme çözmem lazım bugün",
            screen_id="library",
            available_kinds=["open_exam", "open_bank", "open_history"],
        )
    )
    assert res.matched is True
    assert res.intent == {"kind": "open_exam"}
    assert res.provider == "local_llm"


def test_resolve_voice_intent_blocks_destructive_or_unknown_kind(monkeypatch) -> None:
    monkeypatch.setenv("LOCAL_TUTOR_LLM_URL", "http://127.0.0.1:8000/v1/chat/completions")
    monkeypatch.setenv("LOCAL_TUTOR_LLM_FORMAT", "openai")
    monkeypatch.setattr(
        "app.voice_intent._call_openai_compat",
        lambda **kwargs: '{"kind": "finish_exam"}',
    )
    res = resolve_voice_intent(
        VoiceIntentRequest(
            transcript="sınavı bitireyim mi",
            screen_id="exam",
            available_kinds=["open_exam", "next_question", "finish_exam"],
        )
    )
    assert res.matched is False
    assert res.intent is None


def test_resolve_voice_intent_validates_choice_and_question_number(monkeypatch) -> None:
    monkeypatch.setenv("LOCAL_TUTOR_LLM_URL", "http://127.0.0.1:8000/v1/chat/completions")
    monkeypatch.setenv("LOCAL_TUTOR_LLM_FORMAT", "openai")
    monkeypatch.setattr(
        "app.voice_intent._call_openai_compat",
        lambda **kwargs: '{"kind": "select_choice", "label": "c"}',
    )
    res = resolve_voice_intent(
        VoiceIntentRequest(
            transcript="bence c şıkkı doğru",
            screen_id="exam",
            available_kinds=["select_choice", "read_choice"],
        )
    )
    assert res.matched is True
    assert res.intent == {"kind": "select_choice", "label": "C"}


def test_resolve_voice_intent_returns_conversational_reply_when_unmatched(monkeypatch) -> None:
    monkeypatch.setenv("LOCAL_TUTOR_LLM_URL", "http://127.0.0.1:8000/v1/chat/completions")
    monkeypatch.setenv("LOCAL_TUTOR_LLM_FORMAT", "openai")
    monkeypatch.setattr(
        "app.voice_intent._call_openai_compat",
        lambda **kwargs: '{"kind": "none", "reply": "İstersen tarih denemesi açalım ya da tarih kitabından tekrar yapalım."}',
    )
    res = resolve_voice_intent(
        VoiceIntentRequest(
            transcript="bugün ne yapsak acaba",
            screen_id="library",
            available_kinds=["open_exam", "open_history"],
        )
    )
    assert res.matched is False
    assert res.intent is None
    assert "tarih denemesi" in (res.spoken_reply or "")
