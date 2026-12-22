import { useEffect, useRef, useState } from "react";
import { playCue } from "./sound_cues";

type Recognition = {
  lang: string; continuous: boolean; interimResults: boolean; processLocally?: boolean;
  onresult: ((event: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onend: (() => void) | null; onerror: (() => void) | null;
  start: () => void; abort: () => void;
};
type RecognitionCtor = {
  new (): Recognition;
  available?: (options: { langs: string[]; processLocally: boolean; quality: "command" }) => Promise<string>;
};

export function LocalDictation({ onText, disabled = false }: { onText: (value: string) => void; disabled?: boolean }) {
  const [listening, setListening] = useState(false);
  const [status, setStatus] = useState("");
  const active = useRef(true);
  const recognition = useRef<Recognition | null>(null);
  useEffect(() => { active.current = true; return () => { active.current = false; recognition.current?.abort(); }; }, []);

  async function start() {
    if (listening) { recognition.current?.abort(); return; }
    const browser = window as Window & { SpeechRecognition?: RecognitionCtor; webkitSpeechRecognition?: RecognitionCtor };
    const Ctor = browser.SpeechRecognition ?? browser.webkitSpeechRecognition;
    if (!Ctor) { playCue("error"); setStatus("Bu tarayıcı konuşma tanımayı desteklemiyor; düşünceni yazabilirsin."); return; }
    const isElectron = /Electron\//i.test(navigator.userAgent) || Boolean((window as Window & { eristemDesktop?: unknown }).eristemDesktop);
    let preferLocal = false;
    if (!isElectron && Ctor.available) {
      try {
        const state = await Ctor.available({ langs: ["tr-TR"], processLocally: true, quality: "command" });
        if (!active.current) return;
        preferLocal = state === "available";
      } catch {
        if (!active.current) return;
      }
    }
    try {
      const session = new Ctor();
      session.lang = "tr-TR"; session.continuous = false; session.interimResults = false;
      if (preferLocal && "processLocally" in session) session.processLocally = true;
      session.onresult = event => {
        if (active.current) {
          const text = event.results[0]?.[0]?.transcript?.trim();
          if (text) {
            playCue("success");
            onText(text.slice(0, 1000));
            setStatus("Düşüncen kutuya yazıldı.");
          }
        }
      };
      session.onerror = () => { if (active.current) { playCue("error"); setStatus("Ses algılanamadı; tekrar deneyebilir veya yazabilirsin."); } };
      session.onend = () => { recognition.current = null; if (active.current) setListening(false); };
      recognition.current = session;
      session.start();
      setListening(true);
      playCue("mic_open");
      setStatus("Dinliyorum. Düşünceni söyle.");
    } catch { if (active.current) { setListening(false); playCue("error"); setStatus("Mikrofon başlatılamadı."); } }
  }
  return <div className="coach-form-actions">
    <button type="button" className={`quiet-button ${listening ? "is-listening" : ""}`} disabled={disabled} onClick={() => void start()}>
      <span aria-hidden="true">{listening ? "■" : "🎤"}</span> {listening ? "Dinlemeyi durdur" : "Düşüncemi konuşarak yaz"}
    </button>
    {status && <p role="status" className="status-banner">{status}</p>}
  </div>;
}
