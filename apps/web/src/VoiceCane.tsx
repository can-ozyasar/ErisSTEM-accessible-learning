import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
  type FormEvent,
  type ReactNode,
} from "react";
import { EXPLORE_ANNOUNCE_EVENT, GUIDE_SPEAK_EVENT, GUIDE_SPEAK_FINISHED_EVENT, GUIDE_STOP_EVENT } from "./ExploreSpeech";
import { ACCESSIBILITY_COMMAND_EVENT, VOICE_TRIGGER_EVENT } from "./VoiceCommandPanel";
import { parseNaturalVoiceCommand, type VoiceIntent, type VoiceKind } from "./voice_commands";
import { playCue } from "./sound_cues";

/** Opens the keyboard-operable progress assistant without requiring a microphone. */
export const VOICE_GUIDE_TRIGGER_EVENT = "eristem:voice-guide-trigger";
export const VOICE_ASSISTANT_TOGGLE_EVENT = "eristem:voice-assistant-toggle";
export const VOICE_ASSISTANT_ENABLED_KEY = "eristem:voice-assistant-enabled";

function readAssistantEnabled(): boolean {
  try { return localStorage.getItem(VOICE_ASSISTANT_ENABLED_KEY) !== "off"; } catch { return true; }
}

function saveAssistantEnabled(enabled: boolean) {
  try { localStorage.setItem(VOICE_ASSISTANT_ENABLED_KEY, enabled ? "on" : "off"); } catch { /* storage may be unavailable */ }
}

export type VoiceCaneScreenConfig = {
  screenId: string;
  arrivalMessage: string;
  whereAmI: () => string;
  whatCanIDo: () => string;
  examples: string[];
  available: VoiceKind[];
  onCommand: (command: VoiceIntent) => void;
  onFreeText?: (spokenSentence: string) => void;
  supportsFreeText?: boolean;
  onGlobalNavigate?: (target: "library" | "exam" | "question-bank" | "history" | "writing") => void;
  hasGlobalNavigate?: boolean;
};

type VoiceCaneContextValue = {
  registerScreen: (config: VoiceCaneScreenConfig) => void;
  speakGuide: (text: string) => void;
  stopGuide: () => void;
};

const VoiceCaneContext = createContext<VoiceCaneContextValue>({
  registerScreen: () => undefined,
  speakGuide: () => undefined,
  stopGuide: () => undefined,
});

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

export function guideSpeak(text: string) {
  window.dispatchEvent(new CustomEvent(GUIDE_SPEAK_EVENT, { detail: { text } }));
}

export function guideStop() {
  window.dispatchEvent(new CustomEvent(GUIDE_STOP_EVENT));
}

export function VoiceCaneProvider({
  children,
  onNavigateGlobal,
}: {
  children: ReactNode;
  onNavigateGlobal?: (target: "library" | "exam" | "question-bank" | "history" | "writing") => void;
}) {
  const [config, setConfig] = useState<VoiceCaneScreenConfig | null>(null);
  const [listening, setListening] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [assistantEnabled, setAssistantEnabled] = useState(readAssistantEnabled);
  const [text, setText] = useState("");
  const [status, setStatus] = useState("Sesli rehber hazır.");
  const lastSpokenRef = useRef("ErişSTEM'e hoş geldin. Sesli rehber hazır.");
  const lastScreenIdRef = useRef("");
  const configRef = useRef<VoiceCaneScreenConfig | null>(null);
  const globalNavRef = useRef(onNavigateGlobal);
  const recognition = useRef<RecognitionInstance | null>(null);
  const commandInput = useRef<HTMLInputElement | null>(null);
  const pending = useRef<string | null>(null);
  const live = useRef(true);
  const listeningRef = useRef(listening);
  const assistantEnabledRef = useRef(assistantEnabled);

  useEffect(() => { globalNavRef.current = onNavigateGlobal; }, [onNavigateGlobal]);
  useEffect(() => { listeningRef.current = listening; }, [listening]);
  useEffect(() => { assistantEnabledRef.current = assistantEnabled; }, [assistantEnabled]);
  useEffect(() => {
    live.current = true;
    return () => { live.current = false; pending.current = null; recognition.current?.abort(); recognition.current = null; };
  }, []);

  const speakGuide = useCallback((message: string) => {
    if (!message) return;
    lastSpokenRef.current = message;
    setStatus(message);
    guideSpeak(message);
  }, []);

  const stopGuide = useCallback(() => {
    guideStop();
  }, []);

  const registerScreen = useCallback((next: VoiceCaneScreenConfig) => {
    configRef.current = next;
    setConfig(next);
    if (next.screenId !== lastScreenIdRef.current) {
      lastScreenIdRef.current = next.screenId;
      if (next.arrivalMessage) {
        lastSpokenRef.current = next.arrivalMessage;
        window.dispatchEvent(new CustomEvent(EXPLORE_ANNOUNCE_EVENT, { detail: { text: next.arrivalMessage } }));
      }
    }
  }, []);

  const route = useCallback((transcript: string) => {
    const active = configRef.current;
    const command = parseNaturalVoiceCommand(transcript);

    if (command?.kind === "disable_assistant") {
      saveAssistantEnabled(false);
      setAssistantEnabled(false);
      setDrawerOpen(false);
      pending.current = null;
      recognition.current?.abort();
      playCue("success");
      speakGuide("Sesli ilerleme asistanı kapatıldı. Yeniden açmak için Alt artı Y tuşlarına basabilirsin.");
      return;
    }
    if (command?.kind === "enable_assistant") {
      saveAssistantEnabled(true);
      setAssistantEnabled(true);
      playCue("success");
      speakGuide("Sesli ilerleme asistanı açık.");
      return;
    }

    if (command?.kind === "where_am_i") {
      playCue("success");
      const summary = active?.whereAmI() ?? "ErişSTEM öğrenci uygulamasındasın.";
      speakGuide(summary);
      return;
    }
    if (command?.kind === "repeat_last") {
      playCue("success");
      speakGuide(lastSpokenRef.current);
      return;
    }
    if (command?.kind === "help") {
      playCue("success");
      const helpText = active?.whatCanIDo() ?? "Denemeyi aç, tarih kitabı veya neredeyim diyebilirsin.";
      speakGuide(helpText);
      return;
    }
    if (command && GLOBAL_ACCESSIBILITY_KINDS.includes(command.kind)) {
      playCue("success");
      window.dispatchEvent(new CustomEvent(ACCESSIBILITY_COMMAND_EVENT, { detail: { kind: command.kind } }));
      speakGuide(`Ayar güncellendi: ${transcript}.`);
      return;
    }

    if (command && active?.available.includes(command.kind)) {
      playCue("success");
      setStatus(`Anlaşıldı: ${transcript}.`);
      active.onCommand(command);
      return;
    }

    // Global jump shortcuts from anywhere (even from the very first Entry screen!)
    const nav = active?.hasGlobalNavigate ? active.onGlobalNavigate : globalNavRef.current;
    if (command && nav) {
      if (command.kind === "open_exam") { playCue("success"); nav("exam"); return; }
      if (command.kind === "open_bank") { playCue("success"); nav("question-bank"); return; }
      if (command.kind === "open_history") { playCue("success"); nav("history"); return; }
      if (command.kind === "open_writing") { playCue("success"); nav("writing"); return; }
      if (command.kind === "back" || command.kind === "enter_student") { playCue("success"); nav("library"); return; }
    }

    // Free-form spoken question directly to the Coach when available
    if (active?.supportsFreeText && active.onFreeText && transcript.trim().split(/\s+/).length >= 3) {
      playCue("success");
      speakGuide("Sorunuzu tarih koçuna iletiyorum.");
      active.onFreeText(transcript.trim());
      return;
    }

    playCue("error");
    const fallbackHint = active?.examples[0] ?? "neredeyim";
    speakGuide(`Bunu eşleştiremedim. Örneğin "${fallbackHint}" veya "neredeyim" diyebilirsin.`);
  }, [speakGuide]);

  const startListening = useCallback(async () => {
    if (listeningRef.current || !assistantEnabledRef.current) return;
    // Always stop app TTS before opening mic so mic doesn't capture app speech.
    guideStop();
    const Ctor = recognitionConstructor();
    if (!Ctor) {
      playCue("error");
      setStatus("Bu tarayıcı mikrofonu desteklemiyor; yandaki yazma düğmesini kullan.");
      setDrawerOpen(true);
      return;
    }

    let preferLocal = false;
    if (Ctor.available) {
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
    if (preferLocal && "processLocally" in session) session.processLocally = true;
    pending.current = null;
    session.onstart = () => {
      if (live.current) {
        setListening(true);
        playCue("mic_open");
        setStatus("Dinliyorum. Ne yapmak istediğini söyle.");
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
          ? "Mikrofon izni kapalı. Tarayıcı iznini aç veya yazarak dene."
          : "Ses algılanamadı. Tekrar dokunup söyleyebilirsin.",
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
    try { session.start(); } catch {
      recognition.current = null;
      playCue("error");
      setStatus("Mikrofon başlatılamadı; yazarak deneyebilirsin.");
    }
  }, [route]);

  const openProgressAssistant = useCallback(() => {
    // Alt+Y is also the recovery path after the learner has explicitly disabled it.
    if (!assistantEnabledRef.current) {
      saveAssistantEnabled(true);
      setAssistantEnabled(true);
    }
    setDrawerOpen(true);
    const active = configRef.current;
    const location = active?.whereAmI() ?? "ErişSTEM öğrenci uygulamasındasın.";
    const actions = active?.whatCanIDo() ?? "Neredeyim veya yardım diyebilirsin.";
    const text = `${location} Bu sayfada şunları yapabilirsin: ${actions} Konuşman bittiğinde seni dinleyeceğim.`;
    lastSpokenRef.current = text;
    setStatus(text);
    // The paired completion event starts recognition only after Piper finishes.
    // This prevents the browser from treating the app's own narration as a command.
    window.dispatchEvent(new CustomEvent(GUIDE_SPEAK_EVENT, { detail: { text, listenAfter: true } }));
  }, [speakGuide]);

  useEffect(() => {
    const listenAfterGuide = () => { if (assistantEnabledRef.current) void startListening(); };
    window.addEventListener(GUIDE_SPEAK_FINISHED_EVENT, listenAfterGuide);
    return () => window.removeEventListener(GUIDE_SPEAK_FINISHED_EVENT, listenAfterGuide);
  }, [startListening]);

  useEffect(() => {
    const toggle = (event: Event) => {
      const enabled = (event as CustomEvent<{ enabled?: boolean }>).detail?.enabled;
      if (typeof enabled !== "boolean") return;
      saveAssistantEnabled(enabled);
      setAssistantEnabled(enabled);
      if (!enabled) {
        setDrawerOpen(false);
        pending.current = null;
        recognition.current?.abort();
        guideStop();
        setStatus("Sesli ilerleme asistanı kapatıldı.");
      }
    };
    window.addEventListener(VOICE_ASSISTANT_TOGGLE_EVENT, toggle);
    return () => window.removeEventListener(VOICE_ASSISTANT_TOGGLE_EVENT, toggle);
  }, []);

  // Alt+Y opens a spoken, keyboard-operable menu. Alt+M then starts listening.
  useEffect(() => {
    const onTrigger = () => {
      if (listeningRef.current) {
        pending.current = null;
        recognition.current?.abort();
      } else {
        void startListening();
      }
    };
    const onGlobalKey = (event: KeyboardEvent) => {
      if (event.altKey && !event.ctrlKey && !event.metaKey && event.key.toLowerCase() === "m") {
        event.preventDefault();
        onTrigger();
      }
      if (event.altKey && !event.ctrlKey && !event.metaKey && event.key.toLowerCase() === "y") {
        event.preventDefault();
        openProgressAssistant();
      }
    };
    window.addEventListener(VOICE_TRIGGER_EVENT, onTrigger);
    window.addEventListener(VOICE_GUIDE_TRIGGER_EVENT, openProgressAssistant);
    window.addEventListener("keydown", onGlobalKey);
    return () => {
      window.removeEventListener(VOICE_TRIGGER_EVENT, onTrigger);
      window.removeEventListener(VOICE_GUIDE_TRIGGER_EVENT, openProgressAssistant);
      window.removeEventListener("keydown", onGlobalKey);
    };
  }, [openProgressAssistant, startListening]);

  function submit(event: FormEvent) {
    event.preventDefault();
    if (!text.trim()) return;
    route(text.trim());
    setText("");
  }

  const micAvailable = Boolean(recognitionConstructor());

  return (
    <VoiceCaneContext.Provider value={{ registerScreen, speakGuide, stopGuide }}>
      {children}
      <aside className="voice-cane-dock" aria-label="Sesli rehber">
        {drawerOpen && (
          <div className="voice-cane-popover">
            <div className="voice-cane-popover-top">
              <strong id="voice-cane-title">İlerleme Asistanı</strong>
              <button
                type="button"
                className="quiet-button"
                onClick={() => speakGuide(configRef.current?.whereAmI() ?? "ErişSTEM uygulamasındasın.")}
              >
                Neredeyim?
              </button>
            </div>
            <p role="status" className="voice-cane-status">{status}</p>
            <form className="voice-text-command" onSubmit={submit}>
              <label htmlFor="voice-cane-input">İşlemi yazarak da iletebilirsin</label>
              <div>
                <input
                  id="voice-cane-input"
                  ref={commandInput}
                  value={text}
                  onChange={event => setText(event.target.value)}
                  maxLength={90}
                  placeholder={config?.examples[0] ?? "neredeyim"}
                />
                <button type="submit" disabled={!text.trim()}>Uygula</button>
              </div>
            </form>
            {config?.examples.length ? (
              <div className="voice-cane-actions" aria-labelledby="voice-cane-title">
                <p className="source-note">Bu sayfadaki işlemler</p>
                <div className="voice-cane-action-list">
                  {config.examples.slice(0, 5).map(example => (
                    <button key={example} type="button" className="quiet-button" onClick={() => route(example)}>{example}</button>
                  ))}
                  <button type="button" className="quiet-button" onClick={() => route("neredeyim")}>neredeyim</button>
                </div>
              </div>
            ) : null}
          </div>
        )}
        <div className="voice-cane-pill">
          <button
            type="button"
            className={`voice-cane-mic ${listening ? "is-listening" : ""}`}
            aria-keyshortcuts="Alt+M"
            aria-pressed={listening}
            aria-label={listening ? "Dinlemeyi durdur" : "Sesli rehberle konuş"}
            disabled={!micAvailable || !assistantEnabled}
            onClick={() => listening ? (pending.current = null, recognition.current?.abort()) : void startListening()}
          >
            <span aria-hidden="true">{listening ? "■" : "🎤"}</span>
            <span>{listening ? "Dinliyorum" : "Konuşarak yönet"}</span>
          </button>
          <button
            type="button"
            className="voice-cane-guide-btn"
            aria-keyshortcuts="Alt+Y"
            aria-label={assistantEnabled ? "İlerleme asistanını aç; Alt artı Y" : "Sesli ilerleme asistanını yeniden aç; Alt artı Y"}
            onClick={openProgressAssistant}
          >
            <span aria-hidden="true">☰</span>
            <span>{assistantEnabled ? "İlerleme" : "Asistanı aç"}</span>
          </button>
          <button
            type="button"
            className="voice-cane-drawer-btn"
            aria-expanded={drawerOpen}
            aria-label="Komut yaz ve neredeyim seçeneklerini aç"
            onClick={() => setDrawerOpen(open => !open)}
          >
            <span aria-hidden="true">{drawerOpen ? "✕" : "⌨"}</span>
          </button>
        </div>
        <span className="sr-only" role="status">{status}</span>
      </aside>
    </VoiceCaneContext.Provider>
  );
}

/** Register the current view with the global Voice Cane guide. */
export function useVoiceCaneScreen(config: VoiceCaneScreenConfig) {
  const { registerScreen, speakGuide, stopGuide } = useContext(VoiceCaneContext);
  const latestRef = useRef(config);
  useEffect(() => {
    latestRef.current = config;
  });
  useEffect(() => {
    registerScreen({
      ...latestRef.current,
      whereAmI: () => latestRef.current.whereAmI(),
      whatCanIDo: () => latestRef.current.whatCanIDo(),
      onCommand: command => latestRef.current.onCommand(command),
      supportsFreeText: Boolean(latestRef.current.onFreeText),
      onFreeText: text => latestRef.current.onFreeText?.(text),
      hasGlobalNavigate: Boolean(latestRef.current.onGlobalNavigate),
      onGlobalNavigate: target => latestRef.current.onGlobalNavigate?.(target),
    });
  }, [config.screenId, registerScreen]);
  return { speakGuide, stopGuide };
}
