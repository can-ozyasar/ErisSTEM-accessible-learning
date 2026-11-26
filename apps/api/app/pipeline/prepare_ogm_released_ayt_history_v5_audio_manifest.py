"""Prepare fixed Kaggle V5 audio input from staged released AYT questions."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from ..history_speech import history_spoken_text
from .prepare_ayt_history_v5_audio_manifest import SCHEMA, VOICE_MODEL_SHA256


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _spoken(value: str) -> str:
    result = history_spoken_text(re.sub(r"\s+", " ", value).strip())
    if not result or len(result) > 8_000:
        raise ValueError("invalid_spoken_text")
    return result


def build(candidates: dict, answer_key: dict) -> dict:
    """Create only non-review question/choice units, bound to both inputs."""
    if candidates.get("schema") != "ogm-released-ayt-history-candidates-v1":
        raise ValueError("released_candidates_required")
    if answer_key.get("schema") != "ogm-released-ayt-history-answer-key-v1":
        raise ValueError("released_answer_key_required")
    source_checksum = candidates.get("source_checksum")
    if source_checksum != answer_key.get("source_checksum"):
        raise ValueError("source_checksum_mismatch")
    keyed = {row["candidate_id"] for row in answer_key.get("records", [])
             if isinstance(row, dict) and isinstance(row.get("candidate_id"), str)}
    items = []
    for row in candidates.get("rows", []):
        identifier = row.get("candidate_id")
        question = row.get("question", {})
        if not isinstance(identifier, str) or identifier not in keyed or not isinstance(question, dict):
            continue
        units = [("question_stem", "stem", " ".join(
            str(part.get("text", "")) for part in question.get("parts", []) if isinstance(part, dict)
        ))]
        units.extend(("choice", f"choice-{choice['label'].casefold()}",
                      f"{choice['label']} şıkkı. {choice['text']}")
                     for choice in question.get("choices", []) if isinstance(choice, dict)
                     and choice.get("label") in "ABCDE" and isinstance(choice.get("text"), str))
        if len(units) != 6:
            raise ValueError("incomplete_question_audio_units")
        for role, suffix, text in units:
            spoken = _spoken(text)
            items.append({"kind": "question", "id": f"released:{identifier}:{suffix}",
                          "static_role": role, "spoken_text": spoken,
                          "spoken_text_sha256": _digest(spoken),
                          "contains_digits": bool(re.search(r"\d", spoken))})
    if not items:
        raise ValueError("no_audio_items")
    if len({item["id"] for item in items}) != len(items):
        raise ValueError("duplicate_audio_unit")
    pack_checksum = _digest(json.dumps({"candidates": candidates.get("source_checksum"),
                                         "answer_key": answer_key.get("source_checksum"),
                                         "candidate_ids": sorted(keyed)},
                                        ensure_ascii=False, sort_keys=True))
    return {"schema_version": SCHEMA, "pack_id": "ogm-released-ayt-history-ea-v1",
            "pack_checksum": pack_checksum, "voice_model_sha256": VOICE_MODEL_SHA256,
            "runtime_enabled": False, "requires_listener_review": True,
            "notice": "Private Kaggle static audio input for staged released questions; no student runtime is enabled.",
            "items": items,
            "summary": {"questions": len(items) // 6, "static_units": len(items),
                        "unique_texts": len({item["spoken_text_sha256"] for item in items}),
                        "units_with_digits_withheld": sum(item["contains_digits"] for item in items)}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--answer-key", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("refusing_to_overwrite_static_audio_input")
    payload = build(json.loads(args.candidates.read_text(encoding="utf-8")),
                    json.loads(args.answer_key.read_text(encoding="utf-8")))
    args.output.mkdir(parents=True)
    (args.output / "manifest.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
