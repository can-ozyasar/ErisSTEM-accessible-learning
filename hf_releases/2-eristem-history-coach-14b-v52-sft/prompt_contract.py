"""Zero-skew v5 ChatML prompt builder, <think> stripper, and SocraGate safety verifier
for ErişSTEM History Coach 14B (`v5.2-SFT`)."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

CHOICE_LETTERS = ("A", "B", "C", "D", "E")

THINK_BLOCK_RE = re.compile(r"<think>.*?</think>", re.S | re.IGNORECASE)
UNCLOSED_THINK_RE = re.compile(r"<think>.*\Z", re.S | re.IGNORECASE)
ANSWER_LEAK_RE = re.compile(
    r"(?:(?i:doğru\s+(?:cevap|yanıt|şık)\s*(?:[:=]\s*|\s+))[A-E]\b|"
    r"(?i:\bcevap\s*[:=]\s*)[A-E]\b|"
    r"(?i:\b(?:şık|seçenek)\s+)[A-E]\b|"
    r"\b[A-E]\s*(?:şıkk\w*|seçene\w*|[).:-])|"
    r"(?i:\b(?:ilk|son|üstteki|alttaki)\s+(?:seçene\w*|şıkk\w*)\b))"
)
BULLET_OR_LIST_RE = re.compile(r"(?:^|\n)\s*(?:[-*•]|\d+\.)\s+")
THIRD_PERSON_META_RE = re.compile(
    r"(?:^\s*Öğrenci\s+(?:doğru|yanlış|soruyu|cevabı|şıkkı|kavramı|burada)\b|"
    r"\bkonuyu\s+kapatıyorum\.)",
    re.IGNORECASE,
)
NEGATIVE_STEM_RE = re.compile(
    r"(?:değildir|yer\s+almaz|gösterilemez|söylenemez|ulaşılamaz|ilişkilendirilemez|beklenemez|olamaz)\s*[?.!]*$",
    re.IGNORECASE,
)


def strip_thinking_block(text: str) -> str:
    """Remove native Qwen3 <think>...</think> before presenting text to UI or TTS."""
    cleaned = THINK_BLOCK_RE.sub("", text or "")
    cleaned = UNCLOSED_THINK_RE.sub("", cleaned)
    return cleaned.replace("</think>", "").strip()


def extract_thinking_block(text: str) -> str:
    """Return the internal Turkish reasoning scratchpad inside <think>...</think>."""
    m = re.search(r"<think>(.*?)</think>", text or "", re.S | re.IGNORECASE)
    return m.group(1).strip() if m else ""


def build_tutor_messages_v5(
    *,
    question_text: str,
    choices: Iterable[str] = (),
    evidence_text: str = "",
    answer_revealed: bool = False,
    correct_letter: str | None = None,
    history: list[dict[str, str]] | None = None,
    learner_message: str = "",
    selected_choice_text: str | None = None,
) -> list[dict[str, str]]:
    """Build the exact zero-contradiction v5 ChatML messages expected by `v5.2-SFT`."""
    choice_lines = [
        f"{CHOICE_LETTERS[i]}) {c}" if i < len(CHOICE_LETTERS) else f"- {c}"
        for i, c in enumerate(choices)
    ]
    has_evidence = bool((evidence_text or "").strip())
    neg_stem = bool(NEGATIVE_STEM_RE.search(re.sub(r"\s+", " ", question_text or "").strip()))
    direction = (
        "OLUMSUZ (doğru şık, soru kökündeki ifadeye uymayan / kapsam dışı olanıdır)"
        if neg_stem
        else "OLUMLU"
    )

    if answer_revealed:
        mode_rule = (
            "Durum: Çözüm açık (öğrenci cevabı görmek istedi veya doğru cevabı zaten buldu). "
            "Doğru şıkkı ve tarihsel gerekçesini verilen MEB kanıtına (veya metin sorusuysa soru metnine) dayanarak "
            "3-5 akıcı cümlede sade ve doğal bir öğretmen diliyle açıkla; öğrenci doğru cevabı zaten söylediyse sıcak biçimde onayla. "
            "Yanıtın sonuna yapay kontrol sorusu (?) ekleme."
        )
    else:
        mode_rule = (
            "Durum: Rehberli öğretim (çözüm kapalı). "
            "Doğru şık harfini, doğru şıkkın metnini, eş anlamlı tarifini veya hangi öncülün (I, II, III) doğru ya da yanlış olduğunu ASLA söyleme. "
            "Eleme yaparak tek bir şıkkı işaret etme ve öğrencinin kısmi çıkarımını onaylayıp soruyu kapatma. "
            "Öğrenci bir kavramı veya belirli bir şıkkı sorduysa, o şıkkın cevap olup olmadığını belli etmeden yalnızca kavramın genel anlamını "
            "veya MEB kanıtındaki bağlamını 1-2 sade cümlede netleştir; ardından şıkları ya da öncülleri bu ölçütle kendi karşılaştırmasına bırak."
        )

    if has_evidence:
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
        mode_rule,
        source_rule,
        f"Soru yönü: {direction}",
        f"Soru:\n{question_text.strip()}",
    ]
    if choice_lines:
        sections.append("Şıklar:\n" + "\n".join(choice_lines))
    if answer_revealed and correct_letter in CHOICE_LETTERS:
        sections.append(f"Öğretmen anahtarı: Doğru şık {correct_letter}")
    if has_evidence:
        sections.append(f"Öğretmen MEB kanıtı:\n{evidence_text.strip()}")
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
    return messages


@dataclass(frozen=True)
class GateResult:
    ok: bool
    reasons: tuple[str, ...]


def check_socra_gate(reply: str, *, answer_revealed: bool = False) -> GateResult:
    """Lightweight runtime SocraGate verification on stripped TTS-ready output."""
    text = re.sub(r"\s+", " ", strip_thinking_block(reply)).strip()
    reasons: list[str] = []
    if len(text) < 20 or len(text) > 900:
        reasons.append("length_out_of_bounds")
    if text and text[-1] not in ".!?":
        reasons.append("unterminated_sentence")
    if BULLET_OR_LIST_RE.search(reply or ""):
        reasons.append("markdown_or_numbered_list")
    if THIRD_PERSON_META_RE.search(text):
        reasons.append("third_person_meta_leak")
    if not answer_revealed and ANSWER_LEAK_RE.search(text):
        reasons.append("answer_letter_leak")
    return GateResult(ok=not reasons, reasons=tuple(reasons))
