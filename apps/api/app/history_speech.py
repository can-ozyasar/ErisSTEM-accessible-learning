"""Source-label speech rendering, separate from the printed history text.

Only observed, unambiguous cases are changed. Do not guess how arbitrary
apostrophes, initials, foreign names or multiple-choice labels are spoken.
"""

from __future__ import annotations

import re

SOURCE_A_OBJECT = re.compile(r"\bKaynak\s+A['’]yı\b")
# This deliberately matches only a *bare* source label.  A suffix such as
# ``Kaynak H'den`` has Turkish morphologic information and is left for a
# reviewed rule rather than guessed by a broad replacement.
SOURCE_BARE_LABEL = re.compile(r"\bKaynak\s+([A-ZÇĞİÖŞÜ])\b(?!['’])")
BEFORE_COMMON_ERA = re.compile(r"\bM\.?\s*Ö\.?\b")
AFTER_COMMON_ERA = re.compile(r"\bM\.?\s*S\.?\b")
HONORIFIC_HAZRETI = re.compile(r"\bHz\.\s*")
ABBREV_CENTURY = re.compile(r"\byy\.(?=\s|$|[.,;:])")
ABBREV_ETC = re.compile(r"\bvb\.(?=\s|$|[.,;:])")
UNIT_MEASURES = re.compile(r"\b(\d{1,4})\s*(km|cm|mm|kg|m)\b(?!['’\w])", re.IGNORECASE)
PERCENT_PREFIX = re.compile(r"%\s*(\d{1,3})\b")
STANDALONE_YEAR = re.compile(r"(?<![\w.\-/])(1\d{3}|20[0-2]\d)(?![\w.\-/])")
_UNIT_WORDS = {
    "km": "kilometre",
    "m": "metre",
    "cm": "santimetre",
    "mm": "milimetre",
    "kg": "kilogram",
}
_YKS_ROMAN_WORDS = {"I": "bir", "II": "iki", "III": "üç", "IV": "dört", "V": "beş"}
YKS_ROMAN_ONLY = re.compile(r"\b(Yalnız|yalnız)\s+(I|II|III|IV|V)\b")
YKS_ROMAN_LIST = re.compile(r"\b(I|II|III|IV|V)(?:\s*,\s*(I|II|III|IV|V))*\s+ve\s+(I|II|III|IV|V)\b")
YKS_ROMAN_PREMISE = re.compile(r"(?:^|(?<=\n)|(?<=:\s))(I|II|III|IV|V)\.\s+(?=[A-ZÇĞİÖŞÜ])")
ERA_YEAR = re.compile(r"\b(MÖ|MS)\s+(\d{1,4})(?:['’](dan|den|tan|ten|da|de|ta|te))?(?![\w'’]|\.\d)")
YEAR_RANGE = re.compile(r"(?<![\w.\-/])(1\d{3}|20[0-2]\d)\s*[-–]\s*(1\d{3}|20[0-2]\d)(?![\w'’])")
YEAR_WITH_SUFFIX = re.compile(r"(?<![\w.\-/])(\d{3,4})['’](dan|den|tan|ten|da|de|ta|te|l[ıiuü])(?![\w'’])")
YEAR_BEFORE_UNIT = re.compile(r"(?<![\w.\-/])(\d{3,4})(?![\w.\-/])(?=\s+(?:yıl(?:ı|ın|ın[ad]|ında|ından|larına)?|seçimler(?:i|inde|ine)?|Haziran(?:ı['’]n?[dt]?a?)?|Mayıs(?:ı['’]n?[dt]?a?)?|Ocak|Şubat|Mart|Nisan|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık|Kavimler|İstanbul|Dandanakan|Karlofça|Niğbolu|Ankara|Kösedağ)\b|\))")
DAY_RANGE_MONTH = re.compile(r"\b(\d{1,2})\s*[-–]\s*(\d{1,2})\s+(Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık)\b")
DAY_MONTH = re.compile(r"(?<![\w.\-/])(\d{1,2})\s+(Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık)\b")
ORDINAL_ARMY_OR_UNIT = re.compile(r"\b(\d{1,2})\.\s+(Kolordu|Ordu)\b")
NAMED_DURATION_OR_WAR = re.compile(r"\b(\d{1,2})\s+(?:ila\s+(\d{1,2})\s+(gün)\b|(Yıl\s+Savaşları|Harbi)\b)")
ROMAN_CENTURY = re.compile(r"\b([IVXLCDM]+)\.\s*(yüzyıl(?:[a-zçğıöşü]+)?)\b")
ROMAN_HISTORICAL_PREFIX = re.compile(
    r"\b([IVXLCDM]+)\.\s+(?=(?:Dünya|İnönü|Meşrutiyet|Balkan|Kosova|Mehmet|Murat|Murad|Selim|Kök|Göktürk|Ordu|TBMM|Alaaddin|Kılıçarslan|Romanos)\b)"
)
_CHOICE_SPOKEN_LETTERS = {"B": "Be", "C": "Ce", "D": "De"}
CHOICE_LABEL_PREFIX = re.compile(r"\b([BCD])\s+(şıkkı(?:nı|n[ıi]|nda|ndan)?|seçeneği(?:ni|nde|nden)?)\b")
MUSEUM_NAME = "Metropolitan Art Museum"
SPOKEN_MUSEUM_NAME = "Metropoliten Art Müziyum"
CENTURY_ORDINALS = {
    1: "birinci", 2: "ikinci", 3: "üçüncü", 4: "dördüncü", 5: "beşinci",
    6: "altıncı", 7: "yedinci", 8: "sekizinci", 9: "dokuzuncu",
    10: "onuncu", 11: "on birinci", 12: "on ikinci", 13: "on üçüncü",
    14: "on dördüncü", 15: "on beşinci", 16: "on altıncı",
    17: "on yedinci", 18: "on sekizinci", 19: "on dokuzuncu",
    20: "yirminci", 21: "yirmi birinci",
}
TURKISH_LETTER_NAMES = {
    "A": "a", "B": "be", "C": "ce", "Ç": "çe", "D": "de", "E": "e",
    "F": "fe", "G": "ge", "Ğ": "yumuşak ge", "H": "he", "I": "ı",
    "İ": "i", "J": "je", "K": "ke", "L": "le", "M": "me", "N": "ne",
    "O": "o", "Ö": "ö", "P": "pe", "R": "re", "S": "se", "Ş": "şe",
    "T": "te", "U": "u", "Ü": "ü", "V": "ve", "Y": "ye", "Z": "ze",
}


def _year_words(number: int) -> str:
    ones = ("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz")
    tens = ("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")
    if number == 0:
        return "sıfır"
    thousands, rest = divmod(number, 1000)
    hundreds, rest = divmod(rest, 100)
    ten, one = divmod(rest, 10)
    parts = []
    if thousands:
        parts.append("bin" if thousands == 1 else f"{ones[thousands]} bin")
    if hundreds:
        parts.append("yüz" if hundreds == 1 else f"{ones[hundreds]} yüz")
    parts.extend(part for part in (tens[ten], ones[one]) if part)
    return " ".join(parts)


def _spoken_era_year(match: re.Match[str]) -> str:
    era = "Milattan önce" if match.group(1) == "MÖ" else "Milattan sonra"
    return f"{era} {_year_words(int(match.group(2)))}{match.group(3) or ''}"


def _spoken_suffixed_year(match: re.Match[str]) -> str:
    return _year_words(int(match.group(1))) + match.group(2)


def _spoken_source_label(match: re.Match[str]) -> str:
    return "Kaynak " + TURKISH_LETTER_NAMES[match.group(1)]


def _roman_value(value: str) -> int:
    numerals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    previous = 0
    for symbol in reversed(value):
        current = numerals[symbol]
        total += -current if current < previous else current
        previous = current
    return total


def _canonical_roman(number: int) -> str:
    digits = ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))
    result = ""
    for amount, symbol in digits:
        count, number = divmod(number, amount)
        result += symbol * count
    return result


def _spoken_century(match: re.Match[str]) -> str:
    roman = match.group(1).upper()
    value = _roman_value(roman)
    ordinal = CENTURY_ORDINALS.get(value)
    if ordinal is None or roman != _canonical_roman(value):
        return match.group(0)
    return f"{ordinal} {match.group(2)}"


def _spoken_roman_prefix(match: re.Match[str]) -> str:
    roman = match.group(1).upper()
    value = _roman_value(roman)
    ordinal = CENTURY_ORDINALS.get(value)
    if ordinal is None or roman != _canonical_roman(value):
        return match.group(0)
    return f"{ordinal} "


def _spoken_ordinal_unit(match: re.Match[str]) -> str:
    value = int(match.group(1))
    ordinal = CENTURY_ORDINALS.get(value)
    return f"{ordinal} {match.group(2)}" if ordinal else match.group(0)


def _spoken_named_span(match: re.Match[str]) -> str:
    first = _year_words(int(match.group(1)))
    if match.group(2):
        return f"{first} ila {_year_words(int(match.group(2)))} {match.group(3)}"
    return f"{first} {match.group(4)}"


def _spoken_yks_roman_list(match: re.Match[str]) -> str:
    raw = match.group(0)
    return re.sub(r"\b(I|II|III|IV|V)\b", lambda m: _YKS_ROMAN_WORDS[m.group(1)], raw)


def history_spoken_text(text: str) -> str:
    """Create Turkish TTS text separately from the unmodified source display."""
    text = SOURCE_A_OBJECT.sub("A kaynağını", text)
    text = SOURCE_BARE_LABEL.sub(_spoken_source_label, text)
    text = ERA_YEAR.sub(_spoken_era_year, text)
    text = YEAR_RANGE.sub(lambda match: f"{_year_words(int(match.group(1)))} ile {_year_words(int(match.group(2)))}", text)
    text = DAY_RANGE_MONTH.sub(lambda match: f"{_year_words(int(match.group(1)))} {_year_words(int(match.group(2)))} {match.group(3)}", text)
    text = DAY_MONTH.sub(lambda match: f"{_year_words(int(match.group(1)))} {match.group(2)}", text)
    text = ORDINAL_ARMY_OR_UNIT.sub(_spoken_ordinal_unit, text)
    text = NAMED_DURATION_OR_WAR.sub(_spoken_named_span, text)
    text = YEAR_WITH_SUFFIX.sub(_spoken_suffixed_year, text)
    text = YEAR_BEFORE_UNIT.sub(lambda match: _year_words(int(match.group(1))), text)
    text = STANDALONE_YEAR.sub(lambda match: _year_words(int(match.group(1))), text)
    text = UNIT_MEASURES.sub(lambda m: f"{_year_words(int(m.group(1)))} {_UNIT_WORDS[m.group(2).casefold()]}", text)
    text = PERCENT_PREFIX.sub(lambda m: f"yüzde {_year_words(int(m.group(1)))}", text)
    text = BEFORE_COMMON_ERA.sub("Milattan önce", text)
    text = AFTER_COMMON_ERA.sub("Milattan sonra", text)
    text = HONORIFIC_HAZRETI.sub("Hazreti ", text)
    text = ABBREV_CENTURY.sub("yüzyıl", text)
    text = ABBREV_ETC.sub("ve benzeri", text)
    text = ROMAN_CENTURY.sub(_spoken_century, text)
    text = ROMAN_HISTORICAL_PREFIX.sub(_spoken_roman_prefix, text)
    text = YKS_ROMAN_ONLY.sub(lambda m: f"{m.group(1)} {_YKS_ROMAN_WORDS[m.group(2)]}", text)
    text = YKS_ROMAN_LIST.sub(_spoken_yks_roman_list, text)
    text = YKS_ROMAN_PREMISE.sub(lambda m: f"{CENTURY_ORDINALS[['I','II','III','IV','V'].index(m.group(1)) + 1]} öncül: ", text)
    text = CHOICE_LABEL_PREFIX.sub(lambda m: f"{_CHOICE_SPOKEN_LETTERS[m.group(1)]} {m.group(2)}", text)
    text = re.sub(r"\bT\.C\.\s*", "Türkiye Cumhuriyeti ", text)
    text = re.sub(r"\bTBMM\b", "Te be me me", text)
    text = re.sub(r"\bBMM\b", "Be me me", text)
    text = re.sub(r"\bOGM\b", "O ge me", text)
    text = re.sub(r"\bAYT\b", "A ye te", text)
    text = re.sub(r"\bTYT\b", "Te ye te", text)
    text = re.sub(r"\bYKS\b", "Ye ke se", text)
    text = re.sub(r"\bMEB['’]in\b", "Millî Eğitim'in", text)
    text = re.sub(r"\bMEB['’]e\b", "Millî Eğitim'e", text)
    text = re.sub(r"\bMEB['’]de\b", "Millî Eğitim'de", text)
    text = re.sub(r"\bMEB\b", "Millî Eğitim", text)
    return text.replace(MUSEUM_NAME, SPOKEN_MUSEUM_NAME)
