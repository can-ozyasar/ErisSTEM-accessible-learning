import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { useLearningSpeech } from "./useLearningSpeech";
import { LocalDictation } from "./LocalDictation";
import { useVoiceCaneScreen } from "./VoiceCane";
import { playCue } from "./sound_cues";
import type { VoiceIntent } from "./voice_commands";

type Slot = { id: string; title: string; base_minutes: number; extra_minutes: number };
type Profile = { id: string; title: string; year: number; verified_at: string; source_url: string; source_section: string; arrangement: string; slots: Slot[] };
type CatalogCategory = { id: string; title: string; description: string };
type CatalogPack = { pack_id: string; category_id: string; title: string; subtitle: string; question_count: number; verified_evidence_count: number };
type ExamAvailability = {
  title: string; content_mode: string | null; question_count: number; session_question_count: number;
  catalog_enabled?: boolean; default_pack_id?: string; total_pack_count?: number; total_question_count?: number;
  categories?: CatalogCategory[]; packs?: CatalogPack[];
};
type PackAudioProgress = { ready: number; total: number; ready_questions: number; total_questions: number };
type Exam = { id: string; revision: number; pack_id?: string; pack_title?: string; profile: Profile; slot: Slot; state: "active" | "finished";
  deadline: number; server_now: number; duration_minutes: number; notice: string;
  questions: { id: string; question: string; choices: { id: string; text: string }[] }[];
  answers: Record<string, string | null>; flags: Record<string, boolean>;
  results: { question_id: string; answered: boolean; correct: boolean; correct_answer: string | null; explanation: string | null; coach_turns: number; coach_text: string | null; source_available: boolean; source_opened: boolean; review_attempt: { choice_id: string; choice_text: string; reason: string; correct: boolean } | null; answer_visible: boolean }[] | null };
type CoachReply = {
  stage: string;
  turn: number;
  text: string;
  source_ids: string[];
  can_reveal_explanation: boolean;
  provider?: "local" | "deepseek";
  provider_detail?: "local_llm" | "deterministic" | "deepseek";
  external_requested?: boolean;
  external_fallback_reason?: string | null;
};

function examCoachProviderLabel(reply?: CoachReply): string {
  if (reply?.provider === "deepseek" || reply?.provider_detail === "deepseek") return "DeepSeek API (Manuel)";
  if (reply?.provider_detail === "local_llm") return "Yerel 14B Model";
  return "Yerel Güvenli Şablon";
}
type SourceCard = { source_id: string; source_title: string; page: number | null; quote: string; role: string };
const SESSION_KEY = "eristem:exam-session:v1";
function readSessionId() { try { return sessionStorage.getItem(SESSION_KEY); } catch { return null; } }

const PREMISE_LINE = /^(I|II|III|IV|V)\.\s+(.+)$/;
type StemBlock =
  | { kind: "para"; text: string }
  | { kind: "premises"; items: { label: string; text: string }[] }
  | { kind: "bullets"; items: string[] };

function parseQuestionBlocks(raw: string): StemBlock[] {
  const lines = raw.split(/\n+/).map(line => line.trim()).filter(Boolean);
  const blocks: StemBlock[] = [];
  for (const line of lines) {
    const premise = PREMISE_LINE.exec(line);
    if (premise) {
      const last = blocks[blocks.length - 1];
      if (last?.kind === "premises") {
        last.items.push({ label: premise[1], text: premise[2] });
      } else {
        blocks.push({ kind: "premises", items: [{ label: premise[1], text: premise[2] }] });
      }
      continue;
    }
    if (line.startsWith("• ")) {
      const text = line.slice(2).trim();
      const last = blocks[blocks.length - 1];
      if (last?.kind === "bullets") {
        last.items.push(text);
      } else {
        blocks.push({ kind: "bullets", items: [text] });
      }
      continue;
    }
    blocks.push({ kind: "para", text: line });
  }
  return blocks.map(block => (
    block.kind === "premises" && block.items.length < 2
      ? { kind: "para", text: `${block.items[0].label}. ${block.items[0].text}` }
      : block
  ));
}

const NEGATION_WORD = /(?<![\wçğıöşüÇĞİÖŞÜ])(değildir|ulaşılamaz|söylenemez|gösterilemez|çıkarılamaz|beklenemez|beklenmez|olamaz|yanlıştır|yoktur|bulunmaz|yer almaz|savunulamaz|rastlanmaz|verilmemiştir|edilmemiştir|değinilmemiştir|sağlamaz|gelişmemiştir|etkilememiştir|yaşanmamıştır|görülmez|yapılmamıştır|katılmamıştır|kurulmamıştır)(?![\wçğıöşüÇĞİÖŞÜ])/gi;

function renderWithNegationUnderline(text: string) {
  const parts: (string | { word: string; key: number })[] = [];
  let lastIndex = 0;
  let match: RegExpExecArray | null;
  NEGATION_WORD.lastIndex = 0;
  let key = 0;
  while ((match = NEGATION_WORD.exec(text)) !== null) {
    if (match.index > lastIndex) parts.push(text.slice(lastIndex, match.index));
    parts.push({ word: match[0], key: key++ });
    lastIndex = match.index + match[0].length;
  }
  if (lastIndex < text.length) parts.push(text.slice(lastIndex));
  return parts.map(part =>
    typeof part === "string"
      ? part
      : <u className="question-negation" key={part.key}>{part.word}</u>,
  );
}

function renderQuestionBody(text: string) {
  const blocks = parseQuestionBlocks(text);
  return blocks.map((block, blockIndex) => {
    if (block.kind === "premises") {
      return <ol className="question-premises" key={blockIndex}>
        {block.items.map((item, idx) => (
          <li key={idx}>
            <span className="premise-num">{item.label}.</span>
            <span>{item.text}</span>
          </li>
        ))}
      </ol>;
    }
    if (block.kind === "bullets") {
      return <ul className="question-bullets" key={blockIndex}>
        {block.items.map((item, idx) => <li key={idx}>{item}</li>)}
      </ul>;
    }
    const nextKind = blocks[blockIndex + 1]?.kind;
    const isLeadIn = (nextKind === "premises" || nextKind === "bullets") && /[,;:]$/.test(block.text);
    const isClosingStem = blockIndex === blocks.length - 1 && block.text.endsWith("?");
    const isPrompt = isLeadIn || isClosingStem;
    return <p className={isPrompt ? "question-paragraph question-prompt" : "question-paragraph"} key={blockIndex}>
      {isClosingStem ? renderWithNegationUnderline(block.text) : block.text}
    </p>;
  });
}

export function ExamPractice({ api, onBack }: { api: string; onBack: () => void }) {
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [profileId, setProfileId] = useState("yks-reader-2026");
  const [slotId, setSlotId] = useState("ayt");
  const [mode, setMode] = useState("short");
  const [minutes, setMinutes] = useState(5);
  const [confirmed, setConfirmed] = useState(true);
  const [exam, setExam] = useState<Exam | null>(null);
  const [index, setIndex] = useState(0);
  const [draft, setDraft] = useState("");
  const [status, setStatus] = useState("Deneme hazırlanıyor.");
  const [busy, setBusy] = useState(false);
  const [clock, setClock] = useState(Date.now);
  const [offset, setOffset] = useState(0);
  const [pendingVoiceAction, setPendingVoiceAction] = useState<"save" | "clear" | "finish" | null>(null);
  const [coachReplies, setCoachReplies] = useState<Record<string, CoachReply>>({});
  const [coachResponse, setCoachResponse] = useState<Record<string, string>>({});
  const [sourceCards, setSourceCards] = useState<Record<string, SourceCard[]>>({});
  const [reviewChoices, setReviewChoices] = useState<Record<string, string>>({});
  const [reviewReasons, setReviewReasons] = useState<Record<string, string>>({});
  const [externalCoachConsent, setExternalCoachConsent] = useState(false);
  const [externalCoachConfigured, setExternalCoachConfigured] = useState(false);
  const [availability, setAvailability] = useState<ExamAvailability | null>(null);
  const [audioStatus, setAudioStatus] = useState<Record<string, PackAudioProgress>>({});
  const [selectedCategoryId, setSelectedCategoryId] = useState("");
  const [selectedPackId, setSelectedPackId] = useState("");
  const [resultFilter, setResultFilter] = useState<"all" | "missed">("all");
  const [reviewIndex, setReviewIndex] = useState(0);
  const [openReviewId, setOpenReviewId] = useState<string | null>(null);
  const inFlight = useRef(false);
  const mounted = useRef(true);
  const heading = useRef<HTMLHeadingElement>(null);
  const { speak, speakUnit, speakUnits, stop, status: voiceStatus } = useLearningSpeech(1);
  const selected = profiles.find(item => item.id === profileId);
  const slot = selected?.slots.find(item => item.id === slotId);
  const categoryPacks = (availability?.packs ?? []).filter(item => !selectedCategoryId || item.category_id === selectedCategoryId);
  const selectedPack = (availability?.packs ?? []).find(item => item.pack_id === selectedPackId) ?? categoryPacks[0];
  const question = exam?.questions[index];
  const unsaved = !!exam && !!question && draft !== (exam.answers[question.id] ?? "");
  const remaining = exam?.state === "active" ? Math.max(0, Math.ceil(exam.deadline - (clock - offset) / 1000)) : 0;

  useEffect(() => {
    const controller = new AbortController();
    mounted.current = true;
    const headers = { "X-Role": "student" };
    void fetch(`${api}/v1/student/exams/coach-capabilities`, { headers, signal: controller.signal }).then(async response => {
      if (!response.ok) return;
      const data = await response.json() as { external_coach_configured?: boolean };
      if (!controller.signal.aborted) setExternalCoachConfigured(data.external_coach_configured === true);
    }).catch(() => { /* Local coach remains available. */ });
    void fetch(`${api}/v1/student/exams/availability`, { headers, signal: controller.signal }).then(async response => {
      if (!response.ok) throw new Error("availability");
      const data = await response.json() as ExamAvailability;
      if (!controller.signal.aborted) {
        setAvailability(data);
        if (data.catalog_enabled && data.packs?.length) {
          const fallback = data.packs.find(item => item.pack_id === data.default_pack_id) ?? data.packs[0];
          setSelectedCategoryId(current => current || fallback.category_id);
          setSelectedPackId(current => current || fallback.pack_id);
        }
      }
    }).catch(() => { if (!controller.signal.aborted) setAvailability(null); });
    void fetch(`${api}/v1/student/exams/profiles`, { headers, signal: controller.signal }).then(async response => {
      if (!response.ok) throw new Error("profiles");
      const data = await response.json() as Profile[];
      if (!controller.signal.aborted) { setProfiles(data); setStatus(""); }
    }).catch(() => { if (!controller.signal.aborted) setStatus("Sınav ayarları yüklenemedi."); });
    const sessionId = readSessionId();
    if (sessionId) void fetch(`${api}/v1/student/exams/sessions/${encodeURIComponent(sessionId)}`, { headers, signal: controller.signal }).then(async response => {
      if (!response.ok) throw new Error("session");
      const data = await response.json() as Exam;
      if (!controller.signal.aborted) { setPendingVoiceAction(null); setExam(data); setDraft(data.answers[data.questions[0]?.id] ?? ""); setOffset(Date.now() - data.server_now * 1000); }
    }).catch(() => { /* No active prior session. */ });
    return () => { controller.abort(); mounted.current = false; };
  }, [api]);

  useEffect(() => {
    if (exam) return;
    let active = true;
    const loadAudioStatus = () => {
      void fetch(`${api}/v1/student/exams/audio-status`, { headers: { "X-Role": "student" } })
        .then(async response => (response.ok ? response.json() : null))
        .then((data: { packs?: Record<string, PackAudioProgress> } | null) => {
          if (active && data?.packs) setAudioStatus(data.packs);
        })
        .catch(() => { /* Optional status badge. */ });
    };
    loadAudioStatus();
    const timer = window.setInterval(loadAudioStatus, 20_000);
    return () => { active = false; window.clearInterval(timer); };
  }, [api, exam]);

  useEffect(() => { heading.current?.focus(); stop(); }, [index, exam?.id, exam?.state, stop]);
  useEffect(() => {
    if (exam?.state !== "active") return;
    const timer = window.setInterval(() => setClock(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, [exam?.state]);

  const call = useCallback(async (path: string, method = "GET", body?: unknown): Promise<Exam | null> => {
    const response = await fetch(`${api}/v1/student/exams${path}`, { method,
      headers: { "X-Role": "student", "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body) });
    if (!response.ok) {
      const data = await response.json().catch(() => null);
      throw new Error(typeof data?.detail === "string" ? data.detail : "İşlem tamamlanamadı; yeniden deneyin.");
    }
    return response.status === 204 ? null : response.json();
  }, [api]);

  const accept = useCallback((data: Exam, receivedAt: number) => {
    if (data.state !== "active") setPendingVoiceAction(null);
    setExam(data); setOffset(receivedAt - data.server_now * 1000); setClock(receivedAt);
    setDraft(data.answers[data.questions[index]?.id] ?? "");
  }, [index]);

  const run = useCallback(async (action: () => Promise<void>) => {
    if (inFlight.current) return;
    inFlight.current = true; setBusy(true);
    try { await action(); }
    catch (error) {
      playCue("error");
      if (mounted.current) setStatus(error instanceof Error ? error.message : "Bağlantı sorunu oluştu.");
    } finally { inFlight.current = false; if (mounted.current) setBusy(false); }
  }, []);

  useEffect(() => {
    if (!exam || exam.state !== "active" || remaining !== 0 || inFlight.current) return;
    const controller = new AbortController();
    void fetch(`${api}/v1/student/exams/sessions/${exam.id}`, { headers: { "X-Role": "student" }, signal: controller.signal })
      .then(async response => { if (!response.ok) throw new Error("expired"); return response.json() as Promise<Exam>; })
      .then(data => { if (!controller.signal.aborted) { setPendingVoiceAction(null); setExam(data); setOffset(Date.now() - data.server_now * 1000); setDraft(""); setStatus("Süre tamamlandı."); } })
      .catch(() => { if (!controller.signal.aborted) setStatus("Süre tamamlandı; yenileyin."); });
    return () => controller.abort();
  }, [api, exam, remaining, busy]);

  const startSession = useCallback(async () => {
    if (!selected || !slot || !confirmed || !availability) return;
    await run(async () => {
      const payload: Record<string, unknown> = {
        profile_id: profileId, slot_id: slotId,
        arrangement_confirmed: confirmed, mode, short_minutes: minutes,
      };
      if (availability.catalog_enabled && selectedPackId) {
        payload.pack_id = selectedPackId;
      }
      const created = await call("/sessions", "POST", payload);
      if (!created || !mounted.current) return;
      setPendingVoiceAction(null); setIndex(0); accept(created, Date.now());
      playCue("success");
      try { sessionStorage.setItem(SESSION_KEY, created.id); setStatus("Deneme başladı."); }
      catch { setStatus("Deneme başladı."); }
    });
  }, [accept, availability, call, confirmed, minutes, mode, profileId, run, selected, selectedPackId, slot, slotId]);

  async function start(event: FormEvent) {
    event.preventDefault();
    await startSession();
  }

  const saveAnswer = useCallback(async (answer: string, flagged = question ? exam?.flags[question.id] ?? false : false) => {
    if (!exam || !question || inFlight.current) return;
    setDraft(answer);
    await run(async () => {
      const saved = await call(`/sessions/${exam.id}/answer`, "PUT", { revision: exam.revision,
        question_id: question.id, answer: answer || null, flagged });
      if (saved && mounted.current) {
        accept(saved, Date.now());
        playCue("select");
        setStatus("Yanıt kaydedildi.");
      }
    });
  }, [accept, call, exam, question, run]);

  const move = useCallback((next: number) => {
    if (!exam || busy || unsaved) return;
    stop(); setPendingVoiceAction(null); setIndex(next); setDraft(exam.answers[exam.questions[next].id] ?? "");
    setStatus("");
  }, [busy, exam, stop, unsaved]);

  async function refresh() {
    if (!exam) return;
    if (unsaved && !window.confirm("Kaydedilememiş seçiminiz var. Yeniden yüklensin mi?")) return;
    await run(async () => { const data = await call(`/sessions/${exam.id}`); if (data && mounted.current) { accept(data, Date.now()); setStatus("Deneme yenilendi."); } });
  }

  async function finish(confirmedByVoice = false) {
    if (!exam || busy || unsaved || (!confirmedByVoice && !window.confirm("Denemeyi bitirip sonuçları açmak istiyor musunuz?"))) return;
    stop();
    await run(async () => {
      const result = await call(`/sessions/${exam.id}/finish`, "POST", { revision: exam.revision });
      if (result && mounted.current) {
        accept(result, Date.now());
        const resultsList = (result as Exam).results ?? [];
        const firstCoachIdx = resultsList.findIndex(item => !item.correct && item.source_available);
        const firstMissedIdx = firstCoachIdx >= 0 ? firstCoachIdx : resultsList.findIndex(item => !item.correct);
        const nextReview = firstMissedIdx >= 0 ? firstMissedIdx : 0;
        setReviewIndex(nextReview);
        setOpenReviewId(resultsList[nextReview]?.question_id ?? null);
        playCue("success");
        setStatus("Deneme tamamlandı.");
      }
    });
  }

  async function remove() {
    if (!exam || !window.confirm("Bu deneme kaydı silinsin mi?")) return;
    await run(async () => {
      await call(`/sessions/${exam.id}?revision=${exam.revision}`, "DELETE");
      if (!mounted.current) return;
      setPendingVoiceAction(null); setExam(null); setIndex(0); setDraft(""); setConfirmed(true);
      try { sessionStorage.removeItem(SESSION_KEY); } catch { /* erased */ }
      setStatus("Deneme kaydı silindi.");
    });
  }

  async function requestCoach(questionId: string, turn: number, learnerReply?: string, speakReply = false) {
    if (!exam || exam.state !== "finished") return;
    await run(async () => {
      const response = await fetch(`${api}/v1/student/exams/sessions/${exam.id}/review/${encodeURIComponent(questionId)}/coach`, {
        method: "POST", headers: { "X-Role": "student", "Content-Type": "application/json" },
        body: JSON.stringify({
          revision: exam.revision,
          turn,
          learner_response: learnerReply ?? coachResponse[questionId] ?? "",
          external_coach_consent: externalCoachConsent,
        }),
      });
      if (!response.ok) throw new Error("Koç yanıtı şu anda hazır değil.");
      const data = await response.json() as { reply: CoachReply; exam: Exam };
      if (mounted.current) {
        setCoachReplies(current => ({ ...current, [questionId]: data.reply }));
        if (learnerReply) setCoachResponse(current => ({ ...current, [questionId]: learnerReply }));
        setOpenReviewId(questionId);
        accept(data.exam, Date.now());
        if (data.reply.external_requested && data.reply.provider !== "deepseek") {
          setStatus("DeepSeek API yanıt vermediği için yerel güvenli şablon kullanıldı.");
        } else {
          setStatus(`Koç yanıtı hazır (${examCoachProviderLabel(data.reply)}).`);
        }
        playCue("reply");
        if (speakReply && data.reply.text) speak(data.reply.text);
      }
    });
  }

  async function openSource(questionId: string) {
    if (!exam || exam.state !== "finished") return;
    await run(async () => {
      const response = await fetch(`${api}/v1/student/exams/sessions/${exam.id}/review/${encodeURIComponent(questionId)}/source`, {
        method: "POST", headers: { "X-Role": "student", "Content-Type": "application/json" },
        body: JSON.stringify({ revision: exam.revision }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "Kaynak kartı açılamadı.");
      if (mounted.current) {
        setSourceCards(current => ({ ...current, [questionId]: data.cards as SourceCard[] }));
        setOpenReviewId(questionId);
        accept(data.exam as Exam, Date.now());
      }
    });
  }

  async function saveReviewAttempt(questionId: string) {
    if (!exam || exam.state !== "finished" || !reviewChoices[questionId]) return;
    await run(async () => {
      const data = await call(`/sessions/${exam.id}/review/${encodeURIComponent(questionId)}/retry`, "POST", {
        revision: exam.revision, choice_id: reviewChoices[questionId], reason: reviewReasons[questionId] ?? "",
      });
      if (data && mounted.current) {
        setOpenReviewId(questionId);
        accept(data, Date.now());
        setStatus("Yeniden denemen kaydedildi. İlk deneme puanın değişmedi.");
      }
    });
  }

  async function revealAnswer(questionId: string) {
    if (!exam || exam.state !== "finished") return;
    await run(async () => {
      const data = await call(`/sessions/${exam.id}/review/${encodeURIComponent(questionId)}/reveal`, "POST", { revision: exam.revision });
      if (data && mounted.current) {
        setOpenReviewId(questionId);
        accept(data, Date.now());
      }
    });
  }

  const speechAsset = useCallback((unit: string) => {
    if (!exam || !question) return null;
    return {
      urlPath: `${api}/v1/student/exams/sessions/${encodeURIComponent(exam.id)}/questions/${encodeURIComponent(question.id)}/audio/${encodeURIComponent(unit)}`,
      cacheKey: `exam:${exam.id}:${question.id}:${unit}`,
    };
  }, [api, exam, question]);

  const readUnit = useCallback((unit: string) => {
    if (!exam || !question) return;
    const asset = speechAsset(unit);
    if (asset) speakUnit(asset.urlPath, asset.cacheKey);
  }, [exam, question, speakUnit, speechAsset]);

  const readAllChoices = useCallback(() => {
    if (!question) return;
    const assets = question.choices
      .map((_, i) => speechAsset(`choice-${"ABCDE"[i]}`))
      .filter((item): item is NonNullable<typeof item> => item !== null);
    speakUnits(assets);
  }, [question, speakUnits, speechAsset]);

  const readRemaining = useCallback(() => {
    speak(`Kalan süre ${Math.floor(remaining / 60)} dakika ${remaining % 60} saniye.`);
  }, [remaining, speak]);

  const choiceForLabel = (label: string) => question?.choices["ABCDE".indexOf(label)];
  const selectedChoiceLetter = question
    ? (() => {
        const idx = question.choices.findIndex(c => c.id === (exam?.answers[question.id] ?? draft));
        return idx >= 0 ? "ABCDE"[idx] : null;
      })()
    : null;

  useEffect(() => {
    if (!exam || exam.state !== "active" || !question || remaining === 0) return;
    const onShortcut = (event: KeyboardEvent) => {
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      const key = event.key.toLowerCase();
      if (key === "r") { event.preventDefault(); readUnit("stem"); }
      else if (key === "s") { event.preventDefault(); readAllChoices(); }
      else if (key === "x") { event.preventDefault(); stop(); }
      else if (key === "t") { event.preventDefault(); readRemaining(); }
      else if (key === "arrowleft" && index > 0 && !busy && !unsaved) { event.preventDefault(); move(index - 1); }
      else if (key === "arrowright" && index < exam.questions.length - 1 && !busy && !unsaved) { event.preventDefault(); move(index + 1); }
      else if (["1", "2", "3", "4", "5"].includes(key) && !busy) {
        const option = question.choices[Number(key) - 1];
        if (option) { event.preventDefault(); void saveAnswer(option.id); }
      }
    };
    window.addEventListener("keydown", onShortcut);
    return () => window.removeEventListener("keydown", onShortcut);
  }, [busy, exam, index, move, question, readAllChoices, readRemaining, readUnit, remaining, saveAnswer, stop, unsaved]);

  const correctCount = exam?.results?.filter(item => item.correct).length ?? 0;
  const wrongCount = exam?.results?.filter(item => item.answered && !item.correct).length ?? 0;
  const blankCount = exam?.results?.filter(item => !item.answered).length ?? 0;

  const focusResult = (targetIdx: number, announce = true) => {
    const resultsList = exam?.results ?? [];
    if (targetIdx < 0 || targetIdx >= resultsList.length) return;
    const item = resultsList[targetIdx];
    setReviewIndex(targetIdx);
    setOpenReviewId(item.question_id);
    if (announce) {
      const verdict = item.correct ? "doğru" : item.answered ? "yanlış" : "boş";
      const qText = exam?.questions.find(q => q.id === item.question_id)?.question ?? "";
      speak(`Soru ${targetIdx + 1}, ${verdict}. ${qText}`);
    }
  };

  const resetToSetup = () => {
    stop();
    setPendingVoiceAction(null);
    setExam(null);
    setIndex(0);
    setReviewIndex(0);
    setOpenReviewId(null);
    setDraft("");
    try { sessionStorage.removeItem(SESSION_KEY); } catch { /* ignore */ }
    setStatus("");
  };

  const selectPackByVoice = (query: string, num?: number) => {
    if (!availability?.catalog_enabled || !availability.packs?.length) {
      speak("Şu anda tek deneme paketi hazır. Başlatmak için başlat diyebilirsin.");
      return;
    }
    let catFilter = "";
    if (/çıkmış|2018|2019|2020|2021|2022|2023|2024|2025|2026/.test(query)) catFilter = "cikmis_sorular";
    else if (/tarama/.test(query)) catFilter = "tarama_testleri";
    else if (/dört dörtlük/.test(query)) catFilter = "dort_dortluk";
    else if (/deneme/.test(query)) catFilter = "deneme_kitabi";

    const pool = catFilter ? availability.packs.filter(p => p.category_id === catFilter) : availability.packs;
    let chosen = pool[0] ?? availability.packs[0];
    if (num) {
      const byNum = pool.find(p => p.title.includes(`${num}.`) || p.title.includes(String(num)) || p.pack_id.includes(String(num)));
      if (byNum) chosen = byNum;
    }
    if (chosen) {
      setSelectedCategoryId(chosen.category_id);
      setSelectedPackId(chosen.pack_id);
      playCue("select");
      speak(`${chosen.title} seçildi, ${chosen.question_count} soru hazır. Başlamak için başlat diyebilirsin.`);
    }
  };

  const voiceCommand = (command: VoiceIntent) => {
    if (!exam) {
      if (command.kind === "back") onBack();
      else if (command.kind === "start_exam") void startSession();
      else if (command.kind === "select_pack") selectPackByVoice(command.query, command.number);
      else if (command.kind === "read_selected") {
        speak(selectedPack ? `${selectedPack.title}, ${selectedPack.question_count} soru hazır. Başlamak için başlat diyebilirsin.` : "Deneme başlamaya hazır.");
      } else if (command.kind === "open_coach" || command.kind === "ask_hint") {
        speak("Deneme başlamadan önce burada koç açılmaz; soru bankasında koçla adım adım çalışmak istersen soru bankasını aç diyebilirsin.");
      } else if (command.kind === "stop_audio") stop();
      return;
    }

    if (exam.state === "finished") {
      const resultsList = exam.results ?? [];
      const activeResult = resultsList[reviewIndex] ?? resultsList[0];
      if (command.kind === "back") { stop(); onBack(); return; }
      if (command.kind === "restart_exam" || command.kind === "start_exam") { resetToSetup(); return; }
      if (command.kind === "stop_audio") { stop(); return; }
      if (command.kind === "read_summary") {
        const missedNums = resultsList.map((r, i) => (!r.correct ? i + 1 : null)).filter((n): n is number => n !== null);
        const missedHint = missedNums.length ? ` Gözden geçirebileceğin sorular: ${missedNums.join(", ")}.` : " Tüm soruları doğru yanıtladın!";
        speak(`Denemede ${correctCount} doğru, ${wrongCount} yanlış ve ${blankCount} boşun var.${missedHint}`);
        return;
      }
      if (command.kind === "next_wrong") {
        const after = resultsList.findIndex((r, i) => i > reviewIndex && !r.correct);
        const target = after >= 0 ? after : resultsList.findIndex(r => !r.correct);
        if (target >= 0) focusResult(target);
        else speak("Yanlış veya boş sorun yok, tebrikler!");
        return;
      }
      if (command.kind === "next_question") {
        if (reviewIndex < resultsList.length - 1) focusResult(reviewIndex + 1);
        else speak("Son sorudasın.");
        return;
      }
      if (command.kind === "previous_question") {
        if (reviewIndex > 0) focusResult(reviewIndex - 1);
        else speak("İlk sorudasın.");
        return;
      }
      if (command.kind === "go_question" && command.number <= resultsList.length) {
        focusResult(command.number - 1);
        return;
      }
      if (command.kind === "read_selected" && activeResult) {
        focusResult(reviewIndex);
        return;
      }
      if (command.kind === "explain_answer" && activeResult) {
        setOpenReviewId(activeResult.question_id);
        if (activeResult.correct_answer) {
          speak(`Soru ${reviewIndex + 1} doğru yanıtı: ${activeResult.correct_answer}${activeResult.explanation ? `. ${activeResult.explanation}` : ""}`);
        } else {
          speak("Bu soru için kayıtlı açıklama bulunmuyor.");
        }
        return;
      }
      if ((command.kind === "open_coach" || command.kind === "ask_hint") && activeResult) {
        let targetResult = activeResult;
        let targetIdx = reviewIndex;
        if (targetResult.correct || !targetResult.source_available) {
          const betterIdx = resultsList.findIndex(r => !r.correct && r.source_available);
          if (betterIdx >= 0) {
            targetIdx = betterIdx;
            targetResult = resultsList[betterIdx];
          }
        }
        setReviewIndex(targetIdx);
        setOpenReviewId(targetResult.question_id);
        if (targetResult.correct) {
          speak("Bu soruyu zaten doğru yanıtladın!");
          return;
        }
        if (!targetResult.source_available) {
          speak(`Soru ${targetIdx + 1} için onaylı MEB kaynağı bulunmadığından kaynaklı koçluk açılmıyor; ama doğru yanıtı duymak için doğru cevabı oku diyebilirsin.`);
          return;
        }
        const existingReply = coachReplies[targetResult.question_id]?.text ?? targetResult.coach_text;
        if (targetResult.coach_turns === 0) {
          speak(`Soru ${targetIdx + 1} için tarih koçunu açıyorum.`);
          void requestCoach(targetResult.question_id, 1, undefined, true);
        } else if (targetResult.coach_turns === 1) {
          if ((coachResponse[targetResult.question_id] ?? "").trim()) {
            void requestCoach(targetResult.question_id, 2, undefined, true);
          } else if (existingReply) {
            speak(`${existingReply} Şimdi bu soru hakkındaki düşünceni söyleyebilirsin; doğrudan koça iletirim.`);
          }
        } else if (existingReply) {
          speak(existingReply);
        }
        return;
      }
      return;
    }

    if (exam.state !== "active" || !question || remaining === 0) {
      if (command.kind === "back") { stop(); onBack(); }
      else if (command.kind === "stop_audio") stop();
      return;
    }
    if (command.kind === "back") {
      if (!unsaved || window.confirm("Kaydedilmemiş seçim var. Çıkılsın mı?")) { stop(); onBack(); }
      return;
    }
    if (command.kind === "read_selected") { readUnit("stem"); return; }
    if (command.kind === "show_choices") { readAllChoices(); return; }
    if (command.kind === "read_choice") {
      const item = choiceForLabel(command.label);
      if (item) readUnit(`choice-${command.label}`);
      return;
    }
    if (command.kind === "select_choice") {
      const item = choiceForLabel(command.label);
      if (!item) return;
      setDraft(item.id); setPendingVoiceAction("save");
      speak(`Şık ${command.label} seçildi. ${item.text}. Kaydetmek için onayla de.`);
      return;
    }
    if (command.kind === "confirm") {
      const action = pendingVoiceAction;
      setPendingVoiceAction(null);
      if (action === "save") void saveAnswer(draft);
      else if (action === "clear") void saveAnswer("");
      else if (action === "finish") void finish(true);
      else speak("Onay bekleyen işlem yok.");
      return;
    }
    if (command.kind === "clear_answer") { setPendingVoiceAction("clear"); speak("Yanıtı temizlemek için onayla de."); return; }
    if (command.kind === "finish_exam") { setPendingVoiceAction("finish"); speak("Denemeyi bitirmek için onayla de."); return; }
    if (command.kind === "flag_question") {
      if (unsaved) { speak("Önce seçtiğin yanıtı onayla."); return; }
      void saveAnswer(draft, !(exam.flags[question.id] ?? false));
      return;
    }
    if (command.kind === "read_time") { readRemaining(); return; }
    if (command.kind === "open_coach" || command.kind === "ask_hint") {
      speak("Canlı deneme sırasında koç kopya vermemek için kilitli. İstersen soruyu oku diyebilir, denemeyi bitir dediğinde sonuçlarda bu soruyu koçla çözebilir ya da soru bankasını aç diyerek koçla hemen çalışabilirsin.");
      return;
    }
    if (command.kind === "next_question") {
      if (unsaved) { speak("Önce seçtiğin yanıtı kaydetmek için onayla de ya da yanıtı temizle de."); return; }
      if (index < exam.questions.length - 1) move(index + 1);
      else speak("Son sorudasın. Denemeyi bitirmek için denemeyi bitir diyebilirsin.");
      return;
    }
    if (command.kind === "previous_question") {
      if (unsaved) { speak("Önce seçtiğin yanıtı kaydetmek için onayla de ya da yanıtı temizle de."); return; }
      if (index > 0) move(index - 1);
      else speak("İlk sorudasın.");
      return;
    }
    if (command.kind === "go_question") {
      if (unsaved) { speak("Önce seçtiğin yanıtı kaydetmek için onayla de."); return; }
      if (command.number <= exam.questions.length) move(command.number - 1);
      else speak(`Bu denemede ${exam.questions.length} soru var.`);
      return;
    }
    if (command.kind === "stop_audio") stop();
  };

  const handleExamFreeText = (spokenSentence: string) => {
    if (!exam) {
      speak("Denemeye başlamak için başlat diyebilir, farklı bir deneme için sekizinci deneme veya çıkmış sorular diyebilirsin.");
      return;
    }
    if (exam.state === "finished") {
      const resultsList = exam.results ?? [];
      const activeResult = resultsList[reviewIndex] ?? resultsList[0];
      if (!activeResult) return;
      if (activeResult.correct) {
        speak("Bu soru doğru görünüyor. Yanlışlarına geçmek için sonraki yanlış diyebilirsin.");
        return;
      }
      if (!activeResult.source_available) {
        speak("Bu soruda onaylı MEB kaynağı olmadığı için koç yanıtı veremiyorum; ama doğru cevabı oku diyebilirsin.");
        return;
      }
      setOpenReviewId(activeResult.question_id);
      if (activeResult.coach_turns === 0) {
        speak("Koçu açıp soruyu inceliyorum.");
        void requestCoach(activeResult.question_id, 1, undefined, true);
      } else if (activeResult.coach_turns === 1) {
        void requestCoach(activeResult.question_id, 2, spokenSentence, true);
      } else {
        const txt = coachReplies[activeResult.question_id]?.text ?? activeResult.coach_text;
        if (txt) speak(txt);
      }
      return;
    }
    speak(`Şu an ${index + 1}. sorudasın. Soruyu oku, şıkları oku, B şıkkını seç, onayla veya soru bankasını aç diyebilirsin.`);
  };

  useVoiceCaneScreen({
    screenId: !exam ? "exam-setup" : exam.state === "finished" ? "exam-finished" : `exam-q-${index + 1}`,
    arrivalMessage: !exam
      ? "AYT Tarih denemesi. Başlamak için başlat ya da deneme adı söyleyebilirsin."
      : exam.state === "finished"
        ? `Deneme tamamlandı! ${correctCount} doğru, ${wrongCount} yanlış, ${blankCount} boşun var. Sonuçları oku veya koçla çözelim diyebilirsin.`
        : index === 0
          ? "Soru 1. Dinlemek için soruyu oku, şıklar için şıkları oku diyebilirsin."
          : `Soru ${index + 1}.`,
    whereAmI: () => {
      if (!exam) {
        if (availability?.catalog_enabled && selectedPack) {
          return `AYT Tarih denemesi başlangıç ekranındasın. Seçili paket: ${selectedPack.title}, ${selectedPack.question_count} soru hazır. Başlamak için başlat veya örneğin beşinci deneme diyebilirsin.`;
        }
        return `AYT Tarih denemesi başlangıç ekranındasın. ${availability?.session_question_count ?? 81} soru hazır. Başlamak için başlat diyebilirsin.`;
      }
      if (exam.state === "finished") {
        return `Deneme sonuçlarındasın. ${correctCount} doğru, ${wrongCount} yanlış, ${blankCount} boş var. Şu an ${reviewIndex + 1}. sorudasın.`;
      }
      return `${exam.questions.length} soruluk denemenin ${index + 1}. sorusundasın. Kalan süre ${Math.floor(remaining / 60)} dakika ${remaining % 60} saniye. ${selectedChoiceLetter ? `Şu an ${selectedChoiceLetter} şıkkı seçili.` : "Henüz şık seçmedin."}`;
    },
    whatCanIDo: () => {
      if (!exam) return "Başlat, sekizinci deneme, çıkmış sorular, soru bankasını aç veya ana menüye dön diyebilirsin.";
      if (exam.state === "finished") return "Sonuçları oku, sonraki yanlış, koçla çözelim, doğru cevabı oku, yeni deneme veya ana menüye dön diyebilirsin.";
      return "Soruyu oku, şıkları oku, B şıkkını seç, onayla, sonraki soru, koçla çözelim veya denemeyi bitir diyebilirsin.";
    },
    examples: !exam
      ? ["başlat", "2. denemeyi seç", "çıkmış sorular", "ana menüye dön"]
      : exam.state === "finished"
        ? ["koçla çözelim", "sonuçları oku", "sonraki yanlış", "doğru cevabı oku", "yeni deneme"]
        : ["soruyu oku", "şıkları oku", "b şıkkını seç", "onayla", "koçla çözelim"],
    available: !exam
      ? ["start_exam", "select_pack", "read_selected", "open_coach", "ask_hint", "stop_audio", "back"]
      : exam.state === "finished"
        ? ["open_coach", "ask_hint", "explain_answer", "read_summary", "next_wrong", "read_selected", "next_question", "previous_question", "go_question", "restart_exam", "start_exam", "stop_audio", "back"]
        : ["read_selected", "show_choices", "read_choice", "select_choice", "confirm", "clear_answer", "flag_question", "read_time", "finish_exam", "open_coach", "ask_hint", "stop_audio", "next_question", "previous_question", "go_question", "back"],
    onCommand: voiceCommand,
    onFreeText: handleExamFreeText,
  });

  return <>
    <a className="skip" href="#exam-main">Ana içeriğe geç</a>
    <header className="site-header">
      <div className="site-header-inner">
        <p className="brand">Eriş<span>STEM</span></p>
        <p className="site-header-context">AYT Tarih Denemesi</p>
      </div>
    </header>

    <main id="exam-main" className="student-shell learning-shell">
      <div className="compact-top-bar">
        <button type="button" className="quiet-button" onClick={() => { if (!unsaved || window.confirm("Kaydedilmemiş seçiminiz var. Ana menüye dönülsün mü?")) { stop(); onBack(); } }}>← Ana menü</button>
        {exam?.state === "active" && <div className="compact-timer">
          <span aria-live="off">⏱ {Math.floor(remaining / 60)} dk {remaining % 60} sn</span>
          <button type="button" className="quiet-button" aria-keyshortcuts="Alt+T" onClick={readRemaining}>Süreyi oku</button>
        </div>}
      </div>

      <h1 ref={heading} tabIndex={-1}>{exam ? exam.state === "finished" ? "Deneme sonuçları" : `${exam.pack_title ? `${exam.pack_title} · ` : ""}Soru ${index + 1} / ${exam.questions.length}` : "AYT Tarih denemesi"}</h1>
      {status && <p role="status" className="status-banner">{status}</p>}

      {!exam ? <>
        <form className="study-card clean-setup-card" onSubmit={event => void start(event)}>
          {availability?.catalog_enabled && availability.categories && availability.packs ? <>
            <p className="setup-summary">{availability.total_pack_count} ayrı deneme/testte toplam {availability.total_question_count} AYT Tarih sorusu hazır.</p>
            <label htmlFor="exam-category">Kaynak türü
              <select
                id="exam-category"
                value={selectedCategoryId}
                onChange={event => {
                  const nextCat = event.target.value;
                  setSelectedCategoryId(nextCat);
                  const firstInCat = availability.packs?.find(item => item.category_id === nextCat);
                  if (firstInCat) setSelectedPackId(firstInCat.pack_id);
                }}
              >
                {availability.categories.map(category => {
                  const count = availability.packs?.filter(item => item.category_id === category.id).length ?? 0;
                  return <option key={category.id} value={category.id}>{category.title} ({count} test)</option>;
                })}
              </select>
            </label>
            <label htmlFor="exam-pack">Deneme veya test seçimi
              <select
                id="exam-pack"
                value={selectedPack?.pack_id ?? ""}
                onChange={event => setSelectedPackId(event.target.value)}
              >
                {categoryPacks.map(pack => {
                  const st = audioStatus[pack.pack_id];
                  const audioTag = st ? ` · V5 ses: ${st.ready_questions}/${st.total_questions}` : "";
                  return <option key={pack.pack_id} value={pack.pack_id}>{pack.title} · {pack.question_count} soru{audioTag}</option>;
                })}
              </select>
            </label>
            {selectedPack && <p className="source-note">
              {selectedPack.subtitle}
              {selectedPack.verified_evidence_count > 0 ? ` · ${selectedPack.verified_evidence_count} soruda MEB kaynaklı koçluk açık` : ""}
              {audioStatus[selectedPack.pack_id]
                ? ` · V5 ses hazır: ${audioStatus[selectedPack.pack_id].ready_questions}/${audioStatus[selectedPack.pack_id].total_questions} soru (${audioStatus[selectedPack.pack_id].ready}/${audioStatus[selectedPack.pack_id].total} parça)`
                : ""}
            </p>}
          </> : <p className="setup-summary">{availability ? `${availability.session_question_count} soruluk sesli deneme hazır.` : "Deneme bilgisi yükleniyor..."}</p>}

          <label htmlFor="exam-duration-preset">Süre seçimi
            <select
              id="exam-duration-preset"
              value={mode === "full" ? "full" : String(minutes)}
              onChange={event => {
                const val = event.target.value;
                if (val === "full") setMode("full");
                else { setMode("short"); setMinutes(Number(val)); }
              }}
            >
              <option value="5">Hızlı çalışma (5 dakika)</option>
              <option value="15">Orta prova (15 dakika)</option>
              <option value="30">Uzun prova (30 dakika)</option>
              <option value="full">Tam sınav süresi ({slot ? slot.base_minutes + slot.extra_minutes : 80} dakika)</option>
            </select>
          </label>

          <button type="submit" className="primary-action big-cta" disabled={busy || !selected || !slot || !confirmed || !availability}>
            Provayı başlat
          </button>

          <details className="compact-disclosure">
            <summary>Sınav düzenlemesi ve gizlilik ayrıntıları</summary>
            <label htmlFor="exam-profile">Sınav profili
              <select id="exam-profile" value={profileId} onChange={event => { const next = profiles.find(item => item.id === event.target.value); setProfileId(event.target.value); setSlotId(next?.slots[0]?.id ?? ""); }}>{profiles.map(item => <option value={item.id} key={item.id}>{item.title}</option>)}</select>
            </label>
            {selected && <>
              <p className="source-note">{selected.arrangement}</p>
              <p className="source-note"><a href={selected.source_url} target="_blank" rel="noreferrer">Resmî {selected.year} kılavuzu</a> · {selected.source_section}</p>
              <label htmlFor="exam-slot">Oturum
                <select id="exam-slot" value={slotId} onChange={event => setSlotId(event.target.value)}>{selected.slots.map(item => <option value={item.id} key={item.id}>{item.title}: {item.base_minutes} + {item.extra_minutes} dk</option>)}</select>
              </label>
            </>}
            <label className="learning-option"><input type="checkbox" checked={confirmed} onChange={event => setConfirmed(event.target.checked)} /><span>Bu profili kendi sınav düzenlemem veya çalışma provası için onaylıyorum.</span></label>
            <p className="source-note">Seçimleriniz yalnız geçici olarak tutulur ve 7 gün içinde otomatik silinir.</p>
          </details>
        </form>
      </> : exam.state === "active" && question ? <>
        <section className="study-card clean-question-card" aria-labelledby="exam-question">
          <div className="audio-toggle-row">
            <button type="button" className="primary-action" aria-keyshortcuts="Alt+R" onClick={() => readUnit("stem")}>▶ Soruyu oku</button>
            <button type="button" className="quiet-button" aria-keyshortcuts="Alt+S" onClick={readAllChoices}>☰ Şıkları oku</button>
            {voiceStatus && <button type="button" className="quiet-button" aria-keyshortcuts="Alt+X" onClick={stop}>■ Durdur</button>}
          </div>
          {voiceStatus && <p role="status" className="focused-audio-status">{voiceStatus}</p>}

          <div id="exam-question" className="practice-question question-stem-group">{renderQuestionBody(question.question)}</div>

          <fieldset disabled={busy || remaining === 0} aria-describedby="exam-question">
            <legend>Şık seçin (A–E)</legend>
            {question.choices.map((option, optionIndex) => {
              const letter = "ABCDE"[optionIndex] ?? String(optionIndex + 1);
              return <label className="learning-option" key={option.id}>
                <input type="radio" name="exam-answer" checked={draft === option.id} onChange={() => void saveAnswer(option.id)} />
                <span className="sr-only">Şık {letter}. </span>
                <span className="choice-letter" aria-hidden="true">{letter}</span>
                <span>{option.text}</span>
                {draft === option.id && <span className="choice-selected" aria-hidden="true">Seçildi</span>}
              </label>;
            })}
          </fieldset>

          {unsaved && <button type="button" className="primary-action" disabled={busy || remaining === 0} onClick={() => void saveAnswer(draft)}>Seçimi kaydet</button>}

          <div className="question-footer-nav">
            <button type="button" className="quiet-button" disabled={busy || unsaved || index === 0} onClick={() => move(index - 1)}>← Önceki</button>
            <button type="button" className="primary-action" disabled={busy || unsaved || index === exam.questions.length - 1} onClick={() => move(index + 1)}>Sonraki →</button>
            <button type="button" className="danger-button" disabled={busy || unsaved} onClick={() => void finish()}>Provayı bitir</button>
          </div>
        </section>

        <details className="compact-disclosure">
          <summary>Diğer seçenekler ve tüm sorular ({index + 1} / {exam.questions.length})</summary>
          <div className="student-actions">
            <button type="button" className="quiet-button" disabled={busy || unsaved || remaining === 0} onClick={() => void saveAnswer("", exam.flags[question.id] ?? false)}>Yanıtı temizle</button>
            <button type="button" className="quiet-button" disabled={busy || unsaved || remaining === 0} onClick={() => void saveAnswer(draft, !exam.flags[question.id])}>{exam.flags[question.id] ? "İşareti kaldır" : "Gözden geçirmek için işaretle"}</button>
            <button type="button" className="quiet-button" disabled={busy} onClick={() => void refresh()}>Yenile</button>
            <button type="button" className="danger-button" disabled={busy} onClick={() => void remove()}>Provayı sil</button>
          </div>
          <nav className="exam-navigation" aria-label="Soru gezinmesi">{exam.questions.map((item, i) => <button type="button" key={item.id} className={exam.answers[item.id] ? "is-answered" : ""} aria-current={i === index ? "step" : undefined} disabled={busy || unsaved} onClick={() => move(i)}>Soru {i + 1}{exam.answers[item.id] ? " · yanıtlı" : " · boş"}{exam.flags[item.id] ? " · işaretli" : ""}</button>)}</nav>
        </details>
      </> : <section className="study-card">
        <h2>Sonuçlar</h2>
        <p>Deneme bitti. Buradaki kaynak, yeniden deneme ve koçluk ilk deneme puanını değiştirmez.</p>
        <div className="exam-results-summary" aria-label="Sonuç özeti">
          <div className="exam-stat-card"><strong>{correctCount}</strong><span>Doğru</span></div>
          <div className="exam-stat-card"><strong>{wrongCount}</strong><span>Yanlış</span></div>
          <div className="exam-stat-card"><strong>{blankCount}</strong><span>Boş</span></div>
        </div>
        <div className="student-actions" role="group" aria-label="Sonuç filtresi">
          <button type="button" className={resultFilter === "all" ? "primary-action" : "quiet-button"} onClick={() => setResultFilter("all")}>Tümü ({exam.results?.length ?? 0})</button>
          <button type="button" className={resultFilter === "missed" ? "primary-action" : "quiet-button"} onClick={() => setResultFilter("missed")}>Yanlış ve boşlar ({wrongCount + blankCount})</button>
        </div>
        {externalCoachConfigured && (
          <div className="coach-mode-bar">
            <button
              type="button"
              className={externalCoachConsent ? "primary-action" : "quiet-button"}
              aria-pressed={externalCoachConsent}
              onClick={() => setExternalCoachConsent(current => !current)}
            >
              {externalCoachConsent
                ? "DeepSeek API: AÇIK (1. İpucu İçin Manuel Açıldı)"
                : "DeepSeek API: Kapalı (Yalnız Yerel Koç)"}
            </button>
            <span className="source-note">
              {externalCoachConsent
                ? "Buton açıkken yalnızca 1. ipucunda DeepSeek API çağrılır; 2. adımda çözüm yerel sunucudan gelir."
                : "DeepSeek API siz açmadan kesinlikle devreye girmez."}
            </span>
          </div>
        )}
        {exam.results?.map((result, i) => {
          if (resultFilter === "missed" && result.correct) return null;
          const activeCoachReply = coachReplies[result.question_id];
          const coachText = activeCoachReply?.text ?? result.coach_text;
          const reviewQuestion = exam.questions.find(item => item.id === result.question_id);
          const cards = sourceCards[result.question_id];
          return <details
            className="exam-result-item"
            key={result.question_id}
            open={openReviewId === result.question_id}
            onToggle={event => {
              if (event.currentTarget.open) {
                setOpenReviewId(result.question_id);
                setReviewIndex(i);
              } else if (openReviewId === result.question_id) {
                setOpenReviewId(null);
              }
            }}
          >
            <summary>Soru {i + 1}: {result.correct ? "doğru" : result.answered ? "yanlış" : "boş"}</summary>
            <div className="practice-question question-stem-group">{renderQuestionBody(reviewQuestion?.question ?? "")}</div>
            <ol className="exam-review-choices">{reviewQuestion?.choices.map(choice => <li key={choice.id}>{choice.text}</li>)}</ol>
            {result.source_available ? <section className="exam-review-source" aria-label={`Soru ${i + 1} kaynak kartı`}>
              <h3>Kısa kaynak kartı</h3>
              <button type="button" className="quiet-button" disabled={busy} onClick={() => void openSource(result.question_id)}>{cards ? "Kaynak kartını yenile" : "Kaynak kartını aç"}</button>
              {cards?.map((card, cardIndex) => <div className="exam-source-card" key={`${card.source_id}-${cardIndex}`}>
                <p><strong>Kaynak:</strong> {card.source_title}{card.page != null ? `, s. ${card.page}` : ""}</p>
                <p>{card.quote}</p>
                <button type="button" className="quiet-button" onClick={() => speak(`${card.source_title}. ${card.page != null ? `Sayfa ${card.page}. ` : ""}${card.quote}`)}>Kartı dinle</button>
              </div>)}
            </section> : <p>Bu soru için doğrulanmış kaynak kartı yok.</p>}
            {!result.correct && !result.review_attempt && !result.answer_visible && <section className="exam-review-retry" aria-label={`Soru ${i + 1} yeniden deneme`}>
              <h3>Yeniden dene</h3>
              <p>İstersen kaynağı okuyup bir seçenek seç. Bu seçim ilk deneme puanını değiştirmez.</p>
              <label htmlFor={`review-choice-${result.question_id}`}>Yeni seçimin</label>
              <select id={`review-choice-${result.question_id}`} value={reviewChoices[result.question_id] ?? ""} onChange={event => setReviewChoices(current => ({ ...current, [result.question_id]: event.target.value }))}>
                <option value="">Seçenek seç</option>
                {reviewQuestion?.choices.map(choice => <option key={choice.id} value={choice.id}>{choice.text}</option>)}
              </select>
              <label htmlFor={`review-reason-${result.question_id}`}>Gerekçen (isteğe bağlı)</label>
              <textarea id={`review-reason-${result.question_id}`} maxLength={1000} value={reviewReasons[result.question_id] ?? ""} onChange={event => setReviewReasons(current => ({ ...current, [result.question_id]: event.target.value }))} />
              <button type="button" className="primary-action" disabled={busy || !reviewChoices[result.question_id]} onClick={() => void saveReviewAttempt(result.question_id)}>Yeniden denememi kaydet</button>
            </section>}
            {result.review_attempt && <p className="notice" role="status"><strong>Yeniden deneme:</strong> {result.review_attempt.choice_text} — {result.review_attempt.correct ? "doğru" : "yanlış"}. İlk deneme puanın değişmedi.{result.review_attempt.reason ? ` Gerekçen: ${result.review_attempt.reason}` : ""}</p>}
            {!result.correct && result.source_available && !result.answer_visible && <button type="button" className="quiet-button" disabled={busy} onClick={() => void revealAnswer(result.question_id)}>Doğru yanıtı ve gerekçesini göster</button>}
            {result.correct_answer && <p className="notice"><strong>Doğru yanıt:</strong> {result.correct_answer}{result.explanation ? `. ${result.explanation}` : ""}</p>}
            {!result.correct && (result.source_available ? <section className="exam-result-coach" aria-label={`Soru ${i + 1} kaynaklı koçluk`}>
              {coachText && <>
                <p role="status">
                  <strong>Tarih koçu:</strong>{" "}
                  {activeCoachReply && (
                    <span className="tutor-provider-badge" data-provider={activeCoachReply.provider_detail ?? activeCoachReply.provider ?? "deterministic"}>
                      {examCoachProviderLabel(activeCoachReply)}
                    </span>
                  )}{" "}
                  {coachText}
                </p>
                {activeCoachReply?.external_requested && activeCoachReply.provider !== "deepseek" && (
                  <p className="source-note">Uyarı: DeepSeek API yanıt vermediği için yerel güvenli şablon gösterildi.</p>
                )}
                <div className="tutor-turn-actions">
                  <button type="button" className="quiet-button" onClick={() => speak(coachText)}>Koçun yanıtını dinle</button>
                  <button type="button" className="quiet-button" onClick={stop}>Durdur</button>
                </div>
              </>}
              {result.coach_turns === 0 && <button type="button" className="primary-action" disabled={busy} onClick={() => void requestCoach(result.question_id, 1)}>Koçla birlikte çöz</button>}
              {result.coach_turns === 1 && <>
                <div className="quick-chips" role="group" aria-label="Hızlı yanıtlar">
                  <button type="button" disabled={busy} onClick={() => setCoachResponse(current => ({ ...current, [result.question_id]: "İki seçeneğin tarihsel ilişkisini karıştırdım." }))}>İki seçeneği karıştırdım</button>
                  <button type="button" disabled={busy} onClick={() => setCoachResponse(current => ({ ...current, [result.question_id]: "Bu dönemdeki temel olayı hatırlayamadım." }))}>Dönemi hatırlayamadım</button>
                </div>
                <label htmlFor={`coach-response-${result.question_id}`}>Düşünceniz</label>
                <textarea id={`coach-response-${result.question_id}`} value={coachResponse[result.question_id] ?? ""} maxLength={1000} onChange={event => setCoachResponse(current => ({ ...current, [result.question_id]: event.target.value }))} />
                <LocalDictation disabled={busy} onText={value => setCoachResponse(current => ({ ...current, [result.question_id]: value }))} />
                <button type="button" className="primary-action" disabled={busy || !(coachResponse[result.question_id] ?? "").trim()} onClick={() => void requestCoach(result.question_id, 2)}>Paylaş ve ikinci ipucunu aç</button>
              </>}
            </section> : <p>Bu soruda onaylı MEB kanıtı bulunmadığından kaynaklı koçluk gösterilmiyor.</p>)}
          </details>;
        })}
        <div className="student-actions">
          <button type="button" className="primary-action" disabled={busy} onClick={resetToSetup}>Başka deneme seç</button>
          <button type="button" className="danger-button" disabled={busy} onClick={() => void remove()}>Prova verisini sil</button>
        </div>
      </section>}
    </main>
  </>;
}
