"""Shared helpers and strict contract gates for the 120-question (720-turn) dataset."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from app.tutor_prompting import socra_gate_check

from ..build_history_teacher_calibration_v2 import (
    ANSWER_LETTER_LEAK_RE,
    BULLET_OR_LIST_RE,
    FORBIDDEN_OPENERS_RE,
    SOURCE_LEAK_RE,
    _sc,
)

SPLIT_SALT = "history-teacher-diverse-v2-2026-12-02"

VALID_SITUATIONS = (
    "kavrami_bilmeme",
    "kavram_karistirma",
    "kismen_dogru_cikarim",
    "siklar_arasinda_kalma",
    "yanlis_gerekce",
    "cozum_toparlama",
)

# Short generic single words that legitimately appear in pedagogical guidance must not trigger false-positive leak alerts.
STOPWORDS_TR = {
    "ve", "ile", "bir", "bu", "da", "de", "için", "gibi", "daha", "çok", "en",
    "olan", "olanı", "olması", "edilmesi", "yapılması", "alınması", "verilmesi",
    "kurulması", "kabulü", "ilanı", "sonucu", "nedeni", "etkisi", "yalnız",
}


def sc(
    situation: str,
    response_mode: str,
    history: list[dict[str, str]],
    learner_message: str,
    teacher_target: str,
) -> dict[str, Any]:
    if situation not in VALID_SITUATIONS:
        raise ValueError(f"Geçersiz senaryo durumu: {situation}")
    return _sc(situation, response_mode, history, learner_message, teacher_target)


def compute_splits(question_ids: list[str]) -> dict[str, str]:
    """Stable 84 / 18 / 18 group split matching the dataset contract."""
    ordered = sorted(
        question_ids,
        key=lambda val: hashlib.sha256(f"{SPLIT_SALT}:{val}".encode("utf-8")).hexdigest(),
    )
    n = len(ordered)
    train_n = round(n * 0.70)
    dev_n = round(n * 0.15)
    return {
        **{qid: "train" for qid in ordered[:train_n]},
        **{qid: "dev" for qid in ordered[train_n : train_n + dev_n]},
        **{qid: "closed_test" for qid in ordered[train_n + dev_n :]},
    }


def load_answer_lookup(repo_root: Path) -> dict[str, tuple[str, str]]:
    """Load (correct_label, correct_choice_text) strictly in-memory for anti-leak validation."""
    src_dir = repo_root / "data/private/ayt-history-exam"
    p1 = json.loads((src_dir / "ogm-ai-reviewed-local-pilot-v2.json").read_text(encoding="utf-8"))["questions"]
    p2 = json.loads((src_dir / "original-question-candidate-pack-v3.json").read_text(encoding="utf-8"))["questions"]
    out: dict[str, tuple[str, str]] = {}
    for q in p1 + p2:
        lbl = q.get("correct_label")
        choices = q.get("choices") or []
        if lbl and lbl in "ABCDE":
            idx = "ABCDE".index(lbl)
            if idx < len(choices):
                out[q["id"]] = (lbl, choices[idx])
    return out


def validate_batch_scenarios(
    scenarios: dict[str, list[dict[str, Any]]],
    qbank_by_id: dict[str, dict[str, Any]],
    answers: dict[str, tuple[str, str]],
) -> None:
    """Validate every scenario against language, anti-leak, and diversity gates."""
    seen_learner: set[str] = set()
    seen_teacher: set[str] = set()

    for qid, rows in scenarios.items():
        if qid not in qbank_by_id:
            raise ValueError(f"Bilinmeyen question_group_id: {qid}")
        if len(rows) != 6:
            raise ValueError(f"{qid} için tam 6 senaryo gerekli, bulunan: {len(rows)}")
        situations = {r["scenario_situation"] for r in rows}
        if situations != set(VALID_SITUATIONS):
            raise ValueError(f"{qid} eksik durumlar: {set(VALID_SITUATIONS) - situations}")

        q_row = qbank_by_id[qid]
        q_text = q_row["student_visible"]["question"]
        if SOURCE_LEAK_RE.search(q_text):
            raise ValueError(f"Soru kökünde kaynak sızıntısı: {qid}")
        if not q_row.get("teacher_only_evidence"):
            raise ValueError(f"Eksik kanıt: {qid}")

        corr_label, corr_text = answers[qid]
        corr_norm = corr_text.casefold().strip()
        modes = {r["response_mode"] for r in rows}
        if modes != {"guided_retry", "direct_explanation"}:
            raise ValueError(f"{qid} hem guided_retry hem direct_explanation içermeli: {modes}")

        for r in rows:
            sid = f"{qid}:{r['scenario_situation']}"
            mode = r["response_mode"]
            ans_vis = r["answer_visible"]
            if (mode == "guided_retry" and ans_vis) or (mode == "direct_explanation" and not ans_vis):
                raise ValueError(f"Görünürlük/mod uyumsuz: {sid}")
            if r["scenario_situation"] == "cozum_toparlama" and mode != "direct_explanation":
                raise ValueError(f"cozum_toparlama direct_explanation olmalı: {sid}")
            if r["scenario_situation"] != "cozum_toparlama" and mode != "guided_retry":
                raise ValueError(f"{sid} guided_retry olmalı")

            lm = r["learner_message"].strip()
            tt = r["teacher_target"].strip()
            if len(lm) < 12 or len(tt) < 30:
                raise ValueError(f"Çok kısa ileti: {sid}")
            if lm in seen_learner:
                raise ValueError(f"Yinelenen öğrenci cümlesi: {sid}")
            if tt in seen_teacher:
                raise ValueError(f"Yinelenen öğretmen yanıtı: {sid}")
            seen_learner.add(lm)
            seen_teacher.add(tt)

            history = r.get("history", [])
            for idx, turn in enumerate(history):
                expected_role = "user" if idx % 2 == 0 else "assistant"
                if turn.get("role") != expected_role or not turn.get("content", "").strip():
                    raise ValueError(f"Bozuk history sırası: {sid}")

            assistant_turns = [t["content"] for t in history if t["role"] == "assistant"] + [tt]
            for turn in assistant_turns:
                # The shared runtime gate distinguishes empty praise from a
                # contextual acknowledgement that explains the learner's idea.
                gate = socra_gate_check(turn, response_mode=mode, has_evidence=True)
                if "forbidden_canned_opener" in gate.reasons:
                    raise ValueError(f"Yasak kalıp açılış ({sid}): {turn[:60]}")
                if BULLET_OR_LIST_RE.search(turn):
                    raise ValueError(f"Madde/liste biçimi ({sid}): {turn[:60]}")
                if mode == "guided_retry":
                    if ANSWER_LETTER_LEAK_RE.search(turn):
                        raise ValueError(f"guided_retry şık harfi sızdırdı ({sid}): {turn}")
                    # Catch full correct choice verbatim when it is a multi-word sentence (>= 22 chars)
                    if len(corr_norm) >= 22 and corr_norm in turn.casefold():
                        raise ValueError(f"guided_retry doğru şık metnini sızdırdı ({sid}): {turn}")
                    # Catch explicit "doğru cevap/yanıt/şık <X>" style leakage
                    if re.search(rf"\b(?:doğru\s+(?:cevap|yanıt|şık)|cevap)\s+{corr_label}\b", turn, re.I):
                        raise ValueError(f"guided_retry doğru cevap harfini sızdırdı ({sid}): {turn}")
