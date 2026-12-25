# ErişSTEM — CV Katkı Özeti (Final · 25 Aralık 2026)

Görme engelli ve lise/YKS öğrencileri için **MEB kaynaklarına bağlı yapay zekâ tarih koçu**, **hibrit sesli kitaplık**, **çevrimdışı sesli kontrol** ve **tam yığın erişilebilir öğrenme platformu**.

---

## 1. Doğrudan CV’ye Kopyalanabilir Kısa Bloklar

### Türkçe (AI / Full-Stack Özeti)
- **ErişSTEM — Erişilebilir Yapay Zekâ Öğrenme Platformu (`Python`, `FastAPI`, `React/TypeScript`, `Electron`, `PyTorch/PEFT`, `llama.cpp`, `vLLM`, `ONNX Runtime`, `Docker`):**
  - Görme engelli YKS/AYT öğrencileri için MEB onaylı `5` ders kitabını (`1.462` sayfa) sürekli sesli kitap akışı (`0.85x–2.0x`), ünite atlama, tam metin arama, sesli yer imi, her sayfada sesli **"Neredeyim?"** bağlam anlatımı ve `Liblouis` (`tr-g1.ctb`) Türkçe Braille desteğiyle erişilebilir hâle getirdim; gerçek deneme geçmişine dayalı **Öğrenci Gelişimi ve Hata Defteri** ekranını geliştirdim.
  - `Qwen/Qwen3-14B` modelini `A100` üzerinde `BF16 DoRA+rsLoRA` ile **sıfır çelişkili tur bazlı unrolling (`last-assistant-only` kayıp)** ve **yerleşik Türkçe `<think>...</think>` iç kontrol** mimarisiyle eğittim (`92` benzersiz soru, `483` SFT + `290` dengeli SimPO çifti, kısmi-kanıt dürüstlüğü, `closed_test` ile `0` çakışma); `v5.1 -> v5.2-SimPO -> v5.2-SFT` ablasyonuyla aşırı SimPO itmesinin (`margin=+1,125`) dil sertleşmesine yol açtığını kanıtlayıp **`14b-v52-sft` (`Q8_0 GGUF`, `L4 24GB`, Hugging Face: `canoz3/eristem-history-coach-14b-v52-sft`)** modelini üretime aldım: `108` kilitli korumalı testte **`%80,56` sözleşme geçişi**, **`%0,0` kanıtsız uydurma**, `TTFT p50=1,53 sn` ve `36` kör uzman örneğinde `0/36` ağır halüsinasyon / `0/36` 3. şahıs sızıntısı elde ettim.
  - Çok aşamalı **Hybrid RAG** (`BM25 + Qwen3-Embedding-4B / BGE-M3 + RRF`) ile `2.990` MEB parçasında Recall@3’ü `0,5309`’dan **`0,7284`**’e çıkardım; çalışma zamanında `SocraGate`, `Self-Repair`, doğrulanmış öğretmen bilgi notu ve `<think>` ayıklama hattıyla pedagojik güvenliği sağladım.
  - Çevrimdışı 2 katmanlı Türkçe sesli komut motoru (`intent_engine.ts` `p95=3,9 ms` + fine-tuned **BERTurk 110M ONNX INT8** `106,3 MB`, `p50=33,7 ms`, held-out `%97,30`, Hugging Face yayını: `canoz3/eristem-voice-intent-router-berturk-int8`), yerel `Vosk` / `faster-whisper` STT, hibrit **Chatterbox V5** (önbellekli statik yönlendirme/sorular) + yerel **Piper TTS** (canlı koç, cache’li API `p95=11,74 ms`) ve paketli **Linux `.deb` Electron** masaüstü uygulamasını uçtan uca üretime aldım.

### English (Ready-to-Paste Resume Block)
- **ErişSTEM — Accessible AI Tutoring & Voice-First Learning Platform (`FastAPI`, `React/TS`, `Electron`, `PyTorch/PEFT`, `llama.cpp`, `vLLM`, `ONNX`, `Docker`):**
  - Built an end-to-end accessible YKS/AYT History platform for visually impaired students featuring `5` MEB textbooks (`1,462` pages) with continuous audiobook playback (`0.85x–2.0x`), auto-extracted unit TOC, full-text search, audio bookmarks, page-aware **"Where Am I?"** narration, `Liblouis` Grade-1 Turkish Braille, and a voice-narrated **Student Progress & Mistake Notebook** dashboard.
  - Fine-tuned `Qwen/Qwen3-14B` on `A100` (`BF16 DoRA+rsLoRA`) using **zero-contradiction per-turn unrolling (`last-assistant-only` loss)** and native Turkish `<think>...</think>` reasoning (`92` unique questions, `483` SFT + `290` SimPO pairs, partial-evidence honesty, `0` overlap with `closed_test`); through controlled `v5.1 -> v5.2-SimPO -> v5.2-SFT` ablations, diagnosed SimPO over-sharpening (`margin=+1.125`) and shipped **`14b-v52-sft` (`Q8_0 GGUF` on `L4 24GB`, Hugging Face: `canoz3/eristem-history-coach-14b-v52-sft`)** achieving **`80.56%` guarded compliance**, **`0.0%` ungrounded rate**, `TTFT p50=1.53s` across `108` sealed cases, and `0/36` hallucinations / `0/36` 3rd-person meta leaks in word-for-word blind audits.
  - Improved Turkish textbook retrieval (`2,990` chunks) from `0.5309` BM25 to **`0.7284` Recall@3** via `Qwen3-Embedding-4B` + `RRF`; built and published on Hugging Face (`canoz3/eristem-voice-intent-router-berturk-int8`) a 2-tier offline Turkish voice intent router (`<4 ms` deterministic + **BERTurk 110M ONNX INT8** `106.3 MB`, `p50=33.7 ms` — **`22.4x` faster** than `qwen2.5:1.5b` on CPU, `97.30%` held-out acc), offline `Vosk`/`faster-whisper` STT, hybrid **Chatterbox V5** + local **Piper TTS** (`11.74 ms` cached API `p95`), and a packaged Linux `.deb` Electron desktop app.

---

## 2. Alana Göre Somut Katkılar (Detayları Kaçırmadan)

### A. LLM Eğitimi, Hizalama, Ablasyon ve Sunum (`PyTorch`, `PEFT`, `DoRA+rsLoRA`, `SimPO`, `llama.cpp`, `vLLM`)
- **Ölçümlü Model Evrimi (`v1 QLoRA -> v2 SimPO -> v3/v4 -> v5.1 -> v5.2-SimPO -> v5.2-SFT`):**
  - `NF4 4-bit QLoRA` (T4) ve `14B -> 4B` damıtma deneylerinden `A100` üzerinde tam `BF16 DoRA+rsLoRA` hattına geçildi.
  - Kör uzman incelemelerinde `v3`'ün aşırı soru-soran kalıba sıkıştığı (`%98,15` soru eki), `v4`'ün ise çok turlu kayıp çelişkisi nedeniyle `14/18` erken cevap ifşasına kaydığı tespit edildi.
  - **`v5` Mimari Kırılımı:** Tüm diyaloglar tur bazlı sıfır çelişkili öneklerle (`last-assistant-only` kayıp) açıldı; resmi `Qwen3` düşünme örneklemesi (`temp=0.6, top_p=0.95, top_k=20, repeat_penalty=1.0`, `--reasoning-format none`) ve kısa Türkçe `<think>...</think>` iç kontrol bloğu eklendi.
  - **`v5.2` Veri Hijyeni & Ablasyon Kararı:** `v5.1`'de yakalanan 3. şahıs `<think>` başlangıcı (`%78,1 -> %0`), ipuçlarında kaynak dışı özel isim (`%17,5 -> %0`) ve kısmi kanıtta terim uydurma sorunları `92` benzersiz soruda (`80` eğitim / `12` doğrulama, `483` SFT / `290` SimPO) temizlendi. `v5.2-SimPO` (`38` adım, `margin=+1,125`) ile `v5.2-SFT` (`eval_loss=1,0638`) aynı `36` kör soruda kelimesi kelimesine kıyaslandı; aşırı SimPO itmesinin dil doğallığını sertleştirdiği (`16/18` tekrarlı açılış) görülerek **`14b-v52-sft`** final üretim modeli olarak kilitlendi (`0/36` ağır halüsinasyon, `0/36` 3. şahıs sızıntısı, `18/18` doğal doğrudan anlatım; `108` korumalı `closed_test`'te **`%80,56` sözleşme geçişi**, **`%0,0` kanıtsız uydurma**, `TTFT p50=1,53 sn`).
- **Çalışma Zamanı Pedagoji & Güvenlik Katmanı (`Zero Train-Serve Skew`):**
  - Tek paylaşımlı `build_tutor_messages_v5` istemi (`tutor_prompting.py`), `strip_thinking_block` (TTS'e yalnızca temiz Türkçe gider), deterministik `SocraGate` (`third_person_meta_leak` dâhil) + `Self-Repair`, kısmi-kanıt dürüstlük kuralı, Colab L4 `Q8_0 GGUF` + Pinggy/Cloudflare tüneli ve `.source` ağırlık parmak izi doğrulaması geliştirildi.

### B. RAG, Kanıt Kürasyonu ve Veri Bütünlüğü (`BM25`, `Qwen3-Embedding-4B`, `BGE-M3`, `RRF`)
- **Hibrit Arama Ablasyonu:** `2.990` MEB ders kitabı parçasında `BM25` (`0,5309`), `BGE-M3` (`0,6173`, `p95=37,91 ms`), `Qwen3-Embedding-4B` (**`0,7284`** Recall@3) ve `RRF` füzyonu ölçüldü.
- **Kürasyon & Doğrulama:** Deneme 1–5 (`49` soru) kanıt demetlerindeki `45` ilgisiz/teğetsel MEB parçası ayıklandı; kaynak PDF cevap anahtarındaki basım hatası tespit edilip SHA-256 katalog bütünlüğü korunarak düzeltildi.

### C. Ses Teknolojileri: Hibrit TTS, STT ve Çevrimdışı Sesli Komut Yönlendirici (`Chatterbox V5`, `Piper`, `Vosk`, `faster-whisper`, `BERTurk ONNX INT8`)
- **Hibrit Seslendirme Mimarisi:** Statik arayüz yönlendirmeleri, "Neredeyim?" bağlam anlatımları ve ilk 5 denemenin soru/şık sesleri için yüksek doğallıklı **Chatterbox V5** (Romen rakamı ve sayı normalizasyonuyla önbellekli); canlı yapay zekâ öğretmen yanıtları için düşük gecikmeli yerel **Piper TTS** (`tr_TR-dfki-medium`, cache’li API **`p95=11,74 ms`**).
- **Çevrimdışı STT & Uyandırma (`VoiceCane`):** Masaüstü uygulamasında `Vosk` Türkçe uyandırma motoru + `faster-whisper` dikte hattı; klavyesiz ve internetsiz tam sesli gezinme.
- **2 Katmanlı Yerel Niyet Yönlendirici (`60+` sınıf):**
  - Katman 1 (`intent_engine.ts`): Held-out **`%99,1`**, `0/36` yanlış aksiyon, **`p95=3,9 ms`**.
  - Katman 2 (**BERTurk 110M ONNX Dynamic INT8**, `106,3 MB`, `204,9 MB` RSS): Yerel CPU’da (`Ryzen 7 5700U`) `qwen2.5:1.5b` (Ollama) tabanına göre **`p50`’de `22,4x`** (`755 ms -> 33,7 ms`), **`p95`’te `200x`** (`7.123 ms -> 35,6 ms`) hızlanma, `~5x` daha az RAM ve zor serbest cümlelerde `%26,1 -> %65,2–%73,9` doğruluk artışı (ayrıca yerli `BILGEM-AI/Bilge-embedding-1B` LoRA ile kıyaslandı).

### D. Erişilebilirlik, Tam Yığın Platform ve Masaüstü Dağıtım (`FastAPI`, `PostgreSQL`, `React/TS`, `Electron`, `Liblouis`, `Docker`)
- **5 Kitaplık MEB Tarih Kitaplığı (`1.462` sayfa):** `PyMuPDF` ile koordinatlı bölge ayrıştırma, otomatik ünite/tema içindekiler, tam metin arama, sürekli sesli kitap okuma (`Alt+A`), hız seçici (`0.85x–2.0x`), sesli yer imi (`Alt+B`) ve kaldığı yerden devam.
- **Öğrenci Gelişimi & Hata Defteri:** `PostgreSQL`’deki gerçek deneme oturumlarından konu/deneme bazlı başarı haritası, ARIA `progressbar`, tek tıkla sesli gelişim özeti (`Alt+R`) ve yanlış sorudan doğrudan ilgili MEB kitabında aramaya geçiş köprüsü.
- **Braille & Ekran Okuyucu Mimarisi:** `Liblouis` (`tr-g1.ctb`) Türkçe 1. derece Braille dönüştürme, ARIA live bölgeleri, klavye kısayolları, yüksek kontrast/karanlık mod, sayfa bağlamı (`Neredeyim?`) ve `ExploreSpeech` odak anlatımı.
- **Üretim Altyapısı & Test:** `Docker Compose` tam yığını (`api`, `web`, `db`, `tts`, `worker`, `exam-maintenance`), `314+` API + `15` Web/E2E test dosyası, paketli **Linux `.deb` Electron** masaüstü uygulaması (`eristem-desktop_0.1.0_amd64.deb`).

---

## 3. Tek Bakışta Doğrulanmış Metrik Özeti

| Bileşen | Teknoloji | Ölçülen Sonuç |
| :--- | :--- | :--- |
| **Final LLM Koç (`v5.2-SFT`)** | `Qwen3-14B` BF16 `DoRA+rsLoRA` (`<think>`), `llama.cpp Q8_0` (L4) | `108` korumalı `closed_test`: **`%80,56`** geçiş, **`%0,0`** uydurma, `TTFT p50=1,53 sn`; `36` kör denetim: **`0/36`** halüsinasyon / meta sızıntısı |
| **LLM Ablasyon (`v2 -> v5.2`)** | `v2 SimPO` (`vLLM FP8`) / `v4` / `v5.1` / `v5.2-SimPO` / `v5.2-SFT` | `v2` nihai uyum `%96,30` (`TTFT 473 ms`); `v5.2` ablasyonu aşırı SimPO itmesini kanıtlayarak en doğal/güvenli modeli seçti |
| **RAG / Arama** | `Qwen3-Embedding-4B` + `BM25` + `RRF` (`2.990` chunk) | Recall@3 **`0,7284`** (`BM25`: `0,5309`, `BGE-M3`: `0,6173`) |
| **Sesli Komut (ONNX)** | `BERTurk 110M ONNX INT8` + `intent_engine.ts` | CPU `p50=33,7 ms` (**`22,4x`** hızlı), `p95=35,6 ms` (**`200x`**), held-out **`%97,30`** |
| **Hibrit TTS** | `Chatterbox V5` (statik) + `Piper TTS` (canlı) | `486+` doğrulanan ses varlığı, cache’li API **`p95=11,74 ms`** |
| **MEB Kitaplık & Gelişim** | `PyMuPDF` + `FastAPI` + `React/TS` + `Electron (.deb)` | `5` MEB kitabı (**`1.462`** sayfa), sürekli sesli akış, tam metin arama, hata defteri |
