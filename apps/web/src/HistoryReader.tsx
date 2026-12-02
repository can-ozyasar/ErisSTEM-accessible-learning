import { useCallback, useEffect, useRef, useState } from "react";
import { emitContentPlayback, EXPLORE_READ_EVENT } from "./ExploreSpeech";
import { fetchAudio } from "./audio_cache";
import { useVoiceCaneScreen } from "./VoiceCane";

const API = import.meta.env.VITE_API_URL ?? "/api";
type Region = { id: string; kind: string; bbox: number[]; text: string; spoken_text: string; description: string | null; description_status: string; caption_id: string | null; reading_order: number };
type Page = { page: number; width: number; height: number; regions: Region[] };
type Book = { title: string; page_count: number; source_url: string; notice: string };

const labels: Record<string, string> = {
  heading: "Başlık", source_label: "Kaynak", paragraph: "Metin", visual: "Görsel", qr_code: "Karekod",
  question_or_instruction: "Soru veya yönerge", worksheet_label: "Çalışma alanı",
  citation: "Kaynakça", external_link: "Dış bağlantı",
};

export function HistoryReader({ onBack }: { onBack: () => void }) {
  const [book, setBook] = useState<Book | null>(null);
  const [pageNumber, setPageNumber] = useState(40);
  const [page, setPage] = useState<Page | null>(null);
  const [selectedId, setSelectedId] = useState("");
  const [status, setStatus] = useState("MEB kitabı yükleniyor.");
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [answer, setAnswer] = useState("");
  const [showEvidence, setShowEvidence] = useState(false);
  const audio = useRef<HTMLAudioElement | null>(null);
  const currentUrl = useRef<string | null>(null);
  const selection = useRef(0);
  const playbackActive = useRef(false);
  const setPlayback = useCallback((active: boolean) => {
    if (playbackActive.current === active) return;
    playbackActive.current = active;
    emitContentPlayback(active);
  }, []);
  useEffect(() => {
    void fetch(`${API}/v1/history/book`).then(r => { if (!r.ok) throw Error(); return r.json() as Promise<Book>; })
      .then(setBook).catch(() => setStatus("Tarih kitabı sunucuda bulunamadı."));
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    void fetch(`${API}/v1/history/pages/${pageNumber}`, { signal: controller.signal })
      .then(r => { if (!r.ok) throw Error(); return r.json() as Promise<Page>; })
      .then(value => { if (!controller.signal.aborted) { setPage(value); setSelectedId(""); setShowEvidence(false); setAnswer(""); setStatus(`${value.regions.length} kaynak bölümü bulundu.`); } })
      .catch(() => { if (!controller.signal.aborted) setStatus("Sayfa yüklenemedi."); });
    return () => controller.abort();
  }, [pageNumber]);
  useEffect(() => () => { selection.current++; audio.current?.pause(); if (currentUrl.current) URL.revokeObjectURL(currentUrl.current); setPlayback(false); }, [setPlayback]);
  const selected = page?.regions.find(region => region.id === selectedId) ?? null;

  const clearAudio = useCallback(() => {
    selection.current++;
    audio.current?.pause(); audio.current = null;
    if (currentUrl.current) URL.revokeObjectURL(currentUrl.current);
    currentUrl.current = null; setAudioUrl(null);
    setPlayback(false);
  }, [setPlayback]);

  const choose = useCallback((region: Region) => {
    clearAudio();
    setSelectedId(region.id);
    setShowEvidence(false);
    setAnswer("");
  }, [clearAudio]);

  const speak = useCallback(async (region: Region | null = selected) => {
    if (!region?.spoken_text) return;
    const serial = ++selection.current;
    audio.current?.pause();
    if (currentUrl.current) URL.revokeObjectURL(currentUrl.current);
    currentUrl.current = null; setAudioUrl(null);
    setPlayback(true);
    setStatus("Yerel Türkçe ses hazırlanıyor.");
    try {
      const data = await fetchAudio(`history:${pageNumber}:${region.id}:${region.spoken_text}`,
        `${API}/v1/history/pages/${pageNumber}/regions/${region.id}/audio`);
      const url = URL.createObjectURL(new Blob([data.slice(0)], { type: "audio/wav" }));
      if (serial !== selection.current) { URL.revokeObjectURL(url); return; }
      currentUrl.current = url; setAudioUrl(url);
      const player = new Audio(url); audio.current = player;
      player.onended = () => { if (serial === selection.current) { setPlayback(false); setStatus("Bölüm okundu."); } };
      player.onerror = () => { if (serial === selection.current) { setPlayback(false); setStatus("Yerel ses kullanılamadı. Metin ekran okuyucuyla erişilebilir."); } };
      await player.play(); if (serial === selection.current) setStatus("Seçili bölüm okunuyor.");
    } catch { if (serial === selection.current) { setPlayback(false); setStatus("Yerel ses kullanılamadı. Metin ekran okuyucuyla erişilebilir."); } }
  }, [pageNumber, selected, setPlayback]);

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
  const evidence = page?.regions.filter(region => region.reading_order < (selected?.reading_order ?? 0) && ["paragraph", "visual"].includes(region.kind)).slice(-5) ?? [];

  const go = useCallback((value: number) => {
    if (!book || value < 1 || value > book.page_count) return;
    clearAudio(); setPage(null); setSelectedId(""); setStatus(`Sayfa ${value} yükleniyor.`); setPageNumber(value);
  }, [book, clearAudio]);

  const moveRegion = useCallback((offset: number) => {
    if (!page?.regions.length) return;
    const current = page.regions.findIndex(region => region.id === selectedId);
    const nextIndex = current < 0 ? 0 : Math.max(0, Math.min(page.regions.length - 1, current + offset));
    const next = page.regions[nextIndex];
    if (next) { choose(next); void speak(next); }
  }, [choose, page, selectedId, speak]);

  useEffect(() => {
    const onShortcut = (event: KeyboardEvent) => {
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      const key = event.key.toLowerCase();
      if (key === "r") {
        event.preventDefault();
        const region = selected ?? page?.regions[0] ?? null;
        if (region) { if (!selected) choose(region); void speak(region); }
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
  }, [book, choose, clearAudio, go, moveRegion, page, pageNumber, selected, speak]);

  const selectedIndex = page?.regions.findIndex(region => region.id === selectedId) ?? -1;

  useVoiceCaneScreen({
    screenId: `history-p-${pageNumber}`,
    arrivalMessage: `Dokuzuncu sınıf tarih kitabı, sayfa ${pageNumber}. Okumak için oku veya sonraki sayfa diyebilirsin.`,
    whereAmI: () => `Tarih kitabının ${pageNumber}. sayfasındasın. Bu sayfada ${page?.regions.length ?? 0} bölüm var. ${selectedIndex >= 0 ? `${selectedIndex + 1}. bölüm seçili.` : "Henüz bölüm seçmedin."}`,
    whatCanIDo: () => "Seçili bölümü oku, sonraki bölüm, sonraki sayfa, sayfa kırk iki veya ana menüye dön diyebilirsin.",
    examples: ["seçili bölümü oku", "sonraki bölüm", "sonraki sayfa", "sayfa kırk iki"],
    available: ["back", "stop_audio", ...(book ? ["go_page" as const] : []), ...(book && pageNumber < book.page_count ? ["next_page" as const] : []), ...(pageNumber > 1 ? ["previous_page" as const] : []), ...(page?.regions.length ? ["select_region" as const, "read_selected" as const] : []), ...(page?.regions.length && selectedIndex < page.regions.length - 1 ? ["next_unit" as const] : []), ...(selectedIndex > 0 ? ["previous_unit" as const] : [])],
    onCommand: command => {
      if (command.kind === "next_page") go(pageNumber + 1);
      else if (command.kind === "previous_page") go(pageNumber - 1);
      else if (command.kind === "go_page") { if (book && command.number <= book.page_count) go(command.number); else setStatus("Kitapta o numarada sayfa yok."); }
      else if (command.kind === "next_unit") moveRegion(1);
      else if (command.kind === "previous_unit") moveRegion(-1);
      else if (command.kind === "select_region") { const region = page?.regions[command.number - 1]; if (region) { choose(region); void speak(region); } else setStatus("Bu sayfada o numarada bölüm yok."); }
      else if (command.kind === "read_selected") { const region = selected ?? page?.regions[0]; if (region) { if (!selected) choose(region); void speak(region); } else setStatus("Önce bir bölüm seçin."); }
      else if (command.kind === "stop_audio") { clearAudio(); setStatus("Ses durduruldu."); }
      else if (command.kind === "back") { clearAudio(); onBack(); }
    },
  });

  return <><a className="skip" href="#history-main">İçeriğe geç</a><header><p className="brand">Eriş<span>STEM</span> · Tarih kitabı</p></header><main id="history-main" className="history-shell"><button className="quiet-action" type="button" onClick={() => { clearAudio(); onBack(); }}>← Ana menü</button><h1 tabIndex={-1}>{book?.title ?? "Tarih kitabı"}</h1><p className="status-banner history-status" role="status">{status}</p>
    <nav className="history-navigation" aria-label="Kitap sayfaları"><button type="button" onClick={() => go(pageNumber - 1)} disabled={pageNumber <= 1}>← Önceki sayfa</button><strong>Sayfa {pageNumber}<span aria-hidden="true"> / {book?.page_count ?? "…"}</span></strong><button type="button" onClick={() => go(pageNumber + 1)} disabled={!book || pageNumber >= book.page_count}>Sonraki sayfa →</button><details><summary>Sayfaya git ve kaynak bilgisi</summary><label>PDF sayfası <input type="number" min={1} max={book?.page_count ?? 263} value={pageNumber} onChange={event => go(Number(event.target.value))} /></label>{book?.source_url && <p className="source-note"><a href={book.source_url} target="_blank" rel="noreferrer">MEB resmî kitap sayfası</a></p>}</details></nav>

    <div className="audio-toggle-row">
      <button type="button" className="primary-action" aria-keyshortcuts="Alt+R" onClick={() => { const region = selected ?? page?.regions[0] ?? null; if (region) { if (!selected) choose(region); void speak(region); } }}>▶ Bölümü oku</button>
      <button type="button" className="quiet-button" aria-keyshortcuts="Alt+Down" onClick={() => moveRegion(1)} disabled={!page?.regions.length}>Sonraki bölüm</button>
      {audioUrl && <button type="button" className="quiet-button" aria-keyshortcuts="Alt+X" onClick={() => { clearAudio(); setStatus("Ses durduruldu."); }}>■ Durdur</button>}
    </div>

    {page && <div className="history-layout"><section aria-label={`Sayfa ${pageNumber} görseli`}><div className="history-page" style={{ aspectRatio: `${page.width}/${page.height}` }}><img src={`${API}/v1/history/pages/${pageNumber}/image`} alt={`Tarih kitabının PDF sayfası ${pageNumber}; seçilebilir alanlar metin listesinde de sunulur.`} />{page.regions.map(region => <button key={region.id} type="button" className={`history-hotspot ${selectedId === region.id ? "history-hotspot-selected" : ""}`} style={{ left: `${region.bbox[0] / page.width * 100}%`, top: `${region.bbox[1] / page.height * 100}%`, width: `${(region.bbox[2] - region.bbox[0]) / page.width * 100}%`, height: `${(region.bbox[3] - region.bbox[1]) / page.height * 100}%` }} data-explore-read-id={region.id} data-explore-summary={`${labels[region.kind] ?? region.kind}. Sayfadaki kaynak bölümü`} onClick={() => choose(region)} aria-label={`${labels[region.kind] ?? region.kind}: ${region.text || region.spoken_text}`} title={labels[region.kind] ?? region.kind} />)}</div></section><aside className="history-panel"><h2>Sayfadaki bölümler</h2><ol>{page.regions.map(region => <li key={region.id}><button type="button" data-explore-read-id={region.id} data-explore-summary={`${labels[region.kind] ?? region.kind}. Sayfadaki kaynak bölümü`} className={selectedId === region.id ? "history-selected" : ""} onClick={() => choose(region)}>{labels[region.kind] ?? region.kind}: {(region.text || region.spoken_text).slice(0, 110)}</button></li>)}</ol>{selected && <section className="history-detail" aria-live="polite"><h3>Seçili bölüm: {labels[selected.kind] ?? selected.kind}</h3><p>{selected.text || selected.spoken_text}</p>{selected.kind === "visual" && <p className="source-note">{selected.description ? selected.description : "Görselin ayrıntılı betimlemesi henüz doğrulanmadı."}</p>}{selected.kind === "external_link" && <a href={selected.text} target="_blank" rel="noreferrer">Bağlantıyı aç</a>}<div className="student-actions"><button type="button" onClick={() => void speak()} disabled={!selected.spoken_text}>Seçili bölümü seslendir</button>{audioUrl && <button type="button" className="danger-button" onClick={() => { clearAudio(); setStatus("Ses durduruldu."); }}>Durdur</button>}</div></section>}</aside></div>}
    {page && prompts.length > 0 && <details className="compact-disclosure"><summary>Kitap içi soru-cevap çalışması ({prompts.length} soru)</summary><section className="history-study"><label>Soru seç <select value={selected?.kind === "question_or_instruction" ? selected.id : ""} onChange={event => { const region = prompts.find(item => item.id === event.target.value); if (region) choose(region); }}><option value="">Bir soru seçin</option>{prompts.map(region => <option key={region.id} value={region.id}>{region.text.slice(0, 125)}</option>)}</select></label>{selected?.kind === "question_or_instruction" && <><button type="button" onClick={() => void speak()}>Soruyu sesli oku</button><label>Yanıtım <textarea value={answer} onChange={event => setAnswer(event.target.value)} placeholder="Yanıtınızı burada taslaklayın." /></label><button type="button" onClick={() => setShowEvidence(!showEvidence)}>{showEvidence ? "Kaynak ipuçlarını gizle" : "Kaynak ipuçlarını göster"}</button>{showEvidence && <ul>{evidence.map(region => <li key={region.id}><button type="button" data-explore-read-id={region.id} data-explore-summary={`${labels[region.kind]}. Kaynak ipucu`} onClick={() => choose(region)}>{labels[region.kind]}: {region.text.slice(0, 160) || region.spoken_text.slice(0, 160)}</button></li>)}</ul>}</>}</section></details>}
  </main></>;
}
