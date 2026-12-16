/** Local-only MEB textbook reading memory: last position, audio bookmarks, and studied pages. */

export type ReadingBookmark = {
  id: string;
  bookId: string;
  bookTitle: string;
  page: number;
  snippet: string;
  createdAt: string;
};

export type LastReadingPosition = {
  bookId: string;
  bookTitle: string;
  page: number;
  updatedAt: string;
};

type ReadingStore = {
  last: LastReadingPosition | null;
  bookmarks: ReadingBookmark[];
  visitedPages: Record<string, number[]>;
};

const STORAGE_KEY = "eristem:meb-reading:v1";

function readStore(): ReadingStore {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return { last: null, bookmarks: [], visitedPages: {} };
    const parsed = JSON.parse(raw) as Partial<ReadingStore>;
    return {
      last: parsed.last ?? null,
      bookmarks: Array.isArray(parsed.bookmarks) ? parsed.bookmarks.slice(0, 60) : [],
      visitedPages: parsed.visitedPages && typeof parsed.visitedPages === "object" ? parsed.visitedPages : {},
    };
  } catch {
    return { last: null, bookmarks: [], visitedPages: {} };
  }
}

function writeStore(store: ReadingStore): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(store));
  } catch {
    // storage may be unavailable
  }
}

export function loadLastPosition(): LastReadingPosition | null {
  return readStore().last;
}

export function recordReadingVisit(bookId: string, bookTitle: string, page: number): void {
  const store = readStore();
  store.last = { bookId, bookTitle, page, updatedAt: new Date().toISOString() };
  const list = Array.isArray(store.visitedPages[bookId]) ? store.visitedPages[bookId] : [];
  if (!list.includes(page)) {
    store.visitedPages[bookId] = [...list, page].slice(-500);
  }
  writeStore(store);
}

export function listBookmarks(bookId?: string): ReadingBookmark[] {
  const all = readStore().bookmarks;
  return bookId ? all.filter(b => b.bookId === bookId) : all;
}

export function addBookmark(bookId: string, bookTitle: string, page: number, snippet: string): ReadingBookmark[] {
  const store = readStore();
  const cleanSnippet = snippet.replace(/\s+/g, " ").trim().slice(0, 120) || `Sayfa ${page}`;
  const item: ReadingBookmark = {
    id: `${bookId}:${page}:${Date.now()}`,
    bookId,
    bookTitle,
    page,
    snippet: cleanSnippet,
    createdAt: new Date().toISOString(),
  };
  store.bookmarks = [item, ...store.bookmarks.filter(b => !(b.bookId === bookId && b.page === page))].slice(0, 40);
  writeStore(store);
  return store.bookmarks;
}

export function removeBookmark(id: string): ReadingBookmark[] {
  const store = readStore();
  store.bookmarks = store.bookmarks.filter(b => b.id !== id);
  writeStore(store);
  return store.bookmarks;
}

export function getReadingStats(): { totalPagesStudied: number; byBook: Record<string, number>; bookmarkCount: number } {
  const store = readStore();
  const byBook: Record<string, number> = {};
  let total = 0;
  for (const [bid, pages] of Object.entries(store.visitedPages)) {
    const cnt = Array.isArray(pages) ? pages.length : 0;
    byBook[bid] = cnt;
    total += cnt;
  }
  return { totalPagesStudied: total, byBook, bookmarkCount: store.bookmarks.length };
}
