# ErişSTEM — CV Katkı Özeti (v2 · 16 Aralık 2026)

Görme engelli ve lise/YKS öğrencileri için **MEB kaynaklarına bağlı yapay zekâ tarih koçu**, **sesli kitaplık**, **çevrimdışı sesli kontrol** ve **tam yığın erişilebilir öğrenme platformu**.

---

## 1. Doğrudan CV’ye Kopyalanabilir Kısa Bloklar

### Türkçe (AI / Full-Stack Özeti)
- **ErişSTEM — Erişilebilir Yapay Zekâ Öğrenme Platformu (`Python`, `FastAPI`, `React/TypeScript`, `Electron`, `PyTorch/PEFT`, `llama.cpp`, `vLLM`, `ONNX Runtime`, `Docker`):**
  - Görme engelli YKS/AYT öğrencileri için MEB onaylı `5` ders kitabını (`1.462` sayfa) sürekli sesli kitap akışı, `0.85x–2.0x` hız kontrolü, ünite atlama, kitap içi tam metin arama, sesli yer imi ve `Liblouis` (`tr-g1.ctb`) Türkçe Braille desteğiyle erişilebilir hâle getirdim; gerçek deneme geçmişine dayalı **Öğrenci Gelişimi, Sesli Özet ve Hata Defteri** ekranını geliştirdim.
  - `Qwen/Qwen3-14B` ve `8B` modellerini `A100` üzerinde tam `BF16 DoRA+rsLoRA`, `On-Policy SimPO` ve sıfır ezberli çok turlu `v4` SFT (`341` diyalog / `876` öğretmen turu; `eval_loss: 0,9853 -> 0,7560`, `PPL=2,13`, eğitim–doğrulama farkı `0,05`) ile eğittim; `llama.cpp` (`Q8_0` / `Q4_K_M` GGUF) ve `vLLM FP8` (`L4 24GB`) sunumunda `TTFT p50=473–550 ms`, `0/108` uydurma tarih, `0/108` biçim/kesilme hatası elde ettim.
  - Çok aşamalı **Hybrid RAG** (`BM25 + Qwen3-Embedding-4B / BGE-M3 + RRF`) ile `2.990` MEB parçasında Recall@3’ü `0,5309`’dan **`0,7284`**’e çıkardım; çalışma zamanında `SocraGate`, doğrulanmış öğretmen bilgi notu, sızıntı/tekrar koruması ve dengeli niyet yönlendiricisiyle pedagojik doğruluğu güvenceye aldım.
  - Çevrimdışı 2 katmanlı Türkçe sesli komut motoru (`intent_engine.ts` `p95=3,9 ms` + fine-tuned **BERTurk 110M ONNX INT8** `106,3 MB`, `p50=33,7 ms`, held-out `%97,30`), yerel `Vosk` / `faster-whisper` STT, yerel `Piper TTS` (`486` doğrulanan WAV, cache’li API `p95=11,74 ms`) ve paketli **Linux `.deb` Electron** masaüstü uygulamasını uçtan uca üretime aldım.

### English (Ready-to-Paste Resume Block)
- **ErişSTEM — Accessible AI Tutoring & Voice-First Learning Platform (`FastAPI`, `React/TS`, `Electron`, `PyTorch/PEFT`, `llama.cpp`, `vLLM`, `ONNX`, `Docker`):**
  - Built an end-to-end accessible YKS/AYT History platform for visually impaired students featuring `5` MEB textbooks (`1,462` pages) with continuous audiobook playback (`0.85x–2.0x`), auto-extracted unit TOC, full-text search, audio bookmarks, `Liblouis` Grade-1 Turkish Braille, and a voice-narrated **Student Progress & Mistake Notebook** dashboard.
  - Fine-tuned `Qwen/Qwen3-14B` (`A100`, `BF16 DoRA+rsLoRA`) across `On-Policy SimPO` (`+11.11 pts` single-pass compliance, `96.30%` final compliance on `108` sealed cases) and zero-overfit multi-turn `v4` SFT (`341` dialogues / `876` turns; monotonic `eval_loss: 0.9853 -> 0.7560`, `PPL=2.13`); deployed on `L4 24GB` via `llama.cpp` (`Q8_0`/`Q4_K_M` GGUF) and `vLLM FP8` (`TTFT p50=473–550 ms`, `0/108` hallucinated dates/formatting errors), paired with `SocraGate`, verified teacher rationales, and anti-repeat/leak-retry guards.
  - Improved Turkish textbook retrieval (`2,990` chunks) from `0.5309` BM25 to **`0.7284` Recall@3** via `Qwen3-Embedding-4B` + `RRF`; built a 2-tier offline Turkish voice intent router (`<4 ms` deterministic + **BERTurk 110M ONNX INT8** `106.3 MB`, `p50=33.7 ms` — **`22.4x` faster** than `qwen2.5:1.5b` on CPU, `97.30%` held-out acc), offline `Vosk`/`faster-whisper` STT, local `Piper TTS` (`11.74 ms` cached API `p95`), and a packaged Linux `.deb` Electron desktop app.

---

## 2. Alana Göre Somut Katkılar (Detayları Kaçırmadan)

### A. LLM Eğitimi, Hizalama ve Sunum (`PyTorch`, `PEFT`, `DoRA+rsLoRA`, `SimPO`, `llama.cpp`, `vLLM`)
- **Çok Aşamalı Model Evrimi (`v1 QLoRA -> v2 SimPO -> v3 14B/8B -> v4 Çok Turlu Doğal Öğretmen`):**
  - `NF4 4-bit QLoRA` (T4) ve `14B -> 4B` sequence-level damıtma ablasyonlarından tam `BF16 DoRA+rsLoRA` (`A100`) hattına geçildi.
  - `v2 On-Policy SimPO` (`224` çift, `mean_logp_margin=+4,4956`) ile `108` kilitli senaryoda tek geçiş uyumu `%84,26 -> %95,37`, nihai `SocraGate + Self-Repair` uyumu **`%96,30`** oldu.
  - Canlı kullanıcı testleri ve 18 soruluk kör uzman incelemesi (`14B v3`: `0%` yanlış kaynak; ancak `98,15%` zorunlu soru ekiyle robotikleşme tespit edildi) sonrası `v4` çok turlu doğal öğretmen veri seti (`310` train / `31` dev, `876` asistan turu, `0` tek turlu örnek) tasarlandı; `r=16, lr=1.5e-5, 2 epoch` ile **`eval_loss=0,7560`** (`train=0,7027`, sıfır ezber) elde edildi.
- **L4 GPU Üretim Sunumu & Nicemleme Kıyaslaması (`llama.cpp` GGUF + `vLLM FP8`):**
  - `14B v3 Q8_0`, `14B v3 Q4_K_M`, `8B v3 Q8_0` ve `14B v4 Q8_0` aynı `108` kilitli testte kıyaslandı; `14B v4 Q8_0` (`L4 24GB`) ile **`TTFT p50=550 ms`**, `p50/p95=5,24s/7,85s` (`p95` yarıya indi), soru eki oranı `%98,15 -> %12,96`, uydurma tarih/liste/kesilme **`0/108`** olarak ölçüldü.
- **Çalışma Zamanı Pedagoji & Güvenlik Katmanı (`Zero Train-Serve Skew`):**
  - Tek paylaşımlı istem oluşturucu (`tutor_prompting.py`), deterministik `SocraGate` + `Self-Repair`, dengeli öğrenci niyet yönlendiricisi (`bilmiyorum` -> mini öğretim; doğru tahmin -> anında onay; açık talep -> çözüm), 49 soruluk doğrulanmış gizli öğretmen çözüm notu, şık sızıntısı ve `%72+` tekrar koruması eklendi.

### B. RAG, Kanıt Kürasyonu ve Veri Bütünlüğü (`BM25`, `Qwen3-Embedding-4B`, `BGE-M3`, `RRF`)
- **Hibrit Arama Ablasyonu:** `2.990` MEB ders kitabı parçasında `BM25` (`0,5309`), `BGE-M3` (`0,6173`, `p95=37,91 ms`), `Qwen3-Embedding-4B` (**`0,7284`** Recall@3) ve `RRF` füzyonu ölçüldü.
- **Kürasyon & Doğrulama:** Deneme 1–5 (`49` soru) kanıt demetlerindeki `45` ilgisiz/teğetsel MEB parçası ayıklandı; kaynak PDF cevap anahtarındaki basım hatası tespit edilip SHA-256 katalog bütünlüğü korunarak düzeltildi.

### C. Ses Teknolojileri: TTS, STT ve Çevrimdışı Sesli Komut Yönlendirici (`Piper`, `Vosk`, `faster-whisper`, `BERTurk ONNX INT8`)
- **Yerel TTS (`Piper TTS`):** `tr_TR-dfki-medium` ile `486/486` doğrulanmış WAV ses varlığı, cache’li API **`p95=11,74 ms`**, içerik değişikliğinde otomatik checksum geçersizleştirme.
- **Çevrimdışı STT & Uyandırma (`VoiceCane`):** Masaüstü uygulamasında `Vosk` Türkçe uyandırma motoru + `faster-whisper` dikte hattı; klavyesiz ve internetsiz tam sesli gezinme.
- **2 Katmanlı Yerel Niyet Yönlendirici (`60+` sınıf):**
  - Katman 1 (`intent_engine.ts`): Held-out **`%99,1`**, `0/36` yanlış aksiyon, **`p95=3,9 ms`**.
  - Katman 2 (**BERTurk 110M ONNX Dynamic INT8**, `106,3 MB`, `204,9 MB` RSS): Yerel CPU’da (`Ryzen 7 5700U`) `qwen2.5:1.5b` (Ollama) tabanına göre **`p50`’de `22,4x`** (`755 ms -> 33,7 ms`), **`p95`’te `200x`** (`7.123 ms -> 35,6 ms`) hızlanma, `~5x` daha az RAM ve zor serbest cümlelerde `%26,1 -> %65,2–%73,9` doğruluk artışı (ayrıca yerli `BILGEM-AI/Bilge-embedding-1B` LoRA ile kıyaslandı).

### D. Erişilebilirlik, Tam Yığın Platform ve Masaüstü Dağıtım (`FastAPI`, `PostgreSQL`, `React/TS`, `Electron`, `Liblouis`, `Docker`)
- **5 Kitaplık MEB Tarih Kitaplığı (`1.462` sayfa):** `PyMuPDF` ile koordinatlı bölge ayrıştırma, otomatik ünite/tema içindekiler, tam metin arama, sürekli sesli kitap okuma (`Alt+A`), hız seçici (`0.85x–2.0x`), sesli yer imi (`Alt+B`) ve kaldığı yerden devam.
- **Öğrenci Gelişimi & Hata Defteri:** `PostgreSQL`’deki gerçek deneme oturumlarından konu/deneme bazlı başarı haritası, ARIA `progressbar`, tek tıkla sesli gelişim özeti (`Alt+R`) ve yanlış sorudan doğrudan ilgili MEB kitabında aramaya geçiş köprüsü.
- **Braille & Ekran Okuyucu Mimarisi:** `Liblouis` (`tr-g1.ctb`) Türkçe 1. derece Braille dönüştürme, ARIA live bölgeleri, klavye kısayolları, yüksek kontrast/karanlık mod ve `ExploreSpeech` odak anlatımı.
- **Üretim Altyapısı & Test:** `7` servisli `Docker Compose` yığını (`api`, `web`, `db`, `tts`, `worker`, `exam-maintenance`), `314+` API + `15` Web/E2E test dosyası, paketli **Linux `.deb` Electron** masaüstü uygulaması (`eristem-desktop_0.1.0_amd64.deb`).

---

## 3. Tek Bakışta Doğrulanmış Metrik Özeti

| Bileşen | Teknoloji | Ölçülen Sonuç |
| :--- | :--- | :--- |
| **LLM Koç (v2 SimPO)** | `Qwen3-14B` BF16 `DoRA+rsLoRA` + `SimPO`, `vLLM FP8` | `108` kilitli test: nihai uyum **`%96,30`**, `TTFT p50=473,1 ms`, erken ifşa **`%0,93`** |
| **LLM Koç (v4 Çok Turlu)** | `Qwen3-14B` BF16 `DoRA+rsLoRA`, `llama.cpp Q8_0` (L4) | `eval_loss=0,7560` (`PPL=2,13`), `TTFT p50=550 ms`, `p95=7,85s`, uydurma tarih **`0/108`** |
| **RAG / Arama** | `Qwen3-Embedding-4B` + `BM25` + `RRF` (`2.990` chunk) | Recall@3 **`0,7284`** (`BM25`: `0,5309`, `BGE-M3`: `0,6173`) |
| **Sesli Komut (ONNX)** | `BERTurk 110M ONNX INT8` + `intent_engine.ts` | CPU `p50=33,7 ms` (**`22,4x`** hızlı), `p95=35,6 ms` (**`200x`**), held-out **`%97,30`** |
| **Yerel TTS** | `Piper TTS` (`tr_TR-dfki-medium`) | `486/486` geçerli WAV, cache’li API **`p95=11,74 ms`** |
| **MEB Kitaplık & Gelişim** | `PyMuPDF` + `FastAPI` + `React/TS` + `Electron (.deb)` | `5` MEB kitabı (**`1.462`** sayfa), sürekli sesli akış, tam metin arama, hata defteri |
