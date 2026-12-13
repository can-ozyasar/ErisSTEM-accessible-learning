import { useCallback, useEffect, useRef, useState } from "react";
import { fetchAudio } from "./audio_cache";
import { playCue } from "./sound_cues";
import { readSpeechPreferences, SPEECH_PREFERENCES_EVENT, type SpeechPreferences } from "./speech_preferences";

const API = import.meta.env.VITE_API_URL ?? "/api";
const STORAGE_KEY = "eristem-explore-speech";
/** Emitted only for content units which have their own source-bound narration. */
export const EXPLORE_READ_EVENT = "eristem:explore-read";
export const EXPLORE_ANNOUNCE_EVENT = "eristem:explore-announce";
export const GUIDE_SPEAK_EVENT = "eristem:guide-speak";
export const GUIDE_STOP_EVENT = "eristem:guide-stop";
/** Signals that a guide phrase has finished, so the microphone never hears it. */
export const GUIDE_SPEAK_FINISHED_EVENT = "eristem:guide-speak-finished";
export const MIC_LISTENING_EVENT = "eristem:mic-listening";
export const EXPLORE_TOGGLE_EVENT = "eristem:explore-toggle";
export const TTS_PLAYBACK_EVENT = "eristem:tts-playback";

export function emitContentPlayback(active: boolean) {
  window.dispatchEvent(new CustomEvent(TTS_PLAYBACK_EVENT, { detail: { active, source: "content" } }));
}

const TARGETS = "button, a, input, select, textarea, summary, [role='button'], [role='link'], [role='radio'], [role='checkbox'], [tabindex='0'], h1, h2, h3, h4, p, li, img, figcaption, label, legend, td, th";

const ICON_SYMBOL_RE = /[▶▸►◀◂◄≡☰→←↑↓↔✓✔✕✖×★☆•·◆◇■□●○🔊🔇🎤🎙🎧⌨📖📝🧭❓⚠ℹ]/g;

function clean(value: string | null | undefined): string {
  return (value ?? "").replace(ICON_SYMBOL_RE, " ").replace(/\s+/g, " ").trim();
}

function byIds(ids: string): string {
  return clean(ids.split(/\s+/).map(id => document.getElementById(id)?.textContent ?? "").join(" "));
}

function nameOf(element: HTMLElement): string {
  const named = clean(element.getAttribute("aria-label")) || byIds(element.getAttribute("aria-labelledby") ?? "");
  if (named) return named;
  if (element instanceof HTMLInputElement || element instanceof HTMLSelectElement || element instanceof HTMLTextAreaElement) {
    const label = clean([...element.labels ?? []].map(item => item.textContent).join(" "));
    return label || clean(element.getAttribute("placeholder")) || "Adsız giriş alanı";
  }
  if (element instanceof HTMLImageElement) return clean(element.alt) || "Açıklaması olmayan görsel";
  return clean(element.innerText || element.textContent) || clean(element.getAttribute("title"));
}

function descriptionOf(element: HTMLElement): string {
  const summary = clean(element.dataset.exploreSummary);
  const name = summary || nameOf(element);
  if (!name) return "";
  const tag = element.tagName.toLowerCase();
  const role = element.getAttribute("role");
  let kind = "";
  if (tag === "button" || role === "button" || tag === "a" || role === "link") kind = "buton";
  else if (tag === "input") {
    const input = element as HTMLInputElement;
    kind = input.type === "checkbox" ? "onay kutusu" : input.type === "radio" ? "seçenek" : input.type === "search" ? "arama alanı" : "giriş alanı";
  } else if (tag === "select") kind = "seçim alanı";
  else if (tag === "textarea") kind = "yazı alanı";
  else if (tag === "summary") kind = "açılır bölüm";
  else if (/^h[1-4]$/.test(tag)) kind = "başlık";
  else if (tag === "img") kind = "görsel";
  else if (tag === "p" || tag === "figcaption" || tag === "li") kind = "metin";
  else if (tag === "th") kind = "tablo başlığı";
  else if (tag === "td") kind = "tablo hücresi";
  if (!kind && !role) return "";
  const state = element instanceof HTMLInputElement && ["checkbox", "radio"].includes(element.type)
    ? element.checked ? ", seçili" : ", seçili değil" : element.getAttribute("aria-current") === "true" ? ", seçili" : "";
  const disabled = element.matches(":disabled, [aria-disabled='true']") ? ", kullanılamıyor" : "";
  const sourceUnit = Boolean(element.dataset.exploreReadId);
  const type = sourceUnit ? "" : kind || role;
  const readHint = sourceUnit ? ". Tamamını dinlemek için etkinleştirin" : "";
  const text = `${name}${type ? `, ${type}` : ""}${state}${disabled}${readHint}`;
  return text.length > 580 ? `${text.slice(0, 575).trimEnd()}…` : text;
}

function targetOf(value: EventTarget | null): HTMLElement | null {
  const start = value instanceof HTMLElement ? value : null;
  if (!start || start.closest("[aria-hidden='true'], [inert], [data-explore-skip='true'], .explore-control, .voice-cane-dock")) return null;
  const interactive = start.closest<HTMLElement>("button, a, input, select, textarea, summary, [role='button'], [role='link'], [role='radio'], [role='checkbox'], [tabindex='0']");
  const target = interactive ?? start.closest<HTMLElement>(TARGETS);
  if (!target || target.matches(":disabled") && !nameOf(target)) return null;
  return target;
}

export function isExploreAudioEnabled(): boolean {
  try { return localStorage.getItem(STORAGE_KEY) !== "off"; } catch { return true; }
}

/**
 * Silent, non-intrusive Piper TTS audio guide & touch/focus explorer.
 * Unlocks automatically on the user's first tap or keypress — no prominent floating
 * "Sesi başlat" pill cluttering every page.
 */
export function ExploreSpeech({ routeKey }: { routeKey: string }) {
  const [enabled, setEnabled] = useState(isExploreAudioEnabled);
  const [unlocked, setUnlocked] = useState(false);
  const [status, setStatus] = useState("");
  const timer = useRef<number | null>(null);
  const serial = useRef(0);
  const current = useRef<HTMLElement | null>(null);
  const context = useRef<AudioContext | null>(null);
  const source = useRef<AudioBufferSourceNode | null>(null);
  const controller = useRef<AbortController | null>(null);
  const touchSelected = useRef<HTMLElement | null>(null);
  const enabledRef = useRef(enabled);
  const unlockedRef = useRef(unlocked);
  const contentActiveRef = useRef(false);
  const guideActiveRef = useRef(false);
  const micListeningRef = useRef(false);
  const preferencesRef = useRef<SpeechPreferences>(readSpeechPreferences());
  const speakRef = useRef<((value: string, force?: boolean) => void) | null>(null);

  useEffect(() => { enabledRef.current = enabled; }, [enabled]);
  useEffect(() => { unlockedRef.current = unlocked; }, [unlocked]);

  useEffect(() => {
    const update = (event: Event) => {
      preferencesRef.current = (event as CustomEvent<SpeechPreferences>).detail ?? readSpeechPreferences();
    };
    window.addEventListener(SPEECH_PREFERENCES_EVENT, update);
    return () => window.removeEventListener(SPEECH_PREFERENCES_EVENT, update);
  }, []);

  useEffect(() => () => { void context.current?.close(); }, []);

  const ensureUnlocked = useCallback(async (): Promise<AudioContext | null> => {
    try {
      if (!context.current || context.current.state === "closed") {
        context.current = new AudioContext();
      }
      if (context.current.state === "suspended") {
        await context.current.resume();
      }
      if (!unlockedRef.current) {
        unlockedRef.current = true;
        setUnlocked(true);
      }
      return context.current;
    } catch {
      return null;
    }
  }, []);

  // Unlock AudioContext silently on the very first user gesture anywhere (or immediately in Electron desktop).
  useEffect(() => {
    if (unlocked) return;
    const inDesktop = Boolean((window as Window & { eristemDesktop?: unknown }).eristemDesktop);
    if (inDesktop) {
      void ensureUnlocked();
    }
    const unlockOnGesture = () => { void ensureUnlocked(); };
    document.addEventListener("pointerdown", unlockOnGesture, { capture: true, once: true });
    document.addEventListener("keydown", unlockOnGesture, { capture: true, once: true });
    return () => {
      document.removeEventListener("pointerdown", unlockOnGesture, true);
      document.removeEventListener("keydown", unlockOnGesture, true);
    };
  }, [ensureUnlocked, unlocked]);

  // Listen for toggle from AccessibilitySettings
  useEffect(() => {
    const onToggle = (event: Event) => {
      const next = (event as CustomEvent<{ enabled?: boolean }>).detail?.enabled;
      if (typeof next !== "boolean") return;
      enabledRef.current = next;
      setEnabled(next);
      try { localStorage.setItem(STORAGE_KEY, next ? "on" : "off"); } catch { /* private mode */ }
      if (!next) {
        serial.current++;
        controller.current?.abort();
        try { source.current?.stop(); } catch { /* already stopped */ }
        source.current = null;
        setStatus("Ekranı keşfetme sesi kapatıldı.");
      } else {
        void ensureUnlocked().then(() => {
          setStatus("Ekranı keşfetme sesi açıldı.");
          speakRef.current?.("Sesli rehber açık.", true);
        });
      }
    };
    window.addEventListener(EXPLORE_TOGGLE_EVENT, onToggle);
    return () => window.removeEventListener(EXPLORE_TOGGLE_EVENT, onToggle);
  }, [ensureUnlocked]);

  useEffect(() => {
    const haltSpeech = (notifyPlayback: boolean) => {
      serial.current++;
      if (timer.current !== null) window.clearTimeout(timer.current);
      timer.current = null;
      controller.current?.abort(); controller.current = null;
      try { source.current?.stop(); } catch { /* already stopped */ }
      source.current = null;
      guideActiveRef.current = false;
      if (notifyPlayback && !contentActiveRef.current) {
        window.dispatchEvent(new CustomEvent(TTS_PLAYBACK_EVENT, { detail: { active: false } }));
      }
    };
    const stop = () => haltSpeech(true);

    const say = async (value: string, force = false, onFinished?: () => void, isGuide = false) => {
      if (!value) return;
      if (!force && (!enabledRef.current || !unlockedRef.current)) return;
      const ctx = await ensureUnlocked();
      if (!ctx) return;
      stop();
      if (isGuide) guideActiveRef.current = true;
      const token = serial.current;
      const request = new AbortController(); controller.current = request;
      try {
        const data = await fetchAudio(`interface:${value}`, `${API}/v1/student/interface-speech`, {
          method: "POST", headers: { "Content-Type": "application/json", "X-Role": "student" },
          body: JSON.stringify({ text: value }),
        });
        if (token !== serial.current) return;
        if (!force && !enabledRef.current) return;
        const buffer = await ctx.decodeAudioData(data.slice(0));
        if (token !== serial.current) return;
        const next = ctx.createBufferSource();
        next.buffer = buffer;
        next.connect(ctx.destination);
        source.current = next;
        window.dispatchEvent(new CustomEvent(TTS_PLAYBACK_EVENT, { detail: { active: true } }));
        next.onended = () => {
          if (token === serial.current) {
            guideActiveRef.current = false;
            window.dispatchEvent(new CustomEvent(TTS_PLAYBACK_EVENT, { detail: { active: false } }));
            onFinished?.();
          }
        };
        next.start();
        setStatus(value);
      } catch {
        if (!request.signal.aborted && token === serial.current) {
          guideActiveRef.current = false;
          window.dispatchEvent(new CustomEvent(TTS_PLAYBACK_EVENT, { detail: { active: false } }));
          setStatus(value);
          onFinished?.();
        }
      }
    };

    speakRef.current = (value, force = false) => { void say(value, force); };

    const announce = (target: HTMLElement | null, delay: number) => {
      if (contentActiveRef.current || guideActiveRef.current || micListeningRef.current || !preferencesRef.current.interfaceNavigation || !enabledRef.current || !target || target === current.current) return;
      if (!unlockedRef.current) {
        const inDesktop = Boolean((window as Window & { eristemDesktop?: unknown }).eristemDesktop);
        if (!inDesktop) return;
        void ensureUnlocked();
      }
      stop();
      current.current = target;
      const value = descriptionOf(target);
      if (value) timer.current = window.setTimeout(() => void say(value, true), delay);
    };

    const over = (event: PointerEvent) => {
      if (guideActiveRef.current || micListeningRef.current || contentActiveRef.current) return;
      if (!event.pointerType || event.pointerType === "mouse" || event.pointerType === "pen") {
        announce(targetOf(event.target), 120);
      }
    };
    const mouseOver = (event: MouseEvent) => {
      if (guideActiveRef.current || micListeningRef.current || contentActiveRef.current) return;
      announce(targetOf(event.target), 120);
    };
    const focus = (event: FocusEvent) => {
      if (guideActiveRef.current || micListeningRef.current || contentActiveRef.current) return;
      const target = targetOf(event.target);
      // Skip programmatic heading focus (h1/h2 tabindex=-1) so route transitions never echo Piper over V5 guide speech.
      if (target && !target.matches("h1[tabindex='-1'], h2[tabindex='-1']")) {
        playCue("select");
        announce(target, 20);
      }
    };

    // Arrow-key navigation across interactive buttons, links, cards, and choices
    const onArrowKey = (event: KeyboardEvent) => {
      if (!["ArrowRight", "ArrowLeft", "ArrowDown", "ArrowUp"].includes(event.key)) return;
      if (event.altKey || event.ctrlKey || event.metaKey) return;
      const activeEl = document.activeElement as HTMLElement | null;
      if (
        activeEl &&
        (activeEl.tagName === "TEXTAREA" ||
          (activeEl.tagName === "INPUT" && !["button", "submit", "radio", "checkbox"].includes((activeEl as HTMLInputElement).type)) ||
          activeEl.tagName === "SELECT" ||
          activeEl.isContentEditable)
      ) {
        return;
      }
      const allFocusables = Array.from(
        document.querySelectorAll<HTMLElement>(
          "button:not(:disabled), a[href]:not(.skip), [role='button']:not([aria-disabled='true']), [role='radio']:not([aria-disabled='true']), input[type='radio']:not(:disabled), [tabindex='0']"
        )
      ).filter(el => {
        if (el.closest("[aria-hidden='true'], [inert]")) return false;
        const rect = el.getBoundingClientRect();
        return rect.width > 0 && rect.height > 0;
      });
      const mainPreferred = allFocusables.filter(el => Boolean(el.closest("main .hub-list, main fieldset, main .clean-setup-card, main .clean-question-card")));
      const mainAll = allFocusables.filter(el => Boolean(el.closest("main")));
      const focusables = mainAll.length ? mainAll : allFocusables;
      if (!focusables.length) return;
      event.preventDefault();
      const forward = event.key === "ArrowRight" || event.key === "ArrowDown";
      const curIdx = activeEl ? focusables.indexOf(activeEl) : -1;
      let nextEl: HTMLElement;
      if (curIdx < 0) {
        const startList = mainPreferred.length ? mainPreferred : focusables;
        nextEl = forward ? startList[0] : startList[startList.length - 1];
      } else {
        const nextIdx = (curIdx + (forward ? 1 : -1) + focusables.length) % focusables.length;
        nextEl = focusables[nextIdx];
      }
      nextEl.focus({ preventScroll: false });
      nextEl.scrollIntoView({ block: "nearest", inline: "nearest" });
    };

    const announceMessage = (event: Event) => {
      if (contentActiveRef.current || guideActiveRef.current || micListeningRef.current) return;
      const value = (event as CustomEvent<{ text?: string }>).detail?.text;
      if (value && preferencesRef.current.pageAnnouncements && unlockedRef.current && enabledRef.current) {
        current.current = null;
        void say(value);
      }
    };

    const onMicListening = (event: Event) => {
      const active = Boolean((event as CustomEvent<{ active?: boolean }>).detail?.active);
      micListeningRef.current = active;
      if (active) {
        if (timer.current !== null) {
          window.clearTimeout(timer.current);
          timer.current = null;
        }
        current.current = null;
      }
    };

    const onContentPlayback = (event: Event) => {
      const detail = (event as CustomEvent<{ active?: boolean; source?: string }>).detail;
      if (detail?.source !== "content") return;
      const nextActive = Boolean(detail.active);
      contentActiveRef.current = nextActive;
      if (nextActive) {
        current.current = null;
        haltSpeech(false);
      }
    };

    const guideSpeak = (event: Event) => {
      const detail = (event as CustomEvent<{ text?: string; listenAfter?: boolean }>).detail;
      const value = detail?.text;
      if (value) {
        current.current = null;
        void say(
          value,
          true,
          detail.listenAfter
            ? () => window.dispatchEvent(new CustomEvent(GUIDE_SPEAK_FINISHED_EVENT))
            : undefined,
          true,
        );
      }
    };

    const touch = (event: TouchEvent) => {
      const point = event.touches[0];
      if (!point) return;
      const target = targetOf(document.elementFromPoint(point.clientX, point.clientY));
      if (touchSelected.current !== target) {
        touchSelected.current?.classList.remove("explore-selected");
        touchSelected.current = target;
        target?.classList.add("explore-selected");
      }
      announce(target, 0);
    };

    const leave = (event: PointerEvent | MouseEvent) => {
      if (guideActiveRef.current || micListeningRef.current || contentActiveRef.current) return;
      if (current.current && !(event.relatedTarget instanceof Node && current.current.contains(event.relatedTarget))) {
        current.current = null;
        stop();
      }
    };

    const click = (event: MouseEvent) => {
      const target = targetOf(event.target);
      if (!unlockedRef.current || !enabledRef.current) return;
      const readId = target?.dataset.exploreReadId;
      if (target && readId && preferencesRef.current.selectedContent) {
        event.preventDefault(); event.stopPropagation();
        stop();
        window.dispatchEvent(new CustomEvent(EXPLORE_READ_EVENT, { detail: { id: readId } }));
        setStatus("Seçili bölümün tamamı seslendiriliyor.");
      }
    };

    document.addEventListener("pointerover", over);
    document.addEventListener("mouseover", mouseOver);
    document.addEventListener("focusin", focus);
    document.addEventListener("keydown", onArrowKey);
    window.addEventListener(EXPLORE_ANNOUNCE_EVENT, announceMessage);
    window.addEventListener(GUIDE_SPEAK_EVENT, guideSpeak);
    window.addEventListener(GUIDE_STOP_EVENT, stop);
    window.addEventListener(TTS_PLAYBACK_EVENT, onContentPlayback);
    window.addEventListener(MIC_LISTENING_EVENT, onMicListening);
    document.addEventListener("touchstart", touch, { passive: true });
    document.addEventListener("touchmove", touch, { passive: true });
    document.addEventListener("pointerout", leave);
    document.addEventListener("mouseout", leave);
    document.addEventListener("click", click, true);

    return () => {
      document.removeEventListener("pointerover", over);
      document.removeEventListener("mouseover", mouseOver);
      document.removeEventListener("focusin", focus);
      document.removeEventListener("keydown", onArrowKey);
      window.removeEventListener(EXPLORE_ANNOUNCE_EVENT, announceMessage);
      window.removeEventListener(GUIDE_SPEAK_EVENT, guideSpeak);
      window.removeEventListener(GUIDE_STOP_EVENT, stop);
      window.removeEventListener(TTS_PLAYBACK_EVENT, onContentPlayback);
      window.removeEventListener(MIC_LISTENING_EVENT, onMicListening);
      document.removeEventListener("touchstart", touch);
      document.removeEventListener("touchmove", touch);
      document.removeEventListener("pointerout", leave);
      document.removeEventListener("mouseout", leave);
      document.removeEventListener("click", click, true);
      touchSelected.current?.classList.remove("explore-selected");
      touchSelected.current = null;
      speakRef.current = null;
      contentActiveRef.current = false;
      stop(); current.current = null;
    };
  }, [ensureUnlocked, routeKey]);

  return <span className="sr-only" role="status">{status}</span>;
}
