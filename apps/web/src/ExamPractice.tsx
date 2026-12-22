import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { MIC_LISTENING_EVENT, TTS_PLAYBACK_EVENT } from "./ExploreSpeech";
import { useLearningSpeech } from "./useLearningSpeech";
import { LocalDictation } from "./LocalDictation";
import { guideSpeak, useVoiceCaneScreen } from "./VoiceCane";
import { playCue } from "./sound_cues";
import { extractDurationMinutes, extractTurkishChoiceLetter, extractTurkishNumber, normalizeVoiceText, type VoiceIntent } from "./voice_commands";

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
type CoachHistoryItem = { role: "Öğrenci" | "Koç"; content: string; provider?: string };
type Exam = { id: string; revision: number; pack_id?: string; pack_title?: string; profile: Profile; slot: Slot; state: "active" | "finished";
  deadline: number; server_now: number; duration_minutes: number; notice: string;
  questions: { id: string; question: string; choices: { id: string; text: string }[] }[];
  answers: Record<string, string | null>; flags: Record<string, boolean>;
  results: { question_id: string; answered: boolean; correct: boolean; correct_answer: string | null; explanation: string | null; coach_turns: number; coach_text: string | null; coach_history?: CoachHistoryItem[]; source_available: boolean; source_opened: boolean; review_attempt: { choice_id: string; choice_text: string; reason: string; correct: boolean } | null; answer_visible: boolean }[] | null };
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

function providerTagLabel(provider?: string): string {
  if (provider === "deepseek") return "DeepSeek API (Manuel)";
  if (provider === "local_llm") return "Yerel 14B Model";
  if (provider === "reviewed_explanation") return "Onaylı Açıklama";
  return "Yerel Güvenli Şablon";
}

function examCoachProviderLabel(reply?: CoachReply): string {
  return providerTagLabel(reply?.provider === "deepseek" ? "deepseek" : reply?.provider_detail ?? reply?.provider);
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
  const [examPromptPhase, setExamPromptPhase] = useState<"idle" | "after_stem" | "after_choices" | "confirm_choice" | "confirm_finish">("idle");
  const [coachReplies, setCoachReplies] = useState<Record<string, CoachReply>>({});
  const [coachResponse, setCoachResponse] = useState<Record<string, string>>({});
  const [sourceCards, setSourceCards] = useState<Record<string, SourceCard[]>>({});
  const [reviewChoices, setReviewChoices] = useState<Record<string, string>>({});
  const [reviewReasons, setReviewReasons] = useState<Record<string, string>>({});
  const [externalCoachConsent, setExternalCoachConsent] = useState(false);
  const [externalCoachConfigured, setExternalCoachConfigured] = useState(false);
  const [localLlmOnline, setLocalLlmOnline] = useState<boolean | null>(null);
  const [localLlmAccepted, setLocalLlmAccepted] = useState(false);
  const [localLlmLatencyMs, setLocalLlmLatencyMs] = useState<number | null>(null);
  const [checkingCoachHealth, setCheckingCoachHealth] = useState(false);
  const [availability, setAvailability] = useState<ExamAvailability | null>(null);
  const [audioStatus, setAudioStatus] = useState<Record<string, PackAudioProgress>>({});
  const [selectedCategoryId, setSelectedCategoryId] = useState("");
  const [selectedPackId, setSelectedPackId] = useState("");
  const [pendingExamYear, setPendingExamYear] = useState<number | null>(null);
  const [setupStep, setSetupStep] = useState<"category" | "pack" | "duration" | "confirm">("category");
  const [resultFilter, setResultFilter] = useState<"all" | "missed">("missed");
  const [reviewIndex, setReviewIndex] = useState(0);
  const [reviewTab, setReviewTab] = useState<"coach" | "answer" | "source" | "retry">("coach");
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

  const refreshCoachHealth = useCallback(async (force = false) => {
    setCheckingCoachHealth(true);
    try {
      const response = await fetch(`${api}/v1/student/exams/coach-capabilities${force ? "?refresh=1" : ""}`, {
        headers: { "X-Role": "student" },
      });
      if (!response.ok) return;
      const data = await response.json() as {
        external_coach_configured?: boolean;
        local_llm_online?: boolean;
        local_llm_accepted?: boolean;
        local_llm_latency_ms?: number | null;
      };
      if (mounted.current) {
        setExternalCoachConfigured(data.external_coach_configured === true);
        setLocalLlmOnline(data.local_llm_online === true);
        setLocalLlmAccepted(data.local_llm_accepted === true);
        setLocalLlmLatencyMs(typeof data.local_llm_latency_ms === "number" ? data.local_llm_latency_ms : null);
      }
    } catch {
      if (mounted.current) setLocalLlmOnline(false);
    } finally {
      if (mounted.current) setCheckingCoachHealth(false);
    }
  }, [api]);

  useEffect(() => {
    const controller = new AbortController();
    mounted.current = true;
    const headers = { "X-Role": "student" };
    void refreshCoachHealth(false);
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
        setCoachResponse(current => ({ ...current, [questionId]: "" }));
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

  const readUnit = useCallback((unit: string, onFinished?: () => void) => {
    if (!exam || !question) return;
    const asset = speechAsset(unit);
    if (asset) speakUnit(asset.urlPath, asset.cacheKey, onFinished);
  }, [exam, question, speakUnit, speechAsset]);

  const hoverReadTimer = useRef<number | null>(null);
  const manualPlaybackRef = useRef(false);
  const guideSpeakingRef = useRef(false);
  const micListeningRef = useRef(false);

  useEffect(() => {
    const onTts = (event: Event) => {
      const detail = (event as CustomEvent<{ active?: boolean; source?: string }>).detail;
      if (detail?.source !== "content") {
        guideSpeakingRef.current = Boolean(detail?.active);
      }
    };
    const onMic = (event: Event) => {
      micListeningRef.current = Boolean((event as CustomEvent<{ active?: boolean }>).detail?.active);
      if (micListeningRef.current && hoverReadTimer.current !== null) {
        window.clearTimeout(hoverReadTimer.current);
        hoverReadTimer.current = null;
      }
    };
    window.addEventListener(TTS_PLAYBACK_EVENT, onTts);
    window.addEventListener(MIC_LISTENING_EVENT, onMic);
    return () => {
      window.removeEventListener(TTS_PLAYBACK_EVENT, onTts);
      window.removeEventListener(MIC_LISTENING_EVENT, onMic);
    };
  }, []);

  useEffect(() => {
    if (!voiceStatus) manualPlaybackRef.current = false;
  }, [voiceStatus]);

  const stopAllSpeech = useCallback(() => {
    manualPlaybackRef.current = false;
    if (hoverReadTimer.current !== null) {
      window.clearTimeout(hoverReadTimer.current);
      hoverReadTimer.current = null;
    }
    stop();
  }, [stop]);

  const cancelHoverRead = useCallback((stopPlayback = false) => {
    if (hoverReadTimer.current !== null) {
      window.clearTimeout(hoverReadTimer.current);
      hoverReadTimer.current = null;
    }
    if (stopPlayback && !manualPlaybackRef.current && !guideSpeakingRef.current && !micListeningRef.current) stop();
  }, [stop]);

  const scheduleHoverRead = useCallback((unit: string, delayMs = 120) => {
    if (manualPlaybackRef.current || guideSpeakingRef.current || micListeningRef.current) return;
    cancelHoverRead(true);
    hoverReadTimer.current = window.setTimeout(() => {
      hoverReadTimer.current = null;
      if (!manualPlaybackRef.current && !guideSpeakingRef.current && !micListeningRef.current) readUnit(unit);
    }, delayMs);
  }, [cancelHoverRead, readUnit]);

  const readUnitManual = useCallback((unit: string, onFinished?: () => void) => {
    cancelHoverRead(false);
    manualPlaybackRef.current = true;
    readUnit(unit, onFinished);
  }, [cancelHoverRead, readUnit]);

  const readAllChoices = useCallback((onFinished?: () => void) => {
    if (!question) return;
    cancelHoverRead(false);
    manualPlaybackRef.current = true;
    const assets = question.choices
      .map((_, i) => speechAsset(`choice-${"ABCDE"[i]}`))
      .filter((item): item is NonNullable<typeof item> => item !== null);
    speakUnits(assets, onFinished);
  }, [cancelHoverRead, question, speakUnits, speechAsset]);

  const askAfterStem = useCallback(() => {
    setExamPromptPhase("after_stem");
    guideSpeak("Şıkları okuyayım mı, yoksa soruyu bir daha mı okuyayım?", true);
  }, []);

  const askAfterChoices = useCallback(() => {
    setExamPromptPhase("after_choices");
    guideSpeak("Hangi şıkkı seçmek istersin? İstediğin şıkkı tekrar dinleyebilirsin.", true);
  }, []);

  // Automatically read ONLY the question stem whenever a new active question opens,
  // then ask whether to read choices or repeat the stem.
  const autoReadQuestionRef = useRef<string>("");
  useEffect(() => {
    if (!exam || exam.state !== "active" || !question) {
      autoReadQuestionRef.current = "";
      return;
    }
    const key = `${exam.id}:${question.id}`;
    if (autoReadQuestionRef.current === key) return;
    autoReadQuestionRef.current = key;
    setExamPromptPhase("idle");
    const timer = window.setTimeout(() => {
      readUnitManual("stem", askAfterStem);
    }, 260);
    return () => window.clearTimeout(timer);
  }, [askAfterStem, exam, question, readUnitManual]);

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
      if (key === "r") { event.preventDefault(); readUnitManual("stem"); }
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
    setSetupStep("category");
    setOpenReviewId(null);
    setDraft("");
    try { sessionStorage.removeItem(SESSION_KEY); } catch { /* ignore */ }
    setStatus("");
  };

  const selectPackByVoice = (query: string, num?: number, silent = false): CatalogPack | null => {
    if (!availability?.catalog_enabled || !availability.packs?.length) {
      if (!silent) guideSpeak("Deneme seçildi. Süre olarak kaç dakika yapalım? Beş, on, on beş veya otuz dakika diyebilirsin.", true);
      return null;
    }
    let catFilter = "";
    if (/çıkmış|2018|2019|2020|2021|2022|2023|2024|2025|2026/.test(query)) catFilter = "cikmis_sorular";
    else if (/tarama/.test(query)) catFilter = "tarama_testleri";
    else if (/dört dörtlük/.test(query)) catFilter = "dort_dortluk";
    else if (/deneme kitab/.test(query)) catFilter = "deneme_kitabi";
    else if (selectedCategoryId) catFilter = selectedCategoryId;

    const pool = catFilter ? availability.packs.filter(p => p.category_id === catFilter) : availability.packs;
    let chosen = pool[0] ?? availability.packs[0];
    if (num) {
      const byYearOrTitle = pool.find(p => p.title.includes(`${num}.`) || p.title.includes(String(num)) || p.pack_id.includes(String(num)));
      const byIndex = num >= 1 && num <= pool.length ? pool[num - 1] : undefined;
      if (byYearOrTitle) chosen = byYearOrTitle;
      else if (byIndex) chosen = byIndex;
    }
    if (chosen && !silent) {
      setSelectedCategoryId(chosen.category_id);
      setSelectedPackId(chosen.pack_id);
      playCue("select");
      guideSpeak("Deneme seçildi. Süre olarak kaç dakika yapalım? Beş, on, on beş veya otuz dakika diyebilirsin.", true);
    }
    return chosen ?? null;
  };

  const cleanSpokenPackTitle = (title: string) =>
    title
      .replace(/\([^)]*\)/g, " ")
      .replace(/\bAYT\b/gi, "")
      .replace(/\bMEB\b/gi, "")
      .replace(/[—–\-]+/g, " ")
      .replace(/\s+/g, " ")
      .trim();

  const chooseWizardCategory = (category: CatalogCategory) => {
    setSelectedCategoryId(category.id);
    setPendingExamYear(null);
    const firstInCat = availability?.packs?.find(item => item.category_id === category.id);
    if (firstInCat) setSelectedPackId(firstInCat.pack_id);
    setSetupStep("pack");
    playCue("select");
    if (category.id === "cikmis_sorular") {
      guideSpeak("Çıkmış sorular seçildi. Hangi yılın denemesini çözmek istersin? 2018 ile 2026 arasında bir yıl söyleyebilirsin.", true);
    } else {
      guideSpeak("Kaynak seçildi. Hangi denemeyi veya testi çözmek istersin? Birinci, ikinci gibi bir numara söyleyebilirsin.", true);
    }
  };

  const chooseWizardPack = (pack: CatalogPack) => {
    setSelectedCategoryId(pack.category_id);
    setSelectedPackId(pack.pack_id);
    setPendingExamYear(null);
    setSetupStep("duration");
    playCue("select");
    guideSpeak("Deneme seçildi. Süre olarak kaç dakika yapalım? Beş, on, on beş veya otuz dakika diyebilirsin.", true);
  };

  const chooseWizardDuration = (choice: number | "full") => {
    let spokenDuration = "Tam sınav süresi";
    if (choice === "full" || choice > 60) {
      setMode("full");
    } else {
      setMode("short");
      setMinutes(choice);
      spokenDuration = `${choice} dakika`;
    }
    setSetupStep("confirm");
    playCue("select");
    guideSpeak(`${spokenDuration} ayarlandı. Denemen hazır. Onaylıyor musun, başlatayım mı?`, true);
  };

  const stepBackWizard = () => {
    if (setupStep === "confirm") {
      setSetupStep("duration");
      guideSpeak("Süre seçimine dönüldü. Süre olarak kaç dakika yapalım?", true);
    } else if (setupStep === "duration") {
      setSetupStep("pack");
      guideSpeak("Deneme seçimine dönüldü. Hangi denemeyi çözmek istersin?", true);
    } else if (setupStep === "pack") {
      setSetupStep("category");
      guideSpeak("Kaynak seçimine dönüldü. Deneme kitabı, çıkmış sorular, tarama testleri veya dört dörtlük diyebilirsin.", true);
    } else {
      onBack();
    }
  };

  const voiceCommand = (command: VoiceIntent) => {
    if (!exam) {
      if (command.kind === "back") onBack();
      else if (command.kind === "previous_question") stepBackWizard();
      else if (command.kind === "confirm" || command.kind === "start_exam") {
        if (setupStep === "confirm" || command.kind === "start_exam") void startSession();
        else speak("Önce seçimi tamamla, ardından başlat diyebilirsin.");
      } else if (command.kind === "select_pack") {
        if (!command.number && availability?.categories?.length) {
          let catId = "";
          if (/çıkmış/.test(command.query)) catId = "cikmis_sorular";
          else if (/tarama/.test(command.query)) catId = "tarama_testleri";
          else if (/dört dörtlük/.test(command.query)) catId = "dort_dortluk";
          else if (/deneme/.test(command.query)) catId = "deneme_kitabi";
          const cat = availability.categories.find(c => c.id === catId);
          if (cat) {
            chooseWizardCategory(cat);
            return;
          }
        }
        // If user said a year like "2018" without specifying Tarih 1 vs Tarih 2, ask which paper!
        if (command.number && command.number >= 2015) {
          const yearMatches = (availability?.packs ?? []).filter(p => p.title.includes(String(command.number)));
          const wantsTwo = /\b(2|iki|ikinci)\b/.test(command.query.replace(String(command.number), ""));
          const wantsOne = /\b(1|bir|birinci)\b/.test(command.query.replace(String(command.number), ""));
          if (yearMatches.length > 1 && !wantsOne && !wantsTwo) {
            setSelectedCategoryId("cikmis_sorular");
            setSetupStep("pack");
            setPendingExamYear(command.number);
            playCue("select");
            guideSpeak("Bu yıl için Tarih 1 ve Tarih 2 var. Hangisini çözmek istersin? Tarih 1 veya Tarih 2 diyebilirsin.", true);
            return;
          }
          if (yearMatches.length > 1 && (wantsOne || wantsTwo)) {
            const targetPaper = wantsTwo ? "2" : "1";
            const exact = yearMatches.find(p => p.title.includes(`Tarih-${targetPaper}`) || p.title.includes(`Tarih ${targetPaper}`)) ?? yearMatches[wantsTwo ? 1 : 0];
            if (exact) { chooseWizardPack(exact); return; }
          }
        }
        const chosenPack = selectPackByVoice(command.query, command.number, true);
        if (chosenPack) chooseWizardPack(chosenPack);
      } else if (command.kind === "read_selected") {
        if (setupStep === "category") speak("Adım bir: Hangi kaynaktan çözmek istersin? Deneme kitabı, çıkmış sorular, tarama testleri veya dört dörtlük diyebilirsin.");
        else if (setupStep === "pack") speak("Adım iki: Hangi denemeyi veya testi çözmek istersin? Birinci, ikinci veya yıl söyleyebilirsin.");
        else if (setupStep === "duration") speak("Adım üç: Süre olarak kaç dakika yapalım? Beş, on, on beş veya otuz dakika diyebilirsin.");
        else speak(`${selectedPack ? cleanSpokenPackTitle(selectedPack.title) : "Deneme"}, ${mode === "full" ? (slot ? slot.base_minutes + slot.extra_minutes : 80) : minutes} dakika hazır. Onaylıyor musun, başlatayım mı?`);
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
      if (command.kind === "open_source" && activeResult) {
        setReviewTab("source");
        if (activeResult.source_available) {
          const existing = sourceCards[activeResult.question_id];
          if (existing?.length) {
            speak(`${existing[0].source_title}. ${existing[0].quote}`);
          } else {
            void openSource(activeResult.question_id);
            speak("Kaynak kanıtı açılıyor.");
          }
        } else {
          speak("Bu soru için onaylı kaynak kanıtı yok.");
        }
        return;
      }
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
    if (command.kind === "read_selected") { readUnitManual("stem", askAfterStem); return; }
    if (command.kind === "show_choices") { readAllChoices(askAfterChoices); return; }
    if (command.kind === "read_choice") {
      const item = choiceForLabel(command.label);
      if (item) readUnitManual(`choice-${command.label}`, askAfterChoices);
      return;
    }
    if (command.kind === "select_choice") {
      const item = choiceForLabel(command.label);
      if (!item) return;
      stopAllSpeech();
      setDraft(item.id);
      setPendingVoiceAction("save");
      setExamPromptPhase("confirm_choice");
      guideSpeak(`${command.label} şıkkını işaretledim. Onaylıyor musun?`, true);
      return;
    }
    if (command.kind === "confirm") {
      if (examPromptPhase === "after_stem" && !pendingVoiceAction) {
        readAllChoices(askAfterChoices);
        return;
      }
      const action = pendingVoiceAction;
      setPendingVoiceAction(null);
      setExamPromptPhase("idle");
      if (action === "save") {
        void saveAnswer(draft).then(() => {
          if (index < exam.questions.length - 1) {
            move(index + 1);
          } else {
            setPendingVoiceAction("finish");
            setExamPromptPhase("confirm_finish");
            guideSpeak("Son soruyu kaydettim. Denemeyi bitireyim mi?", true);
          }
        });
      } else if (action === "clear") {
        void saveAnswer("");
        guideSpeak("Seçim temizlendi. Hangi şıkkı seçmek istersin?", true);
      } else if (action === "finish") {
        void finish(true);
      } else {
        guideSpeak("Onay bekleyen işlem yok. Şıkları oku veya bir şık söyleyebilirsin.", true);
      }
      return;
    }
    if (command.kind === "clear_answer") { setPendingVoiceAction("clear"); guideSpeak("Yanıtı temizlemek için onaylıyorum de.", true); return; }
    if (command.kind === "finish_exam") { setPendingVoiceAction("finish"); setExamPromptPhase("confirm_finish"); guideSpeak("Denemeyi bitireyim mi? Onaylıyor musun?", true); return; }
    if (command.kind === "flag_question") {
      if (unsaved) { guideSpeak("Önce seçtiğin yanıtı onayla.", true); return; }
      void saveAnswer(draft, !(exam.flags[question.id] ?? false));
      return;
    }
    if (command.kind === "read_time") { readRemaining(); return; }
    if (command.kind === "open_coach" || command.kind === "ask_hint") {
      guideSpeak("Deneme sırasında koç kilitli. Denemeyi bitirince tüm yanlış soruları koçla çözebilirsin.", true);
      return;
    }
    if (command.kind === "next_question") {
      setPendingVoiceAction(null);
      setExamPromptPhase("idle");
      if (index < exam.questions.length - 1) move(index + 1);
      else {
        setPendingVoiceAction("finish");
        setExamPromptPhase("confirm_finish");
        guideSpeak("Son sorudasın. Denemeyi bitireyim mi?", true);
      }
      return;
    }
    if (command.kind === "previous_question") {
      setPendingVoiceAction(null);
      setExamPromptPhase("idle");
      if (index > 0) move(index - 1);
      else guideSpeak("İlk sorudasın.", true);
      return;
    }
    if (command.kind === "go_question") {
      setPendingVoiceAction(null);
      setExamPromptPhase("idle");
      if (command.number <= exam.questions.length) move(command.number - 1);
      else guideSpeak(`Bu denemede ${exam.questions.length} soru var.`, true);
      return;
    }
    if (command.kind === "stop_audio") stopAllSpeech();
  };

  const handleExamFreeText = (spokenSentence: string): boolean => {
    if (!exam) {
      const norm = normalizeVoiceText(spokenSentence);
      if (/^(?:geri|önceki|geri dön|değiştir|hayır)$/.test(norm)) {
        stepBackWizard();
        return true;
      }
      if (setupStep === "category" && availability?.categories?.length) {
        const cats = availability.categories;
        const num = extractTurkishNumber(norm);
        const byNum = num && num >= 1 && num <= cats.length ? cats[num - 1] : undefined;
        const byName = cats.find(c => {
          const title = normalizeVoiceText(c.title);
          return (
            norm.includes(title) ||
            (norm.includes("çıkmış") && title.includes("çıkmış")) ||
            (norm.includes("tarama") && title.includes("tarama")) ||
            (norm.includes("dört") && title.includes("dört")) ||
            ((norm.includes("deneme") || norm.includes("kitap")) && title.includes("deneme"))
          );
        });
        const chosen = byName ?? byNum;
        if (chosen) {
          // If the learner named both a category AND a pack number (e.g. "8. denemeyi çözelim"), jump straight to that pack!
          if (byName && num && num >= 1) {
            const catPool = (availability.packs ?? []).filter(p => p.category_id === chosen.id);
            const targetPack = num <= catPool.length ? catPool[num - 1] : undefined;
            if (targetPack) {
              chooseWizardPack(targetPack);
              return true;
            }
          }
          chooseWizardCategory(chosen);
          return true;
        }
        if (num && num > cats.length) {
          guideSpeak(`Toplam ${cats.length} kaynak var. 1 ile ${cats.length} arasında bir numara veya kaynak adı söyleyebilirsin.`, true);
          return true;
        }
        // Unrecognized freeform phrase -> let Tier 2 (BERTurk ONNX) classify it first!
        return false;
      }
      if (setupStep === "pack" && categoryPacks.length) {
        if (pendingExamYear) {
          const yearMatches = categoryPacks.filter(p => p.title.includes(String(pendingExamYear)));
          const wantsTwo = /\b(2|iki|ikinci)\b/.test(norm);
          const wantsOne = /\b(1|bir|birinci)\b/.test(norm);
          if (yearMatches.length && (wantsOne || wantsTwo)) {
            const targetPaper = wantsTwo ? "2" : "1";
            const exact = yearMatches.find(p => p.title.includes(`Tarih-${targetPaper}`) || p.title.includes(`Tarih ${targetPaper}`)) ?? yearMatches[wantsTwo ? 1 : 0];
            if (exact) { chooseWizardPack(exact); return true; }
          }
        }
        let num = extractTurkishNumber(norm);
        if (selectedCategoryId === "cikmis_sorular" && num !== null && num >= 18 && num <= 26 && (num > categoryPacks.length || /yıl/.test(norm))) {
          num = 2000 + num;
        }
        if (num && num >= 2015) {
          const yearMatches = categoryPacks.filter(p => p.title.includes(String(num)));
          const rest = norm.replace(String(num), "").replace(/iki\s+bin\s+[a-zçğıöşü]+(?:\s+[a-zçğıöşü]+)?/, "");
          const wantsTwo = /\b(2|iki|ikinci)\b/.test(rest);
          const wantsOne = /\b(1|bir|birinci)\b/.test(rest);
          if (yearMatches.length > 1 && !wantsOne && !wantsTwo) {
            setPendingExamYear(num);
            playCue("select");
            guideSpeak("Bu yıl için Tarih 1 ve Tarih 2 var. Hangisini çözmek istersin? Tarih 1 veya Tarih 2 diyebilirsin.", true);
            return true;
          }
          if (yearMatches.length > 1 && (wantsOne || wantsTwo)) {
            const targetPaper = wantsTwo ? "2" : "1";
            const exact = yearMatches.find(p => p.title.includes(`Tarih-${targetPaper}`) || p.title.includes(`Tarih ${targetPaper}`)) ?? yearMatches[wantsTwo ? 1 : 0];
            if (exact) { chooseWizardPack(exact); return true; }
          }
        }
        const byYear = num && num >= 2015 ? categoryPacks.find(p => p.title.includes(String(num))) : undefined;
        const byIdx = num && num >= 1 && num <= categoryPacks.length ? categoryPacks[num - 1] : undefined;
        const byTitle = categoryPacks.find(p => normalizeVoiceText(p.title).includes(norm));
        const chosen = byYear ?? byTitle ?? byIdx;
        if (chosen) {
          chooseWizardPack(chosen);
          return true;
        }
        if (num && num < 2015 && num > categoryPacks.length) {
          guideSpeak(`Bu kaynakta toplam ${categoryPacks.length} test var. 1 ile ${categoryPacks.length} arasında bir numara söyleyebilirsin.`, true);
          return true;
        }
        return false;
      }
      if (setupStep === "duration") {
        if (/tam\s*(?:süre|sınav)|süresiz/.test(norm)) {
          chooseWizardDuration("full");
          return true;
        }
        const num = extractDurationMinutes(norm);
        if (num && num >= 5 && num <= 120) {
          chooseWizardDuration(num > 60 ? "full" : num);
          return true;
        }
        if (num && num >= 1 && num < 5) {
          guideSpeak("Süre en az beş dakika olabilir. Beş, on, on beş, otuz dakika veya tam süre diyebilirsin.", true);
          return true;
        }
        return false;
      }
      if (setupStep === "confirm") {
        if (/(?:onaylam|hayır|istemiyorum|istemem|vazgeç|iptal|değiştir|başlatma|başlama|olmaz|değil)/.test(norm)) {
          stepBackWizard();
          return true;
        }
        if (/dakika|dakka|\bdk\b|saat/.test(norm)) {
          const num = extractDurationMinutes(norm);
          if (num && num >= 5 && num <= 120) {
            chooseWizardDuration(num > 60 ? "full" : num);
            return true;
          }
        }
        if (/tam\s*(?:süre|sınav)|süresiz/.test(norm)) {
          chooseWizardDuration("full");
          return true;
        }
        if (/\b(?:evet|onaylıyorum|onayla|onay|tamam|başla|başlat|başlayalım|hazırım|hazır|olur|tabii)\b/.test(norm)) {
          void startSession();
          return true;
        }
        return false;
      }
      return false;
    }
    if (exam.state === "finished") {
      const resultsList = exam.results ?? [];
      const activeResult = resultsList[reviewIndex] ?? resultsList[0];
      if (!activeResult) return false;
      if (activeResult.correct) {
        speak("Bu soru doğru görünüyor. Yanlışlarına geçmek için sonraki yanlış diyebilirsin.");
        return true;
      }
      if (!activeResult.source_available) {
        speak("Bu soruda onaylı MEB kaynağı olmadığı için koç yanıtı veremiyorum; ama doğru cevabı oku diyebilirsin.");
        return true;
      }
      setOpenReviewId(activeResult.question_id);
      if (activeResult.coach_turns === 0) {
        speak("Koçu açıp soruyu inceliyorum.");
        void requestCoach(activeResult.question_id, 1, spokenSentence, true);
      } else if (activeResult.coach_turns < 8) {
        void requestCoach(activeResult.question_id, activeResult.coach_turns + 1, spokenSentence, true);
      } else {
        const txt = coachReplies[activeResult.question_id]?.text ?? activeResult.coach_text;
        if (txt) speak(txt);
      }
      return true;
    }
    // Active exam free-form spoken answers ("evet", "hayır", "c", "ce şıkkını seç", "şıkları oku", "bir daha oku", "oku")
    const activeNorm = normalizeVoiceText(spokenSentence);
    if (exam.state === "active" && question) {
      if (/(?:onaylam|hayır|vazgeç|iptal|değiştir|olmasın|istemiyorum|istemem)/.test(activeNorm) && pendingVoiceAction) {
        setPendingVoiceAction(null);
        setExamPromptPhase("after_choices");
        setDraft(exam.answers[question.id] ?? "");
        guideSpeak("Tamam, başka bir şık söyleyebilirsin.", true);
        return true;
      }
      if (pendingVoiceAction && /\b(?:evet|tamam|onaylıyorum|onayla|onay|olur|kaydet|eminim|doğru|tabii)\b/.test(activeNorm)) {
        voiceCommand({ kind: "confirm" });
        return true;
      }
      const spokenLetter = extractTurkishChoiceLetter(activeNorm);
      if (spokenLetter) {
        if (/(?:oku|dinle|seslendir|ne diyor|neydi)/.test(activeNorm) && !/(?:seç|işaretle|olsun|diyorum)/.test(activeNorm)) {
          voiceCommand({ kind: "read_choice", label: spokenLetter });
        } else {
          voiceCommand({ kind: "select_choice", label: spokenLetter });
        }
        return true;
      }
      if (/(?:şık|ışık|sık|çık|seçenek)/.test(activeNorm)) {
        readAllChoices(askAfterChoices);
        return true;
      }
      if (/(?:soru|bir\s*daha|bidaha|bi\s*daha|bida|tekrar|baştan|yeniden)/.test(activeNorm)) {
        readUnitManual("stem", askAfterStem);
        return true;
      }
      if (/(?:evet|tamam|olur|oku|okuyalım|tabii|lütfen|hadi)/.test(activeNorm)) {
        if (examPromptPhase === "after_stem") {
          readAllChoices(askAfterChoices);
        } else {
          readUnitManual("stem", askAfterStem);
        }
        return true;
      }
    }
    // Unrecognized freeform phrase -> hand off to Tier 2 (BERTurk ONNX) for semantic intent classification!
    return false;
  };

  useVoiceCaneScreen({
    screenId: !exam ? `exam-setup-${setupStep}` : exam.state === "finished" ? "exam-finished" : `exam-q-${index + 1}`,
    arrivalMessage: !exam
      ? setupStep === "category"
        ? "Tarih deneme kurulumu. Hangi kaynaktan çözmek istersin? Deneme kitabı, çıkmış sorular, tarama testleri veya dört dörtlük diyebilirsin."
        : ""
      : exam.state === "finished"
        ? `Deneme tamamlandı! ${correctCount} doğru, ${wrongCount} yanlış, ${blankCount} boşun var. Yanlış sorular için koçla konuşma alanı açık.`
        : "",
    whereAmI: () => {
      if (!exam) {
        if (setupStep === "category") return "Şu anda AYT Tarih deneme kurulum sayfasındasın, birinci adım: kaynak seçimi. Bu sayfa çözmek istediğin soru kaynağını seçmen içindir. Şunları diyebilirsin: deneme kitabı, çıkmış sorular, tarama testleri veya ana menüye dön.";
        if (setupStep === "pack") return "Şu anda AYT Tarih deneme seçim sayfasındasın, ikinci adım: test seçimi. Bu sayfa çözmek istediğin denemeyi seçmen içindir. Şunları diyebilirsin: birinci deneme, ikinci deneme veya geri dön.";
        if (setupStep === "duration") return "Şu anda deneme süre seçim sayfasındasın, üçüncü adım. Bu sayfa deneme süreni belirlemen içindir. Şunları diyebilirsin: beş dakika, on dakika, on beş dakika, otuz dakika veya geri dön.";
        return `Şu anda deneme onay sayfasındasın. ${selectedPack ? cleanSpokenPackTitle(selectedPack.title) : "Deneme"}, ${mode === "full" ? (slot ? slot.base_minutes + slot.extra_minutes : 80) : minutes} dakika hazır. Şunları diyebilirsin: onayla, başlat veya geri dön.`;
      }
      if (exam.state === "finished") {
        return `Şu anda deneme sonuç ve koç inceleme sayfasındasın. Bu sayfa yanlışlarını görüp tarih koçuyla çalışman içindir. ${correctCount} doğru, ${wrongCount} yanlış, ${blankCount} boş var. Şunları diyebilirsin: sonraki yanlış, koçla çözelim, sonuçları oku veya ana menüye dön.`;
      }
      return `Şu anda AYT Tarih denemesi ${index + 1}. soru sayfasındasın. Bu sayfa soruyu sesli dinleyip şık işaretlemen içindir. ${selectedChoiceLetter ? `Şu an ${selectedChoiceLetter} şıkkı seçili.` : "Henüz şık seçmedin."} Şunları diyebilirsin: soruyu oku, şıkları oku, B şıkkını seç, sonraki soru veya denemeyi bitir.`;
    },
    whatCanIDo: () => {
      if (!exam) {
        if (setupStep === "category") return "Deneme kitabı, çıkmış sorular, tarama testleri, dört dörtlük veya ana menüye dön diyebilirsin.";
        if (setupStep === "pack") {
          return selectedCategoryId === "cikmis_sorular"
            ? "2018 ile 2026 arasında bir yıl söyleyebilir, ya da önceki adıma dönmek için geri diyebilirsin."
            : "Birinci, ikinci gibi bir test numarası söyleyebilir, ya da önceki adıma dönmek için geri diyebilirsin.";
        }
        if (setupStep === "duration") return "Beş dakika, on dakika, on beş dakika, otuz dakika, tam süre veya önceki adıma dönmek için geri diyebilirsin.";
        return "Başlatmak için evet veya onayla, değiştirmek için hayır veya geri diyebilirsin.";
      }
      if (exam.state === "finished") return "Sonuçları oku, sonraki yanlış, koçla çözelim, doğru cevabı oku, yeni deneme veya ana menüye dön diyebilirsin.";
      return "Soruyu oku, şıkları oku, B şıkkını seç, onayla, sonraki soru, koçla çözelim veya denemeyi bitir diyebilirsin.";
    },
    examples: !exam
      ? ["başlat", "2. denemeyi seç", "çıkmış sorular", "ana menüye dön"]
      : exam.state === "finished"
        ? ["koçla çözelim", "sonuçları oku", "sonraki yanlış", "doğru cevabı oku", "yeni deneme"]
        : ["soruyu oku", "şıkları oku", "b şıkkını seç", "onayla", "koçla çözelim"],
    available: !exam
      ? ["start_exam", "confirm", "select_pack", "read_selected", "previous_question", "open_coach", "ask_hint", "stop_audio", "back"]
      : exam.state === "finished"
        ? ["open_coach", "ask_hint", "explain_answer", "open_source", "read_summary", "next_wrong", "read_selected", "next_question", "previous_question", "go_question", "restart_exam", "start_exam", "stop_audio", "back"]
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
        <section className="study-card clean-setup-card" aria-label="Adım adım deneme kurulumu">
          {!availability ? (
            <p className="setup-summary">Deneme listesi hazırlanıyor...</p>
          ) : setupStep === "category" && availability.catalog_enabled && availability.categories ? (
            <>
              <p className="source-note">Adım 1 / 4 · Kaynak seçimi</p>
              <h2>Hangi kaynaktan çözmek istersin?</h2>
              <div className="hub-list" role="group" aria-label="Kaynak türleri">
                {availability.categories.map((category, catIdx) => {
                  const count = availability.packs?.filter(item => item.category_id === category.id).length ?? 0;
                  const cleanCat = cleanSpokenPackTitle(category.title);
                  return (
                    <button
                      key={category.id}
                      type="button"
                      className={`hub-card ${selectedCategoryId === category.id ? "hub-card-primary" : ""}`}
                      data-explore-summary={cleanCat}
                      onClick={() => chooseWizardCategory(category)}
                    >
                      <strong>{catIdx + 1}. {cleanCat}</strong>
                      <span>{count} test hazır</span>
                    </button>
                  );
                })}
              </div>
            </>
          ) : setupStep === "pack" && availability.catalog_enabled ? (
            <>
              <p className="source-note">
                Adım 2 / 4 · Seçili kaynak: {cleanSpokenPackTitle(availability.categories?.find(c => c.id === selectedCategoryId)?.title ?? "Tarih")}
              </p>
              <h2>Hangi denemeyi veya testi seçelim?</h2>
              <div className="hub-list" role="group" aria-label="Deneme ve test listesi">
                {categoryPacks.map((pack, packIdx) => {
                  const st = audioStatus[pack.pack_id];
                  const readyNote = st ? ` · V5 ses: ${st.ready_questions}/${st.total_questions}` : "";
                  const hasLeadingNumber = /^\s*\d+/.test(pack.title);
                  const displayTitle = hasLeadingNumber ? pack.title : `${packIdx + 1}. ${pack.title}`;
                  return (
                    <button
                      key={pack.pack_id}
                      type="button"
                      className={`hub-card ${selectedPack?.pack_id === pack.pack_id ? "hub-card-primary" : ""}`}
                      data-explore-summary={cleanSpokenPackTitle(displayTitle)}
                      onClick={() => chooseWizardPack(pack)}
                    >
                      <strong>{displayTitle}</strong>
                      <span>{pack.question_count} soru{readyNote}</span>
                    </button>
                  );
                })}
              </div>
              <div className="student-actions">
                <button type="button" className="quiet-button" onClick={stepBackWizard}>Önceki adım</button>
              </div>
            </>
          ) : setupStep === "duration" ? (
            <>
              <p className="source-note">
                Adım 3 / 4 · Seçili: {selectedPack ? cleanSpokenPackTitle(selectedPack.title) : "Tarih denemesi"}
              </p>
              <h2>Süre olarak kaç dakika yapalım?</h2>
              <div className="hub-list" role="group" aria-label="Süre seçenekleri">
                {[
                  { label: "5 dakika", desc: "Hızlı ısınma", value: 5 as const },
                  { label: "10 dakika", desc: "Kısa deneme", value: 10 as const },
                  { label: "15 dakika", desc: "Orta deneme", value: 15 as const },
                  { label: "30 dakika", desc: "Rahat çalışma", value: 30 as const },
                  { label: `${slot ? slot.base_minutes + slot.extra_minutes : 80} dakika`, desc: "Tam sınav süresi", value: "full" as const },
                ].map(opt => (
                  <button
                    key={String(opt.value)}
                    type="button"
                    className={`hub-card ${(opt.value === "full" ? mode === "full" : mode === "short" && minutes === opt.value) ? "hub-card-primary" : ""}`}
                    data-explore-summary={`${opt.label}, ${opt.desc}`}
                    onClick={() => chooseWizardDuration(opt.value)}
                  >
                    <strong>{opt.label}</strong>
                    <span>{opt.desc}</span>
                  </button>
                ))}
              </div>
              <div className="student-actions">
                <button type="button" className="quiet-button" onClick={stepBackWizard}>Önceki adım</button>
              </div>
            </>
          ) : (
            <>
              <p className="source-note">Adım 4 / 4 · Son onay</p>
              <h2>Hazır mısın, başlatayım mı?</h2>
              <div className="notice" role="status">
                <p><strong>Kaynak:</strong> {availability.categories?.find(c => c.id === selectedCategoryId)?.title ?? "Tarih"}</p>
                <p><strong>Deneme:</strong> {selectedPack ? `${selectedPack.title} (${selectedPack.question_count} soru)` : `${availability.session_question_count} soru`}</p>
                <p><strong>Süre:</strong> {mode === "full" ? (slot ? slot.base_minutes + slot.extra_minutes : 80) : minutes} dakika</p>
              </div>
              <div className="student-actions">
                <button
                  type="button"
                  className="primary-action big-cta"
                  disabled={busy || !selected || !slot || !confirmed}
                  onClick={() => void startSession()}
                >
                  {busy ? "Deneme açılıyor..." : "Onayla ve Başlat"}
                </button>
                <button type="button" className="quiet-button" disabled={busy} onClick={stepBackWizard}>Önceki adım</button>
              </div>
            </>
          )}
        </section>
      </> : exam.state === "active" && question ? <>
        <section className="study-card clean-question-card" aria-labelledby="exam-question">
          <div className="audio-toggle-row">
            <button type="button" className="primary-action" aria-keyshortcuts="Alt+R" onClick={() => readUnitManual("stem", askAfterStem)}><span aria-hidden="true">▶ </span>Soruyu oku</button>
            <button type="button" className="quiet-button" aria-keyshortcuts="Alt+S" onClick={() => readAllChoices(askAfterChoices)}><span aria-hidden="true">☰ </span>Şıkları oku</button>
            <button type="button" className="quiet-button" aria-keyshortcuts="Alt+X" disabled={!voiceStatus} onClick={stopAllSpeech}><span aria-hidden="true">■ </span>Durdur</button>
          </div>
          <span role="status" className="sr-only">{voiceStatus}</span>

          <div
            id="exam-question"
            className="practice-question question-stem-group"
            data-explore-skip="true"
            onMouseEnter={() => scheduleHoverRead("stem", 120)}
            onMouseLeave={() => cancelHoverRead(true)}
          >
            {renderQuestionBody(question.question)}
          </div>

          <fieldset disabled={busy || remaining === 0} aria-describedby="exam-question">
            <legend>Şık seçin (A–E)</legend>
            {question.choices.map((option, optionIndex) => {
              const letter = "ABCDE"[optionIndex] ?? String(optionIndex + 1);
              return <label
                className="learning-option"
                key={option.id}
                data-explore-skip="true"
                onMouseEnter={() => scheduleHoverRead(`choice-${letter}`, 120)}
                onMouseLeave={() => cancelHoverRead(true)}
              >
                <input
                  type="radio"
                  name="exam-answer"
                  checked={draft === option.id}
                  onFocus={() => scheduleHoverRead(`choice-${letter}`, 20)}
                  onChange={() => void saveAnswer(option.id)}
                />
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
      </> : (() => {
        const allResults = exam.results ?? [];
        const missedCount = wrongCount + blankCount;
        const effectiveFilter = resultFilter === "missed" && missedCount > 0 ? "missed" : "all";
        const visibleResults = effectiveFilter === "missed"
          ? allResults.filter(item => !item.correct)
          : allResults;
        const safePos = Math.min(reviewIndex, Math.max(0, visibleResults.length - 1));
        const result = visibleResults[safePos] ?? allResults[0];
        const originalIndex = result ? allResults.findIndex(item => item.question_id === result.question_id) : 0;
        const reviewQuestion = result ? exam.questions.find(item => item.id === result.question_id) : undefined;
        const activeCoachReply = result ? coachReplies[result.question_id] : undefined;
        const coachText = activeCoachReply?.text ?? result?.coach_text;
        const cards = result ? sourceCards[result.question_id] : undefined;
        const currentTab: "coach" | "answer" | "source" | "retry" =
          result?.correct && (reviewTab === "coach" || reviewTab === "retry") ? "answer" : reviewTab;

        const playReviewAudio = (unit: string) => {
          if (!exam || !result) return;
          speakUnit(
            `${api}/v1/student/exams/sessions/${exam.id}/questions/${encodeURIComponent(result.question_id)}/audio/${unit}`,
            `exam:${exam.id}:${result.question_id}:${unit}`,
          );
        };

        const goReview = (nextPos: number) => {
          stop();
          const clamped = Math.max(0, Math.min(visibleResults.length - 1, nextPos));
          setReviewIndex(clamped);
          const nextItem = visibleResults[clamped];
          if (nextItem) {
            setOpenReviewId(nextItem.question_id);
            setReviewTab(nextItem.correct ? "answer" : "coach");
            const num = allResults.findIndex(item => item.question_id === nextItem.question_id) + 1;
            const label = nextItem.correct ? "doğru" : nextItem.answered ? "yanlış" : "boş";
            speak(`Soru ${num}, ${label}. ${nextItem.correct ? "Doğru cevap sekmesi açık." : "Koçla konuşma alanı açık."}`);
          }
        };

        const selectTab = (tab: "coach" | "answer" | "source" | "retry") => {
          stop();
          setReviewTab(tab);
          if (!result) return;
          if (tab === "source" && result.source_available && !cards) {
            void openSource(result.question_id);
          }
          if (tab === "answer" && !result.correct && result.source_available && !result.answer_visible) {
            void revealAnswer(result.question_id);
          }
        };

        return <section className="study-card clean-question-card" aria-label="Deneme sonuçları">
          <div className="review-summary-strip" role="status">
            <strong>{correctCount} Doğru · {wrongCount} Yanlış · {blankCount} Boş</strong>
            <div className="student-actions">
              {missedCount > 0 && (
                <button
                  type="button"
                  className={effectiveFilter === "missed" ? "primary-action" : "quiet-button"}
                  onClick={() => { setResultFilter("missed"); setReviewIndex(0); setReviewTab("coach"); }}
                >
                  Yanlış ve boşlar ({missedCount})
                </button>
              )}
              <button
                type="button"
                className={effectiveFilter === "all" ? "primary-action" : "quiet-button"}
                onClick={() => { setResultFilter("all"); setReviewIndex(0); }}
              >
                Tüm sorular ({allResults.length})
              </button>
              <button type="button" className="quiet-button" disabled={busy} onClick={resetToSetup}>Başka deneme seç</button>
            </div>
          </div>

          {result && reviewQuestion && <>
            <div className="question-footer-nav" aria-label="İnceleme soru gezinmesi">
              <button type="button" className="quiet-button" disabled={safePos === 0} onClick={() => goReview(safePos - 1)}>Önceki soru</button>
              <h2 className="review-question-heading">
                Soru {originalIndex + 1} / {allResults.length} · {result.correct ? "Doğru" : result.answered ? "Yanlış" : "Boş"}
              </h2>
              <button type="button" className="primary-action" disabled={safePos >= visibleResults.length - 1} onClick={() => goReview(safePos + 1)}>Sonraki soru</button>
            </div>

            <div className="audio-toggle-row">
              <button type="button" className="quiet-button" onClick={() => playReviewAudio("stem")}>Soruyu dinle</button>
              {voiceStatus && <button type="button" className="quiet-button" onClick={stop}>Sesi durdur</button>}
            </div>

            <div
              className="practice-question question-stem-group"
              data-explore-skip="true"
              onMouseEnter={() => {
                cancelHoverRead(true);
                hoverReadTimer.current = window.setTimeout(() => playReviewAudio("stem"), 120);
              }}
              onMouseLeave={() => cancelHoverRead(true)}
            >
              {renderQuestionBody(reviewQuestion.question)}
            </div>

            <ol className="exam-review-choices" aria-label="Soru seçenekleri">
              {reviewQuestion.choices.map((choice, cIdx) => {
                const letter = "ABCDE"[cIdx] ?? String(cIdx + 1);
                const isSelected = exam.answers[result.question_id] === choice.id;
                return (
                  <li
                    key={choice.id}
                    data-explore-skip="true"
                    onMouseEnter={() => {
                      cancelHoverRead(true);
                      hoverReadTimer.current = window.setTimeout(() => playReviewAudio(`choice-${letter}`), 120);
                    }}
                    onMouseLeave={() => cancelHoverRead(true)}
                  >
                    <strong>{letter})</strong> {choice.text}
                    {isSelected && <span className="choice-selected"> · Senin seçimin</span>}
                  </li>
                );
              })}
            </ol>

            <div className="student-actions" role="tablist" aria-label="Soru inceleme adımları">
              {!result.correct && (
                <button
                  type="button"
                  role="tab"
                  aria-selected={currentTab === "coach"}
                  className={currentTab === "coach" ? "primary-action" : "quiet-button"}
                  onClick={() => selectTab("coach")}
                >
                  Koçla konuş
                </button>
              )}
              <button
                type="button"
                role="tab"
                aria-selected={currentTab === "answer"}
                className={currentTab === "answer" ? "primary-action" : "quiet-button"}
                onClick={() => selectTab("answer")}
              >
                Doğru cevabı gör
              </button>
              {result.source_available && (
                <button
                  type="button"
                  role="tab"
                  aria-selected={currentTab === "source"}
                  className={currentTab === "source" ? "primary-action" : "quiet-button"}
                  onClick={() => selectTab("source")}
                >
                  Kaynak kanıtı
                </button>
              )}
              {!result.correct && !result.answer_visible && (
                <button
                  type="button"
                  role="tab"
                  aria-selected={currentTab === "retry"}
                  className={currentTab === "retry" ? "primary-action" : "quiet-button"}
                  onClick={() => selectTab("retry")}
                >
                  Yeniden dene
                </button>
              )}
            </div>

            {currentTab === "coach" && !result.correct && (
              <section className="exam-result-coach" role="tabpanel" aria-label="Tarih koçu ile konuşma">
                {!result.source_available ? (
                  <p>Bu soruda onaylı MEB kanıtı bulunmadığından kaynaklı koçluk açılamıyor.</p>
                ) : <>
                  <div className="coach-mode-bar" role="group" aria-label="Koç motoru seçimi ve canlı sağlık durumu">
                    <button
                      type="button"
                      className={!externalCoachConsent ? "primary-action" : "quiet-button"}
                      aria-pressed={!externalCoachConsent}
                      onClick={() => {
                        setExternalCoachConsent(false);
                        if (localLlmOnline === false) {
                          setStatus("Colab 14B şu an pasif görünüyor; istek atılmadan güvenli şablon kullanılır. İstersen DeepSeek API seçebilirsin.");
                        }
                      }}
                    >
                      <span
                        className={`llm-status-led ${localLlmOnline === true && localLlmAccepted ? "is-online" : localLlmOnline === true ? "is-checking" : localLlmOnline === false ? "is-offline" : "is-checking"}`}
                        aria-hidden="true"
                      />
                      {localLlmOnline === true && localLlmAccepted
                        ? `Yerel 14B (Colab · ${localLlmLatencyMs ?? "?"} ms)`
                        : localLlmOnline === true
                          ? `Yerel 14B (Bağlı · Onay Bekliyor · ${localLlmLatencyMs ?? "?"} ms)`
                          : localLlmOnline === false
                            ? "Yerel 14B (Pasif)"
                            : "Yerel 14B (Kontrol ediliyor...)"}
                    </button>
                    {externalCoachConfigured && (
                      <button
                        type="button"
                        className={externalCoachConsent ? "primary-action" : "quiet-button"}
                        aria-pressed={externalCoachConsent}
                        onClick={() => setExternalCoachConsent(true)}
                      >
                        <span className="llm-status-led is-online" aria-hidden="true" />
                        DeepSeek API
                      </button>
                    )}
                    <button
                      type="button"
                      className="quiet-button"
                      disabled={checkingCoachHealth}
                      onClick={() => void refreshCoachHealth(true)}
                    >
                      {checkingCoachHealth ? "Test ediliyor..." : "↻ Durumu test et"}
                    </button>
                  </div>
                  {!externalCoachConsent && localLlmOnline === true && !localLlmAccepted && (
                    <p className="source-note">
                      Colab 14B bağlı ({localLlmLatencyMs ?? "?"} ms), ancak pilot onay kapısı kapalı olduğu için şu an <strong>Yerel Güvenli Şablon</strong> yanıt verir. Canlı çok turlu yapay zekâ koçu için yukarıdan <strong>DeepSeek API</strong> düğmesini seçebilirsin.
                    </p>
                  )}

                  {(() => {
                    const history: CoachHistoryItem[] = (result.coach_history && result.coach_history.length > 0)
                      ? result.coach_history
                      : (coachText ? [{ role: "Koç", content: coachText, provider: activeCoachReply?.provider_detail ?? activeCoachReply?.provider }] : []);
                    if (!history.length) return null;
                    return (
                      <div className="coach-chat-thread" role="log" aria-live="polite" aria-label="Koç konuşma geçmişi">
                        {history.map((msg, msgIdx) => (
                          <div
                            key={`${result.question_id}-msg-${msgIdx}`}
                            className={`coach-chat-msg ${msg.role === "Öğrenci" ? "coach-chat-student" : "coach-chat-coach"}`}
                          >
                            <div className="coach-chat-meta">
                              <strong>{msg.role === "Öğrenci" ? "Sen" : "Tarih Koçu"}</strong>
                              {msg.role === "Koç" && (
                                <span className="tutor-provider-badge" data-provider={msg.provider ?? "deterministic"}>
                                  {providerTagLabel(msg.provider)}
                                </span>
                              )}
                            </div>
                            <p>{msg.content}</p>
                            {msg.role === "Koç" && (
                              <div className="tutor-turn-actions">
                                <button type="button" className="quiet-button" onClick={() => speak(msg.content)}>Yanıtı dinle</button>
                                <button type="button" className="quiet-button" onClick={stop}>Durdur</button>
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    );
                  })()}

                  {result.coach_turns < 8 ? (
                    <div className="coach-input-stack">
                      <div className="quick-chips" role="group" aria-label="Hızlı sorular">
                        <button type="button" disabled={busy} onClick={() => setCoachResponse(current => ({ ...current, [result.question_id]: "Bilmiyorum, bu soruyu adım adım açıklar mısın?" }))}>Bilmiyorum, açıkla</button>
                        <button type="button" disabled={busy} onClick={() => setCoachResponse(current => ({ ...current, [result.question_id]: "İki şıkkı karıştırdım, farkını açıklar mısın?" }))}>İki şıkkı karıştırdım</button>
                        <button type="button" disabled={busy} onClick={() => setCoachResponse(current => ({ ...current, [result.question_id]: "Bu dönemdeki olayı hatırlayamadım, ipucu verir misin?" }))}>İpucu ver</button>
                        <button type="button" disabled={busy} onClick={() => setCoachResponse(current => ({ ...current, [result.question_id]: "Sorunun kökünde neye dikkat etmeliyim?" }))}>Neye dikkat etmeliyim?</button>
                      </div>
                      <label htmlFor={`coach-response-${result.question_id}`}>
                        {result.coach_turns === 0 ? "Koça sor veya düşünceni yaz (isteğe bağlı)" : `Konuşmaya devam et (Tur ${result.coach_turns + 1} / 8)`}
                      </label>
                      <textarea
                        id={`coach-response-${result.question_id}`}
                        rows={2}
                        placeholder="Örneğin: A ile C arasında kaldım, neden yanlış oldu?"
                        value={coachResponse[result.question_id] ?? ""}
                        maxLength={1000}
                        onChange={event => setCoachResponse(current => ({ ...current, [result.question_id]: event.target.value }))}
                        onKeyDown={event => {
                          if (event.key === "Enter" && !event.shiftKey && !busy) {
                            const draftMsg = (coachResponse[result.question_id] ?? "").trim();
                            if (result.coach_turns === 0 || draftMsg) {
                              event.preventDefault();
                              void requestCoach(result.question_id, result.coach_turns + 1, draftMsg, true);
                            }
                          }
                        }}
                      />
                      <div className="student-actions">
                        <LocalDictation disabled={busy} onText={value => setCoachResponse(current => ({ ...current, [result.question_id]: value }))} />
                        <button
                          type="button"
                          className="primary-action"
                          disabled={busy || (result.coach_turns > 0 && !(coachResponse[result.question_id] ?? "").trim())}
                          onClick={() => void requestCoach(result.question_id, result.coach_turns + 1, coachResponse[result.question_id] ?? "", true)}
                        >
                          {busy ? "Koç düşünüyor..." : result.coach_turns === 0 ? "Koçla konuşmayı başlat" : "Koça gönder"}
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="student-actions">
                      <p className="source-note">Bu soru için 8 turluk koçluk sohbeti tamamlandı.</p>
                      <button type="button" className="primary-action" onClick={() => selectTab("answer")}>Doğru cevabı gör</button>
                      {safePos < visibleResults.length - 1 && (
                        <button type="button" className="quiet-button" onClick={() => goReview(safePos + 1)}>Sonraki soruya geç</button>
                      )}
                    </div>
                  )}
                </>}
              </section>
            )}

            {currentTab === "answer" && (
              <section role="tabpanel" aria-label="Doğru cevap ve açıklama">
                {result.correct_answer ? (
                  <div className="notice">
                    <p><strong>Doğru cevap:</strong> {result.correct_answer}</p>
                    {result.explanation && <p>{result.explanation}</p>}
                    <button type="button" className="quiet-button" onClick={() => speak(`Doğru cevap ${result.correct_answer}. ${result.explanation ?? ""}`)}>Açıklamayı dinle</button>
                  </div>
                ) : result.correct ? (
                  <p className="notice">Bu soruyu doğru yanıtladın.</p>
                ) : (
                  <button type="button" className="primary-action" disabled={busy} onClick={() => void revealAnswer(result.question_id)}>
                    {busy ? "Açılıyor..." : "Doğru cevabı ve açıklamayı göster"}
                  </button>
                )}
              </section>
            )}

            {currentTab === "source" && (
              <section className="exam-review-source" role="tabpanel" aria-label="Kaynak kanıtı">
                {!cards ? (
                  <button type="button" className="primary-action" disabled={busy} onClick={() => void openSource(result.question_id)}>
                    {busy ? "Kanıt yükleniyor..." : "Kaynak kanıtını aç"}
                  </button>
                ) : cards.map((card, cardIndex) => (
                  <div className="exam-source-card" key={`${card.source_id}-${cardIndex}`}>
                    <p><strong>{card.source_title}</strong>{card.page != null ? ` · Sayfa ${card.page}` : ""}</p>
                    <p>{card.quote}</p>
                    <button type="button" className="quiet-button" onClick={() => speak(`${card.source_title}. ${card.page != null ? `Sayfa ${card.page}. ` : ""}${card.quote}`)}>Kanıtı dinle</button>
                  </div>
                ))}
              </section>
            )}

            {currentTab === "retry" && !result.correct && (
              <section className="exam-review-retry" role="tabpanel" aria-label="Yeniden dene">
                {result.review_attempt ? (
                  <p className="notice" role="status">
                    <strong>Yeni seçimin:</strong> {result.review_attempt.choice_text} — {result.review_attempt.correct ? "doğru" : "yanlış"}. (İlk deneme puanın değişmedi.)
                  </p>
                ) : <>
                  <fieldset>
                    <legend>Yeni şıkkını seç (ilk puanın değişmez)</legend>
                    {reviewQuestion.choices.map((choice, cIdx) => {
                      const letter = "ABCDE"[cIdx] ?? String(cIdx + 1);
                      return (
                        <label className="learning-option" key={choice.id}>
                          <input
                            type="radio"
                            name={`retry-${result.question_id}`}
                            checked={(reviewChoices[result.question_id] ?? "") === choice.id}
                            onChange={() => setReviewChoices(current => ({ ...current, [result.question_id]: choice.id }))}
                          />
                          <span className="choice-letter" aria-hidden="true">{letter}</span>
                          <span>{choice.text}</span>
                        </label>
                      );
                    })}
                  </fieldset>
                  <button
                    type="button"
                    className="primary-action"
                    disabled={busy || !reviewChoices[result.question_id]}
                    onClick={() => void saveReviewAttempt(result.question_id)}
                  >
                    Yeni seçimimi kontrol et
                  </button>
                </>}
              </section>
            )}
          </>}
        </section>;
      })()}
    </main>
  </>;
}
