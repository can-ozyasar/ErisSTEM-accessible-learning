"""Build the audited, human-approved seed set for the history teacher.

This deliberately creates a *seed*, not a Kaggle training upload.  Each row
keeps the situation the student can see separate from the evidence available
to the teacher.  That distinction matters: a response may explain the answer
only after the exam is over and the answer is intentionally visible.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


SCHEMA = "eristem-history-teacher-gold-seed-v1"
ANSWER_LABEL = re.compile(
    r"(?:doğru\s*(?:cevap|şık)|cevap\s*(?:[a-e]|:)|şık\s*[a-e]|[a-e]\s*şıkkı)",
    re.IGNORECASE,
)

# These are the only pilot turns whose final wording was approved by the user.
# ``direct_explanation`` is legal solely in the finished-exam flow, where the
# dataset explicitly says the answer is visible.  The one guided row must not
# contain an answer label.
APPROVED_ROWS = (
    ("v3", "HTP3-001", "direct_explanation", True),
    ("v3", "HTP3-002", "direct_explanation", True),
    ("v5", "HTP5-003", "direct_explanation", True),
    ("v3", "HTP3-004", "direct_explanation", True),
    ("v3", "HTP3-005", "direct_explanation", True),
    ("v3", "HTP3-006", "direct_explanation", True),
    ("v3", "HTP3-007", "direct_explanation", True),
    ("v4", "HTP4-008", "guided_retry", False),
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def eval_question_ids(eval_dir: Path) -> set[str]:
    """Read IDs from a manifest and any JSONL rows without assuming one layout."""
    found: set[str] = set()
    for path in [eval_dir / "manifest.json", *sorted(eval_dir.glob("*.jsonl"))]:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        found.update(re.findall(r"licensed-[a-z0-9]+", text))
    return found


def build(repo_root: Path) -> tuple[dict, list[dict]]:
    private = repo_root / "data/private"
    pack_path = private / "ayt-history-exam/ogm-ai-reviewed-local-pilot-v2.json"
    pack = load_json(pack_path)
    questions = {question["id"]: question for question in pack["questions"]}
    held_out = eval_question_ids(private / "history-tutor-dialogue-eval-dev-v2")

    reviews: dict[str, tuple[dict, dict, Path]] = {}
    for version in {row[0] for row in APPROVED_ROWS}:
        review_dir = private / f"history-tutor-training-pilot-review-{version}"
        items_path = review_dir / "items.json"
        items = {item["id"]: item for item in load_json(items_path)["items"]}
        decisions = load_json(review_dir / "decisions.json")["items"]
        reviews[version] = (items, decisions, items_path)

    rows: list[dict] = []
    for version, item_id, response_mode, answer_visible in APPROVED_ROWS:
        items, decisions, items_path = reviews[version]
        item = items[item_id]
        decision = decisions[item_id]
        if decision["decision"] != "approved":
            raise ValueError(f"{item_id} için onaylı karar gerekli")
        if decision["items_sha256"] != sha256(items_path):
            raise ValueError(f"{item_id} kararından sonra inceleme maddeleri değişmiş")
        question_id = item["question_id"]
        if question_id in held_out:
            raise ValueError(f"{item_id} bağımsız değerlendirme sorusuyla çakışıyor")
        question = questions.get(question_id)
        if not question or question.get("status") != "approved" or not question.get("evidence"):
            raise ValueError(f"{item_id} için kaynakça onaylı soru bulunamadı")
        target = " ".join(decision["response"].split())
        if response_mode == "guided_retry" and (answer_visible or ANSWER_LABEL.search(target)):
            raise ValueError(f"{item_id} erken cevap kuralını ihlal ediyor")

        evidence = [
            {
                "source_id": item_evidence["source_id"],
                "source_kind": item_evidence["source_kind"],
                "page": item_evidence["page"],
                "quote": item_evidence["quote"],
                "role": item_evidence["role"],
            }
            for item_evidence in question["evidence"]
        ]
        # A learner sees a source card only after opening it.  Teacher evidence
        # remains separately auditable and is never passed as student dialogue.
        source_cards = evidence if item["source_opened_by_student"] else []
        rows.append(
            {
                "id": f"gold-seed-v1:{item_id}",
                "provenance": {
                    "pilot_review_version": version,
                    "pilot_item_id": item_id,
                    "reviewer": decision["reviewer"],
                    "reviewed_at_utc": decision["reviewed_at_utc"],
                    "review_decision": decision["decision"],
                },
                "study_context": {
                    "exam_state": item["exam_state"],
                    "source_opened_by_student": item["source_opened_by_student"],
                    "answer_visible": answer_visible,
                    "response_mode": response_mode,
                },
                "student_visible": {
                    "question_id": question_id,
                    "question": question["question"],
                    "choices": question["choices"],
                    "history": item["history"],
                    "original_attempt": item["original_attempt"],
                    "review_attempt": item["review_attempt"],
                    "learner_message": item["learner_message"],
                    "source_cards": source_cards,
                },
                "teacher_only_evidence": evidence,
                "teacher_target": target,
                "quality_review": {
                    "student_wording_reviewed": True,
                    "natural_turkish_reviewed": True,
                    "source_grounding_reviewed": True,
                    "independent_history_expert_reviewed": False,
                },
            }
        )

    serialised = json.dumps(rows, ensure_ascii=False)
    if "correct_label" in serialised or "answer_key" in serialised:
        raise ValueError("cevap anahtarı eğitim kaydına sızdı")
    manifest = {
        "schema": SCHEMA,
        "purpose": "İnsan onaylı tarih öğretmeni üslubu için denetlenebilir altın başlangıç kümesi",
        "training_allowed": False,
        "runtime_enabled": False,
        "licensed_private_data": True,
        "source_pack_sha256": sha256(pack_path),
        "records": len(rows),
        "question_groups": len({row["student_visible"]["question_id"] for row in rows}),
        "answer_keys_included": False,
        "held_out_evaluation_excluded": True,
        "release_blockers": [
            "En az 120 bağımsız soru grubu ve önceden kilitlenmiş train/dev/test ayrımı",
            "Her yeni hedef için kaynak, öğrenci görünürlüğü ve doğal dil insan incelemesi",
            "Alan uzmanı tarih doğrulaması ve bağımsız kapalı test sonucu",
        ],
    }
    return manifest, rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    output_dir = args.output_dir or args.repo_root / "data/private/history-tutor-gold-seed-v1"
    manifest, rows = build(args.repo_root)
    output_dir.mkdir(parents=True, exist_ok=True)
    rows_path = output_dir / "approved_examples.jsonl"
    rows_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    manifest["files"] = {"approved_examples.jsonl": sha256(rows_path)}
    (output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output_dir / "README.md").write_text(
        "# Tarih öğretmeni altın başlangıç kümesi\n\n"
        "Bu klasör, kullanıcı incelemesinden onay alan 8 öğretmen dönüşünü içerir. "
        "Eğitim yüklemesi değildir (`training_allowed: false`).\n\n"
        "- `approved_examples.jsonl`: öğrenciye görünen bağlam, öğretmenin kaynak kanıtı ve onaylı hedef yanıt.\n"
        "- `manifest.json`: kaynak paketi özeti, dosya özeti ve eğitimi engelleyen eksikler.\n\n"
        "Her satırda `answer_visible` ile `response_mode` birlikte okunur. `guided_retry` satırında "
        "cevap görünmez; `direct_explanation` satırı ise yalnız deneme bittikten sonra öğrenci çözümü "
        "açtığında kullanılabilir. Cevap anahtarı hiçbir satıra eklenmemiştir.\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
