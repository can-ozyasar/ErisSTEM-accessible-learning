import { useCallback, useEffect, useRef, useState } from "react";
import { claimAudioChannel, releaseAudioChannel } from "./audio_arbiter";
import { useLearningSpeech } from "./useLearningSpeech";
import { playCue } from "./sound_cues";

export const TUTOR_HINT_EVENT = "eristem:tutor-hint";
// A generative candidate is not a student-facing default.  It is enabled only
// for an explicit pilot after its separate source/safety acceptance is complete.
const REMOTE_TUTOR_PILOT_ENABLED = import.meta.env.VITE_TUTOR_REMOTE_COACH_ENABLED === "true";

type Source = { id: string; page: number; section: string; excerpt: string };
type EvidenceCard = { role: "primary" | "context" | "relation" | "contrast"; source_id: string; text: string };
type Reply = {
  session_id: string;
  stage: string;
  error_type: string;
  student_prompt: string;
  short_spoken_text: string;
  source_ids: string[];
  abstain_reason: string | null;
  can_reveal_explanation: boolean;
  provider?: "local_llm" | "deterministic" | "deepseek" | string;
  external_requested?: boolean;
  external_fallback_reason?: string | null;
  sources: Source[];
  evidence_cards?: EvidenceCard[];
};
type Entry = { message: string; response: Reply; selectedChoice: string | null; remoteJobId: string | null };

function providerLabel(provider?: string): string {
  if (provider === "deepseek") return "DeepSeek API (Manuel)";
  if (provider === "local_llm") return "Yerel 14B Model";
  return "Yerel Güvenli Şablon";
}
type Recognition = {
  lang: string; continuous: boolean; interimResults: boolean; processLocally?: boolean;
  onresult: ((event: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onend: (() => void) | null; onerror: (() => void) | null; start: () => void; abort: () => void;
};
type RecognitionCtor = {
  new (): Recognition;
  available?: (settings: { langs: string[]; processLocally: boolean; quality: "command" }) => Promise<string>;
};

export function QuestionTutor({
  api, questionId, selectedChoice, headingRef,
}: {
  api: string;
  questionId: string;
  selectedChoice: string;
  headingRef?: React.RefObject<HTMLHeadingElement | null>;
}) {
  const [message, setMessage] = useState("");
  const [entries, setEntries] = useState<Entry[]>([]);
  const [pending, setPending] = useState(false);
  const [notice, setNotice] = useState("");
  const [listening, setListening] = useState(false);
  const [autoSpeak, setAutoSpeak] = useState(false);
  const [useDeepSeekApi, setUseDeepSeekApi] = useState(false);
  const [externalCoachConfigured, setExternalCoachConfigured] = useState(false);
  const [localLlmAccepted, setLocalLlmAccepted] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const recognition = useRef<Recognition | null>(null);
  const audio = useRef<HTMLAudioElement | null>(null);
  const audioUrl = useRef<string | null>(null);
  const inputRef = useRef<HTMLTextAreaElement | null>(null);
  const { speak: speakLocally, stop: stopLocalSpeech, status: localSpeechStatus } = useLearningSpeech(1);

  useEffect(() => () => {
    recognition.current?.abort();
    audio.current?.pause();
    if (audioUrl.current) URL.revokeObjectURL(audioUrl.current);
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void fetch(`${api}/v1/student/questions/tutor-capabilities`, {
      headers: { "X-Role": "student" },
      signal: controller.signal,
    }).then(async response => {
      if (!response.ok) return;
      const data = await response.json() as { external_coach_configured?: boolean; local_llm_accepted?: boolean };
      if (!controller.signal.aborted) {
        setExternalCoachConfigured(data.external_coach_configured === true);
        setLocalLlmAccepted(data.local_llm_accepted === true);
      }
    }).catch(() => { /* Capabilities remain default false when offline. */ });
    return () => controller.abort();
  }, [api]);

  const waitFor = async <T,>(url: string, complete: (value: T) => boolean): Promise<T> => {
    for (let attempt = 0; attempt < 20; attempt += 1) {
      const response = await fetch(url, { headers: { "X-Role": "student" } });
      if (!response.ok) throw new Error("Koç servisi yanıt veremedi.");
      const value = await response.json() as T;
      if (complete(value)) return value;
      await new Promise(resolve => window.setTimeout(resolve, 2_000));
    }
    throw new Error("Koç servisi henüz hazır değil.");
  };

  const dictate = async () => {
    if (listening) { recognition.current?.abort(); return; }
    const browser = window as Window & { SpeechRecognition?: RecognitionCtor; webkitSpeechRecognition?: RecognitionCtor };
    const Ctor = browser.SpeechRecognition ?? browser.webkitSpeechRecognition;
    if (!Ctor) { playCue("error"); setNotice("Bu tarayıcı konuşma tanımayı desteklemiyor. Metni yazabilirsin."); return; }

    const isElectron = /Electron\//i.test(navigator.userAgent) || Boolean((window as Window & { eristemDesktop?: unknown }).eristemDesktop);
    let preferLocal = false;
    if (!isElectron && Ctor.available) {
      try {
        const state = await Ctor.available({ langs: ["tr-TR"], processLocally: true, quality: "command" });
        preferLocal = state === "available";
      } catch { /* fallback to browser recognition */ }
    }

    try {
      const session = new Ctor();
      session.lang = "tr-TR"; session.continuous = false; session.interimResults = false;
      if (preferLocal && "processLocally" in session) session.processLocally = true;
      session.onresult = event => {
        const heard = event.results[0]?.[0]?.transcript?.trim();
        if (heard) {
          playCue("success");
          setMessage(heard.slice(0, 500));
          setNotice("Söylediğin metin yazıldı. Göndermek için Gönder düğmesine bas.");
          inputRef.current?.focus();
        }
      };
      session.onerror = () => { playCue("error"); setNotice("Ses algılanamadı. Tekrar deneyebilir veya yazabilirsin."); };
      session.onend = () => { setListening(false); recognition.current = null; };
      recognition.current = session;
      session.start();
      setListening(true);
      playCue("mic_open");
      setNotice("Dinliyorum. Sorunu veya düşünceni söyle.");
    } catch { setListening(false); playCue("error"); setNotice("Mikrofon başlatılamadı."); }
  };

  const stopCoachAudio = useCallback(() => {
    audio.current?.pause();
    audio.current = null;
    if (audioUrl.current) URL.revokeObjectURL(audioUrl.current);
    audioUrl.current = null;
    stopLocalSpeech();
    setNotice("Ses durduruldu.");
  }, [stopLocalSpeech]);

  const playReplyAudio = useCallback(async (entry: Entry) => {
    stopLocalSpeech();
    audio.current?.pause();
    if (audioUrl.current) URL.revokeObjectURL(audioUrl.current);
    if (!entry.remoteJobId) {
      speakLocally(entry.response.short_spoken_text);
      return;
    }
    setNotice("Ses hazırlanıyor.");
    try {
      const startedResponse = await fetch(`${api}/v1/question-bank/student/questions/${questionId}/tutor/kaggle/${entry.remoteJobId}/audio`, { method: "POST", headers: { "X-Role": "student" } });
      if (!startedResponse.ok) throw Error("Ses başlatılamadı.");
      const started = await startedResponse.json() as { job_id: string };
      for (let attempt = 0; attempt < 90; attempt += 1) {
        const response = await fetch(`${api}/v1/question-bank/student/questions/${questionId}/tutor/kaggle/audio/${started.job_id}`, { headers: { "X-Role": "student" } });
        if (response.headers.get("content-type")?.includes("audio/wav")) {
          const url = URL.createObjectURL(await response.blob()); audioUrl.current = url;
          const player = new Audio(url); audio.current = player;
          const tok = claimAudioChannel("content", () => { player.pause(); }, entry.response.short_spoken_text);
          player.onended = () => { if (tok !== null) releaseAudioChannel(tok); };
          await player.play(); return;
        }
        if (!response.ok) throw Error("Ses alınamadı.");
        await new Promise(resolve => window.setTimeout(resolve, 2_000));
      }
      throw Error("Ses zamanında gelmedi.");
    } catch {
      speakLocally(entry.response.short_spoken_text);
    }
  }, [api, questionId, speakLocally, stopLocalSpeech]);

  const ask = useCallback(async (value: string, submitAnswer = false, speakReply = false) => {
    if (pending || entries.length >= 12) return;
    setPending(true); setNotice(useDeepSeekApi ? "DeepSeek API ile yanıt hazırlanıyor." : "Tarih koçu yanıt hazırlıyor.");
    const turn = {
      message: value,
      session_id: sessionId,
      selected_choice: selectedChoice || null,
      submit_answer: submitAnswer,
      use_deepseek_api: useDeepSeekApi && !submitAnswer,
    };
    const storeReply = (result: Reply, remoteJobId: string | null) => {
      setSessionId(result.session_id);
      const nextEntry: Entry = { message: value, response: result, selectedChoice: turn.selected_choice, remoteJobId };
      setEntries(previous => [...previous, nextEntry]);
      setMessage("");
      setNotice("");
      playCue("reply");
      if (autoSpeak || speakReply) void playReplyAudio(nextEntry);
    };
    const askLocally = async () => {
      const response = await fetch(`${api}/v1/question-bank/student/questions/${questionId}/tutor`, {
        method: "POST", headers: { "X-Role": "student", "Content-Type": "application/json" }, body: JSON.stringify(turn),
      });
      if (!response.ok) throw Error("Koçluk şu anda kullanılamıyor.");
      return await response.json() as Reply;
    };
    if (!REMOTE_TUTOR_PILOT_ENABLED) {
      try {
        storeReply(await askLocally(), null);
      } catch (error) {
        playCue("error");
        setNotice(error instanceof Error ? error.message : "Yanıt alınamadı.");
      } finally { setPending(false); }
      return;
    }
    try {
      const response = await fetch(`${api}/v1/question-bank/student/questions/${questionId}/tutor/kaggle`, {
        method: "POST", headers: { "X-Role": "student", "Content-Type": "application/json" }, body: JSON.stringify(turn),
      });
      if (!response.ok) throw Error("Uzak koç kullanılamıyor.");
      const started = await response.json() as { job_id?: string };
      if (!started?.job_id) throw Error("Uzak koç kullanılamıyor.");
      const completed = await waitFor<{ status: string; reply?: Reply }>(`${api}/v1/question-bank/student/questions/${questionId}/tutor/kaggle/${started.job_id}`, valueItem => valueItem.status === "succeeded");
      if (!completed.reply) throw Error("Koç yanıtı alınamadı.");
      storeReply(completed.reply, started.job_id);
    } catch {
      try {
        storeReply(await askLocally(), null);
      } catch (error) {
        playCue("error");
        setNotice(error instanceof Error ? error.message : "Yanıt alınamadı.");
      }
    } finally { setPending(false); }
  }, [api, autoSpeak, entries.length, pending, playReplyAudio, questionId, selectedChoice, sessionId, useDeepSeekApi]);

  const askRef = useRef(ask);
  const canAutoHintRef = useRef(false);
  useEffect(() => {
    askRef.current = ask;
    canAutoHintRef.current = entries.length === 0 && !pending;
  }, [ask, entries.length, pending]);

  useEffect(() => {
    const onHint = (event: Event) => {
      const detail = (event as CustomEvent<{ questionId?: string; prompt?: string; speakReply?: boolean }>).detail;
      if (detail?.questionId === questionId) {
        const speakAfter = Boolean(detail.speakReply);
        if (detail.prompt) {
          void askRef.current(detail.prompt, false, speakAfter);
        } else if (canAutoHintRef.current) {
          void askRef.current("Bu soruyu beraber nasıl çözebiliriz?", false, speakAfter);
        }
      }
    };
    window.addEventListener(TUTOR_HINT_EVENT, onHint);
    return () => window.removeEventListener(TUTOR_HINT_EVENT, onHint);
  }, [questionId]);

  const clearSession = async () => {
    if (pending) return;
    recognition.current?.abort();
    stopCoachAudio();
    if (sessionId) {
      setPending(true); setNotice("Konuşma siliniyor.");
      try {
        const response = await fetch(`${api}/v1/question-bank/student/questions/${questionId}/tutor/${encodeURIComponent(sessionId)}`, {
          method: "DELETE", headers: { "X-Role": "student" },
        });
        if (!response.ok) throw Error("Konuşma silinemedi.");
      } catch (error) {
        playCue("error");
        setNotice(error instanceof Error ? error.message : "Konuşma silinemedi.");
        setPending(false);
        return;
      }
    }
    setEntries([]); setSessionId(null); setMessage(""); setNotice("Konuşma silindi."); setPending(false);
  };

  return <section className="coach-studio" aria-labelledby="tutor-title">
    <div className="coach-studio-header">
      <h3 id="tutor-title" ref={headingRef} tabIndex={-1}>Tarih koçu</h3>
      <div className="coach-mode-bar">
        <button
          type="button"
          className={useDeepSeekApi ? "primary-action" : "quiet-button"}
          aria-pressed={useDeepSeekApi}
          disabled={!externalCoachConfigured}
          onClick={() => setUseDeepSeekApi(current => !current)}
        >
          {useDeepSeekApi
            ? "DeepSeek API: AÇIK (Manuel)"
            : externalCoachConfigured
              ? "DeepSeek API: Kapalı (Yalnız Yerel)"
              : "DeepSeek API: Ayarlı Değil"}
        </button>
        <label className="coach-auto-speak">
          <input type="checkbox" checked={autoSpeak} onChange={event => setAutoSpeak(event.target.checked)} />
          <span>Yanıtları otomatik oku</span>
        </label>
      </div>
    </div>
    <p className="source-note">
      {useDeepSeekApi
        ? "Etkin kaynak: DeepSeek API (butonla elle açıldı; yerel modelden bağımsızdır)."
        : localLlmAccepted
          ? "Etkin kaynak: Yerel 14B Model (DeepSeek API kapalı; siz açmadan devreye girmez)."
          : "Etkin kaynak: Yerel Güvenli Şablon (14B LLM şu an kapalı; DeepSeek API siz açmadan devreye girmez)."}
    </p>

    {entries.length < 12 && <div className="quick-chips" role="group" aria-label="Hızlı sorular">
      {entries.length === 0 && <button type="button" disabled={pending} onClick={() => void ask("Bu soruyu beraber nasıl çözebiliriz?")}>İlk ipucunu iste</button>}
      <button type="button" disabled={pending} onClick={() => void ask("Bu soruda tam olarak ne soruluyor? Kısaca sadeleştirir misin?")}>Soruyu sadeleştir</button>
      {selectedChoice && <button type="button" disabled={pending} onClick={() => void ask(`${selectedChoice} şıkkını düşünüyorum; bu şıkkı değerlendirir misin?`)}>{selectedChoice} şıkkını değerlendir</button>}
    </div>}

    <ol className="tutor-dialogue" aria-live="polite">{entries.map((entry, index) => <li key={index}>
      <p><strong>Sen:</strong> {entry.message}</p>
      <p>
        <strong>Tarih koçu:</strong>{" "}
        <span className="tutor-provider-badge" data-provider={entry.response.provider ?? "deterministic"}>
          {providerLabel(entry.response.provider)}
        </span>{" "}
        {entry.response.student_prompt}
      </p>
      {entry.response.external_requested && entry.response.provider !== "deepseek" && (
        <p className="source-note">Uyarı: DeepSeek API yanıt vermediği veya güvenlik kontrolünü geçemediği için yerel güvenli şablon gösterildi.</p>
      )}
      {(entry.response.evidence_cards?.length || entry.response.sources.length) ? <details className="compact-disclosure"><summary>Kaynak kanıtı</summary>
        {entry.response.evidence_cards && entry.response.evidence_cards.length > 0 && <ul>{entry.response.evidence_cards.map(card => <li key={`${card.role}-${card.source_id}`}>{card.text}</li>)}</ul>}
        {entry.response.sources.length > 0 && <ul>{entry.response.sources.map(source => <li key={`${source.page}-${source.excerpt}`}><strong>{source.section}, s. {source.page}:</strong> {source.excerpt}</li>)}</ul>}
      </details> : null}
      <div className="tutor-turn-actions">
        <button type="button" className="quiet-button" onClick={() => void playReplyAudio(entry)}>Yanıtı dinle</button>
        <button type="button" className="quiet-button" onClick={stopCoachAudio}>Durdur</button>
      </div>
    </li>)}</ol>

    {entries.length < 12 && <form className="coach-form" onSubmit={event => { event.preventDefault(); if (message.trim()) void ask(message.trim()); }}>
      <label htmlFor={`tutor-input-${questionId}`}><strong>Koça sor</strong>
        <textarea id={`tutor-input-${questionId}`} ref={inputRef} value={message} maxLength={500} onChange={event => setMessage(event.target.value)} placeholder="Sorunu yaz veya konuşarak söyle" />
      </label>
      <div className="coach-form-actions">
        <button type="button" className={`quiet-button ${listening ? "is-listening" : ""}`} onClick={() => void dictate()}>
          <span aria-hidden="true">{listening ? "■" : "🎤"}</span> {listening ? "Durdur" : "Konuşarak yaz"}
        </button>
        <button type="submit" disabled={pending || !message.trim()}>Gönder</button>
        {entries.length >= 3 && selectedChoice && <button type="button" disabled={pending} onClick={() => void ask(message.trim() || "Yanıtımı kontrol edelim.", true)}>Yanıtımı kontrol et</button>}
        {entries.length > 0 && <button type="button" className="danger-button" disabled={pending} onClick={() => void clearSession()}>Konuşmayı sil</button>}
      </div>
    </form>}

    {(notice || localSpeechStatus || entries.length >= 12) && <p role="status" className="status-banner">{notice || localSpeechStatus || "Bu sorudaki konuşma sınırına ulaştın."}</p>}
  </section>;
}
