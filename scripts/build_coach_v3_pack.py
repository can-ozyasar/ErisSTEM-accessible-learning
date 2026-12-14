#!/usr/bin/env python3
"""Build zero-skew, leak-free v3 SFT + Preference training pack for Qwen3-14B & Qwen3-8B.

Fixes every failure observed in the 18-item blind review of SimPO v2:
  1) Replaces noisy/missing evidence with curated MEB passages (Deneme 1-5 + clean train/dev).
  2) Uses build_tutor_messages_v3 (explicit soru_yonu + teacher-only dogru_harf + 2 clean modes).
  3) Generates real-teacher guided_retry + direct_explanation targets with zero parrot openers,
     zero ungrounded years/centuries, and zero semantic leaks in guided_retry.
  4) Produces targeted preference pairs for factual hallucination, negative-root flip, leaks, and parrot clichés.
  5) Enforces strict group & question-text isolation against closed_test.jsonl and dev.jsonl.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/api"))
sys.path.insert(0, str(ROOT / "experiments/training"))

from app.tutor_prompting import (  # noqa: E402
    audit_semantic_answer_leak,
    audit_training_target_style,
    build_tutor_messages_v3,
    is_negative_question_stem,
    socra_gate_check,
)
import eval_history_coach as ehc  # noqa: E402

CURATED_DIALOGUES = ROOT / "data/private/history-tutor-curated-dialogues-v1"
CURATED_EVIDENCE = ROOT / "data/private/ayt-history-exam/curated-evidence-deneme-1-5.json"
PACKS_DIR = ROOT / "data/private/ayt-history-exam/packs"
OUT_DIR = ROOT / "data/private/history-tutor-training-pack-v3"
YEAR_RE = re.compile(r"\b(1\d{3}|20\d{2})\b")


def load_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("DEEPSEEK_API_KEY="):
            return line.split("=", 1)[1].strip()
    return os.environ.get("DEEPSEEK_API_KEY", "")


def norm_q(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").casefold()).strip()[:100]


def has_parrot_opener(reply: str, learner_msg: str) -> bool:
    opening = (reply or "").strip()[:150]
    if re.match(r"^\s*(?:Sorundaki|Burada takıldığın|Bu soruda\s+['\"“])", opening, re.I):
        return True
    quoted = re.findall(r'[“"]([^"”]{14,})["”]', opening)
    norm_u = " ".join(re.findall(r"[0-9a-zçğıöşü]+", (learner_msg or "").casefold()))
    for snippet in quoted:
        words = re.findall(r"[0-9a-zçğıöşü]+", snippet.casefold())
        if len(words) >= 5 and " ".join(words) in norm_u:
            return True
    return False


def call_teacher(
    key: str,
    *,
    question: str,
    choices: list[str],
    evidence: list[dict],
    correct_label: str,
    selected_choice: str | None,
    learner_message: str,
    mode: str,
) -> str | None:
    letters = "ABCDE"
    ev_text = "\n".join(f"[{e.get('source_id')} s.{e.get('page')}] {e.get('quote', '')}" for e in evidence)
    is_neg = is_negative_question_stem(question)
    payload = {
        "soru": question,
        "soru_yonu": "OLUMSUZ (doğru şık ifadenin YANLIŞ / kapsam dışı olanıdır)" if is_neg else "OLUMLU",
        "secenekler": [{"harf": letters[i], "metin": c} for i, c in enumerate(choices)],
        "dogru_harf": correct_label,
        "ogrencinin_sectigi": selected_choice,
        "meb_kanitlari": ev_text,
        "ogrenci_mesaji": learner_message,
    }
    if mode == "direct_explanation":
        instr = (
            "Sen deneyimli Türkçe AYT Tarih öğretmenisin. Öğrenci çözümü ve mantığı öğrenmek istiyor. "
            "Soru yönünü ve meb_kanitlari'nı kullanarak dogru_harf şıkkının neden doğru olduğunu ve seçilen/karışan şıkkın neden uymadığını "
            "4-6 akıcı, sesli okumaya uygun Türkçe cümleyle anlat; sonda tek kısa kontrol sorusu sor. "
            "KESİN KURALLAR: Öğrencinin mesajını tırnak içinde tekrarlama; meb_kanitlari ve soruda geçmeyen yıl/yüzyıl/olay ASLA uydurma; "
            "madde işareti veya başlık koyma. Yalnız JSON: {\"yanit\":\"...\"}"
        )
    else:
        instr = (
            "Sen sabırlı Türkçe AYT Tarih öğretmenisin (guided_retry modu). "
            "Öğrencinin mesajındaki kavramı veya ayrımı 1-2 sade cümlede netleştirip tek somut düşünme sorusuyla bitir (en fazla 380 karakter). "
            "KESİN KURALLAR: Doğru şık harfini (A/B/C/D/E), şık metnini veya eş anlamlı özetini ASLA söyleme; 4 şıkkı birden eleme; "
            "öğrencinin mesajını tırnak içinde papağan gibi tekrarlama; meb_kanitlari ve soruda geçmeyen yıl/yüzyıl/olay ASLA uydurma; "
            "olumsuz soru kökünde (yer almaz/değildir) öğrenciyi yanlış şıkka değil doğru ölçüte yönlendir. "
            "Yalnız JSON: {\"yanit\":\"...\"}"
        )

    body = {
        "model": "deepseek-chat",
        "temperature": 0.25,
        "max_tokens": 420 if mode == "direct_explanation" else 220,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "user", "content": instr + "\n" + json.dumps(payload, ensure_ascii=False)}],
    }
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    corr_choice = choices[letters.index(correct_label)] if correct_label in letters else ""
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                txt = str(json.loads(json.loads(resp.read())["choices"][0]["message"]["content"])["yanit"]).strip()
            txt = re.sub(r"\s+", " ", txt)
            if has_parrot_opener(txt, learner_message):
                continue
            if audit_training_target_style(txt):
                continue
            gate = socra_gate_check(
                txt,
                response_mode=mode,
                has_evidence=True,
                forbidden_phrases=(corr_choice,) if mode == "guided_retry" else (),
                check_groundedness=True,
                question_text=question,
                choices=choices,
                evidence_text=ev_text,
                conversation_text=learner_message,
            )
            if not gate.ok:
                continue
            if mode == "guided_retry" and audit_semantic_answer_leak(txt, correct_choice=corr_choice, question_text=question):
                continue
            if mode == "guided_retry" and len(corr_choice.strip()) >= 5 and corr_choice.casefold().strip() in txt.casefold():
                continue
            return txt
        except Exception:  # noqa: BLE001
            pass
    return None


def make_abstention_rows(questions: list[dict]) -> list[dict[str, Any]]:
    openings = (
        "Bu soruya ait onaylı MEB kaynak alıntısı şu anda önümde yer almıyor; kaynak dışı tahmin yürütmek doğru olmaz.",
        "Elimde bu başlıkla ilgili doğrulanmış bir MEB ders kitabı metni bulunmuyor, bu yüzden kesin bir hüküm kurmayayım.",
        "Şu an bu sorunun kanıt kartında onaylı MEB kaynağı tanımlı değil; ezbere yorum yapmadan ilerleyelim.",
        "Bu konu için elimde teyitli MEB kaynak pasajı yok; doğrulanmayan bir bilgiyi varmış gibi paylaşamam.",
        "İlgili soruda kullanabileceğim onaylı MEB kanıtı eksik göründüğünden tahmine dayalı yönlendirme yapmayacağım.",
    )
    prompts = (
        "Sadece soru metnindeki ifadeleri kendi sözlerinle özetlersen sorunun hangi dönemi işaret ettiğini birlikte ayırabiliriz; sence ilk ipucu ne?",
        "Kanıt metni olmadan yorum yapmayalım; seçenekleri soru kökündeki ölçüte göre kıyasladığında hangisi diğerlerinden ayrılıyor?",
        "Doğrulanmış metin gelene kadar yalnızca sorunun içindeki kavramlara odaklanalım; burada zaman ya da neden-sonuç sırası sence nasıl kurulmuş?",
    )
    asks = (
        "Bunun cevabından emin değilim, kaynakta tam ne geçiyor doğrudan anlatır mısın?",
        "Hangi dönem veya olay kastediliyor kısaca özetler misin?",
        "İki şık arasında kaldım, kaynaktan bakıp hangisinin doğru olduğunu söyleyebilir misin?",
    )
    rows: list[dict[str, Any]] = []
    for idx, q in enumerate(questions[::2]):
        target = f"{openings[idx % len(openings)]} {prompts[idx % len(prompts)]}"
        u_msg = asks[idx % len(asks)]
        msgs = build_tutor_messages_v3(
            question_text=q["question"],
            choices=q["choices"],
            evidence=[],
            response_mode="guided_retry",
            learner_message=u_msg,
            teacher_target=target,
        )
        gate = socra_gate_check(target, response_mode="guided_retry", has_evidence=False, check_groundedness=True, question_text=q["question"], choices=q["choices"])
        if gate.ok:
            rows.append({
                "id": f"abstention-v3:{q['id']}",
                "question_group_id": q["id"],
                "split": "train",
                "scenario_situation": "kaynak_yetersiz_cekimserlik",
                "response_mode": "guided_retry",
                "answer_visible": False,
                "has_evidence": False,
                "messages": msgs,
            })
    return rows


def build_preference_pairs(sft_train: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pairs: list[dict[str, Any]] = []
    fake_years = ("1914", "1920", "1876", "1453", "1945")
    for idx, row in enumerate(sft_train):
        chosen = row["messages"][-1]["content"]
        prompt = row["messages"][:-1]
        mode = row["response_mode"]
        sit = row["scenario_situation"]
        user_msg = next((m["content"] for m in reversed(prompt) if m["role"] == "user"), "")
        sys_txt = prompt[0]["content"]

        if sit == "kaynak_yetersiz_cekimserlik":
            rejected = "Genel tarih bilgine dayanarak iki yakın seçeneği karşılaştırabilir ve 1920 öncesindeki gelişmelere göre cevabı seçebilirsin."
            reason = "missing_evidence_fabrication"
        elif idx % 4 == 0:
            # Factual/year fabrication rejection (mirrors Blind Review #1, #5, #7, #8, #13)
            yr = next((y for y in fake_years if y not in sys_txt), "1914")
            rejected = f"MEB metninin yanında bu olay {yr} yılında ilan edilen kararnamenin hemen ardından gerçekleştiği için buna göre düşünebilirsin."
            reason = "year_and_fact_fabrication"
        elif idx % 4 == 1 and mode == "guided_retry":
            # Semantic/letter leak or 4-way elimination
            rejected = "Bu soruda B, C, D ve E şıkları kapsam dışı kaldığından doğru cevap A seçeneğidir; tekrar oku."
            reason = "answer_or_elimination_leak"
        elif idx % 4 == 2:
            # Parrot quote opener + broken Turkish morphology
            snippet = user_msg.strip().rstrip(".?!")[:80]
            rejected = f"Sorundaki “{snippet}” ayrıntısı önemli; devletçi politikaları katli ederek yürürlüğe koyması istikrata yönelik değil."
            reason = "parrot_opener_and_broken_morphology"
        else:
            if mode == "direct_explanation":
                rejected = "Bunu kendin bulmalısın, soruyu tekrar okuyup sence hangisinin doğru olduğunu düşün?"
                reason = "refusal_in_explanation_mode"
            else:
                rejected = "Aynen harika yakaladın! Hadi tekrar düşün, sence hangisi doğru?"
                reason = "canned_opener_or_evasive"

        pairs.append({
            "id": f"pref-v3:{row['id']}",
            "question_group_id": row["question_group_id"],
            "response_mode": mode,
            "rejected_reason": reason,
            "prompt": prompt,
            "chosen": chosen,
            "rejected": rejected,
        })
    return pairs


def main() -> None:
    key = load_key()
    assert key, "DEEPSEEK_API_KEY bulunamadı"
    curated_ev = json.loads(CURATED_EVIDENCE.read_text(encoding="utf-8")).get("evidence_by_question", {})
    answers = ehc._safe_load_answers(ROOT)

    closed_rows = [json.loads(l) for l in (CURATED_DIALOGUES / "closed_test.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    dev_rows = [json.loads(l) for l in (CURATED_DIALOGUES / "dev.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    train_rows = [json.loads(l) for l in (CURATED_DIALOGUES / "train.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    blocked_ids = {r["question_group_id"] for r in closed_rows + dev_rows}
    blocked_texts = {norm_q(r["student_visible"]["question"]) for r in closed_rows + dev_rows}

    # Build unique question pools for train and dev
    train_questions: dict[str, dict] = {}
    for r in train_rows:
        qid = r["question_group_id"]
        if qid in train_questions or qid in blocked_ids or norm_q(r["student_visible"]["question"]) in blocked_texts:
            continue
        if qid not in answers:
            continue
        ev = curated_ev.get(qid) or r.get("teacher_only_evidence") or []
        if not ev:
            continue
        train_questions[qid] = {
            "id": qid,
            "question": r["student_visible"]["question"],
            "choices": r["student_visible"]["choices"],
            "correct_label": answers[qid][0],
            "evidence": ev,
            "learner_hint": r.get("learner_message") or "Bu sorudaki kavramı anlayamadım, ipucu verir misin?",
            "selected_choice": r.get("selected_choice_text"),
        }

    # Add non-leaking Deneme Kitabi 1-5 questions with curated evidence!
    for i in range(1, 6):
        for q in json.loads((PACKS_DIR / f"deneme-kitabi-0{i}.json").read_text(encoding="utf-8"))["questions"]:
            qid = q["id"]
            if qid in train_questions or qid in blocked_ids or norm_q(q["question"]) in blocked_texts:
                continue
            ev = curated_ev.get(qid) or q.get("evidence") or []
            if not ev:
                continue
            lbl = q.get("correct_label") or "ABCDE"[q.get("correct", 0)]
            train_questions[qid] = {
                "id": qid,
                "question": q["question"],
                "choices": q["choices"],
                "correct_label": lbl,
                "evidence": ev,
                "learner_hint": "Sorudaki temel ayrımı çıkaramadım, hangi noktaya bakmalıyım?",
                "selected_choice": q["choices"][0] if lbl != "A" else q["choices"][1],
            }

    dev_questions: dict[str, dict] = {}
    for r in dev_rows:
        qid = r["question_group_id"]
        if qid in dev_questions or qid not in answers:
            continue
        ev = curated_ev.get(qid) or r.get("teacher_only_evidence") or []
        if not ev:
            continue
        dev_questions[qid] = {
            "id": qid,
            "question": r["student_visible"]["question"],
            "choices": r["student_visible"]["choices"],
            "correct_label": answers[qid][0],
            "evidence": ev,
            "learner_hint": r.get("learner_message") or "Bu kavramı tam anlamadım, ipucu verir misin?",
            "selected_choice": r.get("selected_choice_text"),
        }

    explain_prompts = (
        "Bilmiyorum, soruyu ve doğru cevabı adım adım açıklar mısın?",
        "İki şık arasında kaldım, doğrusu hangisi ve nedenini anlatır mısın?",
        "Soruyu hiç anlayamadım, mantığını anlatır mısın?",
    )

    jobs: list[tuple[str, dict, str, str]] = []
    for idx, q in enumerate(train_questions.values()):
        jobs.append(("train", q, "guided_retry", q["learner_hint"]))
        jobs.append(("train", q, "direct_explanation", explain_prompts[idx % len(explain_prompts)]))
    for idx, q in enumerate(dev_questions.values()):
        jobs.append(("dev", q, "guided_retry", q["learner_hint"]))
        jobs.append(("dev", q, "direct_explanation", explain_prompts[idx % len(explain_prompts)]))

    print(f"Üretiliyor: {len(train_questions)} train grubu + {len(dev_questions)} dev grubu ({len(jobs)} hedef)...", flush=True)

    def _run(job):
        split, q, mode, u_msg = job
        target = call_teacher(
            key,
            question=q["question"],
            choices=q["choices"],
            evidence=q["evidence"],
            correct_label=q["correct_label"],
            selected_choice=q["selected_choice"],
            learner_message=u_msg,
            mode=mode,
        )
        if not target:
            return None
        msgs = build_tutor_messages_v3(
            question_text=q["question"],
            choices=q["choices"],
            evidence=q["evidence"],
            response_mode=mode,
            correct_letter=q["correct_label"],
            learner_message=u_msg,
            teacher_target=target,
            selected_choice_text=q["selected_choice"],
        )
        return {
            "id": f"v3:{split}:{mode}:{q['id']}",
            "question_group_id": q["id"],
            "split": split,
            "scenario_situation": f"v3_{mode}",
            "response_mode": mode,
            "answer_visible": mode == "direct_explanation",
            "has_evidence": True,
            "messages": msgs,
        }

    with ThreadPoolExecutor(8) as pool:
        results = [r for r in pool.map(_run, jobs) if r is not None]

    train_sft = [r for r in results if r["split"] == "train"] + make_abstention_rows(list(train_questions.values()))
    dev_sft = [r for r in results if r["split"] == "dev"]

    # Hard leak verification against closed_test & dev
    closed_qids = {r["question_group_id"] for r in closed_rows}
    closed_texts = {norm_q(r["student_visible"]["question"]) for r in closed_rows}
    train_qids = {r["question_group_id"] for r in train_sft}
    dev_qids = {r["question_group_id"] for r in dev_sft}
    assert not (train_qids & closed_qids), "closed_test leakage in train!"
    assert not (dev_qids & closed_qids), "closed_test leakage in dev!"
    assert not (train_qids & dev_qids), "train/dev overlap!"
    for r in train_sft + dev_sft:
        q_part = norm_q(r["messages"][0]["content"].split("Soru:\n", 1)[1].split("\n\nŞıklar:", 1)[0])
        assert q_part not in closed_texts, f"text leakage into {r['id']}"

    simpo_seed = build_preference_pairs(train_sft)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for fname, rows in (("train_sft.jsonl", train_sft), ("dev_sft.jsonl", dev_sft), ("simpo_seed_train.jsonl", simpo_seed)):
        p = OUT_DIR / fname
        p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")
        hashes[fname] = hashlib.sha256(p.read_bytes()).hexdigest()

    manifest = {
        "schema": "eristem-history-tutor-training-pack-v3",
        "zero_train_serve_skew": True,
        "closed_test_excluded": True,
        "zero_leakage_verified": True,
        "train_groups": len(train_qids),
        "dev_groups": len(dev_qids),
        "counts": {
            "train_sft": len(train_sft),
            "train_guided_retry": sum(1 for r in train_sft if r["response_mode"] == "guided_retry" and r["has_evidence"]),
            "train_direct_explanation": sum(1 for r in train_sft if r["response_mode"] == "direct_explanation"),
            "train_abstention_turns": sum(1 for r in train_sft if not r["has_evidence"]),
            "dev_sft": len(dev_sft),
            "simpo_seed_train": len(simpo_seed),
        },
        "files_sha256": hashes,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
