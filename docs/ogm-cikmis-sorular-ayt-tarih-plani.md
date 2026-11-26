# OGM çıkmış AYT Tarih-1 soruları: yerel pilot planı

## Amaç

Kullanıcı, OGM'nin 2018–2026 AYT çıkmış sorular derlemelerindeki Tarih-1
sorularını yerel uygulamada çözebilmeli. Soru kökü ve şıklar değişmediği için
sesleri Kaggle GPU'da önceden üretilip yerel ses deposundan oynatılacak;
çözüm sırasında yeniden sentez beklenmeyecek.

## Kaynak envanteri

| Rol | Yerel dosya | Tarih-1 sayfaları | Soru/cevap kaydı |
| --- | --- | --- | --- |
| Birincil öğrenci kaynağı | `data/private/ogm-released-ayt-2018-2026-v1/CS_AYT_EA_2018_2026.pdf` | 89–108 | 89 |
| Paralel karşılaştırma kaynağı | `data/private/ogm-released-ayt-2018-2026-v1/CS_AYT_SOZ_2018_2026.pdf` | 89–108 | 89 |

Dosyaların SHA-256 değerleri, indirme URL'leri ve türetilmiş artefakt yolları
`data/private/yks-ayt-source-v1/ogm-released-ayt-history-source-inventory-v1.json`
içinde tutulur. Aynı kapsamı iki kez öğrenciye göstermemek için EA sürümü
birincildir; SÖZ sürümü karşılaştırma ve çıkarım denetimi içindir.

## Tamamlanan hazırlık

- Her PDF'den Tarih-1 sayfa başlığına göre soru/şık/koordinat çıkarıldı.
- PDF içindeki Tarih-1 cevap anahtarı kaynak checksum'ına bağlandı.
- Her kaynakta 89 cevap kaydı bulundu.
- Metin katmanındaki görsel veya düzen bağımlılığı olan 28 kayıt ayrı inceleme
  kuyruğuna alındı. Metin tabanlı 62 kayıt ilk ses üretim dalgasına adaydır.
- PDF sonundaki cevap anahtarı sayfasının soru olarak alınması engellendi.

## Artefaktlar

- EA adayları: `data/private/yks-ayt-source-v1/ogm-released-ayt-ea-history-candidates-v1.json`
- EA cevap anahtarı: `data/private/yks-ayt-source-v1/ogm-released-ayt-ea-history-answer-key-v1.json`
- SÖZ adayları: `data/private/yks-ayt-source-v1/ogm-released-ayt-soz-history-candidates-v1.json`
- SÖZ cevap anahtarı: `data/private/yks-ayt-source-v1/ogm-released-ayt-soz-history-answer-key-v1.json`

Bu artefaktlar private kalır; öğrenci API'si bunları doğrudan sunmaz.

## Sonraki uygulama adımları

1. EA adaylarından yalnız metin tabanlı, tekil yıl taşıyan 62 soruyu
   `released_ogm_history_practice` paketi olarak birleştir. Cevap anahtarını
   yalnız yerel puanlayıcı kullanır; Kaggle LLM istemine girmez.
2. Bu paketin her soru kökü ve A–E şıkkı için sabit sesletim birimleri üret.
   Birim kimliği kaynak checksum'ı, soru kimliği, rol ve konuşma metni
   checksum'ından türetilir.
3. Kaggle'da sesleri üret, her WAV için RIFF/WAVE doğrulaması ve SHA-256 kaydı
   oluştur; çıktı dosyalarını private ses deposuna indir. Uygulama yalnız
   manifestteki birebir metin/model/checksum eşleşmesini oynatır.
4. Görsel/düzen kuyruğundaki 28 soruyu ayrı erişilebilir açıklama çalışmasıyla
   ele al. Açıklaması olmayan harita, tablo veya şekil sorusu sesli denemeye
   alınmaz.
5. Yeni pratik paketini mevcut 81 soruluk yerel pilot paketinden ayrı bir
   giriş olarak göster. Böylece geri dönüşte aktif pilot paketi değişmeden
   kalır.

## Ses üretim sırası

İlk Kaggle işi EA kaynağındaki 62 metin tabanlı sorudur. Bu, soru kökü ve beş
şık için en fazla 372 sabit ses birimi demektir; yinelenen metinler manifest
düzeyinde tek kayda düşürülür. Kaggle LLM köprüsü bu TTS hattından bağımsızdır:
LLM yanıtı dinamik, soru/şık sesleri ise önceden üretilmiş sabit varlıklardır.

İlk manifest `data/private/ogm-released-ayt-history-v5-audio-input-v1/manifest.json`
altında hazırdır: 62 soru, 372 birim ve 368 benzersiz metin içerir. Mevcut
Kaggle V5 koşucusu rakam içeren sesletimleri ayrı telaffuz doğrulamasına
bıraktığından 67 birim bu ilk koşumda bekletilir; kalan 305 birim doğrudan
üretim adaydır. Rakamlı birimler için normalizasyon kuralı ve ayrı Kaggle
koşumu tamamlanmadan yerel Piper geri dönüşü kullanılır.
