"""Resumable offline-cache pre-synthesizer for static AYT history exam stems and choices."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Callable

from .demo_audio import _sha256_file
from .exam_practice import ExamStore
from .job_store import make_session_factory
from .learning_operations import LearningOperationsStore
from .local_tts import VOICE_CACHE_VERSION, _cache_root, _post_tts_wav, local_tts_url
from .pipeline.prepare_ayt_history_v5_audio_manifest import _normalized, _question_ordinal

CHOICE_LABELS = ("A", "B", "C", "D", "E")


def cache_digest(voice_version: str, text: str) -> str:
    """Return the exact salted SHA-256 key used by ``synthesize_cached_verified_text``."""
    return hashlib.sha256(f"{voice_version}\0{text}".encode("utf-8")).hexdigest()


@lru_cache(maxsize=8)
def _load_verified_demo_index(index_path: str, mtime_ns: int) -> tuple[set[str], dict[tuple[str, str], str]] | None:
    """Cache enabled V5 demo manifest source hashes & unit digests once per manifest file."""
    try:
        manifest = json.loads(Path(index_path).read_text(encoding="utf-8"))
        if (
            manifest.get("schema_version") != "v5-demo-installed-v1"
            or manifest.get("model_sha256") != "8ec3a3312b9586a8650c38d2c8e8e8b6214851f13afbaa935ed4c9d598af8503"
            or manifest.get("runtime_enabled") is not True
            or manifest.get("requires_listening_review") is not False
        ):
            return None
        raw_src = (manifest.get("source_sha256") or {}).get("question")
        if isinstance(raw_src, str):
            allowed_src = {raw_src}
        elif isinstance(raw_src, list):
            allowed_src = set(raw_src)
        elif isinstance(raw_src, dict):
            allowed_src = set(raw_src.values())
        else:
            return None
        units = {
            (str(row.get("kind")), str(row.get("id"))): str(row.get("spoken_text_sha256"))
            for row in manifest.get("items") or []
            if row.get("kind") == "question"
        }
        return allowed_src, units
    except (OSError, ValueError, TypeError):
        return None


@lru_cache(maxsize=64)
def _cached_source_sha256(path_str: str, size: int, mtime_ns: int) -> str:
    return _sha256_file(Path(path_str))


@lru_cache(maxsize=256)
def _pack_unit_plan(pack_path_str: str, mtime_ns: int, voice_version: str) -> tuple[tuple[str, int, str, str, str], ...]:
    """Parse pack JSON once without full PDF/Pydantic overhead to map every static stem/choice digest."""
    raw = json.loads(Path(pack_path_str).read_text(encoding="utf-8"))
    plan: list[tuple[str, int, str, str, str]] = []
    for pos, task in enumerate(raw.get("questions") or []):
        stem_txt = _normalized(f"{_question_ordinal(pos + 1)} soru. {task.get('spoken_question', task['question'])}")
        plan.append((
            f"{task['id']}:stem",
            pos,
            hashlib.sha256(stem_txt.encode("utf-8")).hexdigest(),
            f"{cache_digest(voice_version, stem_txt)}.wav",
            stem_txt,
        ))
        for idx_c, choice in enumerate(task.get("choices") or ()):
            ltr = CHOICE_LABELS[idx_c]
            ch_txt = _normalized(f"{ltr} şıkkı. {choice}")
            plan.append((
                f"{task['id']}:choice-{ltr.lower()}",
                pos,
                hashlib.sha256(ch_txt.encode("utf-8")).hexdigest(),
                f"{cache_digest(voice_version, ch_txt)}.wav",
                ch_txt,
            ))
    return tuple(plan)


def _active_demo_manifests() -> list[tuple[set[str], dict[tuple[str, str], str]]]:
    manifests: list[tuple[set[str], dict[tuple[str, str], str]]] = []
    for var in ("LOCAL_TTS_DEMO_ROOT", "LOCAL_TTS_DEMO_EXTRA_ROOT", "LOCAL_TTS_AYT_DENEME_ROOT"):
        configured = os.getenv(var, "").strip()
        if not configured:
            continue
        idx_file = Path(configured) / "index.json"
        if idx_file.is_file():
            loaded = _load_verified_demo_index(str(idx_file), idx_file.stat().st_mtime_ns)
            if loaded is not None:
                manifests.append(loaded)
    return manifests


def summarize_exam_audio_status(store: ExamStore, *, voice_version: str | None = None) -> dict[str, Any]:
    """Return fast per-pack V5 audio readiness (cached + pre-demo) across the exam catalog."""
    vv = (voice_version or os.getenv("LOCAL_TTS_VOICE_CACHE_VERSION", "").strip() or VOICE_CACHE_VERSION)
    root = _cache_root()
    cached_files = {entry.name for entry in os.scandir(root)} if root and root.is_dir() else set()
    demo_manifests = _active_demo_manifests()

    avail = store.availability()
    packs_summary: dict[str, dict[str, int]] = {}
    for pack in avail.get("packs") or []:
        pid = str(pack["pack_id"])
        spath = store.pack_file_path(pid)
        if spath is None or not spath.is_file():
            continue
        stat = spath.stat()
        src_sha = _cached_source_sha256(str(spath), stat.st_size, stat.st_mtime_ns)
        active_demo = [units for allowed_src, units in demo_manifests if src_sha in allowed_src]
        plan = _pack_unit_plan(str(spath), stat.st_mtime_ns, vv)
        q_units_total: dict[int, int] = {}
        q_units_ready: dict[int, int] = {}
        ready = 0
        for uid, pos, tsha, cache_name, _txt in plan:
            q_units_total[pos] = q_units_total.get(pos, 0) + 1
            is_ready = cache_name in cached_files or any(u.get(("question", uid)) == tsha for u in active_demo)
            if is_ready:
                ready += 1
                q_units_ready[pos] = q_units_ready.get(pos, 0) + 1
        ready_q = sum(1 for pos, cnt in q_units_total.items() if q_units_ready.get(pos, 0) == cnt)
        packs_summary[pid] = {
            "ready": ready,
            "total": len(plan),
            "ready_questions": ready_q,
            "total_questions": len(q_units_total),
        }
    return {"voice_version": vv, "packs": packs_summary}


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

    cached_files = {entry.name for entry in os.scandir(cache_root)} if cache_root and cache_root.is_dir() else set()
    demo_manifests = _active_demo_manifests()

    missing: dict[str, str] = {}
    stats = {"tests": 0, "questions": 0, "total_units": 0, "pre_demo": 0, "cached": 0, "missing_units": 0}
    for cid in selected_cats:
        for pack in by_cat.get(cid, [])[:tests_per_category]:
            source_path = store.pack_file_path(pack["pack_id"])
            if source_path is None or not source_path.is_file():
                continue
            stats["tests"] += 1
            stat = source_path.stat()
            src_sha = _cached_source_sha256(str(source_path), stat.st_size, stat.st_mtime_ns)
            active_demo = [units for allowed_src, units in demo_manifests if src_sha in allowed_src]
            plan = _pack_unit_plan(str(source_path), stat.st_mtime_ns, voice_version)
            stats["questions"] += len({pos for _, pos, _, _, _ in plan})
            for uid, _pos, tsha, cache_name, spoken in plan:
                stats["total_units"] += 1
                if any(u.get(("question", uid)) == tsha for u in active_demo):
                    stats["pre_demo"] += 1
                    continue
                if cache_name in cached_files:
                    stats["cached"] += 1
                    continue
                stats["missing_units"] += 1
                missing.setdefault(cache_name.removesuffix(".wav"), spoken)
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
        # Call primary V5 TTS directly (never Piper fallback) so cache slots stay 100% V5.
        headers_tok = auth_token.strip()
        if headers_tok and os.environ.get("LOCAL_TTS_AUTH_TOKEN", "").strip() != headers_tok:
            os.environ["LOCAL_TTS_AUTH_TOKEN"] = headers_tok
        return _post_tts_wav(tts_url, txt, include_auth=True, timeout=timeout_s)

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
