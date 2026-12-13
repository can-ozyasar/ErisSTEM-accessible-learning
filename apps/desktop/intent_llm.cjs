"use strict";
/**
 * Schema-constrained local intent LLM (Ollama structured outputs).
 * The model can only emit {kind ∈ screen-allowed kinds ∪ none, label ∈ A-E, number}. Free text is never executed.
 * Shared by the Electron main process and scripts/eval_intent_llm.cjs so what we measure is what ships.
 */

const DEFAULT_MODEL = "qwen2.5:1.5b";

function sanitizeKinds(rawKinds) {
  if (!Array.isArray(rawKinds)) return [];
  const seen = new Set();
  const out = [];
  for (const item of rawKinds) {
    if (!item || typeof item.kind !== "string" || !/^[a-z_]{2,40}$/.test(item.kind) || seen.has(item.kind)) continue;
    seen.add(item.kind);
    out.push({ kind: item.kind, desc: String(item.desc ?? "").slice(0, 140), slot: item.slot === "number" || item.slot === "letter" ? item.slot : undefined });
    if (out.length >= 40) break;
  }
  return out;
}

function buildOllamaRequest(payload, model = DEFAULT_MODEL) {
  const transcript = typeof payload?.transcript === "string" ? payload.transcript.trim().slice(0, 240) : "";
  const kinds = sanitizeKinds(payload?.kinds);
  if (!transcript || !kinds.length) return null;
  const screen = typeof payload?.screen_summary === "string" ? payload.screen_summary.slice(0, 140) : "";
  const system = [
    "ErişSTEM görme engelli öğrenci sesli komut yönlendiricisi. Sadece tek satır JSON döndür: {\"kind\":\"kod_veya_none\",\"label\":\"\",\"number\":0}.",
    "Yalnız listedeki kodlardan birini seç; hiçbiri uymuyorsa kind=\"none\" ver.",
    screen ? `Ekran: ${screen}` : "",
    "Örnekler:",
    "\"zamanım yetecek mi\" -> {\"kind\":\"read_time\"}",
    "\"bunu bırakıp sonrakine bakayım\" -> {\"kind\":\"next_question\"}",
    "\"ekran çok parlak gözüm yoruldu\" -> {\"kind\":\"toggle_dark\"}",
    "\"bugün hava güzel\" -> {\"kind\":\"none\"}",
    "Kodlar:",
    ...kinds.map(item => `${item.kind}: ${item.desc}${item.slot === "letter" ? " (label:A-E)" : item.slot === "number" ? " (number:int)" : ""}`),
  ].filter(Boolean).join("\n");
  return {
    model,
    stream: false,
    keep_alive: "30m",
    format: "json",
    options: { temperature: 0, num_predict: 28, num_ctx: 1536, seed: 7 },
    messages: [
      { role: "system", content: system },
      { role: "user", content: transcript },
    ],
  };
}

/** Returns { matched, intent } where intent is the raw suggestion; the renderer re-validates it against the typed whitelist. */
function parseOllamaIntent(data, payload) {
  const content = data?.message?.content;
  if (typeof content !== "string") return { matched: false, intent: null };
  let parsed;
  try { parsed = JSON.parse(content); } catch { return { matched: false, intent: null }; }
  const allowed = new Set(sanitizeKinds(payload?.kinds).map(item => item.kind));
  const kind = typeof parsed?.kind === "string" ? parsed.kind : "none";
  if (kind === "none" || !allowed.has(kind)) return { matched: false, intent: null };
  const intent = { kind };
  if (typeof parsed.label === "string" && /^[A-E]$/.test(parsed.label)) intent.label = parsed.label;
  if (Number.isInteger(parsed.number)) intent.number = parsed.number;
  return { matched: true, intent };
}

module.exports = { DEFAULT_MODEL, buildOllamaRequest, parseOllamaIntent, sanitizeKinds };
