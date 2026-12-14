/** Gentle Web Audio API earcons for non-visual state confirmation. */

const SOUND_CUES_KEY = "eristem:sound-cues:v1";

export function isSoundCuesEnabled(): boolean {
  try {
    return window.localStorage.getItem(SOUND_CUES_KEY) !== "off";
  } catch {
    return true;
  }
}

export function setSoundCuesEnabled(enabled: boolean): void {
  try {
    window.localStorage.setItem(SOUND_CUES_KEY, enabled ? "on" : "off");
  } catch {
    /* private mode or storage disabled */
  }
}

export type CueKind = "mic_open" | "mic_close" | "success" | "reply" | "error" | "select";

let sharedCtx: AudioContext | null = null;

function getAudioContext(): AudioContext | null {
  if (typeof window === "undefined") return null;
  const Ctor = window.AudioContext ?? (window as Window & { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!Ctor) return null;
  if (!sharedCtx || sharedCtx.state === "closed") {
    sharedCtx = new Ctor();
  }
  if (sharedCtx.state === "suspended") {
    void sharedCtx.resume().catch(() => undefined);
  }
  return sharedCtx;
}

function playTone(ctx: AudioContext, freq: number, startOffset: number, duration: number, volume: number, type: OscillatorType = "sine") {
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  const t = ctx.currentTime + startOffset;
  osc.type = type;
  osc.frequency.setValueAtTime(freq, t);
  gain.gain.setValueAtTime(0.0001, t);
  gain.gain.exponentialRampToValueAtTime(volume, t + 0.015);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + duration);
  osc.connect(gain);
  gain.connect(ctx.destination);
  osc.start(t);
  osc.stop(t + duration + 0.02);
}

/** Play a brief, non-intrusive acoustic cue when audio cues are enabled. */
export function playCue(kind: CueKind): void {
  if (!isSoundCuesEnabled()) return;
  try {
    const ctx = getAudioContext();
    if (!ctx) return;
    if (kind === "mic_open") {
      playTone(ctx, 523.25, 0, 0.07, 0.13);
      playTone(ctx, 698.46, 0.06, 0.09, 0.14);
    } else if (kind === "mic_close") {
      playTone(ctx, 659.25, 0, 0.09, 0.16);
      playTone(ctx, 493.88, 0.08, 0.13, 0.16);
    } else if (kind === "success") {
      playTone(ctx, 587.33, 0, 0.09, 0.15);
      playTone(ctx, 880, 0.08, 0.14, 0.16);
    } else if (kind === "select") {
      playTone(ctx, 622.25, 0, 0.06, 0.10);
    } else if (kind === "reply") {
      playTone(ctx, 440, 0, 0.09, 0.14);
      playTone(ctx, 554.37, 0.09, 0.11, 0.15);
      playTone(ctx, 659.25, 0.19, 0.15, 0.14);
    } else if (kind === "error") {
      playTone(ctx, 293.66, 0, 0.12, 0.16, "triangle");
      playTone(ctx, 246.94, 0.12, 0.16, 0.16, "triangle");
    }
  } catch {
    /* ignore audio context errors */
  }
}
