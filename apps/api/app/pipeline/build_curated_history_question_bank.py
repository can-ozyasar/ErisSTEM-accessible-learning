"""Build a student-facing, natural-language question bank for tutor authoring.

Source-grounding work products are not automatically student questions.  This
builder keeps naturally phrased questions, excludes held-out evaluation items,
and uses a small, explicit set of source-grounded rewrites where needed to
reach a balanced minimum of 120 question groups.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


SCHEMA = "eristem-history-teacher-curated-question-bank-v1"
REFERENCE = re.compile(r"\bkaynak\b|\bkaynakta\b|\bkaynak metn|\bmetne göre\b|\bmetinde\b|bilgi kutusu|verilen bilgi|\btabloda\b|\bharitada\b|\bgörselde\b", re.I)
ROMAN = re.compile(r"\bI[.)].*\bII[.)]", re.S)

# These rewrites are deliberately explicit and small.  They have the original
# source evidence and options, but no "source says" wording in the question.
REWRITES = {
    "authoring-019": "Bapheus (Koyunhisar) Savaşı'nın Osman Bey üzerindeki temel etkisi aşağıdakilerden hangisidir?",
    "authoring-020": "Osman Bey'e atfedilen hükümlerden hangisi tımar verilen kişilerin hakkını korumaya yöneliktir?",
    "authoring-021": "Rumeli'nin kuzeyine kurulan tekkenin çevresinde zamanla hangi gelişme yaşanmıştır?",
    "authoring-041": "Emperyalizm kavramı aşağıdakilerden hangisini ifade eder?",
    "authoring-046": "Kazım Karabekir ile ilgili aşağıdakilerden hangisi doğrudur?",
    "authoring-047": "Kuvây-ı Milliye birliklerinin bazı olumsuz davranışları halk üzerinde hangi sonuca yol açmıştır?",
    "authoring-048": "Batı Anadolu'nun kurtarılmasından sonra İtilaf Devletlerinin ateşkes istemesinde aşağıdakilerden hangisi etkili olmuştur?",
    "authoring-050": "23 Nisan 1920'de BMM'nin açılmasıyla ilgili aşağıdakilerden hangisi söylenebilir?",
    "authoring-053": "Halet Çambel ile ilgili aşağıdakilerden hangisi doğrudur?",
    "authoring-055": "3 Mayıs 1920'de Sağlık Bakanlığının kurulmasının temel amacı aşağıdakilerden hangisidir?",
    "authoring-057": "BMM'de farklı grupların ortaya çıkmasının temel nedeni aşağıdakilerden hangisidir?",
    "authoring-060": "Milletler Cemiyetinin uluslararası sorunları çözme ve saldırgan devletleri engelleme başarısı nasıl değerlendirilir?",
    "authoring-063": "II. Dünya Savaşı sonrasında Türkiye'nin ABD eksenli Batı Bloku'na yönelmesinde aşağıdakilerden hangisi etkili olmuştur?",
    "authoring-074": "İspanyol gribiyle ilgili aşağıdakilerden hangisi doğrudur?",
    "authoring-077": "Eski Mısır hukukuyla ilgili aşağıdakilerden hangisi doğrudur?",
    "authoring-080": "Germen kavimlerinin yaşam biçimiyle ilgili aşağıdakilerden hangisi söylenebilir?",
}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def form(question: str) -> str:
    if ROMAN.search(question):
        return "oncullu"
    if len(question) >= 180:
        return "uzun_kok"
    if "neden" in question.casefold() or "sonuç" in question.casefold() or "etkisi" in question.casefold():
        return "neden_sonuc"
    return "bilgi_veya_kavram"


def build(root: Path) -> tuple[dict, list[dict]]:
    source = root / "data/private/ayt-history-exam"
    licensed_path = source / "ogm-ai-reviewed-local-pilot-v2.json"
    authoring_path = source / "original-question-candidate-pack-v3.json"
    eval_path = root / "data/private/history-tutor-dialogue-eval-dev-v2/prompts.jsonl"
    held_out = {json.loads(line)["question_id"] for line in eval_path.read_text(encoding="utf-8").splitlines() if line}
    rows: list[dict] = []
    # Real exam phrasing is the primary source.  Evaluation IDs are never reused.
    for question in load(licensed_path)["questions"]:
        if question["id"] in held_out or REFERENCE.search(question["question"]):
            continue
        evidence = question["evidence"]
        rows.append({"question": question["question"], "spoken_question": question["spoken_question"], "choices": question["choices"], "question_group_id": question["id"], "origin": "licensed_exam", "evidence": evidence})
    # Natural original questions are supplementary, never source-worded prompts.
    originals = {question["id"]: question for question in load(authoring_path)["questions"]}
    for question in originals.values():
        if not REFERENCE.search(question["question"]):
            rows.append({"question": question["question"], "spoken_question": question["spoken_question"], "choices": question["choices"], "question_group_id": question["id"], "origin": "original_natural", "evidence": [question["source_evidence"]]})
    for question_id, rewrite in REWRITES.items():
        question = originals[question_id]
        rows.append({"question": rewrite, "spoken_question": rewrite, "choices": question["choices"], "question_group_id": question_id, "origin": "human_rewrite_candidate", "evidence": [question["source_evidence"]]})
    if len(rows) != 120 or len({row["question_group_id"] for row in rows}) != 120:
        raise ValueError(f"120 tekil doğal soru gerekli, bulunan: {len(rows)}")
    output = []
    for row in rows:
        if REFERENCE.search(row["question"]):
            raise ValueError(f"öğrenci soru kökünde kaynak atfı kaldı: {row['question_group_id']}")
        output.append({
            "id": f"curated-v1:{row['question_group_id']}", "question_group_id": row["question_group_id"],
            "origin": row["origin"], "question_form": form(row["question"]),
            "student_visible": {"question": row["question"], "spoken_question": row["spoken_question"], "choices": row["choices"]},
            "teacher_only_evidence": row["evidence"],
            "dialogue_authoring": {"status": "not_started", "teacher_target": None},
        })
    serialised = json.dumps(output, ensure_ascii=False)
    if any(x in serialised for x in ("correct_label", "answer_key", '"explanation"')):
        raise ValueError("cevap anahtarı sızdı")
    manifest = {"schema": SCHEMA, "training_allowed": False, "question_groups": len(output),
                "question_form_distribution": {kind: sum(row["question_form"] == kind for row in output) for kind in ("uzun_kok", "oncullu", "neden_sonuc", "bilgi_veya_kavram")},
                "student_question_source_references": 0, "held_out_evaluation_excluded": True,
                "inputs": {"licensed_pack_sha256": sha256(licensed_path), "original_pack_sha256": sha256(authoring_path)}}
    return manifest, output


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4]); parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args(); output_dir = args.output_dir or args.repo_root / "data/private/history-tutor-curated-question-bank-v1"
    manifest, rows = build(args.repo_root); output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "questions.jsonl"; path.write_text("".join(json.dumps(x, ensure_ascii=False)+"\n" for x in rows), encoding="utf-8")
    manifest["files"] = {"questions.jsonl": sha256(path)}; (output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__": main()
