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
import {
  EXPLORE_ANNOUNCE_EVENT,
  EXPLORE_TOGGLE_EVENT,
  GUIDE_SPEAK_EVENT,
  GUIDE_SPEAK_FINISHED_EVENT,
  GUIDE_STOP_EVENT,
  MIC_LISTENING_EVENT,
  TTS_PLAYBACK_EVENT,
} from "./ExploreSpeech";
import { readSpeechPreferences, saveSpeechPreferences } from "./speech_preferences";
import { ACCESSIBILITY_COMMAND_EVENT, SETTINGS_PANEL_EVENT, VOICE_TRIGGER_EVENT } from "./VoiceCommandPanel";
import { clarifyText, feedbackFor, kindsForLlm, resolveLocal, validateLlmIntent } from "./intent_engine";
import { parseNaturalVoiceCommand, stripWakeWordsFromTranscript, type VoiceIntent, type VoiceKind } from "./voice_commands";
import { playCue } from "./sound_cues";

/** Opens the keyboard-operable progress assistant without requiring a microphone. */
export const VOICE_GUIDE_TRIGGER_EVENT = "eristem:voice-guide-trigger";
export const VOICE_ASSISTANT_TOGGLE_EVENT = "eristem:voice-assistant-toggle";
export const VOICE_ASSISTANT_ENABLED_KEY = "eristem:voice-assistant-enabled";
export const VOICE_WAKE_TOGGLE_EVENT = "eristem:voice-wake-toggle";
export const VOICE_WAKE_ENABLED_KEY = "eristem:wake-word-enabled";

function readAssistantEnabled(): boolean {
  try { return localStorage.getItem(VOICE_ASSISTANT_ENABLED_KEY) !== "off"; } catch { return true; }
}

function saveAssistantEnabled(enabled: boolean) {
  try { localStorage.setItem(VOICE_ASSISTANT_ENABLED_KEY, enabled ? "on" : "off"); } catch { /* storage may be unavailable */ }
}

export function readWakeEnabled(desktop = false): boolean {
  try {
    const saved = localStorage.getItem(VOICE_WAKE_ENABLED_KEY);
    if (saved === "on") return true;
    if (saved === "off") return false;
    return desktop;
  } catch {
    return desktop;
  }
}

function saveWakeEnabled(enabled: boolean) {
  try { localStorage.setItem(VOICE_WAKE_ENABLED_KEY, enabled ? "on" : "off"); } catch { /* storage may be unavailable */ }
}

type DesktopSpeechEvent =
  | { type: "ready" }
  | { type: "state"; wakeEnabled?: boolean; stage?: "idle" | "listening_wake" | "listening_command" }
  | { type: "wake"; phrase?: string }
  | { type: "partial"; text?: string }
  | { type: "command"; text?: string }
  | { type: "command_timeout" }
  | { type: "energy"; level?: number; speech?: boolean }
  | { type: "error"; message?: string };

type DesktopSpeechBridge = {
  status: () => Promise<{ available: boolean; wakeEnabled: boolean; stage: "idle" | "listening_wake" | "listening_command"; ready: boolean }>;
  startWake: () => Promise<{ ok: boolean; error?: string }>;
  stopWake: () => Promise<{ ok: boolean }>;
  listenOnce: () => Promise<{ ok: boolean; error?: string }>;
  setMuted: (muted: boolean) => Promise<{ ok: boolean }>;
  resolveIntent?: (payload: {
    transcript: string;
    screen_id: string;
    screen_summary: string;
    available_kinds: string[];
  }) => Promise<{ matched?: boolean; intent?: VoiceIntent | null; spoken_reply?: string | null; provider?: string }>;
  onEvent: (callback: (payload: DesktopSpeechEvent) => void) => () => void;
};

function desktopSpeechBridge(): DesktopSpeechBridge | null {
  const win = window as Window & { eristemDesktop?: { speech?: DesktopSpeechBridge } };
  return win.eristemDesktop?.speech ?? null;
}

export type VoiceCaneScreenConfig = {
  screenId: string;
  arrivalMessage: string;
  whereAmI: () => string;
  whatCanIDo: () => string;
  examples: string[];
  available: VoiceKind[];
  onCommand: (command: VoiceIntent) => void;
  onFreeText?: (spokenSentence: string) => void | boolean;
  supportsFreeText?: boolean;
  onGlobalNavigate?: (target: "library" | "exam" | "question-bank" | "history" | "writing" | "progress") => void;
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

type RecognitionResultEvent = {
  resultIndex?: number;
  results: ArrayLike<{ isFinal?: boolean; [index: number]: { transcript: string } }>;
};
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

export function guideSpeak(text: string, listenAfter = false) {
  window.dispatchEvent(new CustomEvent(GUIDE_SPEAK_EVENT, { detail: { text, listenAfter } }));
}

export function guideStop() {
  window.dispatchEvent(new CustomEvent(GUIDE_STOP_EVENT));
}

export function VoiceCaneProvider({
  children,
  onNavigateGlobal,
}: {
  children: ReactNode;
  onNavigateGlobal?: (target: "library" | "exam" | "question-bank" | "history" | "writing" | "progress") => void;
}) {
  const [config, setConfig] = useState<VoiceCaneScreenConfig | null>(null);
  const [listening, setListening] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [assistantEnabled, setAssistantEnabled] = useState(readAssistantEnabled);
  const [desktopAvailable, setDesktopAvailable] = useState(() => Boolean(desktopSpeechBridge()));
  const [wakeEnabled, setWakeEnabled] = useState(() => readWakeEnabled(Boolean(desktopSpeechBridge())));
  const [wakeStage, setWakeStage] = useState<"idle" | "listening_wake" | "listening_command">("idle");
  const [speechActivity, setSpeechActivity] = useState(false);
  const [text, setText] = useState("");
  const [status, setStatus] = useState("Sesli rehber hazır.");
  const lastSpokenRef = useRef("ErişSTEM'e hoş geldin. Sesli rehber hazır.");
  const lastScreenIdRef = useRef("");
  const arrivalTimerRef = useRef<number | null>(null);
  const configRef = useRef<VoiceCaneScreenConfig | null>(null);
  const globalNavRef = useRef(onNavigateGlobal);
  const recognition = useRef<RecognitionInstance | null>(null);
  const browserWakeRecognition = useRef<RecognitionInstance | null>(null);
  const browserWakeRestartTimer = useRef<number | null>(null);
  const browserCommandUntilRef = useRef(0);
  const ttsActiveRef = useRef(false);
  const commandInput = useRef<HTMLInputElement | null>(null);
  const pending = useRef<string | null>(null);
  const live = useRef(true);
  const listeningRef = useRef(listening);
  const autoFollowupRef = useRef(false);
  const assistantEnabledRef = useRef(assistantEnabled);
  const wakeEnabledRef = useRef(wakeEnabled);

  const setListeningSync = useCallback((next: boolean) => {
    listeningRef.current = next;
    setListening(next);
    window.dispatchEvent(new CustomEvent(MIC_LISTENING_EVENT, { detail: { active: next } }));
  }, []);

  useEffect(() => { globalNavRef.current = onNavigateGlobal; }, [onNavigateGlobal]);
  useEffect(() => {
    listeningRef.current = listening;
    window.dispatchEvent(new CustomEvent(MIC_LISTENING_EVENT, { detail: { active: listening } }));
  }, [listening]);
  useEffect(() => { assistantEnabledRef.current = assistantEnabled; }, [assistantEnabled]);
  useEffect(() => { wakeEnabledRef.current = wakeEnabled; }, [wakeEnabled]);
  useEffect(() => {
    live.current = true;
    const onGuideSpeak = (event: Event) => {
      const spoken = (event as CustomEvent<{ text?: string }>).detail?.text?.trim();
      if (spoken) lastSpokenRef.current = spoken;
    };
    window.addEventListener(GUIDE_SPEAK_EVENT, onGuideSpeak);
    return () => {
      live.current = false;
      window.removeEventListener(GUIDE_SPEAK_EVENT, onGuideSpeak);
      pending.current = null;
      if (browserWakeRestartTimer.current !== null) window.clearTimeout(browserWakeRestartTimer.current);
      if (arrivalTimerRef.current !== null) window.clearTimeout(arrivalTimerRef.current);
      recognition.current?.abort(); recognition.current = null;
      browserWakeRecognition.current?.abort(); browserWakeRecognition.current = null;
    };
  }, []);

  const speakGuide = useCallback((message: string, listenAfter = false) => {
    if (!message) return;
    lastSpokenRef.current = message;
    setStatus(message);
    guideSpeak(message, listenAfter);
  }, []);

  const stopGuide = useCallback(() => {
    guideStop();
  }, []);

  const announceWhereAmI = useCallback(() => {
    const active = configRef.current;
    const where = active?.whereAmI() ?? "Şu anda ErişSTEM öğrenci uygulamasındasın. Şunları diyebilirsin: denemeyi aç, tarih kitabını aç veya gelişimimi aç.";
    playCue("success");
    speakGuide(where, true);
  }, [speakGuide]);

  const registerScreen = useCallback((next: VoiceCaneScreenConfig) => {
    configRef.current = next;
    setConfig(next);
    if (next.screenId !== lastScreenIdRef.current) {
      lastScreenIdRef.current = next.screenId;
      if (arrivalTimerRef.current !== null) {
        window.clearTimeout(arrivalTimerRef.current);
        arrivalTimerRef.current = null;
      }
      if (next.arrivalMessage) {
        const msg = next.arrivalMessage;
        lastSpokenRef.current = msg;
        setStatus(msg);
        // Delay slightly so ExploreSpeech finishes its routeKey transition before speaking,
        // then automatically open the microphone so the learner can answer right away.
        arrivalTimerRef.current = window.setTimeout(() => {
          arrivalTimerRef.current = null;
          if (live.current) guideSpeak(msg, true);
        }, 220);
      }
    }
  }, []);

  const applyWakeEnabled = useCallback(async (enabled: boolean, announce = true) => {
    saveWakeEnabled(enabled);
    wakeEnabledRef.current = enabled;
    setWakeEnabled(enabled);
    const bridge = desktopSpeechBridge();
    if (bridge) {
      if (enabled) {
        const res = await bridge.startWake();
        if (res.ok) {
          if (announce) {
            playCue("success");
            speakGuide("Sürekli uyandırma açık. Eriş veya Hey Eriş diyerek konuşabilir, Alt artı U ile kapatabilirsin.");
          }
        } else if (res.error) {
          playCue("error");
          setStatus(res.error);
        }
      } else {
        await bridge.stopWake();
        if (announce) {
          playCue("success");
          speakGuide("Sürekli uyandırma kapatıldı. Yeniden açmak için Alt artı U tuşlarına basabilirsin.");
        }
      }
      return;
    }

    if (!enabled) {
      if (browserWakeRestartTimer.current !== null) {
        window.clearTimeout(browserWakeRestartTimer.current);
        browserWakeRestartTimer.current = null;
      }
      browserCommandUntilRef.current = 0;
      browserWakeRecognition.current?.abort();
      browserWakeRecognition.current = null;
      setWakeStage("idle");
      if (announce) {
        playCue("success");
        speakGuide("Sürekli uyandırma kapatıldı. Yeniden açmak için Alt artı U tuşlarına basabilirsin.");
      }
    } else if (announce) {
      playCue("success");
      speakGuide("Tarayıcıda sürekli uyandırma açıldı. Hey Eriş veya Eriş diyerek konuşabilirsin.");
    }
  }, [speakGuide]);

  const executeIntent = useCallback((command: VoiceIntent, transcript: string): boolean => {
    const active = configRef.current;

    if (command.kind === "enable_wake") {
      void applyWakeEnabled(true, true);
      return true;
    }
    if (command.kind === "disable_wake") {
      void applyWakeEnabled(false, true);
      return true;
    }

    if (command.kind === "disable_assistant") {
      saveAssistantEnabled(false);
      setAssistantEnabled(false);
      setDrawerOpen(false);
      pending.current = null;
      recognition.current?.abort();
      void applyWakeEnabled(false, false);
      playCue("success");
      speakGuide("Sesli ilerleme asistanı kapatıldı. Yeniden açmak için Alt artı Y tuşlarına basabilirsin.");
      return true;
    }
    if (command.kind === "enable_assistant") {
      saveAssistantEnabled(true);
      setAssistantEnabled(true);
      playCue("success");
      speakGuide("Sesli ilerleme asistanı açık.");
      return true;
    }

    if (command.kind === "small_talk") {
      playCue("success");
      const where = active?.whereAmI() ?? "ErişSTEM öğrenci uygulamasındasın.";
      if (command.topic === "greeting") {
        speakGuide(`Merhaba, ben Eriş! ${where} İstersen soruyu oku, şıkları oku ya da koçla çözelim diyebilirsin.`, true);
      } else if (command.topic === "how_are_you") {
        speakGuide("Harikayım, seninle çalışmaya hazırım! Nasıl yardımcı olayım?", true);
      } else if (command.topic === "thanks") {
        speakGuide("Rica ederim, her zaman yanındayım! Hazır olduğunda devam edelim.");
      } else {
        speakGuide("Ben Eriş, ErişSTEM sesli çalışma arkadaşınım. Ekranı aramadan sorularını okur, şıkları seçtirir ve tarih koçunu açarım.", true);
      }
      return true;
    }

    if (command.kind === "where_am_i") {
      announceWhereAmI();
      return true;
    }
    if (command.kind === "read_screen") {
      playCue("success");
      if (active?.available.includes("read_selected")) {
        active.onCommand({ kind: "read_selected" });
        setStatus("Ekran okunuyor.");
      } else {
        const location = active?.whereAmI() ?? "ErişSTEM öğrenci uygulamasındasın.";
        const actions = active?.whatCanIDo() ?? "";
        speakGuide(`${location} ${actions}`, true);
      }
      return true;
    }
    if (command.kind === "repeat_last") {
      playCue("success");
      speakGuide(lastSpokenRef.current, true);
      return true;
    }
    if (command.kind === "help") {
      playCue("success");
      const helpText = active?.whatCanIDo() ?? "Denemeyi aç, tarih kitabı, koçla çözelim veya neredeyim diyebilirsin.";
      speakGuide(`Burada şunları yapabilirsin: ${helpText} ${clarifyText().helpTail}`, true);
      return true;
    }
    if (GLOBAL_ACCESSIBILITY_KINDS.includes(command.kind)) {
      playCue("success");
      window.dispatchEvent(new CustomEvent(ACCESSIBILITY_COMMAND_EVENT, { detail: { kind: command.kind } }));
      speakGuide(feedbackFor(command.kind) || "Ayar güncellendi.");
      return true;
    }
    if (command.kind === "open_settings" || command.kind === "close_settings") {
      playCue("success");
      window.dispatchEvent(new CustomEvent(SETTINGS_PANEL_EVENT, { detail: { open: command.kind === "open_settings" } }));
      speakGuide(feedbackFor(command.kind));
      return true;
    }

    if (command.kind === "speech_faster" || command.kind === "speech_slower" || command.kind === "speech_normal") {
      const prefs = readSpeechPreferences();
      const nextRate = command.kind === "speech_normal"
        ? 1.0
        : command.kind === "speech_faster"
          ? Math.min(1.4, Math.round((prefs.rate + 0.15) * 100) / 100)
          : Math.max(0.75, Math.round((prefs.rate - 0.15) * 100) / 100);
      saveSpeechPreferences({ ...prefs, rate: nextRate });
      playCue("success");
      const label = command.kind === "speech_normal"
        ? "Okuma hızı normale döndürüldü."
        : command.kind === "speech_faster"
          ? `Okuma hızı artırıldı, yüzde ${Math.round(nextRate * 100)}.`
          : `Okuma hızı yavaşlatıldı, yüzde ${Math.round(nextRate * 100)}.`;
      speakGuide(label);
      return true;
    }
    if (command.kind === "enable_explore" || command.kind === "disable_explore") {
      const enabled = command.kind === "enable_explore";
      window.dispatchEvent(new CustomEvent(EXPLORE_TOGGLE_EVENT, { detail: { enabled } }));
      playCue("success");
      speakGuide(enabled ? "Ekran okuyucu açıldı." : "Ekran okuyucu kapatıldı.");
      return true;
    }

    if (command.kind === "stop_audio") {
      guideStop();
      if (active?.available.includes("stop_audio")) active.onCommand(command);
      setStatus("Ses durduruldu.");
      playCue("success");
      return true;
    }

    if (active?.available.includes(command.kind)) {
      playCue("success");
      setStatus(`Anlaşıldı: ${transcript}.`);
      active.onCommand(command);
      const spoken = feedbackFor(command.kind);
      if (spoken) window.setTimeout(() => { if (live.current) speakGuide(spoken); }, 120);
      return true;
    }

    // Global jump shortcuts from anywhere (even from the very first Entry screen!)
    const nav = active?.hasGlobalNavigate ? active.onGlobalNavigate : globalNavRef.current;
    if (nav) {
      if (command.kind === "open_exam" || command.kind === "start_study") {
        playCue("success");
        nav("exam");
        return true;
      }
      if (command.kind === "open_bank") {
        playCue("success");
        nav("question-bank");
        return true;
      }
      if (command.kind === "open_history") {
        playCue("success");
        nav("history");
        return true;
      }
      if (command.kind === "open_progress") {
        playCue("success");
        nav("progress");
        return true;
      }
      if (command.kind === "open_writing") {
        playCue("success");
        nav("writing");
        return true;
      }
      if (command.kind === "back" || command.kind === "enter_student") {
        playCue("success");
        nav("library");
        return true;
      }
      if (command.kind === "open_coach" || command.kind === "ask_hint") {
        playCue("select");
        speakGuide("Tarih koçuyla adım adım soru çözmek için soru bankasını aç diyebilirsin.");
        return true;
      }
    }
    return false;
  }, [applyWakeEnabled, speakGuide]);

  const route = useCallback((transcript: string) => {
    const clean = transcript.trim();
    if (!clean) return;
    const wasAutoFollowup = autoFollowupRef.current;
    autoFollowupRef.current = false;
    setStatus(`Duyulan: "${clean}"`);

    // On active exam questions, let bare "oku" resolve contextually (read choices after stem, else read stem).
    const activeBeforeTier1 = configRef.current;
    if (activeBeforeTier1?.screenId.startsWith("exam-q-") && activeBeforeTier1.onFreeText && /^oku(?:r|yun|sana|yalım| lütfen)?$/i.test(clean.replace(/[.,!?]+$/g, "").trim())) {
      playCue("success");
      activeBeforeTier1.onFreeText(clean);
      return;
    }
    // On the MEB textbook library screen, let book-switching & continuous-read phrases resolve BEFORE global open_history swallows them.
    if (activeBeforeTier1?.screenId.startsWith("history-") && activeBeforeTier1.onFreeText) {
      const handledHistory = activeBeforeTier1.onFreeText(clean);
      if (handledHistory !== false) {
        playCue("success");
        return;
      }
    }

    // Tier 1 (<5 ms): typed local intent engine (scored rules + strict grammar), filtered by what this screen allows.
    const ctxNow = { screenId: configRef.current?.screenId ?? "unknown", available: configRef.current?.available ?? [] };
    const local = resolveLocal(clean, ctxNow);
    if (local.intent && executeIntent(local.intent, clean)) {
      return;
    }

    // Free-form contextual short answers (Entry, Exam Setup Wizard, Active Exam, or Coach).
    // If onFreeText returns `false`, it did not recognize a contextual slot -> fall through to Tier 2 (BERTurk ONNX)!
    const active = configRef.current;
    const isInteractiveExamScreen = Boolean(
      active?.screenId === "entry" ||
      active?.screenId.startsWith("exam-setup-") ||
      active?.screenId.startsWith("exam-q-")
    );
    if (active?.supportsFreeText && active.onFreeText && (isInteractiveExamScreen || clean.split(/\s+/).length >= 2)) {
      const handled = active.onFreeText(clean);
      if (handled !== false) {
        playCue("success");
        return;
      }
    }

    // Tier 2: Fine-tuned BERTurk 110M ONNX INT8 local intent router (with safe abstention + typed screen whitelist).
    setStatus(`Anlamlandırılıyor: "${clean}"`);
    const bridge = desktopSpeechBridge();
    const clarify = () => {
      // Smart self-talk protection: if the mic opened automatically after a prompt
      // and the utterance isn't a valid command, quietly return to wake standby instead of spamming errors.
      if (wasAutoFollowup) {
        setStatus("Beklemede. Konuşmak için 'Eriş' diyebilirsin.");
        return;
      }
      playCue("select");
      const cur = configRef.current;
      const hint = cur?.whatCanIDo() ?? "Neredeyim veya ne yapabilirim diyebilirsin.";
      const msg = `${clarifyText().prefix} ${hint}`;
      lastSpokenRef.current = msg;
      setStatus(msg);
      const reopenMic = Boolean(
        cur?.screenId === "entry" ||
        cur?.screenId.startsWith("exam-setup-") ||
        cur?.screenId.startsWith("exam-q-")
      );
      guideSpeak(msg, reopenMic);
    };
    const resolveAsync = async (): Promise<VoiceIntent | null> => {
      const payload = {
        transcript: clean,
        screen_id: ctxNow.screenId,
        screen_summary: configRef.current?.whereAmI() ?? "",
        available_kinds: [...ctxNow.available],
        kinds: kindsForLlm(ctxNow),
      };
      if (bridge?.resolveIntent) {
        try {
          const res = await bridge.resolveIntent(payload);
          if (res?.matched && res.intent) {
            const safe = validateLlmIntent(res.intent as { kind?: unknown; label?: unknown; number?: unknown }, ctxNow);
            if (safe) return safe;
          }
          return null;
        } catch { /* fall through to backend */ }
      }
      const controller = new AbortController();
      const timer = window.setTimeout(() => controller.abort(), 4_000);
      try {
        const response = await fetch("/api/v1/student/voice/intent", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-Role": "student" },
          signal: controller.signal,
          body: JSON.stringify({ transcript: clean, screen_id: payload.screen_id, screen_summary: payload.screen_summary, available_kinds: payload.available_kinds, use_deepseek: false }),
        });
        if (!response.ok) return null;
        const data = await response.json() as { matched?: boolean; intent?: { kind?: unknown; label?: unknown; number?: unknown } | null };
        return data.matched && data.intent ? validateLlmIntent(data.intent, ctxNow) : null;
      } finally {
        window.clearTimeout(timer);
      }
    };

    void resolveAsync()
      .then(intent => {
        if (!live.current) return;
        if (intent && executeIntent(intent, clean)) return;
        clarify();
      })
      .catch(() => {
        if (live.current) clarify();
      });
  }, [executeIntent, speakGuide]);

  // Connect to Desktop Offline Vosk Wake-Word Engine when running inside Electron
  useEffect(() => {
    const bridge = desktopSpeechBridge();
    if (!bridge) return;
    let mounted = true;
    const unsubscribe = bridge.onEvent(event => {
      if (!mounted) return;
      if (event.type === "ready") {
        setStatus("Yerel Türkçe ses motoru hazır.");
      } else if (event.type === "state") {
        if (typeof event.wakeEnabled === "boolean") setWakeEnabled(event.wakeEnabled);
        if (event.stage) {
          setWakeStage(event.stage);
          setListeningSync(event.stage === "listening_command");
        }
      } else if (event.type === "energy") {
        setSpeechActivity(Boolean(event.speech));
      } else if (event.type === "wake") {
        guideStop();
        setListeningSync(true);
        setWakeStage("listening_command");
        playCue("mic_open");
        setStatus("Uyandırıldı! Komutunu söyle...");
      } else if (event.type === "partial" && event.text) {
        setStatus(`Dinleniyor: "${event.text}"`);
      } else if (event.type === "command" && event.text) {
        setListeningSync(false);
        playCue("mic_close");
        route(event.text);
      } else if (event.type === "command_timeout") {
        const silentAuto = autoFollowupRef.current;
        autoFollowupRef.current = false;
        setListeningSync(false);
        if (!silentAuto) playCue("mic_close");
        setStatus("Beklemede. Konuşmak için 'Eriş' diyebilirsin.");
      } else if (event.type === "error" && event.message) {
        playCue("error");
        setStatus(event.message);
      }
    });

    void bridge.status().then(info => {
      if (!mounted) return;
      setDesktopAvailable(info.available);
      setWakeStage(info.stage);
      if (info.available && assistantEnabledRef.current && wakeEnabledRef.current && !info.wakeEnabled) {
        void bridge.startWake();
      }
    });

    const onPlayback = (event: Event) => {
      const active = Boolean((event as CustomEvent<{ active?: boolean }>).detail?.active);
      // Always mute mic while TTS plays so Eriş never hears its own voice and loops.
      void bridge.setMuted(active);
    };
    window.addEventListener(TTS_PLAYBACK_EVENT, onPlayback);

    return () => {
      mounted = false;
      window.removeEventListener(TTS_PLAYBACK_EVENT, onPlayback);
      unsubscribe();
    };
  }, [route]);

  const browserWakeRef = useRef<() => void>(() => undefined);

  const stopBrowserWake = useCallback(() => {
    if (browserWakeRestartTimer.current !== null) {
      window.clearTimeout(browserWakeRestartTimer.current);
      browserWakeRestartTimer.current = null;
    }
    browserWakeRecognition.current?.abort();
    browserWakeRecognition.current = null;
  }, []);

  const startBrowserWake = useCallback(() => {
    if (desktopAvailable || !live.current || !assistantEnabledRef.current || !wakeEnabledRef.current) return;
    if (ttsActiveRef.current || listeningRef.current || browserWakeRecognition.current) return;
    const Ctor = recognitionConstructor();
    if (!Ctor) return;
    const session = new Ctor();
    session.lang = "tr-TR";
    session.continuous = true;
    session.interimResults = true;
    session.maxAlternatives = 1;
    let processedIndex = 0;

    session.onstart = () => {
      if (!live.current) return;
      setWakeStage(browserCommandUntilRef.current > Date.now() ? "listening_command" : "listening_wake");
    };
    session.onresult = event => {
      for (let i = processedIndex; i < event.results.length; i += 1) {
        const res = event.results[i];
        const transcript = res?.[0]?.transcript?.trim() ?? "";
        if (!transcript) continue;
        if (!res.isFinal) {
          const { hadWake } = stripWakeWordsFromTranscript(transcript);
          if (hadWake && browserCommandUntilRef.current <= Date.now()) {
            setWakeStage("listening_command");
            setStatus("Evet, dinliyorum...");
          }
          continue;
        }
        processedIndex = i + 1;
        if (browserCommandUntilRef.current > Date.now()) {
          browserCommandUntilRef.current = 0;
          setWakeStage("listening_wake");
          const { remainder } = stripWakeWordsFromTranscript(transcript);
          route(remainder || transcript);
          continue;
        }
        const { hadWake, remainder } = stripWakeWordsFromTranscript(transcript);
        if (hadWake) {
          guideStop();
          playCue("mic_open");
          if (remainder) {
            setWakeStage("listening_wake");
            route(remainder);
          } else {
            browserCommandUntilRef.current = Date.now() + 7500;
            setWakeStage("listening_command");
            setStatus("Evet, dinliyorum — ne istersin?");
          }
        }
      }
    };
    session.onerror = event => {
      if (event.error === "not-allowed" || event.error === "service-not-allowed") {
        saveWakeEnabled(false);
        wakeEnabledRef.current = false;
        setWakeEnabled(false);
        setWakeStage("idle");
        setStatus("Tarayıcı mikrofon izni kapalı; izin verip 'Uyandır' ile açabilirsin.");
      }
    };
    session.onend = () => {
      if (browserWakeRecognition.current === session) browserWakeRecognition.current = null;
      if (!live.current) return;
      if (wakeEnabledRef.current && assistantEnabledRef.current && !ttsActiveRef.current && !listeningRef.current) {
        browserWakeRestartTimer.current = window.setTimeout(() => browserWakeRef.current(), 260);
      } else if (!wakeEnabledRef.current) {
        setWakeStage("idle");
      }
    };
    browserWakeRecognition.current = session;
    try {
      session.start();
    } catch {
      browserWakeRecognition.current = null;
    }
  }, [desktopAvailable, route]);

  useEffect(() => { browserWakeRef.current = startBrowserWake; }, [startBrowserWake]);

  useEffect(() => {
    if (desktopAvailable) return;
    const onPlayback = (event: Event) => {
      const active = Boolean((event as CustomEvent<{ active?: boolean }>).detail?.active);
      ttsActiveRef.current = active;
      if (active) {
        stopBrowserWake();
      } else if (wakeEnabledRef.current && assistantEnabledRef.current && !listeningRef.current) {
        if (browserWakeRestartTimer.current !== null) window.clearTimeout(browserWakeRestartTimer.current);
      if (arrivalTimerRef.current !== null) window.clearTimeout(arrivalTimerRef.current);
        browserWakeRestartTimer.current = window.setTimeout(() => browserWakeRef.current(), 450);
      }
    };
    window.addEventListener(TTS_PLAYBACK_EVENT, onPlayback);
    if (wakeEnabled && assistantEnabled && !listening) startBrowserWake();
    else if (!wakeEnabled) stopBrowserWake();
    return () => {
      window.removeEventListener(TTS_PLAYBACK_EVENT, onPlayback);
      stopBrowserWake();
    };
  }, [assistantEnabled, desktopAvailable, listening, startBrowserWake, stopBrowserWake, wakeEnabled]);

  const startListening = useCallback(async () => {
    if (listeningRef.current || !assistantEnabledRef.current) return;
    guideStop();
    stopBrowserWake();

    const bridge = desktopSpeechBridge();
    if (bridge && desktopAvailable) {
      setListeningSync(true);
      setWakeStage("listening_command");
      playCue("mic_open");
      setStatus("Dinliyorum. Ne yapmak istediğini söyle.");
      // Let the brief mic_open chime finish cleanly (~150 ms) before unmuting the mic so its echo never triggers false speech.
      await new Promise(resolve => window.setTimeout(resolve, 185));
      if (!live.current) return;
      const res = await bridge.listenOnce();
      if (!res.ok) {
        setListeningSync(false);
        setWakeStage(wakeEnabledRef.current ? "listening_wake" : "idle");
        playCue("error");
        setStatus(res.error ?? "Mikrofon başlatılamadı.");
      }
      return;
    }

    const Ctor = recognitionConstructor();
    if (!Ctor) {
      playCue("error");
      setStatus("Bu tarayıcı mikrofonu desteklemiyor; yandaki yazma düğmesini kullan.");
      setDrawerOpen(true);
      return;
    }

    const isElectron = /Electron\//i.test(navigator.userAgent) || Boolean(desktopSpeechBridge());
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
  }, [desktopAvailable, route, stopBrowserWake]);

  const openProgressAssistant = useCallback(() => {
    if (!assistantEnabledRef.current) {
      saveAssistantEnabled(true);
      setAssistantEnabled(true);
    }
    setDrawerOpen(true);
    const active = configRef.current;
    const location = active?.whereAmI() ?? "ErişSTEM öğrenci uygulamasındasın.";
    const actions = active?.whatCanIDo() ?? "Neredeyim veya yardım diyebilirsin.";
    const messageText = `${location} Bu sayfada şunları yapabilirsin: ${actions} Konuşmam bittiğinde seni dinleyeceğim.`;
    lastSpokenRef.current = messageText;
    setStatus(messageText);
    window.dispatchEvent(new CustomEvent(GUIDE_SPEAK_EVENT, { detail: { text: messageText, listenAfter: true } }));
  }, []);

  useEffect(() => {
    const listenAfterGuide = () => {
      if (assistantEnabledRef.current) {
        autoFollowupRef.current = true;
        void startListening();
      }
    };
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
        void applyWakeEnabled(false, false);
        guideStop();
        setStatus("Sesli ilerleme asistanı kapatıldı.");
      }
    };
    const toggleWake = (event: Event) => {
      const enabled = (event as CustomEvent<{ enabled?: boolean }>).detail?.enabled;
      if (typeof enabled === "boolean") void applyWakeEnabled(enabled, true);
    };
    window.addEventListener(VOICE_ASSISTANT_TOGGLE_EVENT, toggle);
    window.addEventListener(VOICE_WAKE_TOGGLE_EVENT, toggleWake);
    return () => {
      window.removeEventListener(VOICE_ASSISTANT_TOGGLE_EVENT, toggle);
      window.removeEventListener(VOICE_WAKE_TOGGLE_EVENT, toggleWake);
    };
  }, [applyWakeEnabled]);

  const micAvailable = desktopAvailable || Boolean(recognitionConstructor());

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
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      const key = event.key.toLowerCase();
      if (key === "m") {
        event.preventDefault();
        onTrigger();
      } else if (key === "y") {
        event.preventDefault();
        openProgressAssistant();
      } else if (key === "w") {
        event.preventDefault();
        announceWhereAmI();
      } else if (key === "u" && micAvailable) {
        event.preventDefault();
        void applyWakeEnabled(!wakeEnabledRef.current, true);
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
  }, [applyWakeEnabled, micAvailable, openProgressAssistant, startListening]);

  function submit(event: FormEvent) {
    event.preventDefault();
    if (!text.trim()) return;
    route(text.trim());
    setText("");
  }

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
                onClick={announceWhereAmI}
              >
                Neredeyim?
              </button>
            </div>
            <p role="status" className="voice-cane-status">{status}</p>
            {micAvailable && (
              <p className="source-note">
                Sürekli uyandırma ({desktopAvailable ? "çevrimdışı masaüstü" : "tarayıcı"}):{" "}
                <strong>{wakeEnabled ? "Açık ('Eriş' veya 'Hey Eriş' de)" : "Kapalı ('Uyandır' veya Alt+U)"}</strong>
              </p>
            )}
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
          {micAvailable && (
            <button
              type="button"
              className={`voice-cane-wake-btn ${wakeEnabled ? "is-wake-on" : ""}`}
              aria-keyshortcuts="Alt+U"
              aria-pressed={wakeEnabled}
              aria-label={wakeEnabled ? "Sürekli uyandırma açık: Eriş dinleniyor. Kapatmak için bas veya Alt artı U." : "Sürekli uyandırma kapalı. Açmak için bas veya Alt artı U."}
              onClick={() => void applyWakeEnabled(!wakeEnabled, true)}
            >
              <span
                aria-hidden="true"
                className={`wake-led ${wakeStage === "listening_command" ? "is-command" : wakeEnabled ? (speechActivity ? "is-speech" : "is-live") : ""}`}
              />
              <span>{wakeEnabled ? "Eriş" : "Uyandır"}</span>
            </button>
          )}
          <button
            type="button"
            className="voice-cane-wake-btn"
            aria-keyshortcuts="Alt+W"
            aria-label="Hangi sayfadayım ve bu sayfa ne işe yarar? Alt artı W."
            onClick={announceWhereAmI}
          >
            <span>Neredeyim?</span>
          </button>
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
