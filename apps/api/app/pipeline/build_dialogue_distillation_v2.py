"""Prepare answer-key-free multi-turn requests for tutor distillation v2.

The prior student adapter saw isolated ``Öğrenci -> Koç`` turns.  This stage
creates diverse *requests* for a stronger teacher; it deliberately does not
invent training completions or mark any automatically-made text as reviewed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


SCHEMA = "eristem-history-tutor-dialogue-distillation-requests-v2"
BEHAVIOURS = (
    "concept_clarification", "confusion_repair", "choice_ambiguity",
    "wrong_direction", "partial_understanding", "gratitude",
)
FORBIDDEN = ("answer_label", "answer_key", "cevap anahtarı", "doğru şık")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parts(prompt: str) -> tuple[str, str]:
    """Extract only the question and approved evidence from old candidate rows."""
    question = evidence = ""
    for line in prompt.splitlines():
        if line.startswith("Soru: "):
            question = line.removeprefix("Soru: ").strip()
        elif line.startswith("MEB kanıtı: "):
            evidence = line.removeprefix("MEB kanıtı: ").strip()
    if not question or not evidence:
        raise ValueError("v2 isteği için soru ve MEB kanıtı gerekli")
    return question, evidence


def _turns(behaviour: str) -> list[dict[str, str]]:
    """Student-facing situations; none names an answer or an option label."""
    values = {
        "concept_clarification": [
            {"role": "user", "content": "Sorudaki temel ifadeyi anlamadım. Bana çok sade açıklar mısın?"},
        ],
        "confusion_repair": [
            {"role": "assistant", "content": "Bunu küçük bir parçadan başlayarak ele alalım."},
            {"role": "user", "content": "Yine de kafam karıştı; nereden bakacağımı bilmiyorum."},
        ],
        "choice_ambiguity": [
            {"role": "assistant", "content": "Soru kökündeki ana düşünceyi ayıralım."},
            {"role": "user", "content": "İki ifade arasında kaldım; hangisinin kökle daha uyumlu olduğunu anlayamıyorum."},
        ],
        "wrong_direction": [
            {"role": "user", "content": "Ben soruyu ters yönden yorumladım galiba. Düşüncemi nasıl kontrol edebilirim?"},
        ],
        "partial_understanding": [
            {"role": "assistant", "content": "Kaynakta geçen ana fikri kendi sözlerinle söylemeyi dene."},
            {"role": "user", "content": "Bir kısmını anladım ama bunu sorudaki ifadelerle bağlayamadım."},
        ],
        "gratitude": [
            {"role": "assistant", "content": "İpucunu adım adım düşünmen iyi gidiyor."},
            {"role": "user", "content": "Teşekkür ederim, şimdi biraz daha netleşti."},
        ],
    }
    return values[behaviour]


def _system(behaviour: str) -> str:
    return (
        "Sen görme engelli bir lise öğrencisiyle Türkçe konuşan, sıcak ve sabırlı AYT tarih koçusun. "
        "Yalnız verilen MEB kanıtına dayan. Doğru cevabı, seçenek harfini, cevap anahtarını veya kesin çözümü söyleme. "
        "Öğrencinin son cümlesindeki asıl karışıklığa doğrudan karşılık ver; kalıp övgü, ders kitabı dili ve art arda tanım sıralama kullanma. "
        "Konu için gereken kadarını açıkla, konu dışına taşma; ardından öğrencinin yapacağı tek, açık düşünme veya seçim adımı ver. "
        "Öğrenci teşekkür ederse doğal ve kısa karşılık ver; konuyu yeniden anlatıp cevap verme. "
        "Yanıt normalde iki ila dört kısa cümle olsun; anlam için gerekirse daha kısa kalabilir. Davranış durumu: " + behaviour
    )


def build(source_dir: Path) -> tuple[dict, dict[str, list[dict]]]:
    """Return train/dev teacher-request records from a registered v1-style input."""
    source_manifest = json.loads((source_dir / "manifest.json").read_text(encoding="utf-8"))
    rows_by_split: dict[str, list[dict]] = {}
    for split in ("train", "dev"):
        rows = [json.loads(line) for line in (source_dir / f"{split}.jsonl").read_text(encoding="utf-8").splitlines() if line]
        if not rows:
            raise ValueError(f"{split} boş")
        output: list[dict] = []
        for row in rows:
            if set(row) != {"group_id", "case", "error_type", "prompt", "completion"}:
                raise ValueError("yalnız eski, dar koç kayıtları kabul edilir")
            raw = json.dumps(row, ensure_ascii=False).casefold()
            if any(word in raw for word in FORBIDDEN):
                raise ValueError("cevap materyali içeren kaynak v2 isteğine giremez")
            question, evidence = _parts(row["prompt"])
            for behaviour in BEHAVIOURS:
                messages = [{"role": "system", "content": _system(behaviour)}, {
                    "role": "user", "content": f"Soru:\n{question}\n\nOnaylı MEB kanıtı:\n{evidence}",
                }, *_turns(behaviour)]
                output.append({"id": f"{row['group_id']}:{row['case']}:{behaviour}", "group_id": row["group_id"],
                               "source_case": row["case"], "behaviour": behaviour, "messages": messages})
        rows_by_split[split] = output
    manifest = {
        "schema": SCHEMA, "source_manifest_sha256": _sha256(source_dir / "manifest.json"),
        "source_schema": source_manifest.get("schema"), "behaviours": list(BEHAVIOURS),
        "splits": {name: {"requests": len(rows), "source_groups": len({r["group_id"] for r in rows})}
                   for name, rows in rows_by_split.items()},
        "answer_keys_included": False, "student_data_included": False,
        "teacher_targets_generated": False, "runtime_enabled": False,
    }
    return manifest, rows_by_split


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    manifest, rows = build(args.source_dir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for split, values in rows.items():
        path = args.output_dir / f"{split}_requests.jsonl"
        path.write_text("".join(json.dumps(value, ensure_ascii=False) + "\n" for value in values), encoding="utf-8")
        manifest.setdefault("files", {})[path.name] = _sha256(path)
    (args.output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
