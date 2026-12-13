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
    title: "Dokuzuncu sınıf tarih kitabı",
    description: "Sayfaları ve bölümleri sesli dinle.",
    spokenLabel: "Dokuzuncu sınıf tarih kitabını aç",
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

export function StudentLibrary({ onNavigate }: { onNavigate: (view: "history" | "question-bank" | "writing" | "exam") => void }) {
  useVoiceCaneScreen({
    screenId: "student-hub",
    arrivalMessage: "Ana menüdesin. Tarih denemesi, soru bankası, tarih kitabı veya not alma açabilirsin.",
    whereAmI: () => "Ana menüdesin. Deneme, soru bankası, tarih kitabı veya not alma açabilirsin.",
    whatCanIDo: () => "Denemeyi aç, soru bankasını aç, tarih kitabını aç veya Braille ile yaz diyebilirsin.",
    examples: ["denemeyi aç", "soru bankasını aç", "tarih kitabını aç", "neredeyim"],
    available: ["open_exam", "open_bank", "open_history", "open_writing"],
    onCommand: command => {
      if (command.kind === "open_exam") onNavigate("exam");
      else if (command.kind === "open_bank") onNavigate("question-bank");
      else if (command.kind === "open_history") onNavigate("history");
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
