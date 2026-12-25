import { useCallback, useEffect, useRef, useState } from "react";

type Job = {
  id: string;
  status: string;
  voice_version: string;
  created_at: string;
  model: string | null;
  synthesis_ms: number | null;
  audio_available: boolean;
  error_code: string | null;
};

export function KaggleTtsPlayback({ api }: { api: string }) {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [message, setMessage] = useState("Üretilen sesler aranıyor.");
  const [playing, setPlaying] = useState<string | null>(null);
  const audio = useRef<HTMLAudioElement | null>(null);

  const load = useCallback(async () => {
    setMessage("Üretilen sesler aranıyor.");
    try {
      const response = await fetch(`${api}/v1/teacher/kaggle-tts/jobs`, { headers: { "X-Role": "teacher" } });
      if (!response.ok) throw new Error("jobs");
      const next = await response.json() as Job[];
      setJobs(next);
      setMessage(next.some(job => job.audio_available) ? "Hazır bir sesi Dinle düğmesiyle açabilirsin." : "Henüz dinlenebilir bir ses yok. İşler Kaggle'da tamamlandığında Yenile'ye bas.");
    } catch {
      setMessage("Ses listesi alınamadı. Yerel uygulamanın çalıştığını kontrol et.");
    }
  }, [api]);

  useEffect(() => {
    queueMicrotask(() => {
      void load();
    });
    return () => {
      audio.current?.pause();
    };
  }, [load]);

  const play = async (job: Job) => {
    audio.current?.pause();
    setPlaying(job.id);
    setMessage("Ses dosyası hazırlanıyor.");
    try {
      const response = await fetch(`${api}/v1/teacher/kaggle-tts/jobs/${encodeURIComponent(job.id)}/audio`, { headers: { "X-Role": "teacher" } });
      if (!response.ok) throw new Error("audio");
      const url = URL.createObjectURL(await response.blob());
      const player = new Audio(url);
      audio.current = player;
      player.onended = () => { URL.revokeObjectURL(url); setPlaying(null); setMessage("Ses tamamlandı."); };
      await player.play();
      setMessage("Ses çalıyor.");
    } catch {
      setPlaying(null);
      setMessage("Ses çalınamadı. Yenileyip tekrar dene.");
    }
  };

  return <main className="teacher tts-playback"><header><p className="brand">ErişSTEM</p><h1>Kaggle TTS ses testi</h1><p>Bu alan yalnız öğretmen testi içindir; öğrenciye görünmez. Metinler burada gösterilmez, sadece üretilmiş ses dinlenir.</p></header>
    <div className="tts-playback-actions"><button type="button" onClick={() => void load()}>Yenile</button><a href="?mode=teacher">Öğretmen alanına dön</a></div>
    <p role="status" className="notice">{message}</p>
    <section aria-label="Son TTS işleri" className="tts-job-list">{jobs.map(job => <article key={job.id} className="tts-job"><div><h2>{job.status === "succeeded" ? "Ses hazır" : job.status}</h2><p>{new Date(job.created_at).toLocaleString("tr-TR")} · {job.voice_version}</p><p>{job.model ?? "Model bilgisi bekleniyor"}{job.synthesis_ms !== null ? ` · ${job.synthesis_ms} ms` : ""}{job.error_code ? ` · Hata: ${job.error_code}` : ""}</p></div><button type="button" disabled={!job.audio_available || playing === job.id} onClick={() => void play(job)}>{playing === job.id ? "Çalıyor…" : job.audio_available ? "Dinle" : "Henüz hazır değil"}</button></article>)}</section>
  </main>;
}
