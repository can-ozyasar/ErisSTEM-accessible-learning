/** Deterministic, safe Turkish command grammar + natural synonym layer. */
export type VoiceIntent =
  | {
    kind:
      | "open_history" | "open_bank" | "open_writing" | "open_exam" | "open_progress" | "start_study"
      | "open_coach" | "ask_hint" | "start_exam"
      | "enter_student" | "where_am_i" | "repeat_last"
      | "back" | "next_page" | "previous_page" | "next_question" | "previous_question"
      | "next_unit" | "previous_unit" | "read_selected" | "show_choices" | "stop_audio"
      | "focus_writing" | "read_written" | "help" | "confirm" | "clear_answer"
      | "flag_question" | "read_time" | "finish_exam"
      | "explain_answer" | "read_summary" | "next_wrong" | "restart_exam" | "open_source"
      | "text_larger" | "text_smaller" | "toggle_dark" | "toggle_contrast"
      | "speech_faster" | "speech_slower" | "speech_normal"
      | "enable_explore" | "disable_explore"
      | "enable_assistant" | "disable_assistant"
      | "enable_wake" | "disable_wake" | "read_screen"
      | "open_settings" | "close_settings";
  }
  | { kind: "small_talk"; topic: "greeting" | "how_are_you" | "thanks" | "identity" }
  | { kind: "select_pack"; query: string; number?: number }
  | { kind: "go_page" | "go_question" | "select_region"; number: number }
  | { kind: "read_choice" | "select_choice"; label: "A" | "B" | "C" | "D" | "E" };

export type VoiceKind = VoiceIntent["kind"];

const ones: Record<string, number> = { bir: 1, iki: 2, üç: 3, dort: 4, dört: 4, beş: 5, bes: 5, altı: 6, alti: 6, yedi: 7, sekiz: 8, dokuz: 9 };
const tens: Record<string, number> = { on: 10, yirmi: 20, otuz: 30, kırk: 40, kirk: 40, elli: 50, altmış: 60, altmis: 60, yetmiş: 70, yetmis: 70, seksen: 80, doksan: 90 };
const ordinals: Record<string, number> = {
  birinci: 1, ilk: 1, ikinci: 2, üçüncü: 3, ucuncu: 3, dördüncü: 4, dorduncu: 4, beşinci: 5, besinci: 5,
  altıncı: 6, altinci: 6, yedinci: 7, sekizinci: 8, dokuzuncu: 9, onuncu: 10,
};

export function normalizeVoiceText(text: string): string {
  return text.toLocaleLowerCase("tr-TR").replace(/[’']/g, " ").replace(/[^a-zçğıöşü0-9\s]/g, " ").replace(/\s+/g, " ").trim();
}

export function parseTurkishNumber(text: string): number | null {
  let value = normalizeVoiceText(text);
  if (/^\d{1,3}$/.test(value)) return Number(value);
  // Strip common Turkish ordinal/case suffixes like "yedinciyi" -> "yedinci", "on ikiyi" -> "on iki"
  value = value.replace(/(inci|ıncı|uncu|üncü)(?:y[ıiuü]|n[ıiuü])?$/, "$1");
  if (ordinals[value]) return ordinals[value];
  // Split glued Turkish compound numbers like "onbeş", "yirmibeş", "otuzbeş"
  value = value.replace(/^(on|yirmi|otuz|kırk|kirk|elli|altmış|altmis|yetmiş|yetmis|seksen|doksan)(bir|iki|üç|uc|dört|dort|beş|bes|altı|alti|yedi|sekiz|dokuz|birinci|ikinci|üçüncü|ucuncu|dördüncü|dorduncu|beşinci|besinci|altıncı|altinci|yedinci|sekizinci|dokuzuncu)$/, "$1 $2");
  const words = value.split(" ").map(w => w.replace(/(inci|ıncı|uncu|üncü)(?:y[ıiuü])?$/, "$1"));
  if (!words.length || words.length > 4) return null;
  let total = 0;
  let index = 0;
  if (words[index] === "yüz") { total += 100; index++; }
  else if (ones[words[index]] && words[index + 1] === "yüz") { total += ones[words[index]] * 100; index += 2; }
  if (tens[words[index]]) { total += tens[words[index]]; index++; }
  if (ones[words[index]]) { total += ones[words[index]]; index++; }
  else if (ordinals[words[index]]) { total += ordinals[words[index]]; index++; }
  return index === words.length && total > 0 ? total : null;
}

const SPOKEN_CHOICE_MAP: Record<string, "A" | "B" | "C" | "D" | "E"> = {
  a: "A", aa: "A",
  b: "B", be: "B",
  c: "C", ce: "C", ç: "C", çe: "C",
  d: "D", de: "D",
  e: "E", ee: "E",
};

export function extractTurkishChoiceLetter(text: string): "A" | "B" | "C" | "D" | "E" | null {
  const norm = normalizeVoiceText(text);
  if (!norm) return null;
  if (SPOKEN_CHOICE_MAP[norm]) return SPOKEN_CHOICE_MAP[norm];
  const m = norm.match(/\b(aa|a|be|b|ce|çe|ç|c|de|d|ee|e)\s+(?:şıkkı|seçeneği|şık|seçenek|olsun|seç|işaretle|diyorum|oku|dinle|ne|yı|yi|yu|yü)\b/)
    ?? norm.match(/\b(?:şık|seçenek|cevabım|yanıtım|seçimim)\s+(aa|a|be|b|ce|çe|ç|c|de|d|ee|e)\b/);
  if (m) return SPOKEN_CHOICE_MAP[m[1]] ?? null;
  return null;
}

/**
 * Extracts a Turkish number from anywhere inside a natural spoken phrase
 * (e.g. "otuz dakika falan" -> 30, "on beş dakka olsun" -> 15, "yarım saat" -> 30, "12. olsun" -> 12).
 */
export function extractTurkishNumber(text: string): number | null {
  const norm = normalizeVoiceText(text);
  if (!norm) return null;
  const direct = parseTurkishNumber(norm);
  if (direct !== null) return direct;
  const yearDigit = norm.match(/\b(20\d{2})\b/);
  if (yearDigit) return Number(yearDigit[1]);
  // Whisper/Turkish locale often splits 4-digit years as "2.022" -> "2 022" or "20 22"
  const splitYear = norm.match(/\b(?:2\s+0([12]\d)|20\s+([12]\d))\b/);
  if (splitYear) return 2000 + Number(splitYear[1] ?? splitYear[2]);
  const spokenYear = norm.match(/\b(?:iki\s*bin|2\s*bin)\s+([a-zçğıöşü0-9]+(?:\s+[a-zçğıöşü0-9]+)?)\b/);
  if (spokenYear) {
    const tail = parseTurkishNumber(spokenYear[1]);
    if (tail !== null && tail >= 10 && tail <= 30) return 2000 + tail;
  }
  const digitMatch = norm.match(/\b(\d{1,3})\b/);
  if (digitMatch) return Number(digitMatch[1]);
  const gluedDigit = norm.match(/\b(\d{1,3})(?:dakika|dakka|dk)\b/);
  if (gluedDigit) return Number(gluedDigit[1]);
  if (/çeyrek\s+saat/.test(norm)) return 15;
  if (/yarım\s+saat/.test(norm)) return 30;
  if (/bir\s+buçuk\s+saat/.test(norm)) return 90;
  if (/\bbir\s+saat\b/.test(norm)) return 60;
  const words = norm.split(" ");
  for (let len = Math.min(3, words.length); len >= 1; len--) {
    for (let i = 0; i <= words.length - len; i++) {
      const slice = words.slice(i, i + len).join(" ");
      const parsed = parseTurkishNumber(slice);
      if (parsed !== null) return parsed;
    }
  }
  return null;
}

/**
 * Extracts exam duration in minutes from phrases like "30 dakika", "otuz dakika",
 * "bir 30 dakika", "30dk", or "yarım saat", prioritizing the number directly before "dakika/dk".
 */
export function extractDurationMinutes(text: string): number | null {
  const norm = normalizeVoiceText(text);
  if (!norm) return null;
  if (/çeyrek\s+saat/.test(norm)) return 15;
  if (/yarım\s+saat/.test(norm)) return 30;
  if (/bir\s+buçuk\s+saat/.test(norm)) return 90;
  if (/\bbir\s+saat\b/.test(norm)) return 60;

  // Prefer digits immediately preceding dakika/dakka/dk (so "bir 30 dakika" -> 30, not 1)
  const digitBeforeUnit = norm.match(/(\d{1,3})\s*(?:dakika|dakka|dk)\b/);
  if (digitBeforeUnit) return Number(digitBeforeUnit[1]);

  // Prefer Turkish number words immediately preceding dakika/dakka/dk (so "bi otuz dakika" -> 30, not 1)
  const wordsBeforeUnit = norm.match(/([a-zçğıöşü]+(?:\s+[a-zçğıöşü]+){0,2})\s+(?:dakika|dakka|dk)\b/);
  if (wordsBeforeUnit) {
    const tokens = wordsBeforeUnit[1].split(" ");
    for (let len = Math.min(3, tokens.length); len >= 1; len--) {
      const tail = tokens.slice(tokens.length - len).join(" ");
      const parsed = parseTurkishNumber(tail);
      if (parsed !== null) return parsed;
    }
  }

  return extractTurkishNumber(norm);
}

/** Strict parser preserved for deterministic benchmark testing. */
export function parseVoiceCommand(transcript: string): VoiceIntent | null {
  const text = normalizeVoiceText(transcript);
  if (!text || text.length > 90) return null;
  if (/^(yardım|komutlar|ne diyebilirim)$/.test(text)) return { kind: "help" };
  if (/^(onayla|yanıtı onayla|işlemi onayla)$/.test(text)) return { kind: "confirm" };
  if (/^(yanıtı temizle|cevabı temizle|işaretlemeyi temizle)$/.test(text)) return { kind: "clear_answer" };
  if (/^(soruyu işaretle|gözden geçirmek için işaretle)$/.test(text)) return { kind: "flag_question" };
  if (/^(kalan süre|süreyi oku|süre ne kadar)$/.test(text)) return { kind: "read_time" };
  if (/^(denemeyi bitir|sınavı bitir)$/.test(text)) return { kind: "finish_exam" };
  if (/^(dur|sesi durdur|okumayı durdur|seslendirmeyi durdur)$/.test(text)) return { kind: "stop_audio" };
  if (/^(ana sayfa|ana sayfaya dön|kütüphane|kütüphaneye dön|geri dön)$/.test(text)) return { kind: "back" };
  if (/^(tarih(?: dersi)? çalış(?:mak istiyorum|alım)|(?:ders|konu)? ?çalışmak istiyorum|çalışalım)$/.test(text)) return { kind: "start_study" };
  if (/^(tarih kitabı|tarih kitabını aç|kitabı aç|konu anlatımını aç)$/.test(text)) return { kind: "open_history" };
  if (/^(gelişim|gelişimim|gelişimimi aç|raporumu aç|ilerlememi aç|ilerlememi göster|hata defteri)$/.test(text)) return { kind: "open_progress" };
  if (/^(soru bankası|soru bankasını aç|sorulara geç|soru çöz)$/.test(text)) return { kind: "open_bank" };
  if (/^(deneme|deneme alanı|deneme alanına geç|denemeyi aç|denemeye geç|ayt denemesi)$/.test(text)) return { kind: "open_exam" };
  if (/^(braille ile yaz|yazma alanı|yazma alanını aç)$/.test(text)) return { kind: "open_writing" };
  if (/^(koç|koçu aç|koçla konuş|koçluk aç|birlikte çözelim|takıldım)$/.test(text)) return { kind: "open_coach" };
  if (/^(ipucu iste|ilk ipucu|ipucu ver|ilk ipucunu iste)$/.test(text)) return { kind: "ask_hint" };
  if (/^(yazı alanına geç|yazıya odaklan|yazmaya başla)$/.test(text)) return { kind: "focus_writing" };
  if (/^(yazdığımı oku|yazımı oku|metnimi oku)$/.test(text)) return { kind: "read_written" };
  if (/^(şıkları aç|şıkları göster|seçenekleri aç|seçenekleri göster)$/.test(text)) return { kind: "show_choices" };
  const choice = text.match(/^şık ([a-e])(?: yı| yi| yu| yü)?(?: oku| seslendir)?$/);
  if (choice) return { kind: "read_choice", label: choice[1].toUpperCase() as "A" | "B" | "C" | "D" | "E" };
  const selectChoice = text.match(/^(?:şık|seçenek) ([a-e])(?: yı| yi| yu| yü)? seç$/);
  if (selectChoice) return { kind: "select_choice", label: selectChoice[1].toUpperCase() as "A" | "B" | "C" | "D" | "E" };
  if (/^(sonraki sayfa|bir sonraki sayfa|sonraki sayfaya geç)$/.test(text)) return { kind: "next_page" };
  if (/^(önceki sayfa|bir önceki sayfa|önceki sayfaya geç)$/.test(text)) return { kind: "previous_page" };
  if (/^(sonraki soru|bir sonraki soru|sonraki soruya geç)$/.test(text)) return { kind: "next_question" };
  if (/^(önceki soru|bir önceki soru|önceki soruya geç)$/.test(text)) return { kind: "previous_question" };
  if (/^(sonraki bölüm|bir sonraki bölüm|sonraki metin)$/.test(text)) return { kind: "next_unit" };
  if (/^(önceki bölüm|bir önceki bölüm|önceki metin)$/.test(text)) return { kind: "previous_unit" };
  if (/^(oku|seçili bölümü oku|bölümü oku|soruyu oku|metni oku|seslendir)$/.test(text)) return { kind: "read_selected" };
  const page = text.match(/^(?:sayfa|sayfaya git|sayfayı aç) (.+)$/);
  if (page) { const number = parseTurkishNumber(page[1]); return number && number <= 300 ? { kind: "go_page", number } : null; }
  const question = text.match(/^(?:soru|soruya git|soruyu aç) (.+)$/);
  if (question) { const number = parseTurkishNumber(question[1]); return number && number <= 120 ? { kind: "go_question", number } : null; }
  const region = text.match(/^(?:bölüm|bölüme git) (.+)$/);
  if (region) { const number = parseTurkishNumber(region[1]); return number && number <= 100 ? { kind: "select_region", number } : null; }
  return null;
}

export function stripWakeWordsFromTranscript(transcript: string): { hadWake: boolean; remainder: string } {
  const norm = normalizeVoiceText(transcript);
  const match = norm.match(/(?:^|\s)((?:hey\s+|ey\s+|merhaba\s+|selam\s+)?(?:eriş\s*stem|eristem|eriş\s*sistem|erişten|erişim|eriş|hey asistan|merhaba asistan|sesli rehber))(?=\s|$)/i);
  if (!match || match.index === undefined) return { hadWake: false, remainder: norm };
  const start = match.index + match[0].length;
  const remainder = norm.slice(start).trim();
  return { hadWake: true, remainder };
}

/**
 * Natural Turkish intent matcher for real blind-first voice interaction.
 * Understands conversational phrasing while still blocking unsafe compound commands.
 */
export function parseNaturalVoiceCommand(transcript: string): VoiceIntent | null {
  const strict = parseVoiceCommand(transcript);
  if (strict) return strict;

  const { remainder } = stripWakeWordsFromTranscript(transcript);
  const text = remainder || normalizeVoiceText(transcript);
  if (!text || text.length > 140) return null;

  // Vosk acoustic quirk: "koçla çözelim" sometimes splits into "koç ve çözelim" or "koç la çözelim".
  if (/^koç(?:la| la| ile| ve)?\s*çöz(?:elim)?$/i.test(text)) {
    return { kind: "open_coach" };
  }

  // Companion small talk
  if (/^(?:merhaba|selam|günaydın|iyi günler|iyi akşamlar)(?: eriş| asistan)?$/.test(text)) {
    return { kind: "small_talk", topic: "greeting" };
  }
  if (/nasılsın|iyi misin|ne haber|naber/.test(text)) {
    return { kind: "small_talk", topic: "how_are_you" };
  }
  if (/teşekkür|sağ ol|sağol|eyvallah|harikasın|süpersin/.test(text)) {
    return { kind: "small_talk", topic: "thanks" };
  }
  if (/^(?:kimsin|adın ne|sen kimsin|sen nesin|ne işe yararsın)$/.test(text)) {
    return { kind: "small_talk", topic: "identity" };
  }
  if (/^(?:bana yardım et|yardım et|ne yapayım|ne yapabilirim|yardım eder misin)$/.test(text)) {
    return { kind: "help" };
  }

  // Reject unsafe multi-action or single-word ambiguous commands explicitly.
  if (
    text === "sonraki" ||
    text === "sil" ||
    text === "bitir" ||
    text === "soruları aç" ||
    text === "cevabı gönder" ||
    text === "hepsini sil" ||
    text === "onaylar mısın" ||
    text.includes(" ve ")
  ) {
    return null;
  }

  // Accessibility & speech speed voice controls
  if (/yazı(?:yı|lar[ıi])? büyüt|daha büyük yaz|büyük yazı/.test(text)) return { kind: "text_larger" };
  if (/yazı(?:yı|lar[ıi])? küçült|standart yazı|küçük yazı/.test(text)) return { kind: "text_smaller" };
  if (/karanlık mod|gece modu|koyu tema|ekranı karart/.test(text)) return { kind: "toggle_dark" };
  if (/yüksek kontrast|kontrastı aç|kontrast/.test(text)) return { kind: "toggle_contrast" };
  if (/daha hızlı|hızlandır|hızlı oku|çok yavaş|hızlı konuş/.test(text)) return { kind: "speech_faster" };
  if (/daha yavaş|yavaşlat|yavaş oku|çok hızlı|yavaş konuş/.test(text)) return { kind: "speech_slower" };
  if (/normal hız|hızı sıfırla|standart hız/.test(text)) return { kind: "speech_normal" };
  if (/(?:ekran okuyucu|fare okuma)(?:yu|sını)? kapat/.test(text)) return { kind: "disable_explore" };
  if (/(?:ekran okuyucu|fare okuma)(?:yu|sını)? aç/.test(text)) return { kind: "enable_explore" };

  // Voice cane orientation & entry
  if (/neredeyim|hangi (?:sayfadayım|ekrandayım|alanda?yım)|kaçıncı sorudayım|durum ne|seçili şık ne|cevabım ne|ne işaretledim|hangi şıkkı seçtim/.test(text)) return { kind: "where_am_i" };
  if (/tekrar söyle|bir daha söyle|tekrar et|ne dedin|anlamadım tekrar/.test(text)) return { kind: "repeat_last" };
  if (/neler var|bana yol göster|ne yapabilirim|yardım/.test(text)) return { kind: "help" };
  if (/sesli (?:ilerleme )?asistan(?:ı|i)? (?:kapat|duraklat)|asistanı kapat|rehberi kapat/.test(text)) return { kind: "disable_assistant" };
  if (/sesli (?:ilerleme )?asistan(?:ı|i)? (?:aç|başlat)|asistanı aç|rehberi aç/.test(text)) return { kind: "enable_assistant" };
  if (/uyandırma(?:yı)? (?:kapat|durdur)|sürekli dinleme(?:yi)? kapat|eriş dinleme(?:yi)? kapat/.test(text)) return { kind: "disable_wake" };
  if (/uyandırma(?:yı)? (?:aç|başlat)|sürekli dinleme(?:yi)? aç|eriş dinleme(?:yi)? aç/.test(text)) return { kind: "enable_wake" };
  if (/ekran[ıi] oku|ekranda ne var|sayfay[ıi] oku|her şeyi oku/.test(text)) return { kind: "read_screen" };
  if (/^(?:öğrenci|öğrenci alanı|öğrenci olarak devam et|öğrenci alanını aç|devam et|giriş yap)$/.test(text)) return { kind: "enter_student" };

  // Global navigation (flexible Turkish stem/keyword matching so minor STT suffix slips never fail)
  if (/ana\s*menü|menüye\s*(?:dön|git|geç|çık)|ana\s*(?:ekran|sayfa)|kütüphane(?:ye)?\s*(?:dön|git|geç)|başa\s*dön|^(?:çık|çıkış|geri\s*dön)$/.test(text)) return { kind: "back" };
  if (/(?:tarih\s+kitab|ders\s+kitab|konu\s+(?:anlatım|çalış|oku|tekrar))|\bkitab/.test(text) && /(?:aç|git|geç|bak|oku|istiyorum|lazım|çalış|tarih|ders|konu)/.test(text)) return { kind: "open_history" };
  if (/soru\s*banka|banka(?:ya|yı)\s*(?:git|aç|geç)|soru\s+(?:çözmek|çözelim|çözmem|bakalım|pratiği|çalış)|test\s+çöz/.test(text)) return { kind: "open_bank" };
  if (/(?:deneme|döneme|sınav\s+pratiği)/.test(text) && !/(?:bitir|sıfırla|yeni|başka|yeniden|başlat|başla)/.test(text) && /(?:aç|geç|git|çöz|yap|bak|isterim|istiyorum|lazım|gerek|pratiği|tarih)/.test(text)) return { kind: "open_exam" };
  if (/kendimi\s+(?:dene|test\s+et)|ayt\s+tarih\s+deneme/.test(text)) return { kind: "open_exam" };
  if (/provay[ıi] başlat|denemey?[ie]?\s*(?:başlat|başla)|sınav[ıi]?\s*(?:başlat|başla)|^(?:hadi\s+)?(?:başlat|başla|başlayalım|başlar|başta)$/.test(text)) return { kind: "start_exam" };
  if (/not (?:al|tut|yaz|defter)|yazma (?:alan|ekran|mod)|braille/.test(text)) return { kind: "open_writing" };
  if (/yeni deneme|başka deneme|denemeyi (?:sıfırla|yeniden başlat)|tekrar dene/.test(text)) return { kind: "restart_exam" };

  // Deneme/test catalog selection by voice: "8. deneme", "8. denemeyi çözelim", "çıkmış sorular", "2022 ayt", "tarama testi 3", "dört dörtlük"
  const packMatch = text.match(/^(?:(\d{1,2}|[a-zçğıöşü]+)\s*(?:inci|ıncı|uncu|üncü)?\s*)?(denemey?[ie]?|deneme kitab[ıi]?|çıkmış(?: sorular)?|tarama(?: testi)?|dört dörtlük)(?:\s*(\d{1,2}|[a-zçğıöşü]+))?(?:(?:y[ıi]|n[ıi]|n[iu])?\s*(?:aç|seç|geç|çöz|çözelim|çözmek istiyorum|olsun|istiyorum))?$/);
  if (packMatch && !/denemeyi (?:bitir|başlat|sıfırla)/.test(text)) {
    const rawNum = packMatch[1] ?? packMatch[3];
    const parsedNum = rawNum ? parseTurkishNumber(rawNum) : null;
    if (parsedNum || /çıkmış|tarama|dört dörtlük|deneme kitabı/.test(text)) {
      return { kind: "select_pack", query: text, ...(parsedNum ? { number: parsedNum } : {}) };
    }
  }
  const yearMatch = text.match(/^(20(?:1[89]|2[0-6]))(?:\s+ayt)?(?:\s+tarih)?(?:\s*(1|2|bir|iki))?(?:\s+(?:aç|seç))?$/);
  if (yearMatch) {
    return { kind: "select_pack", query: text, number: Number(yearMatch[1]) };
  }

  // Post-exam review, source evidence, & finish
  if (/kaynak(?:ta)? ne (?:diyor|yazıyor)|kitapta ne yazıyor|kanıt[ıi]? (?:aç|oku|göster)|kaynağ[ıi] (?:aç|oku|göster)|kaynak kart[ıi]/.test(text)) return { kind: "open_source" };
  if (/denemeyi bitir|sınavı bitir|sınavı tamamla|denemeyi tamamla|tamamladım|bitirelim/.test(text)) return { kind: "finish_exam" };
  if (/doğru (?:cevap|cevab[ıi]|yanıt|yanıt[ıi])|açıklama(?:yı)? oku|çözüm(?:ü)? oku|neden yanlış|doğrusu ne|cevap neydi/.test(text)) return { kind: "explain_answer" };
  if (/sonuçlar[ıi]? oku|özet(?:i oku)?|kaç doğru|durumum ne|ne yaptım/.test(text)) return { kind: "read_summary" };
  if (/yanlış(?:lara|larıma| soruya|a)? (?:bak|geç|git)|sonraki yanlış|boşlara bak/.test(text)) return { kind: "next_wrong" };

  // Reading & stopping (include common Whisper Turkish variants like "bidaha", "bi daha", "ışıkları")
  if (/^(?:sus|sessiz|sesi kes|sustur|okumayı kes|dur lütfen|yeter|tamam dur|kapat sesi)$/.test(text)) return { kind: "stop_audio" };
  if (/(?:soruyu?|metni|bunu|yazıyı)\s*(?:tekrar |baştan |yeniden |bir daha |bi daha |bidaha |bida |bana )?(?:oku(?:r|yun|sana|yalım|yabilir)?|dinle|seslendir)|(?:tekrar|baştan|yeniden|bir daha|bi daha|bidaha|bida)\s*(?:oku(?:r|yun|sana)?|dinle|al)|sesli oku/.test(text)) return { kind: "read_selected" };
  if (/(?:tüm |bütün )?(?:şıklar[ıi]?|ışıklar[ıi]?|sıklar[ıi]?|çıklar[ıi]?|seçenekler[iı]?)\s*(?:oku(?:r|yun|sana|yalım|yabilir)?|dinle|seslendir|söyle|göster|aç|say|neler|ne)?$/.test(text)) return { kind: "show_choices" };
  if (/(?:şıklar[ıi]?|ışıklar[ıi]?|sıklar[ıi]?|seçenekler[iı]?)\s*(?:oku|dinle|seslendir|okur|okusana|okuyalım|söyle|göster|aç|say)/.test(text)) return { kind: "show_choices" };

  // Natural choice reading & selection: "a şıkkını bir daha oku", "ce şıkkını seç", "b ne diyor", "c şıkkını işaretle", "d olsun"
  const readChoiceNat = text.match(/^(?:(aa|a|be|b|ce|çe|ç|c|de|d|ee|e) (?:şıkkı|seçeneği)(?:nı|ni|nu|nü)?(?: (?:bir daha|bi daha|bidaha|tekrar))?(?: oku(?:r|yun|sana)?| dinle| seslendir| ne diyor| neydi)|(aa|a|be|b|ce|çe|ç|c|de|d|ee|e)(?: yi| yı)? (?:(?:bir daha|bi daha|bidaha|tekrar) )?(?:oku(?:r|yun|sana)?|dinle|ne diyor|neydi)|(?:şık|seçenek) (aa|a|be|b|ce|çe|ç|c|de|d|ee|e)(?: yı| yi| yu| yü)? (?:(?:bir daha|bi daha|bidaha|tekrar) )?(?:dinle|oku(?:r|yun|sana)?))$/);
  if (readChoiceNat) {
    const rawL = readChoiceNat[1] ?? readChoiceNat[2] ?? readChoiceNat[3];
    const letter = SPOKEN_CHOICE_MAP[rawL];
    if (letter) return { kind: "read_choice", label: letter };
  }
  const selectChoiceNat = text.match(/^(?:(aa|a|be|b|ce|çe|ç|c|de|d|ee|e) (?:şıkkı|seçeneği)(?:nı|ni|nu|nü)? (?:seç|işaretle|olsun|seçer misin|işaretler misin|seçelim|işaretleyelim)|(aa|a|be|b|ce|çe|ç|c|de|d|ee|e)(?: yi| yı)? (?:seç|işaretle)|(?:cevabım|yanıtım|seçimim) (aa|a|be|b|ce|çe|ç|c|de|d|ee|e)|(aa|a|be|b|ce|çe|ç|c|de|d|ee|e) (?:olsun|diyorum)|şık (aa|a|be|b|ce|çe|ç|c|de|d|ee|e))$/);
  if (selectChoiceNat) {
    const rawL = selectChoiceNat[1] ?? selectChoiceNat[2] ?? selectChoiceNat[3] ?? selectChoiceNat[4] ?? selectChoiceNat[5];
    const letter = SPOKEN_CHOICE_MAP[rawL];
    if (letter) return { kind: "select_choice", label: letter };
  }

  // Question / page stepping
  if (/(?:diğer|sıradaki|bir sonraki|sonraki) soru|ileri (?:git|geç)|geç bunu|boş geç|bunu atla|sonrakine geç|^geç$/.test(text)) return { kind: "next_question" };
  if (/(?:bir )?önceki soru|geri (?:git|dön)|öncekine (?:dön|geç)|bir öncekine/.test(text)) return { kind: "previous_question" };
  if (/kaç dakika|süreyi söyle|ne kadar süre|süre kaç|sürem ne|kaç soru kaldı/.test(text)) return { kind: "read_time" };
  if (/^(?:evet|tamam|onaylıyorum|kaydet|eminim)$/.test(text)) return { kind: "confirm" };
  if (/cevabı sil|yanıtı sil|seçimi kaldır/.test(text)) return { kind: "clear_answer" };

  // Natural question number jump: "5. soruya git", "beşinci soru", "soru 12 ye git"
  const qNumNat = text.match(/^(.+?)(?: inci| ıncı| uncu| üncü)? soruy?a?(?: git| geç| aç)?$/);
  if (qNumNat) {
    const num = parseTurkishNumber(qNumNat[1]);
    if (num && num <= 120) return { kind: "go_question", number: num };
  }

  // Coach & hints
  if (/koç(?:la| la| ile| ve|a|u)?\s*(?:çöz|sor|konuş|bağlan|aç|çağır|gidelim|bakalım)|birlikte (?:çöz|bak)|beraber (?:çöz|bak)|takıldım|zorlandım|çözemiyorum|anlamadım|soruyu anlamadım|yardımcı ol|bunu açıkla|nasıl çöz|anlatır mısın/.test(text)) {
    return { kind: "open_coach" };
  }
  if (/ipucu/.test(text)) return { kind: "ask_hint" };

  return null;
}
