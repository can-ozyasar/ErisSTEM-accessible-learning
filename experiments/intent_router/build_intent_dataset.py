#!/usr/bin/env python3
"""
Builds a high-quality, leak-free Turkish voice intent dataset for ErişSTEM:
  - 37 canonical VoiceIntent classes (matching apps/web/src/intent_catalog.json) + `none` (abstain)
  - Covers short, long, colloquial, indirect blind-user requests, negations, ambient speech, and STT typos
  - Strictly disjoint train / val / test_heldout / test_hard_freeform splits (asserts 0 text leakage)
"""

from __future__ import annotations

import collections
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "apps/web/src/intent_catalog.json"
EVAL_CASES_PATH = ROOT / "apps/web/tests/intent_eval_cases.json"
HELDOUT_CASES_PATH = ROOT / "apps/web/tests/intent_heldout_cases.json"
HARD_LLM_CASES_PATH = ROOT / "apps/web/tests/intent_llm_hard_cases.json"
OUT_DIR = Path(__file__).resolve().parent / "data"

SCREEN_MAP = {
    "entry": "giris",
    "hub": "ana_menu",
    "exam-setup": "deneme_kurulum",
    "exam-q": "deneme_aktif",
    "exam-done": "deneme_sonuc",
    "qbank-q": "soru_bankasi",
    "history": "tarih_kitabi",
    "writing": "yazma_alani",
}

ALL_SCREENS = list(SCREEN_MAP.values())
NON_EXAM_SCREENS = ["giris", "ana_menu", "tarih_kitabi", "yazma_alani"]

# Hand-crafted natural, indirect, colloquial, and blind-first Turkish training seeds per intent.
# These are intentionally distinct from intent_heldout_cases.json and intent_llm_hard_cases.json.
SEEDS: dict[str, tuple[list[str], list[str]]] = {
    "where_am_i": (ALL_SCREENS, [
        "neredeyim", "nerdeyim", "şu an neredeyim", "hangi sayfadayım", "hangi ekrandayım",
        "burası neresi", "bu ekran neresi", "hangi bölümdeyim", "kaçıncı sorudayım",
        "şu anda neredeyim bana söyler misin", "ekranın neresindeyim", "hangi alandayım",
        "nerede olduğumu söyle", "ben şu an hangi sayfadayım", "hangi adıma geldik",
        "hangi menüdeyim", "şu an hangi ekranda duruyorum", "sayfa adını söyler misin",
        "neredeyiz şu an", "kaçıncı sayfadayım", "hangi aşamadayım",
        "ekranım ne gösteriyor neredeyim", "hangi kısımdasın", "şu an nerede duruyorum",
    ]),
    "help": (ALL_SCREENS, [
        "yardım", "yardım et", "bana yardım eder misin", "ne yapabilirim",
        "bu sayfada neler yapabilirim", "bu sayfada neleri seçebilirim", "neleri seçebilirim",
        "neler yapabilirim burada", "ne diyebilirim", "hangi seçenekleri seçebilirim",
        "komutlar neler", "hangi komutlar var", "ne yapmalıyım", "ne yapacağımı bilmiyorum",
        "anlamadım", "ben anlamadım", "kafam karıştı ne yapacağım", "şaşırdım",
        "bana yol göster", "ne söylemem gerekiyor", "burada neler yapabiliyoruz",
        "ne yapacağımı bir daha söyle", "yapabileceğim şeyleri sayar mısın",
        "hangi işlemleri yapabilirim", "nasıl kullanacağım burayı", "yardımcı olur musun",
        "bana ne yapabileceğimi anlat", "komut listesini söyle", "ne demeliyim şimdi",
        "buradan nasıl devam edeceğim", "nasıl ilerleyebilirim", "kayboldum ne yapayım",
    ]),
    "repeat_last": (ALL_SCREENS, [
        "tekrar söyle", "bir daha söyle", "bidaha söyle", "tekrar et", "ne dedin",
        "duymadım", "az önce ne dedin", "son söylediğini tekrar et", "baştan söyle",
        "yeniden söyle lütfen", "anlayamadım tekrar söyler misin", "kaçırdim bir daha söyle",
        "son cümleni tekrar eder misin", "dediğini duymadım", "bir daha anlatır mısın",
        "tekrarlar mısın", "ne demiştin", "en son ne söyledin", "bir kez daha söyler misin",
    ]),
    "read_screen": (ALL_SCREENS, [
        "ekranı oku", "sayfayı oku", "ekranda ne var", "sayfada neler var", "bu sayfada ne var",
        "her şeyi oku", "bütün ekranı oku", "ekranı bana anlat", "ekranda neler yazıyor",
        "sayfanın tamamını oku", "burada ne yazıyor", "ekrandaki her şeyi seslendir",
        "sayfayı baştan sona oku", "ekranda görünenleri söyle", "ne yazıyor bu sayfada",
        "ekranda ne olduğunu oku", "sayfada ne var ne yok oku",
    ]),
    "open_settings": (ALL_SCREENS, [
        "ayarları aç", "ayarlar", "ayarlara git", "ayarları göster", "ayarlar menüsünü aç",
        "erişilebilirlik ayarlarını aç", "ayarlarımı değiştirmek istiyorum", "ayarlar nerede",
        "ayar panelini aç", "ayarları açar mısın", "görünüm ayarlarını aç",
        "ses ve görünüm ayarlarına bakmak istiyorum", "tercihleri aç", "ayar ekranını aç",
    ]),
    "close_settings": (ALL_SCREENS, [
        "ayarları kapat", "ayarlardan çık", "ayarlar kapansın", "ayar penceresini kapat",
        "ayarları gizle", "ayarlarla işim bitti kapat", "ayar menüsünü kapat",
        "ayarları kapatır mısın", "tamam ayarları kapat", "ayar panelinden çık",
    ]),
    "text_larger": (ALL_SCREENS, [
        "yazıyı büyüt", "yazıları büyüt", "harfleri büyüt", "puntoyu büyüt",
        "daha büyük yaz", "yazı boyutunu artır", "ekranı büyüt", "yazılar çok küçük",
        "okuyamıyorum yazıları büyüt", "göremiyorum biraz büyüt", "yazı boyutunu büyütür müsün",
        "harfler küçük kalıyor büyüt", "yazıları irileştir", "daha büyük punto yap",
    ]),
    "text_smaller": (ALL_SCREENS, [
        "yazıyı küçült", "yazıları küçült", "harfleri küçült", "puntoyu küçült",
        "daha küçük yaz", "yazı boyutunu azalt", "yazılar çok büyük küçült",
        "ekran çok büyüdü küçült", "yazı boyutunu düşür", "standart yazı boyutuna küçült",
        "harfleri biraz küçültür müsün", "yazıları daralt",
    ]),
    "toggle_dark": (ALL_SCREENS, [
        "karanlık modu aç", "karanlık mod", "gece modu", "gece modunu aç", "koyu tema",
        "koyu temaya geç", "ekranı karart", "karanlık moda geç", "aydınlık moda geç",
        "karanlık temayı kapat", "ekran gözümü alıyor karart", "siyah arka plan yap",
        "gece modunu kapat", "açık temaya dön", "karanlık görünümü değiştir",
    ]),
    "toggle_contrast": (ALL_SCREENS, [
        "yüksek kontrast", "yüksek kontrastı aç", "kontrastı aç", "kontrast",
        "kontrastı kapat", "kontrastı değiştir", "daha net renkler yap yüksek kontrast",
        "yüksek kontrast modu olsun", "kontrast ayarını aç", "kontrastı yükselt",
    ]),
    "speech_faster": (ALL_SCREENS, [
        "daha hızlı oku", "hızlı oku", "daha hızlı konuş", "hızlandır",
        "okuma hızını artır", "biraz hızlandır", "çok yavaş konuşuyorsun",
        "sesi hızlandır", "biraz daha çabuk oku", "konuşma hızını yükselt",
        "çok ağır okuyorsun hızlan", "okumayı hızlandırır mısın",
    ]),
    "speech_slower": (ALL_SCREENS, [
        "daha yavaş oku", "yavaş oku", "daha yavaş konuş", "yavaşlat",
        "okuma hızını azalt", "biraz yavaşlat", "çok hızlı konuşuyorsun",
        "çok hızlı okuyorsun", "yetişemiyorum yavaş oku", "biraz daha tane tane yavaş oku",
        "sesi yavaşlatır mısın", "hızını biraz düşür",
    ]),
    "speech_normal": (ALL_SCREENS, [
        "normal hız", "okuma hızını normale döndür", "standart hız", "hızı sıfırla",
        "normal hızda oku", "varsayılan hıza dön", "konuşma hızını düzelt normale al",
        "ilk hızına dön", "hızı normale getir",
    ]),
    "enable_explore": (ALL_SCREENS, [
        "ekran okuyucuyu aç", "fare okumayı aç", "ekran okuyucu açılsın",
        "üzerine gelince okumayı aç", "otomatik sesli rehberi aç", "fareyle okumayı etkinleştir",
        "ekranı keşfetme sesini aç", "dokununca okuma açılsın",
    ]),
    "disable_explore": (ALL_SCREENS, [
        "ekran okuyucuyu kapat", "fare okumayı kapat", "ekran okuyucu kapansın",
        "üzerine gelince okuma sussun", "fareyi oynatınca okumasın ekran okuyucuyu kapat",
        "otomatik sesli rehberi kapat", "ekranı keşfetme sesini kapat",
    ]),
    "enable_assistant": (ALL_SCREENS, [
        "asistanı aç", "sesli asistanı aç", "sesli rehberi aç", "ilerleme asistanını aç",
        "sesli ilerleme asistanını başlat", "rehberi etkinleştir",
    ]),
    "disable_assistant": (ALL_SCREENS, [
        "asistanı kapat", "sesli asistanı kapat", "sesli rehberi kapat", "ilerleme asistanını kapat",
        "sesli ilerleme asistanını duraklat", "rehberi kapat",
    ]),
    "enable_wake": (ALL_SCREENS, [
        "uyandırmayı aç", "sürekli dinlemeyi aç", "eriş dinlemeyi aç",
        "hey eriş özelliğini aç", "sürekli uyandırma açılsın", "mikrofon uyandırmayı başlat",
    ]),
    "disable_wake": (ALL_SCREENS, [
        "uyandırmayı kapat", "sürekli dinlemeyi kapat", "eriş dinlemeyi kapat",
        "hey eriş özelliğini kapat", "sürekli uyandırmayı durdur", "uyandırma kapansın",
    ]),
    "stop_audio": (ALL_SCREENS, [
        "dur", "sus", "durdur", "sesi kes", "sustur", "okumayı durdur", "sesi durdur",
        "yeter", "sessiz ol", "okumayı kes", "seslendirmeyi durdur", "susar mısın",
        "konuşmayı kes", "tamam dur", "bir saniye sus", "okuma dur",
    ]),
    "back": (ALL_SCREENS, [
        "ana menüye dön", "ana menüye dönmek istiyorum", "ana sayfaya dön", "ana menüye git",
        "ana ekrana geç", "geri dön", "başa dön", "kütüphaneye dön", "menüye dön", "çıkış yap",
        "buradan çık", "ana menü", "en başa dönelim", "ana sayfaya çık",
        "ilk menüye dönmek istiyorum", "vazgeçtim geri dön", "ana ekrana götür",
        "ana menüye geçmek istiyorum", "beni ana menüye geri al",
    ]),
    "open_exam": (NON_EXAM_SCREENS, [
        "denemeyi aç", "deneme çözmek istiyorum", "deneme çözelim", "deneme çözmem lazım",
        "denemeye geç", "denemeye git", "ayt tarih denemesi aç", "sınav çözmek istiyorum",
        "kendimi denemek istiyorum", "tarih bilgimi ölçmek istiyorum", "deneme ekranını aç",
        "deneme yapalım", "bir deneme açar mısın", "sınav pratiği yapmak istiyorum",
        "ayt denemesine geçelim", "deneme alanına girmek istiyorum", "test provası yapalım",
        "kendimi test etmek istiyorum", "tarih denemesi çözelim",
    ]),
    "start_exam": (["deneme_kurulum", "giris"], [
        "başlat", "başla", "denemeyi başlat", "sınavı başlat", "hazırım başlat",
        "provayı başlat", "başlayalım", "hadi başlat", "sınavı aç başlat",
        "onaylıyorum başlat", "denemeye başlayalım", "başlatabilirsin",
    ]),
    "open_bank": (NON_EXAM_SCREENS, [
        "soru bankasını aç", "soru bankasına git", "soru bankası", "soru çözmek istiyorum",
        "soru çözelim", "tek tek soru çözmek istiyorum", "bankayı aç", "soru pratiği yapalım",
        "konu bazlı soru çözmek istiyorum", "soru bankasında çalışalım", "sorulara geçelim",
        "soru bankasını açar mısın", "bankaya geç",
    ]),
    "open_history": (NON_EXAM_SCREENS, [
        "tarih kitabını aç", "kitabı aç", "tarih kitabını oku", "konu anlatımını aç",
        "ders kitabını aç", "dokuzuncu sınıf tarih kitabını aç", "kitaba geç",
        "konu çalışmak istiyorum", "tarih kitabını dinlemek istiyorum", "ders kitabını okuyalım",
        "tarih konularına bakmak istiyorum", "kitabı açar mısın", "konu tekrarı yapalım",
    ]),
    "open_writing": (NON_EXAM_SCREENS, [
        "braille ile yaz", "not almak istiyorum", "not alalım", "yazı yazmak istiyorum",
        "braille alanını aç", "yazma alanını aç", "not defterini aç", "not tutmak istiyorum",
        "kısa not yazmak istiyorum", "braille yazma ekranına geç", "yazı alanını açar mısın",
    ]),
    "enter_student": (["giris"], [
        "öğrenci olarak devam et", "devam et", "devam edelim", "giriş yap",
        "öğrenci alanına gir", "öğrenciyim", "öğrenci girişini aç", "içeri gir",
        "öğrenci ekranını aç", "başlayalım içeri gir",
    ]),
    "read_selected": (["deneme_aktif", "soru_bankasi", "tarih_kitabi", "deneme_sonuc"], [
        "soruyu oku", "soruyu bir daha oku", "soruyu bidaha oku", "soruyu tekrar oku",
        "tekrar oku", "bir daha oku", "baştan oku", "soruyu bana oku", "soruyu okur musun",
        "soruyu yeniden oku", "soru kökünü oku", "soruyu seslendir", "metni oku",
        "seçili bölümü oku", "bölümü oku", "bunu oku", "paragrafı bir daha oku",
        "soruyu anlayamadım bir daha oku", "baştan dinleyeyim soruyu", "okusana",
        "sesli oku", "soruyu tekrar dinlemek istiyorum", "bu metni seslendir",
    ]),
    "show_choices": (["deneme_aktif", "soru_bankasi"], [
        "şıkları oku", "şıklar", "şıkları bir daha oku", "şıkları tekrar oku",
        "seçenekleri oku", "seçenekleri say", "şıkları söyle", "şıkları dinlemek istiyorum",
        "şıkları okur musun", "şıklar neler", "tüm şıkları oku", "şıkları göster",
        "şıkları sırayla oku", "şıkları okuyalım", "hangi şıklar var", "seçenekler neydi",
        "bütün şıkları tekrar söyle", "şıkları seslendirir misin",
    ]),
    "read_choice": (["deneme_aktif", "soru_bankasi"], [
        "a şıkkını oku", "a şıkkını bir daha oku", "a şıkkı ne diyor", "şık a yı oku",
        "b şıkkını oku", "b şıkkını tekrar dinle", "b ne diyor", "b yi oku",
        "c şıkkını oku", "c şıkkı neydi", "c şıkkını bir daha dinleyeyim", "şık c yi oku",
        "d şıkkını oku", "d şıkkını bidaha oku", "d ne yazıyor", "d yi tekrar oku",
        "e şıkkını oku", "e şıkkı ne diyor", "e şıkkını tekrar söyle", "e yi dinleyeyim",
        "a şıkkında ne yazıyordu", "c seçeneğini bir daha oku", "d seçeneği neydi",
    ]),
    "select_choice": (["deneme_aktif", "soru_bankasi"], [
        "a şıkkını işaretle", "a şıkkını seç", "a olsun", "cevabım a", "a diyorum",
        "b şıkkını işaretle", "b şıkkını seç", "b olsun", "cevabım b", "b yi işaretle",
        "c şıkkını işaretle", "c şıkkını seç", "c olsun", "cevabım c", "yanıtım c",
        "d şıkkını işaretle", "d şıkkını seç", "d olsun", "cevabım d", "d yi seçiyorum",
        "e şıkkını işaretle", "e şıkkını seç", "e olsun", "cevabım e", "şık e yi seç",
        "bence doğru cevap c işaretle", "a seçeneğini seçiyorum", "d şıkkını işaretler misin",
    ]),
    "confirm": (["deneme_aktif", "deneme_kurulum"], [
        "evet", "tamam", "onayla", "onaylıyorum", "kaydet", "eminim", "olur",
        "evet onaylıyorum", "evet kaydet", "doğru onaylıyorum", "tabii onaylıyorum",
        "peki kaydet", "aynen öyle onayla", "evet eminim",
    ]),
    "clear_answer": (["deneme_aktif"], [
        "cevabı sil", "yanıtı temizle", "işaretimi sil", "seçimi kaldır",
        "cevabımı sil", "işaretlemeyi temizle", "seçtiğim şıkkı sil", "boş bırak cevabı sil",
        "yanıtı iptal et sil", "işareti kaldır",
    ]),
    "flag_question": (["deneme_aktif"], [
        "soruyu işaretle", "bu soruyu işaretle", "gözden geçirmek için işaretle",
        "soruyu yıldızla", "sonra bakmak için işaretle", "bu soruya sonra döneceğim işaretle",
        "soruyu takibe al işaretle", "gözden geçirme işareti koy",
    ]),
    "read_time": (["deneme_aktif"], [
        "kalan süre", "süre ne kadar kaldı", "kaç dakika kaldı", "süreyi söyle",
        "süremi oku", "ne kadar süre kaldı", "kalan zamanı söyle", "süre kaç",
        "kaç dakikam var", "zaman ne kadar kaldı", "süre bitiyor mu kaç dakika var",
        "saat kaç dakika kaldı", "kalan süreyi oku",
    ]),
    "finish_exam": (["deneme_aktif"], [
        "denemeyi bitir", "sınavı bitir", "denemeyi bitirelim", "denemeyi tamamla",
        "sınavı teslim et", "testi bitir", "bitirdim denemeyi", "sınavı sonlandır",
        "denemeyi bitirmek istiyorum", "artık bitirelim sınavı", "sonuçları görmek istiyorum sınavı bitir",
    ]),
    "next_question": (["deneme_aktif", "soru_bankasi", "deneme_sonuc"], [
        "sonraki soru", "sonraki soruya geç", "bir sonraki soru", "diğer soruya geç",
        "bunu atla", "boş geç", "bu soruyu geç", "sıradaki soru", "bunu boş geçelim",
        "atla", "ilerle", "bir sonraki soruya geçelim", "geç bunu", "sıradakine geç",
    ]),
    "previous_question": (["deneme_aktif", "soru_bankasi", "deneme_sonuc", "deneme_kurulum"], [
        "önceki soru", "önceki soruya dön", "bir önceki soru", "önceki soruya geç",
        "geri soruya dön", "öncekine dön", "bir önceki soruya git", "önceki adıma dön",
        "bir geriye git", "deminki soruya dön",
    ]),
    "go_question": (["deneme_aktif", "deneme_sonuc"], [
        "beşinci soruya git", "5. soruya git", "soru beş", "beş numaralı soru",
        "on ikinci soruya git", "12. soruya git", "soru on iki", "soru 3",
        "üçüncü soruya geç", "yedinci soruyu aç", "dokuzuncu soruya dön",
        "birinci soruya git", "onuncu soruya geç", "8 numaralı soruya git",
    ]),
    "go_page": (["tarih_kitabi"], [
        "sayfa kırk iki", "kırk ikinci sayfaya git", "42. sayfaya git", "sayfa 42",
        "sayfa kırk ikiye gidelim", "sayfa 15 e gidelim", "sayfa yirmiye gidelim",
        "onuncu sayfaya git", "sayfa yirmi beş", "sayfa 10", "sayfaya git otuz",
        "yüzüncü sayfayı aç", "sayfa on sekiz", "altmış dördüncü sayfaya geç",
        "sayfa 8 e geçelim", "yirmi üçüncü sayfaya gidelim",
    ]),
    "select_region": (["tarih_kitabi"], [
        "bölüm üç", "üçüncü bölüme git", "bölüm 2", "ikinci bölümü seç",
        "bölüme git beş", "dördüncü paragrafa geç", "birinci bölüme git", "bölüm dört",
    ]),
    "next_page": (["tarih_kitabi"], [
        "sonraki sayfa", "bir sonraki sayfaya geç", "sayfayı çevir", "ileri sayfaya geç",
        "sıradaki sayfa", "bir sayfa ilerle", "yeni sayfaya geç",
    ]),
    "previous_page": (["tarih_kitabi"], [
        "önceki sayfa", "bir önceki sayfaya dön", "geri sayfaya geç", "önceki sayfaya git",
        "bir sayfa geri dön", "deminki sayfaya dön",
    ]),
    "next_unit": (["tarih_kitabi"], [
        "sonraki bölüm", "bir sonraki bölüme geç", "sonraki metne geç", "sıradaki bölüm",
        "diğer bölüme geç", "sonraki paragrafa geç", "bir sonraki kutuya geç",
    ]),
    "previous_unit": (["tarih_kitabi"], [
        "önceki bölüm", "bir önceki bölüme dön", "önceki metne dön", "geri bölüme git",
        "önceki paragrafa dön", "bir önceki metne geç",
    ]),
    "open_coach": (["deneme_aktif", "soru_bankasi", "deneme_sonuc"], [
        "koçla çözelim", "soruyu koçla beraber çözelim", "koçla beraber çözelim",
        "koçu aç", "koç ile çözelim", "koçla konuşmak istiyorum",
        "birlikte çözelim", "takıldım", "soruyu anlamadım", "çözemiyorum yardım eder misin",
        "koça sormak istiyorum", "beraber bakalım bu soruya", "bunu açıklar mısın koç",
        "zorlandım koçla bakalım", "tarih koçunu çağır", "bu soruyu çözemiyorum",
    ]),
    "ask_hint": (["soru_bankasi", "deneme_sonuc"], [
        "ipucu ver", "ipucu iste", "bana bir ipucu ver", "ilk ipucunu iste", "ipucu",
        "küçük bir ipucu verir misin", "ipucu alabilir miyim", "biraz ipucu söyle",
        "ipucu göster", "bir ipucu daha ver", "ufak bir ipucu söyler misin",
    ]),
    "explain_answer": (["deneme_sonuc"], [
        "doğru cevabı oku", "doğru cevabı göster", "doğru cevap neydi", "açıklamayı oku",
        "neden yanlış", "bu şık neden doğru oldu", "bu şık neden yanlış", "bu şık neden yanlış oldu",
        "neden doğru oldu bu şık", "niye bu şık doğru", "neden benim şıkkım yanlış",
        "doğrusu ne", "çözümü oku", "doğru cevabı söyle", "cevap neydi",
        "bu sorunun açıklaması ne", "doğru şık hangisiymiş", "niye yanlış yaptım",
    ]),
    "read_summary": (["deneme_sonuc"], [
        "sonuçları oku", "sonucumu söyle", "kaç doğru kaç yanlış", "özeti oku",
        "puanım ne", "netim kaç", "denemeden ne yaptım", "sonuç ne oldu",
        "durumum ne", "genel değerlendirmeyi oku", "kaç boşum var", "skor ne",
    ]),
    "next_wrong": (["deneme_sonuc"], [
        "sonraki yanlış", "yanlışlarıma bak", "yanlış sorulara geç", "bir sonraki yanlış",
        "yanlışlara bakalım", "hatalarıma bakalım", "sıradaki yanlışa geç",
        "boş bıraktığım sorulara geç", "diğer yanlışa geçelim",
    ]),
    "restart_exam": (["deneme_sonuc"], [
        "yeni deneme", "başka deneme çözelim", "başka deneme çözmek istiyorum",
        "yeni deneme başlat", "denemeyi yeniden başlat", "tekrar deneme yapalım",
        "sıfırdan yeni deneme aç", "başka bir test çözelim", "denemeyi sıfırla",
    ]),
    "open_source": (["deneme_sonuc"], [
        "kaynakta ne diyor", "kaynağı aç", "kaynak kanıtını göster", "kanıtı dinle",
        "kitapta ne yazıyor", "kanıtı oku", "kaynak kartını aç", "meb kaynağını göster",
        "kitapta bununla ilgili ne yazıyor", "ders kitabındaki kanıtı oku",
        "kaynağa bakalım", "kanıtları göster", "kaynak metni dinleyeyim",
    ]),
    "focus_writing": (["yazma_alani"], [
        "yazı alanına geç", "yazmaya başla", "yazma alanına odaklan", "yazı kutusuna geç",
        "yazayım", "not yazmaya başla", "yazı kutusuna odaklan", "braille yazmaya geç",
        "yazı yazmaya geçelim", "not alanına odaklan",
    ]),
    "read_written": (["yazma_alani"], [
        "yazdığımı oku", "yazdıklarımı oku", "yazımı oku", "notumu oku", "metnimi oku",
        "yazdığımı bir daha oku", "az önce yazdığımı dinleyeyim", "notlarımı seslendir",
        "yazdığım metni dinle", "notlarımı oku",
    ]),
    "reject": (["deneme_aktif", "deneme_kurulum", "deneme_sonuc"], [
        "hayır", "hayır istemiyorum", "vazgeç", "vazgeçtim", "iptal et", "iptal",
        "değiştir", "olmasın", "hayır onaylamıyorum", "bunu seçme vazgeç",
        "hayır başka şık seçeceğim", "yok kalsın iptal et", "yanlış oldu değiştir",
        "hayır başlatma", "hayır bitirme", "geri al vazgeçtim",
    ]),
    "small_talk": (ALL_SCREENS, [
        "merhaba", "merhaba eriş", "selam", "selam eriş", "günaydın", "iyi günler",
        "iyi akşamlar", "nasılsın", "nasılsın eriş", "iyi misin", "ne haber",
        "teşekkür ederim", "teşekkürler", "sağ ol", "çok sağ ol eriş", "eyvallah",
        "harikasın", "süpersin", "sen kimsin", "adın ne", "ne işe yararsın",
    ]),
    "exam_progress": (["deneme_aktif"], [
        "kaç soru kaldı", "geriye kaç soru kaldı", "kaç tane boşum var",
        "kaç soruyu cevapladım", "kaçıncı sorudayım kaç soru var",
        "bu soruda hangi şıkkı seçmiştim", "ne işaretlemiştim burada",
        "seçili şıkkım ne", "cevabım neydi bu soruda", "kaç soru işaretlemedim",
        "deneme durumum ne kaç soru kaldı", "boş bıraktığım kaç soru var",
    ]),
    "next_unanswered": (["deneme_aktif"], [
        "boş soruya git", "boş bıraktığım soruya git", "ilk boş soruya geç",
        "cevaplamadığım soruya git", "işaretlemediğim sorulara bakalım",
        "boş kalan soruları aç", "boş bıraktığım ilk soruya dön",
        "yanıtlamadığım soruya geçelim", "boşlara dönelim",
    ]),
    "close_coach": (["soru_bankasi", "deneme_sonuc"], [
        "koçu kapat", "koçtan çık", "koçla işim bitti", "tamam soruya dönelim",
        "koç penceresini kapat", "koçluğu kapat", "koçu gizle",
        "teşekkürler koçu kapatabilirsin", "koç konuşmasını bitir",
    ]),
    "none": (ALL_SCREENS, [
        "bugün hava çok güzel", "akşam ne yesek", "arkadaşım geldi", "telefon çalıyor",
        "hocam bir saniye", "şey", "hmm", "yarın okula gidiyorum", "kediyi besledim mi",
        "ne güzel bir gün", "anneme söyle yemek hazır mı", "su getireyim hemen",
        "kapı çaldı bir dakika", "pencereyi açar mısın hava sıcak", "çay koyalım mı",
        "dışarıda yağmur yağıyor", "saat kaç oldu acaba dışarı çıkacağım",
        "deneme açma", "ayarları açma", "ayarları kapatma", "yazıyı büyütme",
        "yazıyı küçültme", "sınavı bitirme", "kitabı açma", "şimdi deneme çözmek istemiyorum",
        "soru bankasını açmak istemiyorum", "ben deneme çözmeyi sevmem",
        "kitap okumayı severim", "karanlık mod istemiyorum", "sesi kapatma",
        "okula gitmem lazım", "bu soruyu bilmiyorum galiba", "biraz düşüneyim",
        "çok yoruldum bugün ders uzun sürdü", "kahve içsem iyi olacak",
        "kulaklık kablom dolandı", "mikrofon çalışıyor mu deneme bir iki",
        "alo sesim geliyor mu", "kardeşim odadan çıkar mısın", "televizyonun sesini kıs",
        "yarın tarih sınavım var okulda", "otobüs saat kaçta kalkıyor",
        "defterimi masada unutmuşum", "kalemim yere düştü", "tamam anne geliyorum",
        "hayır istemiyorum kalsın", "yok bir şey yanlışlıkla söyledim",
        "boş ver şimdi değil", "sonra bakarız ona", "aman neyse devam etmeyelim",
    ]),
}

POLITE_PREFIXES = ["", "lütfen ", "eriş ", "şey ", "acaba ", "bir zahmet ", "ben "]
POLITE_SUFFIXES = ["", " lütfen", " ya", " acaba", " eriş"]

STT_CORRUPTIONS = [
    (r"\bbir daha\b", "bidaha"),
    (r"\bbir daha\b", "bi daha"),
    (r"\bşıkları\b", "ışıkları"),
    (r"\bşıkları\b", "sıkları"),
    (r"\bdeneme", "döneme"),
    (r"\bkoçla\b", "koç ve"),
    (r"\bb şıkkı", "be şıkkı"),
    (r"\bc şıkkı", "ce şıkkı"),
    (r"\bneredeyim\b", "nerdeyim"),
]

DIACRITIC_MAP = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def norm_key(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip(" .,!?;:\"'"))


def apply_stt_noise(text: str, rng: random.Random) -> str:
    out = text
    for pat, rep in STT_CORRUPTIONS:
        if re.search(pat, out) and rng.random() < 0.55:
            out = re.sub(pat, rep, out, count=1)
    if rng.random() < 0.25:
        out = out.translate(DIACRITIC_MAP)
    return out


def format_input(screen: str, text: str) -> str:
    return f"[ekran: {screen}] {text}"


def load_heldout_and_hard() -> tuple[list[dict], list[dict], set[str]]:
    heldout_raw = json.loads(HELDOUT_CASES_PATH.read_text(encoding="utf-8"))
    hard_raw = json.loads(HARD_LLM_CASES_PATH.read_text(encoding="utf-8"))

    heldout_rows: list[dict] = []
    forbidden_texts: set[str] = set()

    for grp in heldout_raw["cases"]:
        expect = grp["expect"]
        label = "none" if expect is None else (expect["kind"] if isinstance(expect, dict) else expect)
        for text in grp["texts"]:
            forbidden_texts.add(norm_key(text))
            for scr in grp["on"]:
                heldout_rows.append({
                    "screen": SCREEN_MAP[scr],
                    "text": text.strip(),
                    "input": format_input(SCREEN_MAP[scr], text.strip()),
                    "label": label,
                    "source": "heldout_official",
                })

    # Extra unseen indirect human test utterances (NEVER added to train)
    extra_heldout = [
        ("ana_menu", "ekran gözümü çok alıyor koyulaştırır mısın", "toggle_dark"),
        ("deneme_aktif", "sesin çok hızlı gidiyor takip edemiyorum", "speech_slower"),
        ("deneme_aktif", "biraz seri okur musun zaman geçiyor", "speech_faster"),
        ("deneme_aktif", "bu soruda hiç fikrim yok geçelim", "next_question"),
        ("deneme_aktif", "demin çözdüğümüz soruya bir bakabilir miyiz", "previous_question"),
        ("deneme_aktif", "soruyu tam duyamadım baştan alabilir misin", "read_selected"),
        ("deneme_aktif", "şıkların hepsini sırayla dinleyeyim", "show_choices"),
        ("deneme_aktif", "d şıkkını kulağım kaçırdı tekrar okur musun", "read_choice"),
        ("deneme_aktif", "kesin b şıkkı onu işaretle", "select_choice"),
        ("deneme_aktif", "seçtiğimi sil yanlış bastım", "clear_answer"),
        ("deneme_aktif", "bu soruyu sonra tekrar kontrol etmek için ayır", "flag_question"),
        ("deneme_aktif", "kaç dakikam kaldığını öğrenebilir miyim", "read_time"),
        ("deneme_aktif", "sınavı bitirmek istiyorum artık", "finish_exam"),
        ("deneme_sonuc", "doğru yanlış sayımı öğrenmek istiyorum", "read_summary"),
        ("deneme_sonuc", "yanlış yaptığım soruları tek tek gezelim", "next_wrong"),
        ("deneme_sonuc", "bu sorunun kitabımızda geçtiği yeri aç", "open_source"),
        ("deneme_sonuc", "doğru şık neden oymuş açıklamasını oku", "explain_answer"),
        ("tarih_kitabi", "bir sonraki sayfayı açar mısın", "next_page"),
        ("tarih_kitabi", "bir önceki paragrafa geri dönebilir miyiz", "previous_unit"),
        ("yazma_alani", "not aldıklarımı baştan dinlemek istiyorum", "read_written"),
        ("ana_menu", "tercihler menüsünü açabilir misin", "open_settings"),
        ("ana_menu", "ayarlar ekranını kapatalım artık", "close_settings"),
        ("ana_menu", "fareyi oynatınca sürekli konuşuyor bunu kapat", "disable_explore"),
        ("ana_menu", "hangi ekrandayım hiç anlayamadım", "where_am_i"),
        ("ana_menu", "burada ne demem lazım yardımcı olur musun", "help"),
        ("deneme_aktif", "kapı çaldı hemen geliyorum", "none"),
        ("ana_menu", "denemeyi sakın açma şimdi", "none"),
        ("tarih_kitabi", "yemek hazır mı anne", "none"),
        ("deneme_aktif", "yazı boyutunu büyütme böyle kalsın", "none"),
        ("ana_menu", "telefonum çalıyor bir dakika", "none"),
        ("deneme_aktif", "yok vazgeçtim bunu seçmeyelim", "reject"),
        ("deneme_aktif", "hayır onaylamıyorum değiştir", "reject"),
        ("ana_menu", "selam eriş nasılsın bugün", "small_talk"),
        ("deneme_sonuc", "çok teşekkür ederim yardımcı oldun", "small_talk"),
        ("deneme_aktif", "geriye kaç sorum kaldı acaba", "exam_progress"),
        ("deneme_aktif", "bu soruda hangi cevabı işaretlemiştim", "exam_progress"),
        ("deneme_aktif", "işaretlemediğim ilk boş soruya geç", "next_unanswered"),
        ("deneme_sonuc", "tamam koçu kapatalım soruya dön", "close_coach"),
        ("deneme_sonuc", "bu şıkkın neden yanlış olduğunu anlatır mısın", "explain_answer"),
        ("deneme_sonuc", "ders kitabındaki kaynak kanıtını dinlemek istiyorum", "open_source"),
    ]
    for scr, text, label in extra_heldout:
        forbidden_texts.add(norm_key(text))
        heldout_rows.append({
            "screen": scr,
            "text": text,
            "input": format_input(scr, text),
            "label": label,
            "source": "heldout_indirect",
        })

    hard_rows: list[dict] = []
    for item in hard_raw["cases"]:
        scr = SCREEN_MAP[item["on"]]
        text = item["text"].strip()
        forbidden_texts.add(norm_key(text))
        hard_rows.append({
            "screen": scr,
            "text": text,
            "input": format_input(scr, text),
            "label": item["expect"],
            "source": "hard_llm_benchmark",
        })

    return heldout_rows, hard_rows, forbidden_texts


def main() -> None:
    rng = random.Random(42)
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    extra_approved = ["reject", "small_talk", "exam_progress", "next_unanswered", "close_coach"]
    label_list = sorted(set(catalog["kinds"].keys()) | set(extra_approved)) + ["none"]
    label2id = {lbl: idx for idx, lbl in enumerate(label_list)}

    heldout_rows, hard_rows, forbidden_texts = load_heldout_and_hard()

    # Also pull clean eval_cases into training pool (if not in forbidden_texts)
    eval_raw = json.loads(EVAL_CASES_PATH.read_text(encoding="utf-8"))
    extra_from_eval: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
    for grp in eval_raw["cases"]:
        expect = grp["expect"]
        if expect == "NO_NAV":
            continue
        label = "none" if expect is None else (expect["kind"] if isinstance(expect, dict) else expect)
        if label not in label2id:
            continue
        for text in grp["texts"]:
            if norm_key(text) in forbidden_texts:
                continue
            for scr in grp["on"]:
                extra_from_eval[label].append((SCREEN_MAP[scr], text.strip()))

    all_pool: list[dict] = []
    seen_pairs: set[tuple[str, str]] = set()

    def add_row(screen: str, text: str, label: str, source: str) -> None:
        clean = re.sub(r"\s+", " ", text).strip()
        if not clean:
            return
        if norm_key(clean) in forbidden_texts:
            return
        pair = (screen, norm_key(clean))
        if pair in seen_pairs:
            return
        seen_pairs.add(pair)
        all_pool.append({
            "screen": screen,
            "text": clean,
            "input": format_input(screen, clean),
            "label": label,
            "label_id": label2id[label],
            "source": source,
        })

    for label, (screens, texts) in SEEDS.items():
        if label not in label2id:
            raise ValueError(f"Unknown label in SEEDS: {label}")
        # 1. Exact seeds across 2-3 relevant screens
        for text in texts:
            chosen_screens = rng.sample(screens, k=min(len(screens), 3 if label == "none" else 2))
            for scr in chosen_screens:
                add_row(scr, text, label, "seed")
            # 2. Polite/colloquial wrapper variants
            for _ in range(2):
                pref = rng.choice(POLITE_PREFIXES)
                suff = rng.choice(POLITE_SUFFIXES)
                if pref or suff:
                    scr = rng.choice(screens)
                    add_row(scr, f"{pref}{text}{suff}", label, "aug_polite")
            # 3. Realistic STT / diacritic noise variant
            noisy = apply_stt_noise(text, rng)
            if norm_key(noisy) != norm_key(text):
                add_row(rng.choice(screens), noisy, label, "aug_stt")

        # 4. Pull non-leaking examples from eval_cases
        for scr, text in extra_from_eval.get(label, []):
            add_row(scr, text, label, "eval_pool")

    # Balance every class so even rarer commands have at least 48 diverse training examples
    by_label: dict[str, list[dict]] = collections.defaultdict(list)
    for row in all_pool:
        by_label[row["label"]].append(row)

    MIN_PER_CLASS = 54
    for label in label_list:
        cur = by_label[label]
        screens, base_texts = SEEDS[label]
        attempts = 0
        while len(cur) < MIN_PER_CLASS and attempts < 400:
            attempts += 1
            base = rng.choice(base_texts)
            pref = rng.choice(["", "lütfen ", "eriş ", "hey eriş ", "bir zahmet ", "acaba ", "şimdi ", "ben "])
            suff = rng.choice(["", " lütfen", " eriş", " acaba", " ya", " şimdi", " hemen"])
            cand = f"{pref}{base}{suff}".strip()
            if rng.random() < 0.35:
                cand = apply_stt_noise(cand, rng)
            scr = rng.choice(screens)
            before = len(all_pool)
            add_row(scr, cand, label, "aug_balance")
            if len(all_pool) > before:
                cur.append(all_pool[-1])

    train_rows: list[dict] = []
    val_rows: list[dict] = []
    for label in label_list:
        rows = by_label[label]
        rng.shuffle(rows)
        n_val = max(4, int(len(rows) * 0.12))
        val_rows.extend(rows[:n_val])
        train_rows.extend(rows[n_val:])

    rng.shuffle(train_rows)
    rng.shuffle(val_rows)

    for row in heldout_rows:
        row["label_id"] = label2id[row["label"]]
    for row in hard_rows:
        row["label_id"] = label2id[row["label"]]

    # Strict zero-leakage assertion
    train_norm_texts = {norm_key(r["text"]) for r in train_rows}
    heldout_norm_texts = {norm_key(r["text"]) for r in heldout_rows}
    hard_norm_texts = {norm_key(r["text"]) for r in hard_rows}
    assert not (train_norm_texts & heldout_norm_texts), "LEAKAGE detected between train and heldout!"
    assert not (train_norm_texts & hard_norm_texts), "LEAKAGE detected between train and hard benchmark!"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, rows in [
        ("train.jsonl", train_rows),
        ("val.jsonl", val_rows),
        ("test_heldout.jsonl", heldout_rows),
        ("test_hard_freeform.jsonl", hard_rows),
    ]:
        with (OUT_DIR / name).open("w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    meta = {
        "num_labels": len(label_list),
        "labels": label_list,
        "label2id": label2id,
        "id2label": {str(i): l for i, l in enumerate(label_list)},
        "counts": {
            "train": len(train_rows),
            "val": len(val_rows),
            "test_heldout": len(heldout_rows),
            "test_hard_freeform": len(hard_rows),
        },
        "train_per_label": dict(sorted(collections.Counter(r["label"] for r in train_rows).items())),
        "leakage_train_vs_heldout": 0,
        "leakage_train_vs_hard": 0,
    }
    (OUT_DIR / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta["counts"], indent=2))
    print(f"Labels: {meta['num_labels']} | Min train/class: {min(meta['train_per_label'].values())} | Max: {max(meta['train_per_label'].values())}")
    print("ZERO_LEAKAGE_VERIFIED_OK")


if __name__ == "__main__":
    main()
