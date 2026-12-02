"""Install and verify AYT Tarih-1 V5 audio from Kaggle output + Nov 25 V5 cache."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from typing import Any

from ..demo_audio import MODEL_SHA256


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _is_wav(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            header = handle.read(12)
        return len(header) == 12 and header[:4] == b"RIFF" and header[8:] == b"WAVE"
    except OSError:
        return False


def _load_nov25_assets(nov25_dir: Path) -> dict[str, tuple[Path, dict[str, Any]]]:
    index_path = nov25_dir / "index.json"
    if not index_path.is_file():
        return {}
    manifest = json.loads(index_path.read_text(encoding="utf-8"))
    if manifest.get("model_sha256") != MODEL_SHA256:
        raise ValueError("nov25_model_checksum_mismatch")
    assets: dict[str, tuple[Path, dict[str, Any]]] = {}
    for row in manifest.get("items", []):
        wav_path = (nov25_dir / row["filename"]).resolve()
        if not wav_path.is_relative_to(nov25_dir.resolve()) or not wav_path.is_file():
            continue
        if wav_path.stat().st_size != row["bytes"] or _sha256_file(wav_path) != row["audio_sha256"]:
            raise ValueError(f"nov25_audio_integrity_failed:{row['spoken_text_sha256']}")
        if not _is_wav(wav_path):
            raise ValueError(f"nov25_invalid_wav:{row['spoken_text_sha256']}")
        assets[row["spoken_text_sha256"]] = (wav_path, row)
    return assets


def _find_run_records(downloaded_dir: Path) -> Path:
    candidates = [
        downloaded_dir / "eristem-tts-v5-demo-generated-v1" / "run_records.json",
        downloaded_dir / "run_records.json",
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    found = list(downloaded_dir.rglob("run_records.json"))
    if len(found) != 1:
        raise FileNotFoundError(f"expected_one_run_records_found_{len(found)}")
    return found[0]


def _load_single_kaggle_run(
    downloaded_dir: Path,
    input_manifest_path: Path,
) -> tuple[dict[str, tuple[Path, dict[str, Any]]], set[str]]:
    records_path = _find_run_records(downloaded_dir)
    audio_root = records_path.parent
    report = json.loads(records_path.read_text(encoding="utf-8"))
    if (
        report.get("schema_version") != "v5-demo-audio-v1"
        or report.get("model_sha256") != MODEL_SHA256
        or report.get("input_sha256") != _sha256_file(input_manifest_path)
    ):
        raise ValueError("kaggle_run_records_binding_mismatch")

    assets: dict[str, tuple[Path, dict[str, Any]]] = {}
    failed: set[str] = set()
    for row in report.get("records", []):
        digest = row.get("spoken_text_sha256")
        if row.get("status") != "generated":
            if digest:
                failed.add(str(digest))
            continue
        wav_path = audio_root / "audio" / f"{digest}.wav"
        if not wav_path.is_file() or wav_path.stat().st_size != row["bytes"] or _sha256_file(wav_path) != row["audio_sha256"]:
            raise ValueError(f"kaggle_audio_integrity_failed:{digest}")
        if not _is_wav(wav_path):
            raise ValueError(f"kaggle_invalid_wav:{digest}")
        assets[digest] = (wav_path, row)
    return assets, failed


def _load_kaggle_assets(
    downloaded_dir: Path,
    input_manifest_path: Path,
    patch_sources: list[tuple[Path, Path]] | tuple[tuple[Path, Path], ...] = (),
) -> dict[str, tuple[Path, dict[str, Any]]]:
    assets, failed = _load_single_kaggle_run(downloaded_dir, input_manifest_path)
    for patch_dir, patch_manifest in patch_sources:
        patch_assets, patch_failed = _load_single_kaggle_run(patch_dir, patch_manifest)
        for digest in patch_failed:
            if digest not in patch_assets:
                raise ValueError(f"kaggle_failed_unit:{digest}")
        assets.update(patch_assets)
    for digest in failed:
        if digest not in assets:
            raise ValueError(f"kaggle_failed_unit:{digest}")
    return assets


def install_deneme1_audio(
    *,
    staging_manifest_path: Path,
    nov25_dir: Path,
    downloaded_dir: Path,
    input_manifest_path: Path,
    destination: Path,
    patch_sources: list[tuple[Path, Path]] | tuple[tuple[Path, Path], ...] = (),
) -> dict[str, Any]:
    """Assemble and integrity-verify all AYT Tarih-1 V5 WAV assets atomically."""
    staging = json.loads(staging_manifest_path.read_text(encoding="utf-8"))
    if staging.get("voice_model_sha256") != MODEL_SHA256:
        raise ValueError("staging_model_checksum_mismatch")

    nov25_assets = _load_nov25_assets(nov25_dir)
    kaggle_assets = _load_kaggle_assets(downloaded_dir, input_manifest_path, patch_sources=patch_sources)

    installed_items: list[dict[str, Any]] = []
    source_files: dict[str, Path] = {}
    reused_count = 0
    kaggle_count = 0

    for item in staging["items"]:
        digest = item["spoken_text_sha256"]
        if digest in kaggle_assets:
            wav_path, meta = kaggle_assets[digest]
            kaggle_count += 1
        elif digest in nov25_assets:
            wav_path, meta = nov25_assets[digest]
            reused_count += 1
        else:
            raise KeyError(f"missing_v5_audio_for_unit:{item['id']}:{digest}")

        source_files[digest] = wav_path
        installed_items.append({
            "kind": "question",
            "id": item["id"],
            "spoken_text_sha256": digest,
            "filename": f"audio/{digest}.wav",
            "bytes": int(meta["bytes"]),
            "audio_sha256": meta["audio_sha256"],
        })

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".ayt-v5-install-", dir=destination.parent) as tmp_dir:
        stage_dir = Path(tmp_dir) / "installed"
        audio_dir = stage_dir / "audio"
        audio_dir.mkdir(parents=True)
        for digest, src in source_files.items():
            shutil.copy2(src, audio_dir / f"{digest}.wav")
        index_payload = {
            "schema_version": "v5-demo-installed-v1",
            "model_sha256": MODEL_SHA256,
            "runtime_enabled": True,
            "requires_listening_review": False,
            "source_sha256": {"question": staging["pack_checksums"]},
            "items": installed_items,
        }
        (stage_dir / "index.json").write_text(
            json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        if destination.exists():
            backup = Path(tmp_dir) / "old"
            destination.replace(backup)
        stage_dir.replace(destination)

    return {
        "installed_units": len(installed_items),
        "unique_wavs": len(source_files),
        "from_kaggle": kaggle_count,
        "reused_from_nov25": reused_count,
        "destination": str(destination),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--staging-manifest",
        type=Path,
        default=Path("data/private/tts-v5-ayt-deneme1-staging/full_units_manifest.json"),
    )
    parser.add_argument(
        "--nov25-dir",
        type=Path,
        default=Path("data/private/tts-v5-ayt-static-candidate-2026-11-25"),
    )
    parser.add_argument(
        "--downloaded-dir",
        type=Path,
        default=Path("data/private/tts-v5-ayt-deneme1-downloaded-v1"),
    )
    parser.add_argument(
        "--input-manifest",
        type=Path,
        default=Path("data/private/tts-v5-ayt-deneme1-input-2026-12-01/manifest.json"),
    )
    parser.add_argument(
        "--destination",
        type=Path,
        default=Path("data/private/tts-v5-ayt-deneme1-installed-v1"),
    )
    parser.add_argument(
        "--patch",
        nargs=2,
        action="append",
        metavar=("DOWNLOADED_DIR", "INPUT_MANIFEST"),
        default=[],
    )
    args = parser.parse_args()
    patch_sources = [(Path(d), Path(m)) for d, m in args.patch]
    summary = install_deneme1_audio(
        staging_manifest_path=args.staging_manifest,
        nov25_dir=args.nov25_dir,
        downloaded_dir=args.downloaded_dir,
        input_manifest_path=args.input_manifest,
        destination=args.destination,
        patch_sources=patch_sources,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
