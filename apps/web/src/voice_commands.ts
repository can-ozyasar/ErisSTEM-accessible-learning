/** Deterministic, safe Turkish command grammar + natural synonym layer. */
export type VoiceIntent =
  | {
    kind:
      | "open_history" | "open_bank" | "open_writing" | "open_exam" | "start_study"
      | "open_coach" | "ask_hint" | "start_exam"
      | "enter_student" | "where_am_i" | "repeat_last"
      | "back" | "next_page" | "previous_page" | "next_question" | "previous_question"
      | "next_unit" | "previous_unit" | "read_selected" | "show_choices" | "stop_audio"
      | "focus_writing" | "read_written" | "help" | "confirm" | "clear_answer"
      | "flag_question" | "read_time" | "finish_exam"
      | "text_larger" | "text_smaller" | "toggle_dark" | "toggle_contrast"
      | "enable_assistant" | "disable_assistant";
  }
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
  const value = normalizeVoiceText(text);
  if (/^\d{1,3}$/.test(value)) return Number(value);
  if (ordinals[value]) return ordinals[value];
  const words = value.split(" ");
  if (!words.length || words.length > 4) return null;
  let total = 0;
  let index = 0;
  if (words[index] === "yüz") { total += 100; index++; }
  else if (ones[words[index]] && words[index + 1] === "yüz") { total += ones[words[index]] * 100; index += 2; }
  if (tens[words[index]]) { total += tens[words[index]]; index++; }
  if (ones[words[index]]) { total += ones[words[index]]; index++; }
  return index === words.length && total > 0 ? total : null;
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

/**
 * Natural Turkish intent matcher for real blind-first voice interaction.
 * Understands conversational phrasing while still blocking unsafe compound commands.
 */
export function parseNaturalVoiceCommand(transcript: string): VoiceIntent | null {
  const strict = parseVoiceCommand(transcript);
  if (strict) return strict;

  const text = normalizeVoiceText(transcript);
  if (!text || text.length > 120) return null;

  // Reject unsafe multi-action or single-word ambiguous commands explicitly.
  if (
    text === "sonraki" ||
    text === "sil" ||
    text === "bitir" ||
    text === "merhaba" ||
    text === "bana yardım et" ||
    text === "soruları aç" ||
    text === "cevabı gönder" ||
    text === "hepsini sil" ||
    text === "onaylar mısın" ||
    text.includes(" ve ")
  ) {
    return null;
  }

  // Accessibility voice controls
  if (/yazı(?:yı|lar[ıi])? büyüt|daha büyük yaz|büyük yazı/.test(text)) return { kind: "text_larger" };
  if (/yazı(?:yı|lar[ıi])? küçült|standart yazı|küçük yazı/.test(text)) return { kind: "text_smaller" };
  if (/karanlık mod|gece modu|koyu tema|ekranı karart/.test(text)) return { kind: "toggle_dark" };
  if (/yüksek kontrast|kontrastı aç|kontrast/.test(text)) return { kind: "toggle_contrast" };

  // Voice cane orientation & entry
  if (/neredeyim|hangi (?:sayfadayım|ekrandayım|alanda?yım)|kaçıncı sorudayım|durum ne|seçili şık ne|cevabım ne/.test(text)) return { kind: "where_am_i" };
  if (/tekrar söyle|ne dedin|anlamadım tekrar/.test(text)) return { kind: "repeat_last" };
  if (/sesli (?:ilerleme )?asistan(?:ı|i)? (?:kapat|duraklat)|asistanı kapat|rehberi kapat/.test(text)) return { kind: "disable_assistant" };
  if (/sesli (?:ilerleme )?asistan(?:ı|i)? (?:aç|başlat)|asistanı aç|rehberi aç/.test(text)) return { kind: "enable_assistant" };
  if (/^(?:öğrenci|öğrenci alanı|öğrenci olarak devam et|öğrenci alanını aç|devam et|giriş yap)$/.test(text)) return { kind: "enter_student" };

  // Global navigation
  if (/^(?:çık|çıkış|ana menü|ana menüye dön|menüye dön|başa dön)$/.test(text)) return { kind: "back" };
  if (/kitab[ıi]?(?:n[ıi])? aç|kitaba git|tarih kitab[ıi]?/.test(text)) return { kind: "open_history" };
  if (/soru bankas[ıi]?|bankaya git|soru çözmek istiyorum/.test(text)) return { kind: "open_bank" };
  if (/deneme(?:yi|ye)? (?:aç|geç|git)|deneme çöz|ayt tarih denemesi/.test(text)) return { kind: "open_exam" };
  if (/provay[ıi] başlat|denemey[ie] başlat|sınav[ıi] başlat|başlat|başla/.test(text)) return { kind: "start_exam" };
  if (/not al|not tut|yazma|braille/.test(text)) return { kind: "open_writing" };

  // Reading & stopping
  if (/^(?:sus|sessiz|sesi kes|sustur|okumayı kes|dur lütfen)$/.test(text)) return { kind: "stop_audio" };
  if (/soruyu (?:tekrar |baştan |yeniden )?(?:oku|dinle|seslendir)|tekrar oku|baştan oku|metni dinle/.test(text)) return { kind: "read_selected" };
  if (/(?:tüm |bütün )?şıkları (?:oku|dinle|seslendir)|seçenekleri (?:oku|dinle|seslendir)/.test(text)) return { kind: "show_choices" };

  // Natural choice reading & selection: "a şıkkını oku", "b şıkkını seç", "cevabım c", "d olsun"
  const readChoiceNat = text.match(/^(?:([a-e]) (?:şıkkı|seçeneği)(?:nı|ni|nu|nü)?(?: oku| dinle| seslendir)?|(?:şık|seçenek) ([a-e])(?: yı| yi| yu| yü)? dinle)$/);
  if (readChoiceNat) {
    const letter = (readChoiceNat[1] ?? readChoiceNat[2]).toUpperCase() as "A" | "B" | "C" | "D" | "E";
    return { kind: "read_choice", label: letter };
  }
  const selectChoiceNat = text.match(/^(?:([a-e]) (?:şıkkı|seçeneği)(?:nı|ni|nu|nü)? (?:seç|işaretle)|(?:cevabım|yanıtım|seçimim) ([a-e])|([a-e]) olsun)$/);
  if (selectChoiceNat) {
    const letter = (selectChoiceNat[1] ?? selectChoiceNat[2] ?? selectChoiceNat[3]).toUpperCase() as "A" | "B" | "C" | "D" | "E";
    return { kind: "select_choice", label: letter };
  }

  // Question / page stepping
  if (/diğer soru|sıradaki soru|sonraki soruya|ileri git|sonraki soruyu aç/.test(text)) return { kind: "next_question" };
  if (/bir önceki soru|önceki soruya|geri git|önceki soruyu aç/.test(text)) return { kind: "previous_question" };
  if (/kaç dakika|süreyi söyle|ne kadar süre|süre kaç/.test(text)) return { kind: "read_time" };
  if (/^(?:evet|tamam|onaylıyorum|kaydet)$/.test(text)) return { kind: "confirm" };
  if (/cevabı sil|yanıtı sil|seçimi kaldır/.test(text)) return { kind: "clear_answer" };

  // Natural question number jump: "5. soruya git", "beşinci soru", "soru 12 ye git"
  const qNumNat = text.match(/^(.+?)(?: inci| ıncı| uncu| üncü)? soruy?a?(?: git| geç| aç)?$/);
  if (qNumNat) {
    const num = parseTurkishNumber(qNumNat[1]);
    if (num && num <= 120) return { kind: "go_question", number: num };
  }

  // Coach & hints
  if (/koç(?:a|la)? (?:sor|konuş|bağlan)|anlamadım|soruyu anlamadım|yardımcı ol|bunu açıkla/.test(text)) return { kind: "open_coach" };
  if (/ipucu/.test(text)) return { kind: "ask_hint" };

  return null;
}
