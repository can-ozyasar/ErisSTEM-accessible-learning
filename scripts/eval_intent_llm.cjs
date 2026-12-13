#!/usr/bin/env node
// Measures the schema-constrained local LLM tier (Ollama) on free-form utterances the rule engine does not cover.
// Usage: node scripts/eval_intent_llm.cjs [model]   -> writes reports/intent_llm_eval.json
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");
const vm = require("node:vm");
const ts = require("../apps/web/node_modules/typescript");
const llm = require("../apps/desktop/intent_llm.cjs");

const srcDir = path.join(__dirname, "../apps/web/src");
const cache = new Map();
function load(file) {
  if (cache.has(file)) return cache.get(file);
  const full = path.join(srcDir, file);
  if (file.endsWith(".json")) { const d = JSON.parse(fs.readFileSync(full, "utf8")); cache.set(file, d); return d; }
  const out = ts.transpileModule(fs.readFileSync(`${full}.ts`, "utf8"), { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, esModuleInterop: true } }).outputText;
  const mod = { exports: {} };
  vm.runInNewContext(out, { exports: mod.exports, module: mod, require: r => load(r.replace(/^\.\//, "")), console });
  cache.set(file, mod.exports);
  return mod.exports;
}
const engine = load("intent_engine");
const profiles = JSON.parse(fs.readFileSync(path.join(__dirname, "../apps/web/tests/intent_eval_cases.json"), "utf8")).profiles;
const hard = JSON.parse(fs.readFileSync(path.join(__dirname, "../apps/web/tests/intent_llm_hard_cases.json"), "utf8")).cases;

function post(body) {
  return new Promise(resolve => {
    const data = Buffer.from(JSON.stringify(body));
    const req = http.request({ hostname: "127.0.0.1", port: 11434, path: "/api/chat", method: "POST", timeout: 20000, headers: { "Content-Type": "application/json", "Content-Length": data.length } }, res => {
      let raw = ""; res.setEncoding("utf8"); res.on("data", c => { raw += c; });
      res.on("end", () => { try { resolve(JSON.parse(raw)); } catch { resolve(null); } });
    });
    req.on("error", () => resolve(null)); req.on("timeout", () => { req.destroy(); resolve(null); });
    req.write(data); req.end();
  });
}

(async () => {
  const model = process.argv[2] || llm.DEFAULT_MODEL;
  const rows = [];
  let hits = 0, wrongActions = 0, abstainOk = 0, abstainTotal = 0;
  const latencies = [];
  await post({ model, stream: false, keep_alive: "30m", messages: [{ role: "user", content: "hi" }], options: { num_predict: 2 } });
  for (const item of hard) {
    const ctx = profiles[item.on];
    const payload = { transcript: item.text, screen_summary: ctx.screenId, kinds: engine.kindsForLlm(ctx) };
    const rule = engine.resolveLocal(item.text, ctx);
    const started = Date.now();
    const data = await post(llm.buildOllamaRequest(payload, model));
    const ms = Date.now() - started;
    latencies.push(ms);
    const parsed = llm.parseOllamaIntent(data, payload);
    const safe = parsed.matched ? engine.validateLlmIntent(parsed.intent, ctx) : null;
    let ok;
    if (item.expect === "none") { abstainTotal++; ok = !safe; if (ok) abstainOk++; }
    else ok = Boolean(safe) && safe.kind === item.expect && (item.label ? safe.label === item.label : true) && (item.number ? safe.number === item.number : true);
    if (safe && item.expect === "none") wrongActions++;
    if (ok) hits++;
    rows.push({ screen: item.on, text: item.text, expect: item.expect, rule_engine: rule.intent ? rule.intent.kind : null, llm: safe ? { ...safe } : null, ok, ms });
  }
  latencies.sort((a, b) => a - b);
  const report = {
    generated_at: new Date().toISOString(), model, cases: hard.length, accuracy: +(hits / hard.length).toFixed(4),
    abstain_ok: `${abstainOk}/${abstainTotal}`, false_actions: wrongActions,
    latency_ms: { p50: latencies[Math.floor(latencies.length * 0.5)], p95: latencies[Math.min(latencies.length - 1, Math.floor(latencies.length * 0.95))], max: latencies[latencies.length - 1] },
    rows,
  };
  fs.mkdirSync(path.join(__dirname, "../reports"), { recursive: true });
  fs.writeFileSync(path.join(__dirname, "../reports/intent_llm_eval.json"), JSON.stringify(report, null, 2));
  console.log(`LLM tier (${model}): ${hits}/${hard.length} = ${(report.accuracy * 100).toFixed(1)}%  abstain ${report.abstain_ok}  false actions ${wrongActions}  p50 ${report.latency_ms.p50} ms  p95 ${report.latency_ms.p95} ms`);
  for (const r of rows.filter(x => !x.ok)) console.log("  MISS", r.expect, "|", r.text, "| llm:", JSON.stringify(r.llm), "| rule:", r.rule_engine);
})();
