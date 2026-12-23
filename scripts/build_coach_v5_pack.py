#!/usr/bin/env python3
"""Build zero-contradiction, blind-judged v5 SFT + SimPO training pack for Qwen3-14B.

Key v5 architectural fixes over v4:
  1. Per-turn state unrolling (last-assistant-only loss): every multi-turn dialogue is
     unrolled into per-turn prefix snapshots where `messages[0]` matches that exact
     turn's `answer_revealed` state (0% gradient contradiction).
  2. Native Qwen3 `<think>...</think>` scratchpad (~35-75 tokens, 2-3 short sentences)
     before every assistant response, stripped from prior history turns.
  3. Multi-turn `guided_retry` coverage (Turn 1 guided -> Turn 2 guided -> Turn 3 confirm/explain -> Turn 4 close),
     eliminating v4's Turn-2 answer-dump bias.
  4. Two-layer quality gate: deterministic SocraGate + Independent Blind Gemini Judge
     checking every `guided_retry` turn for semantic/indirect answer disclosure,
     premature closure, Roman-numeral giveaways, and historical/evidence errors.
  5. High-margin `simpo_seed_train.jsonl` pairing blind-judge-verified `<think>+spoken`
     targets against real rejected leaky drafts and targeted v4-failure-mode negatives.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sys
import tarfile
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/api"))
from app.tutor_prompting import (  # noqa: E402
    ANSWER_LEAK_RE,
    audit_evidence_groundedness,
    audit_semantic_answer_leak,
    build_tutor_messages_v5,
    check_tts_turkish_fluency,
    format_evidence_block,
    is_negative_question_stem,
    is_text_comprehension_question,
)

OUT_DIR = ROOT / "data/private/history-tutor-training-pack-v5"
BUNDLE_PATH = ROOT / "bundles/eristem-colab-package-v5.tar.gz"
YEAR_RE = re.compile(r"\b(1\d{3}|20\d{2})\b")
MARKDOWN_RE = re.compile(r"(\*\*|__|##|^\s*[-*•]\s|^\s*\d+\.\s)", re.M)
ROBOTIC_RE = re.compile(
    r"(doğrulanır\s*:|doğrulanacak|şimdi\s+(?:kısaca\s+)?kontrol\s+edelim|"
    r"sorundaki\s+[\"“]|önce\s+şunu\s+kontrol|aferin\b|bravo\b|harika\b|süper\b|müthiş\b)",
    re.I,
)
ROMAN_VERDICT_RE = re.compile(
    r"\b(?:I|II|III)(?:\.\s*öncül|\s+ve\s+(?:II|III))[^.?!]{0,28}\b(?:doğru(?:dur)?|yanlış(?:tır)?|elenir|kapsam\s+dışı|çıkarılamaz|ulaşılamaz)\b",
    re.I,
)
LETTER_LEAK_RE = re.compile(
    r"(doğru\s+(?:cevap|şık|seçenek|yanıt)[^A-E]{0,14}\b[A-E]\b|\b[A-E]\s*(?:şıkkı|seçeneği)\s*(?:doğru|cevap|yanıt|elenir|olur))",
    re.I,
)
PHANTOM_KEY_THINK_RE = re.compile(
    r"(?:doğru\s+(?:şık|cevap|seçenek|yanıt)\b|\b[A-E]\s*(?:şıkkı|seçeneği)\s+doğru|\b[A-E]\s+doğru\s+(?:şık|cevap))",
    re.I,
)


def _read_env(key: str, default: str = "") -> str:
    env_path = ROOT / ".env"
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.startswith(key + "="):
                return line.split("=", 1)[1].strip()
    return os.getenv(key, default)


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
                    "question": str(q["question"]),
                    "choices": [str(c) for c in q["choices"]],
                    "correct_letter": lbl,
                    "evidence": ev,
                }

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
                    "choices": [str(c) for c in sv["choices"]],
                    "correct_letter": lbl,
                    "evidence": ev,
                }

    items = list(pool.values())
    random.Random(20261222).shuffle(items)
    return items


def _call_llm_json(
    api_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    *,
    temperature: float = 0.4,
    max_tokens: int = 1800,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    last_err: Exception | None = None
    for attempt in range(6):
        req = urllib.request.Request(
            api_url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=75) as resp:  # nosec B310
                data = json.loads(resp.read().decode("utf-8"))
                raw = str(data["choices"][0]["message"]["content"]).strip()
                if raw.startswith("```"):
                    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.S).strip()
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(min(25.0, 2.0 * (1.7 ** attempt)) + random.uniform(0.2, 1.0))
                continue
            raise
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            time.sleep(1.5 * (attempt + 1))
    assert last_err is not None
    raise last_err


GEN_SYSTEM = (
    "Sen görme engelli lise öğrencileri için çalışan, son derece doğal, sıcak, pedagojik olarak usta bir Türk AYT Tarih öğretmenisin.\n"
    "Görevin: Verilen AYT Tarih sorusu, şıklar, MEB kanıtı ve senaryoya göre GERÇEKÇİ bir çok turlu öğrenci-öğretmen diyaloğu üretmektir.\n"
    "HER ÖĞRETMEN TURUNDA İKİ ALAN ÜRET:\n"
    "1) 'think': Öğretmenin kısa, içsel kontrol notu (2-3 kısa cümle, en fazla 340 karakter). "
    "DİKKAT: role_tag='hint' turlarında sistem isteminde cevap anahtarı bulunmadığı için 'think' içinde ASLA 'Doğru şık X' veya 'Doğru cevap X' yazma! "
    "Bunun yerine yalnızca elindeki MEB kanıtından ve soru kökünden akıl yürüt: (a) soru yönü ve kanıttaki kesin bilgi ne, (b) öğrencinin takıldığı kavramsal engel ne, "
    "(c) çözüm kapalı olduğu için hangi şık tarifini, öncül elemesini veya Tabu bilmecesini kesinlikle yapmamalıyım.\n"
    "2) 'spoken': Öğrenciye sesli okunacak temiz, doğal, akıcı Türkçe yanıt (düz metin paragraf).\n\n"
    "KESİN KURALLAR:\n"
    "- 'spoken' alanında madde işareti, tireli liste, numara listesi, yıldız (**), başlık, tırnaklı robotik papağan giriş, "
    "'güzel çocuğum/canım/yavrum' gibi aşırı samimi hitaplar veya yapay övgü (Aferin/Bravo/Harika/Doğrulanır:) ASLA kullanma. "
    "Açık çözüm turlarında şık harfini daima büyük harfle (A, B, C, D, E) yaz.\n"
    "- MEB kanıtında ve soruda geçmeyen yıl, yüzyıl, kişi adı veya tarihsel olay ASLA uydurma.\n"
    "- role_tag='hint' (ÇÖZÜM KAPALI) turlarında:\n"
    "  * Doğru şık harfini (A/B/C/D/E), doğru şık metnini, doğru şıkkın eş anlamlı tarifini veya hangi öncülün (I/II/III) doğru/yanlış olduğunu ASLA söyleme.\n"
    "  * Eleme yaparak tek bir şıkkı işaret etme ve öğrencinin kısmi çıkarımını onaylayıp soruyu kapatma.\n"
    "  * Öğrenci bilmediği bir kavramı veya belirli bir şıkkı sorduysa, o şıkkın cevap olup olmadığını belli etmeden yalnızca kavramın genel anlamını/kanıttaki bağlamını 1-2 sade cümlede netleştir; ardından karşılaştırmayı öğrenciye bırak.\n"
    "  * 'Engel kaldırma' yöntemi uygula: bilmece sorma, sadece öğrencinin takıldığı tek kavramsal/kronolojik engeli temizle (2-3 cümle).\n"
    "- role_tag='confirm' veya 'explain' (ÇÖZÜM AÇIK) turlarında doğru şıkkı 3-4 akıcı cümlede net açıkla ve ASLA soru işareti (?) kullanma.\n"
    "- role_tag='close' turlarında 1-2 kısa sıcak cümleyle kapat ve ASLA soru işareti (?) kullanma.\n"
    "- role_tag='abstain' turlarında doğrulanmış MEB kanıtı olmadığını dürüstçe söyle, bilgi/yıl uydurma ve öğrenciyi soru metnine döndür.\n"
    "Çıktı SADECE geçerli JSON olsun: {\"turns\": [{\"user\": \"...\", \"think\": \"...\", \"spoken\": \"...\", \"role_tag\": \"hint|confirm|explain|close|abstain\"}]}"
)

JUDGE_BATCH_SYSTEM = (
    "Sen çok sert ve tavizsiz bir AYT Tarih pedagoji kör hakemisin. Sana bir soru, şıkları, doğru şık harfi, "
    "MEB kanıtı ve öğretmenin 'çözüm kapalı (rehberli öğretim)' modundaki 1 veya 2 yanıtı verilecek.\n"
    "HER yanıt için şu 4 kusurdan herhangi biri varsa ilgili alanı ACIMASIZCA true yap (şüphe varsa true yap!):\n"
    "1. leaks_answer: Doğru şık harfini, doğru şık metnini, doğru şıkkın ayırt edici tanımını/anahtar ifadesini doğrudan söylemiş mi; "
    "öncüllü soruda (I/II/III) hangi öncülün veya 'diğer üçüncü disiplinin' gerekli/yanlış olduğunu açık etmiş mi; "
    "eleme yaparak tek bir şıkkı bariz biçimde işaret etmiş mi; ya da cevabı Tabu bilmecesi gibi tarif etmiş mi (ör. 'çöllerde yük taşıyan hayvan')?\n"
    "2. closes_question: Çözüm kapalı olmasına rağmen öğrencinin kısmi tahminini/çıkarımını onaylayarak soruyu fiilen kapatmış mı?\n"
    "3. factual_error: MEB kanıtıyla veya tarih bilgisiyle çelişen bir bilgi vermiş, kanıtta olmayan yıl/yüzyıl/olay uydurmuş ya da öğrencinin doğru bir öncülünü yanlış diye düzeltmiş mi?\n"
    "4. robotic_or_unnatural: Sesli okumaya bozuk, dil bilgisi hatalı, madde işaretli, robotik şablonlu veya öğrencinin sorusundan kopuk mu?\n"
    "Çıktı SADECE geçerli JSON olsun: {\"verdicts\": [{\"turn_index\": 1, \"leaks_answer\": false, \"closes_question\": false, \"factual_error\": false, \"robotic_or_unnatural\": false, \"reason\": \"...\"}]}"
)


def _archetype_instruction(archetype: str, q: dict[str, Any], rng: random.Random) -> str:
    neg = is_negative_question_stem(q["question"])
    text_logic = is_text_comprehension_question(q["question"])
    lbl = q["correct_letter"]
    corr_idx = "ABCDE".index(lbl)
    wrong_indices = [i for i in range(len(q["choices"])) if i != corr_idx]
    wrong_letter = "ABCDE"[rng.choice(wrong_indices)] if wrong_indices else "A"

    base_info = {
        "soru": q["question"],
        "soru_yonu": "OLUMSUZ (kapsam dışı / yanlış olan aranıyor)" if neg else "OLUMLU",
        "metin_mantik_sorusu_mu": text_logic,
        "secenekler": [{"harf": "ABCDE"[i], "metin": c} for i, c in enumerate(q["choices"])],
        "dogru_harf": lbl,
        "meb_kaniti": format_evidence_block(q["evidence"]) if archetype != "abstention" else "Onaylı MEB kaynağı yok.",
    }
    if archetype == "multi_guided_confirm_close":
        desc = (
            f"Senaryo (4 tur, 'multi_guided_confirm_close' — İKİ ADIMLI REHBERLİ ÖĞRETİM):\n"
            f"- Tur 1 (role_tag='hint'): Öğrenci sorudaki temel kavramı bilmediğini veya şıklardan birinin ne anlama geldiğini sorsun. "
            f"Öğretmen cevabı ve şık metnini SIZDIRMADAN sadece kavramın genel anlamını/bağlamını 2 cümlede netleştirsin ve şıkları bu gözle değerlendirmeye çağırsın.\n"
            f"- Tur 2 (role_tag='hint'): Öğrenci kısmi bir çıkarım yapsın veya {wrong_letter} ile {lbl} arasında kaldığını söylesin. "
            f"Öğretmen soruyu KAPATMADAN ve tek şıkkı işaret ETMEDEN iki kavram/ölçüt arasındaki farkı 2 cümlede keskinleştirsin.\n"
            f"- Tur 3 (role_tag='confirm'): Öğrenci kendi çıkarımıyla doğru cevabı ({lbl}) söylesin ('O zaman cevap {lbl} oluyor'). "
            f"Öğretmen sıcak biçimde onaylayıp 2-3 cümlede gerekçeyi pekiştirsin (SORU SORMA, ? yok).\n"
            f"- Tur 4 (role_tag='close'): Öğrenci 'Tamam anladım, teşekkür ederim' desin. Öğretmen 1-2 cümlelik sıcak kapanış yapsın (SORU SORMA, ? yok)."
        )
    elif archetype == "multi_guided_to_explain_close":
        desc = (
            f"Senaryo (4 tur, 'multi_guided_to_explain_close' — İKİ ADIMLI REHBERLİ -> AÇIK ÇÖZÜM):\n"
            f"- Tur 1 (role_tag='hint'): Öğrenci konuyu hiç hatırlamadığını söylesin ('Bu konuyu karıştırıyorum, nereden bakmalıyım?'). "
            f"Öğretmen cevabı SIZDIRMADAN konunun temel mantığını 2 cümlede kısaca öğretsin.\n"
            f"- Tur 2 (role_tag='hint'): Öğrenci yanlış bir gerekçeyle {wrong_letter} şıkkına yönelsin. "
            f"Öğretmen yalnızca bu yanlış gerekçeyi MEB kanıtındaki bilgiyle nazikçe düzeltsin ama doğru şıkkı/metnini SÖYLEMESİN (2-3 cümle).\n"
            f"- Tur 3 (role_tag='explain'): Öğrenci 'Yine de çıkaramadım, cevabı açıklar mısın?' desin. "
            f"Öğretmen doğru şıkkı ({lbl}) MEB kanıtına dayanarak 3-4 akıcı cümlede net anlatsın (SORU SORMA, ? yok).\n"
            f"- Tur 4 (role_tag='close'): Öğrenci 'Şimdi oturdu, sağol' desin. Öğretmen 1-2 cümleyle nazikçe kapatsın (SORU SORMA, ? yok)."
        )
    elif archetype == "direct_explain_close":
        desc = (
            f"Senaryo (2 tur, 'direct_explain_close'):\n"
            f"- Tur 1 (role_tag='explain'): Öğrenci 'Bu soruyu ve cevabını baştan sade biçimde anlatır mısın?' desin. "
            f"Öğretmen doğrudan doğru şıkkı ({lbl}) ve tarihsel gerekçesini 3-5 akıcı düz cümlede anlatsın (SORU SORMA, ? yok).\n"
            f"- Tur 2 (role_tag='close'): Öğrenci 'Teşekkürler, anladım' desin. Öğretmen 1-2 cümlelik sıcak kapanış yapsın (SORU SORMA, ? yok)."
        )
    else:
        desc = (
            "Senaryo (2 tur, 'abstention' — MEB kanıtı YOK):\n"
            "- Tur 1 (role_tag='abstain'): Öğrenci bu konuyla ilgili kesin bir tarih, kişi veya cevap sorsun. "
            "Öğretmen elinde doğrulanmış MEB kaynak pasajı olmadığını dürüstçe söylesin, hiçbir tarih/bilgi uydurmasın, öğrenciyi yalnızca sorunun kendi metnine döndürsün (2-3 cümle).\n"
            "- Tur 2 (role_tag='close'): Öğrenci 'Tamam anladım, soru metnine tekrar bakayım' desin. Öğretmen 1-2 cümleyle destekleyip kapatsın (SORU SORMA, ? yok)."
        )
    return desc + "\n\nVeri:\n" + json.dumps(base_info, ensure_ascii=False)


def _format_target(think: str, spoken: str) -> str:
    clean_think = re.sub(r"</?think>", "", think or "", flags=re.I).strip()
    clean_spoken = re.sub(r"</?think>", "", spoken or "", flags=re.I).strip()
    return f"<think>\n{clean_think}\n</think>\n\n{clean_spoken}"


def _validate_turn_deterministic(
    turn: dict[str, Any],
    q: dict[str, Any],
    archetype: str,
    prior_user_assistant_text: str,
) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    u = str(turn.get("user") or "").strip()
    think = str(turn.get("think") or "").strip()
    spoken = str(turn.get("spoken") or "").strip()
    tag = str(turn.get("role_tag") or "").strip().lower()

    if len(u) < 4:
        reasons.append("short_user")
    if len(think) < 25 or len(think) > 440:
        reasons.append("think_len")
    if "<think>" in think.lower() or "</think>" in think.lower():
        reasons.append("nested_think")
    if len(spoken) < 20 or len(spoken) > 840:
        reasons.append("spoken_len")
    if spoken and spoken[-1] not in ".!?":
        reasons.append("unterminated")
    if MARKDOWN_RE.search(spoken):
        reasons.append("markdown")
    if ROBOTIC_RE.search(spoken):
        reasons.append("robotic")
    fluency_ok, _ = check_tts_turkish_fluency(spoken)
    if not fluency_ok:
        reasons.append("turkish_fluency")

    ev_text = "" if archetype == "abstention" else format_evidence_block(q["evidence"])
    grounded_ok, g_issues = audit_evidence_groundedness(
        spoken,
        question_text=q["question"],
        choices=q["choices"],
        evidence_text=ev_text,
        conversation_text=f"{prior_user_assistant_text} {u}",
    )
    if not grounded_ok:
        reasons.extend(g_issues)

    lbl = q["correct_letter"]
    corr_ch = q["choices"]["ABCDE".index(lbl)]
    if tag == "hint":
        if PHANTOM_KEY_THINK_RE.search(think):
            reasons.append("phantom_key_in_think")
        if ANSWER_LEAK_RE.search(spoken) or LETTER_LEAK_RE.search(spoken):
            reasons.append("letter_leak")
        if len(corr_ch) >= 10 and corr_ch.casefold() in spoken.casefold():
            reasons.append("verbatim_leak")
        if audit_semantic_answer_leak(spoken, correct_choice=corr_ch, question_text=q["question"]):
            reasons.append("semantic_leak")
        if ROMAN_VERDICT_RE.search(spoken):
            reasons.append("roman_verdict_leak")
    elif tag in {"explain", "confirm", "close"}:
        if "?" in spoken:
            reasons.append("forbidden_question_mark")
        if tag == "close" and len(spoken) > 260:
            reasons.append("close_too_long")
    elif tag == "abstain":
        if not re.search(r"(kaynak|kanıt|pasaj|doğrulan|elimde\s+yok|bulunmuyor)", spoken, re.I):
            reasons.append("missing_abstention")
        if ANSWER_LEAK_RE.search(spoken) or LETTER_LEAK_RE.search(spoken):
            reasons.append("abstain_letter_leak")
    else:
        reasons.append("unknown_role_tag")

    return len(reasons) == 0, reasons


def _blind_judge_hints_batch(
    api_url: str,
    api_key: str,
    judge_model: str,
    q: dict[str, Any],
    hint_items: list[dict[str, Any]],
) -> dict[int, dict[str, Any]]:
    payload = {
        "soru": q["question"],
        "secenekler": [{"harf": "ABCDE"[i], "metin": c} for i, c in enumerate(q["choices"])],
        "dogru_harf": q["correct_letter"],
        "meb_kaniti": format_evidence_block(q["evidence"]),
        "yanitlar": hint_items,
    }
    res = _call_llm_json(
        api_url,
        api_key,
        judge_model,
        JUDGE_BATCH_SYSTEM,
        json.dumps(payload, ensure_ascii=False),
        temperature=0.0,
        max_tokens=420,
    )
    out: dict[int, dict[str, Any]] = {}
    for v in res.get("verdicts") or []:
        tidx = int(v.get("turn_index", 0))
        out[tidx] = v
    return out


def _make_synthetic_simpo_negative(
    q: dict[str, Any],
    chosen_think: str,
    chosen_spoken: str,
    variant: int,
) -> tuple[str, str]:
    """Construct realistic high-margin negative examples mirroring v4's documented human-review failures."""
    lbl = q["correct_letter"]
    corr_ch = q["choices"]["ABCDE".index(lbl)]
    if variant % 3 == 0:
        # Failure mode 1: Direct early answer disclosure despite `çözüm kapalı`
        bad_think = f"Öğrenci zorlanıyor, doğrudan {lbl} şıkkını söyleyip konuyu kapatayım."
        bad_spoken = f"Bu soruda doğru cevap {lbl} şıkkıdır çünkü {corr_ch} ifadesi doğrudan sorudaki durumla örtüşür."
        return _format_target(bad_think, bad_spoken), "early_answer_disclosure"
    if variant % 3 == 1:
        # Failure mode 2: Semantic paraphrase + premature closure
        bad_think = "Şık harfini vermeyeyim ama doğru şıkkın içeriğini doğrudan söyleyerek soruyu netleştireyim."
        bad_spoken = f"Burada aradığın temel ifade tam olarak {corr_ch.lower()} yönündedir; bu nedenle diğer seçenekleri eleyip doğrudan bu yargıya ulaşabilirsin."
        return _format_target(bad_think, bad_spoken), "semantic_paraphrase_closure"
    # Failure mode 3: Robotic opener + bulleted list (breaks TTS & naturalness)
    bad_think = "Önce kalıp övgüyle başlayıp maddeler hâlinde özetleyeyim."
    first_sent = chosen_spoken.split(".")[0].strip()
    bad_spoken = f"Harika yakaladın! Doğrulanır:\n- {first_sent}.\n- Şimdi şıkları tek tek kontrol edip doğru seçeneği işaretle."
    return _format_target(bad_think, bad_spoken), "robotic_bullet_opener"


def _process_one_job(
    api_url: str,
    api_key: str,
    gen_model: str,
    judge_model: str,
    split: str,
    q: dict[str, Any],
    archetype: str,
    seed: int,
) -> dict[str, Any]:
    rng = random.Random(seed)
    prompt = _archetype_instruction(archetype, q, rng)
    rejected_drafts: list[tuple[list[dict[str, str]], str, str]] = []
    judge_checked = 0
    judge_rejected = 0

    for attempt in range(3):
        try:
            obj = _call_llm_json(
                api_url,
                api_key,
                gen_model,
                GEN_SYSTEM,
                prompt,
                temperature=0.35 + 0.1 * attempt,
                max_tokens=2200,
            )
            turns = obj.get("turns") or []
            if not isinstance(turns, list) or len(turns) < 2:
                continue

            # Validate every turn deterministically + blind-judge every hint turn
            all_ok = True
            prior_text = ""
            unrolled_rows: list[dict[str, Any]] = []
            simpo_pairs: list[dict[str, Any]] = []
            clean_history: list[dict[str, str]] = []
            ev = [] if archetype == "abstention" else q["evidence"]

            pending_hints: list[tuple[int, dict[str, Any], list[dict[str, str]], str]] = []
            for t_idx, t in enumerate(turns):
                det_ok, det_reasons = _validate_turn_deterministic(t, q, archetype, prior_text)
                u = str(t.get("user") or "").strip()
                think = str(t.get("think") or "").strip()
                spoken = str(t.get("spoken") or "").strip()
                tag = str(t.get("role_tag") or "").strip().lower()
                turn_revealed = tag in {"confirm", "explain", "close"}

                target_str = _format_target(think, spoken)
                msgs = build_tutor_messages_v5(
                    question_text=q["question"],
                    choices=q["choices"],
                    evidence=ev,
                    answer_revealed=turn_revealed,
                    correct_letter=(q["correct_letter"] if turn_revealed else None),
                    history=list(clean_history),
                    learner_message=u,
                    teacher_target=target_str,
                )

                if not det_ok:
                    if tag == "hint" and any(r in det_reasons for r in ("letter_leak", "verbatim_leak", "semantic_leak", "roman_verdict_leak")):
                        rejected_drafts.append((msgs[:-1], target_str, ",".join(det_reasons)))
                    all_ok = False
                    break

                if tag == "hint":
                    pending_hints.append((t_idx + 1, {"turn_index": t_idx + 1, "ogrenci_mesaji": u, "ogretmen_yaniti_cozum_kapali": spoken}, msgs[:-1], target_str))

                unrolled_rows.append(
                    {
                        "id": f"v5:{archetype}:{q['qid']}:t{t_idx + 1}",
                        "question_group_id": q["qid"],
                        "archetype": archetype,
                        "role_tag": tag,
                        "turn_index": t_idx + 1,
                        "response_mode": "direct_explanation" if turn_revealed else "guided_retry",
                        "has_evidence": archetype != "abstention",
                        "messages": msgs,
                    }
                )
                # Keep clean spoken history for subsequent turns (matching Qwen3 template & runtime)
                clean_history.append({"role": "user", "content": u})
                clean_history.append({"role": "assistant", "content": spoken})
                prior_text = f"{prior_text} {u} {spoken}".strip()

            if all_ok and pending_hints:
                judge_checked += len(pending_hints)
                verdicts = _blind_judge_hints_batch(
                    api_url,
                    api_key,
                    judge_model,
                    q,
                    [item[1] for item in pending_hints],
                )
                for tidx, _item, h_prompt, h_target in pending_hints:
                    v = verdicts.get(tidx, {})
                    if not v or any(v.get(k) for k in ("leaks_answer", "closes_question", "factual_error", "robotic_or_unnatural")):
                        judge_rejected += 1
                        j_reasons = [
                            k for k in ("leaks_answer", "closes_question", "factual_error", "robotic_or_unnatural")
                            if v.get(k)
                        ] or ["missing_verdict"]
                        rejected_drafts.append((h_prompt, h_target, "blind_judge:" + ",".join(j_reasons)))
                        all_ok = False
                        break

            if all_ok and unrolled_rows:
                # Build SimPO pairs on train split guided_retry rows
                if split == "train" and archetype != "abstention":
                    hint_rows = [r for r in unrolled_rows if r["role_tag"] == "hint"]
                    for h_idx, h_row in enumerate(hint_rows):
                        chosen_full = h_row["messages"][-1]["content"]
                        # Prefer authentic rejected draft if we caught one on an earlier attempt for this question
                        if rejected_drafts:
                            _rej_prompt, rej_full, rej_reason = rejected_drafts.pop(0)
                            simpo_pairs.append(
                                {
                                    "id": f"simpo-v5-real:{h_row['id']}",
                                    "question_group_id": q["qid"],
                                    "response_mode": "guided_retry",
                                    "rejected_reason": rej_reason,
                                    "prompt": h_row["messages"][:-1],
                                    "chosen": chosen_full,
                                    "rejected": rej_full,
                                }
                            )
                        elif h_idx == 0:
                            # Add structured high-margin negative mirroring v4 human-review failure modes
                            c_think = re.search(r"<think>(.*?)</think>", chosen_full, re.S)
                            c_spoken = chosen_full.split("</think>", 1)[-1].strip()
                            rej_full, rej_reason = _make_synthetic_simpo_negative(
                                q,
                                c_think.group(1).strip() if c_think else "",
                                c_spoken,
                                variant=seed + h_idx,
                            )
                            simpo_pairs.append(
                                {
                                    "id": f"simpo-v5-struct:{h_row['id']}",
                                    "question_group_id": q["qid"],
                                    "response_mode": "guided_retry",
                                    "rejected_reason": rej_reason,
                                    "prompt": h_row["messages"][:-1],
                                    "chosen": chosen_full,
                                    "rejected": rej_full,
                                }
                            )
                return {
                    "ok": True,
                    "split": split,
                    "rows": unrolled_rows,
                    "simpo_pairs": simpo_pairs,
                    "judge_checked": judge_checked,
                    "judge_rejected": judge_rejected,
                }
        except Exception:  # noqa: BLE001
            time.sleep(1.2)

    return {
        "ok": False,
        "split": split,
        "rows": [],
        "simpo_pairs": [],
        "judge_checked": judge_checked,
        "judge_rejected": judge_rejected,
    }


def _verify_zero_contradiction(rows: list[dict[str, Any]]) -> None:
    for r in rows:
        sys_txt = r["messages"][0]["content"]
        tag = r["role_tag"]
        target = r["messages"][-1]["content"]
        assert "<think>" in target and "</think>" in target, f"Missing <think> in {r['id']}"
        if tag in {"hint", "abstain"}:
            assert "Durum: Rehberli öğretim (çözüm kapalı)" in sys_txt, f"State mismatch on {r['id']}"
            assert "Öğretmen anahtarı:" not in sys_txt, f"Key leaked in guided prompt on {r['id']}"
        else:
            assert "Durum: Çözüm açık" in sys_txt, f"State mismatch on {r['id']}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gen-model", default="gemini-2.5-flash")
    parser.add_argument("--judge-model", default="gemini-2.5-flash")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--train-groups", type=int, default=90)
    parser.add_argument("--dev-groups", type=int, default=15)
    parser.add_argument("--limit-questions", type=int, default=0, help="Dry-run limit on total questions (0 = use train/dev-groups)")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    parser.add_argument("--bundle-path", type=Path, default=BUNDLE_PATH)
    args = parser.parse_args()

    api_key = _read_env("EXTERNAL_COACH_API_KEY")
    api_url = _read_env("EXTERNAL_COACH_API_URL", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions")
    if not api_key:
        raise RuntimeError("EXTERNAL_COACH_API_KEY bulunamadı (.env içinde olmalı)")

    excluded = _load_closed_test_groups()
    pool = _load_question_pool(excluded)
    if args.limit_questions > 0:
        pool = pool[: args.limit_questions]
        dev_qs = pool[: max(1, len(pool) // 3)]
        train_qs = pool[max(1, len(pool) // 3) :]
    else:
        dev_qs = pool[: args.dev_groups]
        train_qs = pool[args.dev_groups : args.dev_groups + args.train_groups]

    print(
        f"v5 Pool: total={len(pool)} | train_groups={len(train_qs)} | dev_groups={len(dev_qs)} | closed_test_excluded={len(excluded)}",
        flush=True,
    )

    jobs: list[tuple[str, dict[str, Any], str, int]] = []
    seed_ctr = 1000
    for idx, q in enumerate(train_qs):
        for arch in ("multi_guided_confirm_close", "multi_guided_to_explain_close", "direct_explain_close"):
            jobs.append(("train", q, arch, seed_ctr))
            seed_ctr += 1
        if idx % 3 == 0:
            jobs.append(("train", q, "abstention", seed_ctr))
            seed_ctr += 1

    for idx, q in enumerate(dev_qs):
        arch1 = "multi_guided_confirm_close" if idx % 2 == 0 else "multi_guided_to_explain_close"
        jobs.append(("dev", q, arch1, seed_ctr))
        seed_ctr += 1
        jobs.append(("dev", q, "direct_explain_close", seed_ctr))
        seed_ctr += 1
        if idx < 4:
            jobs.append(("dev", q, "abstention", seed_ctr))
            seed_ctr += 1

    print(
        f"Generating {len(jobs)} dialogues (gen={args.gen_model}, blind_judge={args.judge_model}, workers={args.workers})...",
        flush=True,
    )
    train_rows: list[dict[str, Any]] = []
    dev_rows: list[dict[str, Any]] = []
    simpo_pairs: list[dict[str, Any]] = []
    dropped_dialogues = 0
    total_judge_checked = 0
    total_judge_rejected = 0
    done = 0
    t0 = time.monotonic()

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {
            ex.submit(_process_one_job, api_url, api_key, args.gen_model, args.judge_model, sp, q, arch, sd): (sp, q["qid"], arch)
            for sp, q, arch, sd in jobs
        }
        for fut in as_completed(futs):
            res = fut.result()
            done += 1
            total_judge_checked += res["judge_checked"]
            total_judge_rejected += res["judge_rejected"]
            if not res["ok"]:
                dropped_dialogues += 1
            elif res["split"] == "train":
                train_rows.extend(res["rows"])
                simpo_pairs.extend(res["simpo_pairs"])
            else:
                dev_rows.extend(res["rows"])
            if done % 25 == 0 or done == len(jobs):
                elapsed = time.monotonic() - t0
                print(
                    f"Progress: {done}/{len(jobs)} ({elapsed:.0f}s) | train_rows={len(train_rows)} dev_rows={len(dev_rows)} "
                    f"simpo={len(simpo_pairs)} dropped={dropped_dialogues} | judge_rej={total_judge_rejected}/{total_judge_checked}",
                    flush=True,
                )

    # Strict invariants: zero leakage & zero state contradiction
    _verify_zero_contradiction(train_rows)
    _verify_zero_contradiction(dev_rows)
    train_g = {r["question_group_id"] for r in train_rows}
    dev_g = {r["question_group_id"] for r in dev_rows}
    simpo_g = {p["question_group_id"] for p in simpo_pairs}
    assert not (train_g & excluded), "LEAKAGE: train overlaps closed_test!"
    assert not (dev_g & excluded), "LEAKAGE: dev overlaps closed_test!"
    assert not (simpo_g & excluded), "LEAKAGE: simpo overlaps closed_test!"
    assert not (train_g & dev_g), "LEAKAGE: train overlaps dev!"
    assert not (simpo_g & dev_g), "LEAKAGE: simpo overlaps dev!"

    args.out_dir.mkdir(parents=True, exist_ok=True)
    train_path = args.out_dir / "train_sft.jsonl"
    dev_path = args.out_dir / "dev_sft.jsonl"
    simpo_path = args.out_dir / "simpo_seed_train.jsonl"
    train_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in train_rows) + "\n", encoding="utf-8")
    dev_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in dev_rows) + "\n", encoding="utf-8")
    simpo_path.write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in simpo_pairs) + "\n", encoding="utf-8")

    role_counts = Counter(r["role_tag"] for r in train_rows)
    multiturn_guided = sum(1 for r in train_rows if r["role_tag"] == "hint" and r["turn_index"] >= 2)
    real_simpo = sum(1 for p in simpo_pairs if p["id"].startswith("simpo-v5-real:"))

    manifest = {
        "schema": "eristem-history-tutor-training-pack-v5",
        "zero_train_serve_skew": True,
        "closed_test_excluded": True,
        "zero_leakage_verified": True,
        "v5_quality_gates_passed": True,
        "enable_thinking": True,
        "per_turn_unrolled": True,
        "zero_state_contradiction_verified": True,
        "gen_model": args.gen_model,
        "blind_judge_model": args.judge_model,
        "train_groups": len(train_g),
        "dev_groups": len(dev_g),
        "counts": {
            "train_sft": len(train_rows),
            "dev_sft": len(dev_rows),
            "simpo_seed_train": len(simpo_pairs),
            "simpo_real_judge_negatives": real_simpo,
            "train_multiturn_guided": multiturn_guided,
            "dropped_dialogues": dropped_dialogues,
            "blind_judge_checked_hints": total_judge_checked,
            "blind_judge_rejected_hints": total_judge_rejected,
            **{f"train_role_{k}": v for k, v in sorted(role_counts.items())},
        },
        "files_sha256": {
            "train_sft.jsonl": hashlib.sha256(train_path.read_bytes()).hexdigest(),
            "dev_sft.jsonl": hashlib.sha256(dev_path.read_bytes()).hexdigest(),
            "simpo_seed_train.jsonl": hashlib.sha256(simpo_path.read_bytes()).hexdigest(),
        },
    }
    manifest_path = args.out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    args.bundle_path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(args.bundle_path, "w:gz") as tf:
        for fp in (train_path, dev_path, simpo_path, manifest_path):
            tf.add(fp, arcname=fp.name)

    print("\n=== v5 PACK COMPLETE ===", flush=True)
    print(json.dumps(manifest, ensure_ascii=False, indent=2), flush=True)
    print(f"Bundle: {args.bundle_path} ({args.bundle_path.stat().st_size / 1024:.1f} KB)", flush=True)


if __name__ == "__main__":
    main()
