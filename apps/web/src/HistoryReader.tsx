import { useCallback, useEffect, useRef, useState } from "react";
import { emitContentPlayback, EXPLORE_READ_EVENT } from "./ExploreSpeech";
import { fetchAudio } from "./audio_cache";
import { useVoiceCaneScreen } from "./VoiceCane";
import {
  addBookmark,
  listBookmarks,
  loadLastPosition,
  recordReadingVisit,
  removeBookmark,
  type ReadingBookmark,
} from "./reading_bookmarks";
import { normalizeVoiceText } from "./voice_commands";

const API = import.meta.env.VITE_API_URL ?? "/api";

type Region = {
  id: string;
  kind: string;
  bbox: number[];
  text: string;
  spoken_text: string;
  description: string | null;
  description_status: string;
  caption_id: string | null;
  reading_order: number;
};

type Page = { book_id: string; page: number; width: number; height: number; regions: Region[] };
type BookUnit = { label: string; page: number };
type Book = {
  id: string;
  grade: string;
  short_title: string;
  title: string;
  summary: string;
  page_count: number;
  default_page: number;
  source_url: string;
  book_type: string;
  units: BookUnit[];
  notice: string;
};
type SearchHit = { page: number; match_count: number; snippet: string };

const SPEEDS = [0.85, 1.0, 1.25, 1.5, 1.75, 2.0] as const;

const labels: Record<string, string> = {
  heading: "Başlık",
  source_label: "Kaynak",
  paragraph: "Metin",
  visual: "Görsel",
  qr_code: "Karekod",
  question_or_instruction: "Soru veya yönerge",
  worksheet_label: "Çalışma alanı",
  citation: "Kaynakça",
  external_link: "Dış bağlantı",
};

export function HistoryReader({
  onBack,
  initialBookId,
  initialPage,
  initialSearch,
}: {
  onBack: () => void;
  initialBookId?: string;
  initialPage?: number;
  initialSearch?: string;
}) {
  const savedLast = useRef(loadLastPosition());
  const [books, setBooks] = useState<Book[]>([]);
  const [bookId, setBookId] = useState<string>(initialBookId || savedLast.current?.bookId || "tarih-9");
  const [pageNumber, setPageNumber] = useState<number>(initialPage || savedLast.current?.page || 14);
  const [page, setPage] = useState<Page | null>(null);
  const [selectedId, setSelectedId] = useState("");
  const [status, setStatus] = useState("MEB tarih kitaplığı yükleniyor.");
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [continuousMode, setContinuousMode] = useState(false);
  const [speed, setSpeed] = useState<number>(() => {
    try {
      const saved = Number(window.localStorage.getItem("eristem:history-speed"));
      return SPEEDS.includes(saved as (typeof SPEEDS)[number]) ? saved : 1.0;
    } catch {
      return 1.0;
    }
  });
  const [searchQuery, setSearchQuery] = useState(initialSearch || "");
  const [searchResults, setSearchResults] = useState<SearchHit[]>([]);
  const [searching, setSearching] = useState(false);
  const [bookmarks, setBookmarks] = useState<ReadingBookmark[]>(() => listBookmarks());
  const [answer, setAnswer] = useState("");
  const [showEvidence, setShowEvidence] = useState(false);

  const audio = useRef<HTMLAudioElement | null>(null);
  const currentUrl = useRef<string | null>(null);
  const selection = useRef(0);
  const playbackActive = useRef(false);
  const continuousRef = useRef(false);
  const speedRef = useRef(speed);

  useEffect(() => {
    continuousRef.current = continuousMode;
  }, [continuousMode]);

  useEffect(() => {
    speedRef.current = speed;
    if (audio.current) audio.current.playbackRate = speed;
    try {
      window.localStorage.setItem("eristem:history-speed", String(speed));
    } catch {
      // ignore
    }
  }, [speed]);

  const setPlayback = useCallback((active: boolean) => {
    if (playbackActive.current === active) return;
    playbackActive.current = active;
    emitContentPlayback(active);
  }, []);

  // Load all 5 MEB books
  useEffect(() => {
    const controller = new AbortController();
    void fetch(`${API}/v1/history/books`, { signal: controller.signal })
      .then(r => {
        if (!r.ok) throw Error();
        return r.json() as Promise<{ books: Book[] }>;
      })
      .then(data => {
        if (controller.signal.aborted) return;
        setBooks(data.books);
        const match = data.books.find(b => b.id === bookId) ?? data.books[0];
        if (match && match.id !== bookId) {
          setBookId(match.id);
          setPageNumber(match.default_page);
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) setStatus("MEB tarih kitapları sunucuda bulunamadı.");
      });
    return () => controller.abort();
  }, [bookId]);

  const book = books.find(b => b.id === bookId) ?? books[0] ?? null;

  // Load current page of active book
  useEffect(() => {
    if (!bookId) return;
    const controller = new AbortController();
    setStatus(`Sayfa ${pageNumber} yükleniyor.`);
    void fetch(`${API}/v1/history/books/${encodeURIComponent(bookId)}/pages/${pageNumber}`, {
      signal: controller.signal,
    })
      .then(r => {
        if (!r.ok) throw Error();
        return r.json() as Promise<Page>;
      })
      .then(value => {
        if (controller.signal.aborted) return;
        setPage(value);
        setSelectedId("");
        setShowEvidence(false);
        setAnswer("");
        setStatus(`${value.regions.length} erişilebilir bölüm hazır.`);
        const activeBook = books.find(b => b.id === bookId);
        if (activeBook) recordReadingVisit(activeBook.id, activeBook.short_title, pageNumber);
      })
      .catch(() => {
        if (!controller.signal.aborted) setStatus("Sayfa yüklenemedi.");
      });
    return () => controller.abort();
  }, [bookId, pageNumber, books]);

  useEffect(
    () => () => {
      selection.current++;
      continuousRef.current = false;
      audio.current?.pause();
      if (currentUrl.current) URL.revokeObjectURL(currentUrl.current);
      setPlayback(false);
    },
    [setPlayback],
  );

  const selected = page?.regions.find(region => region.id === selectedId) ?? null;

  const clearAudio = useCallback(() => {
    selection.current++;
    continuousRef.current = false;
    setContinuousMode(false);
    audio.current?.pause();
    audio.current = null;
    if (currentUrl.current) URL.revokeObjectURL(currentUrl.current);
    currentUrl.current = null;
    setAudioUrl(null);
    setPlayback(false);
  }, [setPlayback]);

  const choose = useCallback(
    (region: Region) => {
      clearAudio();
      setSelectedId(region.id);
      setShowEvidence(false);
      setAnswer("");
    },
    [clearAudio],
  );

  const speak = useCallback(
    async (region: Region | null = selected, keepContinuous = false) => {
      if (!region?.spoken_text) return;
      const serial = ++selection.current;
      audio.current?.pause();
      if (currentUrl.current) URL.revokeObjectURL(currentUrl.current);
      currentUrl.current = null;
      setAudioUrl(null);
      setSelectedId(region.id);
      if (!keepContinuous) {
        continuousRef.current = false;
        setContinuousMode(false);
      }
      setPlayback(true);
      setStatus("Yerel Türkçe ses hazırlanıyor.");
      try {
        const data = await fetchAudio(
          `history:${bookId}:${pageNumber}:${region.id}:${region.spoken_text}`,
          `${API}/v1/history/books/${encodeURIComponent(bookId)}/pages/${pageNumber}/regions/${region.id}/audio`,
        );
        const url = URL.createObjectURL(new Blob([data.slice(0)], { type: "audio/wav" }));
        if (serial !== selection.current) {
          URL.revokeObjectURL(url);
          return;
        }
        currentUrl.current = url;
        setAudioUrl(url);
        const player = new Audio(url);
        player.playbackRate = speedRef.current;
        audio.current = player;
        player.onended = () => {
          if (serial !== selection.current) return;
          if (continuousRef.current && page?.regions.length) {
            const idx = page.regions.findIndex(r => r.id === region.id);
            const nextReadable = page.regions
              .slice(idx + 1)
              .find(r => Boolean(r.spoken_text) && r.kind !== "external_link");
            if (nextReadable) {
              void speak(nextReadable, true);
              return;
            }
            continuousRef.current = false;
            setContinuousMode(false);
            setPlayback(false);
            setStatus(`Sayfa ${pageNumber} baştan sona okundu. Sonraki sayfaya geçebilirsiniz.`);
            return;
          }
          setPlayback(false);
          setStatus("Bölüm okundu.");
        };
        player.onerror = () => {
          if (serial === selection.current) {
            continuousRef.current = false;
            setContinuousMode(false);
            setPlayback(false);
            setStatus("Yerel ses kullanılamadı. Metin ekran okuyucuyla erişilebilir.");
          }
        };
        await player.play();
        if (serial === selection.current) {
          setStatus(
            continuousRef.current
              ? `Sürekli akış (${speedRef.current}x): Bölüm ${region.reading_order} okunuyor.`
              : `Seçili bölüm (${speedRef.current}x) okunuyor.`,
          );
        }
      } catch {
        if (serial === selection.current) {
          continuousRef.current = false;
          setContinuousMode(false);
          setPlayback(false);
          setStatus("Yerel ses kullanılamadı. Metin ekran okuyucuyla erişilebilir.");
        }
      }
    },
    [bookId, page, pageNumber, selected, setPlayback],
  );

  const startContinuousPageRead = useCallback(() => {
    if (!page?.regions.length) return;
    const readable = page.regions.filter(r => Boolean(r.spoken_text) && r.kind !== "external_link");
    if (!readable.length) {
      setStatus("Bu sayfada seslendirilebilir metin bölümü bulunamadı.");
      return;
    }
    const startFrom = selected && selected.spoken_text && selected.kind !== "external_link" ? selected : readable[0];
    continuousRef.current = true;
    setContinuousMode(true);
    void speak(startFrom, true);
  }, [page, selected, speak]);

  const runSearch = useCallback(
    async (queryText: string) => {
      const q = queryText.trim();
      if (q.length < 2) {
        setSearchResults([]);
        setStatus("Aramak için en az 2 harf yazın.");
        return;
      }
      setSearching(true);
      setStatus(`"${q}" terimi kitapta aranıyor...`);
      try {
        const res = await fetch(
          `${API}/v1/history/books/${encodeURIComponent(bookId)}/search?q=${encodeURIComponent(q)}&limit=12`,
        );
        if (!res.ok) throw Error();
        const data = (await res.json()) as { results: SearchHit[] };
        setSearchResults(data.results);
        setStatus(
          data.results.length
            ? `"${q}" için ${data.results.length} sayfada eşleşme bulundu.`
            : `"${q}" bu kitapta bulunamadı; başka bir MEB kitabını seçebilirsiniz.`,
        );
      } catch {
        setStatus("Kitap araması yapılamadı.");
      } finally {
        setSearching(false);
      }
    },
    [bookId],
  );

  useEffect(() => {
    if (initialSearch && initialSearch.trim().length >= 2) {
      void runSearch(initialSearch);
    }
  }, [initialSearch, runSearch]);

  const switchBook = useCallback(
    (nextId: string, targetPage?: number) => {
      const found = books.find(b => b.id === nextId);
      if (!found) return;
      clearAudio();
      setPage(null);
      setSelectedId("");
      setSearchResults([]);
      setBookId(found.id);
      setPageNumber(targetPage ?? found.default_page);
      setStatus(`${found.title} açılıyor.`);
    },
    [books, clearAudio],
  );

  const saveCurrentBookmark = useCallback(() => {
    if (!book) return;
    const snippet = selected?.text || selected?.spoken_text || page?.regions[0]?.text || `Sayfa ${pageNumber}`;
    const updated = addBookmark(book.id, book.short_title, pageNumber, snippet);
    setBookmarks(updated);
    setStatus(`Yer imi kaydedildi: ${book.short_title}, sayfa ${pageNumber}.`);
  }, [book, page, pageNumber, selected]);

  useEffect(() => {
    const readMarkedRegion = (event: Event) => {
      const id = (event as CustomEvent<{ id?: string }>).detail?.id;
      const region = page?.regions.find(item => item.id === id);
      if (!region) return;
      choose(region);
      void speak(region);
    };
    window.addEventListener(EXPLORE_READ_EVENT, readMarkedRegion);
    return () => window.removeEventListener(EXPLORE_READ_EVENT, readMarkedRegion);
  }, [choose, page, speak]);

  const prompts = page?.regions.filter(region => region.kind === "question_or_instruction") ?? [];
  const evidence =
    page?.regions
      .filter(region => region.reading_order < (selected?.reading_order ?? 0) && ["paragraph", "visual"].includes(region.kind))
      .slice(-5) ?? [];

  const go = useCallback(
    (value: number) => {
      if (!book || value < 1 || value > book.page_count) return;
      clearAudio();
      setPage(null);
      setSelectedId("");
      setStatus(`Sayfa ${value} yükleniyor.`);
      setPageNumber(value);
    },
    [book, clearAudio],
  );

  const moveRegion = useCallback(
    (offset: number) => {
      if (!page?.regions.length) return;
      const current = page.regions.findIndex(region => region.id === selectedId);
      const nextIndex = current < 0 ? 0 : Math.max(0, Math.min(page.regions.length - 1, current + offset));
      const next = page.regions[nextIndex];
      if (next) {
        choose(next);
        void speak(next);
      }
    },
    [choose, page, selectedId, speak],
  );

  useEffect(() => {
    const onShortcut = (event: KeyboardEvent) => {
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      const key = event.key.toLowerCase();
      if (key === "r") {
        event.preventDefault();
        const region = selected ?? page?.regions[0] ?? null;
        if (region) {
          if (!selected) choose(region);
          void speak(region);
        }
      } else if (key === "a") {
        event.preventDefault();
        startContinuousPageRead();
      } else if (key === "b") {
        event.preventDefault();
        saveCurrentBookmark();
      } else if (key === "x") {
        event.preventDefault();
        clearAudio();
        setStatus("Ses durduruldu.");
      } else if (key === "arrowleft" && pageNumber > 1) {
        event.preventDefault();
        go(pageNumber - 1);
      } else if (key === "arrowright" && book && pageNumber < book.page_count) {
        event.preventDefault();
        go(pageNumber + 1);
      } else if (key === "arrowup") {
        event.preventDefault();
        moveRegion(-1);
      } else if (key === "arrowdown") {
        event.preventDefault();
        moveRegion(1);
      }
    };
    window.addEventListener("keydown", onShortcut);
    return () => window.removeEventListener("keydown", onShortcut);
  }, [book, choose, clearAudio, go, moveRegion, page, pageNumber, saveCurrentBookmark, selected, speak, startContinuousPageRead]);

  const selectedIndex = page?.regions.findIndex(region => region.id === selectedId) ?? -1;
  const activeBookTitle = book?.short_title ?? "MEB Tarih Kitabı";

  useVoiceCaneScreen({
    screenId: `history-${bookId}-p-${pageNumber}`,
    arrivalMessage: `${activeBookTitle}, sayfa ${pageNumber}. Sayfayı baştan sona dinlemek için baştan sona oku, kitap değiştirmek için onuncu sınıf veya inkılap kitabı diyebilirsin.`,
    whereAmI: () =>
      `MEB Tarih Kitaplığı sayfasındasın; burada 9, 10, 11, 12. sınıf kitaplarını ve AYT özetlerini sesli dinleyebilirsin. Şu an ${activeBookTitle}, ${pageNumber}. sayfadasın. Bu sayfada ${page?.regions.length ?? 0} bölüm var. ${selectedIndex >= 0 ? `${selectedIndex + 1}. bölüm seçili.` : "Henüz bölüm seçmedin."}`,
    whatCanIDo: () =>
      "Baştan sona oku, seçili bölümü oku, sonraki sayfa, yer imi ekle, onuncu sınıf kitabı, on birinci sınıf kitabı, inkılap kitabı veya konu özetleri diyebilirsin.",
    examples: ["baştan sona oku", "yer imi ekle", "onuncu sınıf kitabı", "inkılap kitabı"],
    available: [
      "back",
      "stop_audio",
      ...(book ? ["go_page" as const] : []),
      ...(book && pageNumber < book.page_count ? ["next_page" as const] : []),
      ...(pageNumber > 1 ? ["previous_page" as const] : []),
      ...(page?.regions.length ? ["select_region" as const, "read_selected" as const] : []),
      ...(page?.regions.length && selectedIndex < page.regions.length - 1 ? ["next_unit" as const] : []),
      ...(selectedIndex > 0 ? ["previous_unit" as const] : []),
    ],
    supportsFreeText: true,
    onFreeText: spoken => {
      const norm = normalizeVoiceText(spoken);
      if (/baştan sona|sürekli|hepsini oku|sayfayı oku/.test(norm)) {
        startContinuousPageRead();
        return true;
      }
      if (/yer imi|kaydet|işaretle/.test(norm)) {
        saveCurrentBookmark();
        return true;
      }
      if (/ink[ıi]l[aâ]p|inklap|\b(?:12|on\s*iki(?:nci)?)\b.*(?:sınıf|kitap|tarih|oku|aç)/.test(norm)) {
        switchBook("inkilap-12");
        return true;
      }
      if (/\b(?:11|on\s*bir(?:inci)?)\b.*(?:sınıf|kitap|tarih|oku|aç)|^(?:11|on\s*birinci)\s*sınıf/.test(norm)) {
        switchBook("tarih-11");
        return true;
      }
      if (/\b(?:10|on(?:uncu)?)\b.*(?:sınıf|kitap|tarih|oku|aç)|^(?:10|onuncu)\s*sınıf/.test(norm)) {
        switchBook("tarih-10");
        return true;
      }
      if (/\b(?:9|dokuz(?:uncu)?)\b.*(?:sınıf|kitap|tarih|oku|aç)|^(?:9|dokuzuncu)\s*sınıf/.test(norm)) {
        switchBook("tarih-9");
        return true;
      }
      if (/\b(?:özet|ozet|konu\s*özet|ayt\s*özet)/.test(norm)) {
        switchBook("ayt-ozet");
        return true;
      }
      return false;
    },
    onCommand: command => {
      if (command.kind === "next_page") go(pageNumber + 1);
      else if (command.kind === "previous_page") go(pageNumber - 1);
      else if (command.kind === "go_page") {
        if (book && command.number <= book.page_count) go(command.number);
        else setStatus("Kitapta o numarada sayfa yok.");
      } else if (command.kind === "next_unit") moveRegion(1);
      else if (command.kind === "previous_unit") moveRegion(-1);
      else if (command.kind === "select_region") {
        const region = page?.regions[command.number - 1];
        if (region) {
          choose(region);
          void speak(region);
        } else setStatus("Bu sayfada o numarada bölüm yok.");
      } else if (command.kind === "read_selected") {
        const region = selected ?? page?.regions[0];
        if (region) {
          if (!selected) choose(region);
          void speak(region);
        } else setStatus("Önce bir bölüm seçin.");
      } else if (command.kind === "stop_audio") {
        clearAudio();
        setStatus("Ses durduruldu.");
      } else if (command.kind === "back") {
        clearAudio();
        onBack();
      }
    },
  });

  const bookBookmarks = bookmarks.filter(b => b.bookId === bookId);

  return (
    <>
      <a className="skip" href="#history-main">
        İçeriğe geç
      </a>
      <header>
        <p className="brand">
          Eriş<span>STEM</span> · MEB Tarih Kitaplığı
        </p>
      </header>
      <main id="history-main" className="history-shell">
        <button
          className="quiet-action"
          type="button"
          onClick={() => {
            clearAudio();
            onBack();
          }}
        >
          ← Ana menü
        </button>
        <h1 tabIndex={-1}>{book?.title ?? "MEB Tarih Kitaplığı"}</h1>
        {book?.summary && <p className="source-note">{book.summary}</p>}
        <p className="status-banner history-status" role="status">
          {status}
        </p>

        {/* 5 MEB Kitabı Seçici Raf */}
        <section aria-label="MEB kitap seçimi" style={{ marginBottom: 14 }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            {books.map(item => {
              const active = item.id === bookId;
              return (
                <button
                  key={item.id}
                  type="button"
                  aria-pressed={active}
                  className={active ? "primary-action" : "quiet-button"}
                  onClick={() => switchBook(item.id)}
                  data-explore-summary={`${item.short_title}. ${item.page_count} sayfa. ${item.summary}`}
                >
                  {item.short_title} ({item.page_count} s.)
                </button>
              );
            })}
          </div>
        </section>

        {/* Sayfa + Ünite + Arama Kontrolleri */}
        <nav className="history-navigation" aria-label="Kitap sayfaları">
          <button type="button" onClick={() => go(pageNumber - 1)} disabled={pageNumber <= 1}>
            ← Önceki sayfa
          </button>
          <strong>
            Sayfa {pageNumber}
            <span aria-hidden="true"> / {book?.page_count ?? "…"}</span>
          </strong>
          <button type="button" onClick={() => go(pageNumber + 1)} disabled={!book || pageNumber >= book.page_count}>
            Sonraki sayfa →
          </button>

          {book && book.units.length > 0 && (
            <label style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
              <span>Üniteye atla:</span>
              <select
                aria-label="Ünite veya tema seç"
                value=""
                onChange={event => {
                  const target = Number(event.target.value);
                  if (target > 0) go(target);
                }}
              >
                <option value="">Bölüm seçin ({book.units.length})</option>
                {book.units.map(u => (
                  <option key={`${u.page}-${u.label}`} value={u.page}>
                    {u.label} (s.{u.page})
                  </option>
                ))}
              </select>
            </label>
          )}

          <details>
            <summary>Sayfaya git ve kaynak bilgisi</summary>
            <label>
              PDF sayfası{" "}
              <input
                type="number"
                min={1}
                max={book?.page_count ?? 350}
                value={pageNumber}
                onChange={event => go(Number(event.target.value))}
              />
            </label>
            {book?.source_url && (
              <p className="source-note">
                <a href={book.source_url} target="_blank" rel="noreferrer">
                  MEB resmî kitap sayfası
                </a>
              </p>
            )}
          </details>
        </nav>

        {/* Sesli Kitap Akışı, Hız ve Yer İmi Çubuğu */}
        <div className="audio-toggle-row" style={{ flexWrap: "wrap", gap: 8 }}>
          <button
            type="button"
            className="primary-action"
            aria-keyshortcuts="Alt+A"
            aria-pressed={continuousMode}
            onClick={startContinuousPageRead}
            disabled={!page?.regions.length}
          >
            ▶ Sayfayı baştan sona dinle
          </button>
          <button
            type="button"
            className="quiet-button"
            aria-keyshortcuts="Alt+R"
            onClick={() => {
              const region = selected ?? page?.regions[0] ?? null;
              if (region) {
                if (!selected) choose(region);
                void speak(region);
              }
            }}
          >
            Seçili bölümü oku
          </button>
          <button
            type="button"
            className="quiet-button"
            aria-keyshortcuts="Alt+Down"
            onClick={() => moveRegion(1)}
            disabled={!page?.regions.length}
          >
            Sonraki bölüm
          </button>
          <label style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
            <span>Hız:</span>
            <select
              aria-label="Sesli okuma hızı"
              value={speed}
              onChange={e => setSpeed(Number(e.target.value))}
            >
              {SPEEDS.map(s => (
                <option key={s} value={s}>
                  {s.toFixed(2).replace(/\.00$/, "")}x
                </option>
              ))}
            </select>
          </label>
          <button type="button" className="quiet-button" aria-keyshortcuts="Alt+B" onClick={saveCurrentBookmark}>
            ★ Yer imi ekle
          </button>
          {audioUrl && (
            <button
              type="button"
              className="quiet-button"
              aria-keyshortcuts="Alt+X"
              onClick={() => {
                clearAudio();
                setStatus("Ses durduruldu.");
              }}
            >
              ■ Durdur
            </button>
          )}
        </div>

        {/* Kitap İçi Erişilebilir Arama + Kayıtlı Yer İmleri */}
        <details className="compact-disclosure" open={Boolean(initialSearch) || searchResults.length > 0}>
          <summary>
            Kitap içi arama ve yer imleri ({bookBookmarks.length} yer imi)
          </summary>
          <div style={{ display: "grid", gap: 12, paddingTop: 8 }}>
            <form
              onSubmit={e => {
                e.preventDefault();
                void runSearch(searchQuery);
              }}
              style={{ display: "flex", gap: 8, flexWrap: "wrap" }}
            >
              <label htmlFor="book-search-input" className="sr-only">
                Aktif MEB kitabında kavram veya olay ara
              </label>
              <input
                id="book-search-input"
                type="search"
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                placeholder="Örn. Lozan, Amasya Genelgesi, Miryokefalon..."
                style={{ flex: "1 1 240px", padding: "8px 10px" }}
              />
              <button type="submit" className="primary-action" disabled={searching}>
                {searching ? "Aranıyor..." : "Kitapta ara"}
              </button>
            </form>

            {searchResults.length > 0 && (
              <ul style={{ margin: 0, paddingLeft: 18, display: "grid", gap: 6 }}>
                {searchResults.map(hit => (
                  <li key={hit.page}>
                    <button type="button" className="quiet-button" onClick={() => go(hit.page)}>
                      <strong>Sayfa {hit.page}</strong> ({hit.match_count} eşleşme): {hit.snippet}
                    </button>
                  </li>
                ))}
              </ul>
            )}

            {bookBookmarks.length > 0 && (
              <div>
                <h2 style={{ fontSize: "1rem", margin: "4px 0 6px" }}>Bu kitaptaki yer imlerin</h2>
                <ul style={{ margin: 0, paddingLeft: 18, display: "grid", gap: 6 }}>
                  {bookBookmarks.map(bm => (
                    <li key={bm.id} style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
                      <button type="button" className="quiet-button" onClick={() => go(bm.page)}>
                        Sayfa {bm.page}: {bm.snippet}
                      </button>
                      <button
                        type="button"
                        className="quiet-action"
                        aria-label={`Sayfa ${bm.page} yer imini sil`}
                        onClick={() => setBookmarks(removeBookmark(bm.id))}
                      >
                        Sil
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </details>

        {page && (
          <div className="history-layout">
            <section aria-label={`Sayfa ${pageNumber} görseli`}>
              <div className="history-page" style={{ aspectRatio: `${page.width}/${page.height}` }}>
                <img
                  src={`${API}/v1/history/books/${encodeURIComponent(bookId)}/pages/${pageNumber}/image`}
                  alt={`${activeBookTitle} PDF sayfası ${pageNumber}; seçilebilir alanlar metin listesinde de sunulur.`}
                />
                {page.regions.map(region => (
                  <button
                    key={region.id}
                    type="button"
                    className={`history-hotspot ${selectedId === region.id ? "history-hotspot-selected" : ""}`}
                    style={{
                      left: `${(region.bbox[0] / page.width) * 100}%`,
                      top: `${(region.bbox[1] / page.height) * 100}%`,
                      width: `${((region.bbox[2] - region.bbox[0]) / page.width) * 100}%`,
                      height: `${((region.bbox[3] - region.bbox[1]) / page.height) * 100}%`,
                    }}
                    data-explore-read-id={region.id}
                    data-explore-summary={`${labels[region.kind] ?? region.kind}. Sayfadaki kaynak bölümü`}
                    onClick={() => choose(region)}
                    aria-label={`${labels[region.kind] ?? region.kind}: ${region.text || region.spoken_text}`}
                    title={labels[region.kind] ?? region.kind}
                  />
                ))}
              </div>
            </section>
            <aside className="history-panel">
              <h2>Sayfadaki bölümler</h2>
              <ol>
                {page.regions.map(region => (
                  <li key={region.id}>
                    <button
                      type="button"
                      data-explore-read-id={region.id}
                      data-explore-summary={`${labels[region.kind] ?? region.kind}. Sayfadaki kaynak bölümü`}
                      className={selectedId === region.id ? "history-selected" : ""}
                      onClick={() => choose(region)}
                    >
                      {labels[region.kind] ?? region.kind}: {(region.text || region.spoken_text).slice(0, 110)}
                    </button>
                  </li>
                ))}
              </ol>
              {selected && (
                <section className="history-detail" aria-live="polite">
                  <h3>Seçili bölüm: {labels[selected.kind] ?? selected.kind}</h3>
                  <p>{selected.text || selected.spoken_text}</p>
                  {selected.kind === "visual" && (
                    <p className="source-note">
                      {selected.description ? selected.description : "Görselin ayrıntılı betimlemesi henüz doğrulanmadı."}
                    </p>
                  )}
                  {selected.kind === "external_link" && (
                    <a href={selected.text} target="_blank" rel="noreferrer">
                      Bağlantıyı aç
                    </a>
                  )}
                  <div className="student-actions">
                    <button type="button" onClick={() => void speak()} disabled={!selected.spoken_text}>
                      Seçili bölümü seslendir
                    </button>
                    {audioUrl && (
                      <button
                        type="button"
                        className="danger-button"
                        onClick={() => {
                          clearAudio();
                          setStatus("Ses durduruldu.");
                        }}
                      >
                        Durdur
                      </button>
                    )}
                  </div>
                </section>
              )}
            </aside>
          </div>
        )}

        {page && prompts.length > 0 && (
          <details className="compact-disclosure">
            <summary>Kitap içi soru-cevap çalışması ({prompts.length} soru)</summary>
            <section className="history-study">
              <label>
                Soru seç{" "}
                <select
                  value={selected?.kind === "question_or_instruction" ? selected.id : ""}
                  onChange={event => {
                    const region = prompts.find(item => item.id === event.target.value);
                    if (region) choose(region);
                  }}
                >
                  <option value="">Bir soru seçin</option>
                  {prompts.map(region => (
                    <option key={region.id} value={region.id}>
                      {region.text.slice(0, 125)}
                    </option>
                  ))}
                </select>
              </label>
              {selected?.kind === "question_or_instruction" && (
                <>
                  <button type="button" onClick={() => void speak()}>
                    Soruyu sesli oku
                  </button>
                  <label>
                    Yanıtım{" "}
                    <textarea
                      value={answer}
                      onChange={event => setAnswer(event.target.value)}
                      placeholder="Yanıtınızı burada taslaklayın."
                    />
                  </label>
                  <button type="button" onClick={() => setShowEvidence(!showEvidence)}>
                    {showEvidence ? "Kaynak ipuçlarını gizle" : "Kaynak ipuçlarını göster"}
                  </button>
                  {showEvidence && (
                    <ul>
                      {evidence.map(region => (
                        <li key={region.id}>
                          <button
                            type="button"
                            data-explore-read-id={region.id}
                            data-explore-summary={`${labels[region.kind]}. Kaynak ipucu`}
                            onClick={() => choose(region)}
                          >
                            {labels[region.kind]}: {region.text.slice(0, 160) || region.spoken_text.slice(0, 160)}
                          </button>
                        </li>
                      ))}
                    </ul>
                  )}
                </>
              )}
            </section>
          </details>
        )}
      </main>
    </>
  );
}
