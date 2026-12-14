#!/usr/bin/env python3
"""
ErişSTEM local, privacy-first, frequency-gated Turkish wake-word & command engine.
- Zero network calls; zero audio written to disk.
- Stage 1: 300-3400 Hz FFT speech-band energy & noise-floor gate (<1% CPU when idle).
- Stage 2: Offline Vosk Turkish streaming recognizer activated only on speech-band energy.
"""

from __future__ import annotations

import collections
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
from vosk import KaldiRecognizer, Model, SetLogLevel

SetLogLevel(-1)

SAMPLE_RATE = 16000
CHANNELS = 1
FRAME_SAMPLES = 1024  # 64 ms at 16 kHz
FRAME_BYTES = FRAME_SAMPLES * 2
PRE_ROLL_FRAMES = 22  # ~1.4 seconds pre-roll so wake start is never clipped
MAX_UTTERANCE_FRAMES = 70  # ~4.5 seconds rolling buffer for one-breath wake+command
MAX_COMMAND_FRAMES = 140  # ~9.0 seconds max buffer for Whisper command transcription
SILENCE_HANGOVER_SEC = 0.60
COMMAND_SILENCE_SEC = 0.55
COMMAND_TIMEOUT_SEC = 7.5
ECHO_COOLDOWN_SEC = 0.20
COMMAND_ENERGY_SILENCE_SEC = 0.85
WHISPER_INITIAL_PROMPT = (
    "ErişSTEM başla devam et tarih deneme sınav soru bankası kitap soruyu bir daha oku şıkları oku "
    "A şıkkını oku B şıkkını işaretle C şıkkını seç D E evet hayır onayla "
    "sonraki soru önceki soru 5 dakika 10 dakika 15 dakika 30 dakika tam süre "
    "deneme kitabı çıkmış sorular 2018 2019 2020 2021 2022 2023 2024 2025 2026 Tarih 1 Tarih 2."
)

# Normalized Turkish wake triggers (including common acoustic variants of "Eriş")
WAKE_PATTERNS = (
    r"\b(?:hey\s+|ey\s+|merhaba\s+|selam\s+|dinle\s+)?(?:eriş\s*stem|eristem|eriş\s*sistem|erişten|erişim|eriş)\b",
    r"\b(?:hey|merhaba|selam)\s+asistan\b",
    r"\bsesli\s+rehber\b",
)
WAKE_REGEX = re.compile("|".join(WAKE_PATTERNS), re.IGNORECASE)
ACOUSTIC_WAKE_COUSIN_RE = re.compile(
    r"^(?:(?:hey|ey|merhaba|selam|dinle)\s+)?(?:eriş|eristem|erişten|erişim|peri|bir iş|her iş|erişin|erişti)\b[,.\s]*",
    re.IGNORECASE,
)

# Constrained grammar for wake monitoring (every token exists in vosk-model-small-tr-0.3).
# Restricting the wake graph prevents rare Turkish words like "eriş" from being rewritten
# to high-frequency neighbours ("bir iş", "pirinç") before switching to full-vocab command mode.
WAKE_GRAMMAR = json.dumps(
    [
        "eriş",
        "hey eriş",
        "merhaba eriş",
        "erişim",
        "eriş sistem",
        "hey asistan",
        "merhaba asistan",
        "[unk]",
    ],
    ensure_ascii=False,
)


def emit(event_type: str, **payload: object) -> None:
    msg = {"type": event_type, **payload}
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def normalize_tr(text: str) -> str:
    return (
        text.lower()
        .replace("i̇", "i")
        .strip()
    )


def strip_wake_prefix(text: str) -> tuple[bool, str]:
    """Return (matched_wake, remaining_command_text)."""
    norm = normalize_tr(text)
    match = WAKE_REGEX.search(norm)
    if not match:
        return False, ""
    tail = norm[match.end():].strip(" ,.!?:;")
    return True, tail


def find_capture_command() -> list[str]:
    if shutil.which("parec"):
        return [
            "parec",
            "--format=s16le",
            f"--rate={SAMPLE_RATE}",
            f"--channels={CHANNELS}",
            "--latency-msec=64",
        ]
    if shutil.which("pw-record"):
        return [
            "pw-record",
            "--format=s16",
            f"--rate={SAMPLE_RATE}",
            f"--channels={CHANNELS}",
            "-",
        ]
    if shutil.which("arecord"):
        return [
            "arecord",
            "-q",
            "-f",
            "S16_LE",
            "-r",
            str(SAMPLE_RATE),
            "-c",
            str(CHANNELS),
            "-t",
            "raw",
            "-",
        ]
    raise RuntimeError("Sistemde mikrofon yakalama aracı (parec/pw-record/arecord) bulunamadı.")


class FrequencyGate:
    """200-5500 Hz speech-band energy + adaptive noise-floor gate (sub-150 Hz hum immune)."""

    def __init__(self) -> None:
        self.window = np.hanning(FRAME_SAMPLES).astype(np.float32)
        self.win_energy = float(np.sum(self.window * self.window))
        freqs = np.fft.rfftfreq(FRAME_SAMPLES, d=1.0 / SAMPLE_RATE)
        # Include 3.4-5.5 kHz so Turkish fricatives like 'ş' in "Eriş" count as speech energy.
        self.speech_mask = (freqs >= 200.0) & (freqs <= 5500.0)
        self.non_rumble_mask = freqs >= 150.0
        self.noise_floor = 0.0025

    def analyze(self, pcm_bytes: bytes) -> tuple[bool, float]:
        samples = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        # Strip DC offset before windowing so sub-150 Hz laptop mic hum never swamps speech ratio.
        samples = samples - float(np.mean(samples))
        spectrum = np.abs(np.fft.rfft(samples * self.window))
        power = spectrum * spectrum
        speech_power = float(np.sum(power[self.speech_mask]))
        non_rumble_power = float(np.sum(power[self.non_rumble_mask])) + 1e-12
        # Parseval scaling gives true time-domain RMS within 200-5500 Hz.
        speech_rms = float(np.sqrt(2.0 * speech_power / (FRAME_SAMPLES * self.win_energy)))
        speech_ratio = speech_power / non_rumble_power

        threshold = max(0.0030, self.noise_floor * 1.85)
        is_speech = speech_rms >= threshold and speech_ratio >= 0.28
        if not is_speech and speech_rms <= self.noise_floor * 2.2:
            updated = 0.94 * self.noise_floor + 0.06 * speech_rms
            self.noise_floor = min(0.020, max(0.0012, updated))
        level = min(1.0, speech_rms / 0.08)
        return is_speech, round(level, 3)


class WakeSpeechEngine:
    def __init__(self, model_dir: Path) -> None:
        if not model_dir.exists():
            raise FileNotFoundError(f"Türkçe konuşma modeli bulunamadı: {model_dir}")
        self.model = Model(str(model_dir))
        self.gate = FrequencyGate()
        self.lock = threading.Lock()
        self.wake_enabled = False
        self.command_mode = False
        self.command_started_at = 0.0
        self.reset_command_state = False
        self.muted = False
        self.unmuted_at = 0.0
        self.running = True
        self.capture_proc: subprocess.Popen[bytes] | None = None
        self.whisper_model: object | None = None
        self.whisper_ready = False
        self._whisper_lock = threading.Lock()
        self._start_whisper_loader()

    def _start_whisper_loader(self) -> None:
        if os.environ.get("ERISTEM_DISABLE_WHISPER", "").strip() == "1":
            return

        def _load() -> None:
            try:
                from faster_whisper import WhisperModel

                model_name = os.environ.get("ERISTEM_WHISPER_MODEL", "base").strip() or "base"
                cache_dir = Path(__file__).resolve().parent.parent / "models" / "whisper-cache"
                cache_dir.mkdir(parents=True, exist_ok=True)
                threads = min(6, max(2, os.cpu_count() or 4))
                model = WhisperModel(
                    model_name,
                    device="cpu",
                    compute_type="int8",
                    cpu_threads=threads,
                    download_root=str(cache_dir),
                    local_files_only=True,
                )
                with self._whisper_lock:
                    self.whisper_model = model
                    self.whisper_ready = True
                emit("stt_upgrade", engine=f"faster-whisper-{model_name}")
            except Exception:
                # Gracefully stay on Vosk if faster-whisper or model weights are unavailable.
                return

        threading.Thread(target=_load, daemon=True).start()

    def transcribe_command_chunks(self, chunks: list[bytes], fallback_text: str = "") -> str:
        """Transcribe post-wake command PCM with local faster-whisper, falling back to Vosk."""
        with self._whisper_lock:
            model = self.whisper_model if self.whisper_ready else None
        if model is None or not chunks:
            return fallback_text
        try:
            pcm = b"".join(chunks)
            audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
            if audio.size < int(SAMPLE_RATE * 0.16):
                return fallback_text
            segments, _ = model.transcribe(  # type: ignore[attr-defined]
                audio,
                language="tr",
                beam_size=1,
                vad_filter=False,
                condition_on_previous_text=False,
                initial_prompt=WHISPER_INITIAL_PROMPT,
            )
            raw = normalize_tr(" ".join(seg.text for seg in segments if seg.text))
            if not raw:
                return fallback_text
            matched, remainder = strip_wake_prefix(raw)
            if matched and remainder:
                return remainder
            cleaned = ACOUSTIC_WAKE_COUSIN_RE.sub("", raw, count=1).strip(" ,.!?:;")
            return cleaned or raw
        except Exception:
            return fallback_text

    def make_wake_recognizer(self) -> KaldiRecognizer:
        return KaldiRecognizer(self.model, SAMPLE_RATE, WAKE_GRAMMAR)

    def make_command_recognizer(self) -> KaldiRecognizer:
        return KaldiRecognizer(self.model, SAMPLE_RATE)

    def decode_trailing_command(self, chunks: list[bytes]) -> str:
        """Re-decode an already wake-confirmed one-breath utterance for any trailing command."""
        if not chunks:
            return ""
        cmd_rec = self.make_command_recognizer()
        for buffered in chunks:
            cmd_rec.AcceptWaveform(buffered)
        raw = normalize_tr(json.loads(cmd_rec.FinalResult()).get("text", "")).replace("[unk]", "").strip()
        vosk_result = ""
        if raw:
            matched, remainder = strip_wake_prefix(raw)
            if matched:
                vosk_result = remainder
            else:
                stripped = ACOUSTIC_WAKE_COUSIN_RE.sub("", raw, count=1).strip(" ,.!?:;")
                vosk_result = stripped if stripped != raw else ""
        whisper_result = self.transcribe_command_chunks(chunks, fallback_text=vosk_result)
        return whisper_result or vosk_result

    def open_capture(self) -> subprocess.Popen[bytes]:
        cmd = find_capture_command()
        return subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            bufsize=FRAME_BYTES * 4,
        )

    def handle_stdin(self) -> None:
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            try:
                cmd = json.loads(line)
            except json.JSONDecodeError:
                continue
            action = cmd.get("action")
            with self.lock:
                if action == "start_wake":
                    self.wake_enabled = True
                    emit("state", wakeEnabled=True, stage="listening_wake")
                elif action == "stop_wake":
                    self.wake_enabled = False
                    self.command_mode = False
                    emit("state", wakeEnabled=False, stage="idle")
                elif action == "listen_once":
                    self.muted = False
                    self.unmuted_at = time.monotonic() + 0.04
                    self.command_mode = True
                    self.command_started_at = time.monotonic()
                    self.reset_command_state = True
                    emit("state", wakeEnabled=self.wake_enabled, stage="listening_command")
                elif action == "set_muted":
                    next_muted = bool(cmd.get("muted"))
                    if self.muted and not next_muted:
                        self.unmuted_at = time.monotonic() + ECHO_COOLDOWN_SEC
                    self.muted = next_muted
                elif action == "quit":
                    self.running = False
                    break

    def run(self) -> None:
        threading.Thread(target=self.handle_stdin, daemon=True).start()
        emit("ready")

        recognizer: KaldiRecognizer | None = None
        pre_roll: collections.deque[bytes] = collections.deque(maxlen=PRE_ROLL_FRAMES)
        utterance_chunks: collections.deque[bytes] = collections.deque(maxlen=MAX_UTTERANCE_FRAMES)
        command_chunks: collections.deque[bytes] = collections.deque(maxlen=MAX_COMMAND_FRAMES)
        decoding_active = False
        command_had_speech = False
        last_speech_at = 0.0
        wake_emitted_in_utterance = False
        last_energy_emit = 0.0

        while self.running:
            with self.lock:
                need_mic = self.wake_enabled or self.command_mode
                is_muted = self.muted or (time.monotonic() < self.unmuted_at)
                in_command_mode = self.command_mode
                cmd_elapsed = time.monotonic() - self.command_started_at if in_command_mode else 0.0
                do_reset_cmd = self.reset_command_state
                if do_reset_cmd:
                    self.reset_command_state = False

            if do_reset_cmd:
                pre_roll.clear()
                utterance_chunks.clear()
                command_chunks.clear()
                recognizer = None
                decoding_active = False
                command_had_speech = False
                wake_emitted_in_utterance = False

            if in_command_mode and cmd_elapsed > COMMAND_TIMEOUT_SEC:
                with self.lock:
                    self.command_mode = False
                    wake_stage = "listening_wake" if self.wake_enabled else "idle"
                vosk_tail = ""
                if recognizer is not None:
                    final_json = json.loads(recognizer.FinalResult())
                    vosk_tail = normalize_tr(final_json.get("text", "")).replace("[unk]", "").strip()
                    recognizer = None
                final_cmd = self.transcribe_command_chunks(list(command_chunks), fallback_text=vosk_tail)
                if final_cmd:
                    _, remainder = strip_wake_prefix(final_cmd)
                    emit("command", text=remainder or final_cmd)
                else:
                    emit("command_timeout")
                command_chunks.clear()
                decoding_active = False
                command_had_speech = False
                wake_emitted_in_utterance = False
                emit("state", wakeEnabled=self.wake_enabled, stage=wake_stage)
                continue

            if not need_mic:
                if self.capture_proc is not None:
                    self.capture_proc.terminate()
                    self.capture_proc = None
                recognizer = None
                decoding_active = False
                command_had_speech = False
                wake_emitted_in_utterance = False
                pre_roll.clear()
                utterance_chunks.clear()
                command_chunks.clear()
                time.sleep(0.08)
                continue

            if self.capture_proc is None or self.capture_proc.poll() is not None:
                try:
                    self.capture_proc = self.open_capture()
                except Exception as exc:
                    emit("error", message=str(exc))
                    with self.lock:
                        self.wake_enabled = False
                        self.command_mode = False
                    time.sleep(0.5)
                    continue

            stdout = self.capture_proc.stdout
            if stdout is None:
                time.sleep(0.05)
                continue
            chunk = stdout.read(FRAME_BYTES)
            if not chunk or len(chunk) < FRAME_BYTES:
                time.sleep(0.02)
                continue

            if is_muted:
                pre_roll.clear()
                utterance_chunks.clear()
                command_chunks.clear()
                recognizer = None
                decoding_active = False
                command_had_speech = False
                wake_emitted_in_utterance = False
                continue

            now = time.monotonic()
            is_speech, energy = self.gate.analyze(chunk)
            if now - last_energy_emit > 0.25 and (is_speech or in_command_mode):
                last_energy_emit = now
                emit("energy", level=energy, speech=is_speech)

            if not decoding_active and not in_command_mode:
                pre_roll.append(chunk)
                if not is_speech:
                    continue
                # Human speech-band energy detected: spin up constrained wake recognizer with pre-roll
                decoding_active = True
                wake_emitted_in_utterance = False
                last_speech_at = now
                utterance_chunks.clear()
                recognizer = self.make_wake_recognizer()
                for buffered in pre_roll:
                    utterance_chunks.append(buffered)
                    recognizer.AcceptWaveform(buffered)
                pre_roll.clear()
                continue

            if recognizer is None:
                recognizer = self.make_command_recognizer() if in_command_mode else self.make_wake_recognizer()
                last_speech_at = now

            if is_speech:
                last_speech_at = now
            utterance_chunks.append(chunk)

            accepted = recognizer.AcceptWaveform(chunk)
            if accepted:
                res = json.loads(recognizer.Result())
                text = normalize_tr(res.get("text", ""))
            else:
                partial = json.loads(recognizer.PartialResult())
                text = normalize_tr(partial.get("partial", ""))

            if in_command_mode:
                if is_speech:
                    if not command_had_speech:
                        # Include a short pre-roll before speech onset so Whisper gets clean onset without 5s of leading silence.
                        for buffered in list(pre_roll)[-8:]:
                            command_chunks.append(buffered)
                        pre_roll.clear()
                    command_had_speech = True
                    command_chunks.append(chunk)
                elif command_had_speech:
                    command_chunks.append(chunk)
                else:
                    pre_roll.append(chunk)
                clean_text = text.replace("[unk]", "").strip()
                if wake_emitted_in_utterance and clean_text:
                    clean_text = ACOUSTIC_WAKE_COUSIN_RE.sub("", clean_text, count=1).strip()
                if clean_text and not accepted:
                    _, clean_partial = strip_wake_prefix(clean_text)
                    emit("partial", text=clean_partial or clean_text)
                silence_for = now - last_speech_at
                vosk_done = (accepted and clean_text) or (clean_text and silence_for >= COMMAND_SILENCE_SEC)
                energy_done = command_had_speech and silence_for >= COMMAND_ENERGY_SILENCE_SEC and len(command_chunks) >= 4
                if vosk_done or energy_done:
                    final_raw = clean_text if accepted else normalize_tr(json.loads(recognizer.FinalResult()).get("text", ""))
                    final_text = final_raw.replace("[unk]", "").strip()
                    if wake_emitted_in_utterance and final_text:
                        final_text = ACOUSTIC_WAKE_COUSIN_RE.sub("", final_text, count=1).strip()
                    best_text = self.transcribe_command_chunks(list(command_chunks), fallback_text=final_text)
                    if best_text:
                        _, remainder = strip_wake_prefix(best_text)
                        emit("command", text=remainder or best_text)
                        recognizer = None
                        decoding_active = False
                        command_had_speech = False
                        wake_emitted_in_utterance = False
                        utterance_chunks.clear()
                        command_chunks.clear()
                        with self.lock:
                            self.command_mode = False
                            next_stage = "listening_wake" if self.wake_enabled else "idle"
                        emit("state", wakeEnabled=self.wake_enabled, stage=next_stage)
                    else:
                        # False energy spike (cough/click) produced no words: reset and keep listening until timeout.
                        command_had_speech = False
                        command_chunks.clear()
                        recognizer = self.make_command_recognizer()
                continue

            # Wake-word monitoring mode (constrained WAKE_GRAMMAR active while speech energy is recent)
            if text and not wake_emitted_in_utterance and not text.lstrip().startswith("[unk]"):
                matched, _remainder = strip_wake_prefix(text)
                if matched:
                    wake_emitted_in_utterance = True
                    emit("wake", phrase=text.replace("[unk]", "").strip() or text)
                    # Switch immediately to unconstrained full-vocabulary recognizer with 384ms overlap.
                    recognizer = self.make_command_recognizer()
                    command_chunks.clear()
                    for tail_chunk in list(utterance_chunks)[-6:]:
                        recognizer.AcceptWaveform(tail_chunk)
                        command_chunks.append(tail_chunk)
                    with self.lock:
                        self.command_mode = True
                        self.command_started_at = now
                    emit("state", wakeEnabled=self.wake_enabled, stage="listening_command")
                    continue

            if now - last_speech_at > SILENCE_HANGOVER_SEC:
                # End of utterance -> check FinalResult for wake + one-breath trailing command
                if recognizer is not None:
                    final_text = normalize_tr(json.loads(recognizer.FinalResult()).get("text", ""))
                    if not final_text.lstrip().startswith("[unk]"):
                        matched, _remainder = strip_wake_prefix(final_text)
                    else:
                        matched = False
                    if matched:
                        emit("wake", phrase=final_text.replace("[unk]", "").strip() or final_text)
                        trailing = self.decode_trailing_command(list(utterance_chunks))
                        if trailing:
                            emit("command", text=trailing)
                            emit("state", wakeEnabled=self.wake_enabled, stage="listening_wake" if self.wake_enabled else "idle")
                        else:
                            with self.lock:
                                self.command_mode = True
                                self.command_started_at = now
                            emit("state", wakeEnabled=self.wake_enabled, stage="listening_command")
                recognizer = None
                decoding_active = False
                wake_emitted_in_utterance = False
                utterance_chunks.clear()

        if self.capture_proc is not None:
            self.capture_proc.terminate()


def main() -> int:
    default_model = Path(__file__).resolve().parent.parent / "models" / "vosk-model-small-tr-0.3"
    model_dir = Path(os.environ.get("ERISTEM_STT_MODEL_DIR", str(default_model)))
    try:
        engine = WakeSpeechEngine(model_dir)
        engine.run()
        return 0
    except Exception as exc:
        emit("error", message=str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
