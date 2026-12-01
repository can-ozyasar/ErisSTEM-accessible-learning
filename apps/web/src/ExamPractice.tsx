import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { useLearningSpeech } from "./useLearningSpeech";
import { LocalDictation } from "./LocalDictation";
import { useVoiceCaneScreen } from "./VoiceCane";
import { playCue } from "./sound_cues";
import type { VoiceIntent } from "./voice_commands";

type Slot = { id: string; title: string; base_minutes: number; extra_minutes: number };
type Profile = { id: string; title: string; year: number; verified_at: string; source_url: string; source_section: string; arrangement: string; slots: Slot[] };
type ExamAvailability = { title: string; content_mode: string | null; question_count: number; session_question_count: number };
type Exam = { id: string; revision: number; profile: Profile; slot: Slot; state: "active" | "finished";
  deadline: number; server_now: number; duration_minutes: number; notice: string;
  questions: { id: string; question: string; choices: { id: string; text: string }[] }[];
  answers: Record<string, string | null>; flags: Record<string, boolean>;
  results: { question_id: string; answered: boolean; correct: boolean; correct_answer: string | null; explanation: string | null; coach_turns: number; coach_text: string | null; source_available: boolean }[] | null };
type CoachReply = { stage: string; turn: number; text: string; source_ids: string[]; can_reveal_explanation: boolean; provider?: "local" | "deepseek" };
const SESSION_KEY = "eristem:exam-session:v1";
function readSessionId() { try { return sessionStorage.getItem(SESSION_KEY); } catch { return null; } }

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
  const [externalCoachConsent, setExternalCoachConsent] = useState(false);
  const [externalCoachConfigured, setExternalCoachConfigured] = useState(false);
  const [availability, setAvailability] = useState<ExamAvailability | null>(null);
  const [resultFilter, setResultFilter] = useState<"all" | "missed">("all");
  const inFlight = useRef(false);
  const mounted = useRef(true);
  const heading = useRef<HTMLHeadingElement>(null);
  const { speak, speakUnit, speakUnits, stop, status: voiceStatus } = useLearningSpeech(1);
  const selected = profiles.find(item => item.id === profileId);
  const slot = selected?.slots.find(item => item.id === slotId);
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
      if (!controller.signal.aborted) setAvailability(data);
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
      const created = await call("/sessions", "POST", { profile_id: profileId, slot_id: slotId,
        arrangement_confirmed: confirmed, mode, short_minutes: minutes });
      if (!created || !mounted.current) return;
      setPendingVoiceAction(null); setIndex(0); accept(created, Date.now());
      playCue("success");
      try { sessionStorage.setItem(SESSION_KEY, created.id); setStatus("Deneme başladı."); }
      catch { setStatus("Deneme başladı."); }
    });
  }, [accept, availability, call, confirmed, minutes, mode, profileId, run, selected, slot, slotId]);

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

  async function requestCoach(questionId: string, turn: number) {
    if (!exam || exam.state !== "finished") return;
    await run(async () => {
      const response = await fetch(`${api}/v1/student/exams/sessions/${exam.id}/review/${encodeURIComponent(questionId)}/coach`, {
        method: "POST", headers: { "X-Role": "student", "Content-Type": "application/json" },
        body: JSON.stringify({ revision: exam.revision, turn, learner_response: coachResponse[questionId] ?? "", external_coach_consent: externalCoachConsent }),
      });
      if (!response.ok) throw new Error("Koç yanıtı şu anda hazır değil.");
      const data = await response.json() as { reply: CoachReply; exam: Exam };
      if (mounted.current) {
        setCoachReplies(current => ({ ...current, [questionId]: data.reply }));
        accept(data.exam, Date.now());
        playCue("reply");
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

  const voiceCommand = (command: VoiceIntent) => {
    if (!exam) {
      if (command.kind === "back") onBack();
      else if (command.kind === "start_exam") void startSession();
      return;
    }
    if (exam.state !== "active" || !question || remaining === 0) {
      if (command.kind === "back") { stop(); onBack(); }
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
      speak(`Şık ${command.label}. ${item.text}. Kaydetmek için onayla de.`);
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
    if (command.kind === "next_question" && index < exam.questions.length - 1) { move(index + 1); return; }
    if (command.kind === "previous_question" && index > 0) { move(index - 1); return; }
    if (command.kind === "go_question" && command.number <= exam.questions.length) { move(command.number - 1); return; }
    if (command.kind === "stop_audio") stop();
  };

  const correctCount = exam?.results?.filter(item => item.correct).length ?? 0;
  const wrongCount = exam?.results?.filter(item => item.answered && !item.correct).length ?? 0;
  const blankCount = exam?.results?.filter(item => !item.answered).length ?? 0;

  useVoiceCaneScreen({
    screenId: !exam ? "exam-setup" : exam.state === "finished" ? "exam-finished" : `exam-q-${index + 1}`,
    arrivalMessage: !exam
      ? "AYT Tarih denemesi. Başlamak için başlat diyebilirsin."
      : exam.state === "finished"
        ? `Deneme tamamlandı. ${correctCount} doğru, ${wrongCount} yanlış.`
        : index === 0
          ? "Soru 1. Dinlemek için oku, şıklar için şıkları oku diyebilirsin."
          : `Soru ${index + 1}.`,
    whereAmI: () => {
      if (!exam) {
        return `AYT Tarih denemesi başlangıç ekranındasın. ${availability?.session_question_count ?? 81} soru hazır. Başlamak için başlat diyebilirsin.`;
      }
      if (exam.state === "finished") {
        return `Deneme sonuçlarındasın. ${correctCount} doğru, ${wrongCount} yanlış, ${blankCount} boş var.`;
      }
      return `${exam.questions.length} soruluk denemenin ${index + 1}. sorusundasın. Kalan süre ${Math.floor(remaining / 60)} dakika ${remaining % 60} saniye. ${selectedChoiceLetter ? `Şu an ${selectedChoiceLetter} şıkkı seçili.` : "Henüz şık seçmedin."}`;
    },
    whatCanIDo: () => {
      if (!exam) return "Başlat veya ana menüye dön diyebilirsin.";
      if (exam.state === "finished") return "Ana menüye dön diyebilirsin.";
      return "Soruyu oku, şıkları oku, B şıkkını seç, onayla, sonraki soru veya denemeyi bitir diyebilirsin.";
    },
    examples: !exam
      ? ["başlat", "neredeyim", "ana menüye dön"]
      : ["soruyu oku", "şıkları oku", "b şıkkını seç", "onayla", "sonraki soru"],
    available: !exam
      ? ["start_exam", "back"]
      : exam.state === "finished"
        ? ["back"]
        : ["read_selected", "show_choices", "read_choice", "select_choice", "confirm", "clear_answer", "flag_question", "read_time", "finish_exam", "stop_audio", "next_question", "previous_question", "go_question", "back"],
    onCommand: voiceCommand,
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

      <h1 ref={heading} tabIndex={-1}>{exam ? exam.state === "finished" ? "Deneme sonuçları" : `Soru ${index + 1} / ${exam.questions.length}` : "AYT Tarih denemesi"}</h1>
      {status && <p role="status" className="status-banner">{status}</p>}

      {!exam ? <>
        <form className="study-card clean-setup-card" onSubmit={event => void start(event)}>
          <p className="setup-summary">{availability ? `${availability.session_question_count} soruluk sesli deneme hazır.` : "Deneme bilgisi yükleniyor..."}</p>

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

          <p id="exam-question" className="practice-question">{question.question}</p>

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
        <div className="exam-results-summary" aria-label="Sonuç özeti">
          <div className="exam-stat-card"><strong>{correctCount}</strong><span>Doğru</span></div>
          <div className="exam-stat-card"><strong>{wrongCount}</strong><span>Yanlış</span></div>
          <div className="exam-stat-card"><strong>{blankCount}</strong><span>Boş</span></div>
        </div>
        <div className="student-actions" role="group" aria-label="Sonuç filtresi">
          <button type="button" className={resultFilter === "all" ? "primary-action" : "quiet-button"} onClick={() => setResultFilter("all")}>Tümü ({exam.results?.length ?? 0})</button>
          <button type="button" className={resultFilter === "missed" ? "primary-action" : "quiet-button"} onClick={() => setResultFilter("missed")}>Yanlış ve boşlar ({wrongCount + blankCount})</button>
        </div>
        {externalCoachConfigured && <label className="learning-option"><input type="checkbox" checked={externalCoachConsent} onChange={event => setExternalCoachConsent(event.target.checked)} /><span>İsteğe bağlı çevrim içi koçluğu kabul ediyorum.</span></label>}
        {exam.results?.map((result, i) => {
          if (resultFilter === "missed" && result.correct) return null;
          const coachText = coachReplies[result.question_id]?.text ?? result.coach_text;
          return <details className="exam-result-item" key={result.question_id}>
            <summary>Soru {i + 1}: {result.correct ? "doğru" : result.answered ? "yanlış" : "boş"}</summary>
            <p className="practice-question">{exam.questions.find(item => item.id === result.question_id)?.question}</p>
            {result.correct_answer && <p className="notice"><strong>Doğru yanıt:</strong> {result.correct_answer}. {result.explanation}</p>}
            {!result.correct && (result.source_available ? <section className="exam-result-coach" aria-label={`Soru ${i + 1} kaynaklı koçluk`}>
              {coachText && <>
                <p role="status"><strong>Tarih koçu:</strong> {coachText}</p>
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
            </section> : <p>Bu soruda onaylı MEB kanıtı bulunmadığından koçluk gösterilmiyor.</p>)}
          </details>;
        })}
        <div className="student-actions">
          <button type="button" className="danger-button" disabled={busy} onClick={() => void remove()}>Prova verisini sil</button>
        </div>
      </section>}
    </main>
  </>;
}
