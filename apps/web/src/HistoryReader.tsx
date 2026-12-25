import { useCallback, useEffect, useRef, useState } from "react";
import { claimAudioChannel, releaseAudioChannel, updateAudioCaption } from "./audio_arbiter";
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
  question_or_instruction: "Soru",
  worksheet_label: "Etkinlik",
  citation: "Kaynakça",
  external_link: "Bağlantı",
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
  const [books, setBooks] = useState<Book[]>([]);
  const [bookId, setBookId] = useState<string>(() => initialBookId || loadLastPosition()?.bookId || "tarih-9");
  const [pageNumber, setPageNumber] = useState<number>(() => initialPage || loadLastPosition()?.page || 14);
  const [page, setPage] = useState<Page | null>(null);
  const [selectedId, setSelectedId] = useState("");
  const [isPlaying, setIsPlaying] = useState(false);
  const [continuousMode, setContinuousMode] = useState(false);
  const [showVisualScan, setShowVisualScan] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(Boolean(initialSearch));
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

  const audio = useRef<HTMLAudioElement | null>(null);
  const currentUrl = useRef<string | null>(null);
  const selection = useRef(0);
  const arbiterToken = useRef<number | null>(null);
  const playbackActive = useRef(false);
  const continuousRef = useRef(false);
  const speedRef = useRef(speed);
  const speakNextRef = useRef<
    ((region: Region | null, keepContinuous?: boolean, existingClaim?: number) => Promise<void>) | null
  >(null);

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
    setIsPlaying(active);
    if (playbackActive.current === active) return;
    playbackActive.current = active;
    emitContentPlayback(active);
  }, []);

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
      .catch(() => undefined);
    return () => controller.abort();
  }, [bookId]);

  const book = books.find(b => b.id === bookId) ?? books[0] ?? null;

  useEffect(() => {
    if (!bookId) return;
    const controller = new AbortController();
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
        const firstReadable = value.regions.find(r => Boolean(r.spoken_text || r.text) && r.kind !== "external_link") ?? value.regions[0];
        setSelectedId(firstReadable?.id ?? "");
        const activeBook = books.find(b => b.id === bookId);
        if (activeBook) recordReadingVisit(activeBook.id, activeBook.short_title, pageNumber);
      })
      .catch(() => undefined);
    return () => controller.abort();
  }, [bookId, pageNumber, books]);

  const clearAudioInternal = useCallback((releaseArbiter: boolean) => {
    selection.current++;
    continuousRef.current = false;
    setContinuousMode(false);
    audio.current?.pause();
    audio.current = null;
    if (currentUrl.current) URL.revokeObjectURL(currentUrl.current);
    currentUrl.current = null;
    if (releaseArbiter && arbiterToken.current !== null) {
      releaseAudioChannel(arbiterToken.current);
      arbiterToken.current = null;
    }
    setPlayback(false);
  }, [setPlayback]);

  const clearAudio = useCallback(() => {
    clearAudioInternal(true);
  }, [clearAudioInternal]);

  useEffect(() => () => clearAudioInternal(true), [clearAudioInternal]);

  const readableRegions = (page?.regions ?? []).filter(r => Boolean(r.text || r.spoken_text));
  const selected = readableRegions.find(region => region.id === selectedId) ?? readableRegions[0] ?? null;
  const selectedIndex = selected ? readableRegions.findIndex(r => r.id === selected.id) : -1;

  const choose = useCallback(
    (region: Region) => {
      clearAudio();
      setSelectedId(region.id);
    },
    [clearAudio],
  );

  const speak = useCallback(
    async (region: Region | null = selected, keepContinuous = false, existingClaim?: number) => {
      if (!region?.spoken_text) return;
      const serial = ++selection.current;
      audio.current?.pause();
      if (currentUrl.current) URL.revokeObjectURL(currentUrl.current);
      currentUrl.current = null;
      setSelectedId(region.id);
      if (!keepContinuous) {
        continuousRef.current = false;
        setContinuousMode(false);
      }

      const claimed =
        existingClaim ??
        claimAudioChannel(
          "content",
          () => clearAudioInternal(false),
          region.text || region.spoken_text,
        );
      if (claimed === null) return;
      arbiterToken.current = claimed;
      updateAudioCaption(claimed, region.text || region.spoken_text);
      setPlayback(true);

      try {
        const data = await fetchAudio(
          `history:${bookId}:${pageNumber}:${region.id}:${region.spoken_text}`,
          `${API}/v1/history/books/${encodeURIComponent(bookId)}/pages/${pageNumber}/regions/${region.id}/audio`,
        );
        const url = URL.createObjectURL(new Blob([data.slice(0)], { type: "audio/wav" }));
        if (serial !== selection.current || arbiterToken.current !== claimed) {
          URL.revokeObjectURL(url);
          return;
        }
        currentUrl.current = url;
        const player = new Audio(url);
        player.playbackRate = speedRef.current;
        audio.current = player;
        player.onended = () => {
          if (serial !== selection.current || arbiterToken.current !== claimed) return;
          if (continuousRef.current && readableRegions.length) {
            const idx = readableRegions.findIndex(r => r.id === region.id);
            const nextReadable = readableRegions
              .slice(idx + 1)
              .find(r => Boolean(r.spoken_text) && r.kind !== "external_link");
            if (nextReadable) {
              void speakNextRef.current?.(nextReadable, true, claimed);
              return;
            }
          }
          continuousRef.current = false;
          setContinuousMode(false);
          if (arbiterToken.current === claimed) {
            releaseAudioChannel(claimed);
            arbiterToken.current = null;
          }
          setPlayback(false);
        };
        player.onerror = () => {
          if (serial === selection.current) {
            continuousRef.current = false;
            setContinuousMode(false);
            if (arbiterToken.current === claimed) {
              releaseAudioChannel(claimed);
              arbiterToken.current = null;
            }
            setPlayback(false);
          }
        };
        await player.play();
      } catch {
        if (serial === selection.current) {
          continuousRef.current = false;
          setContinuousMode(false);
          if (arbiterToken.current === claimed) {
            releaseAudioChannel(claimed);
            arbiterToken.current = null;
          }
          setPlayback(false);
        }
      }
    },
    [bookId, clearAudioInternal, pageNumber, readableRegions, selected, setPlayback],
  );

  useEffect(() => {
    speakNextRef.current = speak;
  }, [speak]);

  const startContinuousPageRead = useCallback(() => {
    const playable = readableRegions.filter(r => Boolean(r.spoken_text) && r.kind !== "external_link");
    if (!playable.length) return;
    const startFrom = selected && selected.spoken_text && selected.kind !== "external_link" ? selected : playable[0];
    continuousRef.current = true;
    setContinuousMode(true);
    void speak(startFrom, true);
  }, [readableRegions, selected, speak]);

  const runSearch = useCallback(
    async (queryText: string) => {
      const q = queryText.trim();
      if (q.length < 2) {
        setSearchResults([]);
        return;
      }
      setSearching(true);
      try {
        const res = await fetch(
          `${API}/v1/history/books/${encodeURIComponent(bookId)}/search?q=${encodeURIComponent(q)}&limit=10`,
        );
        if (!res.ok) throw Error();
        const data = (await res.json()) as { results: SearchHit[] };
        setSearchResults(data.results);
      } catch {
        setSearchResults([]);
      } finally {
        setSearching(false);
      }
    },
    [bookId],
  );

  useEffect(() => {
    if (initialSearch && initialSearch.trim().length >= 2) {
      queueMicrotask(() => {
        void runSearch(initialSearch);
      });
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
    },
    [books, clearAudio],
  );

  const saveCurrentBookmark = useCallback(() => {
    if (!book) return;
    const snippet = selected?.text || selected?.spoken_text || `Sayfa ${pageNumber}`;
    const updated = addBookmark(book.id, book.short_title, pageNumber, snippet);
    setBookmarks(updated);
  }, [book, pageNumber, selected]);

  useEffect(() => {
    const readMarkedRegion = (event: Event) => {
      const id = (event as CustomEvent<{ id?: string }>).detail?.id;
      const region = readableRegions.find(item => item.id === id);
      if (!region) return;
      choose(region);
      void speak(region);
    };
    window.addEventListener(EXPLORE_READ_EVENT, readMarkedRegion);
    return () => window.removeEventListener(EXPLORE_READ_EVENT, readMarkedRegion);
  }, [choose, readableRegions, speak]);

  const go = useCallback(
    (value: number) => {
      if (!book || value < 1 || value > book.page_count) return;
      clearAudio();
      setPage(null);
      setSelectedId("");
      setDrawerOpen(false);
      setPageNumber(value);
    },
    [book, clearAudio],
  );

  const moveRegion = useCallback(
    (offset: number) => {
      if (!readableRegions.length) return;
      const nextIndex = selectedIndex < 0 ? 0 : Math.max(0, Math.min(readableRegions.length - 1, selectedIndex + offset));
      const next = readableRegions[nextIndex];
      if (next) {
        choose(next);
        void speak(next);
      }
    },
    [choose, readableRegions, selectedIndex, speak],
  );

  const cycleSpeed = () => {
    const idx = SPEEDS.indexOf(speed as (typeof SPEEDS)[number]);
    const next = SPEEDS[(idx + 1) % SPEEDS.length];
    setSpeed(next);
  };

  useEffect(() => {
    const onShortcut = (event: KeyboardEvent) => {
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      const key = event.key.toLowerCase();
      if (key === "r") {
        event.preventDefault();
        if (selected) void speak(selected);
      } else if (key === "a") {
        event.preventDefault();
        startContinuousPageRead();
      } else if (key === "b") {
        event.preventDefault();
        saveCurrentBookmark();
      } else if (key === "x") {
        event.preventDefault();
        clearAudio();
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
  }, [book, clearAudio, go, moveRegion, pageNumber, saveCurrentBookmark, selected, speak, startContinuousPageRead]);

  const activeBookTitle = book?.short_title ?? "MEB Tarih Kitabı";

  useVoiceCaneScreen({
    screenId: `history-${bookId}-p-${pageNumber}`,
    arrivalMessage: `${activeBookTitle}, sayfa ${pageNumber}. Dinlemek için baştan sona oku, kitap değiştirmek için onuncu sınıf veya inkılap kitabı diyebilirsin.`,
    whereAmI: () =>
      `Şu anda Millî Eğitim tarih kitaplığı ekranındasın, ${activeBookTitle}, ${pageNumber}. sayfadasın. Kaydırma yoktur; aktif bölüm tam ortadadır, ses denetimleri ise en alttadır. Baştan sona oku, sonraki bölüm, sonraki sayfa, yer imi ekle veya onuncu sınıf kitabı diyebilirsin.`,
    whatCanIDo: () =>
      "Baştan sona oku, sonraki bölüm, sonraki sayfa, yer imi ekle, onuncu sınıf kitabı, on birinci sınıf kitabı veya inkılap kitabı diyebilirsin.",
    examples: ["baştan sona oku", "sonraki bölüm", "yer imi ekle", "inkılap kitabı"],
    available: [
      "back",
      "stop_audio",
      ...(book ? ["go_page" as const] : []),
      ...(book && pageNumber < book.page_count ? ["next_page" as const] : []),
      ...(pageNumber > 1 ? ["previous_page" as const] : []),
      ...(readableRegions.length ? ["select_region" as const, "read_selected" as const] : []),
      ...(readableRegions.length && selectedIndex < readableRegions.length - 1 ? ["next_unit" as const] : []),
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
      } else if (command.kind === "next_unit") moveRegion(1);
      else if (command.kind === "previous_unit") moveRegion(-1);
      else if (command.kind === "select_region") {
        const region = readableRegions[command.number - 1];
        if (region) {
          choose(region);
          void speak(region);
        }
      } else if (command.kind === "read_selected") {
        if (selected) void speak(selected);
      } else if (command.kind === "stop_audio") {
        clearAudio();
      } else if (command.kind === "back") {
        clearAudio();
        onBack();
      }
    },
  });

  const bookBookmarks = bookmarks.filter(b => b.bookId === bookId);

  return (
    <div className="studio-viewport">
      <a className="skip" href="#history-main">İçeriğe geç</a>
      <header className="studio-topbar">
        <div className="studio-topbar-inner">
          <button
            className="studio-back-btn"
            type="button"
            onClick={() => {
              clearAudio();
              onBack();
            }}
          >
            ← Ana menü
          </button>
          <h1 tabIndex={-1} className="studio-topbar-title">
            {book?.short_title ?? "MEB Tarih Kitaplığı"} · Sayfa {pageNumber} / {book?.page_count ?? "…"}
          </h1>
          <div className="studio-topbar-actions">
            <button
              type="button"
              className="quiet-button studio-chip-btn"
              aria-expanded={drawerOpen}
              onClick={() => setDrawerOpen(v => !v)}
            >
              {drawerOpen ? "✕ Kapat" : `Ara & Yer İmi (${bookBookmarks.length})`}
            </button>
            <button
              type="button"
              className="quiet-button studio-chip-btn"
              aria-pressed={showVisualScan}
              onClick={() => setShowVisualScan(v => !v)}
            >
              {showVisualScan ? "Sade Metin" : "Sayfa Görseli"}
            </button>
          </div>
        </div>
      </header>

      <main id="history-main" className="studio-stage studio-reader-stage">
        {/* Sabit Üst Raf: 5 Kitap Seçici + Sayfa Geçişi */}
        <div className="studio-reader-shelf">
          <div className="studio-book-pills" role="group" aria-label="MEB kitap seçimi">
            {books.map(item => {
              const active = item.id === bookId;
              return (
                <button
                  key={item.id}
                  type="button"
                  aria-pressed={active}
                  className={active ? "primary-action studio-pill" : "quiet-button studio-pill"}
                  onClick={() => switchBook(item.id)}
                  data-explore-summary={`${item.short_title}, ${item.page_count} sayfa`}
                >
                  {item.short_title}
                </button>
              );
            })}
          </div>
          <div className="studio-page-stepper">
            <button type="button" className="quiet-button studio-pill" onClick={() => go(pageNumber - 1)} disabled={pageNumber <= 1}>
              ← Önceki Sayfa
            </button>
            {book && book.units.length > 0 && (
              <select
                aria-label="Üniteye atla"
                className="studio-unit-select"
                value=""
                onChange={event => {
                  const target = Number(event.target.value);
                  if (target > 0) go(target);
                }}
              >
                <option value="">Ünite seç ({book.units.length})</option>
                {book.units.map(u => (
                  <option key={`${u.page}-${u.label}`} value={u.page}>
                    {u.label} (s.{u.page})
                  </option>
                ))}
              </select>
            )}
            <button
              type="button"
              className="quiet-button studio-pill"
              onClick={() => go(pageNumber + 1)}
              disabled={!book || pageNumber >= book.page_count}
            >
              Sonraki Sayfa →
            </button>
          </div>
        </div>

        {/* Arama & Yer İmleri Katmanı */}
        {drawerOpen ? (
          <section className="studio-card studio-overlay-card" aria-label="Kitap içi arama ve yer imleri">
            <form
              className="studio-search-row"
              onSubmit={e => {
                e.preventDefault();
                void runSearch(searchQuery);
              }}
            >
              <label htmlFor="book-search-input" className="sr-only">Kitapta kavram ara</label>
              <input
                id="book-search-input"
                type="search"
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                placeholder="Örn. Lozan, Amasya Genelgesi, Miryokefalon..."
              />
              <button type="submit" className="primary-action" disabled={searching}>
                {searching ? "Aranıyor..." : "Ara"}
              </button>
            </form>
            <div className="studio-drawer-columns">
              <div>
                <h2 className="studio-subhead">Arama Sonuçları</h2>
                {searchResults.length === 0 ? (
                  <p className="source-note" data-explore-skip="true">Arama yapınca eşleşen sayfalar burada listelenir.</p>
                ) : (
                  <div className="studio-compact-list">
                    {searchResults.slice(0, 5).map(hit => (
                      <button key={hit.page} type="button" className="quiet-button" onClick={() => go(hit.page)}>
                        <strong>Sayfa {hit.page}:</strong> {hit.snippet.slice(0, 90)}
                      </button>
                    ))}
                  </div>
                )}
              </div>
              <div>
                <h2 className="studio-subhead">Yer İmlerim ({bookBookmarks.length})</h2>
                {bookBookmarks.length === 0 ? (
                  <p className="source-note" data-explore-skip="true">Sayfadayken Alt+B veya Yer İmi düğmesiyle kaydedebilirsin.</p>
                ) : (
                  <div className="studio-compact-list">
                    {bookBookmarks.slice(0, 5).map(bm => (
                      <div key={bm.id} className="studio-bookmark-row">
                        <button type="button" className="quiet-button" onClick={() => go(bm.page)}>
                          <strong>Sayfa {bm.page}:</strong> {bm.snippet.slice(0, 75)}
                        </button>
                        <button
                          type="button"
                          className="danger-button"
                          aria-label={`Sayfa ${bm.page} yer imini sil`}
                          onClick={() => setBookmarks(removeBookmark(bm.id))}
                        >
                          Sil
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </section>
        ) : (
          /* Odaklı Tek-Bölüm Okuma Sahnesi (Kaydırmasız!) */
          <div className={showVisualScan ? "studio-reader-split" : "studio-reader-single"}>
            {showVisualScan && page && (
              <div className="studio-scan-pane" aria-label={`Sayfa ${pageNumber} görseli`}>
                <img
                  src={`${API}/v1/history/books/${encodeURIComponent(bookId)}/pages/${pageNumber}/image`}
                  alt={`${activeBookTitle} sayfa ${pageNumber}`}
                />
              </div>
            )}
            <article
              className={`studio-card studio-reading-card ${isPlaying ? "is-speaking-highlight" : ""}`}
              aria-label="Aktif okuma bölümü"
            >
              {!page ? (
                <p className="studio-reading-body">Sayfa hazırlanıyor...</p>
              ) : !selected ? (
                <p className="studio-reading-body">Bu sayfada okunabilir metin bölümü bulunmuyor. Sonraki sayfaya geçebilirsin.</p>
              ) : (
                <>
                  <div className="studio-reading-meta" data-explore-skip="true">
                    <span className="studio-badge">{labels[selected.kind] ?? "Metin"}</span>
                    <span>Bölüm {selectedIndex + 1} / {readableRegions.length}</span>
                  </div>
                  <div
                    className="studio-reading-scroll"
                    data-explore-read-id={selected.id}
                    data-explore-summary={selected.text || selected.spoken_text}
                  >
                    <p className="studio-reading-body">{selected.text || selected.spoken_text}</p>
                    {selected.kind === "visual" && selected.description && (
                      <p className="source-note">{selected.description}</p>
                    )}
                  </div>
                </>
              )}

              {/* Sabit Alt 4-Düğmeli Ses Oynatıcı */}
              <div className="studio-action-dock">
                <button
                  type="button"
                  className="quiet-button"
                  disabled={selectedIndex <= 0}
                  onClick={() => moveRegion(-1)}
                >
                  ← Önceki Bölüm
                </button>
                <button
                  type="button"
                  className="primary-action"
                  aria-keyshortcuts="Alt+A"
                  disabled={!readableRegions.length}
                  onClick={() => (isPlaying ? clearAudio() : startContinuousPageRead())}
                >
                  {isPlaying ? "■ Sesi Durdur" : "▶ Sayfayı Dinle"}
                </button>
                <button
                  type="button"
                  className="quiet-button"
                  disabled={!readableRegions.length || selectedIndex >= readableRegions.length - 1}
                  onClick={() => moveRegion(1)}
                >
                  Sonraki Bölüm →
                </button>
                <button
                  type="button"
                  className="quiet-button"
                  aria-label={`Okuma hızı ${speed} çarpı. Değiştirmek için tıkla.`}
                  onClick={cycleSpeed}
                >
                  Hız: {speed}x
                </button>
                <button
                  type="button"
                  className="quiet-button"
                  aria-keyshortcuts="Alt+B"
                  onClick={saveCurrentBookmark}
                >
                  ★ Yer İmi
                </button>
              </div>
            </article>
          </div>
        )}
      </main>
    </div>
  );
}
