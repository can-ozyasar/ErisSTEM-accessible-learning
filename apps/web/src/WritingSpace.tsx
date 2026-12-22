import { useCallback, useEffect, useRef } from "react";
import { useLearningSpeech } from "./useLearningSpeech";
import { useVoiceCaneScreen } from "./VoiceCane";
import { playCue } from "./sound_cues";

const QUICK_INSERTS = [
  { label: "• Madde", value: "• ", description: "Madde işareti ekle" },
  { label: "— Tire", value: "— ", description: "Konuşma çizgisi ekle" },
  { label: ":", value: ": ", description: "İki nokta ekle" },
  { label: "?", value: "? ", description: "Soru işareti ekle" },
  { label: "( )", value: "()", description: "Parantez ekle" },
  { label: "Tarih:", value: "Tarih: ", description: "Tarih başlığı ekle" },
] as const;

export function WritingSpace({ writing, onWriting, status, onStatus, onBack }: {
  writing: string; onWriting: (text: string) => void; status: string; onStatus: (status: string) => void; onBack: () => void;
}) {
  const input = useRef<HTMLTextAreaElement>(null);
  const { speak, stop, status: speechStatus } = useLearningSpeech(1);

  const read = useCallback(() => {
    if (!writing.trim()) { onStatus("Okunacak yazı yok."); return; }
    if (writing.length > 1200) { onStatus("Yazı uzun. Okunmasını istediğiniz bölümü seçip ekran okuyucunuzla dinleyin."); return; }
    speak(writing);
  }, [onStatus, speak, writing]);

  const insertSnippet = (snippet: string, description: string) => {
    const field = input.current;
    const start = field?.selectionStart ?? writing.length;
    const end = field?.selectionEnd ?? start;
    const next = `${writing.slice(0, start)}${snippet}${writing.slice(end)}`;
    onWriting(next.slice(0, 5000));
    playCue("select");
    onStatus(`${description} eklendi.`);
    window.requestAnimationFrame(() => {
      field?.focus();
      const cursor = Math.min(5000, start + (snippet === "()" ? 1 : snippet.length));
      field?.setSelectionRange(cursor, cursor);
    });
  };

  useEffect(() => {
    const onShortcut = (event: KeyboardEvent) => {
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      const key = event.key.toLowerCase();
      if (key === "w") { event.preventDefault(); input.current?.focus(); }
      else if (key === "r") { event.preventDefault(); read(); }
      else if (key === "x") { event.preventDefault(); stop(); }
    };
    window.addEventListener("keydown", onShortcut);
    return () => window.removeEventListener("keydown", onShortcut);
  }, [read, stop]);

  useVoiceCaneScreen({
    screenId: "writing",
    arrivalMessage: "Braille ile yazma alanı. Yazdığımı oku, yazı alanına geç veya ana menüye dön diyebilirsin.",
    whereAmI: () => `Şu anda Braille ile yazma sayfasındasın. Bu sayfa kısa ders notları yazıp sesli dinlemen içindir. Şu an ${writing.length} karakter notun var. Şunları diyebilirsin: yazı alanına geç, yazdığımı oku veya ana menüye dön.`,
    whatCanIDo: () => "Yazı alanına geç, yazdığımı oku veya ana menüye dön diyebilirsin.",
    examples: ["yazı alanına geç", "yazdığımı oku", "ana menüye dön"],
    available: ["focus_writing", "read_written", "stop_audio", "back"],
    onCommand: command => {
      if (command.kind === "focus_writing") input.current?.focus();
      else if (command.kind === "read_written") read();
      else if (command.kind === "stop_audio") stop();
      else if (command.kind === "back") { stop(); onBack(); }
    },
  });

  return <><a className="skip" href="#writing-main">Ana içeriğe geç</a><header><p className="brand">Eriş<span>STEM</span> · Yazma alanı</p></header><main id="writing-main" className="student-shell writing-shell"><button className="quiet-action" type="button" onClick={() => { stop(); onBack(); }}>← Ana menü</button><h1 tabIndex={-1}>Braille ile yaz</h1><p className="source-note">Metin alanına odaklanıp çift dokun; Braille girişi veya aşağıdaki özel tuşları kullanabilirsin.</p>

    <div className="writing-keys-bar" role="group" aria-label="Özel karakter ekle">
      {QUICK_INSERTS.map(item => <button key={item.label} type="button" aria-label={item.description} onClick={() => insertSnippet(item.value, item.description)}>{item.label}</button>)}
    </div>

    <label className="writing-label" htmlFor="student-writing">Yazın</label>
    <textarea id="student-writing" ref={input} lang="tr" inputMode="text" autoComplete="off" spellCheck={false} value={writing} onChange={event => onWriting(event.target.value)} maxLength={5000} />
    <p role="status" className="status-banner">{speechStatus || status}</p>
    <div className="student-actions">
      <button type="button" className="primary-action" onClick={read}>▶ Yazdığımı oku</button>
      <button type="button" className="quiet-button" disabled={!writing} onClick={() => { void navigator.clipboard.writeText(writing).then(() => { playCue("success"); onStatus("Yazı panoya kopyalandı."); }).catch(() => onStatus("Panoya kopyalanamadı.")); }}>Kopyala</button>
      {speechStatus && <button type="button" className="quiet-button" onClick={stop}>■ Durdur</button>}
      <details className="writing-danger"><summary>Yazıyı temizle</summary><button type="button" disabled={!writing} onClick={() => { if (window.confirm("Bu oturumdaki yazı silinsin mi?")) { onWriting(""); onStatus("Yazı temizlendi."); input.current?.focus(); } }}>Yazıyı sil</button></details>
    </div>
  </main></>;
}
