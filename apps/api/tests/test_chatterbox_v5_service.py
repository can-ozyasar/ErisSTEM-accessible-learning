import pytest

from app.chatterbox_v5_service import MAX_CHUNK_CHARS, create_app, split_text


def test_chunks_preserve_words_and_bound_length():
    text = "Tarih dersi. " * 120
    chunks = split_text(text)
    assert len(chunks) > 1
    assert all(len(chunk) <= MAX_CHUNK_CHARS for chunk in chunks)
    assert " ".join(chunks) == " ".join(text.split())


def test_empty_and_unbounded_words_are_rejected():
    with pytest.raises(ValueError, match="invalid_text_length"):
        split_text("   ")
    with pytest.raises(ValueError, match="word_too_long"):
        split_text("x" * (MAX_CHUNK_CHARS + 1))


def test_wrong_model_is_rejected_before_loading_dependencies(tmp_path):
    (tmp_path / "t3_mtl23ls_v3.safetensors").write_bytes(b"wrong model")
    with pytest.raises(RuntimeError, match="checksum_mismatch"):
        create_app(tmp_path, tmp_path / "voice.wav")


def test_colab_v5_launcher_env_and_missing_weight_guard(tmp_path):
    import sys
    from pathlib import Path

    serving_dir = Path(__file__).resolve().parents[3] / "experiments/serving"
    if str(serving_dir) not in sys.path:
        sys.path.insert(0, str(serving_dir))
    import serve_colab_chatterbox_v5 as launcher

    with pytest.raises(FileNotFoundError):
        launcher.ensure_v5_weight(tmp_path)

    env = launcher.build_v5_env(
        model_dir=tmp_path,
        reference_wav=tmp_path / "ref.wav",
        host="0.0.0.0",
        port=8765,
        device="cuda",
        auth_token="tok-123",
    )
    assert env["ERISTEM_V5_HOST"] == "0.0.0.0"
    assert env["ERISTEM_V5_PORT"] == "8765"
    assert env["ERISTEM_V5_AUTH_TOKEN"] == "tok-123"
