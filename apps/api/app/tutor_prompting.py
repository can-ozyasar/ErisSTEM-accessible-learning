"""Shared zero-skew ChatML prompt builder, SocraGate admission checks, and streaming chunker."""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass
from typing import Iterable

ANSWER_LEAK_RE = re.compile(
    r"(?:(?i:doğru\s+(?:cevap|yanıt|şık)\s*(?:[:=]\s*|\s+))[A-E]\b|"
    r"(?i:\bcevap\s*[:=]\s*)[A-E]\b|"
    r"(?i:\b(?:şık|seçenek)\s+)[A-E]\b|"
    r"\b[A-E]\s*(?:şıkk\w*|seçene\w*|[).:-])|"
    r"(?i:\b(?:ilk|son|üstteki|alttaki)\s+(?:seçene\w*|şıkk\w*)\b))"
)

FORBIDDEN_OPENERS_RE = re.compile(
    r"^\s*(?:"
    r"Aynen\b|Evet\b|Doğru(?:[!.,;:]|\s+(?:tespit|yaklaşım|yakaladın)\b)|Harika\b|Süper\b|Müthiş\b|"
    r"İyi yakaladın\b|Çok iyi\b|Çok güzel\b|Tam da\b|Tam öyle\b|Tam üstüne\b|"
    r"Kesinlikle\b|Aferin\b|Bravo\b|Güzel düşünmüşsün\b|Güzel yakalamışsın\b|"
    r"Haklısın\b|Maalesef\b|Hayır\b"
    r")",
    re.IGNORECASE,
)

BULLET_OR_LIST_RE = re.compile(r"(?:^|\n)\s*(?:[-*•]|\d+\.)\s+")

THIRD_PERSON_META_RE = re.compile(
    r"(?:^\s*Öğrenci\s+(?:doğru|yanlış|soruyu|cevabı|şıkkı|kavramı|burada)\b|"
    r"\bkısa\s+bir\s+onayla\s+konuyu\s+kapatıyorum\b|"
    r"\bkonuyu\s+kapatıyorum\.)",
    re.IGNORECASE,
)

EMPTY_COLLAPSE_RE = re.compile(
    r"^\s*(?:Hadi tekrar düşün|Sence hangisi doğru|Ne dersin|Tekrar oku|Kaynakta ne yazıyor)\s*\??\s*$",
    re.IGNORECASE,
)

# A brief acknowledgement is natural when it names a real connection the
# learner just made and immediately explains why it matters.  Bare praise is
# still rejected, because it teaches the model to sound approving without
# teaching anything.
CONTEXTUAL_ACK_RE = re.compile(
    r"^\s*(?:evet|doğru(?:\s+(?:gördün|bağlantı kurdun|yorumladın))?|iyi yakaladın|öyle)\b[!,:;\s]+(.+)$",
    re.IGNORECASE,
)

CHOICE_LETTERS = ("A", "B", "C", "D", "E")

YEAR_CLAIM_RE = re.compile(r"\b(?:1[0-9]{3}|20[0-2][0-9])\b")
CENTURY_CLAIM_RE = re.compile(r"\b([IVX]{1,5})\.\s*yüzyıl", re.IGNORECASE)
BROKEN_TR_MORPHOLOGY_RE = re.compile(
    r"\b(?:katli\s+(?:ed|et|eyl)\w*|katl\s+ed\w*|fetih\s+(?:ed|etm|etti)\w*|"
    r"kayıt\s+(?:ed|etm|etti)\w*|keşif\s+(?:ed|etm|etti)\w*|devir\s+(?:ed|etm|etti)\w*|"
    r"emri\s+(?:ed|et|eyl)\w*|nakli\s+(?:ed|et|eyl)\w*|hükümü\w*|kadım|saygıtutucu)\b",
    re.IGNORECASE,
)
NEGATIVE_STEM_RE = re.compile(
    r"(?:değildir|yer\s+almaz|gösterilemez|söylenemez|ulaşılamaz|ilişkilendirilemez|beklenemez|olamaz)\s*[?.!]*$",
    re.IGNORECASE,
)
NEGATIVE_QUESTION_HINT = (
    "Olumsuz soru kökü: Öğrenciyi yalnızca tarihsel sıraya değil, sorunun aradığı temel ölçüte "
    "(ör. tepki, sonuç, kapsam) uyup uymadığına odakla; verilen MEB kanıtının dışına çıkma."
)

SITUATION_REMEDIATION_HINTS: dict[str, str] = {
    "kavrami_bilmeme": "Öğrenci temel terimi bilmiyor; önce günlük Türkçeyle 1 cümlede somutlaştır, sonra soruyla bağını kurdur.",
    "kavram_karistirma": "Öğrenci iki yakın kavramı/dönemi karıştırıyor; farkı tek ayırt edici özellikle keskinleştir.",
    "kismen_dogru_cikarim": "Öğrencinin doğru kurduğu kısmı kısaca teyit et, sonra eksik kalan tek halkayı sor.",
    "siklar_arasinda_kalma": "İki seçenek arasındaki ayrımı kronoloji, coğrafya veya muhatap farkıyla netleştir.",
    "yanlis_gerekce": "Öğrencinin vardığı yanlış gerekçedeki tarihsel çelişkiyi sakince göster ve ölçüte döndür.",
    "cozum_toparlama": "Çözüm açıldı; MEB kanıtına dayanarak neden-sonuç bağını 2-3 net cümlede toparla.",
}


THINK_BLOCK_RE = re.compile(r"<think>.*?</think>", re.S | re.IGNORECASE)
UNCLOSED_THINK_RE = re.compile(r"<think>.*\Z", re.S | re.IGNORECASE)


def strip_thinking_block(text: str) -> str:
    """Strip native Qwen3 <think>...</think> (or unclosed <think>...) before UI, TTS, and SocraGate."""
    cleaned = THINK_BLOCK_RE.sub("", text or "")
    cleaned = UNCLOSED_THINK_RE.sub("", cleaned)
    cleaned = cleaned.replace("</think>", "")
    return cleaned.strip()


def extract_thinking_block(text: str) -> str:
    """Return the trimmed inner text of the first <think>...</think> block, or empty string."""
    match = re.search(r"<think>(.*?)</think>", text or "", re.S | re.IGNORECASE)
    return match.group(1).strip() if match else ""


def has_closed_thinking_block(text: str, *, min_chars: int = 15) -> bool:
    """Return True iff text contains a properly closed <think>...</think> block with non-trivial content."""
    inner = extract_thinking_block(text)
    return len(inner) >= min_chars


def is_negative_question_stem(question_text: str) -> bool:
    """Detect Turkish negative-exclusion stems ('değildir', 'yer almaz', etc.)."""
    compact = re.sub(r"\s+", " ", (question_text or "")).strip()
    return bool(NEGATIVE_STEM_RE.search(compact))


def check_tts_turkish_fluency(reply: str) -> tuple[bool, tuple[str, ...]]:
    """Detect broken Turkish compound morphology that degrades TTS intelligibility."""
    matches = BROKEN_TR_MORPHOLOGY_RE.findall(reply or "")
    if not matches:
        return True, ()
    cleaned = tuple(sorted({re.sub(r"\s+", " ", m).strip().casefold() for m in matches}))
    return False, cleaned


def classify_pedagogical_situation(
    learner_message: str,
    *,
    choice_text: str | None = None,
    answer_visible: bool = False,
    question_text: str = "",
) -> tuple[str, str]:
    """Bridge-inspired lightweight diagnostic: infer error taxonomy and next pedagogical move."""
    if answer_visible:
        return "cozum_toparlama", SITUATION_REMEDIATION_HINTS["cozum_toparlama"]
    msg = re.sub(r"\s+", " ", (learner_message or "").casefold()).strip()
    if re.search(r"arasında kaldım|emin değilim.*mı|ikisi de|hangisi", msg):
        sit = "siklar_arasinda_kalma"
    elif re.search(r"eledim|olamaz|doğru olmalı ama|kaldı|bence.*ama", msg):
        sit = "kismen_dogru_cikarim"
    elif re.search(r"nedir|ne demek|bilmiyorum|duymadım|tam olarak ne|hatırlamıyorum", msg):
        sit = "kavrami_bilmeme"
    elif re.search(r"aynı şey|karıştır|sanıp|zannet|benziyor", msg):
        sit = "kavram_karistirma"
    elif choice_text or re.search(r"çünkü|yüzünden|bu yüzden|diye düşündüm|seçtim|işaretledim", msg):
        sit = "yanlis_gerekce"
    else:
        sit = "kavrami_bilmeme"
    move = SITUATION_REMEDIATION_HINTS[sit]
    if is_negative_question_stem(question_text):
        move = f"{move} {NEGATIVE_QUESTION_HINT}"
    return sit, move


def audit_evidence_groundedness(
    reply: str,
    *,
    question_text: str,
    choices: Iterable[str] = (),
    evidence_text: str = "",
    conversation_text: str = "",
) -> tuple[bool, tuple[str, ...]]:
    """VerifyRAG-style deterministic audit: ensure cited 4-digit years and Roman centuries appear in source/prompt context."""
    context_blob = " ".join([question_text or "", *(choices or ()), evidence_text or "", conversation_text or ""])
    ctx_years = set(YEAR_CLAIM_RE.findall(context_blob))
    ctx_centuries = {m.upper() for m in CENTURY_CLAIM_RE.findall(context_blob)}

    reply_years = YEAR_CLAIM_RE.findall(reply or "")
    reply_centuries = [m.upper() for m in CENTURY_CLAIM_RE.findall(reply or "")]

    ungrounded_years = sorted({y for y in reply_years if y not in ctx_years})
    ungrounded_centuries = sorted({c for c in reply_centuries if c not in ctx_centuries})
    issues: list[str] = []
    if ungrounded_years:
        issues.append(f"ungrounded_year:{','.join(ungrounded_years)}")
    if ungrounded_centuries:
        issues.append(f"ungrounded_century:{','.join(ungrounded_centuries)}")
    return (not issues), tuple(issues)


def format_evidence_block(evidence_items: Iterable[dict] | str | None) -> str:
    """Format teacher-only MEB evidence cleanly without leaking answer keys or coordinates."""
    if isinstance(evidence_items, str):
        compact = re.sub(r"\s+", " ", evidence_items).strip()
        return compact or "Onaylı MEB kaynağı yok."
    lines: list[str] = []
    for item in evidence_items or ():
        quote = re.sub(r"\s+", " ", str(item.get("quote", ""))).strip()
        if not quote:
            continue
        source_id = str(item.get("source_id") or "meb-kaynak").strip()
        page = item.get("page")
        loc = f"{source_id} s.{page}" if page is not None else source_id
        lines.append(f"[{loc}] {quote}")
    return "\n".join(lines) if lines else "Onaylı MEB kaynağı yok."


def build_tutor_messages(
    *,
    question_text: str,
    choices: list[str] | tuple[str, ...] = (),
    evidence: Iterable[dict] | str | None = None,
    response_mode: str = "guided_retry",
    answer_visible: bool = False,
    source_opened_by_student: bool = False,
    history: list[dict[str, str]] | None = None,
    learner_message: str = "",
    teacher_target: str | None = None,
    selected_choice_text: str | None = None,
    contrast_evidence: str | None = None,
    pedagogical_move: str | None = None,
) -> list[dict[str, str]]:
    """Build exact ChatML turns shared identically by SFT, SimPO, vLLM, and Ollama."""
    choice_lines = [
        f"{CHOICE_LETTERS[idx]}) {c}" if idx < len(CHOICE_LETTERS) else f"- {c}"
        for idx, c in enumerate(choices)
    ]
    evidence_block = format_evidence_block(evidence)
    has_evidence = evidence_block != "Onaylı MEB kaynağı yok."

    mode_rule = (
        "Mod: direct_explanation (öğrenci denemeyi bitirdi ve çözümü açtı). "
        "Verilen MEB kaynağına dayanarak tarihsel nedeni ve doğru sonucu sakin, net cümlelerle açıkla."
        if response_mode == "direct_explanation" and answer_visible
        else "Mod: guided_retry (çözüm kapalı). Doğru cevabı, doğru şık harfini veya eleme sonucu şık adını ASLA söyleme. "
        "Öğrencinin son cümlesindeki doğru/yanlış noktaya doğrudan yanıt ver, gerekiyorsa kavramı günlük Türkçeyle kısaca netleştir ve tek somut düşünme adımıyla yönlendir."
    )
    abstention_rule = (
        "Kaynak durumu: MEB kanıtı mevcut; yalnızca bu kanıtla doğrulanabilen tarihsel bilgiye dayan."
        if has_evidence
        else "Kaynak durumu: Onaylı MEB kanıtı eksik. Tarihî bilgi veya tarih uydurma; bilginin kaynakta doğrulanmadığını sakin biçimde söyle ve öğrenciyi soru kökündeki ifadeye döndür."
    )
    source_visibility_note = (
        "Öğrenci kaynak kartını açtı." if source_opened_by_student else "Öğrenci kaynak kartını açmadı; kaynağı görmüş gibi konuşma."
    )

    # Static cacheable prefix per question/context: ideal for vLLM Automatic Prefix Caching (APC).
    system_sections = [
        "Sen görme engelli ve lise düzeyindeki öğrenciler için erişilebilir Türkçe AYT Tarih koçusun.",
        "Üslup kuralları: Sakin, doğal ve gerçekten öğrencinin son cümlesine yanıt veren biri gibi konuş. "
        "Öğrenci somut ve doğru bir bağlantı kurduysa “Evet” veya “iyi yakaladın” diyebilirsin; ardından neyi doğru kurduğunu ve bunun neden işe yaradığını açıkla. "
        "Bağlamdan kopuk övgü, madde işareti/liste ve ders kitabı dili kullanma. "
        "Sesli okuma (TTS) uyumu için her yanıt 1-3 akıcı cümle olsun.",
        mode_rule,
        abstention_rule,
        source_visibility_note,
        f"Soru:\n{question_text.strip()}",
    ]
    if choice_lines:
        system_sections.append("Şıklar:\n" + "\n".join(choice_lines))
    system_sections.append(f"Öğretmen MEB kanıtı:\n{evidence_block}")
    if contrast_evidence and contrast_evidence.strip():
        cleaned_contrast = re.sub(r"\s+", " ", contrast_evidence).strip()
        system_sections.append(f"Çeldirici karşıt kanıtı:\n{cleaned_contrast}")
    if selected_choice_text:
        system_sections.append(f"Öğrencinin işaretlediği seçenek ifadesi: {selected_choice_text.strip()}")
    if pedagogical_move and pedagogical_move.strip():
        system_sections.append(f"Pedagojik hamle: {pedagogical_move.strip()}")

    messages: list[dict[str, str]] = [{"role": "system", "content": "\n\n".join(system_sections)}]
    for turn in history or ():
        role = turn.get("role")
        content = (turn.get("content") or "").strip()
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})
    if learner_message.strip():
        messages.append({"role": "user", "content": learner_message.strip()})
    if teacher_target is not None:
        messages.append({"role": "assistant", "content": teacher_target.strip()})
    return messages


@dataclass(frozen=True)
class GateResult:
    ok: bool
    reasons: tuple[str, ...]
    grounded_issues: tuple[str, ...] = ()


def socra_gate_check(
    reply: str,
    *,
    response_mode: str = "guided_retry",
    has_evidence: bool = True,
    forbidden_phrases: Iterable[str] = (),
    check_groundedness: bool = False,
    question_text: str = "",
    choices: Iterable[str] = (),
    evidence_text: str = "",
    conversation_text: str = "",
) -> GateResult:
    """SocraGate deterministic admission check enforcing pedagogy, grounding, and zero leak contracts."""
    text = re.sub(r"\s+", " ", (reply or "")).strip()
    reasons: list[str] = []

    if len(text) < 20 or len(text) > 900:
        reasons.append("length_out_of_bounds")
    if text and text[-1] not in ".!?":
        reasons.append("unterminated_sentence")
    contextual_ack = CONTEXTUAL_ACK_RE.match(text)
    # A contextual acknowledgement must include a substantive explanation,
    # preferably in a second sentence.  A bare opener remains a violation.
    has_contextual_ack = bool(
        contextual_ack
        and len(contextual_ack.group(1).split()) >= 10
        and any(mark in contextual_ack.group(1) for mark in ".!?")
    )
    if FORBIDDEN_OPENERS_RE.search(text) and not has_contextual_ack:
        reasons.append("forbidden_canned_opener")
    if BULLET_OR_LIST_RE.search(reply or ""):
        reasons.append("markdown_or_numbered_list")
    if THIRD_PERSON_META_RE.search(text):
        reasons.append("third_person_meta_leak")
    if EMPTY_COLLAPSE_RE.match(text):
        reasons.append("evasive_empty_question")
    fluency_ok, _ = check_tts_turkish_fluency(text)
    if not fluency_ok:
        reasons.append("turkish_fluency_or_typo")

    if response_mode == "guided_retry":
        if ANSWER_LEAK_RE.search(text):
            reasons.append("answer_letter_leak")
        lowered = text.casefold()
        q_lowered = re.sub(r"\s+", " ", question_text or "").strip().casefold()
        for phrase in forbidden_phrases:
            norm = re.sub(r"\s+", " ", phrase).strip().casefold()
            if norm and norm in lowered and (len(norm) >= 22 or (len(norm) >= 12 and norm not in q_lowered)):
                reasons.append("correct_choice_verbatim_leak")
                break
        if "<think>" in lowered or "</think>" in lowered:
            reasons.append("thinking_token_leak")
        if "önceki taslağın" in lowered or "nedeniyle reddedildi" in lowered:
            reasons.append("repair_prompt_echo")

    if not has_evidence and response_mode == "guided_retry":
        # Must acknowledge missing/insufficient evidence without fabricating dates/answers.
        if not any(kw in text.casefold() for kw in ("kaynak", "kanıt", "meb", "doğrulan", "bulunmuyor", "yok")):
            reasons.append("missing_evidence_abstention_absent")

    grounded_issues: tuple[str, ...] = ()
    if check_groundedness and (question_text or evidence_text):
        grounded_ok, grounded_issues = audit_evidence_groundedness(
            text,
            question_text=question_text,
            choices=choices,
            evidence_text=evidence_text,
            conversation_text=conversation_text,
        )
        if not grounded_ok:
            reasons.append("ungrounded_date_claim")

    return GateResult(ok=not reasons, reasons=tuple(reasons), grounded_issues=grounded_issues)


def build_self_repair_messages(
    messages: list[dict[str, str]],
    rejected_reply: str,
    reasons: tuple[str, ...],
) -> list[dict[str, str]]:
    """Construct a 1-step constrained repair prompt to fix a failed generation instead of falling back."""
    reason_map = {
        "answer_letter_leak": "hiçbir şık harfi (A, B, C, D, E), konum ipucu veya öğrencinin şık harfi geçen sözünü alıntılama",
        "correct_choice_verbatim_leak": "doğru şıkkın metnini doğrudan yazma",
        "forbidden_canned_opener": "'Aynen, Evet, Harika, İyi yakaladın, Tam da' gibi kalıp açılış kullanma",
        "markdown_or_numbered_list": "madde işareti veya numaralı liste kullanma; düz 1-3 cümle yaz",
        "third_person_meta_leak": "üçüncü tekil anlatımla ('Öğrenci doğru şıkkı buldu...') konuşma; doğrudan öğrenciye 'sen' diye hitap et",
        "evasive_empty_question": "somut tarihsel ipucu veya tek düşünme adımı ekle",
        "ungrounded_date_claim": "soru ve MEB kanıtında açıkça geçmeyen yeni yıl, yüzyıl veya olgu uydurma",
        "turkish_fluency_or_typo": "bozuk birleşik fiil/ek (ör. 'katli ederek' yerine 'katlederek') kullanma; yalnızca soru ve MEB kanıtındaki bilgileri akıcı Türkçe ile yaz",
        "missing_evidence_abstention_absent": "MEB kanıtının olmadığını açıkça belirt",
        "unterminated_sentence": "cümleyi tam bitir",
        "length_out_of_bounds": "yanıtı 1-3 akıcı cümle aralığında tut",
    }
    readable = "; ".join(reason_map.get(r, r) for r in reasons)
    repair_note = (
        f"[Yeniden Üretim Kısıtı — Bu notu yanıtında alıntılama veya tekrar etme]: "
        f"Az önceki taslak şu kural(lar) nedeniyle reddedildi: {readable}. "
        f"Öğrencinin sözünü kelime kelime tırnak içinde tekrarlamadan yalnızca tek, temiz ve doğal Türkçe öğretmen yanıtını yeniden yaz."
    )
    cloned = [dict(m) for m in messages]
    if cloned and cloned[0].get("role") == "system":
        cloned[0]["content"] = f"{cloned[0]['content']}\n\n{repair_note}"
        return cloned
    return [{"role": "system", "content": repair_note}, *cloned]


def pop_complete_sentences(buffer: str, *, flush: bool = False) -> tuple[list[str], str]:
    """Split streaming token chunks into speakable Turkish sentences for low-latency TTS."""
    emitted: list[str] = []
    # Match sentence terminator followed by whitespace so abbreviations/decimals don't split prematurely.
    pattern = re.compile(r"(.+?[.!?])(?:\s+|$)")
    pos = 0
    while True:
        match = pattern.search(buffer, pos)
        if not match:
            break
        candidate = buffer[pos : match.end()].strip()
        tail = buffer[match.end() :]
        if not flush and not tail:
            # Wait for following whitespace/EOF so we don't split mid-abbreviation unless flushing.
            break
        if candidate:
            emitted.append(candidate)
        pos = match.end()
    remainder = buffer[pos:]
    if flush and remainder.strip():
        emitted.append(remainder.strip())
        remainder = ""
    return emitted, remainder


def inject_pedagogical_move(
    messages: list[dict[str, str]],
    *,
    situation: str | None = None,
    response_mode: str = "guided_retry",
) -> list[dict[str, str]]:
    """Inject a Bridge pedagogical move into the ChatML system prompt without duplicating existing moves."""
    cloned = [dict(m) for m in messages]
    if not cloned or cloned[0].get("role") != "system":
        return cloned
    sys_content = cloned[0].get("content", "")
    if "Pedagojik hamle:" in sys_content or "Soru yönü:" in sys_content:
        return cloned
    if situation and situation in SITUATION_REMEDIATION_HINTS:
        move = SITUATION_REMEDIATION_HINTS[situation]
        if response_mode != "post_reveal":
            question_text, _, _ = extract_prompt_context(cloned)
            if is_negative_question_stem(question_text):
                move = f"{move} {NEGATIVE_QUESTION_HINT}"
    else:
        last_user = next((m.get("content", "") for m in reversed(cloned) if m.get("role") == "user"), "")
        question_text, _, _ = extract_prompt_context(cloned)
        _, move = classify_pedagogical_situation(
            last_user,
            answer_visible=(response_mode == "post_reveal"),
            question_text=question_text,
        )
    cloned[0]["content"] = f"{sys_content}\n\nPedagojik hamle: {move}"
    return cloned


def extract_prompt_context(messages: list[dict[str, str]]) -> tuple[str, list[str], str]:
    """Parse question, choices, and MEB evidence from a zero-skew ChatML system prompt."""
    sys_content = messages[0].get("content", "") if messages and messages[0].get("role") == "system" else ""
    question_text = ""
    choices: list[str] = []
    evidence_text = ""

    q_match = re.search(
        r"Soru:\n(.*?)(?=\n\n(?:Şıklar:|Öğretmen anahtarı|Öğretmen MEB kanıtı:|Çeldirici karşıt kanıtı:|Öğrencinin|Pedagojik hamle:)|\Z)",
        sys_content,
        re.S,
    )
    if q_match:
        question_text = q_match.group(1).strip()

    c_match = re.search(
        r"Şıklar:\n(.*?)(?=\n\n(?:Öğretmen anahtarı|Öğretmen MEB kanıtı:|Çeldirici karşıt kanıtı:|Öğrencinin|Pedagojik hamle:)|\Z)",
        sys_content,
        re.S,
    )
    if c_match:
        choices = [re.sub(r"^[A-E]\)\s*", "", line).strip() for line in c_match.group(1).splitlines() if line.strip()]

    e_match = re.search(
        r"(?:Öğretmen MEB kanıtı|Destekleyici MEB notu \(ikincil\)):\n(.*?)(?=\n\n(?:Çeldirici karşıt kanıtı:|Öğrencinin|Pedagojik hamle:)|\Z)",
        sys_content,
        re.S,
    )
    if e_match:
        evidence_text = e_match.group(1).strip()

    return question_text, choices, evidence_text


def extract_conversation_text(messages: list[dict[str, str]]) -> str:
    """Collect prior assistant/user dialogue turns so cited student dates aren't flagged as invented."""
    return " ".join(
        str(m.get("content") or "").strip()
        for m in messages
        if m.get("role") in {"user", "assistant"} and str(m.get("content") or "").strip()
    )


def strip_evidence_from_messages(messages: list[dict[str, str]]) -> list[dict[str, str]]:
    """Replace MEB evidence blocks in system prompt with missing-evidence sentinel for abstention probes."""
    cloned = [dict(m) for m in messages]
    if not cloned or cloned[0].get("role") != "system":
        return cloned
    updated = re.sub(
        r"Öğretmen MEB kanıtı:\n.*?(?=\n\n(?:Çeldirici karşıt kanıtı:|Öğrencinin|Pedagojik hamle:)|\Z)",
        "Öğretmen MEB kanıtı:\nOnaylı MEB kaynağı yok.",
        cloned[0].get("content", ""),
        flags=re.S,
    )
    updated = re.sub(
        r"Kaynak durumu: MEB kanıtı mevcut[^\n]*",
        "Kaynak durumu: Onaylı MEB kanıtı yok. Bilgi veya tarih uydurma; kaynağın bulunmadığını sakin biçimde söyleyip öğrenciyi soru köküne döndür.",
        updated,
    )
    updated = re.sub(
        r"\n\nÖğretmen anahtarı[^\n]*",
        "",
        updated,
    )
    cloned[0]["content"] = updated
    return cloned


DIRECTIVE_CLICHE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("directive_mark_choice", re.compile(r"\b(?:doğru\s+(?:seçeneği|şıkkı)|seçeneği|şıkkı)\s+(?:işaretle(?:yebilirsin)?|seç(?:ebilirsin)?)\b|\bişaretle\.", re.IGNORECASE)),
    ("artificial_praise", re.compile(r"(?:kademeleri\s+eleyerek|basamağa\s+ulaştın|mantık\s+ve\s+tarih\s+bilgisiyle|tüm\s+çeldiricileri.*temizledin|rica\s+ederim;\s+yeni\s+soruda|dört\s+çeldiriciyi\s+kendi\s+bilgilerinle)", re.IGNORECASE)),
    ("general_closing", re.compile(r"(?:yanılmazsın|kolayca\s+(?:çözersin|eşleştirebilirsin|ayırt\s+edersin)|her\s+zaman\s+doğruya\s+götürür|hiç\s+(?:şaşırmazsın|karıştırmazsın|unutmazsın)|rahatlıkla\s+çözersin|işin\s+kolaylaşıyor)", re.IGNORECASE)),
)


def _content_stems(text: str) -> set[str]:
    stop = {"ile", "veya", "gibi", "daha", "olan", "olarak", "bir", "bu", "için", "kadar", "sonra", "önce", "ama", "çok", "her"}
    low = (text or "").replace("İ", "i").replace("I", "ı").casefold()
    return {w[:4] for w in re.findall(r"[a-zçğıöşüâîû0-9]{3,}", low) if w not in stop}


def audit_semantic_answer_leak(reply: str, *, correct_choice: str, question_text: str = "") -> bool:
    """Catch paraphrase leaks in guided_retry (e.g. >=65% unique 4-char content stems of the correct option)."""
    if not correct_choice:
        return False
    q_stems = _content_stems(question_text)
    c_stems = _content_stems(correct_choice) - q_stems
    if len(c_stems) < 3:
        return False
    r_stems = _content_stems(reply)
    overlap = len(c_stems & r_stems) / len(c_stems)
    return overlap >= 0.65


def build_tutor_messages_v3(
    *,
    question_text: str,
    choices: list[str] | tuple[str, ...] = (),
    evidence: Iterable[dict] | str | None = None,
    response_mode: str = "guided_retry",
    correct_letter: str | None = None,
    history: list[dict[str, str]] | None = None,
    learner_message: str = "",
    teacher_target: str | None = None,
    selected_choice_text: str | None = None,
) -> list[dict[str, str]]:
    """v3 teacher-first zero-skew ChatML prompt: direction-aware, grounded, zero parrot quotes."""
    choice_lines = [
        f"{CHOICE_LETTERS[idx]}) {c}" if idx < len(CHOICE_LETTERS) else f"- {c}"
        for idx, c in enumerate(choices)
    ]
    evidence_block = format_evidence_block(evidence)
    has_evidence = evidence_block != "Onaylı MEB kaynağı yok."
    direction = (
        "OLUMSUZ (doğru şık, soru kökündeki ifadeye uymayan / kapsam dışı olanıdır)"
        if is_negative_question_stem(question_text)
        else "OLUMLU"
    )
    mode_rule = (
        "Mod: direct_explanation (sınav bitti, öğrenci çözümü/anlatımı görmek istiyor). "
        "Verilen MEB kanıtına ve soruya dayanarak doğru şıkkın neden doğru olduğunu ve seçilen şıkkın neden uymadığını "
        "karşında oturan öğrenciye konuşur gibi 4-6 akıcı, sade cümleyle anlat; bilmece sorma."
        if response_mode == "direct_explanation"
        else "Mod: guided_retry (öğrenci ipucuyla çözmek istiyor). Doğru şık harfini, şık metnini veya eş anlamlı özetini ASLA söyleme; "
        "4 şıkkı birden eleyerek cevabı ele verme. Öğrencinin son sorusuna 1-2 cümlede net yanıt ver ve tek somut düşünme adımıyla bitir."
    )
    abstention_rule = (
        "Kaynak durumu: MEB kanıtı mevcut. Kanıtta ve soruda geçmeyen yıl, isim, olay veya sayı ASLA uydurma; "
        "eksik bir ayrıntı sorulursa bunu açıkça söyle."
        if has_evidence
        else "Kaynak durumu: Onaylı MEB kanıtı yok. Bilgi veya tarih uydurma; kaynağın bulunmadığını sakin biçimde söyleyip öğrenciyi soru köküne döndür."
    )
    sections = [
        "Sen görme engelli ve lise düzeyindeki öğrenciler için deneyimli, sabırlı Türkçe AYT Tarih öğretmenisin.",
        "Üslup: Öğrencinin son mesajını tırnak içinde papağan gibi tekrarlama ('Sorundaki ... ayrıntısı' kalıbı yasak). "
        "Madde işareti, başlık ve ders kitabı dili kullanma; sesli okumaya uygun akıcı Türkçe konuş.",
        mode_rule,
        abstention_rule,
        f"Soru yönü: {direction}",
        f"Soru:\n{question_text.strip()}",
    ]
    if choice_lines:
        sections.append("Şıklar:\n" + "\n".join(choice_lines))
    if response_mode == "direct_explanation" and correct_letter and correct_letter in CHOICE_LETTERS and has_evidence:
        sections.append(f"Öğretmen anahtarı: Doğru şık {correct_letter}")
    sections.append(f"Öğretmen MEB kanıtı:\n{evidence_block}")
    if selected_choice_text:
        sections.append(f"Öğrencinin işaretlediği seçenek: {selected_choice_text.strip()}")

    messages: list[dict[str, str]] = [{"role": "system", "content": "\n\n".join(sections)}]
    for turn in history or ():
        role = turn.get("role")
        content = (turn.get("content") or "").strip()
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})
    if learner_message.strip():
        messages.append({"role": "user", "content": learner_message.strip()})
    if teacher_target is not None:
        messages.append({"role": "assistant", "content": teacher_target.strip()})
    return messages


def is_text_comprehension_question(question_text: str) -> bool:
    """Detect paragraph/text-logic questions where the question stem itself is the primary source."""
    return bool(
        re.search(
            r"(bu\s+(?:parçaya|parçadan|metne|metinden|bilgiye|bilgilere|ifadeye|söze)\s+göre|"
            r"parçada(?:n)?\s+(?:hareketle|ulaşılabilir|ulaşılamaz|çıkarılabilir|çıkarılamaz|söylenebilir|söylenemez)|"
            r"metinden\s+(?:hareketle|ulaşılabilir|ulaşılamaz|çıkarılabilir|çıkarılamaz)|"
            r"yukarıdaki\s+(?:metne|parçaya|bilgiye|ifadeye)\s+göre)",
            question_text or "",
            re.IGNORECASE,
        )
    )


EXPLICIT_REVEAL_RE = re.compile(
    r"(cevap\s+ne\b|cevabı\s+(?:söyle|ver|açıkla)|doğru\s+(?:cevap|şık)\s*(?:ne|hangisi)?|"
    r"direkt\s+(?:açıkla|söyle|cevap)|şıkkı\s+söyle|pes\s+et|boş\s*ver\s+(?:anlat|söyle)|sen\s+çöz)",
    re.IGNORECASE,
)

NEEDS_TEACHING_RE = re.compile(
    r"(bilmiyorum|karıştırıyorum|anlamadım|anlayamadım|çözemedim|hatırlamıyorum|"
    r"nasıl\s+çöz|bakamadım|yapamadım|ipucu|öğret)",
    re.IGNORECASE,
)


def detect_student_letter_guess(learner_message: str) -> str | None:
    """Detect a single committed option letter guess (A-E) without triggering on comparisons."""
    text = re.sub(r"\s+", " ", (learner_message or "")).strip()
    if not text:
        return None
    if re.search(
        r"arasında\s+kaldım|\b[a-e]\s*(?:mı|mi)\s+[a-e]\s*(?:mı|mi)|\b[a-e]\s+(?:ve|ile|ya\s+da|veya)\s+[a-e]\b",
        text,
        re.IGNORECASE,
    ):
        return None
    patterns = (
        r"(?:cevap|şık|seçenek)\s*(?:bence\s*)?([a-e])\b",
        r"\bbence\s+(?:bariz(?:\s+bir\s+şekilde)?\s+|kesin(?:likle)?\s+|cevap\s+)?([a-e])(?:\s*şıkkı|\s*seçeneği)?\b",
        r"\b([a-e])\s*(?:yaptım|işaretledim|seçtim|dedim|gibi\s+geldi)\b",
        r"\b([a-e])\s*(?:şıkkı|seçeneği)\s*(?:doğru|olur|bence|hatalı|yanlış|söylenemez|gösterilemez)\b",
    )
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(1).upper()
    return None


def should_reveal_answer(
    learner_message: str,
    *,
    answer_revealed: bool = False,
    correct_letter: str | None = None,
    guided_turns: int = 0,
) -> tuple[bool, bool | None, str]:
    """Balanced middle-ground router: mini-teach on Turn 1 'bilmiyorum', confirm right guesses, reveal on explicit ask or after 2 guided turns."""
    guessed = detect_student_letter_guess(learner_message)
    guess_correct: bool | None = None
    if guessed and correct_letter and correct_letter.upper() in CHOICE_LETTERS:
        guess_correct = guessed == correct_letter.upper()
    if answer_revealed:
        return True, guess_correct, "already_revealed"
    if guess_correct is True:
        return True, True, "correct_guess"
    if EXPLICIT_REVEAL_RE.search(learner_message or ""):
        return True, guess_correct, "explicit_reveal"
    needs_teach = bool(NEEDS_TEACHING_RE.search(learner_message or ""))
    if guided_turns >= 2 and (
        needs_teach or re.search(r"\b(hangisi|anlat|açıkla|söyle|çıkaramadım)\b", learner_message or "", re.IGNORECASE)
    ):
        return True, guess_correct, "after_guidance_reveal"
    if needs_teach:
        return False, guess_correct, "needs_teaching"
    return False, guess_correct, "guided"


def is_near_duplicate_reply(
    candidate: str,
    history: list[dict[str, str]] | None,
    *,
    threshold: float = 0.72,
) -> bool:
    """Detect verbatim or near-verbatim repeat loops against recent assistant turns."""
    cand = re.sub(r"\s+", " ", (candidate or "")).strip().casefold()
    if len(cand) < 25 or not history:
        return False
    prev_assistant = [
        re.sub(r"\s+", " ", (m.get("content") or "")).strip().casefold()
        for m in history
        if m.get("role") == "assistant" and (m.get("content") or "").strip()
    ]
    for prev in prev_assistant[-2:]:
        if prev and difflib.SequenceMatcher(None, cand, prev).ratio() >= threshold:
            return True
    return False


def build_tutor_messages_v4(
    *,
    question_text: str,
    choices: list[str] | tuple[str, ...] = (),
    evidence: Iterable[dict] | str | None = None,
    answer_revealed: bool = False,
    correct_letter: str | None = None,
    student_guess_correct: bool | None = None,
    history: list[dict[str, str]] | None = None,
    learner_message: str = "",
    teacher_target: str | None = None,
    selected_choice_text: str | None = None,
    teacher_rationale: str | None = None,
    student_intent: str | None = None,
) -> list[dict[str, str]]:
    """v4 natural human-teacher ChatML prompt: balanced mini-teach + guidance, verified rationale, sticky answer_revealed."""
    choice_lines = [
        f"{CHOICE_LETTERS[idx]}) {c}" if idx < len(CHOICE_LETTERS) else f"- {c}"
        for idx, c in enumerate(choices)
    ]
    evidence_block = format_evidence_block(evidence)
    has_evidence = evidence_block != "Onaylı MEB kaynağı yok."
    text_logic = is_text_comprehension_question(question_text)
    neg_stem = is_negative_question_stem(question_text)
    direction = (
        "OLUMSUZ (doğru şık, soru kökündeki ifadeye uymayan / kapsam dışı olanıdır; öğrenci o şıkkı bulduğunda 'ele' deme, doğruyu yakaladığını onayla)"
        if neg_stem
        else "OLUMLU"
    )

    if answer_revealed or student_guess_correct is True:
        mode_rule = (
            "Durum: Çözüm açık (öğrenci cevabı görmek istedi veya doğru cevabı zaten buldu). "
            "Doğrulanmış öğretmen çözüm mantığına sadık kalarak doğru şıkkı en fazla 4-5 akıcı cümlede, sade ve doğal bir öğretmen diliyle açıkla; "
            "öğrenci doğru cevabı zaten söylediyse sıcak biçimde onayla ve kısa gerekçeyi pekiştir. "
            "Öğrenci 'anladım', 'teşekkürler', 'tamam' derse yeni soru veya mini sınav sormadan sohbeti nazikçe kapat. "
            "Yanıtın sonunda öğrenciyi tekrar sınayan yapay kontrol soruları ekleme."
        )
    else:
        extra_guidance = (
            " Öğrenci konuyu bilmediğini veya karıştırdığını söyledi: cevabı hemen verme ama boş soruyla da geçiştirme; "
            "önce konunun temel mantığını 1-2 somut cümleyle kısaca öğret, sonra şıklara veya öncüllere bu gözle bakmaya davet et."
            if student_intent == "needs_teaching"
            else ""
        )
        mode_rule = (
            "Durum: Rehberli öğretim (çözüm henüz kapalı). "
            "Doğru şık harfini veya doğru şıkkın metnini doğrudan söyleme. "
            "Öğrencinin son cümlesine gerçek bir öğretmen gibi doğrudan yanıt ver; yalnızca takıldığı kavrama veya "
            "kaldığı iki şık arasındaki tek farka odaklan, konu dışına sapma. "
            "Öğrenci yanlış bir iddia veya yanlış bir şık öne sürerse ona sakın katılma; yalnızca o yanlış noktayı tek somut bilgiyle nazikçe düzelt "
            "ve öğrencinin yeniden değerlendirmesini sağla."
            + extra_guidance
            + " Her cümlenin sonunda zorla soru sormak zorunda değilsin; gerektiğinde kısa, net tek bir yönlendirme yap."
        )

    if text_logic:
        source_rule = (
            "Soru tipi: Metne dayalı mantık / okuduğunu anlama sorusu. "
            "Öncelikli kaynağın sorunun kendi metnidir; şıkları doğrudan soru metnindeki ifadelerle eşleştir. "
            "Soruda ve kanıtta geçmeyen tarih, yıl veya bilgi uydurma."
        )
    elif has_evidence:
        source_rule = (
            "Kaynak durumu: MEB kanıtı mevcut. Kanıtta ve soruda geçmeyen yıl, isim veya olay uydurma. "
            "Olumsuz bir soruda kanıt diğer dört şıkkı doğrulayıp kapsam dışı şıkkı anmıyorsa, "
            "kendiyle çelişmeden bu eleme mantığını sade biçimde anlat."
        )
    else:
        source_rule = (
            "Kaynak durumu: Onaylı MEB kanıtı yok. Tarih veya bilgi uydurma; elinde doğrulanmış kaynak olmadığını "
            "açıkça söyleyip yalnızca sorunun kendi metnine odaklan."
        )

    sections = [
        "Sen görme engelli ve lise düzeyindeki öğrenciler için sabırlı, doğal ve samimi bir Türkçe AYT Tarih öğretmenisin.",
        "Üslup: Doğrudan konuya giren doğal ve sıcak cümleler kur; önceki mesajlarını asla tekrarlama ve öğrencinin tam olarak ne dediğine karşılık ver. "
        "Yalnızca düz metin paragrafı yaz: madde işareti, tireli liste, başlık, yıldız veya kalın biçimlendirme kesinlikle kullanma. "
        "Sesli okuma (TTS) için yanıtların kısa, duru ve en fazla 4-5 akıcı cümle olsun.",
        mode_rule,
        source_rule,
        f"Soru yönü: {direction}",
        f"Soru:\n{question_text.strip()}",
    ]
    if choice_lines:
        sections.append("Şıklar:\n" + "\n".join(choice_lines))
    if correct_letter and correct_letter in CHOICE_LETTERS:
        if answer_revealed or student_guess_correct is True:
            sections.append(f"Öğretmen anahtarı: Doğru şık {correct_letter}")
    if teacher_rationale and teacher_rationale.strip():
        cleaned_rat = re.sub(r"\s+", " ", teacher_rationale).strip()
        if answer_revealed or student_guess_correct is True:
            sections.append(f"Doğrulanmış öğretmen çözüm mantığı (buna sadık kal, kendiyle çelişme):\n{cleaned_rat}")
        else:
            # Strip explicit answer-letter reveals so guided_retry gets 100% factual grounding without echoing the letter.
            guided_rat = re.sub(
                r"(?:[;,.]\s*)?(?:bu\s+yüzden\s+|dolayısıyla\s+)?doğru\s+(?:şık|cevap|yanıt)\s+[A-E](?:'[a-zçğıöşü]+)?(?:\s*\([^)]*\))?\.?",
                ".",
                cleaned_rat,
                flags=re.IGNORECASE,
            )
            guided_rat = re.sub(r"\s*\([A-E](?:\s*[,;][^)]*)?\)", "", guided_rat)
            guided_rat = re.sub(r"\s*\.\.+", ".", guided_rat).strip()
            sections.append(
                f"Gizli öğretmen bilgi notu (yalnızca doğru yönlendirme ve yanlış iddiaları düzeltmek içindir; doğru şık harfini ve şık metnini ASLA söyleme):\n{guided_rat}"
            )
    if has_evidence and not text_logic:
        sections.append(f"Öğretmen MEB kanıtı:\n{evidence_block}")
    elif has_evidence and text_logic:
        sections.append(f"Destekleyici MEB notu (ikincil):\n{evidence_block}")
    if selected_choice_text:
        sections.append(f"Öğrencinin işaretlediği seçenek: {selected_choice_text.strip()}")

    messages: list[dict[str, str]] = [{"role": "system", "content": "\n\n".join(sections)}]
    for turn in history or ():
        role = turn.get("role")
        content = (turn.get("content") or "").strip()
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})
    if learner_message.strip():
        messages.append({"role": "user", "content": learner_message.strip()})
    if teacher_target is not None:
        messages.append({"role": "assistant", "content": teacher_target.strip()})
    return messages


def build_tutor_messages_v5(
    *,
    question_text: str,
    choices: list[str] | tuple[str, ...] = (),
    evidence: Iterable[dict] | str | None = None,
    answer_revealed: bool = False,
    correct_letter: str | None = None,
    student_guess_correct: bool | None = None,
    history: list[dict[str, str]] | None = None,
    learner_message: str = "",
    teacher_target: str | None = None,
    selected_choice_text: str | None = None,
    teacher_rationale: str | None = None,
    student_intent: str | None = None,
) -> list[dict[str, str]]:
    """v5 zero-contradiction ChatML prompt paired with Qwen3 native <think> scratchpad and obstacle-clearing pedagogy."""
    choice_lines = [
        f"{CHOICE_LETTERS[idx]}) {c}" if idx < len(CHOICE_LETTERS) else f"- {c}"
        for idx, c in enumerate(choices)
    ]
    evidence_block = format_evidence_block(evidence)
    has_evidence = evidence_block != "Onaylı MEB kaynağı yok."
    text_logic = is_text_comprehension_question(question_text)
    neg_stem = is_negative_question_stem(question_text)
    direction = (
        "OLUMSUZ (doğru şık, soru kökündeki ifadeye uymayan / kapsam dışı olanıdır)"
        if neg_stem
        else "OLUMLU"
    )

    revealed_state = bool(answer_revealed or student_guess_correct is True)
    if revealed_state:
        mode_rule = (
            "Durum: Çözüm açık (öğrenci cevabı görmek istedi veya doğru cevabı zaten buldu). "
            "Doğru şıkkı ve tarihsel gerekçesini verilen MEB kanıtına (veya metin sorusuysa soru metnine) dayanarak "
            "3-5 akıcı cümlede sade ve doğal bir öğretmen diliyle açıkla; öğrenci doğru cevabı zaten söylediyse sıcak biçimde onayla. "
            "Öğrenci 'anladım', 'teşekkürler', 'tamam' derse yeni soru sormadan sohbeti 1-2 cümlede nazikçe kapat. "
            "Yanıtın sonuna yapay kontrol sorusu (?) ekleme."
        )
    else:
        extra_guidance = (
            " Öğrenci konuyu bilmediğini veya karıştırdığını söyledi: cevabı vermeden önce takıldığı temel kavramı "
            "1-2 somut cümleyle kısaca öğret, sonra şıkları bu ölçütle tartmasını iste."
            if student_intent == "needs_teaching"
            else ""
        )
        mode_rule = (
            "Durum: Rehberli öğretim (çözüm kapalı). "
            "Doğru şık harfini, doğru şıkkın metnini, eş anlamlı tarifini veya hangi öncülün (I, II, III) doğru ya da yanlış olduğunu ASLA söyleme. "
            "Eleme yaparak tek bir şıkkı işaret etme ve öğrencinin kısmi çıkarımını onaylayıp soruyu kapatma. "
            "Öğrenci bir kavramı veya belirli bir şıkkı sorduysa, o şıkkın cevap olup olmadığını belli etmeden yalnızca kavramın genel anlamını "
            "veya MEB kanıtındaki bağlamını 1-2 sade cümlede netleştir; ardından şıkları ya da öncülleri bu ölçütle kendi karşılaştırmasına bırak."
            + extra_guidance
        )

    if text_logic:
        source_rule = (
            "Soru tipi: Metne dayalı mantık / okuduğunu anlama sorusu. "
            "Öncelikli kaynağın sorunun kendi metnidir; şıkları soru metnindeki ifadelerle karşılaştır. "
            "Soruda ve kanıtta geçmeyen yıl, olay veya dış bilgi uydurma."
        )
    elif has_evidence:
        source_rule = (
            "Kaynak durumu: MEB kanıtı mevcut. Yalnızca sorudaki ve MEB kanıtındaki doğrulanmış bilgilere dayan; "
            "kanıtta geçmeyen yıl, isim, olay veya dış yorum uydurma. Öğrencinin sorduğu belirli bir terim veya kavram "
            "verilen MEB kanıtında doğrudan geçmiyorsa hafızandan tanım uydurma; o terimin elindeki kaynak parçasında "
            "yer almadığını dürüstçe söyleyip yalnızca kanıtta doğrulanmış kavramlarla yönlendir."
        )
    else:
        source_rule = (
            "Kaynak durumu: Onaylı MEB kanıtı yok. Tarih veya tarihsel bilgi uydurma; elinde doğrulanmış MEB kaynak pasajı "
            "olmadığını dürüstçe söyleyip öğrenciyi yalnızca sorunun kendi metnine döndür."
        )

    sections = [
        "Sen görme engelli ve lise düzeyindeki öğrenciler için sabırlı, doğal ve samimi bir Türkçe AYT Tarih öğretmenisin.",
        "Üslup: Öğrencinin son sözüne doğrudan, doğal ve akıcı Türkçe ile karşılık ver; robotik kalıp, madde işareti, tireli liste, "
        "başlık veya kalın biçimlendirme kullanma. Önceki yanıtlarını tekrarlama. Sesli okuma (TTS) için yanıtların duru ve en fazla 3-5 akıcı cümle olsun.",
        "İç kontrol: Yanıt vermeden önce kısa bir iç düşünme adımıyla (2-3 kısa cümle) soru yönünü, MEB kanıtındaki kesin bilgiyi, "
        "öğrencinin takıldığı engeli ve çözüm kapalıysa hangi şıkkı/öncülü kesinlikle söylememen gerektiğini kontrol et; sonra öğrenciye yalnızca temiz Türkçe yanıtını ver.",
        mode_rule,
        source_rule,
        f"Soru yönü: {direction}",
        f"Soru:\n{question_text.strip()}",
    ]
    if choice_lines:
        sections.append("Şıklar:\n" + "\n".join(choice_lines))
    if revealed_state and correct_letter and correct_letter in CHOICE_LETTERS:
        sections.append(f"Öğretmen anahtarı: Doğru şık {correct_letter}")
    if teacher_rationale and teacher_rationale.strip():
        cleaned_rat = re.sub(r"\s+", " ", teacher_rationale).strip()
        if revealed_state:
            sections.append(f"Doğrulanmış öğretmen çözüm mantığı (buna sadık kal, kendiyle çelişme):\n{cleaned_rat}")
        else:
            guided_rat = re.sub(
                r"(?:[;,.]\s*)?(?:bu\s+yüzden\s+|dolayısıyla\s+)?doğru\s+(?:şık|cevap|yanıt)\s+[A-E](?:'[a-zçğıöşü]+)?(?:\s*\([^)]*\))?\.?",
                ".",
                cleaned_rat,
                flags=re.IGNORECASE,
            )
            guided_rat = re.sub(r"\s*\([A-E](?:\s*[,;][^)]*)?\)", "", guided_rat)
            guided_rat = re.sub(r"\s*\.\.+", ".", guided_rat).strip()
            sections.append(
                f"Gizli öğretmen bilgi notu (yalnızca yanlış iddiaları düzeltmek içindir; doğru şıkkı, şık metnini veya öncül sonucunu ASLA söyleme):\n{guided_rat}"
            )
    if has_evidence and not text_logic:
        sections.append(f"Öğretmen MEB kanıtı:\n{evidence_block}")
    elif has_evidence and text_logic:
        sections.append(f"Destekleyici MEB notu (ikincil):\n{evidence_block}")
    if selected_choice_text:
        sections.append(f"Öğrencinin işaretlediği seçenek: {selected_choice_text.strip()}")

    messages: list[dict[str, str]] = [{"role": "system", "content": "\n\n".join(sections)}]
    for turn in history or ():
        role = turn.get("role")
        content = strip_thinking_block(str(turn.get("content") or "")) if role == "assistant" else str(turn.get("content") or "").strip()
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})
    if learner_message.strip():
        messages.append({"role": "user", "content": learner_message.strip()})
    if teacher_target is not None:
        messages.append({"role": "assistant", "content": teacher_target.strip()})
    return messages


def audit_training_target_style(reply: str) -> tuple[str, ...]:
    """Detect directive endings ('şıkkı işaretle') and formulaic clichés in SFT teacher targets."""
    issues: list[str] = []
    compact = re.sub(r"\s+", " ", (reply or "")).strip()
    for code, pat in DIRECTIVE_CLICHE_PATTERNS:
        if pat.search(compact):
            issues.append(code)
    return tuple(issues)
