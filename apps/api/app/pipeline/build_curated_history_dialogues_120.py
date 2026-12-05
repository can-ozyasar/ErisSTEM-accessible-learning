"""Build and validate the 120-question (720-turn) curated Turkish history tutor dialogue dataset."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from .build_history_teacher_calibration_v2 import build_items as build_calib_v2_items
from .build_history_teacher_calibration_v2 import validate_items as validate_v2_items
from .calibration_120 import (
    VALID_SITUATIONS,
    compute_splits,
    load_answer_lookup,
    validate_batch_scenarios,
)
from .calibration_120.batch_01 import BATCH_01
from .calibration_120.batch_02 import BATCH_02
from .calibration_120.batch_03 import BATCH_03
from .calibration_120.batch_04 import BATCH_04
from .calibration_120.batch_05 import BATCH_05
from .calibration_120.batch_06 import BATCH_06
from .calibration_120.batch_07 import BATCH_07
from .calibration_120.batch_08 import BATCH_08
from .calibration_120.batch_09 import BATCH_09

SCHEMA = "eristem-history-teacher-curated-dialogues-120-v1"
QBANK_REL = Path("data/private/history-tutor-curated-question-bank-v1/questions.jsonl")
DEFAULT_OUT_REL = Path("data/private/history-tutor-curated-dialogues-v1")


def _student_idea(
    message: str,
    limit: int = 15,
    forbidden_echoes: tuple[str, ...] = (),
) -> str:
    """Keep the learner's own latest idea visible in the teacher's reply."""
    compact = re.sub(r"\s+", " ", message).strip().strip(".?!")
    compact = re.sub(r"^(?:yani|demek ki|o zaman|galiba|bence|sanırım)\s+", "", compact, flags=re.I)
    # The bridge may echo an idea, never a multiple-choice position.  A guided
    # turn must remain useful even though the answer is not visible yet.
    compact = re.sub(
        r"\b[A-Ea-e]\s*(?:şıkk\w*|seçene\w*)\b",
        "bir seçeneği",
        compact,
        flags=re.I,
    )
    compact = re.sub(r"\b(?:ilk|son|üstteki|alttaki)\s+(?:şıkk?\w*|seçene\w*)", "bir seçeneği", compact, flags=re.I)
    for phrase in forbidden_echoes:
        if phrase.strip():
            compact = re.sub(re.escape(phrase), "bu gelişme", compact, flags=re.I)
    words = compact.split()
    if len(words) > limit:
        return " ".join(words[:limit]) + "…"
    return compact


def _bridge_teacher_reply(row: dict[str, Any], forbidden_echoes: tuple[str, ...] = ()) -> str:
    """Give each reply a varied, explicit response to the learner's latest idea.

    The historical explanation written by the subject author remains intact.  This
    adds only the conversational hand-off that makes clear whether the learner
    has made a useful connection, is uncertain, or has mixed two ideas up.
    """
    idea = _student_idea(str(row["learner_message"]), forbidden_echoes=forbidden_echoes)
    situation = str(row["scenario_situation"])
    key = f"{row['question_group_id']}:{situation}".encode("utf-8")
    variant = int(hashlib.sha256(key).hexdigest(), 16) % 6

    templates: dict[str, tuple[str, ...]] = {
        "kavrami_bilmeme": (
            "“{idea}” diye sorman yerinde; önce bu kavramın soruda neyi gösterdiğini ayıralım. ",
            "Burada takıldığın “{idea}” noktası sorunun anahtarı; kavramı somutlaştırarak başlayalım. ",
            "“{idea}” sorusunu açmak iyi olur, çünkü seçenekleri ayıran ayrıntı tam burada. ",
            "Bu konuyu netleştirmek istemen anlaşılır; “{idea}” ifadesini sorudaki bağlamıyla düşünelim. ",
            "“{idea}” derken kavramın hangi yönünü sorduğunu gördüm; önce o yönü açıklığa kavuşturalım. ",
            "Sorundaki “{idea}” ayrıntısı önemli; bunun olayla nasıl bağlandığına bakalım. ",
        ),
        "kavram_karistirma": (
            "“{idea}” diye düşünmen anlaşılır; burada birbirine yakın iki durumu ayırmak gerekiyor. ",
            "Karışıklığın “{idea}” kısmında oluşmuş; ölçütü netleştirince ayrım görünür hâle gelecek. ",
            "“{idea}” bağlantısında bir parça doğru, fakat sorunun istediği ayrım başka yerde kuruluyor. ",
            "Bu yorumu yapman doğal; “{idea}” ile ilgili iki kavramı yan yana koyup farkını görelim. ",
            "“{idea}” derken aynı döneme ait olmayan iki bilgiyi birleştirmiş olabilirsin; önce onları ayıralım. ",
            "Buradaki tereddüt, “{idea}” noktasından geliyor; kavramların görevini karşılaştırınca netleşecek. ",
        ),
        "kismen_dogru_cikarim": (
            "Evet, “{idea}” derken sorudaki önemli bağlantıyı yakaladın. ",
            "“{idea}” vurgun doğru yönde; şimdi bu bağlantının hangi seçeneği desteklediğine bakalım. ",
            "Söylediğin “{idea}” ayrıntısı işimize yarıyor; eksik kalan halkayı onun üzerinden tamamlayalım. ",
            "Evet, bu yorum sorunun merkezine dokunuyor: “{idea}”. ",
            "“{idea}” diye kurduğun ilişki doğru bir başlangıç; şimdi onu tarihsel ölçütle sağlamlaştıralım. ",
            "Bu çıkarımında “{idea}” kısmını doğru görmüşsün; geriye yalnız bir ayrımı netleştirmek kalıyor. ",
        ),
        "siklar_arasinda_kalma": (
            "“{idea}” derken yaşadığın tereddüt anlaşılır; iki seçeneği ayıran ölçütü birlikte netleştirelim. ",
            "İki seçenek arasında kalmana yol açan “{idea}” ayrıntısı önemli; burada kronolojiye ve muhataba bakalım. ",
            "“{idea}” düşüncesi iki şıkkı birbirine yaklaştırıyor; sorudaki küçük fark onları ayıracak. ",
            "Bu ikilemde “{idea}” noktasını öne çıkarman yerinde; şimdi hangisinin sorunun koşuluna uyduğunu tartalım. ",
            "“{idea}” üzerinden düşündüğünde seçenekler yakın görünebilir; ayırıcı tarihsel ölçütü bulalım. ",
            "Tereddüdün “{idea}” kısmında toplanıyor; önce bu ayrıntının olay sırasındaki yerini koyalım. ",
        ),
        "yanlis_gerekce": (
            "“{idea}” yorumunda anlaşılır bir bağlantı var; yine de sorudaki ölçüt bunu desteklemiyor. ",
            "Bu düşünce ilk bakışta makul gelebilir, fakat “{idea}” ayrıntısını sorunun istediği sonuçla karıştırmışsın. ",
            "“{idea}” dediğinde hangi noktadan hareket ettiğini anlıyorum; şimdi o noktanın tarihsel karşılığını düzeltelim. ",
            "Buradaki hata “{idea}” bağlantısında; bunu yargılamadan iki farklı sonucu ayırarak toparlayalım. ",
            "“{idea}” gerekçesi soruyla ilgili, ancak doğru ölçütü vermiyor; ayrımı birlikte kuralım. ",
            "Bu yorumun dayandığı “{idea}” ayrıntısını koruyalım, fakat onun doğurduğu sonucu yeniden değerlendirelim. ",
        ),
        "cozum_toparlama": (
            "Evet, çözümden sonra “{idea}” bağlantısını kurman konuyu daha anlamlı hâle getiriyor. ",
            "“{idea}” diye eklemen doğru; şimdi bunu sorunun tarihsel sonucuyla birleştirelim. ",
            "Çözümü yorumlarken söylediğin “{idea}” ayrıntısı yerinde. ",
            "Evet, “{idea}” noktası doğru sonucun nedenini görünür kılıyor. ",
            "“{idea}” üzerinden çözümü düşünmen iyi bir yol; tarihsel bağı açıkça kuralım. ",
            "Söylediğin “{idea}” bilgisi çözümle bağlantılı; asıl sonucu bunun üzerinden toparlayalım. ",
        ),
    }
    prefix = templates[situation][variant].format(idea=idea)
    return prefix + str(row["teacher_target"]).lstrip()


def _load_qbank(repo_root: Path) -> list[dict[str, Any]]:
    qpath = repo_root / QBANK_REL
    return [json.loads(line) for line in qpath.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_dataset(repo_root: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Assemble and contract-validate all 120 question groups (720 multi-turn items)."""
    qbank_rows = _load_qbank(repo_root)
    qbank_by_id = {row["question_group_id"]: row for row in qbank_rows}
    if len(qbank_rows) != 120 or len(qbank_by_id) != 120:
        raise ValueError(f"120 benzersiz soru grubu bekleniyordu, bulunan: {len(qbank_by_id)}")

    calib_items = build_calib_v2_items(repo_root)
    calib_by_qid: dict[str, list[dict[str, Any]]] = {}
    for row in calib_items:
        calib_by_qid.setdefault(row["question_group_id"], []).append(row)

    remaining_batches: dict[str, list[dict[str, Any]]] = {}
    for batch in (
        BATCH_01,
        BATCH_02,
        BATCH_03,
        BATCH_04,
        BATCH_05,
        BATCH_06,
        BATCH_07,
        BATCH_08,
        BATCH_09,
    ):
        overlap = set(batch) & set(remaining_batches)
        if overlap:
            raise ValueError(f"Yinelenen grup id: {sorted(overlap)}")
        remaining_batches.update(batch)

    answers = load_answer_lookup(repo_root)
    validate_batch_scenarios(remaining_batches, qbank_by_id, answers)

    all_covered = set(calib_by_qid) | set(remaining_batches)
    if set(calib_by_qid) & set(remaining_batches):
        raise ValueError("İlk 12 kalibrasyon grubuyla kalan 108 grup çakışmamalı")
    if all_covered != set(qbank_by_id):
        missing = sorted(set(qbank_by_id) - all_covered)
        extra = sorted(all_covered - set(qbank_by_id))
        raise ValueError(f"Kapsama uyuşmazlığı: missing={missing}, extra={extra}")

    splits = compute_splits([row["question_group_id"] for row in qbank_rows])
    items: list[dict[str, Any]] = []

    for q_row in qbank_rows:
        qid = q_row["question_group_id"]
        split = splits[qid]
        if qid in calib_by_qid:
            for base_item in calib_by_qid[qid]:
                items.append(
                    {
                        "id": f"curated-120-v1:{qid}:{base_item['scenario_situation']}",
                        "question_group_id": qid,
                        "question_origin": q_row.get("question_origin", q_row.get("origin", "licensed_exam")),
                        "question_form": q_row["question_form"],
                        "split": split,
                        "scenario_situation": base_item["scenario_situation"],
                        "exam_state": "finished",
                        "answer_visible": base_item["answer_visible"],
                        "source_opened_by_student": base_item["source_opened_by_student"],
                        "response_mode": base_item["response_mode"],
                        "student_visible": q_row["student_visible"],
                        "teacher_only_evidence": base_item["teacher_only_evidence"],
                        "history": base_item["history"],
                        "learner_message": base_item["learner_message"],
                        "teacher_target": base_item["teacher_target"],
                        "review_status": "review_required",
                        "revision_basis": "Dil ve veri seti sözleşmelerine göre 120 soru x 6 çok turlu senaryo.",
                    }
                )
        else:
            for sc in remaining_batches[qid]:
                items.append(
                    {
                        "id": f"curated-120-v1:{qid}:{sc['scenario_situation']}",
                        "question_group_id": qid,
                        "question_origin": q_row.get("question_origin", q_row.get("origin", "original_natural")),
                        "question_form": q_row["question_form"],
                        "split": split,
                        "scenario_situation": sc["scenario_situation"],
                        "exam_state": "finished",
                        "answer_visible": sc["answer_visible"],
                        "source_opened_by_student": sc["source_opened_by_student"],
                        "response_mode": sc["response_mode"],
                        "student_visible": q_row["student_visible"],
                        "teacher_only_evidence": q_row["teacher_only_evidence"],
                        "history": sc["history"],
                        "learner_message": sc["learner_message"],
                        "teacher_target": sc["teacher_target"],
                        "review_status": "review_required",
                        "revision_basis": "Dil ve veri seti sözleşmelerine göre 120 soru x 6 çok turlu senaryo.",
                    }
                )

    # The authored historical explanation remains unchanged; add the final
    # conversational bridge only after all source scenarios are assembled.
    for item in items:
        # In a guided turn, the learner may have repeated the literal correct
        # choice while thinking aloud.  Keep their reasoning visible but never
        # echo that answer phrase back before the solution is open.
        answer_text = answers[item["question_group_id"]][1]
        hidden = (answer_text,) if item["response_mode"] == "guided_retry" else ()
        item["teacher_target"] = _bridge_teacher_reply(item, forbidden_echoes=hidden)

    validate_dataset(items, qbank_by_id, answers)

    split_group_counts = Counter(splits.values())
    split_record_counts = Counter(x["split"] for x in items)
    manifest = {
        "schema": SCHEMA,
        "training_allowed": False,
        "review_required": True,
        "question_groups": len(qbank_rows),
        "records": len(items),
        "guided_retry_count": sum(1 for x in items if x["response_mode"] == "guided_retry"),
        "direct_explanation_count": sum(1 for x in items if x["response_mode"] == "direct_explanation"),
        "split_group_counts": dict(split_group_counts),
        "split_record_counts": dict(split_record_counts),
        "origin_group_counts": dict(Counter(row.get("question_origin", row.get("origin")) for row in qbank_rows)),
        "form_group_counts": dict(Counter(row["question_form"] for row in qbank_rows)),
        "source_question_bank": str(QBANK_REL),
    }
    return items, manifest


def validate_dataset(
    items: list[dict[str, Any]],
    qbank_by_id: dict[str, dict[str, Any]],
    answers: dict[str, tuple[str, str]],
) -> None:
    """Enforce dataset-wide uniqueness, leak prevention, 6-situation completeness, and split isolation."""
    if len(items) != 720:
        raise ValueError(f"720 kayıt bekleniyordu, bulunan: {len(items)}")

    # Reuse the base calibration-v2 validator across all 720 items (anti-leak, uniqueness, openers, lists).
    validate_v2_items(items)

    by_qid: dict[str, list[dict[str, Any]]] = {}
    group_splits: dict[str, set[str]] = {}
    for row in items:
        qid = row["question_group_id"]
        by_qid.setdefault(qid, []).append(row)
        group_splits.setdefault(qid, set()).add(row["split"])

    if len(by_qid) != 120:
        raise ValueError(f"120 benzersiz grup bekleniyordu, bulunan: {len(by_qid)}")

    for qid, group in by_qid.items():
        if len(group_splits[qid]) != 1:
            raise ValueError(f"{qid} birden fazla split içine dağılmış: {group_splits[qid]}")
        sits = {r["scenario_situation"] for r in group}
        if sits != set(VALID_SITUATIONS):
            raise ValueError(f"{qid} eksik senaryolar: {set(VALID_SITUATIONS) - sits}")

    # Run per-batch structural anti-leak validation over the 108 authored groups in the unified list too.
    rem_dict = {qid: grp for qid, grp in by_qid.items() if grp[0]["id"].startswith("curated-120-v1:") and qid in answers}
    # Validate all 120 groups against answer_lookup for letter/option verbatim leakage in guided_retry turns.
    validate_batch_scenarios(rem_dict, qbank_by_id, answers)


def write_dataset(repo_root: Path, output_dir: Path | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_dir = output_dir or (repo_root / DEFAULT_OUT_REL)
    items, manifest = build_dataset(repo_root)
    out_dir.mkdir(parents=True, exist_ok=True)

    def _dump_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

    _dump_jsonl(out_dir / "items.jsonl", items)
    for split_name in ("train", "dev", "closed_test"):
        _dump_jsonl(out_dir / f"{split_name}.jsonl", [r for r in items if r["split"] == split_name])
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return items, manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    items, manifest = write_dataset(args.repo_root, args.output_dir)
    print(json.dumps({"written": len(items), **manifest}, ensure_ascii=False))


if __name__ == "__main__":
    main()
