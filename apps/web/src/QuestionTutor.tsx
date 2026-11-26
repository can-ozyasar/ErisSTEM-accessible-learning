import { useEffect, useRef, useState } from "react";
import { useLearningSpeech } from "./useLearningSpeech";

type Source = { id: string; page: number; section: string; excerpt: string };
type EvidenceCard = { role: "primary" | "context" | "relation" | "contrast"; source_id: string; text: string };
type Reply = { session_id: string; stage: string; error_type: string; student_prompt: string; short_spoken_text: string; source_ids: string[]; abstain_reason: string | null; can_reveal_explanation: boolean; sources: Source[]; evidence_cards?: EvidenceCard[] };
type Entry = { message: string; response: Reply; selectedChoice: string | null };
type Recognition = { lang: string; continuous: boolean; interimResults: boolean; processLocally?: boolean;
  onresult: ((event: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onend: (() => void) | null; onerror: (() => void) | null; start: () => void; abort: () => void };
type RecognitionCtor = { new (): Recognition;
  available?: (settings: { langs: string[]; processLocally: boolean; quality: "command" }) => Promise<string>;
  install?: (settings: { langs: string[]; processLocally: boolean; quality: "command" }) => Promise<boolean> };

export function QuestionTutor({ api, questionId, selectedChoice }: { api: string; questionId: string; selectedChoice: string }) {
  const [message, setMessage] = useState("");
  const [entries, setEntries] = useState<Entry[]>([]);
  const [pending, setPending] = useState(false);
  const [notice, setNotice] = useState("");
  const [listening, setListening] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const recognition = useRef<Recognition | null>(null);
  const { speak, status: speechStatus } = useLearningSpeech(1);
  useEffect(() => () => { recognition.current?.abort(); }, []);
  const dictate = async () => {
    if (listening) { recognition.current?.abort(); return; }
    const browser = window as Window & { SpeechRecognition?: RecognitionCtor; webkitSpeechRecognition?: RecognitionCtor };
    const Ctor = browser.SpeechRecognition ?? browser.webkitSpeechRecognition;
    if (!Ctor?.available) { setNotice("Bu tarayıcı Türkçe cihaz içi konuşma tanımayı doğrulayamıyor. Metni yazabilirsin."); return; }
    const settings = { langs: ["tr-TR"], processLocally: true, quality: "command" as const };
    try {
      let state = await Ctor.available(settings);
      if (state === "downloadable" && Ctor.install) {
        setNotice("Türkçe cihaz içi dil paketi kuruluyor.");
        if (await Ctor.install(settings)) state = await Ctor.available(settings);
      }
      if (state !== "available") { setNotice("Türkçe cihaz içi tanıma hazır değil. Metni yazabilirsin."); return; }
      const session = new Ctor();
      if (!("processLocally" in session)) { setNotice("Cihaz içi tanıma doğrulanamadı. Metni yazabilirsin."); return; }
      session.lang = "tr-TR"; session.continuous = false; session.interimResults = false; session.processLocally = true;
      session.onresult = event => { const heard = event.results[0]?.[0]?.transcript?.trim(); if (heard) setMessage(heard.slice(0, 500)); };
      session.onerror = () => setNotice("Ses algılanamadı. Yeniden deneyebilir veya yazabilirsin.");
      session.onend = () => { setListening(false); recognition.current = null; };
      recognition.current = session; session.start(); setListening(true); setNotice("Mikrofon açık. Söylediğin metni göndermeden önce kontrol et.");
    } catch { setListening(false); setNotice("Mikrofon başlatılamadı. Metni yazabilirsin."); }
  };
  const ask = async (value: string, submitAnswer = false) => {
    if (pending || entries.length >= 12) return;
    setPending(true); setNotice("Birlikte düşünme yanıtı hazırlanıyor.");
    const turn = { message: value, session_id: sessionId, selected_choice: selectedChoice || null, submit_answer: submitAnswer };
    try {
      const response = await fetch(`${api}/v1/question-bank/student/questions/${questionId}/tutor`, {
        method: "POST", headers: { "X-Role": "student", "Content-Type": "application/json" }, body: JSON.stringify(turn),
      });
      if (!response.ok) throw Error("Yardım hizmeti kullanılamıyor.");
      const result = await response.json() as Reply;
      setSessionId(result.session_id); setEntries(previous => [...previous, { message: value, response: result, selectedChoice: turn.selected_choice }]); setMessage(""); setNotice("");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Yanıt alınamadı."); }
    finally { setPending(false); }
  };
  const clearSession = async () => {
    if (pending) return;
    recognition.current?.abort();
    if (sessionId) {
      setPending(true); setNotice("Konuşma oturumu siliniyor.");
      try {
        const response = await fetch(`${api}/v1/question-bank/student/questions/${questionId}/tutor/${encodeURIComponent(sessionId)}`, {
          method: "DELETE", headers: { "X-Role": "student" },
        });
        if (!response.ok) throw Error("Konuşma oturumu silinemedi.");
      } catch (error) {
        setNotice(error instanceof Error ? error.message : "Konuşma oturumu silinemedi.");
        setPending(false);
        return;
      }
    }
    setEntries([]); setSessionId(null); setMessage(""); setNotice("Konuşma oturumu silindi."); setPending(false);
  };
  return <section className="question-phase" aria-labelledby="tutor-title">
    <p className="phase-number">İSTEĞE BAĞLI / BİRLİKTE ÇÖZ</p><h3 id="tutor-title">Soru üzerine konuşalım</h3>
    <p>Yardım istediğinde soruyu birlikte inceleriz. Kaynak bilgisini kullanırız; doğru şıkkı hemen söylemeyiz.</p>
    <>
      <ol className="tutor-dialogue" aria-live="polite">{entries.map((entry, index) => <li key={index}>
        <p><strong>Sen:</strong> {entry.message}</p><p><strong>Destekçi:</strong> {entry.response.student_prompt}</p>
        {entry.response.evidence_cards && entry.response.evidence_cards.length > 0 && <details><summary>Bilgi bağlantıları ve MEB kanıtı</summary><ul>{entry.response.evidence_cards.map(card => <li key={`${card.role}-${card.source_id}`}><strong>{card.role === "primary" ? "Ana bilgi" : card.role === "relation" ? "Bilgi bağlantısı" : card.role === "context" ? "Bağlam" : "Şıkkı ayıran bilgi"}:</strong> {card.text}</li>)}</ul></details>}
        {entry.response.sources.length > 0 && <details><summary>Kaynağın PDF konumu</summary><ul>{entry.response.sources.map(source => <li key={`${source.page}-${source.excerpt}`}><strong>{source.section}, PDF s. {source.page}:</strong> {source.excerpt}</li>)}</ul></details>}
        <button type="button" className="quiet-button" onClick={() => speak(entry.response.short_spoken_text)}>Yanıtı dinle</button>
      </li>)}</ol>
      {entries.length < 12 && <form onSubmit={event => { event.preventDefault(); if (message.trim()) void ask(message.trim()); }}>
        <label>Ne düşünüyorsun?<textarea value={message} maxLength={500} onChange={event => setMessage(event.target.value)} placeholder="Örneğin: Soru hangi olayı soruyor? A şıkkındaki tarih doğru mu?" /></label>
        <button type="button" className="quiet-button" onClick={() => void dictate()}>{listening ? "Dinlemeyi durdur" : "Cihazda konuşarak yaz"}</button>
        <button type="submit" disabled={pending || !message.trim()}>Gönder</button>
        {entries.length >= 3 && selectedChoice && <button type="button" disabled={pending} onClick={() => void ask(message.trim() || "Yanıtımı kaynakla kontrol edelim.", true)}>Yanıtımı kontrol et</button>}
        {entries.length === 0 && <button type="button" className="quiet-button" disabled={pending} onClick={() => void ask("Bu soruyu beraber nasıl çözebiliriz?")}>İlk ipucunu iste</button>}
        {entries.length > 0 && <button type="button" className="quiet-button" disabled={pending} onClick={() => void clearSession()}>Konuşmayı sil</button>}
      </form>}
      <p role="status">{notice || speechStatus || (entries.length >= 12 ? "Bu sorudaki konuşma sınırına ulaştın. Şimdi kendi yanıtını ve gerekçeni yazabilirsin." : "")}</p>
    </>
  </section>;
}
