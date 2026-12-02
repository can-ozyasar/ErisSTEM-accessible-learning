import hashlib
import json

from app.demo_audio import MODEL_SHA256, resolve_demo_audio, resolve_demo_interface


def digest(value):
    return hashlib.sha256(value).hexdigest()


def test_demo_audio_requires_exact_source_text_and_audio(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCAL_TTS_DEMO_ROOT", str(tmp_path))
    source = tmp_path / "source.pdf"
    source.write_bytes(b"source")
    wav = b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32
    (tmp_path / "audio.wav").write_bytes(wav)
    index = {"schema_version": "v5-demo-installed-v1", "model_sha256": MODEL_SHA256,
             "runtime_enabled": True, "requires_listening_review": False,
             "source_sha256": {"history": digest(b"source")},
             "items": [{"kind": "history", "id": "p40-r1", "spoken_text_sha256": digest(b"merhaba"),
                        "filename": "audio.wav", "bytes": len(wav), "audio_sha256": digest(wav)}]}
    (tmp_path / "index.json").write_text(json.dumps(index))
    assert resolve_demo_audio("history", "p40-r1", "merhaba", source) == wav
    assert resolve_demo_audio("history", "p40-r2", "merhaba", source) is None
    assert resolve_demo_audio("history", "p40-r1", "başka", source) is None
    (tmp_path / "audio.wav").write_bytes(wav[:-1] + b"x")
    assert resolve_demo_audio("history", "p40-r1", "merhaba", source) is None
    source.write_bytes(b"different source")
    assert resolve_demo_audio("history", "p40-r1", "merhaba", source) is None


def test_demo_audio_never_reads_outside_private_root(monkeypatch, tmp_path):
    root = tmp_path / "assets"
    root.mkdir()
    monkeypatch.setenv("LOCAL_TTS_DEMO_ROOT", str(root))
    source = tmp_path / "source.pdf"
    source.write_bytes(b"source")
    outside = tmp_path / "other.wav"
    outside.write_bytes(b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32)
    index = {"schema_version": "v5-demo-installed-v1", "model_sha256": MODEL_SHA256,
             "runtime_enabled": True, "requires_listening_review": False,
             "source_sha256": {"history": digest(b"source")},
             "items": [{"kind": "history", "id": "x", "spoken_text_sha256": digest(b"hello"),
                        "filename": "../other.wav", "bytes": outside.stat().st_size, "audio_sha256": digest(outside.read_bytes())}]}
    (root / "index.json").write_text(json.dumps(index))
    assert resolve_demo_audio("history", "x", "hello", source) is None


def test_interface_audio_matches_only_exact_approved_phrase_in_extra_root(monkeypatch, tmp_path):
    monkeypatch.delenv("LOCAL_TTS_DEMO_ROOT", raising=False)
    monkeypatch.setenv("LOCAL_TTS_DEMO_EXTRA_ROOT", str(tmp_path))
    text = "Önceki alan, düğme"
    wav = b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32
    (tmp_path / "audio.wav").write_bytes(wav)
    text_hash = digest(text.encode())
    index = {"schema_version": "v5-demo-installed-v1", "model_sha256": MODEL_SHA256,
             "runtime_enabled": True, "requires_listening_review": False,
             "source_sha256": {}, "items": [{"kind": "interface", "id": text_hash,
             "spoken_text_sha256": text_hash, "filename": "audio.wav", "bytes": len(wav),
             "audio_sha256": digest(wav)}]}
    (tmp_path / "index.json").write_text(json.dumps(index))
    assert resolve_demo_interface(text) == wav
    assert resolve_demo_interface("Başka bir metin") is None
    index["model_sha256"] = "0" * 64
    (tmp_path / "index.json").write_text(json.dumps(index))
    assert resolve_demo_interface(text) is None


def test_demo_audio_rejects_unreviewed_candidate_even_when_all_hashes_match(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCAL_TTS_DEMO_ROOT", str(tmp_path))
    source = tmp_path / "source.pdf"
    source.write_bytes(b"source")
    wav = b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32
    (tmp_path / "audio.wav").write_bytes(wav)
    index = {"schema_version": "v5-demo-installed-v1", "model_sha256": MODEL_SHA256,
             "runtime_enabled": False, "requires_listening_review": True,
             "source_sha256": {"history": digest(b"source")},
             "items": [{"kind": "history", "id": "candidate", "spoken_text_sha256": digest(b"merhaba"),
                        "filename": "audio.wav", "bytes": len(wav), "audio_sha256": digest(wav)}]}
    (tmp_path / "index.json").write_text(json.dumps(index))

    assert resolve_demo_audio("history", "candidate", "merhaba", source) is None


def test_multi_pack_deneme_root_resolves_bound_catalog_pack(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCAL_TTS_AYT_DENEME_ROOT", str(tmp_path))
    pack1 = tmp_path / "deneme-kitabi-01.json"
    pack1.write_bytes(b"pack1-bytes")
    wav = b"RIFF" + b"0" * 4 + b"WAVE" + b"0" * 32
    (tmp_path / "q1.wav").write_bytes(wav)
    index = {
        "schema_version": "v5-demo-installed-v1",
        "model_sha256": MODEL_SHA256,
        "runtime_enabled": True,
        "requires_listening_review": False,
        "source_sha256": {"question": {"deneme-kitabi-01": digest(b"pack1-bytes")}},
        "items": [
            {
                "kind": "question",
                "id": "deneme-01-q01:stem",
                "spoken_text_sha256": digest("birinci soru. test".encode()),
                "filename": "q1.wav",
                "bytes": len(wav),
                "audio_sha256": digest(wav),
            }
        ],
    }
    (tmp_path / "index.json").write_text(json.dumps(index))
    assert resolve_demo_audio("question", "deneme-01-q01:stem", "birinci soru. test", pack1) == wav
    pack1.write_bytes(b"tampered")
    assert resolve_demo_audio("question", "deneme-01-q01:stem", "birinci soru. test", pack1) is None


def test_install_deneme1_audio_merges_nov25_cache_and_kaggle_output(monkeypatch, tmp_path):
    from app.pipeline.install_ayt_deneme1_v5_audio import install_deneme1_audio

    nov25 = tmp_path / "nov25"
    (nov25 / "audio").mkdir(parents=True)
    wav1 = b"RIFF" + b"1" * 4 + b"WAVE" + b"1" * 36
    h1 = digest(b"birinci soru. eski")
    (nov25 / "audio" / f"{h1}.wav").write_bytes(wav1)
    (nov25 / "index.json").write_text(json.dumps({
        "schema_version": "v5-demo-installed-v1",
        "model_sha256": MODEL_SHA256,
        "runtime_enabled": False,
        "requires_listening_review": True,
        "items": [{"kind": "question", "id": "q1:stem", "spoken_text_sha256": h1,
                   "filename": f"audio/{h1}.wav", "bytes": len(wav1), "audio_sha256": digest(wav1)}],
    }))

    h2 = digest(b"A sikki. yeni")
    wav2 = b"RIFF" + b"2" * 4 + b"WAVE" + b"2" * 40
    in_manifest = tmp_path / "input-manifest.json"
    in_manifest.write_text(json.dumps({"schema_version": "ayt-history-v5-static-audio-input-v1", "items": []}))

    dl = tmp_path / "downloaded" / "eristem-tts-v5-demo-generated-v1"
    (dl / "audio").mkdir(parents=True)
    (dl / "audio" / f"{h2}.wav").write_bytes(wav2)
    (dl / "run_records.json").write_text(json.dumps({
        "schema_version": "v5-demo-audio-v1",
        "model_sha256": MODEL_SHA256,
        "input_sha256": digest(in_manifest.read_bytes()),
        "records": [{"spoken_text_sha256": h2, "status": "generated", "bytes": len(wav2), "audio_sha256": digest(wav2)}],
    }))

    staging = tmp_path / "staging.json"
    pack_sha = digest(b"pack1-json")
    staging.write_text(json.dumps({
        "voice_model_sha256": MODEL_SHA256,
        "pack_checksums": {"deneme-kitabi-01": pack_sha},
        "items": [
            {"id": "deneme-01-q01:stem", "spoken_text_sha256": h1},
            {"id": "deneme-01-q01:choice-a", "spoken_text_sha256": h2},
        ],
    }))

    dest = tmp_path / "installed"
    summary = install_deneme1_audio(
        staging_manifest_path=staging, nov25_dir=nov25,
        downloaded_dir=tmp_path / "downloaded", input_manifest_path=in_manifest, destination=dest,
    )
    assert summary["installed_units"] == 2
    assert summary["from_kaggle"] == 1
    assert summary["reused_from_nov25"] == 1

    monkeypatch.setenv("LOCAL_TTS_AYT_DENEME_ROOT", str(dest))
    pack_file = tmp_path / "deneme-kitabi-01.json"
    pack_file.write_bytes(b"pack1-json")
    assert resolve_demo_audio("question", "deneme-01-q01:stem", "birinci soru. eski", pack_file) == wav1
    assert resolve_demo_audio("question", "deneme-01-q01:choice-a", "A sikki. yeni", pack_file) == wav2


def test_install_deneme1_audio_requires_patch_for_failed_unit(tmp_path):
    import pytest
    from app.pipeline.install_ayt_deneme1_v5_audio import install_deneme1_audio

    h_fail = digest(b"C sikki. otuz Yil Savaslari")
    wav_fix = b"RIFF" + b"3" * 4 + b"WAVE" + b"3" * 32
    in_main = tmp_path / "main-in.json"
    in_main.write_text("{}")
    dl_main = tmp_path / "dl-main" / "eristem-tts-v5-demo-generated-v1"
    (dl_main / "audio").mkdir(parents=True)
    (dl_main / "run_records.json").write_text(json.dumps({
        "schema_version": "v5-demo-audio-v1",
        "model_sha256": MODEL_SHA256,
        "input_sha256": digest(in_main.read_bytes()),
        "records": [{"spoken_text_sha256": h_fail, "status": "failed", "error_type": "ValueError"}],
    }))
    staging = tmp_path / "staging.json"
    staging.write_text(json.dumps({
        "voice_model_sha256": MODEL_SHA256,
        "pack_checksums": {"deneme-kitabi-14": digest(b"p14")},
        "items": [{"id": "deneme-14-q30:choice-c", "spoken_text_sha256": h_fail}],
    }))
    with pytest.raises(ValueError, match="kaggle_failed_unit"):
        install_deneme1_audio(
            staging_manifest_path=staging, nov25_dir=tmp_path / "missing-nov25",
            downloaded_dir=tmp_path / "dl-main", input_manifest_path=in_main,
            destination=tmp_path / "dest-fail",
        )

    in_patch = tmp_path / "patch-in.json"
    in_patch.write_text('{"patch": 1}')
    dl_patch = tmp_path / "dl-patch" / "eristem-tts-v5-demo-generated-v1"
    (dl_patch / "audio").mkdir(parents=True)
    (dl_patch / "audio" / f"{h_fail}.wav").write_bytes(wav_fix)
    (dl_patch / "run_records.json").write_text(json.dumps({
        "schema_version": "v5-demo-audio-v1",
        "model_sha256": MODEL_SHA256,
        "input_sha256": digest(in_patch.read_bytes()),
        "records": [{"spoken_text_sha256": h_fail, "status": "generated", "bytes": len(wav_fix), "audio_sha256": digest(wav_fix)}],
    }))
    summary = install_deneme1_audio(
        staging_manifest_path=staging, nov25_dir=tmp_path / "missing-nov25",
        downloaded_dir=tmp_path / "dl-main", input_manifest_path=in_main,
        destination=tmp_path / "dest-ok",
        patch_sources=[(tmp_path / "dl-patch", in_patch)],
    )
    assert summary["installed_units"] == 1
    assert summary["from_kaggle"] == 1
    assert (tmp_path / "dest-ok" / "audio" / f"{h_fail}.wav").read_bytes() == wav_fix
