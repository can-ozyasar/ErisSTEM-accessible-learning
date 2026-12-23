#!/usr/bin/env python3
"""Loopback-only developer sandbox to chat multi-turn with the active Colab v3 LLM on real Deneme 1-5 questions.

Does NOT touch or bypass production `local_llm_serving_accepted()` gates.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.request
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TRANSCRIPT_LOG = ROOT / "run/v4_live_sandbox_transcripts.jsonl"
TRANSCRIPT_LOG.parent.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "apps/api"))
from app.tutor_prompting import (  # noqa: E402
    ANSWER_LEAK_RE,
    audit_semantic_answer_leak,
    build_tutor_messages_v4,
    build_tutor_messages_v5,
    format_evidence_block,
    is_near_duplicate_reply,
    should_reveal_answer,
    socra_gate_check,
    strip_thinking_block,
)


def _read_env(key: str, default: str = "") -> str:
    env_path = ROOT / ".env"
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.startswith(key + "="):
                return line.split("=", 1)[1].strip()
    return os.getenv(key, default)


def _load_deneme_1_5() -> list[dict[str, Any]]:
    curated: dict[str, list[dict[str, Any]]] = {}
    cur_path = ROOT / "data/private/ayt-history-exam/curated-evidence-deneme-1-5.json"
    if cur_path.is_file():
        curated = json.loads(cur_path.read_text(encoding="utf-8")).get("evidence_by_question", {})
    rationales: dict[str, str] = {}
    rat_path = ROOT / "data/private/ayt-history-exam/teacher-rationales-deneme-1-5.json"
    if rat_path.is_file():
        rationales = json.loads(rat_path.read_text(encoding="utf-8")).get("rationales", {})
    out: list[dict[str, Any]] = []
    for i in range(1, 6):
        pack = json.loads((ROOT / f"data/private/ayt-history-exam/packs/deneme-kitabi-0{i}.json").read_text(encoding="utf-8"))
        for idx, q in enumerate(pack.get("questions", []), 1):
            ev = curated.get(q["id"]) or q.get("evidence") or []
            lbl = q.get("correct_label") or ("ABCDE"[q["correct"]] if isinstance(q.get("correct"), int) else "")
            out.append({
                "id": q["id"],
                "title": f"Deneme {i} — Soru {idx}",
                "question": q["question"],
                "choices": list(q.get("choices") or []),
                "correct_letter": lbl,
                "evidence": ev,
                "teacher_rationale": rationales.get(q["id"]),
            })
    return out


QUESTIONS = _load_deneme_1_5()
BY_ID = {q["id"]: q for q in QUESTIONS}

HTML_PAGE = """<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>ErişSTEM — Canlı v3 Geliştirici Test Alanı (Deneme 1–5)</title>
<style>
  body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:#f4f7fb; color:#0f172a; }
  .wrap { max-width:980px; margin:0 auto; padding:20px; }
  header { background:#0f172a; color:#fff; padding:16px 20px; border-radius:12px; margin-bottom:16px; }
  header h1 { margin:0 0 4px; font-size:20px; }
  header p { margin:0; color:#cbd5e1; font-size:13.5px; }
  .panel { background:#fff; border:1px solid #d8e0ec; border-radius:12px; padding:16px; margin-bottom:14px; }
  select, textarea, button { font-family:inherit; font-size:14px; }
  select { width:100%; padding:8px 10px; border:1px solid #cbd5e1; border-radius:8px; }
  .choices { list-style:none; padding:0; margin:10px 0 0; }
  .choices li { padding:6px 10px; border:1px solid #e2e8f0; border-radius:8px; margin-bottom:6px; cursor:pointer; }
  .choices li.sel { border-color:#2563eb; background:#eff6ff; font-weight:600; }
  .chat { display:flex; flex-direction:column; gap:10px; max-height:420px; overflow-y:auto; padding:6px 0; }
  .msg { padding:10px 14px; border-radius:10px; white-space:pre-wrap; line-height:1.5; }
  .msg.user { background:#dbeafe; align-self:flex-end; max-width:80%; }
  .msg.assistant { background:#f8fafc; border:1px solid #cbd5e1; align-self:flex-start; max-width:92%; }
  .meta { font-size:12px; color:#475569; margin-top:6px; }
  .row { display:flex; gap:8px; margin-top:10px; flex-wrap:wrap; align-items:center; }
  textarea { flex:1; min-height:54px; padding:8px 10px; border:1px solid #cbd5e1; border-radius:8px; }
  button { cursor:pointer; border:none; border-radius:8px; padding:10px 14px; font-weight:600; }
  .b-primary { background:#2563eb; color:#fff; }
  .b-direct { background:#0f766e; color:#fff; }
  .b-reset { background:#e2e8f0; color:#0f172a; }
  details { margin-top:10px; font-size:13px; color:#334155; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>ErişSTEM — Canlı v4 Doğal Öğretmen Test Alanı (Deneme 1–5)</h1>
    <p>Sokratik kafes yok, yapay mod zıplaması yok: çözüm açılınca açık kalır, doğru cevabı bildiğinde onaylar, metin sorularında soru metnini esas alır.</p>
  </header>
  <div class="panel">
    <label for="qsel"><strong>Soru Seç (49 temiz MEB kanıtlı soru):</strong></label>
    <select id="qsel"></select>
    <div id="qtext" style="margin-top:12px;font-weight:600;"></div>
    <ul id="choices" class="choices"></ul>
    <details><summary>MEB Kanıt Kartları & Doğru Cevap (Geliştirici Görünümü)</summary><pre id="evbox" style="white-space:pre-wrap;font-family:inherit;background:#f8fafc;padding:10px;border-radius:8px;"></pre></details>
  </div>
  <div class="panel">
    <div id="chat" class="chat"></div>
    <div class="row">
      <textarea id="input" placeholder="Öğrenci gibi yaz... (Enter ile gönder; örn: 'Bu soruyu anlamadım', 'A ile D arasında kaldım', 'Bilmiyorum cevabı açıkla')"></textarea>
    </div>
    <div class="row">
      <button class="b-primary" onclick="send()">Gönder</button>
      <button class="b-reset" onclick="resetChat()">Sohbeti Sıfırla</button>
    </div>
  </div>
</div>
<script>
let QS = [], cur = null, selChoice = null, history = [], answerRevealed = false;
const L = ['A','B','C','D','E'];
async function init() {
  const r = await fetch('/api/questions');
  QS = await r.json();
  const sel = document.getElementById('qsel');
  sel.innerHTML = QS.map((q,i) => `<option value="${i}">${q.title} — ${q.question.slice(0,75)}...</option>`).join('');
  sel.onchange = () => loadQ(Number(sel.value));
  loadQ(0);
}
function loadQ(i) {
  cur = QS[i]; selChoice = null; history = []; answerRevealed = false;
  document.getElementById('qtext').textContent = cur.question;
  document.getElementById('choices').innerHTML = cur.choices.map((c,idx) =>
    `<li onclick="pickChoice(${idx})" id="ch-${idx}"><strong>${L[idx]})</strong> ${c}</li>`
  ).join('');
  document.getElementById('evbox').textContent = `Doğru Şık: ${cur.correct_letter}\\n\\n` + cur.evidence.map(e => `[${e.source_id} s.${e.page}] ${e.quote}`).join('\\n\\n');
  renderChat();
}
function pickChoice(idx) {
  selChoice = cur.choices[idx];
  cur.choices.forEach((_,i) => document.getElementById('ch-'+i).classList.toggle('sel', i===idx));
}
function resetChat() { history = []; answerRevealed = false; renderChat(); }
function renderChat() {
  const box = document.getElementById('chat');
  box.innerHTML = history.map(m => `<div class="msg ${m.role}">${m.content}${m.meta ? `<div class="meta">${m.meta}</div>` : ''}</div>`).join('');
  box.scrollTop = box.scrollHeight;
}
async function send() {
  const inp = document.getElementById('input');
  const text = inp.value.trim();
  if (!text) return;
  inp.value = '';
  const sendHist = history.map(m => ({role: m.role, content: m.content}));
  history.push({role:'user', content:text});
  history.push({role:'assistant', content:'⏳ Koç yanıt hazırlıyor...'});
  renderChat();
  try {
    const r = await fetch('/api/chat', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({question_id: cur.id, learner_message: text, selected_choice: selChoice, history: sendHist, answer_revealed: answerRevealed})
    });
    const d = await r.json();
    if (d.answer_revealed) answerRevealed = true;
    history[history.length - 1] = {
      role:'assistant',
      content: d.reply || ('Hata: ' + d.error),
      meta: d.error ? '' : `${d.answer_revealed ? 'Çözüm açık' : 'Rehberlik'} | ${d.latency_s} sn${d.semantic_leak ? ' | ⚠️ Anlamsal Sızıntı' : ''}`
    };
  } catch (e) {
    history[history.length - 1] = {role:'assistant', content:'Bağlantı hatası: ' + e};
  }
  renderChat();
}
document.getElementById('input').addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
});
init();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path in ("/", "/index.html"):
            self._send(200, HTML_PAGE.encode("utf-8"), "text/html; charset=utf-8")
            return
        if self.path == "/api/questions":
            self._send(200, json.dumps(QUESTIONS, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
            return
        self._send(404, b"Not found", "text/plain")

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/chat":
            self._send(404, b"Not found", "text/plain")
            return
        length = int(self.headers.get("Content-Length", "0"))
        req_data = json.loads(self.rfile.read(length).decode("utf-8"))
        q = BY_ID[req_data["question_id"]]
        learner_message = req_data.get("learner_message", "")
        lbl = q["correct_letter"]
        history = req_data.get("history") or []
        guided_turns = sum(1 for m in history if m.get("role") == "assistant")
        answer_revealed, student_guess_correct, student_intent = should_reveal_answer(
            learner_message,
            answer_revealed=bool(req_data.get("answer_revealed")),
            correct_letter=lbl,
            guided_turns=guided_turns,
        )
        mode = "direct_explanation" if answer_revealed else "guided_retry"
        corr_ch = q["choices"]["ABCDE".index(lbl)] if lbl in "ABCDE" and "ABCDE".index(lbl) < len(q["choices"]) else ""
        pv = _read_env("LOCAL_TUTOR_PROMPT_VERSION", "v5").casefold().strip()
        enable_thinking = pv == "v5"
        builder = build_tutor_messages_v5 if pv == "v5" else build_tutor_messages_v4
        msgs = builder(
            question_text=q["question"],
            choices=q["choices"],
            evidence=q["evidence"],
            answer_revealed=answer_revealed,
            correct_letter=lbl,
            student_guess_correct=student_guess_correct,
            history=history,
            learner_message=learner_message,
            selected_choice_text=req_data.get("selected_choice"),
            teacher_rationale=q.get("teacher_rationale"),
            student_intent=student_intent,
        )
        url = _read_env("LOCAL_TUTOR_LLM_URL")
        model = _read_env("LOCAL_TUTOR_LLM_MODEL", "eristem-history-coach")
        t0 = time.monotonic()
        try:
            def _call_llm(call_msgs: list[dict[str, str]], temp: float) -> str:
                max_tok = (900 if mode == "direct_explanation" else 768) if enable_thinking else (420 if mode == "direct_explanation" else 240)
                payload = {
                    "model": model,
                    "messages": call_msgs,
                    "temperature": 0.6 if enable_thinking else temp,
                    "top_p": 0.95 if enable_thinking else 0.85,
                    "top_k": 20,
                    "min_p": 0.0,
                    "presence_penalty": 0.0 if enable_thinking else 0.20,
                    "repeat_penalty": 1.0 if enable_thinking else 1.08,
                    "max_tokens": max_tok,
                    "chat_template_kwargs": {"enable_thinking": enable_thinking},
                }
                req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=90) as resp:  # nosec B310
                    raw = str(json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"]).strip()
                return strip_thinking_block(raw) if enable_thinking else raw

            reply = _call_llm(msgs, 0.45)
            if mode == "guided_retry" and ANSWER_LEAK_RE.search(reply):
                noleak_msgs = list(msgs)
                noleak_msgs[0] = {
                    "role": "system",
                    "content": noleak_msgs[0]["content"]
                    + "\n\nÖNEMLİ: Çözüm henüz kapalı. Şık harfi (A, B, C, D, E) veya doğru cevabı söylemeden yalnızca kısa kavram bilgisi ve yönlendirme ver.",
                }
                reply = _call_llm(noleak_msgs, 0.35)
            elif is_near_duplicate_reply(reply, history):
                retry_msgs = list(msgs)
                retry_msgs[0] = {
                    "role": "system",
                    "content": retry_msgs[0]["content"]
                    + "\n\nÖNEMLİ: Bir önceki yanıtını tekrarlama; öğrencinin son cümlesine farklı bir açıdan, tek bir somut yeni bilgi veya karşı örnek vererek yanıtla.",
                }
                reply = _call_llm(retry_msgs, 0.70)
            dt = round(time.monotonic() - t0, 2)
            ev_text = format_evidence_block(q["evidence"])
            gate = socra_gate_check(
                reply,
                response_mode=mode,
                has_evidence=bool(q["evidence"]),
                forbidden_phrases=(corr_ch,) if mode == "guided_retry" else (),
                check_groundedness=True,
                question_text=q["question"],
                choices=q["choices"],
                evidence_text=ev_text,
            )
            sem_leak = mode == "guided_retry" and audit_semantic_answer_leak(reply, correct_choice=corr_ch, question_text=q["question"])
            record = {
                "timestamp_utc": datetime.now(UTC).isoformat(),
                "question_id": q["id"],
                "title": q["title"],
                "correct_letter": lbl,
                "turn": len(req_data.get("history") or []) // 2 + 1,
                "mode": mode,
                "selected_choice": req_data.get("selected_choice"),
                "learner_message": learner_message,
                "reply": reply,
                "latency_s": dt,
                "gate_ok": gate.ok,
                "reasons": list(gate.reasons),
                "grounded_issues": list(gate.grounded_issues),
                "semantic_leak": sem_leak,
            }
            with TRANSCRIPT_LOG.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            self._send(200, json.dumps({
                "reply": reply, "mode": mode, "answer_revealed": answer_revealed, "latency_s": dt, "gate_ok": gate.ok, "reasons": list(gate.reasons), "semantic_leak": sem_leak,
            }, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
        except Exception as exc:  # noqa: BLE001
            self._send(500, json.dumps({"error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


if __name__ == "__main__":
    print("Canlı 14B v3 Geliştirici Test Alanı hazır: http://127.0.0.1:8768", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8768), Handler).serve_forever()
