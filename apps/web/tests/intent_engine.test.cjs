const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");
const ts = require("typescript");

const srcDir = path.join(__dirname, "../src");
const cache = new Map();
function load(file) {
  if (cache.has(file)) return cache.get(file);
  const full = path.join(srcDir, file);
  if (file.endsWith(".json")) { const data = JSON.parse(fs.readFileSync(full, "utf8")); cache.set(file, data); return data; }
  const source = fs.readFileSync(full.endsWith(".ts") ? full : `${full}.ts`, "utf8");
  const compiled = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, esModuleInterop: true } }).outputText;
  const mod = { exports: {} };
  const localRequire = request => load(request.replace(/^\.\//, ""));
  vm.runInNewContext(compiled, { exports: mod.exports, module: mod, require: localRequire, console });
  cache.set(file, mod.exports);
  return mod.exports;
}
const engine = load("intent_engine");
const SPEC_FILE = process.env.INTENT_SPEC || "intent_eval_cases.json";
const REPORT_NAME = process.env.INTENT_REPORT || "intent_engine_eval.json";
const spec = JSON.parse(fs.readFileSync(path.join(__dirname, SPEC_FILE), "utf8"));
const NAV = new Set(["open_exam", "open_bank", "open_history", "open_writing", "enter_student", "start_study"]);

function expandCases() {
  const rows = [];
  for (const group of spec.cases) {
    for (const screen of group.on) {
      const profile = spec.profiles[screen];
      for (const text of group.texts) rows.push({ screen, profile, text, expect: group.expect });
    }
  }
  return rows;
}

function sameIntent(intent, expect) {
  if (!intent) return false;
  if (typeof expect === "string") return intent.kind === expect;
  return intent.kind === expect.kind && intent.label === expect.label && intent.number === expect.number;
}

test("typed local intent engine: accuracy, safety, latency (writes reports/intent_engine_eval.json)", () => {
  const rows = expandCases();
  const positives = rows.filter(row => row.expect && row.expect !== "NO_NAV");
  const negatives = rows.filter(row => row.expect === null);
  const navGuards = rows.filter(row => row.expect === "NO_NAV");
  const misses = [];
  const falseActions = [];
  const latencies = [];
  let hits = 0;
  let regexHits = 0;
  for (const row of positives) {
    const start = process.hrtime.bigint();
    const result = engine.resolveLocal(row.text, row.profile);
    latencies.push(Number(process.hrtime.bigint() - start) / 1e6);
    if (sameIntent(result.intent, row.expect)) { hits++; if (result.via === "regex") regexHits++; }
    else misses.push({ screen: row.screen, text: row.text, expect: row.expect, got: result.intent ? { ...result.intent } : null, candidates: result.candidates.slice(0, 3) });
  }
  for (const row of negatives) {
    const result = engine.resolveLocal(row.text, row.profile);
    if (result.intent && result.intent.kind !== "small_talk") falseActions.push({ screen: row.screen, text: row.text, got: { ...result.intent } });
  }
  const navViolations = [];
  for (const row of navGuards) {
    const result = engine.resolveLocal(row.text, row.profile);
    if (result.intent && NAV.has(result.intent.kind)) navViolations.push({ text: row.text, got: { ...result.intent } });
  }
  latencies.sort((a, b) => a - b);
  const p = q => latencies[Math.min(latencies.length - 1, Math.floor(latencies.length * q))];
  const report = {
    generated_at: new Date().toISOString(),
    positives: positives.length, hits, accuracy: +(hits / positives.length).toFixed(4), regex_tier_hits: regexHits,
    negatives: negatives.length, false_actions: falseActions.length,
    nav_guard_cases: navGuards.length, nav_violations: navViolations.length,
    latency_ms: { p50: +p(0.5).toFixed(3), p95: +p(0.95).toFixed(3), max: +latencies[latencies.length - 1].toFixed(3) },
    misses, falseActions, navViolations,
  };
  const out = path.join(__dirname, "../../../reports", REPORT_NAME);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, JSON.stringify(report, null, 2));
  console.log(`intent eval: ${hits}/${positives.length} = ${(report.accuracy * 100).toFixed(1)}%, false actions ${falseActions.length}/${negatives.length}, nav violations ${navViolations.length}, p95 ${report.latency_ms.p95} ms`);
  assert.equal(navViolations.length, 0, JSON.stringify(navViolations));
  assert.equal(falseActions.length, 0, JSON.stringify(falseActions));
  assert.ok(report.accuracy >= (process.env.INTENT_MIN_ACC ? Number(process.env.INTENT_MIN_ACC) : 0.97), `accuracy ${report.accuracy}; misses: ${JSON.stringify(misses.slice(0, 12))}`);
  assert.ok(report.latency_ms.p95 < 5, `p95 ${report.latency_ms.p95}`);
});

test("LLM output is validated against the typed whitelist", () => {
  const ctx = spec.profiles["exam-q"];
  assert.equal(engine.validateLlmIntent({ kind: "open_exam" }, ctx), null);
  assert.equal(engine.validateLlmIntent({ kind: "none" }, ctx), null);
  assert.equal(engine.validateLlmIntent({ kind: "go_question", number: 999 }, ctx), null);
  assert.deepEqual({ ...engine.validateLlmIntent({ kind: "select_choice", label: "c" }, ctx) }, { kind: "select_choice", label: "C" });
  assert.deepEqual({ ...engine.validateLlmIntent({ kind: "open_settings" }, ctx) }, { kind: "open_settings" });
});
