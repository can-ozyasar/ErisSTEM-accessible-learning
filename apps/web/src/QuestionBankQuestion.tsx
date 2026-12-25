import { useCallback, useEffect, useRef, useState } from "react";
import { claimAudioChannel, releaseAudioChannel } from "./audio_arbiter";
import { emitContentPlayback, EXPLORE_READ_EVENT } from "./ExploreSpeech";
import { fetchAudio } from "./audio_cache";
import { QuestionTutor, TUTOR_HINT_EVENT } from "./QuestionTutor";
import { useVoiceCaneScreen } from "./VoiceCane";
import { playCue } from "./sound_cues";

export type QuestionBankQuestionData = {
  id: string; number: number; question_type: "multiple_choice" | "open_response" | "fill_blank" | "true_false"; status: "draft" | "review_required" | "approved";
  parts: { id: string; kind: "stem" | "prompt" | "statement" | "caption" | "instruction" | "choice_table_header"; text: string; spoken_text: string; source: { page: number; bbox: number[] } }[];
  choices: { label: "A" | "B" | "C" | "D" | "E"; text: string; spoken_text: string }[];
  visuals: { id: string; kind: string; description: string | null; description_reviewed: boolean; caption: string | null; source: { page: number; bbox: number[] } }[];
};
export type QuestionBankUnit = { id: string; kind: string; label: string; spoken_text: string };
type AudioSegment = { id: string; spoken_text: string };

export function QuestionBankQuestion({ question, units, segments, api, onBack, onPrevious, onNext }: {
  question: QuestionBankQuestionData; units: QuestionBankUnit[]; segments: AudioSegment[]; api: string; onBack?: () => void; onPrevious?: () => void; onNext?: () => void;
}) {
  const [answer, setAnswer] = useState("");
  const [reason, setReason] = useState("");
  const [helpOpen, setHelpOpen] = useState(false);
  const [audioStatus, setAudioStatus] = useState("");
  const [isPlaying, setIsPlaying] = useState(false);
  const [selectedUnit, setSelectedUnit] = useState<string | null>(null);
  const heading = useRef<HTMLHeadingElement | null>(null);
  const choices = useRef<HTMLFieldSetElement | null>(null);
  const tutorHeading = useRef<HTMLHeadingElement | null>(null);
  const player = useRef<HTMLAudioElement | null>(null);
  const url = useRef<string | null>(null);
  const serial = useRef(0);
  const playbackActive = useRef(false);
  const setPlayback = useCallback((active: boolean) => {
    if (playbackActive.current === active) return;
    playbackActive.current = active;
    emitContentPlayback(active);
  }, []);

  useEffect(() => {
    const frame = window.requestAnimationFrame(() => heading.current?.focus());
    return () => window.cancelAnimationFrame(frame);
  }, []);

  const cacheKey = useCallback((unitId: string) => `question:${question.id}:${unitId}:${[...units, ...segments].map(unit => unit.spoken_text).join("|")}`, [question.id, segments, units]);
  const audioUrl = useCallback((unitId: string) => `${api}/v1/question-bank/student/questions/${encodeURIComponent(question.id)}/audio/${encodeURIComponent(unitId)}`, [api, question.id]);

  const arbiterToken = useRef<number | null>(null);
  const stop = useCallback(() => {
    serial.current += 1;
    player.current?.pause();
    player.current = null;
    if (url.current) URL.revokeObjectURL(url.current);
    url.current = null;
    if (arbiterToken.current !== null) {
      releaseAudioChannel(arbiterToken.current);
      arbiterToken.current = null;
    }
    setPlayback(false);
    setIsPlaying(false);
    setAudioStatus("");
  }, [setPlayback]);

  useEffect(() => {
    if (question.status === "approved" && segments.length) {
      void fetchAudio(cacheKey(segments[0].id), audioUrl(segments[0].id), { headers: { "X-Role": "student" } }).catch(() => undefined);
    }
    return () => { serial.current += 1; player.current?.pause(); if (url.current) URL.revokeObjectURL(url.current); setPlayback(false); };
  // One approved question is mounted per component; prefetch its first short segment.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [question.id, question.status]);

  const playSegmentSequence = useCallback(async (items: { id: string }[], labelPrefix: string) => {
    if (!items.length) { setAudioStatus("Okunacak bölüm bulunamadı."); return; }
    stop();
    const claimed = claimAudioChannel("content", () => {
      serial.current += 1;
      player.current?.pause();
      player.current = null;
      setPlayback(false);
      setIsPlaying(false);
    }, labelPrefix);
    if (claimed === null) return;
    arbiterToken.current = claimed;
    setPlayback(true);
    const request = serial.current;
    try {
      for (let index = 0; index < items.length; index += 1) {
        const segment = items[index];
        const data = await fetchAudio(cacheKey(segment.id), audioUrl(segment.id), { headers: { "X-Role": "student" } });
        if (request !== serial.current || arbiterToken.current !== claimed) return;
        const upcoming = items[index + 1];
        if (upcoming) void fetchAudio(cacheKey(upcoming.id), audioUrl(upcoming.id), { headers: { "X-Role": "student" } }).catch(() => undefined);
        if (url.current) URL.revokeObjectURL(url.current);
        const nextUrl = URL.createObjectURL(new Blob([data.slice(0)], { type: "audio/wav" }));
        url.current = nextUrl;
        const next = new Audio(nextUrl);
        player.current = next;
        await new Promise<void>((resolve, reject) => {
          next.onended = () => resolve();
          next.onpause = () => resolve();
          next.onerror = () => reject(new Error("audio playback failed"));
          void next.play().then(() => { if (request === serial.current) setIsPlaying(true); }).catch(reject);
        });
        if (request !== serial.current) return;
        setIsPlaying(false);
      }
      if (arbiterToken.current === claimed) {
        releaseAudioChannel(claimed);
        arbiterToken.current = null;
      }
      setPlayback(false);
      setAudioStatus("");
    } catch {
      if (request === serial.current) {
        if (arbiterToken.current === claimed) {
          releaseAudioChannel(claimed);
          arbiterToken.current = null;
        }
        setPlayback(false);
        setIsPlaying(false);
      }
    }
  }, [audioUrl, cacheKey, setPlayback, stop]);

  const play = useCallback(async (unitId: string) => {
    stop();
    const claimed = claimAudioChannel("content", () => {
      serial.current += 1;
      player.current?.pause();
      player.current = null;
      setPlayback(false);
      setIsPlaying(false);
    });
    if (claimed === null) return;
    arbiterToken.current = claimed;
    setPlayback(true);
    const request = serial.current;
    try {
      const data = await fetchAudio(cacheKey(unitId), audioUrl(unitId), { headers: { "X-Role": "student" } });
      if (request !== serial.current || arbiterToken.current !== claimed) return;
      const nextUrl = URL.createObjectURL(new Blob([data.slice(0)], { type: "audio/wav" }));
      url.current = nextUrl;
      const next = new Audio(nextUrl); player.current = next;
      next.onended = () => {
        if (request === serial.current) {
          if (arbiterToken.current === claimed) { releaseAudioChannel(claimed); arbiterToken.current = null; }
          setPlayback(false); setIsPlaying(false); setAudioStatus("");
        }
      };
      next.onerror = () => {
        if (request === serial.current) {
          if (arbiterToken.current === claimed) { releaseAudioChannel(claimed); arbiterToken.current = null; }
          setPlayback(false); setIsPlaying(false);
        }
      };
      await next.play();
      if (request === serial.current) { setIsPlaying(true); }
    } catch {
      if (request === serial.current) {
        if (arbiterToken.current === claimed) { releaseAudioChannel(claimed); arbiterToken.current = null; }
        setPlayback(false);
      }
    }
  }, [audioUrl, cacheKey, setPlayback, stop]);

  const playQuestion = useCallback(async () => {
    await playSegmentSequence(segments, "Soru okunuyor");
  }, [playSegmentSequence, segments]);

  const playChoices = useCallback(async () => {
    choices.current?.focus();
    const choiceSegments = question.choices.map(choice => ({ id: `${question.id}-choice-${choice.label}` }));
    await playSegmentSequence(choiceSegments, "Şıklar okunuyor");
  }, [playSegmentSequence, question.choices, question.id]);

  const openCoach = useCallback((withHint = false, customPrompt?: string, speakReply = false) => {
    setHelpOpen(true);
    if (withHint || customPrompt) {
      window.setTimeout(() => window.dispatchEvent(new CustomEvent(TUTOR_HINT_EVENT, { detail: { questionId: question.id, prompt: customPrompt, speakReply } })), 0);
    }
    window.requestAnimationFrame(() => tutorHeading.current?.focus());
  }, [question.id]);

  const selectChoiceByLabel = useCallback((label: "A" | "B" | "C" | "D" | "E") => {
    const match = question.choices.find(item => item.label === label);
    if (!match) return;
    setAnswer(label);
    playCue("select");
    setAudioStatus(`Şık ${label} seçildi.`);
  }, [question.choices]);

  useEffect(() => {
    const listener = (event: Event) => {
      const id = (event as CustomEvent<{ id?: string }>).detail?.id;
      if (id && units.some(unit => unit.id === id)) { setSelectedUnit(id); void play(id); }
    };
    window.addEventListener(EXPLORE_READ_EVENT, listener);
    return () => window.removeEventListener(EXPLORE_READ_EVENT, listener);
  }, [play, units]);

  useEffect(() => {
    const onShortcut = (event: KeyboardEvent) => {
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      const key = event.key.toLowerCase();
      if (key === "r") { event.preventDefault(); if (isPlaying) stop(); else void playQuestion(); }
      else if (key === "x") { event.preventDefault(); stop(); }
      else if (key === "s") { event.preventDefault(); void playChoices(); }
      else if (key === "k") { event.preventDefault(); if (helpOpen) setHelpOpen(false); else openCoach(false); }
      else if (key === "arrowleft" && onPrevious) { event.preventDefault(); stop(); onPrevious(); }
      else if (key === "arrowright" && onNext) { event.preventDefault(); stop(); onNext(); }
      else if (["1", "2", "3", "4", "5"].includes(key) && question.question_type === "multiple_choice") {
        const label = "ABCDE"[Number(key) - 1] as "A" | "B" | "C" | "D" | "E";
        event.preventDefault();
        selectChoiceByLabel(label);
      }
    };
    window.addEventListener("keydown", onShortcut);
    return () => window.removeEventListener("keydown", onShortcut);
  }, [helpOpen, isPlaying, onNext, onPrevious, openCoach, playChoices, playQuestion, question.question_type, selectChoiceByLabel, stop]);

  useVoiceCaneScreen({
    screenId: `qbank-${question.id}`,
    arrivalMessage: `Soru ${question.number}. Dinlemek için oku, koç için koçu aç diyebilirsin.`,
    whereAmI: () => `Tarih soru bankasında ${question.number}. sorudasın. ${answer ? `Şu an ${answer} şıkkı seçili.` : "Henüz şık seçmedin."}`,
    whatCanIDo: () => "Soruyu oku, şıkları oku, a şıkkını seç, koçu aç, ipucu iste veya sonraki soru diyebilirsin.",
    examples: ["soruyu oku", "şıkları oku", "a şıkkını seç", "koçu aç", "ipucu iste"],
    available: ["read_selected", "show_choices", "stop_audio", "read_choice", "select_choice", "open_coach", "ask_hint", "back", ...(onPrevious ? ["previous_question" as const] : []), ...(onNext ? ["next_question" as const] : [])],
    onCommand: command => {
      if (command.kind === "read_selected") { if (selectedUnit) void play(selectedUnit); else void playQuestion(); }
      else if (command.kind === "show_choices") { void playChoices(); }
      else if (command.kind === "read_choice") void play(`${question.id}-choice-${command.label}`);
      else if (command.kind === "select_choice") selectChoiceByLabel(command.label);
      else if (command.kind === "open_coach") openCoach(true, undefined, true);
      else if (command.kind === "ask_hint") openCoach(true, undefined, true);
      else if (command.kind === "stop_audio") stop();
      else if (command.kind === "next_question") { stop(); onNext?.(); }
      else if (command.kind === "previous_question") { stop(); onPrevious?.(); }
      else if (command.kind === "back") { stop(); onBack?.(); }
    },
    onFreeText: spokenQuestion => openCoach(false, spokenQuestion, true),
  });

  if (question.status !== "approved") return <p role="status">Bu soru henüz kaynak denetiminden geçmedi.</p>;
  return <section className="question-bank-question focused-question" aria-labelledby={`${question.id}-heading`}>
    <h2 id={`${question.id}-heading`} ref={heading} tabIndex={-1}>Soru {question.number}</h2>

    <div className="audio-toggle-row">
      <button type="button" className="primary-action" aria-keyshortcuts="Alt+R" onClick={() => { if (isPlaying) stop(); else void playQuestion(); }}>{isPlaying ? "■ Durdur" : "▶ Soruyu dinle"}</button>
      {question.question_type === "multiple_choice" && <button type="button" className="quiet-button" aria-keyshortcuts="Alt+S" onClick={() => void playChoices()}>☰ Şıkları oku</button>}
      <button type="button" className="quiet-button" aria-keyshortcuts="Alt+K" aria-expanded={helpOpen} onClick={() => { if (helpOpen) setHelpOpen(false); else openCoach(false); }}>{helpOpen ? "Koçu gizle" : "Takıldım, birlikte çözelim"}</button>
    </div>
    {audioStatus && <p role="status" className="focused-audio-status">{audioStatus}</p>}

    <div className="question-content">
      {question.parts.map((part, index) => <p key={part.id} className={part.kind === "prompt" ? "question-prompt" : ""}>
        {question.parts.length > 1 && <span className="sr-only">{part.kind === "prompt" ? "Soru kökü: " : index === 0 ? "Soru metni: " : "Soru bölümü: "}</span>}
        {part.text}
      </p>)}
      {question.visuals.map(visual => <p className="question-visual" key={visual.id}><strong>Görsel betimlemesi:</strong> {visual.description_reviewed ? visual.description : "Doğrulanmış betimleme henüz yok."}</p>)}
    </div>

    {question.question_type === "multiple_choice" ? <fieldset className="focused-choices" ref={choices} tabIndex={-1}>
      <legend>Şık seçin (A–E)</legend>
      {question.choices.map(choice => <label key={choice.label} className="focused-choice">
        <input type="radio" name={`${question.id}-answer`} value={choice.label} checked={answer === choice.label} onChange={() => selectChoiceByLabel(choice.label)} />
        <span className="sr-only">Şık {choice.label}.</span>
        <span className="choice-letter" aria-hidden="true">{choice.label}</span>
        <span>{choice.text}</span>
        {answer === choice.label && <span className="choice-selected" aria-hidden="true">Seçildi</span>}
      </label>)}
    </fieldset>
      : <label className="focused-written-answer">Yanıt taslağın<textarea value={answer} onChange={event => setAnswer(event.target.value)} placeholder="Yanıtını burada düşünebilirsin." /></label>}

    <div hidden={!helpOpen}><QuestionTutor key={question.id} api={api} questionId={question.id} selectedChoice={answer} headingRef={tutorHeading} /></div>

    <nav className="question-footer-nav" aria-label="Sorular arasında ilerle">
      <button type="button" className="quiet-button" onClick={() => { stop(); onPrevious?.(); }} disabled={!onPrevious}>← Önceki soru</button>
      <button type="button" className="primary-action" onClick={() => { stop(); onNext?.(); }} disabled={!onNext}>Sonraki soru →</button>
    </nav>

    <details className="compact-disclosure"><summary>Ayrıntılı okuma ve notlar</summary>
      <ul className="question-detail-units">{units.map(unit => <li key={unit.id}><span>{unit.label}</span><button type="button" className="quiet-button" data-explore-read-id={unit.id} data-explore-summary={`${unit.label} bölümünü dinle`} aria-current={selectedUnit === unit.id ? "true" : undefined} onClick={() => { setSelectedUnit(unit.id); void play(unit.id); }}>Dinle</button></li>)}</ul>
      <label>Gerekçem<textarea value={reason} onChange={event => setReason(event.target.value)} placeholder="Bu şıkkı neden seçtin?" /></label>
    </details>
  </section>;
}
