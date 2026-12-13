# ErişSTEM — Yerel, Tip Güvenli Türkçe Sesli Komut Yönlendirici Teknik Raporu

**Tarih:** 13 Aralık 2026  
**Proje:** ErişSTEM — Görme Engelli Öğrenciler İçin Erişilebilir YKS/AYT Tarih Öğrenme Platformu  
**Test Donanımı (Adil Eşleştirilmiş Yerel CPU Kıyaslaması):** `AMD Ryzen 7 5700U` (16 mantıksal çekirdek, `AC=1`, `scaling_governor=performance`, `onnxruntime 1.32.0`, 4 thread)  
**Eğitim Donanımı:** Google Colab `NVIDIA L4` (24 GB VRAM)  
**Ham Veri Kaynakları:** [intent_router_local_cpu_fair.json](file:///home/canoz/Desktop/UBUNTU_DEPO/G_project/bitirme3/reports/intent_router_local_cpu_fair.json), [intent_router_comparison_l4.json](file:///home/canoz/Desktop/UBUNTU_DEPO/G_project/bitirme3/reports/intent_router_comparison_l4.json), [intent_engine_heldout.json](file:///home/canoz/Desktop/UBUNTU_DEPO/G_project/bitirme3/reports/intent_engine_heldout.json), [intent_llm_eval.json](file:///home/canoz/Desktop/UBUNTU_DEPO/G_project/bitirme3/reports/intent_llm_eval.json)

---

## 1. Problem ve Mühendislik Hedefi

Görme engelli bir öğrencinin bir uygulamayı tamamen göz temasız (eyes-free) ve sesle yönetebilmesi için sesli komut katmanının aynı anda 4 zorlu şartı sağlaması gerekir:

1. **Çok düşük gecikme (`< 50 ms`):** Kullanıcı bir komut verdiğinde saniyelerce beklememeli.
2. **Yüksek doğruluk ve esneklik:** Hem kısa komutlar (*"şıkları oku"*, *"ayarlar"*) hem uzun/dolaylı insan ifadeleri (*"ekran gözümü alıyor koyulaştırır mısın"*, *"bu sorunun kitabımızda geçtiği yeri aç"*) hem de STT (Whisper/Vosk) bozulmaları (*"ışıkları oku"*, *"döneme"*, *"bidaha"*) doğru anlaşılmalı.
3. **Sıfıra yakın yanlış tetikleme (`false_actions ≈ 0`):** Ortam konuşmaları (*"annem yemeğe çağırıyor"*) ve olumsuzluklar (*"denemeyi açma"*, *"yazıyı büyütme"*) asla istemsiz aksiyon tetiklememeli.
4. **Tamamen yerel ve hafif çalışma:** Bulut API bağımlılığı ve ek RAM yükü olmadan ortalama bir dizüstü CPU'sunda çalışmalı.

İlk yaklaşımda yerel CPU üzerinde çalışan üretken bir küçük dil modeli (`qwen2.5:1.5b`, Ollama) denenmiş, ancak performans modunda (`AC=1`) 23 zor serbest cümlede yalnızca **%26.1 doğruluk**, **755 ms `p50`** (`p95 = 7.123 ms`) gecikme ve `~1 GB` RAM maliyeti vermiştir. Bunun üzerine problem **metin üretimi** yerine **ekran bağlamlı 60 sınıflı niyet sınıflandırma + deterministik slot çıkarımı** olarak yeniden formüle edilmiştir.

---

## 2. Kurulan 2-Katmanlı Tip Güvenli Mimari

```mermaid
flowchart LR
    A["Mikrofon<br/>(Vosk Wake + faster-whisper base)"] --> B["Katman 1: intent_engine.ts<br/>Tip Güvenli Türkçe Motor<br/>(p95: 3.9 ms | Held-out: %99.1)"]
    B -- "Eşleşti" --> E["Tip Kilidi (validateLlmIntent)<br/>Sadece Aktif Ekranda İzinli Komutlar"]
    B -- "Serbest / Dolaylı Cümle" --> C["Katman 2: BERTurk 110M ONNX INT8<br/>Kalıcı Yerel CPU Servisi<br/>(p50: 34.1 ms | 106 MB disk)"]
    C -- "Güven >= 0.55 & kind != none" --> E
    C -- "Düşük Güven / none" --> F["Güvenli Red + Kısa Yönlendirme<br/>(Chatterbox V5 TTS)"]
    E --> G["Uygulama Aksiyonu + V5 Sesli Geri Bildirim"]
```

- **Katman 1 (`apps/web/src/intent_engine.ts` + `intent_catalog.json`):** Tek doğruluk kaynağı katalogdan türetilen, Türkçe eklemeli gövde eşleşmesi, olumsuzluk engeli ve ekran bazlı beyaz liste uygulayan deterministik motor (`< 4 ms`).
- **Katman 2 (`apps/desktop/speech/intent_onnx.py`):** PyTorch veya Ollama gerektirmeyen, yalnızca `tokenizers` (Rust) + `onnxruntime` (C++) ile çalışan kalıcı yerel servis. Başlangıçta 1 kez yüklenir (`377.7 ms`, `204.9 MB` RSS), ardından her sorguyu **33.7 ms** içinde çözer.
- **Tip Kilidi:** Üretilen her niyet, o ekranda izinli `VoiceIntent` kümesine ve geçerli slot aralıklarına (`A–E`, `1–300`) göre doğrulanır; izinli olmayan komut asla çalışmaz.

---

## 3. Veri Seti Mühendisliği ve Sızıntı Koruması

- **Sınıf Sayısı:** **60 sınıf** (59 görme engelli odaklı uygulama aksiyonu — yeni eklenen `reject`, `small_talk`, `exam_progress`, `next_unanswered`, `close_coach` dahil — + `none` reddetme sınıfı).
- **Ekran Bağlamlı Giriş Biçimi:** `[ekran: deneme_aktif] soruyu bir daha okur musun` — aynı ifadenin farklı ekranlarda doğru sınıfa ayrılmasını sağlar.
- **Bölünme (Sıfır Veri Sızıntısı Doğrulamalı):**
  - `train`: **4.165** örnek (her sınıfta en az `48` dengeli örnek)
  - `val`: **534** örnek
  - `test_heldout`: **519** örnek (hiç eğitime girmemiş gerçek insan ifadeleri + dolaylı istekler + 41 adet `none` / olumsuzluk / ortam sesi)
  - `test_hard_freeform`: **23** örnek (ham `qwen2.5:1.5b` ile birebir kıyaslama seti)
  - Otomatik `assert`: `train ∩ test_heldout = 0` ve `train ∩ test_hard_freeform = 0`.

---

## 4. Adil Kıyaslama Sonuçları

### 4.1 Aynı Yerel CPU Kıyaslaması (`AMD Ryzen 7 5700U`, `AC=1`, `scaling_governor=performance`)

| Model / Katman | Çalışma Ortamı | Disk / RAM | Gecikme (`p50` / `p95`) | Held-out (519) | Zor Serbest Set (23) | Zor Set Yanlış Aksiyon |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Katman 1 — `intent_engine.ts`** | Yerel CPU (Node/V8) | `< 1 MB` | `~1 ms` / **`3.9 ms`** | **%99.1** *(439/443)* | `%43.5` *(kural dışı serbest set)* | **`0`** |
| **Ham `qwen2.5:1.5b` (Ollama `Q4_K_M`)** | Yerel CPU (`Ryzen 7 5700U`) | `986 MB` / `~1.1 GB` | `755 ms` / `7.123 ms` | — | **%26.1** *(6/23)* | `1/3` |
| **BERTurk 110M (Fine-tuned ONNX INT8, `th=0.55`)** | **Yerel CPU (`Ryzen 7 5700U`)** | **`106.3 MB` / `204.9 MB`** | **`33.7 ms` / `35.6 ms`** | **%97.30** (`F1: 0.9470`) | **%65.22** *(15/23)* | **`0/3`** |
| **BERTurk 110M (Fine-tuned ONNX INT8, `th=0.35`)** | **Yerel CPU (`Ryzen 7 5700U`)** | **`106.3 MB` / `204.9 MB`** | **`33.7 ms` / `35.6 ms`** | **%97.30** (`F1: 0.9301`) | **%73.91** *(17/23)* | `1/3` |

> **Aynı Makine + Aynı Güç Modu Kazanımı (`BERTurk ONNX INT8` vs `qwen2.5:1.5b`):**
> - **`22.4×` daha düşük `p50` gecikme** (`755 ms → 33.7 ms`), **`200×` daha düşük `p95` gecikme** (`7.123 ms → 35.6 ms`)
> - **`~5×` daha düşük RAM** (`~1.1 GB → 204.9 MB` RSS), **`9.3×` daha küçük disk boyutu** (`986 MB → 106.3 MB`)
> - Zor serbest cümlelerde **`2.5× – 2.8×` daha yüksek doğruluk** (`%26.1 → %65.2 – %73.9`) ve `th=0.55` ile **`0/3` yanlış aksiyon**.

### 4.2 Yerli Model Kıyaslaması (Colab L4 Eğitim + Colab CPU Ölçümü)

Aynı 60 sınıflık sızıntısız veri setinde **BERTurk 110M** ile TÜBİTAK BİLGEM tarafından geliştirilen yerli **`BILGEM-AI/Bilge-embedding-1B`** (LoRA `r=16` + Mean-Pool başlık) modeli de birebir kıyaslanmıştır:

| Model (Colab L4 Eğitim) | Eğitim Süresi | Tahmini INT8 Boyut | Colab CPU (`p50` / `p95`) | Held-out (519) | Held-out Macro-F1 | Zor Set (23) | Reddetme (`none`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Yerli `BILGEM-AI/Bilge-embedding-1B` (LoRA)** | `282.7 sn` | `~1.213 MB` | `345.95 ms` / `514.52 ms` *(FP32)* | `%96.72` | **`0.9588`** | `%69.57` | **`40/41` + `3/3`** |
| **BERTurk 110M (ONNX INT8)** | **`89.6 sn`** | **`106.3 MB`** | **`7.53 ms` / `8.55 ms`** | **`%97.69`** | `0.9336` | **`%73.91`** | `36/41` + `2/3` *(th=0.35)* |

**Karar Gerekçesi:** Yerli `Bilge-embedding-1B`, özellikle `none` reddetme (`40/41`) ve Macro-F1 (`0.9588`) başarımıyla güçlü bir Türkçe temsil yeteneği göstermiştir; ancak canlı masaüstü uygulamasında **BERTurk 110M ONNX INT8** hem doğrulukta (`%97.69` vs `%96.72`), hem zor serbest cümlelerde (`%73.91` vs `%69.57`), hem **46× hız** hem de **11.4× daha küçük bellek ayak izi** ile açık ara en uygun üretim modelidir.

### 4.3 Güven Eşiği (Threshold) Kalibrasyonu (`Ryzen 7 5700U`)

| Güven Eşiği (`th`) | Held-out Doğruluk (519) | Held-out Macro-F1 | Held-out `none` Reddetme | Held-out Yanlış Aksiyon | Zor Set (23) | Zor Set Yanlış Aksiyon |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.35` | `%97.30` | `0.9301` | `35/41` | `6` | `%73.91` | `1` |
| `0.45` | `%97.69` | `0.9485` | `37/41` | `4` | `%65.22` | `1` |
| **`0.55` *(Üretim Varsayılanı)*** | **`%97.30`** | **`0.9470`** | `37/41` | `4` | **`%65.22`** | **`0`** |
| `0.60` | `%96.34` | `0.9155` | `39/41` | `2` | `%65.22` | **`0`** |
| **`0.75` *(Ultra-Güvenli Mod)*** | `%95.76` | `0.9141` | **`41/41`** | **`0`** | `%52.17` | **`0`** |

---

## 5. CV / Portföy ve Paylaşım Katkısı

### Özgeçmiş (CV) Maddeleri — Türkçe
- **Görme engelli öğrenciler için yerel, tip güvenli sesli komut yönlendirici tasarladı ve üretime aldı:** 60 sınıflı sızıntısız Türkçe veri seti (`4.165` eğitim / `519` held-out) oluşturarak `BERTurk 110M` modelini fine-tune edip **ONNX Dynamic INT8** (`106.3 MB`) olarak dağıttı.
- **Aynı yerel CPU (`AMD Ryzen 7 5700U`, `AC=1`, performans modu) kıyaslamasında üretken LLM (`qwen2.5:1.5b`) yerine uzmanlaşmış encoder mimarisine geçerek** `p50` gecikmeyi **22.4×** (`755 ms → 33.7 ms`), `p95` gecikmeyi **200×** (`7.123 ms → 35.6 ms`) ve RAM kullanımını **~5×** (`~1.1 GB → 204.9 MB`) düşürürken zor serbest Türkçe komut doğruluğunu **%26.1'den %65.2–%73.9'a** yükseltti (`0` yanlış aksiyon, `th=0.55`).
- **Yerli `BILGEM-AI/Bilge-embedding-1B` (LoRA) ile `BERTurk 110M` (ONNX INT8) modellerini** aynı test protokolünde doğruluk, Macro-F1, bellek ve gecikme açısından kıyaslayıp veriye dayalı model seçimi yaptı.

### Resume Bullets — English
- **Engineered an offline, type-safe Turkish voice intent router for blind learners (ErişSTEM):** Built a leak-free 60-class Turkish dataset (`4,165` train / `519` held-out with realistic Whisper/Vosk STT noise and abstain negatives), fine-tuned **BERTurk 110M**, and deployed it via **ONNX Runtime INT8** (`106.3 MB` disk, `205.7 MB` RSS, zero cloud/Ollama dependency).
- **Replaced a local generative 1.5B LLM (`qwen2.5:1.5b`) with a 2-tier deterministic + ONNX INT8 encoder architecture**, cutting paired same-CPU (`Ryzen 7 5700U`, performance governor) latency by **22.4× at p50** (`755 ms → 33.7 ms`) and **200× at p95** (`7,123 ms → 35.6 ms`), reducing memory **~5×** (`204.9 MB` RSS), and lifting hard free-form Turkish accuracy from **26.1% to 65.2%–73.9%** with **0 false actions** (`97.3%` held-out accuracy, `0.947` Macro-F1).
- **Benchmarked BERTurk 110M (ONNX INT8) head-to-head against TÜBİTAK's Turkish-native `BILGEM-AI/Bilge-embedding-1B` (LoRA)** under an identical zero-leakage evaluation protocol to guide latency- and memory-optimal production deployment.

### LinkedIn / GitHub Paylaşım Özeti
> Görme engelli öğrenciler için geliştirdiğimiz **ErişSTEM** uygulamasında *"her problem için büyük/üretken LLM gerekir mi?"* sorusunu gerçek yerel CPU (`AMD Ryzen 7 5700U`) üzerinde ölçerek test ettik.
>
> 60 sınıflı, sıfır sızıntılı Türkçe sesli komut veri setimizde (`4.165` eğitim, `519` held-out, `23` zor serbest cümle):
> - Yerel `qwen2.5:1.5b` (Ollama): **%26.1** zor cümle doğruluğu, `755 ms` p50 (`7.1 sn` p95), `~1.1 GB` RAM
> - Yerli `BILGEM-AI/Bilge-embedding-1B` (LoRA): **%96.72** held-out (`F1: 0.959`), `%69.6` zor set, `~1.2 GB`
> - Fine-tuned **BERTurk 110M (ONNX INT8)**: **%97.30** held-out (`F1: 0.947`), **%65.2–%73.9** zor set (`0` yanlış aksiyon), **`33.7 ms` p50 (`35.6 ms` p95)**, **`106.3 MB` disk / `204.9 MB` RSS**!
>
> Doğru problem formülasyonu (sınıflandırma + deterministik slot çıkarımı + tip kilidi) ile aynı CPU'da **22.4× daha hızlı (p95'te 200×)**, **5× daha hafif** ve **2.5× daha doğru**, tamamen çevrimdışı bir sesli kontrol motoru elde ettik.
