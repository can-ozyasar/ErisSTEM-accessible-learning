/**
 * Global Single-Channel Audio Arbiter & Live Caption Broadcaster.
 *
 * Guarantees that at most ONE voice ever speaks at a time across the entire application:
 * - "content" (questions, choices, AI teacher replies, MEB book narration, progress report)
 *   and "guide" (VoiceCane navigation prompts) immediately preempt any prior audio and
 *   LOCK OUT low-priority hover/focus "explore" readouts while playing (plus a 400ms calm
 *   tail window so moving the cursor as speech ends never causes a collision).
 * - "explore" (mouse hover / keyboard focus) only plays when no primary audio or microphone
 *   is active, and cleanly cancels any prior hover readout before speaking the new target.
 * - Broadcasts live spoken text over `AUDIO_CAPTION_EVENT` for deaf / hard-of-hearing &
 *   cognitive-focus Live Captions.
 */

export type AudioChannelKind = "content" | "guide" | "explore";

export type AudioCaptionDetail = {
  active: boolean;
  kind: AudioChannelKind | null;
  text: string;
};

export const AUDIO_CAPTION_EVENT = "eristem:audio-caption";

let currentToken = 0;
let activeKind: AudioChannelKind | null = null;
let activeStop: (() => void) | null = null;
let micActive = false;
let lastPrimaryEndedAt = 0;

const PRIMARY_COOLDOWN_MS = 400;

function emitCaption(detail: AudioCaptionDetail) {
  if (typeof window === "undefined") return;
  window.dispatchEvent(new CustomEvent<AudioCaptionDetail>(AUDIO_CAPTION_EVENT, { detail }));
}

export function isPrimaryAudioBusy(): boolean {
  if (micActive) return true;
  if (activeKind === "content" || activeKind === "guide") return true;
  return Date.now() - lastPrimaryEndedAt < PRIMARY_COOLDOWN_MS;
}

export function claimAudioChannel(
  kind: AudioChannelKind,
  stopCallback: () => void,
  captionText = "",
): number | null {
  if (kind === "explore" && isPrimaryAudioBusy()) {
    return null;
  }

  // Preempt any currently playing audio cleanly before starting the new channel
  const prevStop = activeStop;
  const prevKind = activeKind;
  activeStop = null;
  activeKind = null;
  if (prevStop) {
    try {
      prevStop();
    } catch {
      /* ignore already-stopped player */
    }
  }
  if (typeof window !== "undefined" && "speechSynthesis" in window) {
    try {
      window.speechSynthesis.cancel();
    } catch {
      /* ignore */
    }
  }
  if (prevKind === "content" || prevKind === "guide") {
    lastPrimaryEndedAt = Date.now();
  }

  currentToken += 1;
  const token = currentToken;
  activeKind = kind;
  activeStop = stopCallback;
  emitCaption({ active: true, kind, text: captionText.trim() });
  return token;
}

export function updateAudioCaption(token: number, captionText: string) {
  if (token !== currentToken || !activeKind) return;
  emitCaption({ active: true, kind: activeKind, text: captionText.trim() });
}

export function releaseAudioChannel(token: number) {
  if (token !== currentToken) return;
  if (activeKind === "content" || activeKind === "guide") {
    lastPrimaryEndedAt = Date.now();
  }
  activeKind = null;
  activeStop = null;
  emitCaption({ active: false, kind: null, text: "" });
}

export function stopAllAudioChannels() {
  const prevStop = activeStop;
  activeKind = null;
  activeStop = null;
  currentToken += 1;
  if (prevStop) {
    try {
      prevStop();
    } catch {
      /* ignore */
    }
  }
  if (typeof window !== "undefined" && "speechSynthesis" in window) {
    try {
      window.speechSynthesis.cancel();
    } catch {
      /* ignore */
    }
  }
  emitCaption({ active: false, kind: null, text: "" });
}

export function setArbiterMicListening(listening: boolean) {
  micActive = listening;
  if (listening) {
    stopAllAudioChannels();
  }
}
