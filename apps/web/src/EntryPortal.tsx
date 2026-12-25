import { useEffect, useRef } from "react";
import { ExploreSpeech } from "./ExploreSpeech";
import { VoiceCaneProvider, useVoiceCaneScreen } from "./VoiceCane";
import { normalizeVoiceText } from "./voice_commands";

function EntryPortalContent() {
  const entryLinkRef = useRef<HTMLAnchorElement | null>(null);

  useEffect(() => {
    entryLinkRef.current?.focus();
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key !== "Enter" || event.altKey || event.ctrlKey || event.metaKey) return;
      const active = document.activeElement as HTMLElement | null;
      if (active && (active.tagName === "INPUT" || active.tagName === "TEXTAREA" || active.tagName === "BUTTON")) {
        return;
      }
      event.preventDefault();
      window.location.assign("?mode=student");
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  useVoiceCaneScreen({
    screenId: "entry",
    arrivalMessage: "ErişSTEM'e hoş geldin. Başlamak için Enter tuşuna basabilir, ekrana dokunabilir veya başla diyebilirsin.",
    whereAmI: () =>
      "Şu anda ErişSTEM giriş ekranındasın. Tek tuşla öğrenci çalışma alanına geçebilirsin. Başla, denemeyi aç veya tarih kitabını aç diyebilirsin.",
    whatCanIDo: () => "Başla, denemeyi aç, tarih kitabını aç veya gelişimimi aç diyebilirsin.",
    examples: ["başla", "denemeyi aç", "tarih kitabını aç", "neredeyim"],
    available: ["enter_student", "start_exam", "open_exam", "open_bank", "open_history", "open_writing"],
    supportsFreeText: true,
    onFreeText: spoken => {
      const norm = normalizeVoiceText(spoken);
      if (/\b(?:başla|başlat|başlar|başlayalım|başladım|başta|başa|devam|giriş|gir|girelim|evet|tamam|olur|aç|öğrenci)\b/.test(norm)) {
        window.location.assign("?mode=student");
        return true;
      }
      if (/deneme|sınav/.test(norm)) {
        window.location.assign("?mode=student&view=exam");
        return true;
      }
      if (/banka|soru/.test(norm)) {
        window.location.assign("?mode=student&view=question-bank");
        return true;
      }
      if (/kitap|konu/.test(norm)) {
        window.location.assign("?mode=student&view=history");
        return true;
      }
      return false;
    },
    onCommand: command => {
      if (command.kind === "enter_student" || command.kind === "start_exam") {
        window.location.assign("?mode=student");
      } else if (command.kind === "open_exam") {
        window.location.assign("?mode=student&view=exam");
      } else if (command.kind === "open_bank") {
        window.location.assign("?mode=student&view=question-bank");
      } else if (command.kind === "open_history") {
        window.location.assign("?mode=student&view=history");
      } else if (command.kind === "open_writing") {
        window.location.assign("?mode=student&view=writing");
      }
    },
    onGlobalNavigate: target => {
      window.location.assign(target === "library" ? "?mode=student" : `?mode=student&view=${target}`);
    },
  });

  return (
    <>
      <a className="skip" href="#entry-main">Ana içeriğe geç</a>
      <main id="entry-main" className="studio-entry-viewport" aria-label="Öğrenci girişi">
        <a
          ref={entryLinkRef}
          className="studio-entry-hero"
          href="?mode=student"
          data-explore-summary="Öğrenci olarak devam et. Başlamak için tıkla veya Enter tuşuna bas."
        >
          <div className="studio-entry-badge" data-explore-skip="true">
            <span className="studio-dot" aria-hidden="true" />
            <span>ERİŞİLEBİLİR SESLİ ÖĞRENME STÜDYOSU</span>
          </div>
          <span className="studio-entry-brand" data-explore-skip="true">
            Eriş<span>STEM</span>
          </span>
          <h1>Öğrenci olarak devam et</h1>
          <p className="studio-entry-lead" data-explore-skip="true">
            Kaydırmasız sabit ekran, berrak tek-kanal sesli yönlendirme ve kişisel yapay zekâ tarih öğretmenin hazır.
          </p>
          <span className="studio-entry-cta">
            <span>Çalışma Alanını Aç</span>
            <kbd aria-hidden="true">Enter ↵</kbd>
          </span>
        </a>
      </main>
      <ExploreSpeech routeKey="entry" />
    </>
  );
}

export function EntryPortal() {
  return (
    <VoiceCaneProvider
      onNavigateGlobal={target => {
        window.location.assign(target === "library" ? "?mode=student" : `?mode=student&view=${target}`);
      }}
    >
      <EntryPortalContent />
    </VoiceCaneProvider>
  );
}

export function TeacherHome() {
  return (
    <>
      <header className="site-header">
        <div className="site-header-inner">
          <p className="brand">Eriş<span>STEM</span></p>
          <p className="site-header-context">Öğretmen çalışma alanı</p>
        </div>
      </header>
      <main className="entry-shell">
        <p className="eyebrow">ÖĞRETMEN</p>
        <h1>İçerik denetimi</h1>
        <p>Öğrenciye açılacak soruları ve MEB kitabındaki bilgi parçalarını buradan inceleyin.</p>
        <div className="entry-grid">
          <a className="entry-card entry-card-primary" href="?mode=question-bank-review">
            <strong>Soruları ve MEB kaynağını incele</strong>
            <span>İçe aktarılan soru bankasındaki soru metni, şıklar, cevap anahtarı ve kaynak bilgileri.</span>
            <span className="entry-action">İncelemeye başla →</span>
          </a>
          <a className="entry-card" href="/api/v1/review/ayt-history/">
            <strong>120 özgün AYT Tarih adayını karşılaştır</strong>
            <span>Öğrenciye gösterilecek özgün soru ile dayandığı MEB PDF kesitini yan yana incele.</span>
            <span className="entry-action">Aday incelemesini aç →</span>
          </a>
          <a className="entry-card" href="?mode=architecture-map">
            <strong>Mimari haritası</strong>
            <span>Kaynak ağacını, kanıt grafiğini, sürümleri ve retrieval kabul durumunu izle.</span>
            <span className="entry-action">Mimariyi aç →</span>
          </a>
          <a className="entry-card" href="?mode=rag-review">
            <strong>MEB kaynak parçalarını incele</strong>
            <span>PDF kırpımını açıp koç ve RAG için kullanılacak kısa kanıtları onayla.</span>
            <span className="entry-action">Kaynak incelemesini aç →</span>
          </a>
          <a className="entry-card" href="?mode=tutor-dataset-review">
            <strong>Tarih koçu eğitim örnekleri</strong>
            <span>120 soru ve altı öğrenci durumunu öğretmen ve agent rubriğiyle incele.</span>
            <span className="entry-action">Koçluk verisini aç →</span>
          </a>
          <a className="entry-card" href="?mode=yks-scope-review">
            <strong>YKS kapsamını seç</strong>
            <span>Resmî kitapçıklardan yalnız metadata etiketle; tek sınıf ve altı üniteyi ölçerek seç.</span>
            <span className="entry-action">Kapsam seçimini aç →</span>
          </a>
        </div>
        <details className="teacher-tools">
          <summary>Diğer öğretmen araçları</summary>
          <nav className="teacher-home-links" aria-label="Diğer öğretmen araçları">
            <a href="?mode=learning-review">Öğrenme içeriği</a>
            <a href="?mode=table-review">Tablolar</a>
            <a href="?mode=reviewer">Yayın kontrolü</a>
            <a href="?mode=benchmark">Ölçme ve anotasyon</a>
            <a href="?mode=teacher-editor">Belge düzenleme</a>
          </nav>
        </details>
      </main>
    </>
  );
}

export function PortalNav({ mode }: { mode: string }) {
  return (
    <nav className="portal-nav" aria-label="Alan değiştir">
      <a href="/">Ana giriş</a>
      <a aria-current={mode === "student" ? "page" : undefined} href="?mode=student">Öğrenci</a>
      <a aria-current={mode === "teacher" || mode === "question-bank-review" ? "page" : undefined} href="?mode=teacher">Öğretmen</a>
    </nav>
  );
}
