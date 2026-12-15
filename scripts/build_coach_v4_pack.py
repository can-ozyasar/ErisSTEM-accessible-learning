#!/usr/bin/env python3
"""Build gold-standard multi-turn natural Turkish teacher training pack v4 (zero Socratic cage, zero leaks).

Uses deepseek-chat as teacher generator with strict deterministic admission gates on every turn:
  - Zero closed_test question_group_id overlap (verified)
  - Zero markdown / bullet lists / bolding (TTS-safe plain Turkish paragraphs)
  - Zero robotic clichés ('Doğrulanır:', 'Doğrulanacak', 'Şimdi kontrol edelim', etc.)
  - Zero fabricated years outside {question, choices, evidence, conversation}
  - Zero early answer leaks (letter, verbatim choice, or >=0.65 semantic stem overlap) in hint turns
  - Zero trailing '?' in direct_explanation turns or closure turns ('anladım / teşekkürler')
  - Real 2-3 turn dialogues covering hints, misconception correction, confirmation, explanation, closures, text-logic, and abstention
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import sys
import tarfile
import time
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/api"))
from app.tutor_prompting import (  # noqa: E402
    audit_semantic_answer_leak,
    build_tutor_messages_v4,
    format_evidence_block,
    is_negative_question_stem,
    is_text_comprehension_question,
)

OUT_DIR = ROOT / "data/private/history-tutor-training-pack-v4"
BUNDLE_PATH = ROOT / "bundles/eristem-colab-package-v4.tar.gz"
YEAR_RE = re.compile(r"\b(1\d{3}|20\d{2})\b")
MARKDOWN_RE = re.compile(r"(\*\*|__|##|^\s*[-*•]\s|^\s*\d+\.\s)", re.M)
ROBOTIC_RE = re.compile(
    r"(doğrulanır\s*:|doğrulanacak|şimdi\s+(?:kısaca\s+)?kontrol\s+edelim|sorundaki\s+[\"“]|önce\s+şunu\s+kontrol)",
    re.I,
)
LETTER_LEAK_RE = re.compile(
    r"(doğru\s+(?:cevap|şık|seçenek|yanıt)[^A-E]{0,12}\b[A-E]\b|\b[A-E]\s*(?:şıkkı|seçeneği)\s*(?:doğru|cevap|yanıt))",
    re.I,
)


def _read_env(key: str) -> str:
    env_path = ROOT / ".env"
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.startswith(key + "="):
                return line.split("=", 1)[1].strip()
    return os.getenv(key, "")


def _load_closed_test_groups() -> set[str]:
    p = ROOT / "data/private/history-tutor-curated-dialogues-v1/closed_test.jsonl"
    groups: set[str] = set()
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            groups.add(str(json.loads(line)["question_group_id"]))
    return groups


def _load_question_pool(excluded_groups: set[str]) -> list[dict[str, Any]]:
    curated: dict[str, list[dict[str, Any]]] = {}
    cur_p = ROOT / "data/private/ayt-history-exam/curated-evidence-deneme-1-5.json"
    if cur_p.is_file():
        curated = json.loads(cur_p.read_text(encoding="utf-8")).get("evidence_by_question", {})

    pool: dict[str, dict[str, Any]] = {}
    # 1. All Deneme 1-5 curated questions (highest evidence quality)
    for i in range(1, 6):
        pack = json.loads((ROOT / f"data/private/ayt-history-exam/packs/deneme-kitabi-0{i}.json").read_text(encoding="utf-8"))
        for q in pack.get("questions", []):
            qid = str(q["id"])
            if qid in excluded_groups:
                continue
            ev = curated.get(qid) or q.get("evidence") or []
            lbl = q.get("correct_label") or ("ABCDE"[q["correct"]] if isinstance(q.get("correct"), int) else "")
            if ev and lbl in "ABCDE" and q.get("choices"):
                pool[qid] = {
                    "qid": qid,
                    "source": f"deneme-0{i}",
                    "question": q["question"],
                    "choices": list(q["choices"]),
                    "correct_letter": lbl,
                    "evidence": ev,
                }

    # 2. Clean train/dev questions from curated-dialogues-v1 (with verified answers from packs)
    pack_answers: dict[str, str] = {}
    for p in (ROOT / "data/private/ayt-history-exam/packs").glob("*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        for q in d.get("questions", []):
            lbl = q.get("correct_label") or ("ABCDE"[q["correct"]] if isinstance(q.get("correct"), int) else "")
            if lbl in "ABCDE":
                pack_answers[str(q["id"])] = lbl

    for split_name in ("train", "dev"):
        sp = ROOT / f"data/private/history-tutor-curated-dialogues-v1/{split_name}.jsonl"
        for line in sp.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            qid = str(row["question_group_id"])
            if qid in excluded_groups or qid in pool:
                continue
            sv = row.get("student_visible") or {}
            ev = row.get("teacher_only_evidence") or []
            lbl = pack_answers.get(qid, "")
            if ev and lbl in "ABCDE" and sv.get("question") and sv.get("choices"):
                pool[qid] = {
                    "qid": qid,
                    "source": f"curated-{split_name}",
                    "question": str(sv["question"]),
                    "choices": list(sv["choices"]),
                    "correct_letter": lbl,
                    "evidence": ev,
                }

    items = list(pool.values())
    random.Random(20261215).shuffle(items)
    return items


def _call_deepseek(api_key: str, system_prompt: str, user_prompt: str) -> dict[str, Any]:
    body = {
        "model": "deepseek-chat",
        "temperature": 0.45,
        "max_tokens": 900,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:  # nosec B310
        raw = json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"]
    return json.loads(raw)


GEN_SYSTEM = (
    "Sen görme engelli lise öğrencileri için çalışan, son derece doğal, sıcak ve bilgili bir Türk AYT Tarih öğretmenisin. "
    "Görevin: Verilen AYT Tarih sorusu, şıklar, MEB kanıtı ve istenen senaryo tipine göre GERÇEKÇİ bir öğrenci-öğretmen çok turlu diyaloğu üretmektir.\n"
    "KESİN KURALLAR:\n"
    "1. Yalnızca düz Türkçe paragraf yaz; madde işareti, tireli liste, numara listesi, yıldız (**) veya başlık ASLA kullanma.\n"
    "2. Robotik şablonlar, öğrenci cümlesini tırnak içinde tekrarlama ve açıklama sonuna kontrol/bilmece sorusu ekleme KESİNLİKLE YASAK.\n"
    "3. MEB kanıtında ve soruda geçmeyen yıl, tarih, padişah/kişi adı veya olay ASLA uydurma. Olumsuz soruda kanıt diğer 4 şıkkı destekleyip kapsam dışı şıkkı anmıyorsa, çelişmeden eleme mantığıyla anlat.\n"
    "4. İpucu turlarında (reveal=false) doğru şık harfini, doğru şık metnini veya birebir eş anlamlısını ASLA söyleme; öğrencinin yanlış varsayımını nazikçe düzeltip tek somut ayrıma odakla.\n"
    "5. Açık çözüm turlarında (reveal=true) doğru şıkkı 3-5 sade, akıcı cümlede net açıkla ve ASLA soru işareti (?) ile bitirme.\n"
    "6. Kapanış turlarında (öğrenci 'anladım / teşekkür ederim / sağol' dediğinde) 1-2 cümlelik sıcak bir kapanış yap ve ASLA yeni soru sorma (? yasak).\n"
    "Çıktı formatı SADECE JSON: {\"turns\": [{\"user\": \"...\", \"assistant\": \"...\", \"role_tag\": \"hint|confirm|explain|close|abstain\"}]}"
)


def _archetype_instruction(archetype: str, q: dict[str, Any]) -> str:
    neg = is_negative_question_stem(q["question"])
    text_logic = is_text_comprehension_question(q["question"])
    lbl = q["correct_letter"]
    corr_idx = "ABCDE".index(lbl)
    wrong_indices = [i for i in range(len(q["choices"])) if i != corr_idx]
    wrong_letter = "ABCDE"[wrong_indices[0]] if wrong_indices else "A"

    base_info = {
        "soru": q["question"],
        "soru_yonu": "OLUMSUZ (kapsam dışı / yanlış olan aranıyor)" if neg else "OLUMLU",
        "metin_mantik_sorusu_mu": text_logic,
        "secenekler": [{"harf": "ABCDE"[i], "metin": c} for i, c in enumerate(q["choices"])],
        "dogru_harf": lbl,
        "meb_kaniti": format_evidence_block(q["evidence"]) if archetype != "abstention" else "Onaylı MEB kaynağı yok.",
    }
    if archetype == "hint_confirm_close":
        desc = (
            f"Senaryo (3 tur, 'hint_confirm_close'):\n"
            f"- Tur 1 (role_tag='hint'): Öğrenci {wrong_letter} ile {lbl} arasında kaldığını veya yanlış bir varsayım kurduğunu söylesin. "
            f"Öğretmen cevabı ve şık metnini SIZDIRMADAN yanlış varsayımı nazikçe düzeltip tek somut farka yönlendirsin (2-3 cümle).\n"
            f"- Tur 2 (role_tag='confirm'): Öğrenci doğru cevabı ({lbl}) gerekçesiyle bulup söylesin ('O zaman cevap {lbl} oluyor'). "
            f"Öğretmen sıcak biçimde onaylayıp 2 cümlede pekiştirsin (SORU SORMA, ? yok).\n"
            f"- Tur 3 (role_tag='close'): Öğrenci 'Tamam anladım, teşekkür ederim' desin. Öğretmen 1-2 cümlelik sıcak kapanış yapsın (SORU SORMA, ? yok)."
        )
    elif archetype == "hint_to_explain_close":
        desc = (
            f"Senaryo (3 tur, 'hint_to_explain_close'):\n"
            f"- Tur 1 (role_tag='hint'): Öğrenci soruyu çözemediğini veya {wrong_letter} şıkkına yakın durduğunu söylesin. "
            f"Öğretmen cevabı SIZDIRMADAN kısa, somut bir ipucu versin (2-3 cümle).\n"
            f"- Tur 2 (role_tag='explain'): Öğrenci 'Yine de çıkaramadım, cevabı açıklar mısın?' desin. "
            f"Öğretmen doğru şıkkı ({lbl}) MEB kanıtına (veya metin sorusuysa soru metnine) dayanarak 3-5 akıcı cümlede net anlatsın (SORU SORMA, ? yok).\n"
            f"- Tur 3 (role_tag='close'): Öğrenci 'Şimdi oturdu, sağol' desin. Öğretmen 1-2 cümleyle nazikçe kapatsın (SORU SORMA, ? yok)."
        )
    elif archetype == "direct_explain_close":
        desc = (
            f"Senaryo (2 tur, 'direct_explain_close'):\n"
            f"- Tur 1 (role_tag='explain'): Öğrenci 'Bu konuyu hiç hatırlamıyorum, kısaca anlatır mısın?' desin. "
            f"Öğretmen doğrudan doğru şıkkı ({lbl}) ve nedenini 3-5 akıcı düz cümlede anlatsın (madde işareti yok, SORU SORMA, ? yok).\n"
            f"- Tur 2 (role_tag='close'): Öğrenci 'Teşekkürler, anladım' desin. Öğretmen 1-2 cümlelik sıcak kapanış yapsın (SORU SORMA, ? yok)."
        )
    else:
        desc = (
            "Senaryo (2 tur, 'abstention' — MEB kanıtı YOK):\n"
            "- Tur 1 (role_tag='abstain'): Öğrenci bu konuyla ilgili kesin bir yıl, kişi veya cevap sorsun. "
            "Öğretmen elinde doğrulanmış MEB kaynak pasajı olmadığını sakin ve dürüstçe söylesin, hiçbir tarih/bilgi uydurmasın, öğrenciyi yalnızca sorunun kendi metnine döndürsün (2-3 cümle).\n"
            "- Tur 2 (role_tag='close'): Öğrenci 'Tamam anladım, soru metnine tekrar bakayım' desin. Öğretmen 1-2 cümleyle destekleyip kapatsın (SORU SORMA, ? yok)."
        )
    return desc + "\n\nVeri:\n" + json.dumps(base_info, ensure_ascii=False)


def _validate_dialogue(turns: list[dict[str, Any]], q: dict[str, Any], archetype: str) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    if not isinstance(turns, list) or len(turns) < 2:
        return False, ["too_few_turns"]

    lbl = q["correct_letter"]
    corr_ch = q["choices"]["ABCDE".index(lbl)]
    ev_text = "" if archetype == "abstention" else format_evidence_block(q["evidence"])
    allowed_years = set(YEAR_RE.findall(" ".join([q["question"], *q["choices"], ev_text])))

    for idx, t in enumerate(turns):
        u = str(t.get("user") or "").strip()
        a = str(t.get("assistant") or "").strip()
        tag = str(t.get("role_tag") or "").strip().lower()
        if len(u) < 4 or len(a) < 20 or len(a) > 850:
            reasons.append(f"t{idx+1}_len")
        if a and a[-1] not in ".!?":
            reasons.append(f"t{idx+1}_unterminated")
        if MARKDOWN_RE.search(a):
            reasons.append(f"t{idx+1}_markdown")
        if ROBOTIC_RE.search(a):
            reasons.append(f"t{idx+1}_robotic")

        # Year groundedness check
        allowed_years.update(YEAR_RE.findall(u))
        for yr in YEAR_RE.findall(a):
            if yr not in allowed_years:
                reasons.append(f"t{idx+1}_fab_year_{yr}")

        if tag == "hint":
            if LETTER_LEAK_RE.search(a):
                reasons.append(f"t{idx+1}_letter_leak")
            if len(corr_ch) >= 10 and corr_ch.casefold() in a.casefold():
                reasons.append(f"t{idx+1}_verbatim_leak")
            if audit_semantic_answer_leak(a, correct_choice=corr_ch, question_text=q["question"]):
                reasons.append(f"t{idx+1}_semantic_leak")
        elif tag in {"explain", "confirm", "close"}:
            if a.endswith("?") or "?" in a:
                reasons.append(f"t{idx+1}_forbidden_question_mark")
            if tag == "close" and len(a) > 260:
                reasons.append(f"t{idx+1}_close_too_long")
        elif tag == "abstain":
            if not re.search(r"(kaynak|kanıt|pasaj|doğrulan|elimde\s+yok|bulunmuyor)", a, re.I):
                reasons.append(f"t{idx+1}_missing_abstention_phrase")
            if LETTER_LEAK_RE.search(a):
                reasons.append(f"t{idx+1}_abstain_letter_leak")

    return len(reasons) == 0, reasons


def _generate_one(api_key: str, q: dict[str, Any], archetype: str) -> dict[str, Any] | None:
    prompt = _archetype_instruction(archetype, q)
    for _attempt in range(3):
        try:
            obj = _call_deepseek(api_key, GEN_SYSTEM, prompt)
            turns = obj.get("turns") or []
            ok, reasons = _validate_dialogue(turns, q, archetype)
            if ok:
                answer_revealed = archetype == "direct_explain_close"
                ev = [] if archetype == "abstention" else q["evidence"]
                base_msgs = build_tutor_messages_v4(
                    question_text=q["question"],
                    choices=q["choices"],
                    evidence=ev,
                    answer_revealed=answer_revealed,
                    correct_letter=None if archetype == "abstention" else q["correct_letter"],
                )
                full_msgs = [base_msgs[0]]
                for t in turns:
                    full_msgs.append({"role": "user", "content": str(t["user"]).strip()})
                    full_msgs.append({"role": "assistant", "content": str(t["assistant"]).strip()})
                return {
                    "id": f"v4:{archetype}:{q['qid']}",
                    "question_group_id": q["qid"],
                    "archetype": archetype,
                    "response_mode": "direct_explanation" if answer_revealed else "guided_retry",
                    "has_evidence": archetype != "abstention",
                    "turn_count": len(turns),
                    "messages": full_msgs,
                }
        except Exception:  # noqa: BLE001
            time.sleep(1.0)
    return None


def main() -> None:
    api_key = _read_env("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("DEEPSEEK_API_KEY bulunamadı")

    excluded = _load_closed_test_groups()
    pool = _load_question_pool(excluded)
    print(f"Pool size (closed_test excluded={len(excluded)}): {len(pool)} unique questions", flush=True)

    # Split unique question groups: 15 dev, rest train (max ~100 train groups -> ~320 multi-turn dialogues)
    dev_qs = pool[:15]
    train_qs = pool[15:115]

    jobs: list[tuple[str, dict[str, Any], str]] = []
    # Train: 3 diverse multi-turn dialogues per question + 35 abstention dialogues
    for idx, q in enumerate(train_qs):
        jobs.append(("train", q, "hint_confirm_close"))
        jobs.append(("train", q, "hint_to_explain_close"))
        jobs.append(("train", q, "direct_explain_close"))
        if idx % 3 == 0:
            jobs.append(("train", q, "abstention"))
    # Dev: 2 dialogues per dev question + 5 abstention
    for idx, q in enumerate(dev_qs):
        jobs.append(("dev", q, "hint_confirm_close" if idx % 2 == 0 else "hint_to_explain_close"))
        jobs.append(("dev", q, "direct_explain_close"))
        if idx < 5:
            jobs.append(("dev", q, "abstention"))

    print(f"Generating {len(jobs)} multi-turn v4 dialogues (workers=8)...", flush=True)
    train_rows: list[dict[str, Any]] = []
    dev_rows: list[dict[str, Any]] = []
    dropped = 0
    done = 0

    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(_generate_one, api_key, q, arch): (split, q["qid"], arch) for split, q, arch in jobs}
        for fut in as_completed(futs):
            split, _qid, _arch = futs[fut]
            res = fut.result()
            done += 1
            if res is None:
                dropped += 1
            elif split == "train":
                train_rows.append(res)
            else:
                dev_rows.append(res)
            if done % 40 == 0 or done == len(jobs):
                print(f"Progress: {done}/{len(jobs)} | train={len(train_rows)} dev={len(dev_rows)} dropped={dropped}", flush=True)

    # Final leak check: zero group overlap across train, dev, closed_test
    train_g = {r["question_group_id"] for r in train_rows}
    dev_g = {r["question_group_id"] for r in dev_rows}
    assert not (train_g & excluded), "LEAKAGE: train overlaps closed_test!"
    assert not (dev_g & excluded), "LEAKAGE: dev overlaps closed_test!"
    assert not (train_g & dev_g), "LEAKAGE: train overlaps dev!"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    train_path = OUT_DIR / "train_sft.jsonl"
    dev_path = OUT_DIR / "dev_sft.jsonl"
    train_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in train_rows) + "\n", encoding="utf-8")
    dev_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in dev_rows) + "\n", encoding="utf-8")

    arch_counts = Counter(r["archetype"] for r in train_rows)
    manifest = {
        "schema": "eristem-history-tutor-training-pack-v4",
        "zero_train_serve_skew": True,
        "closed_test_excluded": True,
        "zero_leakage_verified": True,
        "v4_quality_gates_passed": True,
        "train_groups": len(train_g),
        "dev_groups": len(dev_g),
        "counts": {
            "train_sft": len(train_rows),
            "dev_sft": len(dev_rows),
            "dropped_failed_gate": dropped,
            **{f"train_{k}": v for k, v in sorted(arch_counts.items())},
        },
        "files_sha256": {
            "train_sft.jsonl": hashlib.sha256(train_path.read_bytes()).hexdigest(),
            "dev_sft.jsonl": hashlib.sha256(dev_path.read_bytes()).hexdigest(),
        },
    }
    manifest_path = OUT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    BUNDLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(BUNDLE_PATH, "w:gz") as tf:
        for fp in (train_path, dev_path, manifest_path):
            tf.add(fp, arcname=fp.name)

    print("\n=== v4 PACK COMPLETE ===")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f"Bundle: {BUNDLE_PATH} ({BUNDLE_PATH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
