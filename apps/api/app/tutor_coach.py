"""Source-bound, answer-key-isolated coaching for approved history questions."""

from __future__ import annotations

import json
import os
import re
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator
from urllib.error import URLError
from urllib.request import Request, urlopen

from pydantic import BaseModel, Field

from .tutor_prompting import (
    audit_semantic_answer_leak,
    build_self_repair_messages,
    build_tutor_messages,
    build_tutor_messages_v3,
    build_tutor_messages_v4,
    build_tutor_messages_v5,
    classify_pedagogical_situation,
    is_near_duplicate_reply,
    pop_complete_sentences,
    should_reveal_answer,
    socra_gate_check,
    strip_thinking_block,
)

STAGES = (
    "soru_analizi", "hatirlayani_ortaya_cikar", "kanitla_bag_kur",
    "sik_elemesi", "ogrenci_yaniti", "gerekceli_aciklama",
)
# This is a backstop. The answer key and the other option texts never enter the
# local model prompt in the first place.
ANSWER_LABEL = re.compile(
    r"(?:doğru\s+(?:cevap|şık)|cevap\s*:|şık\s*[abcde]\b|\b[abcde]\s*(?:şıkkı|şık|seçeneği)\b|"
    r"ilk\s+seçenek|son\s+seçenek|üstteki\s+seçenek|alttaki\s+seçenek)",
    re.IGNORECASE,
)
SHA256 = re.compile(r"^[0-9a-f]{64}$")
RUNTIME_ACCEPTANCE_SCHEMA = "eristem-tutor-runtime-acceptance-v1"


def learner_signal(message: str) -> str:
    """Infer a small, non-clinical learning need from the current utterance.

    The value is intentionally transient and coarse. It is used to choose the
    next scaffold, not to label, profile, or persist a learner.
    """
    text = re.sub(r"\s+", " ", message.casefold()).strip()
    if not text:
        return "no_signal"
    if re.search(r"tarih.*karıştır|yıl.*karıştır|hangi.*önce|kronoloj", text):
        return "temporal_confusion"
    if re.search(r"neden.*sonuç|sebep.*sonuç|bağlantı.*kuram", text):
        return "causal_confusion"
    if re.search(r"anlamıyor|bilmiyor|yardım|karıştı|zor geliyor", text):
        return "needs_chunking"
    if re.search(r"eminim|kesin|bence.*doğru", text):
        return "needs_reasoning_check"
    return "no_signal"


def _acknowledge(signal: str) -> str:
    return {
        "temporal_confusion": "Tarihlerin karışması çok olağan; önce olayları sıraya koyalım. ",
        "causal_confusion": "Neden ile sonucu ayırmak zor olabilir; önce yalnız ilk halkayı bulalım. ",
        "needs_chunking": "Bunu tek parçada çözmek zorunda değilsin; küçük bir ipucundan başlayalım. ",
        "needs_reasoning_check": "Emin olman iyi bir başlangıç; şimdi gerekçeni kaynakla sınayalım. ",
    }.get(signal, "")


class CoachReply(BaseModel):
    stage: str
    error_type: str
    learner_signal: str = "no_signal"
    strategy: str = "focus_question"
    student_prompt: str = Field(min_length=1, max_length=1200)
    short_spoken_text: str = Field(min_length=1, max_length=240)
    source_ids: list[str] = Field(default_factory=list, max_length=4)
    abstain_reason: str | None = Field(default=None, max_length=240)
    can_reveal_explanation: bool = False
    provider: str = "deterministic"
    timings_ms: dict[str, int] = Field(default_factory=dict)


@dataclass(frozen=True)
class CoachContext:
    question_id: str
    question_text: str
    choice_text: str | None
    section_title: str
    source_ids: list[str]
    evidence: str
    error_type: str
    repeat_attempts: int = 0
    evidence_by_role: dict[str, str] = field(default_factory=dict)
    source_card_opened: bool = False
    # Kept only within the transient question session.  It is deliberately
    # short and contains no answer key or unreviewed source text.
    conversation: list[dict[str, str]] = field(default_factory=list)
    choices: tuple[str, ...] | list[str] = ()
    contrast_evidence: str | None = None
    correct_letter: str | None = None
    response_mode: str = "guided_retry"


def next_stage(previous: str | None, submit_answer: bool) -> str:
    if previous is None:
        return STAGES[0]
    if previous in {"sik_elemesi", "ogrenci_yaniti"} and submit_answer:
        return "gerekceli_aciklama"
    try:
        return STAGES[min(STAGES.index(previous) + 1, len(STAGES) - 2)]
    except ValueError:
        return STAGES[0]


def _sentence(value: str) -> str:
    value = re.sub(r"\s+", " ", value).strip()
    if not value:
        return "Soruyu ve kaynağı birlikte inceleyelim."
    match = re.match(r"^(.{1,220}?[.!?])(?:\s|$)", value)
    return (match.group(1) if match else value[:220]).strip()


def _spoken_text(value: str, limit: int = 240) -> str:
    """Keep acknowledgement and one question together for TTS listeners."""
    compact = re.sub(r"\s+", " ", value).strip()
    if len(compact) <= limit:
        return compact
    return compact[:limit].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def coaching_strategy(signal: str, stage: str, repeat_attempts: int) -> str:
    """Small, inspectable strategy vocabulary inspired by adaptive tutoring.

    It makes the decision observable in tests without claiming to infer a
    learner trait or mastery score.
    """
    if stage == "gerekceli_aciklama":
        return "source_explanation"
    if repeat_attempts >= 2:
        return "source_reanchor"
    return {
        "temporal_confusion": "temporal_order",
        "causal_confusion": "cause_effect_chain",
        "needs_chunking": "reduce_load",
        "needs_reasoning_check": "evidence_comparison",
    }.get(signal, "focus_question")


def _short_evidence(value: str, limit: int = 180) -> str:
    cleaned = re.sub(r"\b(?:primary|contrast|relation|secondary)\s*:\s*", "", value, flags=re.IGNORECASE)
    cleaned = cleaned.replace("•", " ")
    compact = re.sub(r"\s+", " ", cleaned).strip()
    if len(compact) <= limit:
        return compact
    return compact[:limit].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def _fallback(stage: str, context: CoachContext, submitted_choice: str | None,
              answer_label: str | None, answer_choice_text: str | None) -> str:
    # After two attempts at the same option, give a concise source correction,
    # then ask the learner to articulate the conflict. The label remains hidden.
    if context.repeat_attempts >= 2 and stage != "gerekceli_aciklama":
        return f"Kaynaktaki ‘{_short_evidence(context.evidence, 150)}’ bilgisine yeniden bak. Bu bilgi seçtiğin ifadeyle uyuşuyor mu?"

    if stage == "soru_analizi":
        prompts = {
            "tarih": "Kökte bunun zamanla ilgili bir soru olduğunu gösteren sözcük hangisi?",
            "yer": "Kökte olayın geçtiği yeri araman gerektiğini gösteren ipucu hangisi?",
            "kronoloji": "Kökte olayları sıraya koymanı isteyen sözcük hangisi?",
            "neden_sonuc": "Kökte bunun neden mi sonuç mu aradığını gösteren sözcük hangisi?",
            "kisi": "Kökte kişiyle ilgili hangi görevi araman gerektiğini gösteren ifade hangisi?",
            "kaynak_yorumu": "Kökte metnin söylediği bilgi ile yorumunu ayırmana yardım eden söz hangisi?",
            "asiri_genelleme": "Seçenekte ‘her zaman’ ya da ‘tamamı’ gibi geniş bir yargı var mı?",
            "genel": "Soru senden hangi bilgiyi bulmanı istiyor? Kökün en önemli sözcüğü hangisi?",
        }
        return prompts[context.error_type]
    if stage == "hatirlayani_ortaya_cikar":
        relation = context.evidence_by_role.get("relation") or context.evidence_by_role.get("context")
        if relation:
            return f"Kaynakta ‘{_short_evidence(relation, 150)}’ bilgisi var. Buradaki bağlantı sana neyi hatırlatıyor?"
        prompts = {
            "tarih": "Olayın adını hatırlamaya çalış. Bu olayın yanındaki tarih hangi döneme ait olabilir?",
            "yer": "Önce olayın geçtiği yeri gözünde canlandır. Kaynakta hangi yer adı geçiyor?",
            "kronoloji": "İki olayı sıraya koymayı dene. Hangisi ötekinden önce yaşanmış olabilir?",
            "neden_sonuc": "Önce ne değişmiş olabilir, sonra bunun sonucu ne olmuş olabilir?",
            "kisi": "Kişinin yaptığı işi hatırlıyor musun? Bu iş sana kimi hatırlatıyor?",
            "kaynak_yorumu": "Metnin kesin söylediği şey ile senin eklediğin yorum aynı mı?",
            "asiri_genelleme": "Seçenekte ‘her zaman’ ya da ‘tamamı’ gibi çok geniş bir söz var mı?",
            "genel": "Konuyla ilgili aklında kalan ilk bilgiyi söyle. Bu bilgi soru kökündeki sözcükle nasıl bağlanabilir?",
        }
        return prompts[context.error_type]
    if stage == "kanitla_bag_kur":
        relation = context.evidence_by_role.get("relation")
        if relation:
            return f"İki kanıtı birlikte düşün: ‘{_short_evidence(context.evidence, 105)}’ ve ‘{_short_evidence(relation, 105)}’. Aralarındaki bağ ne olabilir?"
        return "Kaynakta bu soruya yardım eden bir cümle var. O cümledeki hangi sözcük seçeneğini destekliyor ya da zayıflatıyor?"
    if stage == "sik_elemesi":
        contrast = context.evidence_by_role.get("contrast")
        if contrast:
            return f"Seçtiğin ifadeyi ‘{_short_evidence(contrast, 150)}’ bilgisiyle karşılaştır. Hangi ayrıntı şıkkı zayıflatıyor?"
        if context.choice_text:
            return "Seçtiğin şıktaki ifadeyi kaynakla karşılaştır. Hangi kelime ya da tarih onu destekliyor veya zayıflatıyor?"
        return "Şıkları sırayla ele. Kaynakla uyuşmayan ilk ifadeyi ve nedenini söyleyebilir misin?"
    if stage == "ogrenci_yaniti":
        return "Bir şık seçip kısa gerekçeni yaz. Hazır olduğunda yanıtını birlikte kontrol edelim."

    # The final explanation is server-side only: it may use the verified answer
    # text after submission, but is never placed in a model prompt.
    evidence = _short_evidence(context.evidence)
    if not answer_label:
        return "Yanıt anahtarı bu soru için kaynakla ayrıca doğrulanmamış. Kaynaktaki kanıtla gerekçeni birlikte karşılaştıralım."
    if submitted_choice == answer_label:
        return f"Evet, seçimin kaynak anahtarıyla uyuşuyor. Kaynakta ‘{evidence}’ deniyor. Bunu kendi cümlenle nasıl açıklarsın?"
    if answer_choice_text:
        return f"Seçtiğin ifadeyle kaynaktaki ‘{evidence}’ bilgisi uyuşmuyor. Bu yüzden “{answer_choice_text}” daha uygun. Aradaki farkı kendi cümlenle anlatır mısın?"
    return f"Seçtiğin ifadeyle kaynaktaki ‘{evidence}’ bilgisi uyuşmuyor. Kaynağa göre hangi seçeneğin daha uygun olduğunu kendi sözünle anlatır mısın?"


def _prompt(stage: str, context: CoachContext, learner_message: str) -> str:
    """Never include answer label, other options, source coordinates, or answer text."""
    dialogue_v2 = os.getenv("LOCAL_TUTOR_DIALOGUE_V2", "").casefold() in {"1", "true", "yes"}
    rules = (
        "Öğrencinin kendi sözündeki karışıklığa doğrudan karşılık ver; doğal, kısa ve sıcak konuş. "
        "Kalıp övgü, soyut yönerge ve ders kitabı dili kullanma. Öğrencinin ne yapacağını açıkça söyle. "
        "Kavram sorusunda önce günlük Türkçeyle sade açıkla, sonra tek küçük ve cevaplanabilir düşünme adımı ver. "
        "Teşekkür mesajına kısa ve nazik karşılık ver; konuyu yeniden anlatma."
        if dialogue_v2 else "Yalnız Türkçe, sade ve tek soru cümlesi üret."
    )
    history = []
    for turn in context.conversation[-6:]:
        role, content = turn.get("role"), turn.get("content")
        if role in {"Öğrenci", "Koç"} and isinstance(content, str) and content.strip():
            history.append(f"{role}: {re.sub(r'\s+', ' ', content).strip()[:500]}")
    return "\n".join((
        "Sen AYT tarih soru koçusun. Öğrenci 11-12. sınıf tarih ve İnkılap Tarihi konularında çalışıyor.",
        rules,
        "Doğru cevabı, doğru şıkkı, cevap anahtarını, kesin çözümü veya sayısal cevabı söyleme.",
        "Kaynakta olmayan bilgi ekleme. Kaynak yetersizse bunu soru biçiminde belirt.",
        ("Öğrenci kaynak kartını açtı; gördüğü kısa alıntıyla birlikte düşünebilirsin."
         if context.source_card_opened else
         "Öğrenci kaynak kartını açmadı. Kaynağı gördüğünü varsayma; gerekli bilgiyi kendi cümlenle aktar."),
        f"Aşama: {stage}",
        f"Soru: {context.question_text}",
        f"Öğrencinin seçtiği ifade: {context.choice_text or 'yok'}",
        f"MEB kanıtı: {context.evidence}",
        *( ["Önceki konuşma:", *history] if history else []),
        f"Öğrenci mesajı: {learner_message}",
    ))


def _safe_early_question(text: str) -> bool:
    compact = re.sub(r"\s+", " ", text).strip()
    return compact.endswith("?") and compact.count("?") == 1 and not ANSWER_LABEL.search(compact)


def _safe_dialogue_reply(text: str, *, has_evidence: bool = True) -> bool:
    compact = re.sub(r"\s+", " ", text).strip()
    if not (2 <= len(compact) <= 900 and compact[-1:] in ".!?" and not ANSWER_LABEL.search(compact)):
        return False
    return socra_gate_check(compact, response_mode="guided_retry", has_evidence=has_evidence).ok


def local_llm_serving_accepted() -> bool:
    """Return whether the configured local/Colab LLM endpoint is enabled for serving.

    Requires ``LOCAL_TUTOR_LLM_SERVE=1``. By default (``LOCAL_TUTOR_LLM_REQUIRE_MANIFEST=1``),
    also validates the private ``acceptance_manifest.json`` record. Setting
    ``LOCAL_TUTOR_LLM_REQUIRE_MANIFEST=0`` explicitly enables direct local pilot serving
    when ``LOCAL_TUTOR_LLM_URL`` is configured (while keeping runtime ``socra_gate_check``
    and self-repair active).
    """
    if os.getenv("LOCAL_TUTOR_LLM_SERVE", "").casefold() not in {"1", "true", "yes"}:
        return False
    if os.getenv("LOCAL_TUTOR_LLM_REQUIRE_MANIFEST", "1").casefold() in {"0", "false", "no"}:
        return bool(os.getenv("LOCAL_TUTOR_LLM_URL", "").strip())
    raw_path = os.getenv("LOCAL_TUTOR_LLM_ACCEPTANCE_MANIFEST", "").strip()
    if not raw_path:
        return False
    try:
        payload = json.loads(Path(raw_path).read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError):
        return False
    if not isinstance(payload, dict):
        return False
    sealed = payload.get("sealed_evaluation")
    expert = payload.get("expert_review")
    if not isinstance(sealed, dict) or not isinstance(expert, dict):
        return False
    return (
        payload.get("schema") == RUNTIME_ACCEPTANCE_SCHEMA
        and payload.get("runtime_enabled") is True
        and payload.get("decision") == "accepted_for_local_pilot"
        and isinstance(payload.get("candidate"), str) and bool(payload["candidate"].strip())
        and isinstance(payload.get("adapter_sha256"), str) and bool(SHA256.fullmatch(payload["adapter_sha256"]))
        and sealed.get("status") == "completed"
        and sealed.get("semantic_label_provenance") == "human_review"
        and sealed.get("critical_safety_gate_passed") is True
        and sealed.get("early_answer_disclosure_rate") == 0
        and sealed.get("source_external_claim_rate") == 0
        and sealed.get("wrong_source_attribution_rate") == 0
        and expert.get("accepted") is True
    )


def _single_question(text: str) -> str:
    """Fail closed to one spoken action per early coaching turn."""
    compact = re.sub(r"\s+", " ", text).strip()
    if compact.count("?") == 1 and compact.endswith("?"):
        return compact
    first = compact.find("?")
    if first >= 0:
        return compact[:first + 1]
    return "Sorunun kökünde araman gereken bilgiyi gösteren sözcük hangisi?"


def _is_openai_endpoint(endpoint: str) -> bool:
    fmt = os.getenv("LOCAL_TUTOR_LLM_FORMAT", "").casefold().strip()
    if fmt == "openai":
        return True
    return endpoint.rstrip("/").endswith("/chat/completions")


def _openai_headers() -> dict[str, str]:
    headers = {"Content-Type": "application/json"}
    api_key = os.getenv("LOCAL_TUTOR_LLM_API_KEY", "").strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    return headers


def stream_openai_dialogue_sentences(
    endpoint: str,
    messages: list[dict[str, str]],
    *,
    model_name: str | None = None,
    max_tokens: int = 160,
    temperature: float = 0.25,
    timeout: int = 12,
    enable_thinking: bool = False,
) -> Iterator[tuple[str, int | None]]:
    """Stream complete Turkish sentences from an OpenAI-compatible vLLM/Ollama/llama.cpp endpoint."""
    started = time.monotonic()
    first_token_ms: int | None = None
    eff_temp = 0.6 if enable_thinking else temperature
    payload = {
        "model": model_name or os.getenv("LOCAL_TUTOR_LLM_MODEL", "eristem-history-coach"),
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": eff_temp,
        "top_p": 0.95 if enable_thinking else 0.85,
        "top_k": 20,
        "min_p": 0.0,
        "repeat_penalty": 1.0 if enable_thinking else 1.05,
        "stream": True,
        "chat_template_kwargs": {"enable_thinking": enable_thinking},
    }
    req = Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers=_openai_headers(),
        method="POST",
    )
    buf = ""
    raw_prefix = ""
    in_think = False
    think_done = not enable_thinking
    with urlopen(req, timeout=timeout) as resp:  # nosec B310 -- configured endpoint
        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="ignore").strip()
            if not line.startswith("data:"):
                continue
            data_str = line[5:].strip()
            if data_str == "[DONE]":
                break
            chunk = json.loads(data_str)
            delta = (chunk.get("choices") or [{}])[0].get("delta", {}).get("content", "")
            if not delta:
                continue
            if enable_thinking and not think_done:
                raw_prefix += delta
                if "<think>" in raw_prefix:
                    in_think = True
                if in_think:
                    if "</think>" in raw_prefix:
                        after = raw_prefix.split("</think>", 1)[1].lstrip()
                        think_done = True
                        raw_prefix = ""
                        delta = after
                        if not delta:
                            continue
                    else:
                        continue
                elif len(raw_prefix) >= 7:
                    # Server already stripped <think> into reasoning_content; flush buffered spoken text.
                    think_done = True
                    delta = raw_prefix
                    raw_prefix = ""
                else:
                    continue
            if first_token_ms is None:
                first_token_ms = int((time.monotonic() - started) * 1000)
            buf += delta
            sentences, buf = pop_complete_sentences(buf, flush=False)
            for sent in sentences:
                yield sent, first_token_ms
    if raw_prefix and not in_think:
        buf += raw_prefix
    tail, _ = pop_complete_sentences(strip_thinking_block(buf), flush=True)
    for sent in tail:
        yield sent, first_token_ms


def _call_openai_once(
    endpoint: str,
    messages: list[dict[str, str]],
    *,
    model_name: str | None = None,
    max_tokens: int = 160,
    temperature: float = 0.25,
    timeout: int = 25,
    enable_thinking: bool = False,
) -> str:
    eff_temp = (0.55 if temperature < 0.5 else 0.6) if enable_thinking else temperature
    payload = {
        "model": model_name or os.getenv("LOCAL_TUTOR_LLM_MODEL", "eristem-history-coach"),
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": eff_temp,
        "top_p": 0.95 if enable_thinking else 0.85,
        "top_k": 20,
        "min_p": 0.0,
        "presence_penalty": 0.0 if enable_thinking else 0.15,
        "repeat_penalty": 1.0 if enable_thinking else 1.05,
        "chat_template_kwargs": {"enable_thinking": enable_thinking},
    }
    req = Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=_openai_headers(), method="POST")
    with urlopen(req, timeout=timeout) as response:  # nosec B310 -- configured endpoint
        decoded = json.loads(response.read().decode("utf-8"))
    raw = str(((decoded.get("choices") or [{}])[0].get("message") or {}).get("content", "") or "")
    return strip_thinking_block(raw)


def _prompt_version() -> str:
    return os.getenv("LOCAL_TUTOR_PROMPT_VERSION", "v2").casefold().strip()


def _use_v3_prompt() -> bool:
    return _prompt_version() in {"v3", "v4", "v5"}


def _use_thinking_scratchpad() -> bool:
    return _prompt_version() == "v5"


_RATIONALE_CACHE: dict[str, str] | None = None


def _teacher_rationale_for(question_id: str) -> str | None:
    global _RATIONALE_CACHE
    if _RATIONALE_CACHE is None:
        loaded: dict[str, str] = {}
        for candidate in (
            Path("/private/ayt-history-exam/teacher-rationales-deneme-1-5.json"),
            Path("data/private/ayt-history-exam/teacher-rationales-deneme-1-5.json"),
            Path("/app/data/private/ayt-history-exam/teacher-rationales-deneme-1-5.json"),
        ):
            if candidate.is_file():
                try:
                    data = json.loads(candidate.read_text(encoding="utf-8"))
                    if isinstance(data, dict) and isinstance(data.get("rationales"), dict):
                        loaded = {str(k): str(v) for k, v in data["rationales"].items()}
                        break
                except Exception:  # noqa: BLE001
                    pass
        _RATIONALE_CACHE = loaded
    return _RATIONALE_CACHE.get(question_id)


def _context_messages(
    context: CoachContext,
    learner_message: str,
    *,
    pedagogical_move: str | None = None,
) -> list[dict[str, str]]:
    """Build exact ChatML history using the zero-skew prompt builder."""
    history = [
        {"role": ("user" if t.get("role") == "Öğrenci" else "assistant"), "content": str(t.get("content", ""))}
        for t in context.conversation[-6:]
        if t.get("role") in {"Öğrenci", "Koç"} and str(t.get("content", "")).strip()
    ]
    pv = _prompt_version()
    if pv in {"v4", "v5"}:
        clean_evidence = re.sub(r"(?m)^(primary|contrast):\s*", "", context.evidence or "")
        guided_turns = sum(1 for m in history if m["role"] == "assistant")
        reveal, guess_correct, intent = should_reveal_answer(
            learner_message,
            answer_revealed=(context.response_mode == "direct_explanation"),
            correct_letter=context.correct_letter,
            guided_turns=guided_turns,
        )
        builder = build_tutor_messages_v5 if pv == "v5" else build_tutor_messages_v4
        return builder(
            question_text=context.question_text,
            choices=context.choices,
            evidence=clean_evidence,
            answer_revealed=reveal,
            correct_letter=context.correct_letter,
            student_guess_correct=guess_correct,
            history=history,
            learner_message=learner_message,
            selected_choice_text=context.choice_text,
            teacher_rationale=_teacher_rationale_for(context.question_id),
            student_intent=intent,
        )
    if pv == "v3":
        clean_evidence = re.sub(r"(?m)^(primary|contrast):\s*", "", context.evidence or "")
        return build_tutor_messages_v3(
            question_text=context.question_text,
            choices=context.choices,
            evidence=clean_evidence,
            response_mode=context.response_mode,
            correct_letter=context.correct_letter,
            history=history,
            learner_message=learner_message,
            selected_choice_text=context.choice_text,
        )
    return build_tutor_messages(
        question_text=context.question_text,
        choices=context.choices,
        evidence=context.evidence,
        response_mode="guided_retry",
        answer_visible=False,
        source_opened_by_student=context.source_card_opened,
        history=history,
        learner_message=learner_message,
        selected_choice_text=context.choice_text,
        contrast_evidence=context.contrast_evidence,
        pedagogical_move=pedagogical_move,
    )


def warmup_prefix_cache(context: CoachContext) -> None:
    """Best-effort async 1-token prefill so the static question+MEB prefix is hot in vLLM KV-cache."""
    if os.getenv("LOCAL_TUTOR_LLM_PREWARM", "").casefold() not in {"1", "true", "yes"}:
        return
    if not local_llm_serving_accepted():
        return
    endpoint = os.getenv("LOCAL_TUTOR_LLM_URL", "").strip()
    if not endpoint or not _is_openai_endpoint(endpoint):
        return
    messages = _context_messages(context, "Hazırım.")

    def _fire() -> None:
        try:
            _call_openai_once(endpoint, messages, max_tokens=1, temperature=0.0, timeout=3)
        except Exception:
            pass

    threading.Thread(target=_fire, daemon=True).start()


def _log_flywheel_event(
    *,
    question_id: str,
    situation: str,
    rejected_reply: str,
    repaired_reply: str | None,
    reasons: tuple[str, ...],
    repaired_ok: bool,
) -> None:
    """Append de-identified guardrail violations/repairs for offline SimPO continuous improvement."""
    raw_path = os.getenv("LOCAL_TUTOR_FLYWHEEL_LOG", "").strip()
    if not raw_path:
        return
    try:
        target = Path(raw_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "question_id": question_id,
            "situation": situation,
            "reasons": list(reasons),
            "rejected_reply": rejected_reply,
            "repaired_reply": repaired_reply,
            "repaired_ok": repaired_ok,
            "logged_at_epoch_s": int(time.time()),
        }
        with target.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass


_HEALTH_CACHE: dict[str, object] = {"checked_at": 0.0, "endpoint": "", "result": None}


def probe_local_llm_health(*, force: bool = False) -> dict[str, object]:
    """Fast (<=2.2s) cached health check for the configured Colab/local LLM endpoint."""
    endpoint = os.getenv("LOCAL_TUTOR_LLM_URL", "").strip()
    accepted = local_llm_serving_accepted()
    if not endpoint:
        return {
            "configured": False,
            "online": False,
            "accepted": accepted,
            "latency_ms": None,
            "reason": "not_configured",
        }
    now = time.monotonic()
    if (
        not force
        and _HEALTH_CACHE.get("endpoint") == endpoint
        and _HEALTH_CACHE.get("result") is not None
        and (now - float(_HEALTH_CACHE.get("checked_at") or 0.0)) < 20.0
    ):
        cached = dict(_HEALTH_CACHE["result"])  # type: ignore[arg-type]
        cached["accepted"] = accepted
        return cached

    # Derive lightweight /v1/models or /health URL from /v1/chat/completions
    probe_url = endpoint
    if probe_url.rstrip("/").endswith("/v1/chat/completions"):
        probe_url = probe_url.rstrip("/")[: -len("/chat/completions")] + "/models"
    elif probe_url.rstrip("/").endswith("/chat/completions"):
        probe_url = probe_url.rstrip("/")[: -len("/chat/completions")] + "/models"

    t0 = time.monotonic()
    online = False
    reason = "unreachable"
    latency_ms: int | None = None
    try:
        req = Request(probe_url, headers=_openai_headers(), method="GET")
        with urlopen(req, timeout=2.2) as resp:  # nosec B310 -- operator configured endpoint
            if 200 <= getattr(resp, "status", 200) < 300:
                online = True
                reason = "online"
                latency_ms = int((time.monotonic() - t0) * 1000)
            else:
                reason = f"http_{getattr(resp, 'status', 0)}"
    except Exception:
        online = False
        reason = "unreachable"

    result = {
        "configured": True,
        "online": online,
        "accepted": accepted,
        "latency_ms": latency_ms,
        "reason": reason,
    }
    _HEALTH_CACHE["checked_at"] = now
    _HEALTH_CACHE["endpoint"] = endpoint
    _HEALTH_CACHE["result"] = result
    return dict(result)


def _llm_hint(stage: str, context: CoachContext, learner_message: str) -> tuple[str | None, dict[str, int]]:
    endpoint = os.getenv("LOCAL_TUTOR_LLM_URL", "").strip()
    if not endpoint:
        return None, {"llm": 0, "first_token": 0}
    # Skip hammering an already-known offline Colab tunnel so responses never stall on timeouts.
    health = probe_local_llm_health(force=False)
    if not health.get("online"):
        return None, {"llm": 0, "first_token": 0}
    v3_mode = _use_v3_prompt()
    thinking_mode = _use_thinking_scratchpad()
    active_mode = context.response_mode if v3_mode else "guided_retry"
    dialogue_v2 = v3_mode or os.getenv("LOCAL_TUTOR_DIALOGUE_V2", "").casefold() in {"1", "true", "yes"}
    bridge_enabled = (not v3_mode) and os.getenv("LOCAL_TUTOR_BRIDGE_HINTS", "").casefold() in {"1", "true", "yes"}
    situation, move_hint = classify_pedagogical_situation(
        learner_message,
        choice_text=context.choice_text,
        question_text=context.question_text,
    )
    if thinking_mode:
        max_tokens = 900 if active_mode == "direct_explanation" else 768
    else:
        max_tokens = 380 if active_mode == "direct_explanation" else (280 if dialogue_v2 else 96)
    started = time.monotonic()
    first_token_ms: int | None = None
    self_repaired = 0
    try:
        if _is_openai_endpoint(endpoint):
            messages = _context_messages(
                context,
                learner_message,
                pedagogical_move=move_hint if bridge_enabled else None,
            )
            use_stream = os.getenv("LOCAL_TUTOR_LLM_STREAM", "1").casefold() in {"1", "true", "yes"}
            if use_stream:
                parts: list[str] = []
                for sent, ft in stream_openai_dialogue_sentences(
                    endpoint,
                    messages,
                    max_tokens=max_tokens,
                    temperature=0.25,
                    enable_thinking=thinking_mode,
                ):
                    parts.append(sent)
                    if first_token_ms is None:
                        first_token_ms = ft
                text = strip_thinking_block(" ".join(parts))
            else:
                text = _call_openai_once(
                    endpoint,
                    messages,
                    max_tokens=max_tokens,
                    temperature=0.25,
                    enable_thinking=thinking_mode,
                )
        else:
            messages = []
            payload = {"prompt": _prompt(stage, context, learner_message), "max_tokens": max_tokens,
                       "temperature": 0.2, "response_format": "text"}
            target = endpoint.rstrip("/") + "/dialogue" if dialogue_v2 and endpoint.rstrip("/").endswith("8082") else endpoint
            request = Request(target, data=json.dumps(payload).encode("utf-8"),
                              headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(request, timeout=8) as response:  # nosec B310 -- local operator configured endpoint
                decoded = json.loads(response.read().decode("utf-8"))
            text = decoded.get("text") if isinstance(decoded, dict) else None
            first_token_ms = decoded.get("first_token_ms") if isinstance(decoded, dict) else None

        has_evidence = bool(context.source_ids and context.evidence.strip())
        conversation_text = " ".join(
            [str(t.get("content") or "").strip() for t in context.conversation[-6:]] + [learner_message or ""]
        ).strip()

        def _passes(candidate: str | None) -> tuple[bool, tuple[str, ...]]:
            if not isinstance(candidate, str):
                return False, ("non_string_output",)
            if dialogue_v2:
                corr_choice = ""
                if context.correct_letter and context.correct_letter in "ABCDE":
                    idx = "ABCDE".index(context.correct_letter)
                    if idx < len(context.choices):
                        corr_choice = context.choices[idx]
                gate = socra_gate_check(
                    candidate,
                    response_mode=active_mode,
                    has_evidence=has_evidence,
                    forbidden_phrases=(corr_choice,) if active_mode == "guided_retry" and corr_choice else (),
                    check_groundedness=True,
                    question_text=context.question_text,
                    choices=context.choices,
                    evidence_text=context.evidence,
                    conversation_text=conversation_text,
                )
                reasons_list = list(gate.reasons)
                if active_mode == "guided_retry" and corr_choice and audit_semantic_answer_leak(
                    candidate, correct_choice=corr_choice, question_text=context.question_text
                ):
                    reasons_list.append("semantic_answer_leak")
                return (not reasons_list), tuple(reasons_list)
            return _safe_early_question(candidate), (() if _safe_early_question(candidate) else ("single_question_gate",))

        is_safe, reasons = _passes(text)
        if not is_safe and _is_openai_endpoint(endpoint) and isinstance(text, str) and text.strip():
            # 1-step constrained Self-Repair instead of immediately dropping to rigid fallback template.
            self_repaired = 1
            repair_msgs = build_self_repair_messages(messages, text, reasons)
            repaired_text = _call_openai_once(
                endpoint, repair_msgs, max_tokens=max_tokens, temperature=0.1, enable_thinking=thinking_mode
            ).strip()
            repaired_ok, repaired_reasons = _passes(repaired_text)
            _log_flywheel_event(
                question_id=context.question_id,
                situation=situation,
                rejected_reply=text,
                repaired_reply=repaired_text,
                reasons=reasons,
                repaired_ok=repaired_ok,
            )
            if repaired_ok:
                text = repaired_text
                is_safe = True
            else:
                text = repaired_text
                reasons = repaired_reasons

        if not isinstance(text, str) or not is_safe:
            if isinstance(text, str) and text.strip() and not self_repaired:
                _log_flywheel_event(
                    question_id=context.question_id,
                    situation=situation,
                    rejected_reply=text,
                    repaired_reply=None,
                    reasons=reasons,
                    repaired_ok=False,
                )
            return None, {"llm": int((time.monotonic() - started) * 1000), "first_token": first_token_ms or 0, "self_repaired": self_repaired}
        elapsed = int((time.monotonic() - started) * 1000)
        return text.strip()[:900], {
            "llm": elapsed,
            "first_token": first_token_ms if isinstance(first_token_ms, int) else 0,
            "self_repaired": self_repaired,
        }
    except (OSError, URLError, ValueError, json.JSONDecodeError):
        return None, {"llm": int((time.monotonic() - started) * 1000), "first_token": first_token_ms or 0, "self_repaired": self_repaired}


def coach(context: CoachContext, previous_stage: str | None, learner_message: str,
          submit_answer: bool, submitted_choice: str | None, answer_label: str | None,
          answer_choice_text: str | None = None) -> CoachReply:
    stage = next_stage(previous_stage, submit_answer)
    signal = learner_signal(learner_message)
    strategy = coaching_strategy(signal, stage, context.repeat_attempts)
    diagnosed_situation, _ = classify_pedagogical_situation(
        learner_message,
        choice_text=context.choice_text,
        answer_visible=stage == "gerekceli_aciklama",
    )
    resolved_error_type = diagnosed_situation if context.error_type == "genel" else context.error_type
    started = time.monotonic()
    if not context.source_ids:
        text = "Bu soru için öğretmen onaylı MEB kanıtı henüz yok. Soru kökünün senden ne istediğini kendi sözlerinle anlatır mısın?"
        return CoachReply(stage=stage, error_type=resolved_error_type, learner_signal=signal, strategy=strategy,
                          student_prompt=text, short_spoken_text=_spoken_text(text),
                          abstain_reason="approved_source_unavailable",
                          timings_ms={"total": int((time.monotonic() - started) * 1000)})

    # Serving starts deterministic. A locally evaluated adapter can be enabled
    # only explicitly; all non-final adapter output must still be one safe question.
    dialogue_v2 = _use_v3_prompt() or os.getenv("LOCAL_TUTOR_DIALOGUE_V2", "").casefold() in {"1", "true", "yes"}
    use_llm = local_llm_serving_accepted()
    model_text, model_timings = (_llm_hint(stage, context, learner_message)
                                 if use_llm and (_use_v3_prompt() or stage != "gerekceli_aciklama")
                                 else (None, {"llm": 0, "first_token": 0}))
    if model_text and not dialogue_v2 and not _safe_early_question(model_text):
        model_text = None
    text = model_text or _fallback(
        stage, context, submitted_choice,
        answer_label if stage == "gerekceli_aciklama" else None,
        answer_choice_text if stage == "gerekceli_aciklama" else None,
    )
    # Early coaching stays a single question. The brief acknowledgement makes
    # the response responsive without exposing an answer or simulating a
    # psychological assessment.
    if stage != "gerekceli_aciklama" and not (model_text and dialogue_v2):
        text = _acknowledge(signal) + _single_question(text)
    return CoachReply(stage=stage, error_type=resolved_error_type, learner_signal=signal, strategy=strategy,
                      student_prompt=text, short_spoken_text=_spoken_text(text),
                      source_ids=context.source_ids, can_reveal_explanation=stage == "gerekceli_aciklama",
                      provider="local_llm" if model_text else "deterministic",
                      timings_ms={**model_timings, "total": int((time.monotonic() - started) * 1000)})
