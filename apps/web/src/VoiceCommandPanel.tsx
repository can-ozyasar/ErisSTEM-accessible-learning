import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { parseNaturalVoiceCommand, type VoiceIntent, type VoiceKind } from "./voice_commands";
import { playCue } from "./sound_cues";

export const VOICE_TRIGGER_EVENT = "eristem:voice-trigger";
export const ACCESSIBILITY_COMMAND_EVENT = "eristem:accessibility-command";
export const SETTINGS_PANEL_EVENT = "eristem:settings-panel";

type RecognitionResultEvent = { results: ArrayLike<ArrayLike<{ transcript: string }>> };
type RecognitionErrorEvent = { error: string };
type RecognitionInstance = {
  lang: string; continuous: boolean; interimResults: boolean; maxAlternatives: number;
  processLocally?: boolean;
  onstart: (() => void) | null; onend: (() => void) | null;
  onresult: ((event: RecognitionResultEvent) => void) | null;
  onerror: ((event: RecognitionErrorEvent) => void) | null;
  start: () => void; abort: () => void;
};
type RecognitionCtor = {
  new (): RecognitionInstance;
  available?: (options: { langs: string[]; processLocally: boolean; quality: "command" }) => Promise<"available" | "downloadable" | "downloading" | "unavailable">;
};

function recognitionConstructor(): RecognitionCtor | null {
  const browser = window as Window & { SpeechRecognition?: RecognitionCtor; webkitSpeechRecognition?: RecognitionCtor };
  return browser.SpeechRecognition ?? browser.webkitSpeechRecognition ?? null;
}

const GLOBAL_ACCESSIBILITY_KINDS: VoiceKind[] = ["text_larger", "text_smaller", "toggle_dark", "toggle_contrast"];

/**
 * Voice-first command bar:
 * - Single tap or Alt+M listens right away (uses on-device recognition when available,
 *   or standard browser SpeechRecognition seamlessly so blind users are never blocked).
 * - Optional onFreeText callback forwards full spoken questions directly to the Coach.
 */
export function VoiceCommandPanel({
  title = "Sesle yönet",
  examples,
  available,
  onCommand,
  onFreeText,
}: {
  title?: string;
  examples: string[];
  available: VoiceKind[];
  onCommand: (command: VoiceIntent) => void;
  onFreeText?: (spokenSentence: string) => void;
}) {
  const [text, setText] = useState("");
  const [status, setStatus] = useState("Mikrofon düğmesine basıp istediğini söyle.");
  const [listening, setListening] = useState(false);
  const recognition = useRef<RecognitionInstance | null>(null);
  const pending = useRef<string | null>(null);
  const live = useRef(true);
  const handler = useRef(onCommand);
  const freeTextHandler = useRef(onFreeText);
  const allowed = useRef(available);
  const listeningRef = useRef(listening);

  useEffect(() => {
    handler.current = onCommand;
    freeTextHandler.current = onFreeText;
    allowed.current = available;
  }, [onCommand, onFreeText, available]);

  useEffect(() => { listeningRef.current = listening; }, [listening]);
  useEffect(() => {
    live.current = true;
    return () => { live.current = false; pending.current = null; recognition.current?.abort(); recognition.current = null; };
  }, []);

  const route = useCallback((transcript: string) => {
    const command = parseNaturalVoiceCommand(transcript);
    if (command?.kind === "help") {
      playCue("success");
      setStatus(`Şunları söyleyebilirsin: ${examples.join(", ")}.`);
      return;
    }
    if (command && GLOBAL_ACCESSIBILITY_KINDS.includes(command.kind)) {
      playCue("success");
      setStatus(`Ayar uygulandı: ${transcript}.`);
      window.dispatchEvent(new CustomEvent(ACCESSIBILITY_COMMAND_EVENT, { detail: { kind: command.kind } }));
      return;
    }
    if (command && allowed.current.includes(command.kind)) {
      playCue("success");
      setStatus(`Anlaşıldı: ${transcript}.`);
      handler.current(command);
      return;
    }
    if (freeTextHandler.current && transcript.trim().split(/\s+/).length >= 3) {
      playCue("success");
      setStatus(`Koça iletiliyor: "${transcript}".`);
      freeTextHandler.current(transcript.trim());
      return;
    }
    playCue("error");
    setStatus(`"${transcript}" eşleşmedi. İşlem yapılmadı; örnek: ${examples[0] ?? "yardım"}.`);
  }, [examples]);

  const startListening = useCallback(async () => {
    if (listeningRef.current) return;
    const Ctor = recognitionConstructor();
    if (!Ctor) {
      playCue("error");
      setStatus("Bu tarayıcı mikrofonla konuşma tanımayı desteklemiyor; komutu yazabilirsin.");
      return;
    }

    const isElectron = /Electron\//i.test(navigator.userAgent) || Boolean((window as Window & { eristemDesktop?: unknown }).eristemDesktop);
    let preferLocal = false;
    if (!isElectron && Ctor.available) {
      try {
        const state = await Ctor.available({ langs: ["tr-TR"], processLocally: true, quality: "command" });
        if (!live.current) return;
        preferLocal = state === "available";
      } catch {
        if (!live.current) return;
      }
    }

    const session = new Ctor();
    session.lang = "tr-TR";
    session.continuous = false;
    session.interimResults = false;
    session.maxAlternatives = 1;
    if (preferLocal && "processLocally" in session) {
      session.processLocally = true;
    }
    pending.current = null;
    session.onstart = () => {
      if (live.current) {
        setListening(true);
        playCue("mic_open");
        setStatus("Dinliyorum. İstediğin komutu söyle.");
      }
    };
    session.onresult = event => { pending.current = event.results[0]?.[0]?.transcript?.trim() ?? null; };
    session.onerror = event => {
      pending.current = null;
      if (!live.current) return;
      playCue("error");
      const error = event.error;
      setStatus(
        error === "not-allowed"
          ? "Mikrofon izni kapalı. Tarayıcıdan izin ver veya komutu yaz."
          : error === "no-speech"
            ? "Ses duyulmadı. Tekrar basıp konuşabilirsin."
            : "Ses algılanamadı. Tekrar deneyebilir veya yazabilirsin.",
      );
    };
    session.onend = () => {
      recognition.current = null;
      if (!live.current) return;
      setListening(false);
      const transcript = pending.current;
      pending.current = null;
      if (transcript) route(transcript);
    };
    recognition.current = session;
    setStatus("Mikrofon açılıyor.");
    try {
      session.start();
    } catch {
      recognition.current = null;
      playCue("error");
      setStatus("Mikrofon başlatılamadı; komutu yazmayı dene.");
    }
  }, [route]);

  useEffect(() => {
    const onTrigger = () => {
      if (listeningRef.current) {
        pending.current = null;
        recognition.current?.abort();
      } else {
        void startListening();
      }
    };
    window.addEventListener(VOICE_TRIGGER_EVENT, onTrigger);
    return () => window.removeEventListener(VOICE_TRIGGER_EVENT, onTrigger);
  }, [startListening]);

  function submit(event: FormEvent) {
    event.preventDefault();
    if (!text.trim()) return;
    route(text.trim());
    setText("");
  }

  const microphoneAvailable = Boolean(recognitionConstructor());
  return <section className="voice-bar" aria-label={title}>
    <div className="voice-bar-main">
      <button type="button"
        className={`voice-mic-btn ${listening ? "is-listening" : ""}`}
        aria-keyshortcuts="Alt+M"
        aria-pressed={listening}
        onClick={() => listening ? (pending.current = null, recognition.current?.abort()) : void startListening()}
        disabled={!microphoneAvailable}>
        <span aria-hidden="true">{listening ? "■" : "🎤"}</span>
        <span>{listening ? "Dinlemeyi durdur" : "Bir komut dinle"}</span>
      </button>
      <p role="status" className="voice-bar-status">{status}</p>
    </div>
    <details className="voice-bar-more">
      <summary>Komut yaz veya örnekleri gör</summary>
      <form className="voice-text-command" onSubmit={submit}>
        <label htmlFor="voice-command-text">Komutu yazarak dene</label>
        <div>
          <input id="voice-command-text" value={text} onChange={event => setText(event.target.value)} maxLength={90} placeholder={examples[0] ?? "Komut yaz"} />
          <button type="submit" disabled={!text.trim()}>Uygula</button>
        </div>
      </form>
      <ul>{examples.map(example => <li key={example}>“{example}”</li>)}</ul>
    </details>
  </section>;
}
