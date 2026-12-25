import { useCallback, useEffect, useRef, useState } from "react";
import { claimAudioChannel, releaseAudioChannel, updateAudioCaption } from "./audio_arbiter";
import { fetchAudio } from "./audio_cache";
import { emitContentPlayback } from "./ExploreSpeech";

const API = import.meta.env.VITE_API_URL ?? "/api";
const MAX_CHUNK = 500;
type SpeechAsset = { urlPath: string; cacheKey: string; caption?: string };

function chunks(value: string): string[] {
  const words = value.replace(/\s+/g, " ").trim().split(" ");
  const result: string[] = [];
  let current = "";
  for (const word of words) {
    if (word.length > MAX_CHUNK) return [];
    if (current && `${current} ${word}`.length > MAX_CHUNK) {
      result.push(current);
      current = word;
    } else current = current ? `${current} ${word}` : word;
  }
  if (current) result.push(current);
  return result;
}

export function useLearningSpeech(rate: number) {
  const [status, setStatus] = useState("");
  const generation = useRef(0);
  const arbiterToken = useRef<number | null>(null);
  const audio = useRef<HTMLAudioElement | null>(null);
  const url = useRef<string | null>(null);
  const request = useRef<AbortController | null>(null);
  const playbackActive = useRef(false);

  const setPlayback = useCallback((active: boolean) => {
    if (playbackActive.current === active) return;
    playbackActive.current = active;
    emitContentPlayback(active);
  }, []);

  const cancelInternal = useCallback((releaseArbiter: boolean) => {
    generation.current += 1;
    request.current?.abort();
    request.current = null;
    audio.current?.pause();
    audio.current = null;
    if (url.current) URL.revokeObjectURL(url.current);
    url.current = null;
    if (releaseArbiter && arbiterToken.current !== null) {
      releaseAudioChannel(arbiterToken.current);
      arbiterToken.current = null;
    }
    setPlayback(false);
  }, [setPlayback]);

  const stop = useCallback(() => {
    cancelInternal(true);
    setStatus("");
  }, [cancelInternal]);

  useEffect(() => () => cancelInternal(true), [cancelInternal]);

  const speak = useCallback((value: string) => {
    cancelInternal(true);
    const parts = chunks(value);
    if (!parts.length) return;
    const claimed = claimAudioChannel("content", () => {
      cancelInternal(false);
      setStatus("");
    }, parts[0]);
    if (claimed === null) return;
    arbiterToken.current = claimed;
    setPlayback(true);
    setStatus("playing");
    const current = generation.current;

    const playPart = async (index: number): Promise<void> => {
      if (current !== generation.current || arbiterToken.current !== claimed || index >= parts.length) {
        if (current === generation.current) {
          if (arbiterToken.current === claimed) {
            releaseAudioChannel(claimed);
            arbiterToken.current = null;
          }
          setPlayback(false);
          setStatus("");
        }
        return;
      }
      updateAudioCaption(claimed, parts[index]);
      const controller = new AbortController();
      request.current = controller;
      try {
        const data = await fetchAudio(`interface:${parts[index]}`, `${API}/v1/student/interface-speech`, {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-Role": "student" },
          body: JSON.stringify({ text: parts[index] }),
          signal: controller.signal,
        });
        if (current !== generation.current || arbiterToken.current !== claimed) return;
        const nextUrl = URL.createObjectURL(new Blob([data.slice(0)], { type: "audio/wav" }));
        const nextAudio = new Audio(nextUrl);
        nextAudio.playbackRate = rate;
        url.current = nextUrl;
        audio.current = nextAudio;
        nextAudio.onended = () => {
          URL.revokeObjectURL(nextUrl);
          if (url.current === nextUrl) url.current = null;
          if (audio.current === nextAudio) audio.current = null;
          void playPart(index + 1);
        };
        nextAudio.onerror = () => {
          URL.revokeObjectURL(nextUrl);
          if (current === generation.current) {
            if (arbiterToken.current === claimed) {
              releaseAudioChannel(claimed);
              arbiterToken.current = null;
            }
            setPlayback(false);
            setStatus("");
          }
        };
        await nextAudio.play();
      } catch {
        if (current === generation.current && !controller.signal.aborted) {
          if (arbiterToken.current === claimed) {
            releaseAudioChannel(claimed);
            arbiterToken.current = null;
          }
          setPlayback(false);
          setStatus("");
        }
      }
    };
    void playPart(0);
  }, [cancelInternal, rate, setPlayback]);

  const speakUnits = useCallback((items: SpeechAsset[], onFinished?: () => void) => {
    cancelInternal(true);
    if (!items.length) return;
    const claimed = claimAudioChannel("content", () => {
      cancelInternal(false);
      setStatus("");
    }, items[0].caption ?? "");
    if (claimed === null) return;
    arbiterToken.current = claimed;
    setPlayback(true);
    setStatus("playing");
    const current = generation.current;

    const playUnit = (index: number) => {
      if (current !== generation.current || arbiterToken.current !== claimed) return;
      if (index >= items.length) {
        if (arbiterToken.current === claimed) {
          releaseAudioChannel(claimed);
          arbiterToken.current = null;
        }
        setPlayback(false);
        setStatus("");
        onFinished?.();
        return;
      }
      const item = items[index];
      if (item.caption) updateAudioCaption(claimed, item.caption);
      const controller = new AbortController();
      request.current = controller;
      void fetchAudio(item.cacheKey, item.urlPath, {
        headers: { "X-Role": "student" },
        signal: controller.signal,
      }).then(data => {
        if (current !== generation.current || arbiterToken.current !== claimed) return;
        const nextUrl = URL.createObjectURL(new Blob([data.slice(0)], { type: "audio/wav" }));
        const nextAudio = new Audio(nextUrl);
        url.current = nextUrl;
        audio.current = nextAudio;
        nextAudio.playbackRate = rate;
        const release = () => {
          URL.revokeObjectURL(nextUrl);
          if (url.current === nextUrl) url.current = null;
          if (audio.current === nextAudio) audio.current = null;
        };
        nextAudio.onended = () => {
          release();
          playUnit(index + 1);
        };
        nextAudio.onerror = () => {
          release();
          if (current === generation.current) {
            if (arbiterToken.current === claimed) {
              releaseAudioChannel(claimed);
              arbiterToken.current = null;
            }
            setPlayback(false);
            setStatus("");
          }
        };
        void nextAudio.play().catch(() => {
          release();
          if (current === generation.current) {
            if (arbiterToken.current === claimed) {
              releaseAudioChannel(claimed);
              arbiterToken.current = null;
            }
            setPlayback(false);
            setStatus("");
          }
        });
      }).catch(() => {
        if (current === generation.current && !controller.signal.aborted) {
          if (arbiterToken.current === claimed) {
            releaseAudioChannel(claimed);
            arbiterToken.current = null;
          }
          setPlayback(false);
          setStatus("");
        }
      });
    };
    playUnit(0);
  }, [cancelInternal, rate, setPlayback]);

  const speakUnit = useCallback((urlPath: string, cacheKey: string, onFinished?: () => void, caption?: string) => {
    speakUnits([{ urlPath, cacheKey, caption }], onFinished);
  }, [speakUnits]);

  return { speak, speakUnit, speakUnits, stop, status };
}
