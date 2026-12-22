"""Boundary for the internal, offline Turkish TTS service.

Lesson-audio endpoints resolve an already-reviewed reading-plan unit first.
The separate, development-only interface-exploration endpoint accepts short
UI labels from the browser but never stores them as reviewed lesson audio.
Both paths send text only over Docker's internal network.
"""

from __future__ import annotations

import array
import hashlib
import io
import json
import os
import re
import threading
import wave
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MAX_SPOKEN_TEXT_CHARS = 8_000
MAX_AUDIO_BYTES = 32 * 1024 * 1024
VOICE_CACHE_VERSION = "piper-tr_TR-dfki-medium-v1"
V5_DISK_CACHE_VERSION = "chatterbox-v5-8ec3a331"
_CACHE_LOCKS = tuple(threading.Lock() for _ in range(64))
_LAST_USED_FALLBACK = threading.local()


class LocalTtsUnavailable(RuntimeError):
    """The optional local service is disabled, unavailable, or unsafe."""


def _allowed_tts_endpoint(raw: str) -> str | None:
    value = (raw or "").strip()
    if value.startswith("http://"):
        return value
    allow_https = os.getenv("LOCAL_TTS_ALLOW_HTTPS", "").casefold().strip() in {"1", "true", "yes"}
    if allow_https and value.startswith("https://"):
        return value
    return None


def local_tts_url() -> str | None:
    """Return an internal-only HTTP endpoint, or an explicitly opted-in HTTPS tunnel."""
    return _allowed_tts_endpoint(os.getenv("LOCAL_TTS_URL", ""))


def local_tts_fallback_url() -> str | None:
    """Return the configured fallback HTTP/HTTPS TTS endpoint (typically internal Piper)."""
    primary = local_tts_url()
    fallback = _allowed_tts_endpoint(os.getenv("LOCAL_TTS_FALLBACK_URL", ""))
    if fallback and fallback != primary:
        return fallback
    return None


def _polish_piper_wav(raw_wav: bytes) -> bytes:
    """Zero-dependency (<5 ms) PCM polish: gentle 8 ms fade-in/out (no clicks) + -1.5 dBFS loudness match to V5."""
    try:
        with wave.open(io.BytesIO(raw_wav), "rb") as wf:
            if wf.getsampwidth() != 2 or wf.getnchannels() != 1:
                return raw_wav
            rate = wf.getframerate()
            params = wf.getparams()
            pcm = array.array("h", wf.readframes(wf.getnframes()))
        n = len(pcm)
        if n < 64:
            return raw_wav
        peak = max(abs(min(pcm)), abs(max(pcm)))
        target_peak = int(32767 * 0.84)  # -1.5 dBFS
        gain = min(2.2, target_peak / peak) if peak > 256 else 1.0
        fade = min(int(rate * 0.008), n // 4)
        for i in range(n):
            v = pcm[i] * gain
            if i < fade:
                v *= i / fade
            elif i >= n - fade:
                v *= (n - 1 - i) / fade
            if v > 32767:
                v = 32767
            elif v < -32768:
                v = -32768
            pcm[i] = int(v)
        buf = io.BytesIO()
        with wave.open(buf, "wb") as out:
            out.setparams(params)
            out.writeframes(pcm.tobytes())
        return buf.getvalue()
    except Exception:
        return raw_wav


def _is_local_piper_endpoint(endpoint: str) -> bool:
    return endpoint.startswith("http://tts:") or ":5000/" in endpoint


def _post_tts_wav(endpoint: str, text: str, *, include_auth: bool, timeout: float) -> bytes:
    headers = {"Content-Type": "application/json", "Accept": "audio/wav"}
    if include_auth:
        auth_token = os.getenv("LOCAL_TTS_AUTH_TOKEN", "").strip()
        if auth_token:
            headers["Authorization"] = f"Bearer {auth_token}"
    payload: dict = {"text": text}
    is_piper = _is_local_piper_endpoint(endpoint)
    if is_piper:
        # Calmer, cleaner teacher prosody for Piper tr_TR-dfki-medium
        payload["length_scale"] = float(os.getenv("LOCAL_PIPER_LENGTH_SCALE", "1.06"))
        payload["noise_scale"] = float(os.getenv("LOCAL_PIPER_NOISE_SCALE", "0.55"))
        payload["noise_w_scale"] = float(os.getenv("LOCAL_PIPER_NOISE_W_SCALE", "0.70"))
    request = Request(
        endpoint,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:  # nosec B310: configured internal/opt-in service
            body = response.read(MAX_AUDIO_BYTES + 1)
    except (HTTPError, URLError, OSError, TimeoutError, ValueError) as error:
        raise LocalTtsUnavailable("local_tts_unavailable") from error
    # Piper 1.8 currently responds with ``text/html`` despite returning a WAV.
    # Trust the bounded RIFF/WAVE structure, not that incorrect header.  A
    # correctly labelled response still must have the same signature.
    is_wav = len(body) >= 12 and body[:4] == b"RIFF" and body[8:12] == b"WAVE"
    if not is_wav or not 44 <= len(body) <= MAX_AUDIO_BYTES:
        raise LocalTtsUnavailable("invalid_local_tts_response")
    return _polish_piper_wav(body) if is_piper else body


def synthesize_verified_text(text: str) -> bytes:
    """Request a bounded WAV from primary V5/Piper TTS, falling back seamlessly to Piper on outage."""
    _LAST_USED_FALLBACK.used = False
    endpoint = local_tts_url()
    fallback = local_tts_fallback_url()
    if (endpoint is None and fallback is None) or not text.strip() or len(text) > MAX_SPOKEN_TEXT_CHARS:
        raise LocalTtsUnavailable("local_tts_unavailable")
    try:
        timeout = float(os.getenv("LOCAL_TTS_TIMEOUT_SECONDS", "30"))
        if not 1 <= timeout <= 600:
            raise ValueError("invalid_timeout")
    except ValueError as error:
        raise LocalTtsUnavailable("local_tts_unavailable") from error

    if endpoint is not None:
        try:
            return _post_tts_wav(endpoint, text, include_auth=True, timeout=timeout)
        except LocalTtsUnavailable:
            if fallback is None:
                raise
    assert fallback is not None
    _LAST_USED_FALLBACK.used = True
    return _post_tts_wav(fallback, text, include_auth=False, timeout=min(timeout, 30.0))


def _cache_root() -> Path | None:
    """Return the private volume for reviewed audio only.

    The filename is a salted content digest; source text is never written as a
    filename or sidecar.  If the volume is unavailable, synthesis still works.
    """
    value = os.getenv("LOCAL_TTS_CACHE_ROOT", "").strip()
    if not value:
        return None
    try:
        root = Path(value).resolve()
        root.mkdir(parents=True, exist_ok=True)
        return root
    except OSError:
        return None


def _read_cached_wav(root: Path, version: str, text: str) -> bytes | None:
    digest = hashlib.sha256(f"{version}\0{text}".encode()).hexdigest()
    target = root / f"{digest}.wav"
    try:
        cached = target.read_bytes()
        if len(cached) >= 44 and cached[:4] == b"RIFF" and cached[8:12] == b"WAVE":
            return cached
        target.unlink(missing_ok=True)
    except OSError:
        pass
    return None


def has_v5_cached_text(text: str) -> bool:
    """Return True if a validated Chatterbox V5 WAV exists in disk cache for this exact text."""
    root = _cache_root()
    if root is None:
        return False
    v5_version = os.getenv("LOCAL_TTS_V5_CACHE_VERSION", V5_DISK_CACHE_VERSION).strip() or V5_DISK_CACHE_VERSION
    return _read_cached_wav(root, v5_version, text) is not None


def synthesize_cached_verified_text(text: str, *, allow_v5: bool = True) -> bytes:
    """Serve pre-generated V5 disk cache first (~2 ms) when allowed, then local Piper cache, else synthesize via local Piper."""
    root = _cache_root()
    if root is None:
        return synthesize_verified_text(text)
    if allow_v5:
        v5_version = os.getenv("LOCAL_TTS_V5_CACHE_VERSION", V5_DISK_CACHE_VERSION).strip() or V5_DISK_CACHE_VERSION
        v5_hit = _read_cached_wav(root, v5_version, text)
        if v5_hit is not None:
            return v5_hit
    voice_version = os.getenv("LOCAL_TTS_VOICE_CACHE_VERSION", "").strip() or VOICE_CACHE_VERSION
    digest = hashlib.sha256(f"{voice_version}\0{text}".encode()).hexdigest()
    target = root / f"{digest}.wav"
    # Recheck after acquiring the stripe: simultaneous readers of the same
    # passage share the first synthesis instead of queuing duplicate work.
    lock = _CACHE_LOCKS[int(digest[:8], 16) % len(_CACHE_LOCKS)]
    with lock:
        cached = _read_cached_wav(root, voice_version, text)
        if cached is not None:
            return cached
        audio = synthesize_verified_text(text)
        cache_target = target
        if getattr(_LAST_USED_FALLBACK, "used", False):
            fb_digest = hashlib.sha256(f"{VOICE_CACHE_VERSION}\0{text}".encode()).hexdigest()
            cache_target = root / f"{fb_digest}.wav"
        temporary: Path | None = None
        try:
            with NamedTemporaryFile(dir=root, prefix=".audio-", suffix=".tmp", delete=False) as temp:
                temporary = Path(temp.name)
                temp.write(audio)
            temporary.replace(cache_target)
        except OSError:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return audio


_UI_ABBREV_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bAYT\b"), "A ye te"),
    (re.compile(r"\bTYT\b"), "Te ye te"),
    (re.compile(r"\bYKS\b"), "Ye ke se"),
    (re.compile(r"\bTBMM\b"), "Te be me me"),
    (re.compile(r"\bBMM\b"), "Be me me"),
    (re.compile(r"\bOGM\b"), "O ge me"),
    (re.compile(r"\bT\.C\.\s*"), "Türkiye Cumhuriyeti "),
    (re.compile(r"\bSSCB\b"), "Se se ce be"),
    (re.compile(r"\bMEB['’]in\b"), "Millî Eğitim'in"),
    (re.compile(r"\bMEB['’]e\b"), "Millî Eğitim'e"),
    (re.compile(r"\bMEB['’]de\b"), "Millî Eğitim'de"),
    (re.compile(r"\bMEB\b"), "Millî Eğitim"),
    (re.compile(r"\bM\.?\s*Ö\.?\b"), "Milattan önce"),
    (re.compile(r"\bM\.?\s*S\.?\b"), "Milattan sonra"),
    (re.compile(r"\bvb\.(?=\s|$|[.,;:])"), "ve benzeri"),
    (re.compile(r"\bHz\.\s*"), "Hazreti "),
)


_TURKISH_ORDINALS: dict[int, str] = {
    1: "birinci", 2: "ikinci", 3: "üçüncü", 4: "dördüncü", 5: "beşinci",
    6: "altıncı", 7: "yedinci", 8: "sekizinci", 9: "dokuzuncu", 10: "onuncu",
    11: "on birinci", 12: "on ikinci", 13: "on üçüncü", 14: "on dördüncü", 15: "on beşinci",
    16: "on altıncı", 17: "on yedinci", 18: "on sekizinci", 19: "on dokuzuncu", 20: "yirminci",
    21: "yirmi birinci", 22: "yirmi ikinci", 23: "yirmi üçüncü", 24: "yirmi dördüncü", 25: "yirmi beşinci",
    26: "yirmi altıncı", 27: "yirmi yedinci", 28: "yirmi sekizinci", 29: "yirmi dokuzuncu", 30: "otuzuncu",
}
_ORDINAL_DOT_RE = re.compile(r"\b(\d{1,2})\.\s*")


_CARDINAL_UNIT_RE = re.compile(r"\b(\d{1,3})\s+(dakika|saniye|soru|test)\b", re.IGNORECASE)
_ONES_TR = ("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz")
_TENS_TR = ("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")


def _tr_number_word(n: int) -> str:
    if n <= 0 or n >= 1000:
        return str(n)
    hundreds, rest = divmod(n, 100)
    tens, ones = divmod(rest, 10)
    parts: list[str] = []
    if hundreds:
        parts.append("yüz" if hundreds == 1 else f"{_ONES_TR[hundreds]} yüz")
    if tens:
        parts.append(_TENS_TR[tens])
    if ones:
        parts.append(_ONES_TR[ones])
    return " ".join(parts)


def _tr_year_word(n: int) -> str:
    if n < 1000 or n > 2099:
        return str(n)
    thousands, rest = divmod(n, 1000)
    prefix = "bin" if thousands == 1 else f"{_ONES_TR[thousands]} bin"
    if rest == 0:
        return prefix
    return f"{prefix} {_tr_number_word(rest)}"


_YEAR_RE = re.compile(r"\b(1\d{3}|20\d{2})\b")
_TARIH_PAPER_RE = re.compile(r"\b(Tarih|tarih)[\s\-]+([12])\b")
_CHOICE_LETTER_SPOKEN = {"B": "Be", "C": "Ce", "D": "De"}
_CHOICE_LABEL_RE = re.compile(r"\b([BCD])\s+(şıkkı(?:nı|n[ıi]|nda|ndan)?|seçeneği(?:ni|nde|nden)?)\b")


def normalize_interface_tts_text(text: str) -> str:
    """Expand unambiguous Turkish exam/history acronyms, ordinals, years, and duration numbers for clean TTS."""
    out = text
    for pattern, replacement in _UI_ABBREV_RULES:
        out = pattern.sub(replacement, out)

    def _replace_ordinal(match: re.Match[str]) -> str:
        num = int(match.group(1))
        word = _TURKISH_ORDINALS.get(num)
        return f"{word} " if word else match.group(0)

    out = _ORDINAL_DOT_RE.sub(_replace_ordinal, out)
    out = _TARIH_PAPER_RE.sub(lambda m: f"{m.group(1)} {'bir' if m.group(2) == '1' else 'iki'}", out)
    out = _CHOICE_LABEL_RE.sub(lambda m: f"{_CHOICE_LETTER_SPOKEN[m.group(1)]} {m.group(2)}", out)
    out = _YEAR_RE.sub(lambda m: _tr_year_word(int(m.group(1))), out)
    out = _CARDINAL_UNIT_RE.sub(lambda m: f"{_tr_number_word(int(m.group(1)))} {m.group(2)}", out)
    return out


def synthesize_fast_interface_text(text: str, *, fallback_fn=None) -> bytes:
    """Instant (<15 ms cached V5 / <350 ms tuned Piper) UI & live coach speech."""
    clean = text.strip()
    if not clean or len(clean) > MAX_SPOKEN_TEXT_CHARS:
        raise LocalTtsUnavailable("local_tts_unavailable")
    spoken = normalize_interface_tts_text(clean)
    root = _cache_root()
    if root is not None:
        v5_version = os.getenv("LOCAL_TTS_V5_CACHE_VERSION", V5_DISK_CACHE_VERSION).strip() or V5_DISK_CACHE_VERSION
        for candidate in (spoken, clean):
            v5_hit = _read_cached_wav(root, v5_version, candidate)
            if v5_hit is not None:
                return v5_hit
        voice_version = os.getenv("LOCAL_TTS_VOICE_CACHE_VERSION", "").strip() or VOICE_CACHE_VERSION
        local_hit = _read_cached_wav(root, voice_version, spoken)
        if local_hit is not None:
            return local_hit
    if fallback_fn is not None:
        try:
            return synthesize_cached_verified_text(spoken)
        except LocalTtsUnavailable:
            return fallback_fn(clean)
    return synthesize_cached_verified_text(spoken)


def synthesize_history_text(text: str, *, allow_v5: bool = True) -> bytes:
    """Prepare history pronunciation and speak the entire turn in one voice."""
    from .history_speech import history_spoken_text

    return synthesize_cached_verified_text(history_spoken_text(text), allow_v5=allow_v5)


def prewarm_history_speech_async(text: str) -> None:
    """Best-effort background TTS synthesis so cached audio is ready when playback requests arrive."""
    if os.getenv("LOCAL_TTS_PREWARM", "").casefold().strip() not in {"1", "true", "yes"}:
        return
    if not text.strip() or (local_tts_url() is None and local_tts_fallback_url() is None):
        return

    def _run() -> None:
        try:
            synthesize_history_text(text)
        except Exception:
            pass

    threading.Thread(target=_run, daemon=True).start()
