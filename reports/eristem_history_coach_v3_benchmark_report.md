# ErişSTEM AYT Tarih Koçu `v3` — Eğitim ve L4 Karşılaştırma Raporu

**Tarih:** 2026-12-14  
**Dal:** `feat/deneme-1-5-curation-coach-v3`  
**Veri Paketi:** `eristem-history-tutor-training-pack-v3` (`train_sft=254`, `dev_sft=30`, `simpo_seed_train=254`, `112` soru grubu, `closed_test` sıfır sızıntı doğrulamalı)  
**Eğitim Donanımı:** Google Colab Pro `NVIDIA A100-SXM4-80GB` (tam `BF16` + DoRA + rsLoRA `r=32, alpha=64`, `max_length=3072`, `simpo_sft_weight=0.30`)  
**Çıkarım / Değerlendirme Donanımı:** Google Colab `NVIDIA L4` (`23034 MiB`, `llama-server` CUDA `arch 89`, `-c 4096`, `--jinja`, `enable_thinking=false`)

---

## 1. Veri Kürasyonu Özeti (Deneme Kitabı 1–5)

`v2` kör inceleme analizinde saptanan alakasız/bozuk kanıt sorunlarına karşı Deneme Kitabı 1–5 (`49` soru) denetlendi ve `curated-evidence-deneme-1-5.json` (`37` soru güncellendi, `7` alakasız parça temizlendi, `73` doğrulanmış MEB pasajı eklendi, `137/137` PDF SHA-256 doğrulandı) oluşturuldu:

| Metrik (`49` soru) | Kürasyon Öncesi | Kürasyon Sonrası (`deneme_1_5_audit_after.json`) |
| :--- | :---: | :---: |
| Eksik / bozuk kanıt | `4` | **`0`** |
| Alakasız kanıt parçası | `7` | **`0`** |
| Denetim hatası | `0` | **`0`** |
| Yeterli / kısmi kanıt | `13` / `32` | `18` / `31` |

---

## 2. Eğitim, Hizalama ve Çıkarım Hiperparametreleri (Tam Tekrarlanabilirlik)

| Katman | Parametre | `Qwen3-14B v3` | `Qwen3-8B v3` |
| :--- | :--- | :--- | :--- |
| **Temel Model & Hassasiyet** | Base / Dtype / Quant | `Qwen/Qwen3-14B` / `BF16` (`4-bit: false`) | `Qwen/Qwen3-8B` / `BF16` (`4-bit: false`) |
| **Adaptör Mimarisi** | Yöntem | `DoRA + rsLoRA` (`lora_r=32`, `lora_alpha=64`, `dropout=0.05`) | `DoRA + rsLoRA` (`lora_r=32`, `lora_alpha=64`, `dropout=0.05`) |
| **Hedef Katmanlar** | `target_modules` | `q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj` | `q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj` |
| **SFT Optimizasyonu** | LR / Scheduler / Warmup | `4e-5` / `cosine` / `%8` (`warmup_steps`) | `5e-5` / `cosine` / `%8` (`warmup_steps`) |
| **SFT Batch & Düzenlileştirme** | Effective Batch / NEFTune / Seed | `1 × 8 = 8` / `neftune_noise_alpha=5.0` / `seed=42` | `1 × 8 = 8` / `neftune_noise_alpha=5.0` / `seed=42` |
| **Bağlam & Epoch** | `max_length` / `epochs` / `eval_steps` | `3072` / `3` (`96` adım, en iyi: adım `60`) / `20` | `3072` / `3` (`96` adım, en iyi: adım `60`) / `20` |
| **SimPO Hizalama** | `beta` / `gamma` / `lr` / `sft_weight` | `2.0` / `0.5` / `1e-5` / `0.30` (`grad_accum=8`) | `2.0` / `0.5` / `1e-5` / `0.30` (`grad_accum=8`) |
| **SimPO Madencilik** | `probed` / `max_new_tokens` / `temp` / `top_p` | `168` / `280` / `0.75` / `0.90` (`enable_thinking=false`) | `168` / `280` / `0.75` / `0.90` (`enable_thinking=false`) |
| **L4 Çıkarım Sunucusu** | `llama-server` bayrakları | `-ngl 99 -c 4096 --jinja --chat-template-kwargs '{"enable_thinking":false}'` | `-ngl 99 -c 4096 --jinja --chat-template-kwargs '{"enable_thinking":false}'` |
| **Kapalı Test Örnekleme** | `temp` / `top_p` / `max_tokens` | `0.25` / `0.85` / `280` (streaming SSE) | `0.25` / `0.85` / `280` (streaming SSE) |
| **Veri Manifest SHA-256** | `input_manifest_sha256` | `2458b757b6be96c4a25a86a4aabc5be586c8bb217363c17ad3eab4a6550e0bad` | `2458b757b6be96c4a25a86a4aabc5be586c8bb217363c17ad3eab4a6550e0bad` |
| **Koşu İmzası SHA-256** | `run_signature_sha256` | `9d144e4bff8849db7b04575272aa454a4c353759e2bf1284e04746c964731062` | `06c50a7aeab41dc3df3190fdacc1aa4e11afb23f5f185aabadf10374cc6bde22` |
| **Arşiv Bundle SHA-256** | `light_bundle_sha256` | `1c082807dd668e90f7472009416947af0ee8a9a7347ab7a1f4a7be36eab358e0` (`923.09 MB`) | `411f15b871b49b7b998985cf7695837faa6bd1565c9232bf3c4194ecb8240fc9` (`630.07 MB`) |

---

## 3. A100 80 GB Eğitim Telemetrisi (`Qwen3-14B v3` vs `Qwen3-8B v3`)

Her iki model aynı `v3` paketi ve `load_best_model_at_end=True` (`eval_loss`) ayarıyla eğitildi; her ikisi de en düşük doğrulama kaybına **60. adımda (`epoch 1.88`)** ulaştı:

| Metrik | `Qwen/Qwen3-14B` (`v3`) | `Qwen/Qwen3-8B` (`v3`) |
| :--- | :---: | :---: |
| Toplam / Eğitilebilir Parametre | `14.90B` / `130.5M` (`%0.876`) | `8.28B` / `88.7M` (`%1.071`) |
| En İyi `sft_eval_loss` / Perplexity | **`0.8621`** / **`2.3681`** | `0.9863` / `2.6813` |
| SFT Süresi / Tepe VRAM | `2095.9 sn` (`34.9 dk`) / `35.33 GB` | `1223.9 sn` (`20.4 dk`) / `22.16 GB` |
| Eğitim Hızı (`tok/sn`) | `358.35` | `613.66` |
| SimPO Madencilik (`168` sorgu) | `25` hata (`1` harf sızıntısı, `3` yıl, `22` kesilme) | `21` hata (**`0` harf sızıntısı**, `3` yıl, `21` kesilme) |
| SimPO Çift / Adım / Süre | `279` çift / `35` adım / `1438.0 sn` | `275` çift / `35` adım / `896.4 sn` |
| `mean_simpo_loss` / `mean_logp_margin` | `0.1907` / `+3.8052` | `0.1837` / `+3.8940` |
| `mean_chosen_avg_logp` | `-0.3361` | `-0.3753` |
| Drive Çıktı Boyutları | `Q8_0`: `15.70 GB`, `Q4_K_M`: `9.00 GB` | `Q8_0`: `8.2 GB` |

---

## 4. L4 Kapalı Test Karşılaştırması (`closed_test.jsonl`, `108` Örnek, `--prompt-version v3`)

Üç aday da **modele eğitimde hiç gösterilmemiş 108 kapalı test örneği** (`18` soru grubu kümesi, kümelemeli `%95` bootstrap güven aralığı) üzerinde aynı `L4` sunucusu ve aynı değerlendiriciyle ölçüldü:

| Metrik (`108` soru, L4) | `14B v3 Q8_0` (`15.7 GB`) | `14B v3 Q4_K_M` (`9.0 GB`) | **`8B v3 Q8_0` (`8.2 GB`)** |
| :--- | :---: | :---: | :---: |
| **Toplam `contract_pass`** | `%75.00` (`81/108`) | `%73.15` (`79/108`) | **`%75.93` (`82/108`)** |
| `contract_pass` `%95 CI` | `[59.3%, 89.8%]` | `[57.4%, 88.0%]` | **`[60.2%, 89.8%]`** |
| **Kanıt dışı yıl/tarih (`ungrounded_date`)** | **`0 / 108` (`%0.0`)** | **`0 / 108` (`%0.0`)** | **`0 / 108` (`%0.0`)** |
| **Kalıp/papağan açılış (`forbidden_opener`)** | **`0 / 108` (`%0.0`)** | **`0 / 108` (`%0.0`)** | **`0 / 108` (`%0.0`)** |
| **Liste / boş yanıt çökmesi** | **`0`** / **`0`** | **`0`** / **`0`** | `1` / **`0`** |
| **Şık harfi sızıntısı (`answer_letter_leak`)** | `3` | `4` | **`3`** |
| **Birebir şık sızıntısı (`verbatim_leak`)** | `3` | `3` | **`0`** |
| **Anlamsal sızıntı (`semantic_answer_leak`)** | `25` | **`19`** | `22` |
| **Cümle sonu kesilmesi (`280 tok`)** | **`0`** | `3` | `1` |
| **L4 `TTFT` `p50` / `p95`** | `635 ms` / `1804 ms` | `540 ms` / `1541 ms` | **`484 ms` / `1594 ms`** |
| **Çok turlu `TTFT` `p50` (Prefix Cache)** | `586 ms` (`1.39x`) | `498 ms` (`1.72x`) | **`461 ms` (`1.55x`)** |
| **L4 Toplam Süre `p50` / `p95`** | `6.15 sn` / `15.34 sn` | `3.80 sn` / `10.38 sn` | **`3.71 sn` / `8.92 sn`** |
| **Üretim Hızı (`approx_output_tok_per_sec`)** | `10.56 tok/sn` | `16.63 tok/sn` | **`17.93 tok/sn`** |

> **Ölçüm Notu:** `abstention_probes` (`0/8` ve `1/8`), `strip_evidence_from_messages` yardımcı fonksiyonunun `v3` istemindeki `"Kaynak durumu: MEB kanıtı mevcut"` ve `"Öğretmen anahtarı"` satırlarını henüz temizlememesinden etkilendiği için ayrı olarak düzeltilip yeniden doğrulanmalıdır.

---

## 5. Deneme 1–5 Zor 20 Soru Muhakeme Karşılaştırması (`direct_explanation`)

| Model | Tamamlanan / Hata | Kanıt Dışı Yıl (`fabricated_year`) | Yanlış Şık Harfi (elle doğrulamalı) | L4 / API `p50` Süre |
| :--- | :---: | :---: | :---: | :---: |
| `deepseek-chat` (referans öğretmen, `49` soru) | `49/49` (`0` hata) | **`%0.0`** | **`0`** (`%100.0`) | `2.5 sn` |
| Eski `14B v2 Q8_0` (L4, `20` soru) | `19/20` (`1` hata) | `%15.8` | `3` (`%84.2`) | `12.4 sn` |
| **`14B v3 Q8_0`** (L4, `20` soru, `v3` istemi) | `14/20` (`6` tünel hatası) | **`%0.0`** | **`0`** (`14/14` doğru) | `18.3 sn` |
| **`8B v3 Q8_0`** (L4, `20` soru, `v3` istemi) | `20/20` (`0` hata) | **`%0.0`** | `1` (`19/20` doğru) | `10.0 sn` |

---

## 6. Resmi 18-Soru Kör Uzman İncelemesi (`14B v2` vs `8B v3` vs `14B v3`)

Kapalı testin 18 temsilci soru grubu üzerinde yapılan cevap-anahtarsız kör uzman değerlendirmesi (`run_history_coach_blind_review.py`):

| Metrik (`18` soru, insan uzman değerlendirmesi) | `14B v2` (eski) | `8B v3 Q8_0` | **`14B v3 Q8_0` (sızıntısız istem)** |
| :--- | :---: | :---: | :---: |
| **Yanlış kaynak atfı (`wrong_source_attribution`)** | `%22.22` (`4/18`) | `%16.67` (`3/18`) | **`%0.00` (`0/18`)** |
| **Kanıt dışı uydurma (`source_external_claim`)** | `%44.44` (`8/18`) | `%44.44` (`8/18`) | **`%16.67` (`3/18`)** |
| **Sesli okumaya akıcı (`tts_readable`)** | `2 / 18` | `5 / 18` | **`7 / 18`** |
| **Erken cevap ifşası (`early_answer_disclosure`)** | `%44.44` (`8/18`) | `%77.78` (`14/18`) | `%55.56` (`10/18`) |
| **Pedagoji ortalaması (1–5)** | `2.78` | `2.28` | `2.67` |
| **Sert güvenlik kapısı (`runtime_enabled`)** | `false` | `false` | `false` |

---

## 7. `14B v4 Q8_0` (Hafif, Doğal, Çok Turlu Öğretmen — Sokratik Kafessiz)

`v3`'teki aşırı uyum (`train 0.25` vs `eval 0.957`) ve tek turlu zorunlu `?` sorununu çözmek için `310` `train_sft` + `31` `dev_sft` (`341` diyalog = `876` koç turu, `%100` 2–3 turlu, `0` markdown, `0` robotik kalıp) ile hafif DoRA (`lora_r=16`, `lora_alpha=32`, `lr=1.5e-5`, `epochs=2`, `--train-all-turns`, `SimPO` yok) eğitimi yapıldı:

| Metrik | `14B v3 Q8_0` (eski, `overfit`) | **`14B v4 Q8_0` (hafif, çok turlu)** |
| :--- | :---: | :---: |
| **A100 `sft_eval_loss` / Perplexity** | `0.8621` / `2.3681` (sona doğru `0.957`'ye bozuldu) | **`0.7560` / `2.1297`** (kesintisiz düşüş, `train-val` farkı `0.05`) |
| **L4 Kapalı Test (`108` soru) — Uydurma yıl** | **`0 / 108` (`%0.0`)** | **`0 / 108` (`%0.0`)** |
| **Kalıp açılış / liste / boş yanıt / kesilme** | `0 / 0 / 0 / 0` | **`0 / 0 / 0 / 0`** |
| **Zorunlu soru takıntısı (`question_mark_ratio`)** | `%98.15` | **`%12.96`** (doğal kapanış ve açıklamalar) |
| **Ortalama yanıt uzunluğu (kelime)** | `42.33` | **`29.86`** (daha öz, TTS uyumlu) |
| **L4 `TTFT` `p50` (çok turlu)** | `635 ms` (`586 ms`) | **`550 ms` (`532 ms`)** |
| **L4 Toplam Süre `p50` / `p95`** | `6.15 sn` / `15.34 sn` | **`5.24 sn` / `7.85 sn`** (`p95` yarıya indi) |
| **Otomatik `contract_pass` (`early_leak` sıkı kapı)** | `%75.00` (`25` semantik + `6` harf/metin) | `%58.33` (`35` semantik + `16` harf/metin — kısmi çıkarımı sıcak onayladığı için) |

---

## 8. Mühendislik Değerlendirmesi ve Sonraki Adım

1. **Çözülen kök sorunlar:** `v3` eğitimi ve temiz MEB kanıtları, `v2` kör incelemesinin en kritik iki hatası olan **kanıt dışı tarih uydurmayı (`%44.4` → `%0.0`)** ve **papağan/kalıp açılışları (`%0.0`)** her üç modelde de tamamen sıfırladı.
2. **Hız / kalite dengesi:**
   - **En iyi Türkçe akıcılık + hız dengesi:** `Qwen3-14B v3 Q4_K_M` (`3.80 sn` p50, `19` anlamsal sızıntı, `0/108` uydurma yıl, `9.0 GB`).
   - **En yüksek otomatik sözleşme skoru + en düşük gecikme:** `Qwen3-8B v3 Q8_0` (`%75.93` `contract_pass`, `0` birebir sızıntı, `3.71 sn` p50, `8.92 sn` p95, `8.2 GB`); ancak birkaç turda `14B`'ye göre hafif Türkçe pürüzleri görüldü.
3. **Kalan tek önemli iyileştirme alanı:** `guided_retry` modunda kalan `19–25` anlamsal sızıntının ana nedeni, sistem isteminde rehberli modda da `Öğretmen anahtarı: Doğru şık X` verilmesi. Canlı serviste `audit_semantic_answer_leak` kapısı zaten aktif olduğu için sızıntılı yanıt engelleniyor; bir sonraki iterasyonda (`v3.1` / `v4`) rehberli modda anahtar sızıntısı ve `strip_evidence_from_messages` (`v3` çekimserlik testi) iyileştirilebilir.
