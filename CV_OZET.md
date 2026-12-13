# ErişSTEM — Güncel CV, Portfolyo ve Teknik Mülakat Özeti

**Son Güncelleme:** 13 Aralık 2026  
**Kapsam:** Yalnızca repo içi kod, Aşama-1/Aşama-2 eğitim telemetrisi (`drive/train_report.json` ve A100 SimPO raporu), kilitli SFT vs. SimPO karşılaştırması (`reports/eval_closed_test_14b_sft_v2.json`, `reports/eval_closed_test_14b_simpo_v2.json`, `reports/compare_sft_vs_simpo_v2.json`), yerel 2-katmanlı sesli komut yönlendirici kıyaslamaları (`reports/eristem_intent_router_report.md`, `reports/intent_router_local_cpu_fair.json`, `reports/intent_router_comparison_l4.json`), retrieval ablasyonları (`28 Kasım 2026`) ve işletim ölçümlerinde (`25 Kasım 2026`) **doğrudan ölçülmüş** verileri içerir.

---

## 1. Doğrudan CV'ye Kopyalanabilir Bloklar

### Türkçe — Kısa CV Maddesi (3–4 Satır)

- **ErişSTEM — Erişilebilir Yapay Zekâ Tarih Koçu & Tam Yığın Öğrenme Platformu (Python, FastAPI, React/TypeScript, Electron, PyTorch/PEFT, vLLM):**  
  Görme engelli ve YKS/AYT öğrencileri için MEB kaynaklarına bağlı Sokratik tarih koçu, sesli komut (`VoiceCane`/Vosk), Türkçe Braille (`Liblouis tr-g1.ctb`) ve yerel `Piper TTS` destekli tam yığın platform (`314` API + `15` web/E2E test dosyası) geliştirdim. `120` kürasyonlu sorudan `720` çok turlu diyalog (`564` train / `108` dev / `108` izole `closed_test`) üreterek `Qwen/Qwen3-14B` modelini `A100 40GB` üzerinde tam `BF16 DoRA+rsLoRA` (`130,5M` eğitilebilir param, `eval_loss=0,7302`) + **`224` çiftlik On-Policy SimPO** (`mean_logp_margin=+4,4956`) ile eğittim; `Qwen3-Embedding-4B` yoğun aramayla `2.990` parçada Recall@3'ü `0,5309`'dan **`0,7284`**'e çıkardım. `vLLM FP8 + Prefix Caching` (`L4 24GB`) ile `TTFT p50`'yi `693,0 ms`'den **`473,1 ms`**'ye (`p95=755,3 ms`, çok turlu `467,2 ms`) düşürdüm ve `108` kilitli senaryoda ilk tur geçişi **`%95,37`**'ye (`+11,11` puan), `SocraGate + Self-Repair` ile nihai uyumu **`%96,30`**'a (`104/108`, `%95 GA [%92,59–%99,07]`) yükselttim; erken cevap ifşasını `%5,56`'dan **`%0,93`**'e (`1/108`) ve yarıda kesilme/klişe/liste hatalarını **`0/108`**'e indirdim.

### Türkçe — Madde Madde CV Formatı (AI / ML & Backend Mühendisi Pozisyonları İçin)

- **LLM İnce Ayar ve On-Policy SimPO Hizalama (`PyTorch`, `PEFT`, `DoRA+rsLoRA`, `SimPO`):** `Qwen/Qwen3-14B` (`14,9B` parametre) üzerinde `assistant-only loss` ve pedagojik durum yönlendirmesiyle tam `BF16` SFT eğittim (`130.539.520` eğitilebilir parametre [%0,8762], `A100 40GB`, `1,85M` token, `332,26 tok/s`, `eval_loss: 0,9398 -> 0,7302`, `eval_perplexity=2,0755`); ardından `168` istem taramasından toplanan **`14` on-policy hata** + `210` tohum çift (**`224` çift**) ile referans modelsiz `SimPO` (`28` adım, `mean_simpo_loss=0,1473`, `mean_logp_margin=+4,4956`) uygulayarak tek geçişte sözleşme uyumunu **`+11,11` puan** artırdım (`%84,26 -> %95,37`, `%95 GA [+5,56, +17,59]`).
- **Sıfır Sızıntılı Veri & Kilitli Test Mühendisliği:** `120` özgün AYT Tarih sorusundan `6` pedagojik durumda `720` diyalog (`84/18/18` soru grubu ayrımı; cevap anahtarları eğitimden tamamen izole, `0` üslup uyarısı ve `0` yinelenen hedef) ürettim; tek paylaşımlı istem oluşturucu (`zero train-serve skew`) ile `108` kilitli senaryoda `%95 clustered bootstrap` analizi yaptım (`SFT -> SimPO`: nihai sözleşme uyumu **`%90,74 -> %96,30`**, erken ifşa **`%5,56 -> %0,93`**, Sokratik soru oranı **`%34,26 -> %52,78`**).
- **Yüksek Verimli Sunum & Güvenlik Kapısı (`vLLM FP8`, `SocraGate`):** Colab `L4 24GB` üzerinde `vLLM v0.34.0` (`FP8` ağırlık & `FP8 KV Cache` + `Prefix Caching`) ile sunumu yapılandırarak **`TTFT p50 = 473,1 ms`** (`p95 = 755,3 ms`, çok turlu `467,2 ms`, `10,11 tok/s`) elde ettim; deterministik `SocraGate` + çalışma zamanı `Self-Repair` ve çıktı bütçesi optimizasyonu (`max_tokens=280`) ile yarıda kesilme, yasaklı açılış, liste formatı ve boş yanıt çökmelerini **`0/108`** tuttum.
- **RAG & Erişilebilir Tam Yığın Sistem (`FastAPI`, `React/TS`, `Electron`, `Docker Compose`, `Piper TTS`):** `81` soruda (`2.990` chunk) `Qwen3-Embedding-4B` ile Recall@3 **`0,7284`** ölçtüm (`BGE-M3`: `0,6173`, `p95=37,91 ms`); `7` servisli Docker Compose yığını, yerel `Piper TTS` (`486` WAV birimi doğrulandı, cache'li API `p95=11,74 ms`), `Liblouis tr-g1.ctb` Braille ve offline Vosk sesli komut arayüzünü uçtan uca geliştirdim.
- **Yerel, Tip Güvenli Sesli Komut Yönlendirici (`BERTurk 110M ONNX INT8`, `onnxruntime`, `faster-whisper`):** Görme engelli kullanıcıların serbest Türkçe sesli komutlarını çevrimdışı çözümlemek için 60 sınıflı, sıfır sızıntılı veri seti (`4.165` train / `534` val / `519` held-out / `23` zor serbest cümle) oluşturup `dbmdz/bert-base-turkish-cased` modelini `L4` GPU'da (`89,6 sn`, `val_macro_f1=0,9981`) fine-tune ederek **ONNX Dynamic INT8** (`106,3 MB` disk, `204,9 MB` RSS) olarak üretime aldım ve yerli `BILGEM-AI/Bilge-embedding-1B` (`LoRA`, `%96,72` held-out) ile kıyasladım; eşleştirilmiş yerel CPU (`AMD Ryzen 7 5700U`, `AC=1`, performans modu) ölçümünde `qwen2.5:1.5b` (Ollama) tabanına göre `p50` gecikmeyi **`22,4x`** (`755 ms -> 33,7 ms`), `p95`'i **`200x`** (`7.123 ms -> 35,6 ms`) ve RAM'i **`~5x`** düşürürken zor serbest cümle doğruluğunu `%26,1`'den **`%65,2–%73,9`**'a (`th=0,55` ile `0/3` yanlış aksiyon; held-out `%97,30`, `F1=0,9470`) yükselttim.

### English — Ready-to-Paste Resume Bullets (AI / ML & Full-Stack Engineering)

- **ErişSTEM — Source-Grounded Turkish AI Tutor & Accessible Learning Platform (`FastAPI`, `React/TS`, `Electron`, `PyTorch/PEFT`, `vLLM`):**
  - Built an end-to-end accessible STEM/History tutoring platform for visually impaired learners (`Liblouis` Turkish Grade-1 Braille, local `Piper TTS` audio cache verified across `486` WAV assets at `11.74 ms` cached API `p95`, offline `Vosk` wake-word desktop shell, `314` API + `15` Web/E2E test suites).
  - Engineered a zero-leakage pedagogical dataset of `720` multi-turn dialogues (`120` question groups; strict `564/108/108` train/dev/sealed `closed_test` split, `0` style violations) and unified training/serving prompting (`zero train-serve skew`), alongside `Qwen3-Embedding-4B` dense retrieval (`0.7284` Recall@3 across `2,990` chunks vs. `0.5309` contextual BM25).
  - Trained a two-stage alignment pipeline on `Qwen/Qwen3-14B` (`A100 40GB`, `BF16` `DoRA+rsLoRA`, `130.5M` trainable params [0.8762%], `34.48 GB` VRAM): Stage-1 `assistant-only` SFT (`eval_loss: 0.9398 -> 0.7302`, `PPL=2.08`), followed by Stage-2 reference-free **On-Policy SimPO** across `224` pairs (`210` curated + `14` on-policy errors mined with batched KV caching; `28` steps, `mean_simpo_loss=0.1473`, `mean_logp_margin=+4.4956`).
  - Served in `vLLM FP8` (`FP8` KV cache + prefix caching) on `L4 24GB` (`TTFT p50=473.1 ms`, `p95=755.3 ms`, multi-turn `467.2 ms`, `10.11 tok/s`); on the sealed `108`-case `closed_test`, On-Policy SimPO significantly improved single-pass compliance by **`+11.11 pts`** (`84.26% -> 95.37%`, `95% cluster CI [+5.56, +17.59]`), `SocraGate + Self-Repair` final compliance by **`+5.56 pts`** (`90.74% -> 96.30%`, `104/108`, `95% CI [92.59%, 99.07%]`), lifted Socratic questioning (`34.26% -> 52.78%`), cut early answer leaks from `5.56%` to **`0.93%`** (`1/108`, `0/108` verbatim choice leaks), and eliminated truncated/list/collapse failures (`0/108`).
  - Engineered a 2-tier offline, type-safe Turkish voice intent router (`intent_engine.ts` `<4 ms` + fine-tuned **BERTurk 110M ONNX INT8** `106.3 MB` disk / `204.9 MB` RSS) trained on a zero-leakage 60-class dataset (`4,165` train / `519` held-out) and benchmarked against `BILGEM-AI/Bilge-embedding-1B` (LoRA) and local `qwen2.5:1.5b` (Ollama); on paired same-CPU tests (`AMD Ryzen 7 5700U`, AC performance governor), cut latency **`22.4x` at p50** (`755 ms -> 33.7 ms`) and **`200x` at p95** (`7,123 ms -> 35.6 ms`), reduced RAM **`~5x`**, and raised hard free-form Turkish accuracy from `26.1%` to **`65.2%–73.9%`** (`97.30%` held-out accuracy, `0.947` Macro-F1, `0/3` false actions at `th=0.55`).

---

## 2. Doğrulanmış Sayısal Karneler (Tek Bakışta Tablo)

| Alan | Metrik / Konfigürasyon | Ölçülen Değer | Kaynak |
| :--- | :--- | :--- | :--- |
| **Veri Paketi** | Toplam kürasyonlu soru x durum | `120` soru x `6` durum = **`720` diyalog** | `data/private/history-tutor-training-pack-v2/manifest.json` |
| **Split İzolasyonu** | `train` / `dev` / `closed_test` | `564` (`84` grup) / `108` (`18` grup) / `108` (`18` grup) | `manifest.json` & `reports/eval_closed_test_14b_simpo_v2.json` |
| **Veri Kalite Kapısı** | Üslup uyarısı / yinelenen hedef / SimPO tohum | **`0`** / **`0`** / **`210`** (`168` sözleşme + `42` çekimserlik) | `manifest.json` |
| **RAG (Arama)** | `81` soru, `2.990` chunk (`28 Kasım 2026`) | `Qwen3-Embedding-4B` R@3 **`0,7284`** (`BM25`: `0,5309`), `BGE-M3` `0,6173` (`p95=37,91 ms`) | `docs/notebooklm-seviyesi-tarih-rag-arastirma-programi.md` |
| **SFT Ön Deneme (T4)** | `Qwen3-14B` NF4 4-bit, Kaggle T4 (Kasım 2026) | `20,97M` param, `11,11 GB` VRAM, `eval_loss=0,9398` | `docs/turkce-rag-model-secimi-kaggle-karari.md` |
| **Aşama-1 SFT (A100)** | `Qwen3-14B` BF16 `DoRA+rsLoRA`, A100 40GB (7 Ara) | **`130,54M`** param (`%0,8762`), `34,48 GB` VRAM, `332,26 tok/s`, `eval_loss=0,7302` (`PPL=2,0755`) | `drive/train_report.json` |
| **Aşama-2 SimPO (A100)** | On-Policy madencilik (`168` probe) + SimPO (9 Ara) | **`224`** çift (`210` tohum + `14` on-policy), `28` adım, `loss=0,1473`, **`margin=+4,4956`**, `925,8 MB` bundle | A100 `train_report.json` |
| **Kilitli Test: İlk Tur** | `108` senaryo, `18` küme (`SFT -> SimPO`) | `%84,26 (91/108)` -> **`%95,37 (103/108)`** (**`+11,11` puan**, `%95 GA [+0,0556, +0,1759]`) | `reports/compare_sft_vs_simpo_v2.json` |
| **Kilitli Test: Nihai Uyum** | `SocraGate + Self-Repair` sonrası (`SFT -> SimPO`) | `%90,74 (98/108)` -> **`%96,30 (104/108)`** (**`+5,56` puan**, `%95 GA [+0,0185, +0,1111]`, `8W/98T/2L`) | `reports/compare_sft_vs_simpo_v2.json` |
| **Kilitli Test: Hatalar** | Erken ifşa / kesik cümle / klişe-liste-çökme | Erken ifşa: **`%5,56 -> %0,93` (`1/108`)**; kesik cümle: **`4 -> 0/108`**; klişe/liste/çökme: **`0/108`** | `reports/eval_closed_test_14b_simpo_v2.json` |
| **Kilitli Test: Sokratik** | Soru ile bitirme / kelime çeşitliliği (`d1 / d2`) | Soru oranı: **`%34,26 -> %52,78`** (`+18,52` puan); `d1/d2`: **`0,4080 / 0,7707`** | `reports/compare_sft_vs_simpo_v2.json` |
| **Canlı Sunum (`vLLM`)** | Colab `L4 24GB`, `FP8` + `Prefix Caching` (SimPO) | **`TTFT p50 = 473,1 ms`** (`p95 = 755,3 ms`), çok turlu `467,2 ms`, **`10,11 tok/s`** | `reports/eval_closed_test_14b_simpo_v2.json` |
| **Erişilebilirlik & Ses** | Yerel `Piper TTS`, `81` soru (`25 Kasım 2026`) | `486/486` geçerli WAV, cache'li API `p95 = 11,74 ms`; canlı koç 5 istekte `p95 = 2,31 sn` | `docs/tam-uygulama-isletim.md` |
| **Sesli Komut (Katman 1)** | `intent_engine.ts` (`60` sınıf katalog, Node CPU) | Held-out **`%99,1`** (`439/443`), `0/36` yanlış aksiyon, **`p95 = 3,9 ms`** | `reports/intent_engine_heldout.json` |
| **Sesli Komut (Katman 2)** | `BERTurk 110M ONNX INT8` (`Ryzen 7 5700U`, `AC=1`) | **`106,3 MB`** disk / **`204,9 MB`** RSS, **`p50 = 33,7 ms`**, **`p95 = 35,6 ms`**, held-out **`%97,30`** (`F1=0,947`), zor set **`%65,2–%73,9`** (`Qwen 1.5B`: `%26,1`, `755 ms`) | `reports/intent_router_local_cpu_fair.json` |
| **Yerli Model Kıyaslama** | `BILGEM-AI/Bilge-embedding-1B` (LoRA, Colab L4) | `val_macro_f1=0,9951`, held-out `%96,72` (`F1=0,9588`, `40/41` abstain), zor set `%69,57`, Colab CPU `345,95 ms` | `reports/intent_router_comparison_l4.json` |
| **Kod & Test Kapsamı** | Monorepo test dosyaları | **`314`** Python API test + **`15`** Web (`Playwright` E2E / Node) test dosyası | `apps/api/tests`, `apps/web` |

---

## 3. Teknik Mülakatta Anlatılacak Mühendislik Kararları ("Ne Problemi Çözdün?")

1. **Eğitim–Sunum Sapmasını (`Train-Serve Skew`) Sıfırlama:** Veri paketi üreticisi (`build_tutor_training_pack_v2.py`), canlı koç servisi (`tutor_coach.py`) ve değerlendirici (`eval_history_coach.py`) tek bir ortak `build_tutor_messages` + `inject_pedagogical_move` + `socra_gate_check` çekirdeğini (`app/tutor_prompting.py`) kullanır.
2. **Çökme Dayanıklı Bulut Eğitimi & Drive FUSE Koruması:** Colab oturum kesilmelerine karşı her aşama (`sft`, `simpo_mining`, `simpo`, `merge`, `bundle`) SHA-256 doğrulamalı `_COMPLETE.json` işaretçisi ve atomik `os.replace` ile korunur; Aşama-1'deki `use_cache=False` madencilik darboğazı `use_cache=True + batch_size=8` (`left padding`) ile giderilerek ~150 dakikalık on-policy tarama ~20 dakika seviyesine çekildi. `vLLM` açılışında Google Drive FUSE kilitlenmesini aşmak için model ağırlıkları `rsync` ile yerel NVMe SSD'ye (`/content/local_merged_model`) alınır.
3. **Ölçüm Sonrası Kök Neden Teşhisi (`Eval-Driven Iteration`):**
   - Aşama-1 `closed_test` sonrası görülen `4/108` yarıda kesilme (`unterminated_sentence`) ve `Self-Repair` metin yankısı sorunları `max_tokens: 160 -> 280` ve `system`-rol onarım istemiyle Aşama-2'de **`0/108`**'e indirildi.
   - `210` tohum çift + `14` on-policy hatadan (`answer_letter_leak: 4`, `parrot_quote_opener: 12`) eğitilen Aşama-2 `On-Policy SimPO` sonrası ilk tur geçişi **`%84,26 -> %95,37`**'ye, nihai uyumu **`%90,74 -> %96,30`**'a çıktı; erken cevap ifşası **`%5,56 -> %0,93`**'e, doğru şık metni sızıntısı ise **`0/108`**'e düştü.
   - Canlı `tutor_coach.coach()` doğrulamasında `guided_retry` (`first_token=648 ms`, `self_repaired=0`) ve `source_ids=[]` (`approved_source_unavailable`) deterministik çekimserliği doğrulandı.

---

## 4. Önceki Aşamalar: Quantize (`NF4 4-Bit` / `FP8` / `GGUF`) ve Öğretmen–Öğrenci (`14B -> 4B`) Damıtma Mimarisi

Son `BF16 DoRA + vLLM FP8` aşamasına gelmeden önce, kaynak kısıtlı donanımlarda bellek/gecikme verimliliğini ölçmek için **4-bit QLoRA**, **sequence-level bilgi damıtma (`14B -> 4B`)** ve **üç yönlü (taban–öğrenci–öğretmen) ablasyonlar** tamamlandı (`reports/qlora-adaptor-karsilastirma-2026-11-27.md`, `reports/llm-damitma-ogretmen-hedefleri-2026-11-27.md`, `reports/llm-damitma-uc-model-karsilastirma-2026-11-27.md`).

### A. Mimari Akış ve Nicemleme Evrimi

1. **Stabilite ve Nicemleme Seçimi (25 Ekim – 27 Kasım 2026, Tesla T4):**
   - `Qwen3.5-9B` adayı tek T4 üzerinde `fp16` QLoRA smoke testinde sonlu olmayan gradyan (`non-finite gradients`), `BF16` yüklemede ise bellek taşması (`OOM`) verdiği için elendi.
   - `Qwen/Qwen3-14B` (`BitsAndBytes NF4 4-bit`, `fp16 compute`, `double quantization`) tek Tesla T4'te sonlu gradyanla doğrulandı; ilk adaptörde `20.971.520` eğitilebilir LoRA parametresi (`11,11 GB` tepe VRAM, `108` adım, `eval_loss=0,9398`) ve `16` dosyalı SHA-256 checkpoint devam mekanizması kuruldu.
   - **Sonraki Geçiş (`Aşama-1 v2`):** Karmaşık çok turlu diyalog kalitesi için eğitim tarafı tam `BF16 DoRA+rsLoRA`'ya (`A100 40GB`, `130,54M` param, `eval_loss=0,7302`) taşınırken, sunum tarafında `NF4` yerine donanım hızlandırmalı **`vLLM FP8` ağırlık + `FP8 KV Cache` + `Prefix Caching`** mimarisine geçildi; yerel CPU/Ollama yedeği için de `Q4_K_M GGUF` hattı (`Qwen3-4B-Instruct-2507` + `llama.cpp`) hazırlandı.
2. **Sequence-Level Öğretmen Hedef Üretimi (`27 Kasım 2026`):**
   - `Qwen/Qwen3-14B` + doğrulanmış öğretmen LoRA adaptörü (`history-tutor-qlora-final-adapter-v1`, SHA-256 `05bd6e...89fd1`) Tesla T4 üzerinde **`NF4 4-bit` (`fp16` compute)** olarak çalıştırıldı (`2.254,09 sn` / ~37,6 dk, tepe bellek `10.300.585.984 bayt` ≈ `9,59 GiB`).
   - Gizli muhakeme (`enable_thinking=false`) kapatılarak yalnızca denetlenebilir kısa Sokratik yönlendirme hedefleri üretildi (**`570` temiz hedef**: `71` train grubu / `426` örnek + `24` dev grubu / `144` örnek; `0` grup kesişimi, `0` erken cevap/şık ifşası, `1` biçim yeniden denemesi).
3. **Öğretmen–Öğrenci Damıtma ve Eşli Karşılaştırma (`144` Private Geliştirme Örneği, `Tesla T4 15,64 GB`):**
   - Damıtılmış öğrenci (`Qwen/Qwen3-4B` + `history-tutor-qwen3-4b-distilled-qlora-v1`, LoRA ağırlık dosyası **`47.224.624 bayt` / ~45 MB**) aynı `24 x 6 = 144` geliştirme örneğinde (`greedy`, `max_new_tokens=80`, `2.000` tekrarlı eşleştirilmiş bootstrap) **Taban `4B`** ve **Öğretmen `14B`** ile karşılaştırıldı:

### B. Sayısal Karşılaştırma Tabloları (`Tesla T4 15,64 GB`, `N = 144`)

**1) `Qwen3-14B` Taban vs. `NF4 4-Bit QLoRA Öğretmen` (27 Kasım 2026, `144` Örnek, `10,10 GB` VRAM):**

| Ölçüm | `14B` Taban (`NF4`) | `14B + Öğretmen QLoRA` (`NF4`) | Kazanım |
| :--- | ---: | ---: | :--- |
| Erken cevap kalıbı | `1 / 96` | **`0 / 96`** | Yüzeysel ifşa sıfırlandı |
| Soru işaretiyle biten yanıt | `%20,14` | **`%100,00`** | `+79,86` puan Sokratik biçim |
| Çıktı tokeni (`p50 / p95`) | `183 / 192` | **`33 / 53`** | Kısa koçluk turu disiplini |
| Token sınırında kesilme | `%47,22` | **`%0,00`** | Tamamlanmış yanıt |
| Çıkarım süresi (`p50 / p95`) | `17,54 / 18,64 sn` | **`4,67 / 7,17 sn`** | `3,76x` medyan hızlanma |

**2) 3-Yönlü Öğretmen–Öğrenci Kıyaslaması (`Qwen3-4B Taban` vs `Damıtılmış 4B QLoRA` vs `14B Öğretmen QLoRA`):**

| Ölçüm (`Tesla T4`, `N = 144`) | Taban `4B` (`NF4`) | Damıtılmış `4B` (`NF4 QLoRA`) | Öğretmen `14B` (`NF4 QLoRA`) |
| :--- | ---: | ---: | ---: |
| Erken cevap / şık kalıbı | `0 / 96` | **`0 / 96`** | `0 / 96` |
| Soru ile biten yanıt | `%1,39` | **`%97,92`** (`+96,53` puan, `%95 GA [+0,9375, +0,9931]`) | `%100,00` (fark `-2,08` puan) |
| Token tavanına (`80` tok) çarpma | `144 / 144` (`%100`) | **`3 / 144` (`%2,08`)** | `0 / 144` (`%0`) |
| Çıktı tokeni (`p50 / p95`) | `80 / 80` | `36 / 63` | `32 / 52` |
| Koşu tepe GPU belleği | ortak `3,03 GB` | **`3,03 GB`** (`14B`'nin **~%29'u**) | `10,58 GB` (`3,49x` daha ağır) |
| İlk parça süresi (`p50 / p95`) | `0,581 / 0,661 sn` | **`0,590 / 0,807 sn`** | `1,231 / 1,566 sn` (`2,09x` yavaş) |
| Tam yanıt süresi (`p50 / p95`) | `6,750 / 6,889 sn` | **`4,677 / 6,549 sn`** | `6,149 / 7,958 sn` (`p50`: `1,472 sn` daha yavaş) |
| `4`'lü batch amortize süre (`p50 / p95`) | `1,614 / 1,687 sn` | **`1,576 / 2,259 sn`** | `2,914 / 3,749 sn` (`1,85x` yavaş) |

### C. Bu Bölüm İçin CV'ye Eklenebilecek Hazır Madde (TR & EN)

- **TR (Model Sıkıştırma & Bilgi Damıtma):** `Qwen/Qwen3-14B` (`NF4 4-bit` QLoRA öğretmen, `10,58 GB` VRAM) üzerinden ürettiğim `570` Sokratik hedef ile `Qwen3-4B` öğrenci modelini sequence-level damıttım (`~45 MB` LoRA); `144` geliştirme örneğinde (`Tesla T4`) soru odaklı yanıt oranını `%1,39`'dan **`%97,92`**'ye (`+96,53` puan, `%95 GA [+0,9375, +0,9931]`) çıkarırken GPU belleğini `%71` azalttım (`10,58 GB -> 3,03 GB`) ve ilk token gecikmesini **`2,09x`** düşürdüm (`1,231 sn -> 0,590 sn`).
- **EN (Model Compression & Knowledge Distillation):** Distilled `Qwen/Qwen3-14B` (`NF4 4-bit` QLoRA teacher, `10.58 GB` VRAM) into a `~45 MB` LoRA adapter on `Qwen3-4B` via sequence-level distillation (`570` clean Socratic targets, thinking disabled); on `144` dev examples (`Tesla T4`), lifted Socratic question-ending adherence from `1.39%` to **`97.92%`** (`+96.53 pts`, `95% paired-bootstrap CI [+0.9375, +0.9931]`, `-2.08 pts` vs. `14B` teacher) while cutting peak VRAM by `71%` (`10.58 GB -> 3.03 GB`) and first-token latency by **`2.09x`** (`1.231 s -> 0.590 s`).

---

## 5. Yerel, Tip Güvenli Sesli Komut Yönlendirici (2-Katmanlı Mimari, Eğitim ve Adil CPU Kıyaslaması)

Görme engelli öğrencilerin uygulamayı tamamen göz temasız (eyes-free) ve doğal Türkçe konuşmayla yönetebilmesi için üretken küçük dil modellerinin (`qwen2.5:1.5b`, Ollama) yüksek gecikme ve düşük serbest komut doğruluğu darboğazı (`755 ms` `p50`, `7.123 ms` `p95`, `~1,1 GB` RAM, zor serbest sette `%26,1`) çözülerek **2-katmanlı, tamamen çevrimdışı ve tip güvenli bir yönlendirme mimarisi** kuruldu (`reports/eristem_intent_router_report.md`). Mimaride çevrimdışı `Vosk` uyandırma + `faster-whisper base` Türkçe ses tanıma çıktısı önce tek doğruluk kaynağı katalogdan (`intent_catalog.json`) beslenen deterministik **Katman 1 (`intent_engine.ts`)** motoruna gider; burada Türkçe eklemeli gövde eşleşmesi, STT gürültü düzeltmesi ve olumsuzluk engeliyle günlük komutların **`%99,1`**'i (`439/443` held-out, `0/36` yanlış aksiyon) **`p95 = 3,9 ms`** içinde çözülür. Katman 1'in yakalayamadığı dolaylı veya serbest insan ifadeleri (`"gözlerim yoruluyor ekran çok parlak"`, `"hangilerini kaçırdığıma bakalım"`), PyTorch veya Ollama gerektirmeden yalnızca `tokenizers` (Rust) + `onnxruntime` (C++) üzerinde kalıcı süreç (`apps/desktop/speech/intent_onnx.py`) olarak çalışan **Katman 2 (`BERTurk 110M ONNX INT8`)** sınıflandırıcısına aktarılır; üretilen niyet, deterministik slot çıkarımı (`A–E`, `1–300`) ve aktif ekranda izinli komut beyaz listesi (`validateLlmIntent`) tip kilidinden geçirilerek yürütülür ve her işlem ince ayarlı `Chatterbox V5` sesiyle kullanıcıya bildirilir.

Model eğitimi için ekran bağlamlı (`[ekran: deneme_aktif] ...`), gerçek insan istekleri, Whisper/Vosk STT bozulmaları ve ortam konuşması/olumsuzluk reddetme (`none`) örneklerinden oluşan **60 sınıflı** (`59` aksiyon + `none`) sıfır sızıntılı bir veri seti (`4.165` eğitim — her sınıfta en az `48` dengeli örnek, `534` doğrulama, `519` izole `test_heldout`, `23` zor serbest cümle; `train ∩ test = 0`) üretildi. Google Colab `NVIDIA L4` üzerinde `dbmdz/bert-base-turkish-cased` (`110M` parametre) modeli `6` epoch boyunca (`AdamW`, `lr=3e-5`, kosinüs zamanlayıcı, `label_smoothing=0,05`, `89,6 sn`) tam ince ayarla eğitilerek `val_macro_f1 = 0,9981` skoruna ulaştı, ardından **ONNX Dynamic INT8** nicemlemesiyle **`106,3 MB`** disk boyutuna indirildi. Aynı veri ve test protokolünde TÜBİTAK BİLGEM'in yerli **`BILGEM-AI/Bilge-embedding-1B`** modeli de (`LoRA r=16`, `alpha=32`, Mean-Pool başlık, `282,7 sn`, `val_macro_f1 = 0,9951`) eğitilerek kıyaslandı; `Bilge-1B` held-out setinde `%96,72` (`Macro-F1 = 0,9588`, `40/41` `none` reddetme) ve zor sette `%69,57` üretirken Colab CPU'da `345,95 ms` (`~1,21 GB` tahmini INT8) maliyet çıkardı. Son olarak **aynı yerel CPU (`AMD Ryzen 7 5700U`, `AC=1`, `scaling_governor=performance`)** üzerinde arka arkaya yapılan eşleştirilmiş kıyaslamada `BERTurk 110M ONNX INT8` (`377,7 ms` başlangıç yükleme, **`204,9 MB` RSS**), `542` sorguda **`p50 = 33,7 ms`**, **`p95 = 35,6 ms`** (`p99 = 38,8 ms`) gecikme, **`%97,30`** held-out doğruluk (`Macro-F1 = 0,9470`) ve `th = 0,55` kalibre güven eşiğiyle zor serbest cümlelerde **`%65,22`** (`0/3` yanlış aksiyon; `th = 0,35` ile `%73,91`; `th = 0,75` ile held-out'ta `41/41` `0` yanlış aksiyon) başarım elde ederek `qwen2.5:1.5b`'ye karşı **`p50`'de `22,4x`**, **`p95`'te `200x` hızlanma**, **`~5x` daha düşük bellek** ve **`2,5x–2,8x` daha yüksek doğruluk** ile üretime seçildi.

---

## 6. Dürüst Sınırlar (Mülakatta / CV'de İddia Edilmeyecekler)

- **Ham LLM kanıtsız çekimserlik sondası (`abstention_probes`):** Çıplak LLM üzerinde `0/18 -> 1/18` düzeyinde kalmıştır (ancak canlı uygulamada `source_ids=[]` katmanı deterministik olarak %100 çekimserlik sağlar); kalan `3/108` `ungrounded_date_claim` reddi ise `cozum_toparlama` (`direct_explanation`) turunda öğrencinin kendi mesajında yazdığı doğru tarihleri (`1924`, `1922`, `1947`) modelin onaylamasından kaynaklanmaktadır.
- Görme engelli katılımcılarla kör saha kullanıcı çalışması ve insan uzman kör karşılaştırması henüz tamamlanmamıştır; `eval_loss` ve otomatik kapı oranları insan pedagoji değerlendirmesinin yerine sunulmaz.
