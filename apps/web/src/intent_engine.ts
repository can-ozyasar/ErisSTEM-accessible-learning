import catalogJson from "./intent_catalog.json";
import { extractTurkishNumber, normalizeVoiceText, parseNaturalVoiceCommand, type VoiceIntent, type VoiceKind } from "./voice_commands";

/**
 * Local, typed, deterministic intent engine (< 1 ms).
 * Order inside the app: strict regex rules -> this scorer -> schema-constrained local LLM -> contextual clarification.
 * Every produced intent is a member of the VoiceIntent union and is filtered by the current screen's allowed kinds.
 */

type Rule = string[][] | { g: string[][]; w?: number; deny?: string[] };
type KindEntry = { desc: string; slot?: "number" | "letter"; rules: Rule[]; deny?: string[]; maxTokens?: number };
type Catalog = {
  synonyms: [string, string][];
  lex: Record<string, string[]>;
  global: string[];
  nav: string[];
  navBlockedScreenPrefixes: string[];
  fallbacks: Record<string, string>;
  feedback: Record<string, string>;
  clarify: { prefix: string; help_tail: string };
  kinds: Record<string, KindEntry>;
};

const catalog = catalogJson as unknown as Catalog;

export type IntentContext = { screenId: string; available: readonly string[] };
export type Candidate = { kind: string; score: number };
export type EngineResult = {
  intent: VoiceIntent | null;
  via: "regex" | "rules" | "none";
  score: number;
  candidates: Candidate[];
  ambiguous: boolean;
};

const FOLD: Record<string, string> = { "ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u" };

export function foldTurkish(text: string): string {
  return text
    .toLocaleLowerCase("tr-TR")
    .replace(/[çğıöşüâîû]/g, ch => FOLD[ch] ?? ch)
    .replace(/[^a-z0-9\s]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

const SYNONYMS = catalog.synonyms.map(([pattern, replacement]) => [new RegExp(pattern, "g"), replacement] as const);

function expand(alternatives: string[]): string[] {
  const out: string[] = [];
  for (const alt of alternatives) {
    if (alt.startsWith("$")) out.push(...(catalog.lex[alt.slice(1)] ?? []));
    else out.push(alt);
  }
  return out;
}

type CompiledRule = { groups: string[][]; weight: number; deny: string[] };
type CompiledKind = { kind: string; rules: CompiledRule[]; deny: string[]; maxTokens: number };

const COMPILED: Record<string, CompiledKind> = {};
for (const [kind, entry] of Object.entries(catalog.kinds)) {
  COMPILED[kind] = {
    kind,
    deny: expand(entry.deny ?? []),
    maxTokens: entry.maxTokens ?? 99,
    rules: entry.rules.map((rule): CompiledRule => {
      const groups = Array.isArray(rule) ? rule : rule.g;
      const weight = Array.isArray(rule) ? 0 : rule.w ?? 0;
      const deny = Array.isArray(rule) ? [] : expand(rule.deny ?? []);
      return { groups: groups.map(expand), weight, deny };
    }),
  };
}

function editDistanceAtMostOne(a: string, b: string): boolean {
  if (a === b) return true;
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0;
  let j = 0;
  let edits = 0;
  while (i < a.length && j < b.length) {
    if (a[i] === b[j]) { i++; j++; continue; }
    if (++edits > 1) return false;
    if (a.length > b.length) i++;
    else if (a.length < b.length) j++;
    else { i++; j++; }
  }
  return edits + (a.length - i) + (b.length - j) <= 1;
}

/** Turkish is agglutinative: stems up to 4 letters must match exactly (list suffixed forms in the lexicon), 5+ letter stems match as prefixes, long stems also tolerate 1 STT typo. */
export function stemMatches(token: string, stem: string): boolean {
  if (token === stem) return true;
  const n = stem.length;
  if (n <= 4) return false;
  if (token.startsWith(stem)) return true;
  if (n >= 6 && token.length >= n - 1) return editDistanceAtMostOne(token.slice(0, n), stem) || editDistanceAtMostOne(token.slice(0, n - 1), stem);
  return false;
}

function tokenize(text: string): string[] {
  let folded = foldTurkish(text);
  for (const [pattern, replacement] of SYNONYMS) folded = folded.replace(pattern, replacement);
  return folded.split(" ").filter(Boolean);
}

const NEGATION = ["istemiyorum", "istemem", "sevmem", "sevmiyorum", "degil", "olmasin", "yapma", "acma", "gitme", "kapatma", "gecme", "etme", "severim", "seviyorum", "sever"];

type Slots = { letter: string | null; number: number | null };

function extractSlots(text: string, tokens: string[]): Slots {
  const letters = tokens.filter(token => /^[a-e]$/.test(token));
  const numberText = normalizeVoiceText(text)
    .replace(/\b(?:bir|bi) (?:daha|sonraki|önceki|evvelki)\b/g, " ")
    .replace(/\bbidaha\b/g, " ");
  return { letter: letters.length ? letters[0].toUpperCase() : null, number: extractTurkishNumber(numberText) };
}

function groupMatches(group: string[], tokens: string[], slots: Slots): boolean {
  for (const alt of group) {
    if (alt === "@letter") { if (slots.letter) return true; continue; }
    if (alt === "@number") { if (slots.number !== null) return true; continue; }
    for (const token of tokens) if (stemMatches(token, alt)) return true;
  }
  return false;
}

function anyToken(stems: string[], tokens: string[]): boolean {
  return stems.some(stem => tokens.some(token => stemMatches(token, stem)));
}

function scoreKind(compiled: CompiledKind, tokens: string[], slots: Slots): number {
  if (tokens.length > compiled.maxTokens) return -1;
  if (compiled.deny.length && anyToken(compiled.deny, tokens)) return -1;
  let best = -1;
  for (const rule of compiled.rules) {
    if (rule.deny.length && anyToken(rule.deny, tokens)) continue;
    if (!rule.groups.every(group => groupMatches(group, tokens, slots))) continue;
    best = Math.max(best, rule.groups.length * 10 + rule.weight);
  }
  return best;
}

function buildIntent(kind: string, slots: Slots): VoiceIntent | null {
  switch (kind) {
    case "read_choice":
    case "select_choice":
      return slots.letter ? { kind, label: slots.letter as "A" | "B" | "C" | "D" | "E" } : null;
    case "go_question":
      return slots.number !== null && slots.number >= 1 && slots.number <= 120 ? { kind, number: slots.number } : null;
    case "go_page":
      return slots.number !== null && slots.number >= 1 && slots.number <= 300 ? { kind, number: slots.number } : null;
    case "select_region":
      return slots.number !== null && slots.number >= 1 && slots.number <= 100 ? { kind, number: slots.number } : null;
    default:
      return { kind } as VoiceIntent;
  }
}

/** Kinds that may be executed on this screen (typed whitelist). */
export function allowedKinds(ctx: IntentContext): Set<string> {
  const allowed = new Set<string>(catalog.global);
  for (const kind of ctx.available) allowed.add(kind);
  const navBlocked = catalog.navBlockedScreenPrefixes.some(prefix => ctx.screenId.startsWith(prefix));
  if (!navBlocked) for (const kind of catalog.nav) allowed.add(kind);
  return allowed;
}

/** Pure scoring step (no regex tier) used by tests and the LLM prompt builder. */
export function resolveByRules(text: string, ctx: IntentContext): EngineResult {
  const tokens = tokenize(text);
  if (!tokens.length || tokens.length > 24) return { intent: null, via: "none", score: 0, candidates: [], ambiguous: false };
  if (tokens.some(token => NEGATION.includes(token))) return { intent: null, via: "none", score: 0, candidates: [], ambiguous: false };
  const slots = extractSlots(text, tokens);
  const allowed = allowedKinds(ctx);
  const candidates: Candidate[] = [];
  for (const compiled of Object.values(COMPILED)) {
    let target = compiled.kind;
    if (!allowed.has(target)) {
      const fallback = catalog.fallbacks[target];
      if (!fallback || !allowed.has(fallback)) continue;
      target = fallback;
    }
    const score = scoreKind(compiled, tokens, slots);
    if (score < 0) continue;
    const existing = candidates.find(item => item.kind === target);
    if (existing) existing.score = Math.max(existing.score, score);
    else candidates.push({ kind: target, score });
  }
  candidates.sort((a, b) => b.score - a.score);
  const [best, second] = candidates;
  if (!best || best.score < 5) return { intent: null, via: "none", score: best?.score ?? 0, candidates, ambiguous: false };
  const ambiguous = Boolean(second && second.score >= best.score - 2);
  if (ambiguous) return { intent: null, via: "none", score: best.score, candidates, ambiguous: true };
  const intent = buildIntent(best.kind, slots);
  return { intent, via: intent ? "rules" : "none", score: best.score, candidates, ambiguous: false };
}

/** Full local tier: typed scorer first (context-aware), strict regex grammar as exact fallback. Never returns a kind that is not allowed on the screen. */
export function resolveLocal(text: string, ctx: IntentContext): EngineResult {
  if (tokenize(text).some(token => NEGATION.includes(token))) return { intent: null, via: "none", score: 0, candidates: [], ambiguous: false };
  const scored = resolveByRules(text, ctx);
  if (scored.intent) return scored;
  const allowed = allowedKinds(ctx);
  const strict = parseNaturalVoiceCommand(text);
  if (strict && (strict.kind === "small_talk" || strict.kind === "select_pack" || allowed.has(strict.kind))) {
    return { intent: strict, via: "regex", score: 100, candidates: [{ kind: strict.kind, score: 100 }], ambiguous: false };
  }
  return scored;
}

export function feedbackFor(kind: VoiceKind): string {
  return catalog.feedback[kind] ?? "";
}

export function clarifyText(): { prefix: string; helpTail: string } {
  return { prefix: catalog.clarify.prefix, helpTail: catalog.clarify.help_tail };
}

export function allFeedbackPhrases(): string[] {
  return [...Object.values(catalog.feedback), catalog.clarify.prefix, catalog.clarify.help_tail];
}

/** Compact, screen-scoped menu for the schema-constrained local LLM. */
export function kindsForLlm(ctx: IntentContext): { kind: string; desc: string; slot?: string }[] {
  const allowed = allowedKinds(ctx);
  const out: { kind: string; desc: string; slot?: string }[] = [];
  for (const [kind, entry] of Object.entries(catalog.kinds)) {
    if (!allowed.has(kind)) continue;
    out.push({ kind, desc: entry.desc, ...(entry.slot ? { slot: entry.slot } : {}) });
  }
  return out;
}

/** Validates an LLM suggestion against the typed whitelist and slot ranges; returns a safe intent or null. */
export function validateLlmIntent(raw: { kind?: unknown; label?: unknown; number?: unknown }, ctx: IntentContext): VoiceIntent | null {
  const kind = typeof raw.kind === "string" ? raw.kind : "";
  if (!kind || kind === "none" || !allowedKinds(ctx).has(kind) || !(kind in catalog.kinds)) return null;
  const label = typeof raw.label === "string" ? raw.label.toUpperCase() : null;
  const num = typeof raw.number === "number" && Number.isInteger(raw.number) ? raw.number : null;
  return buildIntent(kind, { letter: label && /^[A-E]$/.test(label) ? label : null, number: num });
}
