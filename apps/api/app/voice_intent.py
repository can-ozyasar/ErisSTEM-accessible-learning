"""Hybrid LLM-backed natural Turkish voice intent resolver for ErişSTEM VoiceCane."""
from __future__ import annotations

import json
import os
import re
import urllib.request
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from .deepseek_exam_coach import is_configured as deepseek_coach_enabled

# Safe, non-destructive voice intents that the LLM fallback is allowed to emit.
SAFE_GLOBAL_INTENTS: tuple[str, ...] = (
    "open_exam",
    "open_bank",
    "open_history",
    "open_writing",
    "open_coach",
    "ask_hint",
    "start_exam",
    "restart_exam",
    "back",
    "where_am_i",
    "read_screen",
    "repeat_last",
    "help",
    "read_selected",
    "show_choices",
    "stop_audio",
    "next_question",
    "previous_question",
    "next_page",
    "previous_page",
    "next_unit",
    "previous_unit",
    "read_time",
    "explain_answer",
    "read_summary",
    "next_wrong",
    "flag_question",
    "open_source",
    "focus_writing",
    "read_written",
    "text_larger",
    "text_smaller",
    "toggle_dark",
    "toggle_contrast",
    "speech_faster",
    "speech_slower",
    "speech_normal",
    "enable_explore",
    "disable_explore",
    "read_choice",
    "select_choice",
    "go_question",
    "go_page",
    "select_pack",
)
SAFE_INTENT_SET = frozenset(SAFE_GLOBAL_INTENTS)
CHOICE_LABELS = frozenset({"A", "B", "C", "D", "E"})

INTENT_DESCRIPTIONS: dict[str, str] = {
    "open_exam": "Deneme / sınav pratiği ekranını aç",
    "open_bank": "Soru bankası ekranını aç",
    "open_history": "Tarih kitabı / konu anlatımı ekranını aç",
    "open_writing": "Not alma / Braille yazma ekranını aç",
    "open_coach": "Tarih koçuyla adım adım soru çöz",
    "ask_hint": "Soruda ipucu iste",
    "start_exam": "Seçili denemeyi / provayı başlat",
    "restart_exam": "Yeni deneme / denemeyi yeniden başlat",
    "back": "Ana menüye / kütüphaneye dön",
    "where_am_i": "Hangi ekranda olduğunu söyle",
    "read_screen": "Ekranı / içeriği sesli oku",
    "repeat_last": "Son söylenen cümleyi tekrarla",
    "help": "Bu ekranda neler yapılabileceğini anlat",
    "read_selected": "Mevcut soruyu veya metni oku",
    "show_choices": "Tüm şıkları / seçenekleri oku",
    "stop_audio": "Sesli okumayı durdur",
    "next_question": "Sonraki soruya geç",
    "previous_question": "Önceki soruya dön",
    "next_page": "Sonraki sayfaya geç",
    "previous_page": "Önceki sayfaya dön",
    "next_unit": "Sonraki bölüme geç",
    "previous_unit": "Önceki bölüme dön",
    "read_time": "Kalan süreyi söyle",
    "explain_answer": "Doğru cevabı ve açıklamayı oku",
    "read_summary": "Deneme sonuç özetini oku",
    "next_wrong": "Sonraki yanlış soruya geç",
    "flag_question": "Soruyu gözden geçirmek için işaretle",
    "focus_writing": "Yazma alanına odaklan",
    "read_written": "Yazılan notu oku",
    "text_larger": "Yazı boyutunu büyüt",
    "text_smaller": "Yazı boyutunu küçült",
    "toggle_dark": "Karanlık / aydınlık modu değiştir",
    "toggle_contrast": "Yüksek kontrastı aç veya kapat",
    "speech_faster": "Okuma hızını artır",
    "speech_slower": "Okuma hızını yavaşlat",
    "speech_normal": "Okuma hızını normale döndür",
    "enable_explore": "Ekran okuyucuyu aç",
    "disable_explore": "Ekran okuyucuyu kapat",
    "open_source": "MEB kaynak kanıtını aç ve oku",
    "read_choice": "Belirli bir şıkkı oku (label: A/B/C/D/E)",
    "select_choice": "Belirli bir şıkkı seç (label: A/B/C/D/E)",
    "go_question": "Belirli numaralı soruya git (number: 1-120)",
    "go_page": "Belirli numaralı sayfaya git (number: 1-300)",
    "select_pack": "Belirli deneme/test paketini seç (query, opsiyonel number)",
}


class VoiceIntentRequest(BaseModel):
    transcript: str = Field(min_length=1, max_length=240)
    screen_id: str = Field(default="unknown", max_length=64)
    screen_summary: str = Field(default="", max_length=320)
    available_kinds: list[str] = Field(default_factory=list, max_length=60)
    use_deepseek: bool = False


class VoiceIntentResponse(BaseModel):
    matched: bool = False
    intent: dict[str, Any] | None = None
    spoken_reply: str | None = None
    provider: str = "none"


def _allowed_kinds_for_request(req: VoiceIntentRequest) -> list[str]:
    base = [
        "open_exam", "open_bank", "open_history", "open_writing", "open_coach",
        "back", "where_am_i", "read_screen", "repeat_last", "help", "stop_audio",
        "text_larger", "text_smaller", "toggle_dark", "toggle_contrast",
    ]
    seen: set[str] = set()
    ordered: list[str] = []
    for k in [*req.available_kinds, *base]:
        if k in SAFE_INTENT_SET and k not in seen:
            seen.add(k)
            ordered.append(k)
    return ordered


def _build_messages(req: VoiceIntentRequest, allowed: list[str]) -> list[dict[str, str]]:
    catalog = "\n".join(f"- {k}: {INTENT_DESCRIPTIONS.get(k, k)}" for k in allowed)
    system_prompt = (
        "Sen ErişSTEM görme engelli öğrenci uygulamasının hızlı Türkçe sesli komut yönlendiricisisin. "
        "Öğrencinin söylediğinde konuşma tanıma (STT) kaynaklı küçük harf/kelime hataları olabilir "
        "(ör. 'döneme' -> 'deneme', 'koç ve' -> 'koçla', 'soru banka' -> 'soru bankası'). "
        "Yalnızca geçerli tek bir JSON nesnesi döndür, başka hiçbir metin yazma.\n"
        "Şema: {\"kind\": \"<listedeki_kod_veya_none>\", \"label\": \"A|B|C|D|E\", \"number\": 1, \"query\": \"\", \"reply\": \"\"}\n"
        "Kurallar:\n"
        "- Öğrencinin niyeti listedeki bir eyleme uyuyorsa o 'kind' değerini seç.\n"
        "- Sadece read_choice/select_choice için 'label', sadece go_question/go_page/select_pack için 'number' ekle.\n"
        "- Hiçbir eyleme uymuyorsa kind='none' ver ve 'reply' alanına 1 kısa, sıcak Türkçe yönlendirme cümlesi yaz.\n"
        f"İzinli eylemler:\n{catalog}"
    )
    user_prompt = (
        f"Ekran: {req.screen_id}\n"
        f"Durum: {req.screen_summary or 'ErişSTEM öğrenci ekranı'}\n"
        f"Öğrenci dedi ki: \"{req.transcript.strip()}\""
    )
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def _extract_json_object(raw: str) -> dict[str, Any] | None:
    text = raw.strip()
    if not text:
        return None
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE | re.DOTALL).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        parsed = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def _validate_intent(parsed: dict[str, Any], allowed: set[str]) -> tuple[dict[str, Any] | None, str | None]:
    kind = str(parsed.get("kind") or "").strip()
    reply_raw = parsed.get("reply")
    reply = str(reply_raw).strip()[:220] if isinstance(reply_raw, str) and reply_raw.strip() else None

    if not kind or kind == "none" or kind not in allowed:
        return None, reply

    if kind in {"read_choice", "select_choice"}:
        label = str(parsed.get("label") or "").strip().upper()
        if label not in CHOICE_LABELS:
            return None, reply
        return {"kind": kind, "label": label}, None

    if kind in {"go_question", "go_page"}:
        try:
            num = int(parsed.get("number"))
        except (TypeError, ValueError):
            return None, reply
        limit = 120 if kind == "go_question" else 300
        if not (1 <= num <= limit):
            return None, reply
        return {"kind": kind, "number": num}, None

    if kind == "select_pack":
        query = str(parsed.get("query") or "").strip()[:80]
        intent: dict[str, Any] = {"kind": "select_pack", "query": query}
        if parsed.get("number") is not None:
            try:
                num = int(parsed["number"])
                if 1 <= num <= 2030:
                    intent["number"] = num
            except (TypeError, ValueError):
                pass
        if not query and "number" not in intent:
            return None, reply
        return intent, None

    return {"kind": kind}, None


def _call_openai_compat(
    *,
    url: str,
    model: str,
    messages: list[dict[str, str]],
    api_key: str = "",
    disable_thinking: bool = False,
    timeout_s: float = 5.0,
) -> str | None:
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": 0.0,
        "max_tokens": 56,
    }
    if disable_thinking:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            if resp.status != 200:
                return None
            data = json.loads(resp.read().decode("utf-8"))
            choices = data.get("choices") or []
            if not choices:
                return None
            msg = choices[0].get("message") or {}
            content = msg.get("content")
            return content.strip() if isinstance(content, str) and content.strip() else None
    except Exception:
        return None


def resolve_voice_intent(req: VoiceIntentRequest) -> VoiceIntentResponse:
    allowed = _allowed_kinds_for_request(req)
    allowed_set = set(allowed)
    messages = _build_messages(req, allowed)

    raw_reply: str | None = None
    provider = "none"

    if req.use_deepseek and deepseek_coach_enabled():
        api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
        base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/")
        if api_key:
            raw_reply = _call_openai_compat(
                url=f"{base_url}/chat/completions",
                model=os.getenv("DEEPSEEK_VOICE_MODEL", "deepseek-chat"),
                messages=messages,
                api_key=api_key,
                disable_thinking=False,
                timeout_s=5.0,
            )
            if raw_reply:
                provider = "deepseek_manual"

    if raw_reply is None:
        ollama_url = os.getenv(
            "VOICE_INTENT_OLLAMA_URL",
            "http://host.docker.internal:11434/v1/chat/completions",
        ).strip()
        ollama_model = os.getenv("VOICE_INTENT_OLLAMA_MODEL", "qwen2.5:1.5b").strip() or "qwen2.5:1.5b"
        if ollama_url and ollama_url.casefold() != "off":
            raw_reply = _call_openai_compat(
                url=ollama_url,
                model=ollama_model,
                messages=messages,
                disable_thinking=False,
                timeout_s=4.5,
            )
            if raw_reply:
                provider = "local_ollama"

    if raw_reply is None:
        local_url = os.getenv("LOCAL_TUTOR_LLM_URL", "").strip()
        local_fmt = os.getenv("LOCAL_TUTOR_LLM_FORMAT", "").casefold().strip()
        local_model = os.getenv("LOCAL_TUTOR_LLM_MODEL", "eristem-history-coach").strip() or "eristem-history-coach"
        if local_url and (local_fmt == "openai" or "/v1/chat/completions" in local_url):
            api_key = os.getenv("LOCAL_TUTOR_LLM_API_KEY", "").strip()
            raw_reply = _call_openai_compat(
                url=local_url,
                model=local_model,
                messages=messages,
                api_key=api_key,
                disable_thinking=True,
                timeout_s=9.0,
            )
            if raw_reply:
                provider = "local_llm"

    if not raw_reply:
        return VoiceIntentResponse(matched=False, intent=None, spoken_reply=None, provider="none")

    parsed = _extract_json_object(raw_reply)
    if not parsed:
        return VoiceIntentResponse(matched=False, intent=None, spoken_reply=None, provider=provider)

    intent, spoken_reply = _validate_intent(parsed, allowed_set)
    return VoiceIntentResponse(
        matched=intent is not None,
        intent=intent,
        spoken_reply=spoken_reply,
        provider=provider,
    )


def voice_intent_router() -> APIRouter:
    router = APIRouter(tags=["voice-intent"])

    @router.post("/v1/student/voice/intent", response_model=VoiceIntentResponse)
    def post_voice_intent(req: VoiceIntentRequest) -> VoiceIntentResponse:
        return resolve_voice_intent(req)

    return router
