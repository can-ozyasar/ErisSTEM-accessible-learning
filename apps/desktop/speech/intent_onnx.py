#!/usr/bin/env python3
"""
Persistent, ultra-low-latency (~34 ms CPU) local Turkish intent router for ErişSTEM Desktop.
Uses fine-tuned BERTurk 110M ONNX INT8 (106 MB disk, ~205 MB RSS) with zero cloud or Ollama dependency.
Protocol: newline-delimited JSON over stdin/stdout.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

DEFAULT_THRESHOLD = float(os.environ.get("ERISTEM_INTENT_THRESHOLD", "0.55"))
SENSITIVE_SETTING_KINDS = {
    "toggle_dark", "toggle_contrast", "text_larger", "text_smaller",
    "speech_faster", "speech_slower", "disable_explore", "disable_assistant", "disable_wake",
}
SENSITIVE_THRESHOLD = 0.88

ONES = {"bir": 1, "iki": 2, "üç": 3, "uc": 3, "dört": 4, "dort": 4, "beş": 5, "bes": 5, "altı": 6, "alti": 6, "yedi": 7, "sekiz": 8, "dokuz": 9}
TENS = {"on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "kirk": 40, "elli": 50, "altmış": 60, "altmis": 60, "yetmiş": 70, "yetmis": 70, "seksen": 80, "doksan": 90}
ORDINALS = {
    "birinci": 1, "ilk": 1, "ikinci": 2, "üçüncü": 3, "ucuncu": 3, "dördüncü": 4, "dorduncu": 4,
    "beşinci": 5, "besinci": 5, "altıncı": 6, "altinci": 6, "yedinci": 7, "sekizinci": 8, "dokuzuncu": 9, "onuncu": 10,
}


def map_screen_id(screen_id: str) -> str:
    s = (screen_id or "").lower()
    if s == "entry":
        return "giris"
    if s == "student-hub":
        return "ana_menu"
    if s.startswith("exam-setup"):
        return "deneme_kurulum"
    if s.startswith("exam-q"):
        return "deneme_aktif"
    if s == "exam-finished":
        return "deneme_sonuc"
    if s.startswith("qbank") or s.startswith("question-bank"):
        return "soru_bankasi"
    if s.startswith("history"):
        return "tarih_kitabi"
    if s.startswith("writing"):
        return "yazma_alani"
    return "ana_menu"


def extract_letter(text: str) -> str | None:
    norm = re.sub(r"[^a-zçğıöşü0-9\s]", " ", text.lower())
    m = re.search(r"\b([a-e])\b", norm)
    if m:
        return m.group(1).upper()
    ordinal_map = {"birinci": "A", "ilk": "A", "ikinci": "B", "üçüncü": "C", "ucuncu": "C", "dördüncü": "D", "dorduncu": "D", "beşinci": "E", "besinci": "E"}
    for word, letter in ordinal_map.items():
        if re.search(rf"\b{word}\b", norm):
            return letter
    return None


def extract_number(text: str) -> int | None:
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


def main() -> int:
    model_dir = Path(os.environ.get("ERISTEM_INTENT_MODEL_DIR", str(Path(__file__).resolve().parent.parent / "models" / "intent-router")))
    onnx_path = model_dir / "model_int8.onnx"
    tok_path = model_dir / "tokenizer.json"
    meta_path = model_dir / "router_meta.json"
    if not (onnx_path.exists() and tok_path.exists() and meta_path.exists()):
        sys.stdout.write(json.dumps({"type": "error", "message": f"ONNX intent model missing in {model_dir}"}) + "\n")
        sys.stdout.flush()
        return 1

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    none_id = int(meta["none_id"])
    id2label = {int(k): v for k, v in meta["id2label"].items()}

    tokenizer = Tokenizer.from_file(str(tok_path))
    tokenizer.enable_truncation(max_length=64)

    sess_opts = ort.SessionOptions()
    sess_opts.intra_op_num_threads = min(4, os.cpu_count() or 4)
    sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    sess = ort.InferenceSession(str(onnx_path), sess_options=sess_opts, providers=["CPUExecutionProvider"])

    # Warmup once
    enc = tokenizer.encode("[ekran: ana_menu] neredeyim")
    _ = sess.run(["logits"], {
        "input_ids": np.array([enc.ids], dtype=np.int64),
        "attention_mask": np.array([enc.attention_mask], dtype=np.int64),
    })

    sys.stdout.write(json.dumps({"type": "ready", "threshold": DEFAULT_THRESHOLD, "num_labels": len(id2label)}) + "\n")
    sys.stdout.flush()

    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        req_id = req.get("id")
        transcript = str(req.get("transcript") or "").strip()[:240]
        screen_id = str(req.get("screen_id") or "")
        allowed_kinds = set(str(k.get("kind")) for k in (req.get("kinds") or []) if isinstance(k, dict) and k.get("kind"))

        if not transcript:
            sys.stdout.write(json.dumps({"id": req_id, "matched": False, "intent": None, "provider": "berturk_onnx_int8"}) + "\n")
            sys.stdout.flush()
            continue

        t0 = time.perf_counter()
        screen_tag = map_screen_id(screen_id)
        enc = tokenizer.encode(f"[ekran: {screen_tag}] {transcript}")
        logits = sess.run(["logits"], {
            "input_ids": np.array([enc.ids], dtype=np.int64),
            "attention_mask": np.array([enc.attention_mask], dtype=np.int64),
        })[0][0]
        ex = np.exp(logits - np.max(logits))
        probs = ex / np.sum(ex)
        pred_id = int(np.argmax(probs))
        conf = float(probs[pred_id])
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        kind = id2label.get(pred_id, "none")
        req_threshold = SENSITIVE_THRESHOLD if kind in SENSITIVE_SETTING_KINDS else DEFAULT_THRESHOLD
        if pred_id == none_id or conf < req_threshold:
            resp = {"id": req_id, "matched": False, "intent": None, "confidence": round(conf, 3), "provider": "berturk_onnx_int8", "latency_ms": latency_ms}
        elif allowed_kinds and kind not in allowed_kinds:
            resp = {"id": req_id, "matched": False, "intent": None, "confidence": round(conf, 3), "rejected_kind": kind, "provider": "berturk_onnx_int8", "latency_ms": latency_ms}
        else:
            intent: dict[str, object] = {"kind": kind}
            if kind in ("read_choice", "select_choice"):
                letter = extract_letter(transcript)
                if not letter:
                    resp = {"id": req_id, "matched": False, "intent": None, "confidence": round(conf, 3), "provider": "berturk_onnx_int8", "latency_ms": latency_ms}
                else:
                    intent["label"] = letter
                    resp = {"id": req_id, "matched": True, "intent": intent, "confidence": round(conf, 3), "provider": "berturk_onnx_int8", "latency_ms": latency_ms}
            elif kind in ("go_question", "go_page", "select_region"):
                num = extract_number(transcript)
                if num is None:
                    resp = {"id": req_id, "matched": False, "intent": None, "confidence": round(conf, 3), "provider": "berturk_onnx_int8", "latency_ms": latency_ms}
                else:
                    intent["number"] = num
                    resp = {"id": req_id, "matched": True, "intent": intent, "confidence": round(conf, 3), "provider": "berturk_onnx_int8", "latency_ms": latency_ms}
            else:
                resp = {"id": req_id, "matched": True, "intent": intent, "confidence": round(conf, 3), "provider": "berturk_onnx_int8", "latency_ms": latency_ms}

        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
