"""Standalone offline CPU inference for ErişSTEM BERTurk 110M ONNX INT8 Intent Router.

Zero PyTorch / zero GPU / zero cloud dependency. Uses only `onnxruntime`, `tokenizers`, and `numpy`.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

SENSITIVE_SETTING_KINDS = frozenset({
    "toggle_dark",
    "toggle_contrast",
    "text_larger",
    "text_smaller",
    "speech_faster",
    "speech_slower",
    "disable_explore",
    "disable_assistant",
    "disable_wake",
})

ONES = {
    "bir": 1, "iki": 2, "üç": 3, "uc": 3, "dört": 4, "dort": 4,
    "beş": 5, "bes": 5, "altı": 6, "alti": 6, "yedi": 7, "sekiz": 8, "dokuz": 9,
}
TENS = {
    "on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "kirk": 40,
    "elli": 50, "altmış": 60, "altmis": 60, "yetmiş": 70, "yetmis": 70,
    "seksen": 80, "doksan": 90,
}
ORDINALS = {
    "birinci": 1, "ilk": 1, "ikinci": 2, "üçüncü": 3, "ucuncu": 3,
    "dördüncü": 4, "dorduncu": 4, "beşinci": 5, "besinci": 5,
    "altıncı": 6, "altinci": 6, "yedinci": 7, "sekizinci": 8,
    "dokuzuncu": 9, "onuncu": 10,
}


def extract_choice_letter(text: str) -> str | None:
    """Extract A-E choice label from Turkish text or ordinal words."""
    norm = re.sub(r"[^a-zçğıöşü0-9\s]", " ", text.lower())
    m = re.search(r"\b([a-e])\b", norm)
    if m:
        return m.group(1).upper()
    ordinal_map = {
        "birinci": "A", "ilk": "A", "ikinci": "B",
        "üçüncü": "C", "ucuncu": "C", "dördüncü": "D", "dorduncu": "D",
        "beşinci": "E", "besinci": "E",
    }
    for word, letter in ordinal_map.items():
        if re.search(rf"\b{word}\b", norm):
            return letter
    return None


def extract_turkish_number(text: str) -> int | None:
    """Extract Arabic digits or spelled-out Turkish numbers/ordinals (1..999)."""
    norm = re.sub(r"[^a-zçğıöşü0-9\s]", " ", text.lower()).strip()
    m = re.search(r"\b(\d{1,3})\b", norm)
    if m:
        return int(m.group(1))
    words = [re.sub(r"(inci|ıncı|uncu|üncü)(?:y[ıiuü])?$", r"\1", w) for w in norm.split()]
    for w in words:
        if w in ORDINALS:
            return ORDINALS[w]
    for i in range(len(words)):
        total = 0
        j = i
        if j < len(words) and words[j] == "yüz":
            total += 100
            j += 1
        elif j + 1 < len(words) and words[j] in ONES and words[j + 1] == "yüz":
            total += ONES[words[j]] * 100
            j += 2
        if j < len(words) and words[j] in TENS:
            total += TENS[words[j]]
            j += 1
        if j < len(words) and words[j] in ONES:
            total += ONES[words[j]]
            j += 1
        elif j < len(words) and words[j] in ORDINALS:
            total += ORDINALS[words[j]]
            j += 1
        if total > 0:
            return total
    return None


@dataclass(frozen=True)
class IntentPrediction:
    matched: bool
    kind: str
    confidence: float
    slot_label: str | None = None
    slot_number: int | None = None


class EristemIntentRouter:
    """Screen-aware 60-class Turkish voice intent router running on CPU via ONNX Runtime INT8."""

    @classmethod
    def from_hub(
        cls,
        repo_id: str,
        *,
        revision: str | None = None,
        threshold: float = 0.55,
        sensitive_threshold: float = 0.88,
        num_threads: int = 4,
    ) -> "EristemIntentRouter":
        """Download model files from Hugging Face Hub and initialize the router."""
        from huggingface_hub import snapshot_download

        local_dir = snapshot_download(
            repo_id=repo_id,
            revision=revision,
            allow_patterns=["model_int8.onnx", "tokenizer.json", "tokenizer_config.json", "router_meta.json"],
        )
        return cls(
            local_dir,
            threshold=threshold,
            sensitive_threshold=sensitive_threshold,
            num_threads=num_threads,
        )

    def __init__(
        self,
        model_dir: str | Path | None = None,
        *,
        threshold: float = 0.55,
        sensitive_threshold: float = 0.88,
        num_threads: int = 4,
    ) -> None:
        self.model_dir = Path(model_dir) if model_dir else Path(__file__).resolve().parent
        self.threshold = threshold
        self.sensitive_threshold = sensitive_threshold

        meta = json.loads((self.model_dir / "router_meta.json").read_text(encoding="utf-8"))
        self.none_id = int(meta["none_id"])
        self.id2label = {int(k): v for k, v in meta["id2label"].items()}

        self.tokenizer = Tokenizer.from_file(str(self.model_dir / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=64)

        sess_opts = ort.SessionOptions()
        sess_opts.intra_op_num_threads = min(num_threads, os.cpu_count() or num_threads)
        sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self.session = ort.InferenceSession(
            str(self.model_dir / "model_int8.onnx"),
            sess_options=sess_opts,
            providers=["CPUExecutionProvider"],
        )

    def predict(
        self,
        transcript: str,
        *,
        screen: str = "ana_menu",
        allowed_kinds: Iterable[str] | None = None,
    ) -> IntentPrediction:
        """Classify a Turkish utterance conditioned on screen context.

        Valid `screen` tags seen during training:
        `giris`, `ana_menu`, `deneme_kurulum`, `deneme_aktif`, `deneme_sonuc`,
        `soru_bankasi`, `tarih_kitabi`, `yazma_alani`.
        """
        clean = (transcript or "").strip()[:240]
        if not clean:
            return IntentPrediction(matched=False, kind="none", confidence=1.0)

        enc = self.tokenizer.encode(f"[ekran: {screen}] {clean}")
        logits = self.session.run(
            ["logits"],
            {
                "input_ids": np.array([enc.ids], dtype=np.int64),
                "attention_mask": np.array([enc.attention_mask], dtype=np.int64),
            },
        )[0][0]
        ex = np.exp(logits - np.max(logits))
        probs = ex / np.sum(ex)

        pred_id = int(np.argmax(probs))
        conf = float(probs[pred_id])
        label = self.id2label[pred_id]

        req_threshold = self.sensitive_threshold if label in SENSITIVE_SETTING_KINDS else self.threshold
        if pred_id == self.none_id or conf < req_threshold:
            return IntentPrediction(matched=False, kind="none", confidence=round(conf, 4))

        if allowed_kinds is not None and label not in set(allowed_kinds):
            return IntentPrediction(matched=False, kind="none", confidence=round(conf, 4))

        slot_label: str | None = None
        slot_number: int | None = None
        if label in {"select_choice", "read_choice"}:
            slot_label = extract_choice_letter(clean)
            if slot_label is None:
                return IntentPrediction(matched=False, kind="none", confidence=round(conf, 4))
        elif label in {"go_page", "go_question", "select_region"}:
            slot_number = extract_turkish_number(clean)
            if slot_number is None or not (1 <= slot_number <= 300):
                return IntentPrediction(matched=False, kind="none", confidence=round(conf, 4))

        return IntentPrediction(
            matched=True,
            kind=label,
            confidence=round(conf, 4),
            slot_label=slot_label,
            slot_number=slot_number,
        )


if __name__ == "__main__":
    router = EristemIntentRouter()
    examples = [
        ("deneme_aktif", "cevap seçeneklerini baştan duymak istiyorum"),
        ("deneme_aktif", "yedinci soruya atlayalım"),
        ("tarih_kitabi", "elli üçüncü sayfaya bakmak istiyorum"),
        ("deneme_aktif", "annem yemeğe çağırıyor"),
    ]
    for scr, utt in examples:
        print(scr, "|", utt, "->", router.predict(utt, screen=scr))
