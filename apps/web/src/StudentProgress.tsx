import { useCallback, useEffect, useRef, useState } from "react";
import { claimAudioChannel, releaseAudioChannel } from "./audio_arbiter";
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
  const [tab, setTab] = useState<"summary" | "mistakes" | "bookmarks">("summary");
  const [pageIdx, setPageIdx] = useState(0);
  const [bookmarks, setBookmarks] = useState<ReadingBookmark[]>(() => listBookmarks());
  const [speaking, setSpeaking] = useState(false);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const audioUrlRef = useRef<string | null>(null);
  const arbiterToken = useRef<number | null>(null);
  const readingStats = getReadingStats();
  const lastRead = loadLastPosition();

  const stopSpeechInternal = useCallback((releaseArbiter: boolean) => {
    audioRef.current?.pause();
    audioRef.current = null;
    if (audioUrlRef.current) URL.revokeObjectURL(audioUrlRef.current);
    audioUrlRef.current = null;
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    if (releaseArbiter && arbiterToken.current !== null) {
      releaseAudioChannel(arbiterToken.current);
      arbiterToken.current = null;
    }
    setSpeaking(false);
    emitContentPlayback(false);
  }, []);

  const stopSpeech = useCallback(() => stopSpeechInternal(true), [stopSpeechInternal]);

  useEffect(() => () => stopSpeechInternal(true), [stopSpeechInternal]);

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
        if (!controller.signal.aborted) setData(payload);
      })
      .catch(() => undefined);
    return () => controller.abort();
  }, [api]);

  const buildFullSpokenReport = useCallback(() => {
    const examPart = data?.spoken_summary ?? "Henüz tamamlanmış bir deneme kaydın bulunmuyor.";
    const bookPart =
      readingStats.totalPagesStudied > 0
        ? ` Millî Eğitim tarih kitaplarında ${readingStats.totalPagesStudied} farklı sayfa inceledin ve ${bookmarks.length} yer imi kaydettin.`
        : "";
    return examPart + bookPart;
  }, [bookmarks.length, data?.spoken_summary, readingStats.totalPagesStudied]);

  const speakSummary = useCallback(async () => {
    stopSpeech();
    const text = buildFullSpokenReport();
    const claimed = claimAudioChannel("content", () => stopSpeechInternal(false), text);
    if (claimed === null) return;
    arbiterToken.current = claimed;
    setSpeaking(true);
    emitContentPlayback(true);
    try {
      const response = await fetch(`${api}/v1/student/interface-speech`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Role": "student" },
        body: JSON.stringify({ text }),
      });
      if (response.ok && arbiterToken.current === claimed) {
        const url = URL.createObjectURL(await response.blob());
        audioUrlRef.current = url;
        const player = new Audio(url);
        audioRef.current = player;
        player.onended = () => {
          if (arbiterToken.current === claimed) {
            releaseAudioChannel(claimed);
            arbiterToken.current = null;
          }
          setSpeaking(false);
          emitContentPlayback(false);
        };
        player.onerror = () => {
          if (arbiterToken.current === claimed) {
            releaseAudioChannel(claimed);
            arbiterToken.current = null;
          }
          setSpeaking(false);
          emitContentPlayback(false);
        };
        await player.play();
        return;
      }
    } catch {
      // Fallback below
    }
    if ("speechSynthesis" in window && arbiterToken.current === claimed) {
      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = "tr-TR";
      utter.onend = () => {
        if (arbiterToken.current === claimed) {
          releaseAudioChannel(claimed);
          arbiterToken.current = null;
        }
        setSpeaking(false);
        emitContentPlayback(false);
      };
      window.speechSynthesis.speak(utter);
    } else {
      if (arbiterToken.current === claimed) {
        releaseAudioChannel(claimed);
        arbiterToken.current = null;
      }
      setSpeaking(false);
      emitContentPlayback(false);
    }
  }, [api, buildFullSpokenReport, stopSpeech, stopSpeechInternal]);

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
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [speakSummary, stopSpeech]);

  useVoiceCaneScreen({
    screenId: "student-progress",
    arrivalMessage: "Gelişim ve hata defteri ekranındasın. Özeti oku, denemeyi aç veya ana menüye dön diyebilirsin.",
    whereAmI: () =>
      "Şu anda gelişim ve hata defteri ekranındasın. Kaydırma yoktur; üstten Genel Özet, Hata Defteri ve Yer İmlerim sekmelerine geçebilirsin. Özeti oku, denemeyi aç veya ana menüye dön diyebilirsin.",
    whatCanIDo: () => "Özeti oku, durdur, denemeyi aç, tarih kitabını aç veya ana menüye dön diyebilirsin.",
    examples: ["özeti oku", "denemeyi aç", "tarih kitabını aç", "ana menü"],
    available: ["back", "stop_audio", "read_selected", "open_exam", "open_history"],
    onCommand: command => {
      if (command.kind === "read_selected") void speakSummary();
      else if (command.kind === "stop_audio") stopSpeech();
      else if (command.kind === "open_exam") {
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

  const mistakes = data?.mistake_notebook ?? [];
  const mistakesPerPage = 3;
  const visibleMistakes = mistakes.slice(pageIdx * mistakesPerPage, (pageIdx + 1) * mistakesPerPage);
  const bookmarksPerPage = 4;
  const visibleBookmarks = bookmarks.slice(pageIdx * bookmarksPerPage, (pageIdx + 1) * bookmarksPerPage);

  return (
    <div className="studio-viewport">
      <a className="skip" href="#progress-main">İçeriğe geç</a>
      <header className="studio-topbar">
        <div className="studio-topbar-inner">
          <button
            type="button"
            className="studio-back-btn"
            onClick={() => {
              stopSpeech();
              onBack();
            }}
          >
            ← Ana menü
          </button>
          <h1 tabIndex={-1} className="studio-topbar-title">Gelişimim ve Hata Defterim</h1>
          <div className="studio-topbar-actions" role="tablist" aria-label="Gelişim bölümleri">
            <button
              type="button"
              role="tab"
              aria-selected={tab === "summary"}
              className={tab === "summary" ? "primary-action studio-pill" : "quiet-button studio-pill"}
              onClick={() => {
                setTab("summary");
                setPageIdx(0);
              }}
            >
              Genel Özet
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={tab === "mistakes"}
              className={tab === "mistakes" ? "primary-action studio-pill" : "quiet-button studio-pill"}
              onClick={() => {
                setTab("mistakes");
                setPageIdx(0);
              }}
            >
              Hata Defteri ({mistakes.length})
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={tab === "bookmarks"}
              className={tab === "bookmarks" ? "primary-action studio-pill" : "quiet-button studio-pill"}
              onClick={() => {
                setTab("bookmarks");
                setPageIdx(0);
              }}
            >
              Yer İmlerim ({bookmarks.length})
            </button>
          </div>
        </div>
      </header>

      <main id="progress-main" className="studio-stage">
        {tab === "summary" && (
          <div className="studio-card studio-progress-card">
            <div className="studio-kpi-grid" aria-label="Genel istatistikler">
              <div className="studio-kpi-tile" data-explore-summary={`Tamamlanan deneme: ${data?.completed_exams ?? 0}`}>
                <strong>{data?.completed_exams ?? 0}</strong>
                <span>Tamamlanan Deneme</span>
              </div>
              <div className="studio-kpi-tile" data-explore-summary={`Genel başarı: yüzde ${data?.overall_accuracy_pct ?? 0}`}>
                <strong>%{data?.overall_accuracy_pct ?? 0}</strong>
                <span>Genel Başarı</span>
              </div>
              <div
                className="studio-kpi-tile"
                data-explore-summary={`${data?.total_correct ?? 0} doğru, toplam ${data?.total_questions ?? 0} soru`}
              >
                <strong>{data?.total_correct ?? 0} / {data?.total_questions ?? 0}</strong>
                <span>Doğru / Toplam Soru</span>
              </div>
              <div
                className="studio-kpi-tile"
                data-explore-summary={`İncelenen kitap sayfası: ${readingStats.totalPagesStudied}`}
              >
                <strong>{readingStats.totalPagesStudied}</strong>
                <span>İncelenen MEB Sayfası</span>
              </div>
            </div>

            <section
              className={`studio-summary-box ${speaking ? "is-speaking-highlight" : ""}`}
              data-explore-summary={buildFullSpokenReport()}
            >
              <h2 className="studio-subhead">Kişisel Çalışma Değerlendirmen</h2>
              <p>{buildFullSpokenReport()}</p>
            </section>

            <div className="studio-action-dock">
              <button
                type="button"
                className="primary-action"
                aria-keyshortcuts="Alt+R"
                onClick={() => (speaking ? stopSpeech() : void speakSummary())}
              >
                {speaking ? "■ Sesi Durdur" : "▶ Sesli Özeti Dinle"}
              </button>
              <button
                type="button"
                className="quiet-button"
                onClick={() => {
                  stopSpeech();
                  onOpenExam();
                }}
              >
                Yeni Deneme Çöz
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
                  Kitaba Devam Et ({lastRead.bookTitle} s.{lastRead.page})
                </button>
              )}
            </div>
          </div>
        )}

        {tab === "mistakes" && (
          <div className="studio-card studio-progress-card">
            {mistakes.length === 0 ? (
              <div className="studio-empty-center">
                <h2>Hata defterin tertemiz</h2>
                <p>Denemelerde yanlış veya boş bıraktığın sorular tekrar etmen için otomatik olarak buraya eklenir.</p>
              </div>
            ) : (
              <div className="studio-paginated-list">
                {visibleMistakes.map(item => (
                  <div key={item.question_id} className="studio-list-card">
                    <div>
                      <strong>{item.pack_title} · {item.topic}</strong>
                      <p>{item.question_preview}</p>
                    </div>
                    <button
                      type="button"
                      className="primary-action"
                      onClick={() => {
                        stopSpeech();
                        onOpenBook({ bookId: "inkilap-12", search: item.search_hint });
                      }}
                    >
                      MEB Kitabında Aç
                    </button>
                  </div>
                ))}
              </div>
            )}
            {mistakes.length > mistakesPerPage && (
              <div className="studio-action-dock">
                <button type="button" className="quiet-button" disabled={pageIdx === 0} onClick={() => setPageIdx(p => p - 1)}>
                  ← Önceki 3
                </button>
                <span data-explore-skip="true">
                  Sayfa {pageIdx + 1} / {Math.ceil(mistakes.length / mistakesPerPage)}
                </span>
                <button
                  type="button"
                  className="quiet-button"
                  disabled={(pageIdx + 1) * mistakesPerPage >= mistakes.length}
                  onClick={() => setPageIdx(p => p + 1)}
                >
                  Sonraki 3 →
                </button>
              </div>
            )}
          </div>
        )}

        {tab === "bookmarks" && (
          <div className="studio-card studio-progress-card">
            {bookmarks.length === 0 ? (
              <div className="studio-empty-center">
                <h2>Henüz kayıtlı yer imin yok</h2>
                <p>MEB Tarih Kitaplığında herhangi bir sayfadayken Yer İmi düğmesiyle veya Alt+B ile kaydedebilirsin.</p>
              </div>
            ) : (
              <div className="studio-paginated-list">
                {visibleBookmarks.map(bm => (
                  <div key={bm.id} className="studio-bookmark-row">
                    <button
                      type="button"
                      className="quiet-button"
                      onClick={() => {
                        stopSpeech();
                        onOpenBook({ bookId: bm.bookId, page: bm.page });
                      }}
                    >
                      <strong>{bm.bookTitle} · Sayfa {bm.page}:</strong> {bm.snippet}
                    </button>
                    <button
                      type="button"
                      className="danger-button"
                      aria-label={`${bm.bookTitle} sayfa ${bm.page} yer imini sil`}
                      onClick={() => setBookmarks(removeBookmark(bm.id))}
                    >
                      Sil
                    </button>
                  </div>
                ))}
              </div>
            )}
            {bookmarks.length > bookmarksPerPage && (
              <div className="studio-action-dock">
                <button type="button" className="quiet-button" disabled={pageIdx === 0} onClick={() => setPageIdx(p => p - 1)}>
                  ← Önceki
                </button>
                <span data-explore-skip="true">
                  Sayfa {pageIdx + 1} / {Math.ceil(bookmarks.length / bookmarksPerPage)}
                </span>
                <button
                  type="button"
                  className="quiet-button"
                  disabled={(pageIdx + 1) * bookmarksPerPage >= bookmarks.length}
                  onClick={() => setPageIdx(p => p + 1)}
                >
                  Sonraki →
                </button>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
