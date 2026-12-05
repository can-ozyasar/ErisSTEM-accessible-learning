"""Create the 120-group, answer-key-free authoring queue for the history tutor.

The queue is intentionally not training data.  It gives a human author the
actual student-visible question and grounded source passage, then requires a
realistic learner situation and an approved teacher response.  This prevents
turning a source-question bank into generic synthetic coaching text.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


SCHEMA = "eristem-history-teacher-authoring-queue-v2"
SPLIT_SALT = "history-teacher-diverse-v2-2026-12-02"
DIALOGUE_SCENARIOS = (
    "kavrami_bilmeme",
    "benzer_olay_veya_kavrami_karistirma",
    "kismen_dogru_cikarim",
    "siklar_arasinda_kalma",
    "yanlis_gerekceyle_secim",
    "deneme_sonrasi_cozumu_toparlama",
)
SOURCE_CARD_PATTERN = re.compile(
    r"\bkaynak\b|\bkaynakta\b|\bkaynak metn|\bmetne göre\b|\bmetinde\b|"
    r"bilgi kutusu|verilen bilgi|\btabloda\b|\bharitada\b|\bgörselde\b|\bgrafikte\b|\bşemada\b",
    re.IGNORECASE,
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def planned_splits(question_ids: list[str]) -> dict[str, str]:
    """Freeze an approximately 70/15/15 group split by stable IDs."""
    ordered = sorted(question_ids, key=lambda value: hashlib.sha256(f"{SPLIT_SALT}:{value}".encode()).hexdigest())
    train_count = round(len(ordered) * .70)
    dev_count = round(len(ordered) * .15)
    return {
        **{value: "train" for value in ordered[:train_count]},
        **{value: "dev" for value in ordered[train_count:train_count + dev_count]},
        **{value: "closed_test" for value in ordered[train_count + dev_count:]},
    }


def source_card_policy(question: str, evidence: dict, material_embedded: bool) -> dict:
    """Make source-dependent question wording honest in student-visible data."""
    if SOURCE_CARD_PATTERN.search(question) and not material_embedded:
        return {
            "shown_with_question": True,
            "reason": "Soru kökü kaynakta veya bilgi kutusunda verilen bilgiyi istiyor.",
            "card": {"source_id": evidence["source_id"], "page": evidence["page"], "quote": evidence["quote"]},
        }
    return {
        "shown_with_question": False,
        "reason": "Kaynak metin soru kökünde zaten yer alıyor." if material_embedded else "Soru kökü kaynak metne doğrudan gönderme yapmıyor.",
        "card": None,
    }


def build(repo_root: Path, include_licensed: bool = False) -> tuple[dict, list[dict]]:
    source_dir = repo_root / "data/private/ayt-history-exam"
    candidates_path = source_dir / "original-question-candidate-pack-v3.json"
    readiness_path = source_dir / "content-readiness-v2.json"
    crop_review_path = source_dir / "human-review-v1/manifest.json"
    licensed_path = source_dir / "ogm-ai-reviewed-local-pilot-v2.json"
    eval_path = repo_root / "data/private/history-tutor-dialogue-eval-dev-v2/prompts.jsonl"
    candidates = load(candidates_path)["questions"]
    readiness = {row["id"]: row for row in load(readiness_path)["records"]}
    crop_reviews = {row["id"]: row for row in load(crop_review_path)["reviews"]}
    if len(candidates) != 120 or len({row["id"] for row in candidates}) != 120:
        raise ValueError("tam 120 bağımsız aday soru gerekli")
    records: list[tuple[dict, dict, dict, bool, str]] = []
    for question in candidates:
        ready, crop = readiness.get(question["id"]), crop_reviews.get(question["id"])
        if not ready or not crop:
            raise ValueError(f"{question['id']} için kaynak inceleme kaydı eksik")
        records.append((question, question["source_evidence"], {"readiness_tier": ready["readiness_tier"], "next_action": ready["next_action"], "human_crop_review_status": crop["status"], "crop": crop["crop"]}, False, "authoring"))
    if include_licensed:
        held_out = {json.loads(line)["question_id"] for line in eval_path.read_text(encoding="utf-8").splitlines() if line}
        for question in load(licensed_path)["questions"]:
            if question["id"] in held_out:
                continue
            evidence = question["evidence"][0]
            records.append((question, evidence, {"readiness_tier": "approved_source_pack", "next_action": "dialogue_authoring_after_history_review", "human_crop_review_status": "source_pack_approved", "crop": None}, True, "licensed"))
    split_by_id = planned_splits([row[0]["id"] for row in records])
    queue: list[dict] = []
    for question, evidence, validation, material_embedded, origin in records:
        question_id = question["id"]
        queue.append(
            {
                "id": f"authoring-v2:{question_id}",
                "question_group_id": question_id,
                "origin": origin,
                "planned_split": split_by_id[question_id],
                "student_visible": {
                    "question": question["question"],
                    "spoken_question": question["spoken_question"],
                    "choices": question["choices"],
                    "source_card": source_card_policy(question["question"], evidence, material_embedded),
                },
                "teacher_only_evidence": {
                    "source_id": evidence["source_id"],
                    "source_checksum": evidence["source_checksum"],
                    "page": evidence["page"],
                    "quote": evidence["quote"],
                },
                "source_validation": validation,
                "authoring": {
                    "required_dialogue_scenarios": list(DIALOGUE_SCENARIOS),
                    "learner_situation": None,
                    "conversation_history": [],
                    "exam_state": "finished",
                    "source_opened_by_student": None,
                    "answer_visible": None,
                    "response_mode": None,
                    "teacher_target": None,
                    "style_review": "not_started",
                    "history_expert_review": "not_started",
                },
                "required_checks": [
                    "Kaynak kırpımı, soru ve seçenekleri gerçekten destekliyor mu?",
                    "Öğrenci cümlesi bu soru ve şıklardan doğal olarak doğuyor mu?",
                    "Cevap görünürlüğü öğretmenin doğrudan açıklamasıyla tutarlı mı?",
                    "Yanıt öğrencinin son karışıklığına doğrudan karşılık veriyor ve tek açık sonraki adım sunuyor mu?",
                ],
            }
        )
    raw = json.dumps(queue, ensure_ascii=False)
    forbidden = ("correct_label", "answer_key", '"explanation"')
    if any(value in raw for value in forbidden):
        raise ValueError("cevap anahtarı ya da çözüm kuyruğa sızdı")
    counts = {name: sum(row["planned_split"] == name for row in queue) for name in ("train", "dev", "closed_test")}
    if sum(counts.values()) != len(queue) or min(counts.values()) == 0:
        raise ValueError("grup ayrımı geçersiz")
    explicit_without_student_material = [row["question_group_id"] for row in queue if SOURCE_CARD_PATTERN.search(row["student_visible"]["question"]) and not (row["student_visible"]["source_card"]["shown_with_question"] or row["origin"] == "licensed")]
    if explicit_without_student_material:
        raise ValueError(f"kaynağa gönderme yapan soruda öğrenci materyali eksik: {explicit_without_student_material}")
    manifest = {
        "schema": SCHEMA,
        "purpose": "Çeşitli soru biçimleri için insan yazımı tarih öğretmeni diyalog kuyruğu",
        "training_allowed": False,
        "runtime_enabled": False,
        "question_groups": len(queue),
        "planned_splits": counts,
        "required_dialogue_examples": len(queue) * len(DIALOGUE_SCENARIOS),
        "planned_dialogue_split_counts": {name: counts[name] * len(DIALOGUE_SCENARIOS) for name in counts},
        "source_card_shown_with_question": sum(row["student_visible"]["source_card"]["shown_with_question"] for row in queue),
        "answer_keys_included": False,
        "human_source_review_completed": False,
        "human_dialogue_review_completed": False,
        "inputs": {
            "candidate_pack_sha256": sha256(candidates_path),
            "readiness_report_sha256": sha256(readiness_path),
            "crop_review_manifest_sha256": sha256(crop_review_path),
            **({"licensed_pack_sha256": sha256(licensed_path), "closed_eval_excluded": True} if include_licensed else {}),
        },
    }
    return manifest, queue


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--include-licensed", action="store_true", help="Kapalı değerlendirme sorularını dışarıda bırakarak uzun ve öncüllü lisanslı soruları ekler")
    args = parser.parse_args()
    output_dir = args.output_dir or args.repo_root / ("data/private/history-tutor-authoring-v2" if args.include_licensed else "data/private/history-tutor-authoring-v1")
    manifest, queue = build(args.repo_root, include_licensed=args.include_licensed)
    output_dir.mkdir(parents=True, exist_ok=True)
    rows_path = output_dir / "review_queue.jsonl"
    rows_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in queue), encoding="utf-8")
    manifest["files"] = {"review_queue.jsonl": sha256(rows_path)}
    (output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output_dir / "README.md").write_text(
        f"# {len(queue)} soru gruplu tarih öğretmeni yazım kuyruğu\n\n"
        "Bu klasör eğitim verisi değildir. Her satır, kaynak doğrulaması ve doğal öğrenci-öğretmen "
        "diyaloğu yazılması gereken bir soru grubudur. Cevap anahtarı ve çözüm metni içermez.\n\n"
        "Ayrım baştan kilitlenmiştir. Kapalı test "
        "satırlarına öğretmen hedefi yazılmaz ve eğitim sürecinde erişilmez.\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
