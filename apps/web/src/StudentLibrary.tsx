import { useEffect } from "react";
import { useVoiceCaneScreen } from "./VoiceCane";

const DESTINATIONS = [
  {
    num: 1,
    position: "Sol Üst · 1",
    view: "exam" as const,
    title: "AYT Tarih Denemesi",
    description: "Denemeler, çıkmış sorular ve yapay zekâ tarih öğretmeni",
    spokenLabel: "1 numara, sol üst: AYT Tarih Denemesi çöz",
    primary: true,
  },
  {
    num: 2,
    position: "Sağ Üst · 2",
    view: "history" as const,
    title: "MEB Tarih Kitaplığı",
    description: "9–12. sınıf ders kitaplarını ve özetleri sesli dinle",
    spokenLabel: "2 numara, sağ üst: Millî Eğitim Tarih Kitaplığını aç",
    primary: false,
  },
  {
    num: 3,
    position: "Sol Alt · 3",
    view: "progress" as const,
    title: "Gelişimim ve Hata Defterim",
    description: "Sesli başarı özetin, yanlışların ve yer imlerin",
    spokenLabel: "3 numara, sol alt: Gelişimimi ve hata defterimi aç",
    primary: false,
  },
  {
    num: 4,
    position: "Sağ Alt · 4",
    view: "writing" as const,
    title: "Sesli & Braille Not Defteri",
    description: "Kısa ders notlarını yaz ve sesli dinle",
    spokenLabel: "4 numara, sağ alt: Sesli ve Braille not defterini aç",
    primary: false,
  },
] as const;

export function StudentLibrary({
  onNavigate,
}: {
  onNavigate: (view: "history" | "question-bank" | "writing" | "exam" | "progress") => void;
}) {
  useEffect(() => {
    const onNumberKey = (event: KeyboardEvent) => {
      if (event.altKey || event.ctrlKey || event.metaKey) return;
      const active = document.activeElement;
      if (active instanceof HTMLInputElement || active instanceof HTMLTextAreaElement || active instanceof HTMLSelectElement) {
        return;
      }
      const idx = ["1", "2", "3", "4"].indexOf(event.key);
      if (idx >= 0 && DESTINATIONS[idx]) {
        event.preventDefault();
        onNavigate(DESTINATIONS[idx].view);
      }
    };
    window.addEventListener("keydown", onNumberKey);
    return () => window.removeEventListener("keydown", onNumberKey);
  }, [onNavigate]);

  useVoiceCaneScreen({
    screenId: "student-hub",
    arrivalMessage:
      "Ana menüdesin. Ekranda kaydırmasız dört sabit köşe var: 1 Tarih Denemesi, 2 Tarih Kitaplığı, 3 Gelişimim, 4 Not Defteri.",
    whereAmI: () =>
      "Şu anda ana menüdesin. Sayfada kaydırma yoktur; dört ana bölüm ekranın dört köşesindedir. 1 veya sol üst Tarih Denemesi, 2 veya sağ üst Millî Eğitim Tarih Kitaplığı, 3 veya sol alt Gelişimim, 4 veya sağ alt Not Defteri. Numaraya basabilir veya denemeyi aç, tarih kitabını aç diyebilirsin.",
    whatCanIDo: () =>
      "1 ile 4 arası tuşa basabilir ya da denemeyi aç, tarih kitabını aç, gelişimimi aç veya not defterini aç diyebilirsin.",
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

  return (
    <div className="studio-viewport">
      <a className="skip" href="#student-main">Ana içeriğe geç</a>
      <header className="studio-topbar">
        <div className="studio-topbar-inner">
          <p className="brand" data-explore-skip="true">Eriş<span>STEM</span></p>
          <h1 tabIndex={-1} className="studio-topbar-title">Ne çalışmak istersin?</h1>
          <span className="studio-topbar-hint" data-explore-skip="true">1–4 tuşları · Sabit 4 Köşe</span>
        </div>
      </header>
      <main id="student-main" className="studio-stage">
        <nav className="quadrant-grid hub-list" aria-label="Çalışma alanları">
          {DESTINATIONS.map(item => (
            <button
              key={item.view}
              type="button"
              className={`quadrant-card ${item.primary ? "quadrant-card-primary" : ""}`}
              data-explore-summary={item.spokenLabel}
              onClick={() => onNavigate(item.view)}
            >
              <div className="quadrant-card-top" data-explore-skip="true">
                <span className="quadrant-num">{item.num}</span>
                <span className="quadrant-pos">{item.position}</span>
              </div>
              <strong className="quadrant-title">{item.title}</strong>
              <span className="quadrant-desc">{item.description}</span>
            </button>
          ))}
        </nav>
      </main>
    </div>
  );
}
