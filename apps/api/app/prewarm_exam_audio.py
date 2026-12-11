"""Resumable offline-cache pre-synthesizer for static AYT history exam stems and choices."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Callable

from .demo_audio import resolve_demo_audio
from .exam_practice import ExamStore
from .job_store import make_session_factory
from .learning_operations import LearningOperationsStore
from .local_tts import VOICE_CACHE_VERSION, _cache_root, _post_tts_wav, local_tts_url
from .pipeline.prepare_ayt_history_v5_audio_manifest import _normalized, _question_ordinal

CHOICE_LABELS = ("A", "B", "C", "D", "E")


def cache_digest(voice_version: str, text: str) -> str:
    """Return the exact salted SHA-256 key used by ``synthesize_cached_verified_text``."""
    return hashlib.sha256(f"{voice_version}\0{text}".encode("utf-8")).hexdigest()


def collect_missing_exam_units(
    store: ExamStore,
    *,
    tests_per_category: int = 10,
    categories: tuple[str, ...] | None = None,
    cache_root: Path | None = None,
    voice_version: str = VOICE_CACHE_VERSION,
) -> tuple[list[tuple[str, str]], dict[str, int]]:
    """Collect deduplicated spoken exam units not yet present in pre-demo manifests or V5 cache."""
    avail = store.availability()
    by_cat: dict[str, list[dict]] = {}
    for pack in avail.get("packs") or []:
        by_cat.setdefault(str(pack["category_id"]), []).append(pack)

    selected_cats = [c["id"] for c in avail.get("categories") or []]
    if categories:
        allowed = set(categories)
        selected_cats = [cid for cid in selected_cats if cid in allowed]

    missing: dict[str, str] = {}
    stats = {"tests": 0, "questions": 0, "total_units": 0, "pre_demo": 0, "cached": 0, "missing_units": 0}
    for cid in selected_cats:
        for pack in by_cat.get(cid, [])[:tests_per_category]:
            stats["tests"] += 1
            tasks = store._tasks_for_pack(pack["pack_id"])
            source_path = store.pack_file_path(pack["pack_id"])
            stats["questions"] += len(tasks)
            for pos, task in enumerate(tasks):
                pairs = [
                    (
                        f"{task['id']}:stem",
                        _normalized(f"{_question_ordinal(pos + 1)} soru. {task.get('spoken_question', task['question'])}"),
                    )
                ]
                for idx_c, choice in enumerate(task["choices"]):
                    ltr = CHOICE_LABELS[idx_c]
                    pairs.append((f"{task['id']}:choice-{ltr.lower()}", _normalized(f"{ltr} şıkkı. {choice}")))
                for uid, spoken in pairs:
                    stats["total_units"] += 1
                    if resolve_demo_audio("question", uid, spoken, source_path) is not None:
                        stats["pre_demo"] += 1
                        continue
                    digest = cache_digest(voice_version, spoken)
                    if cache_root is not None and (cache_root / f"{digest}.wav").is_file():
                        stats["cached"] += 1
                        continue
                    stats["missing_units"] += 1
                    missing.setdefault(digest, spoken)
    return list(missing.items()), stats


def prewarm_missing_units(
    units: list[tuple[str, str]],
    *,
    cache_root: Path,
    tts_url: str,
    auth_token: str = "",
    timeout_s: float = 90.0,
    retries: int = 2,
    synth_fn: Callable[[str, str], bytes] | None = None,
) -> dict[str, int]:
    """Synthesize each deduplicated unit atomically via primary V5 TTS without Piper contamination."""
    cache_root.mkdir(parents=True, exist_ok=True)
    generated = 0
    failed = 0
    skipped = 0
    started = time.monotonic()

    def _call_primary(txt: str) -> bytes:
        if synth_fn is not None:
            return synth_fn(tts_url, txt)
        headers_tok = auth_token.strip()
        # Call primary V5 TTS directly (never Piper fallback) so cache slots stay 100% V5.
        prev_timeout = os.environ.get("LOCAL_TTS_TIMEOUT_SECONDS")
        os.environ["LOCAL_TTS_TIMEOUT_SECONDS"] = str(int(timeout_s))
        try:
            if headers_tok:
                os.environ["LOCAL_TTS_AUTH_TOKEN"] = headers_tok
            return _post_tts_wav(tts_url, txt)
        finally:
            if prev_timeout is None:
                os.environ.pop("LOCAL_TTS_TIMEOUT_SECONDS", None)
            else:
                os.environ["LOCAL_TTS_TIMEOUT_SECONDS"] = prev_timeout

    total = len(units)
    for idx, (digest, spoken) in enumerate(units, start=1):
        target = cache_root / f"{digest}.wav"
        if target.is_file():
            skipped += 1
            continue
        wav: bytes | None = None
        last_err: Exception | None = None
        for attempt in range(retries + 1):
            try:
                wav = _call_primary(spoken)
                break
            except Exception as err:  # noqa: BLE001
                last_err = err
                if attempt < retries:
                    time.sleep(2.0)
        if wav is None:
            failed += 1
            print(f"[prewarm {idx}/{total}] HATA ({type(last_err).__name__ if last_err else 'err'}): {spoken[:60]}", flush=True)
            continue
        with NamedTemporaryFile("wb", dir=cache_root, prefix=".prewarm.", suffix=".wav", delete=False) as tmp:
            tmp.write(wav)
            tmp_path = Path(tmp.name)
        tmp_path.replace(target)
        generated += 1
        if idx % 10 == 0 or idx == total:
            elapsed = max(0.1, time.monotonic() - started)
            rate = generated / elapsed
            eta_min = round(((total - idx) / rate) / 60.0, 1) if rate > 0 else 0.0
            print(f"[prewarm {idx}/{total}] uretildi={generated} atlandi={skipped} hata={failed} kalan~{eta_min} dk", flush=True)

    return {"total": total, "generated": generated, "skipped": skipped, "failed": failed}


def main() -> None:
    parser = argparse.ArgumentParser(description="Pre-generate static AYT exam stem/choice V5 WAV cache")
    parser.add_argument("--tests-per-category", type=int, default=10)
    parser.add_argument("--category", action="append", default=[])
    parser.add_argument("--limit", type=int, default=0, help="Optional max unique units to synthesize")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--timeout", type=float, default=90.0)
    args = parser.parse_args()

    tts_url = local_tts_url()
    if not tts_url and not args.dry_run:
        raise RuntimeError("LOCAL_TTS_URL yapılandırılmamış")
    cache_root = _cache_root()
    if cache_root is None:
        raise RuntimeError("LOCAL_TTS_CACHE_ROOT yapılandırılmamış")
    voice_version = os.getenv("LOCAL_TTS_VOICE_CACHE_VERSION", "").strip() or VOICE_CACHE_VERSION

    db_url = os.getenv("DATABASE_URL", "sqlite:///:memory:")
    store = ExamStore(LearningOperationsStore(make_session_factory(db_url)))
    units, stats = collect_missing_exam_units(
        store,
        tests_per_category=args.tests_per_category,
        categories=tuple(args.category) if args.category else None,
        cache_root=cache_root,
        voice_version=voice_version,
    )
    if args.limit > 0:
        units = units[: args.limit]
    print(json.dumps({"stats": stats, "unique_to_generate": len(units), "voice_version": voice_version}, ensure_ascii=False), flush=True)
    if args.dry_run:
        return
    assert tts_url is not None
    summary = prewarm_missing_units(
        units,
        cache_root=cache_root,
        tts_url=tts_url,
        auth_token=os.getenv("LOCAL_TTS_AUTH_TOKEN", ""),
        timeout_s=args.timeout,
    )
    print(json.dumps({"summary": summary}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
