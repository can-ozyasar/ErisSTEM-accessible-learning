import json
from pathlib import Path

import pytest

from app.pipeline import assemble_dialogue_distillation_v2 as assembly
from app.pipeline import build_dialogue_distillation_v2 as requests


def old_row(group_id: str) -> dict:
    return {"group_id": group_id, "case": "soruyu_anlama", "error_type": "genel",
            "prompt": "Soru: Bir tarih sorusu.\nÖğrenci: Anlamadım.\nMEB kanıtı: Onaylı kısa kanıt.",
            "completion": "Kanıttaki ana düşünceyi bulabilir misin?"}


def write_source(root: Path) -> None:
    (root / "manifest.json").write_text(json.dumps({"schema": "source"}), encoding="utf-8")
    (root / "train.jsonl").write_text(json.dumps(old_row("train-1"), ensure_ascii=False) + "\n", encoding="utf-8")
    (root / "dev.jsonl").write_text(json.dumps(old_row("dev-1"), ensure_ascii=False) + "\n", encoding="utf-8")


def test_v2_request_builder_keeps_history_and_excludes_completion(tmp_path):
    source = tmp_path / "source"; source.mkdir(); write_source(source)
    manifest, rows = requests.build(source)
    assert manifest["splits"]["train"]["requests"] == len(requests.BEHAVIOURS)
    assert all("completion" not in row for row in rows["train"])
    gratitude = next(row for row in rows["train"] if row["behaviour"] == "gratitude")
    assert len(gratitude["messages"]) >= 4
    assert gratitude["messages"][-1]["content"].startswith("Teşekkür")


def test_v2_assembly_rejects_answer_leak_and_keeps_group_split(tmp_path):
    source = tmp_path / "source"; source.mkdir(); write_source(source)
    request_dir = tmp_path / "requests"; request_dir.mkdir()
    manifest, rows = requests.build(source)
    (request_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    for split, values in rows.items():
        (request_dir / f"{split}_requests.jsonl").write_text("".join(json.dumps(v, ensure_ascii=False) + "\n" for v in values), encoding="utf-8")
    targets = tmp_path / "targets"; targets.mkdir()
    for split, values in rows.items():
        payload = [{"id": row["id"], "completion": "Rica ederim, düşünceni adım adım kurman çok iyi." if row["behaviour"] == "gratitude" else "Kanıttaki ana düşünceyi kendi sözlerinle söylemeyi dener misin?"} for row in values]
        (targets / f"{split}_targets.jsonl").write_text("".join(json.dumps(v, ensure_ascii=False) + "\n" for v in payload), encoding="utf-8")
    manifest, assembled = assembly.build(request_dir, targets)
    assert manifest["splits"]["train"]["examples"] == len(requests.BEHAVIOURS)
    assert all(row["prompt"].endswith("Koç:\n") for row in assembled["dev"])
    broken = [json.loads(line) for line in (targets / "train_targets.jsonl").read_text(encoding="utf-8").splitlines()]
    broken[0]["completion"] = "Doğru cevap A şıkkı."
    (targets / "train_targets.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in broken), encoding="utf-8")
    with pytest.raises(ValueError, match="cevap sızıntısı"):
        assembly.build(request_dir, targets)
