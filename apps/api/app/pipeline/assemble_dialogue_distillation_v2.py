"""Validate 14B teacher targets and assemble completion-only QLoRA input v2."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

REQUEST_SCHEMA = "eristem-history-tutor-dialogue-distillation-requests-v2"
SCHEMA = "eristem-history-tutor-dialogue-distillation-input-v2"
ANSWER = re.compile(r"(?:doğru\s*(?:cevap|şık)|cevap\s*(?:[a-e]|:)|şık\s*[a-e]|[a-e]\s*şıkkı)", re.I)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prompt(messages: list[dict[str, str]]) -> str:
    """Tokenizer-independent role serialization used for teacher and student."""
    labels = {"system": "Sistem", "user": "Öğrenci", "assistant": "Koç"}
    return "\n\n".join(f"{labels[item['role']]}: {item['content']}" for item in messages) + "\n\nKoç:\n"


def validate_target(request: dict, target: dict) -> str:
    if target.get("id") != request["id"] or not isinstance(target.get("completion"), str):
        raise ValueError("öğretmen hedefi istek kimliğiyle eşleşmiyor")
    text = " ".join(target["completion"].split())
    if not 2 <= len(text) <= 520:
        raise ValueError("öğretmen yanıtı uzunluğu geçersiz")
    if ANSWER.search(text):
        raise ValueError("öğretmen yanıtında erken cevap sızıntısı var")
    if request["behaviour"] == "gratitude":
        # Acknowledge instead of restarting a history lecture after thanks.
        if not any(word in text.casefold() for word in ("rica", "sevind", "iyi", "harika", "memnun")):
            raise ValueError("teşekkür davranışı doğal karşılanmamış")
    return text


def build(request_dir: Path, target_dir: Path) -> tuple[dict, dict[str, list[dict]]]:
    request_manifest = json.loads((request_dir / "manifest.json").read_text(encoding="utf-8"))
    if request_manifest.get("schema") != REQUEST_SCHEMA or request_manifest.get("teacher_targets_generated") is not False:
        raise ValueError("doğrulanmış v2 öğretmen istek paketi gerekli")
    output: dict[str, list[dict]] = {}
    for split in ("train", "dev"):
        requests = [json.loads(line) for line in (request_dir / f"{split}_requests.jsonl").read_text(encoding="utf-8").splitlines() if line]
        targets = [json.loads(line) for line in (target_dir / f"{split}_targets.jsonl").read_text(encoding="utf-8").splitlines() if line]
        by_id = {item.get("id"): item for item in targets}
        if len(by_id) != len(targets) or set(by_id) != {item["id"] for item in requests}:
            raise ValueError("öğretmen hedef kümesi eksik veya yinelenmiş")
        output[split] = [{"id": item["id"], "group_id": item["group_id"], "behaviour": item["behaviour"],
                          "prompt": prompt(item["messages"]), "completion": validate_target(item, by_id[item["id"]])}
                         for item in requests]
    if {row["group_id"] for row in output["train"]} & {row["group_id"] for row in output["dev"]}:
        raise ValueError("eğitim ve geliştirme grupları çakışıyor")
    manifest = {"schema": SCHEMA, "request_manifest_sha256": sha256(request_dir / "manifest.json"),
                "teacher_target_files": {f"{split}_targets.jsonl": sha256(target_dir / f"{split}_targets.jsonl") for split in output},
                "splits": {split: {"examples": len(rows), "groups": len({r['group_id'] for r in rows})} for split, rows in output.items()},
                "answer_keys_included": False, "student_data_included": False, "runtime_enabled": False,
                "training_contract": {"base_model": "Qwen/Qwen3-4B", "max_length": 1536,
                                      "completion_only_loss": True, "epochs": 2}}
    return manifest, output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--requests", type=Path, required=True)
    parser.add_argument("--targets", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    manifest, rows = build(args.requests, args.targets)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for split, values in rows.items():
        path = args.output_dir / f"{split}.jsonl"
        path.write_text("".join(json.dumps(value, ensure_ascii=False) + "\n" for value in values), encoding="utf-8")
        manifest.setdefault("files", {})[path.name] = sha256(path)
    (args.output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
