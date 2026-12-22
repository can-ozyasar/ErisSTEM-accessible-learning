import { useCallback, useEffect, useRef, useState } from "react";
import { emitContentPlayback } from "./ExploreSpeech";
import { useVoiceCaneScreen } from "./VoiceCane";
import {
  getReadingStats,
  listBookmarks,
  loadLastPosition,
  removeBookmark,
  type ReadingBookmark,
} from "./reading_bookmarks";

type PackStat = {
  pack_id: string;
  title: string;
  attempts: number;
  total: number;
  correct: number;
  wrong: number;
  blank: number;
  accuracy_pct: number;
  level: "Güçlü" | "Gelişiyor" | "Tekrar Gerekli";
};

type RecentSession = {
  exam_id: string;
  pack_id: string;
  pack_title: string;
  finished_at: number;
  total: number;
  correct: number;
  wrong: number;
  blank: number;
  accuracy_pct: number;
};

type MistakeItem = {
  question_id: string;
  pack_id: string;
  pack_title: string;
  topic: string;
  question_preview: string;
  miss_count: number;
  was_blank: boolean;
  search_hint: string;
};

type ProgressPayload = {
  completed_exams: number;
  active_exams: number;
  total_questions: number;
  total_answered: number;
  total_correct: number;
  total_wrong: number;
  total_blank: number;
  overall_accuracy_pct: number;
  pack_stats: PackStat[];
  recent_sessions: RecentSession[];
  mistake_notebook: MistakeItem[];
  spoken_summary: string;
};

export function StudentProgress({
  api,
  onBack,
  onOpenExam,
  onOpenBook,
}: {
  api: string;
  onBack: () => void;
  onOpenExam: () => void;
  onOpenBook: (opts?: { bookId?: string; page?: number; search?: string }) => void;
}) {
  const [data, setData] = useState<ProgressPayload | null>(null);
  const [status, setStatus] = useState("Gelişim raporun yükleniyor.");
  const [bookmarks, setBookmarks] = useState<ReadingBookmark[]>(() => listBookmarks());
  const [speaking, setSpeaking] = useState(false);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const audioUrlRef = useRef<string | null>(null);
  const readingStats = getReadingStats();
  const lastRead = loadLastPosition();

  const stopSpeech = useCallback(() => {
    audioRef.current?.pause();
    audioRef.current = null;
    if (audioUrlRef.current) URL.revokeObjectURL(audioUrlRef.current);
    audioUrlRef.current = null;
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    setSpeaking(false);
    emitContentPlayback(false);
  }, []);

  useEffect(() => () => stopSpeech(), [stopSpeech]);

  useEffect(() => {
    const controller = new AbortController();
    void fetch(`${api}/v1/student/exams/progress`, {
      headers: { "X-Role": "student" },
      signal: controller.signal,
    })
      .then(r => {
        if (!r.ok) throw Error();
        return r.json() as Promise<ProgressPayload>;
      })
      .then(payload => {
        if (controller.signal.aborted) return;
        setData(payload);
        setStatus("Gelişim raporun hazır. Sesli özet için Alt+R tuşuna basabilir veya özeti oku diyebilirsin.");
      })
      .catch(() => {
        if (!controller.signal.aborted) setStatus("Gelişim verileri yüklenemedi.");
      });
    return () => controller.abort();
  }, [api]);

  const buildFullSpokenReport = useCallback(() => {
    const examPart = data?.spoken_summary ?? "Deneme verisi henüz yüklenmedi.";
    const bookPart =
      readingStats.totalPagesStudied > 0
        ? ` MEB tarih kitaplarında şimdiye kadar ${readingStats.totalPagesStudied} farklı sayfa inceledin ve ${bookmarks.length} yer imi kaydettin.`
        : " Henüz MEB kitaplığında okuma kaydın yok.";
    return examPart + bookPart;
  }, [bookmarks.length, data?.spoken_summary, readingStats.totalPagesStudied]);

  const speakSummary = useCallback(async () => {
    stopSpeech();
    const text = buildFullSpokenReport();
    setSpeaking(true);
    emitContentPlayback(true);
    setStatus("Gelişim özetin seslendiriliyor.");
    try {
      const response = await fetch(`${api}/v1/student/interface-speech`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Role": "student" },
        body: JSON.stringify({ text }),
      });
      if (response.ok) {
        const url = URL.createObjectURL(await response.blob());
        audioUrlRef.current = url;
        const player = new Audio(url);
        audioRef.current = player;
        player.onended = () => {
          setSpeaking(false);
          emitContentPlayback(false);
          setStatus("Gelişim özeti okundu.");
        };
        player.onerror = () => {
          setSpeaking(false);
          emitContentPlayback(false);
        };
        await player.play();
        return;
      }
    } catch {
      // Fallback to browser TTS below
    }
    if ("speechSynthesis" in window) {
      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = "tr-TR";
      utter.onend = () => {
        setSpeaking(false);
        emitContentPlayback(false);
        setStatus("Gelişim özeti okundu.");
      };
      window.speechSynthesis.speak(utter);
    } else {
      setSpeaking(false);
      emitContentPlayback(false);
      setStatus("Ses motoru kullanılamadı; metin ekran okuyucuya açık.");
    }
  }, [api, buildFullSpokenReport, stopSpeech]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      const k = event.key.toLowerCase();
      if (k === "r") {
        event.preventDefault();
        void speakSummary();
      } else if (k === "x") {
        event.preventDefault();
        stopSpeech();
        setStatus("Ses durduruldu.");
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [speakSummary, stopSpeech]);

  useVoiceCaneScreen({
    screenId: "student-progress",
    arrivalMessage: "Gelişim ve rapor ekranındasın. Sesli özet için özeti oku, denemeye dönmek için denemeyi aç diyebilirsin.",
    whereAmI: () => "Şu anda gelişim ve rapor sayfasındasın. Bu sayfa deneme başarını, hata defterini ve kayıtlı yer imlerini takip etmen içindir. Şunları diyebilirsin: özeti oku, denemeyi aç, tarih kitabını aç veya ana menüye dön.",
    whatCanIDo: () => "Özeti oku, durdur, denemeyi aç, tarih kitabını aç veya ana menüye dön diyebilirsin.",
    examples: ["özeti oku", "denemeyi aç", "tarih kitabını aç", "ana menü"],
    available: ["back", "stop_audio", "read_selected", "open_exam", "open_history"],
    onCommand: command => {
      if (command.kind === "read_selected") void speakSummary();
      else if (command.kind === "stop_audio") {
        stopSpeech();
        setStatus("Ses durduruldu.");
      } else if (command.kind === "open_exam") {
        stopSpeech();
        onOpenExam();
      } else if (command.kind === "open_history") {
        stopSpeech();
        onOpenBook();
      } else if (command.kind === "back") {
        stopSpeech();
        onBack();
      }
    },
  });

  const formatDate = (ts: number) => {
    try {
      return new Date(ts * 1000).toLocaleString("tr-TR", {
        day: "2-digit",
        month: "short",
        hour: "2-digit",
        minute: "2-digit",
      });
    } catch {
      return "";
    }
  };

  return (
    <>
      <a className="skip" href="#progress-main">
        İçeriğe geç
      </a>
      <header className="site-header">
        <div className="site-header-inner">
          <p className="brand">
            Eriş<span>STEM</span>
          </p>
          <p className="site-header-context">Öğrenci gelişimi ve rapor</p>
        </div>
      </header>
      <main id="progress-main" className="student-shell" style={{ maxWidth: 960, margin: "0 auto", padding: "16px 20px 48px" }}>
        <button
          type="button"
          className="quiet-action"
          onClick={() => {
            stopSpeech();
            onBack();
          }}
        >
          ← Ana menü
        </button>

        <h1 tabIndex={-1}>Gelişimim ve Çalışma Raporum</h1>
        <p className="status-banner" role="status">
          {status}
        </p>

        {/* Sesli Özet Çubuğu */}
        <div className="audio-toggle-row" style={{ flexWrap: "wrap", gap: 8, marginBottom: 18 }}>
          <button type="button" className="primary-action" aria-keyshortcuts="Alt+R" onClick={() => void speakSummary()}>
            🔊 Sesli gelişim özetini dinle
          </button>
          {speaking && (
            <button
              type="button"
              className="quiet-button"
              aria-keyshortcuts="Alt+X"
              onClick={() => {
                stopSpeech();
                setStatus("Ses durduruldu.");
              }}
            >
              ■ Durdur
            </button>
          )}
          <button
            type="button"
            className="quiet-button"
            onClick={() => {
              stopSpeech();
              onOpenExam();
            }}
          >
            Yeni deneme çöz
          </button>
          {lastRead && (
            <button
              type="button"
              className="quiet-button"
              onClick={() => {
                stopSpeech();
                onOpenBook({ bookId: lastRead.bookId, page: lastRead.page });
              }}
            >
              📖 Kaldığın yerden devam et ({lastRead.bookTitle} s.{lastRead.page})
            </button>
          )}
        </div>

        {/* Özet Kartlar */}
        <section aria-label="Genel istatistikler" className="review-stats" style={{ marginBottom: 22 }}>
          <div>
            <strong>{data?.completed_exams ?? 0}</strong>
            <span>Tamamlanan deneme</span>
          </div>
          <div>
            <strong>%{data?.overall_accuracy_pct ?? 0}</strong>
            <span>Genel başarı</span>
          </div>
          <div>
            <strong>
              {data?.total_correct ?? 0} / {data?.total_questions ?? 0}
            </strong>
            <span>Doğru / Toplam soru</span>
          </div>
          <div>
            <strong>{readingStats.totalPagesStudied}</strong>
            <span>İncelenen MEB sayfası</span>
          </div>
          <div>
            <strong>{bookmarks.length}</strong>
            <span>Sesli yer imi</span>
          </div>
        </section>

        {/* Kişisel Sesli Özet Metni */}
        {data && (
          <section
            aria-labelledby="spoken-summary-heading"
            style={{
              padding: 16,
              borderRadius: 12,
              border: "1px solid var(--border, #cbd5e1)",
              marginBottom: 22,
            }}
          >
            <h2 id="spoken-summary-heading" style={{ marginTop: 0 }}>
              Kısa değerlendirme
            </h2>
            <p style={{ margin: 0, lineHeight: 1.6 }}>{buildFullSpokenReport()}</p>
          </section>
        )}

        {/* Deneme & Konu Performans Haritası */}
        <section aria-labelledby="pack-stats-heading" style={{ marginBottom: 24 }}>
          <h2 id="pack-stats-heading">Deneme ve Konu Performansı</h2>
          {!data || data.pack_stats.length === 0 ? (
            <p className="source-note">
              Henüz tamamlanmış deneme kaydı yok. İlk denemeni tamamladığında her denemenin başarı yüzdesi ve tekrar önerisi burada görünecek.
            </p>
          ) : (
            <ul style={{ listStyle: "none", padding: 0, margin: 0, display: "grid", gap: 12 }}>
              {data.pack_stats.map(stat => (
                <li
                  key={stat.pack_id}
                  style={{
                    padding: 14,
                    borderRadius: 10,
                    border: "1px solid var(--border, #cbd5e1)",
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8, marginBottom: 6 }}>
                    <strong>{stat.title}</strong>
                    <span>
                      %{stat.accuracy_pct} · {stat.level} ({stat.correct} doğru, {stat.wrong} yanlış, {stat.blank} boş)
                    </span>
                  </div>
                  <div
                    role="progressbar"
                    aria-label={`${stat.title} başarı oranı`}
                    aria-valuenow={stat.accuracy_pct}
                    aria-valuemin={0}
                    aria-valuemax={100}
                    style={{
                      height: 10,
                      borderRadius: 999,
                      background: "rgba(148,163,184,0.28)",
                      overflow: "hidden",
                    }}
                  >
                    <div
                      style={{
                        width: `${stat.accuracy_pct}%`,
                        height: "100%",
                        background: stat.accuracy_pct >= 80 ? "#16a34a" : stat.accuracy_pct >= 55 ? "#d97706" : "#dc2626",
                      }}
                    />
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Hata Defteri / Tekrar Edilmesi Gereken Sorular */}
        <section aria-labelledby="mistakes-heading" style={{ marginBottom: 24 }}>
          <h2 id="mistakes-heading">Hata Defteri — Tekrar Edilecek Sorular ({data?.mistake_notebook.length ?? 0})</h2>
          {!data || data.mistake_notebook.length === 0 ? (
            <p className="source-note">Şu anda hata defterinde bekleyen yanlış veya boş soru yok.</p>
          ) : (
            <ul style={{ listStyle: "none", padding: 0, margin: 0, display: "grid", gap: 10 }}>
              {data.mistake_notebook.map(item => (
                <li
                  key={item.question_id}
                  style={{
                    padding: 14,
                    borderRadius: 10,
                    border: "1px solid var(--border, #cbd5e1)",
                    display: "grid",
                    gap: 8,
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 6 }}>
                    <strong>
                      {item.pack_title} · {item.topic}
                    </strong>
                    <span className="source-note">
                      {item.was_blank ? "Boş bırakıldı" : `${item.miss_count} kez yanlış`}
                    </span>
                  </div>
                  <p style={{ margin: 0 }}>{item.question_preview}</p>
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    <button
                      type="button"
                      className="quiet-button"
                      onClick={() => {
                        stopSpeech();
                        onOpenBook({ bookId: "inkilap-12", search: item.search_hint });
                      }}
                    >
                      MEB kitabında bu konuyu ara
                    </button>
                    <button
                      type="button"
                      className="quiet-button"
                      onClick={() => {
                        stopSpeech();
                        onOpenExam();
                      }}
                    >
                      Denemede tekrar çöz
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Kayıtlı MEB Yer İmleri */}
        <section aria-labelledby="bookmarks-heading" style={{ marginBottom: 24 }}>
          <h2 id="bookmarks-heading">Sesli Yer İmlerim ({bookmarks.length})</h2>
          {bookmarks.length === 0 ? (
            <p className="source-note">
              MEB Tarih Kitaplığı’nda herhangi bir sayfada Alt+B tuşuna basarak veya "yer imi ekle" diyerek yer imi kaydedebilirsin.
            </p>
          ) : (
            <ul style={{ listStyle: "none", padding: 0, margin: 0, display: "grid", gap: 8 }}>
              {bookmarks.map(bm => (
                <li
                  key={bm.id}
                  style={{
                    padding: 12,
                    borderRadius: 10,
                    border: "1px solid var(--border, #cbd5e1)",
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    flexWrap: "wrap",
                    gap: 8,
                  }}
                >
                  <button
                    type="button"
                    className="quiet-button"
                    onClick={() => {
                      stopSpeech();
                      onOpenBook({ bookId: bm.bookId, page: bm.page });
                    }}
                  >
                    <strong>
                      {bm.bookTitle} · Sayfa {bm.page}:
                    </strong>{" "}
                    {bm.snippet}
                  </button>
                  <button
                    type="button"
                    className="quiet-action"
                    aria-label={`${bm.bookTitle} sayfa ${bm.page} yer imini sil`}
                    onClick={() => setBookmarks(removeBookmark(bm.id))}
                  >
                    Sil
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Son Deneme Oturumları */}
        {data && data.recent_sessions.length > 0 && (
          <section aria-labelledby="recent-sessions-heading" style={{ marginBottom: 24 }}>
            <h2 id="recent-sessions-heading">Son Deneme Oturumların</h2>
            <ol style={{ paddingLeft: 20, display: "grid", gap: 6 }}>
              {data.recent_sessions.map(s => (
                <li key={s.exam_id}>
                  <strong>{s.pack_title}</strong> ({formatDate(s.finished_at)}): %{s.accuracy_pct} başarı — {s.correct} doğru, {s.wrong} yanlış, {s.blank} boş.
                </li>
              ))}
            </ol>
          </section>
        )}

        {/* Görme Engelli Öğrenciler İçin Hızlı Kısayol Özeti */}
        <details className="compact-disclosure">
          <summary>Klavye ve sesli çalışma kısayolları</summary>
          <ul style={{ marginTop: 8, lineHeight: 1.7 }}>
            <li>
              <strong>Alt + R:</strong> Gelişim özetini veya kitapta seçili bölümü seslendirir.
            </li>
            <li>
              <strong>Alt + A:</strong> MEB kitabında sayfayı baştan sona sürekli sesli kitap akışıyla okur.
            </li>
            <li>
              <strong>Alt + B:</strong> Bulunduğun MEB kitabındaki sayfaya sesli yer imi ekler.
            </li>
            <li>
              <strong>Alt + X:</strong> Aktif seslendirmeyi anında durdurur.
            </li>
            <li>
              <strong>Alt + Sol / Sağ ok:</strong> Önceki veya sonraki MEB kitabına / sayfaya geçer.
            </li>
          </ul>
        </details>
      </main>
    </>
  );
}
