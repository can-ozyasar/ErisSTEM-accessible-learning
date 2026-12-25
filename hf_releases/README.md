# ErişSTEM — Hugging Face Yayın Paketleri & Kalite Değerlendirmesi

Bu dizin, **ErişSTEM** projesinde fine-tune edilen 3 modelin Hugging Face Hub standartlarına (YAML metadata + Model Card + lisans/telif hijyeni + bağımsız çıkarım kodu + doğrulanmış metrik JSON + güvenli yükleyici) göre **ayrı ayrı paketlenmiş** yayın klasörlerini içerir.

## 1. Dürüst Yayınlanabilirlik Değerlendirmesi ("Paylaşmaya Değer mi?")

| Sıra | Paket Klasörü | Model / Görev | Yayın Önerisi | Ağırlık Durumu | Gerekçe |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **1** | `1-eristem-voice-intent-router-berturk-int8/` | **BERTurk 110M ONNX INT8** (60 sınıflı Türkçe Sesli Komut Niyet Yönlendirici) | **KESİNLİKLE YAYINLA (10/10)** | **Hazır (`106.3 MB` yerelde kopyalandı)** | `MIT` lisanslı, %100 kendi telifsiz verimiz, `Ryzen 7 5700U` CPU'da `33.7 ms p50` (`qwen2.5:1.5b`'ye karşı `22.4×` hızlı, `p95`'te `200×`), `%97.30` held-out doğruluk, 0 PyTorch bağımlılığı. Açık kaynak Türkçe erişilebilirlik ekosistemi için doğrudan kullanılabilir yüksek kaliteli ürün. |
| **2** | `2-eristem-history-coach-14b-v52-sft/` | **Qwen3-14B BF16 DoRA+rsLoRA (`v5.2-SFT`)** (Türkçe Sokratik Tarih Öğretmeni) | **KESİNLİKLE YAYINLA (9/10)** | **Google Drive'da (`sft_adapter/` ~265 MB + `history-coach-sft-q8_0.gguf` 15.7 GB)** | `Apache-2.0` uyumlu, özgün sıfır-çelişkili tur bazlı unrolling + Türkçe `<think>` + `v5.1 -> v5.2-SimPO -> v5.2-SFT` ablasyon bulgusu, `108` kilitli testte `%80.56` geçiş & `%0.0` uydurma, `36` kör denetimde `0/36` halüsinasyon. Telifli MEB PDF/soru setleri **asla** dahil edilmeden yalnızca ağırlık + prompt sözleşmesi + metrik özeti paylaşılır. |
| **3** | `3-eristem-chatterbox-tr-t3-v5/` | **Chatterbox Multilingual V3 Türkçe `T3` (`v5-grouped`)** (TTS Adaptasyonu) | **KOŞULLU / ARAŞTIRMA ÖNİZLEMESİ (6.5/10)** | **Özel Kaggle çıktısında (`t3_mtl23ls_v3.safetensors`, 2.0 GiB)** | Gerçek bir `V1 -> V5` hata ayıklama ve çapraz-referans mühendisliği var (`10-3-1` ilk kör test, `+0.51 pp` Whisper), **ancak** 2. yeni tarih testinde temel V3 `5-3` önde çıktı ve kaynak tek-konuşmacı ses derlemi (`omersaidd/tts_nisan_kumru_tur`) için ses/konuşmacı hakları nedeniyle **non-commercial / gated research preview** olarak ve **referans WAV koymadan** paylaşılması gerekir. |

## 2. Güvenli Yayınlama Kuralları (Otomatik Denetimli)

`upload_to_hub.py` betiği yükleme öncesinde şu kontrolleri zorunlu kılar:
1. **Telif / Gizlilik Kalkanı:** `.env`, `*.pdf`, `*.db`, `*.wav`, `closed_test*`, `simpo_pairs*`, `train_sft*`, `eval_closed_test_*` gibi gizli veya telifli dosyalar klasörde bulunsa bile yüklemeyi **reddeder**.
2. **YAML Frontmatter Doğrulaması:** Model Kartı (`README.md`) geçerli Hugging Face YAML başlığına sahip olmalıdır.
3. **SHA-256 Bütünlük Doğrulaması:** `model_int8.onnx` ve `t3_mtl23ls_v3.safetensors` ağırlıklarının SHA-256 parmak izini yüklemeden önce kontrol eder.

## 3. Hızlı Yayınlama Komutları

```bash
pip install huggingface_hub
hf auth login

# 1) Önce dry-run ile tüm kontrolleri doğrula:
python3 hf_releases/upload_to_hub.py --model intent --repo-id <HF_KULLANICI_ADIN>/eristem-voice-intent-router-berturk-int8 --dry-run

# 2) Intent Router'ı hemen yayınla (ağırlıklar zaten klasörde!):
python3 hf_releases/upload_to_hub.py --model intent --repo-id <HF_KULLANICI_ADIN>/eristem-voice-intent-router-berturk-int8

# 3) LLM için Colab Drive'dan indirmeden tek hücrede yayınlama:
#    hf_releases/2-eristem-history-coach-14b-v52-sft/WEIGHTS_PLACEMENT.md dosyasına bakın.

# 4) TTS Research Preview için (önce --private ile açıp kontrol etmeniz önerilir):
#    hf_releases/3-eristem-chatterbox-tr-t3-v5/WEIGHTS_PLACEMENT.md dosyasına bakın.
```
