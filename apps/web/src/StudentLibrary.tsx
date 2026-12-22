import { useVoiceCaneScreen } from "./VoiceCane";

const DESTINATIONS = [
  {
    view: "exam" as const,
    title: "AYT Tarih denemesi",
    description: "Denemeler, çıkmış sorular ve tarama testlerini sesle çöz.",
    spokenLabel: "Tarih denemesi çöz",
    primary: true,
  },
  {
    view: "question-bank" as const,
    title: "Tarih soru bankası",
    description: "Konu seç, soruyu adım adım çöz ve koçla konuş.",
    spokenLabel: "Tarih soru bankasını aç",
    primary: false,
  },
  {
    view: "history" as const,
    title: "MEB Tarih Kitaplığı (9–12 & Özet)",
    description: "9, 10, 11, 12. sınıf MEB kitapları ve AYT özetlerini sürekli sesli akışla dinle, ara ve yer imi ekle.",
    spokenLabel: "MEB tarih kitaplığını aç",
    primary: false,
  },
  {
    view: "progress" as const,
    title: "Gelişimim ve Raporum",
    description: "Deneme başarın, hata defterin, sesli gelişim özetin ve kayıtlı yer imlerin.",
    spokenLabel: "Gelişimimi ve raporumu aç",
    primary: false,
  },
  {
    view: "writing" as const,
    title: "Braille ile yaz",
    description: "Kısa notunu taslakla ve dinle.",
    spokenLabel: "Braille ile not yaz",
    primary: false,
  },
] as const;

export function StudentLibrary({ onNavigate }: { onNavigate: (view: "history" | "question-bank" | "writing" | "exam" | "progress") => void }) {
  useVoiceCaneScreen({
    screenId: "student-hub",
    arrivalMessage: "Ana menüdesin. Tarih denemesi, soru bankası, MEB tarih kitaplığı, gelişim raporu veya Braille not alma açabilirsin.",
    whereAmI: () => "Şu anda ana menü sayfasındasın. Bu sayfa çalışmak istediğin bölümü seçmen içindir. Burada deneme çözebilir, soru bankasına girebilir, Millî Eğitim tarih kitaplarını dinleyebilir, gelişim raporuna bakabilir veya Braille ile not yazabilirsin. Şunları diyebilirsin: denemeyi aç, tarih kitabını aç, gelişimimi aç veya Braille ile yaz.",
    whatCanIDo: () => "Denemeyi aç, soru bankasını aç, tarih kitaplığını aç, gelişimimi aç veya Braille ile yaz diyebilirsin.",
    examples: ["denemeyi aç", "tarih kitabını aç", "gelişimimi aç", "neredeyim"],
    available: ["open_exam", "open_bank", "open_history", "open_progress", "open_writing"],
    onCommand: command => {
      if (command.kind === "open_exam") onNavigate("exam");
      else if (command.kind === "open_bank") onNavigate("question-bank");
      else if (command.kind === "open_history") onNavigate("history");
      else if (command.kind === "open_progress") onNavigate("progress");
      else if (command.kind === "open_writing") onNavigate("writing");
    },
  });

  return <>
    <a className="skip" href="#student-main">Ana içeriğe geç</a>
    <header className="site-header">
      <div className="site-header-inner">
        <p className="brand">Eriş<span>STEM</span></p>
        <p className="site-header-context">Öğrenci alanı</p>
      </div>
    </header>
    <main id="student-main" className="student-shell student-hub">
      <h1 tabIndex={-1}>Ne çalışmak istersin?</h1>

      <nav className="hub-list" aria-label="Çalışma alanları">
        {DESTINATIONS.map(item => (
          <button
            key={item.view}
            type="button"
            className={`hub-card ${item.primary ? "hub-card-primary" : ""}`}
            data-explore-summary={item.spokenLabel}
            onClick={() => onNavigate(item.view)}
          >
            <strong>{item.title}</strong>
            <span>{item.description}</span>
          </button>
        ))}
      </nav>
    </main>
  </>;
}
