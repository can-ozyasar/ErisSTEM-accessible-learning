import { useCallback, useEffect, useRef } from "react";
import { useLearningSpeech } from "./useLearningSpeech";
import { useVoiceCaneScreen } from "./VoiceCane";
import { playCue } from "./sound_cues";

export function WritingSpace({
  writing,
  onWriting,
  onStatus,
  onBack,
}: {
  writing: string;
  onWriting: (text: string) => void;
  status: string;
  onStatus: (status: string) => void;
  onBack: () => void;
}) {
  const input = useRef<HTMLTextAreaElement>(null);
  const { speak, stop, status: speechStatus } = useLearningSpeech(1);

  const read = useCallback(() => {
    if (!writing.trim()) return;
    speak(writing.slice(0, 1500));
  }, [speak, writing]);

  useEffect(() => {
    const onShortcut = (event: KeyboardEvent) => {
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      const key = event.key.toLowerCase();
      if (key === "w") {
        event.preventDefault();
        input.current?.focus();
      } else if (key === "r") {
        event.preventDefault();
        read();
      } else if (key === "x") {
        event.preventDefault();
        stop();
      }
    };
    window.addEventListener("keydown", onShortcut);
    return () => window.removeEventListener("keydown", onShortcut);
  }, [read, stop]);

  useVoiceCaneScreen({
    screenId: "writing",
    arrivalMessage: "Not defterindesin. Yazı alanına geç, yazdığımı oku veya ana menüye dön diyebilirsin.",
    whereAmI: () =>
      `Şu anda sesli ve Braille not defteri ekranındasın. ${writing.length} karakter notun var. Yazı alanına geç, yazdığımı oku veya ana menüye dön diyebilirsin.`,
    whatCanIDo: () => "Yazı alanına geç, yazdığımı oku veya ana menüye dön diyebilirsin.",
    examples: ["yazı alanına geç", "yazdığımı oku", "ana menüye dön"],
    available: ["focus_writing", "read_written", "stop_audio", "back"],
    onCommand: command => {
      if (command.kind === "focus_writing") input.current?.focus();
      else if (command.kind === "read_written") read();
      else if (command.kind === "stop_audio") stop();
      else if (command.kind === "back") {
        stop();
        onBack();
      }
    },
  });

  return (
    <div className="studio-viewport">
      <a className="skip" href="#writing-main">Ana içeriğe geç</a>
      <header className="studio-topbar">
        <div className="studio-topbar-inner">
          <button
            type="button"
            className="studio-back-btn"
            onClick={() => {
              stop();
              onBack();
            }}
          >
            ← Ana menü
          </button>
          <h1 tabIndex={-1} className="studio-topbar-title">Sesli & Braille Not Defteri</h1>
          <span className="studio-topbar-hint" data-explore-skip="true">{writing.length} karakter</span>
        </div>
      </header>
      <main id="writing-main" className="studio-stage studio-writing-stage">
        <div className="studio-card studio-writing-card">
          <label className="sr-only" htmlFor="student-writing">Notların</label>
          <textarea
            id="student-writing"
            ref={input}
            className="studio-writing-area"
            lang="tr"
            inputMode="text"
            autoComplete="off"
            spellCheck={false}
            placeholder="Ders notunu buraya yaz veya Braille ekranıyla gir..."
            value={writing}
            onChange={event => onWriting(event.target.value)}
            maxLength={5000}
          />
          <div className="studio-action-dock">
            <button
              type="button"
              className="primary-action"
              disabled={!writing.trim()}
              onClick={() => (speechStatus ? stop() : read())}
            >
              {speechStatus ? "■ Sesi Durdur" : "▶ Yazdığımı Dinle"}
            </button>
            <button
              type="button"
              className="quiet-button"
              disabled={!writing}
              onClick={() => {
                void navigator.clipboard.writeText(writing).then(() => {
                  playCue("success");
                  onStatus("Not panoya kopyalandı.");
                });
              }}
            >
              Kopyala
            </button>
            <button
              type="button"
              className="danger-button"
              disabled={!writing}
              onClick={() => {
                if (window.confirm("Not silinsin mi?")) {
                  stop();
                  onWriting("");
                  input.current?.focus();
                }
              }}
            >
              Temizle
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}
