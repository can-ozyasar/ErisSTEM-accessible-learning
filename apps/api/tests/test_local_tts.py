import json
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from urllib.error import URLError

import pytest
from fastapi.testclient import TestClient

from app import local_tts, main


class FakeHeaders:
    def __init__(self, content_type: str = "audio/wav"):
        self.content_type = content_type

    def get_content_type(self):
        return self.content_type


class FakeResponse:
    def __init__(self, body: bytes = b"R" * 44, content_type: str = "audio/wav"):
        self.body = body
        self.headers = FakeHeaders(content_type)

    def read(self, _: int):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def test_local_tts_only_accepts_internal_http_endpoint(monkeypatch):
    monkeypatch.delenv("LOCAL_TTS_URL", raising=False)
    assert local_tts.local_tts_url() is None
    monkeypatch.setenv("LOCAL_TTS_URL", "https://external.example/synthesize")
    assert local_tts.local_tts_url() is None
    monkeypatch.setenv("LOCAL_TTS_URL", "http://tts:5000/synthesize")
    assert local_tts.local_tts_url() == "http://tts:5000/synthesize"


def test_local_tts_rejects_bad_audio_and_network_failures(monkeypatch):
    monkeypatch.setenv("LOCAL_TTS_URL", "http://tts:5000/synthesize")
    monkeypatch.setattr(local_tts, "urlopen", lambda *_args, **_kwargs: FakeResponse(b"bad"))
    with pytest.raises(local_tts.LocalTtsUnavailable):
        local_tts.synthesize_verified_text("Doğrulanmış metin")
    monkeypatch.setattr(local_tts, "urlopen", lambda *_args, **_kwargs: (_ for _ in ()).throw(URLError("down")))
    with pytest.raises(local_tts.LocalTtsUnavailable):
        local_tts.synthesize_verified_text("Doğrulanmış metin")


def test_local_tts_accepts_piper_wav_when_its_content_type_is_wrong(monkeypatch):
    monkeypatch.setenv("LOCAL_TTS_URL", "http://tts:5000/synthesize")
    piper_wav = b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32
    monkeypatch.setattr(local_tts, "urlopen", lambda *_args, **_kwargs: FakeResponse(piper_wav, "text/html"))
    assert local_tts.synthesize_verified_text("Doğrulanmış metin") == piper_wav


def test_verified_audio_is_reused_from_private_local_cache(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCAL_TTS_CACHE_ROOT", str(tmp_path))
    calls = []
    wav = b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32
    monkeypatch.setattr(local_tts, "synthesize_verified_text", lambda text: calls.append(text) or wav)
    assert local_tts.synthesize_cached_verified_text("Doğrulanmış metin") == wav
    assert local_tts.synthesize_cached_verified_text("Doğrulanmış metin") == wav
    assert calls == ["Doğrulanmış metin"]


def test_voice_change_does_not_reuse_other_models_cached_audio(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCAL_TTS_CACHE_ROOT", str(tmp_path))
    calls = []
    wav = b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32
    monkeypatch.setattr(local_tts, "synthesize_verified_text", lambda text: calls.append(text) or wav)
    monkeypatch.setenv("LOCAL_TTS_VOICE_CACHE_VERSION", "piper")
    local_tts.synthesize_cached_verified_text("aynı metin")
    monkeypatch.setenv("LOCAL_TTS_VOICE_CACHE_VERSION", "v5")
    local_tts.synthesize_cached_verified_text("aynı metin")
    local_tts.synthesize_cached_verified_text("aynı metin")
    assert calls == ["aynı metin", "aynı metin"]


def test_concurrent_requests_for_same_speech_share_one_synthesis(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCAL_TTS_CACHE_ROOT", str(tmp_path))
    started, release = Event(), Event()
    calls = []
    wav = b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32

    def synthesize(text):
        calls.append(text)
        started.set()
        assert release.wait(timeout=5)
        return wav

    monkeypatch.setattr(local_tts, "synthesize_verified_text", synthesize)
    with ThreadPoolExecutor(max_workers=8) as executor:
        requests = [executor.submit(local_tts.synthesize_cached_verified_text, "Ortak cümle") for _ in range(8)]
        assert started.wait(timeout=5)
        release.set()
        assert all(request.result(timeout=5) == wav for request in requests)
    assert calls == ["Ortak cümle"]


def test_history_audio_uses_one_turkish_voice_for_entire_sentence(monkeypatch):
    received = []
    monkeypatch.setattr(local_tts, "synthesize_verified_text", lambda text: received.append(text) or b"RIFF0000WAVE")
    audio = local_tts.synthesize_history_text("MÖ VI. yüzyıl, Metropolitan Art Museum, New York. Antik Yunan.")
    assert audio == b"RIFF0000WAVE"
    assert received == ["Milattan önce altıncı yüzyıl, Metropoliten Art Müziyum, New York. Antik Yunan."]


def test_student_local_audio_uses_only_reviewed_reading_unit(monkeypatch):
    client = TestClient(main.app)
    monkeypatch.setenv("LOCAL_TTS_URL", "http://tts:5000/synthesize")
    received = []

    def fake_synthesize(text: str):
        received.append(text)
        return b"R" * 44

    monkeypatch.setattr(main, "synthesize_cached_verified_text", fake_synthesize)
    response = client.get(
        "/v1/student/documents/synthetic-geometry-01/local-audio/heading-1",
        headers={"X-Role": "student"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert received == ["Dik üçgende Pisagor bağıntısı"]
    missing = client.get(
        "/v1/student/documents/synthetic-geometry-01/local-audio/not-a-unit",
        headers={"X-Role": "student"},
    )
    assert missing.status_code == 404


def test_interface_exploration_speech_is_short_local_only_and_ephemeral(monkeypatch):
    client = TestClient(main.app)
    spoken = []
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setattr(main, "synthesize_verified_text", lambda text: spoken.append(text) or b"R" * 44)
    response = client.post("/v1/student/interface-speech", json={"text": "  Tarih   kitabı, düğme  "}, headers={"X-Role": "student"})
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert response.headers["cache-control"] == "no-store"
    assert spoken == ["Tarih kitabı, düğme"]
    assert client.post("/v1/student/interface-speech", json={"text": "x" * 601}, headers={"X-Role": "student"}).status_code == 422
    monkeypatch.setenv("APP_ENV", "production")
    assert client.post("/v1/student/interface-speech", json={"text": "Düğme"}, headers={"X-Role": "student"}).status_code == 503
    assert spoken == ["Tarih kitabı, düğme"]


def test_private_review_audio_requires_an_exact_finetuned_v5_asset(tmp_path, monkeypatch):
    review = tmp_path / "review"
    review.mkdir()
    checksum = "a" * 64
    (review / "manifest.json").write_text(json.dumps({
        "schema": "ayt-history-human-pdf-crop-review-template-v1",
        "candidate_checksum": checksum,
        "reviews": [{"id": "authoring-001"}],
    }), encoding="utf-8")
    pack = tmp_path / "candidates.json"
    pack.write_text(json.dumps({
        "schema": "ayt-history-original-question-candidate-pack-v1",
        "candidate_checksum": checksum,
        "questions": [{"id": "authoring-001", "spoken_question": "Doğrulanmış soru."}],
    }), encoding="utf-8")
    monkeypatch.setattr(main, "_REVIEW_ROOT", review)
    monkeypatch.setattr(main, "_REVIEW_CANDIDATE_PACK", pack)
    monkeypatch.setenv("APP_ENV", "development")
    received = []
    monkeypatch.setattr(main, "resolve_demo_audio", lambda kind, item_id, text: received.append((kind, item_id, text)) or b"R" * 44)
    client = TestClient(main.app)
    response = client.post("/v1/review/ayt-history/audio/authoring-001", headers={"X-Role": "reviewer"})
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert received == [("question", "authoring-001", "Doğrulanmış soru.")]
    monkeypatch.setattr(main, "resolve_demo_audio", lambda *_: None)
    assert client.post("/v1/review/ayt-history/audio/authoring-001", headers={"X-Role": "reviewer"}).status_code == 503


def test_local_tts_https_opt_in_and_bearer_auth(monkeypatch):
    monkeypatch.setenv("LOCAL_TTS_URL", "https://v5-tts.trycloudflare.com/")
    monkeypatch.delenv("LOCAL_TTS_ALLOW_HTTPS", raising=False)
    assert local_tts.local_tts_url() is None

    monkeypatch.setenv("LOCAL_TTS_ALLOW_HTTPS", "1")
    monkeypatch.setenv("LOCAL_TTS_AUTH_TOKEN", "secret-v5-token")
    assert local_tts.local_tts_url() == "https://v5-tts.trycloudflare.com/"

    captured_headers = {}
    piper_wav = b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32

    def _fake_urlopen(req, timeout=30):
        captured_headers.update(dict(req.header_items()))
        return FakeResponse(piper_wav, "audio/wav")

    monkeypatch.setattr(local_tts, "urlopen", _fake_urlopen)
    assert local_tts.synthesize_verified_text("Deneme cümlesi.") == piper_wav
    assert captured_headers.get("Authorization") == "Bearer secret-v5-token"


def test_local_tts_automatic_piper_fallback_preserves_v5_cache(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCAL_TTS_CACHE_ROOT", str(tmp_path))
    monkeypatch.setenv("LOCAL_TTS_URL", "https://v5-tts.trycloudflare.com/")
    monkeypatch.setenv("LOCAL_TTS_ALLOW_HTTPS", "1")
    monkeypatch.setenv("LOCAL_TTS_FALLBACK_URL", "http://tts:5000/synthesize")
    monkeypatch.setenv("LOCAL_TTS_VOICE_CACHE_VERSION", "chatterbox-v5-8ec3a331")

    piper_wav = b"RIFF" + b"P" * 4 + b"WAVE" + b"P" * 32
    v5_wav = b"RIFF" + b"V" * 4 + b"WAVE" + b"V" * 32
    seen_urls = []

    def _failover_urlopen(req, timeout=30):
        seen_urls.append(req.full_url)
        if req.full_url.startswith("https://"):
            raise URLError("tunnel dropped")
        return FakeResponse(piper_wav, "audio/wav")

    monkeypatch.setattr(local_tts, "urlopen", _failover_urlopen)
    # Primary fails -> falls back to Piper cleanly without throwing 503.
    assert local_tts.synthesize_cached_verified_text("Deneme") == piper_wav
    assert seen_urls == ["https://v5-tts.trycloudflare.com/", "http://tts:5000/synthesize"]

    # When primary recovers, V5 cache slot was NOT poisoned by Piper audio, so V5 audio is fetched & cached.
    monkeypatch.setattr(local_tts, "urlopen", lambda req, timeout=30: FakeResponse(v5_wav, "audio/wav"))
    assert local_tts.synthesize_cached_verified_text("Deneme") == v5_wav
    assert local_tts.synthesize_cached_verified_text("Deneme") == v5_wav


def test_prewarm_missing_units_is_resumable_and_skips_cached(monkeypatch, tmp_path):
    from app.prewarm_exam_audio import cache_digest, prewarm_missing_units

    vv = "chatterbox-v5-8ec3a331"
    d1 = cache_digest(vv, "Birinci soru.")
    d2 = cache_digest(vv, "İkinci soru.")
    v5_wav = b"RIFF" + b"V" * 4 + b"WAVE" + b"V" * 32
    (tmp_path / f"{d1}.wav").write_bytes(v5_wav)

    calls = []

    def _fake_urlopen(req, timeout=90):
        calls.append((req.full_url, req.get_header("Authorization"), timeout, json.loads(req.data.decode("utf-8"))["text"]))
        return FakeResponse(v5_wav, "audio/wav")

    monkeypatch.setattr(local_tts, "urlopen", _fake_urlopen)
    summary = prewarm_missing_units(
        [(d1, "Birinci soru."), (d2, "İkinci soru.")],
        cache_root=tmp_path,
        tts_url="https://v5.example/",
        auth_token="tok-123",
        timeout_s=75.0,
    )
    assert summary == {"total": 2, "generated": 1, "skipped": 1, "failed": 0}
    assert calls == [("https://v5.example/", "Bearer tok-123", 75.0, "İkinci soru.")]
    assert (tmp_path / f"{d2}.wav").read_bytes() == v5_wav


def test_summarize_exam_audio_status_counts_cached_units_per_pack(monkeypatch, tmp_path):
    from types import SimpleNamespace
    from app.pipeline.prepare_ayt_history_v5_audio_manifest import _normalized, _question_ordinal
    from app.prewarm_exam_audio import cache_digest, summarize_exam_audio_status

    pack_file = tmp_path / "pack-1.json"
    pack_file.write_text(
        json.dumps(
            {
                "questions": [
                    {
                        "id": "q1",
                        "question": "Osmanlı ilk başkenti neresidir?",
                        "spoken_question": "Osmanlı ilk başkenti neresidir?",
                        "choices": ["Bursa", "İznik", "Edirne", "Söğüt", "Konya"],
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()
    vv = "chatterbox-v5-8ec3a331"
    monkeypatch.setenv("LOCAL_TTS_CACHE_ROOT", str(cache_dir))
    monkeypatch.setenv("LOCAL_TTS_VOICE_CACHE_VERSION", vv)
    for var in ("LOCAL_TTS_DEMO_ROOT", "LOCAL_TTS_DEMO_EXTRA_ROOT", "LOCAL_TTS_AYT_DENEME_ROOT"):
        monkeypatch.delenv(var, raising=False)

    stem_txt = _normalized(f"{_question_ordinal(1)} soru. Osmanlı ilk başkenti neresidir?")
    (cache_dir / f"{cache_digest(vv, stem_txt)}.wav").write_bytes(b"RIFF0000WAVE")

    fake_store = SimpleNamespace(
        availability=lambda: {"packs": [{"pack_id": "p1"}]},
        pack_file_path=lambda pid: pack_file if pid == "p1" else None,
    )
    status = summarize_exam_audio_status(fake_store)
    assert status["packs"]["p1"] == {"ready": 1, "total": 6, "ready_questions": 0, "total_questions": 1}

    for idx_c, ch in enumerate(["Bursa", "İznik", "Edirne", "Söğüt", "Konya"]):
        ch_txt = _normalized(f"{'ABCDE'[idx_c]} şıkkı. {ch}")
        (cache_dir / f"{cache_digest(vv, ch_txt)}.wav").write_bytes(b"RIFF0000WAVE")
    status_full = summarize_exam_audio_status(fake_store)
    assert status_full["packs"]["p1"] == {"ready": 6, "total": 6, "ready_questions": 1, "total_questions": 1}



