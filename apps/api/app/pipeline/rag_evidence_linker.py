"""Hybrid Turkish History RAG evidence linker for MEB textbook & summary grounding.

Improvements over the baseline ``history_rag.build_index`` + keyword overlap:
1. Recovers dropped textbook layout units while honoring visual/activity exclusions:
   - Lowercase ``a.``, ``b.``, ``c.`` textbook explanations (e.g. ``b. Mavri Mira Cemiyeti:``)
     that ``EXCLUDE`` with ``re.IGNORECASE`` previously discarded as multiple-choice options.
   - Centered/card heading-to-definition pairs (e.g. ``Paleografi`` above its definition box).
   - Adjacent same-column block windows clipped strictly to each PDF page bounds.
2. Indexes all mounted official MEB sources (9-12 textbooks + MEBI AYT Konu Özetleri).
3. Combines answer-key-isolated Structural BM25 (Turkish suffix normalization + historical
   concept equivalences + Roman/century normalization) with sparse character n-gram TF-IDF
   cosine similarity and exact entity/year bonuses via RRF/weighted hybrid scoring.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pymupdf

from ..history_rag import (
    ACTIVITY,
    _clean,
    _heading,
    _is_terminal_lesson_sentence,
    _same_column_continuation,
    _union_bbox,
    candidate_review_warnings,
    is_visual_caption,
    sections as extract_sections,
)

# Canonical official MEB sources allowed by VerifiedMebSource (.meb.gov.tr / .eba.gov.tr).
OFFICIAL_MEB_SOURCE_CATALOG: dict[str, dict[str, str]] = {
    "tarih-9sinif-ders-kitabi_20261006.pdf": {
        "id": "tarih-9sinif-ders-kitabi_20261006.pdf",
        "kind": "meb_textbook",
        "title": "MEB Tarih 9. Sınıf Ders Kitabı",
        "canonical_url": "https://tymm.meb.gov.tr/kitap/43/tarih-9.sinif-ders-kitabi",
    },
    "tarih-10sinif-ders-kitabi_20261013.pdf": {
        "id": "tarih-10sinif-ders-kitabi_20261013.pdf",
        "kind": "meb_textbook",
        "title": "MEB Tarih 10. Sınıf Ders Kitabı",
        "canonical_url": "https://tymm.meb.gov.tr/kitap/77/tarih-10sinif-ders-kitabi",
    },
    "tarih-11sinif-ders-kitabi_20260908.pdf": {
        "id": "tarih-11sinif-ders-kitabi_20260908.pdf",
        "kind": "meb_textbook",
        "title": "MEB Tarih 11. Sınıf Ders Kitabı",
        "canonical_url": "https://tymm.meb.gov.tr/kitap/428/tarih-11sinif-ders-kitabi",
    },
    "inkilap-12-aday-eba.pdf": {
        "id": "inkilap-12-aday-eba.pdf",
        "kind": "meb_textbook",
        "title": "MEB T.C. İnkılap Tarihi ve Atatürkçülük 12. Sınıf Ders Kitabı",
        "canonical_url": "https://ders.eba.gov.tr/ders/redirectContent.jsp?resourceId=9b1fb63e7b97db836076e581b02d8bf2&resourceType=1&resourceLocation=2",
    },
    "ayt-konu-ozetleri.pdf": {
        "id": "ayt-konu-ozetleri.pdf",
        "kind": "meb_textbook",
        "title": "MEBİ AYT Tarih Konu Özetleri (Millî Eğitim Bakanlığı)",
        "canonical_url": "https://mebi.eba.gov.tr/kitap/ayt-tarih-konu-ozetleri",
    },
}

_TR_FOLD_MAP = str.maketrans("IİÇĞÖŞÜÂÎÛ", "ıiçğöşüaiu")
_TOKEN_RE = re.compile(r"[a-zçğıöşü0-9]+", re.IGNORECASE)
_PROPER_ENTITY_RE = re.compile(r"\b(?:[A-ZÇĞİÖŞÜ][a-zçğıöşü]{3,}|(?:1\d{3}|20[0-2]\d))\b")

# Case-sensitive choice prefix filter: uppercase "A) ...", "B) ..." are exam choices,
# whereas lowercase "a. ...", "b. Mavri Mira Cemiyeti: ..." are MEB textbook prose items.
_RAG_EXCLUDE = re.compile(
    r"^(?:Kaynak\s+[A-ZÇĞİÖŞÜ]\b|Görsel\s+\d|Tablo\s+\d|Harita\s+\d|Öğrencinin|Numarası|"
    r"İnceleyiniz|Uygulayalım|Değerlendirelim|Keşfedelim|Ölçme|Zenginleştirme|Öz Değerlendirme|"
    r"[A-E]\)\s|\.{3,})"
)

_ROMAN_TO_ARABIC = {
    "i": "1", "ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6", "vii": "7",
    "viii": "8", "ix": "9", "x": "10", "xi": "11", "xii": "12", "xiii": "13",
    "xiv": "14", "xv": "15", "xvi": "16", "xvii": "17", "xviii": "18", "xix": "19",
    "xx": "20", "xxi": "21",
}

_STOP_WORDS = {
    "ve", "veya", "ile", "bir", "bu", "da", "de", "dahi", "için", "olan", "olarak", "gibi",
    "daha", "kadar", "her", "çok", "az", "en", "ise", "ama", "fakat", "ancak", "lakin",
    "hangisi", "hangisidir", "hangileri", "hangileridir", "aşağıdaki", "aşağıdakilerden",
    "yukarıdaki", "yukarıdakilerden", "göre", "buna", "bilgi", "bilgilere", "verilen",
    "durum", "durumlardan", "ortaya", "sonucu", "sonuçları", "tarih", "tarihi", "tarihinde",
    "olay", "olaylar", "yılında", "yüzyıl", "yüzyılda", "dönem", "dönemi", "döneminde",
    "sonra", "önce", "söylenebilir", "söylenemez", "ulaşılamaz", "ulaşılabilir",
    "değildir", "gösterir", "kanıt", "oluşturur", "etkili", "olmuştur", "edilmiştir",
    "yapılmıştır", "arasında", "nedeni", "nedenleri", "amacı", "özellikleri", "yer", "alır", "almaz",
}

_STEM_SUFFIXES = (
    "larının", "lerinin", "larını", "lerini", "larından", "lerinden",
    "larındaki", "lerindeki", "larıyla", "leriyle", "masıyla", "mesiyle",
    "larında", "lerinde", "sındaki", "sindeki", "ndaki", "ndeki",
    "larına", "lerine", "sının", "sinin", "sunun", "sünün",
    "sını", "sini", "sunu", "sünü", "ların", "lerin",
    "tığı", "tiği", "duğu", "düğü", "ması", "mesi", "maya", "meye",
    "ları", "leri", "lara", "lere", "ında", "inde", "unda", "ünde",
    "ndan", "nden", "ını", "ini", "unu", "ünü",
    "nın", "nin", "nun", "nün", "acak", "ecek", "mış", "miş", "muş", "müş",
    "dır", "dir", "dur", "dür", "tır", "tir", "yordu",
    "dan", "den", "tan", "ten", "lık", "lik", "luk", "lük",
    "lar", "ler", "sın", "sin", "sız", "siz", "suz", "süz",
    "ya", "ye", "yı", "yi", "yu", "yü", "da", "de", "ta", "te",
    "ma", "me", "sı", "si", "su", "sü", "na", "ne",
)

# Normalized stem/phrase equivalence bridge across ÖSYM classic wording and MEB TYMM phrasing.
_RAW_SYNONYMS: dict[str, tuple[str, ...]] = {
    "göktürk": ("köktürk", "kutluk"),
    "köktürk": ("göktürk", "kutluk"),
    "kutluk": ("göktürk", "köktürk"),
    "mütareke": ("ateşkes",),
    "ateşkes": ("mütareke",),
    "tamim": ("genelge",),
    "genelge": ("tamim",),
    "kuvay": ("kuva", "milli"),
    "kuva": ("kuvay", "milli"),
    "esasiye": ("anayasa", "1921"),
    "esasi": ("meşrutiyet", "anayasa"),
    "misak": ("ant", "yemin"),
    "neolitik": ("cilalı", "tarım", "yerleşik"),
    "paleolitik": ("yontma", "eski", "avcılık"),
    "obsidyen": ("taş", "alet", "neolitik", "paleolitik"),
    "patrici": ("12", "levha", "roma", "plep"),
    "plep": ("12", "levha", "roma", "patrici"),
    "meşrutiyet": ("kanun", "esasi", "parlamento"),
    "cumhuriyet": ("tbmm", "egemenlik"),
    "hilafet": ("halife", "saltanat"),
    "fıkra": ("parti", "cemiyet"),
    "ahilik": ("lonca", "esnaf"),
    "lonca": ("ahilik", "gedik", "esnaf"),
    "tımar": ("dirlik", "ikta"),
    "ikta": ("tımar", "dirlik"),
    "dirlik": ("tımar", "ikta"),
    "devşirme": ("yeniçeri", "kapıkulu"),
    "kapıkulu": ("yeniçeri", "devşirme"),
    "paleografi": ("paleografya",),
    "paleografya": ("paleografi",),
    "epigrafi": ("epigrafya",),
    "epigrafya": ("epigrafi",),
}


def _clean_pdf_text(raw: str) -> str:
    return (
        _clean(raw)
        .replace("\ufb01", "fi")
        .replace("\ufb02", "fl")
        .replace("\ufb00", "ff")
        .replace("\ufb03", "ffi")
        .replace("\ufb04", "ffl")
    )


def tr_fold(value: str) -> str:
    return (
        value.replace("\ufb01", "fi")
        .replace("\ufb02", "fl")
        .replace("\ufb00", "ff")
        .replace("\ufb03", "ffi")
        .replace("\ufb04", "ffl")
        .translate(_TR_FOLD_MAP)
        .lower()
    )


def tr_stem(word: str) -> str:
    if len(word) <= 4 or word.isdigit():
        return word
    stemmed = word
    # Two conservative inflection peels handle Turkish suffix chains like
    # "kuşat-ıl-ma-sı" / "kuşat-tı" -> "kuşat", "kaldır-ıl-ma-sı-na" / "kaldır-dı" -> "kaldır".
    for _ in range(2):
        changed = False
        for suffix in _STEM_SUFFIXES:
            min_root = 5 if len(suffix) <= 2 else 4
            if stemmed.endswith(suffix) and len(stemmed) - len(suffix) >= min_root:
                stemmed = stemmed[:-len(suffix)]
                changed = True
                break
        if not changed:
            break
    if len(stemmed) >= 6 and stemmed.endswith(("ı", "i", "u", "ü")):
        stemmed = stemmed[:-1]
    return stemmed


_ROMAN_WORD_RE = re.compile(r"\b(XXI|XX|XIX|XVIII|XVII|XVI|XV|XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\b(?=\s*\.|\s+(?:yüzyıl|yy|dünya|meşrutiyet|göktürk|köktürk|kosova|viyana|mehmed|mehmet|murad|murat|selim|mahmud|mahmut|abdülhamid|haçlı|balkan|inönü))")


def _build_synonym_map() -> dict[str, tuple[str, ...]]:
    out: dict[str, tuple[str, ...]] = {}
    for key, alts in _RAW_SYNONYMS.items():
        k_stem = tr_stem(key)
        a_stems = tuple(tr_stem(a) for a in alts)
        out[k_stem] = a_stems
        out[key] = a_stems
    return out


_TERM_SYNONYMS = _build_synonym_map()


def normalize_tokens(text: str, *, expand_synonyms: bool = False) -> list[str]:
    """Tokenize and normalize Turkish history text cleanly for BM25/overlap scoring."""
    # Replace Roman numerals before Turkish I -> ı folding turns "II." into "ıı".
    with_arabic = _ROMAN_WORD_RE.sub(lambda m: _ROMAN_TO_ARABIC.get(m.group(1).lower(), m.group(1)), text)
    folded = re.sub(r"['’]([a-zçğıöşü]+)", "", tr_fold(with_arabic))
    folded = re.sub(r"\byy\b", "yüzyıl", folded)
    out: list[str] = []
    for raw in _TOKEN_RE.findall(folded):
        token = _ROMAN_TO_ARABIC.get(raw, raw)
        if token in _STOP_WORDS:
            continue
        if len(token) <= 2 and not token.isdigit():
            continue
        stem = tr_stem(token)
        out.append(stem)
        if expand_synonyms:
            for alt in _TERM_SYNONYMS.get(stem, ()):
                out.append(alt)
    return out


def char_ngrams(text: str, n: int = 4) -> Counter[str]:
    cleaned = re.sub(r"[^a-zçğıöşü0-9 ]+", " ", tr_fold(text))
    cleaned = f" {' '.join(cleaned.split())} "
    if len(cleaned) < n:
        return Counter()
    grams: Counter[str] = Counter()
    for i in range(len(cleaned) - n + 1):
        gram = cleaned[i:i + n]
        if gram != "    ":
            grams[gram] += 1
    return grams


@dataclass(frozen=True)
class RagPassage:
    passage_id: str
    source_id: str
    source_checksum: str
    section_id: str
    section_title: str
    page: int
    bbox: tuple[float, float, float, float]
    text: str
    header_text: str
    title_tokens: tuple[str, ...]
    body_tokens: tuple[str, ...]
    tf_title: Counter[str]
    tf_body: Counter[str]
    is_summary: bool
    is_window: bool


def _is_eligible_rag_block(text: str, bbox: list[float], page_height: float) -> bool:
    if bbox[1] < 36 or bbox[3] > page_height - 34:
        return False
    if not 28 <= len(text) <= 2000:
        return False
    toks = normalize_tokens(text)
    if len(toks) < 4:
        return False
    stripped = re.sub(r"^\s*(?:[•·▪‣]|[a-e]\.)\s*", "", text)
    if _RAG_EXCLUDE.match(stripped) or stripped.startswith("("):
        return False
    if ACTIVITY.search(text):
        return False
    if text.count("?") >= 2 or text.count("_") > 3 or text.count("...") > 2:
        return False
    if is_visual_caption(text):
        return False
    # Reject bare repeated labels like "TYT-AYT TYT-AYT"
    if len(toks) >= 4 and len(set(toks)) <= 2:
        return False
    if candidate_review_warnings(text):
        return False
    return len(re.findall(r"\b(?:Kaynak|Görsel|Tablo|Harita)\s+[A-Z0-9]", text)) <= 1


def _can_pair_heading(heading_box: list[float], body_box: list[float]) -> bool:
    v_gap = body_box[1] - heading_box[3]
    if not (-6.0 <= v_gap <= 36.0):
        return False
    left_aligned = abs(heading_box[0] - body_box[0]) <= 42.0
    h_center = (heading_box[0] + heading_box[2]) * 0.5
    b_center = (body_box[0] + body_box[2]) * 0.5
    centered_aligned = abs(h_center - b_center) <= 52.0
    h_width = max(1.0, heading_box[2] - heading_box[0])
    h_overlap = max(0.0, min(heading_box[2], body_box[2]) - max(heading_box[0], body_box[0]))
    overlap_aligned = (h_overlap / h_width) >= 0.45
    return left_aligned or centered_aligned or overlap_aligned


def _clamp_bbox(box: list[float], page_rect: pymupdf.Rect) -> tuple[float, float, float, float] | None:
    x0 = max(float(page_rect.x0) + 0.5, min(float(page_rect.x1) - 1.0, float(box[0])))
    y0 = max(float(page_rect.y0) + 0.5, min(float(page_rect.y1) - 1.0, float(box[1])))
    x1 = max(x0 + 1.0, min(float(page_rect.x1) - 0.5, float(box[2])))
    y1 = max(y0 + 1.0, min(float(page_rect.y1) - 0.5, float(box[3])))
    rect = pymupdf.Rect(x0, y0, x1, y1)
    if rect.is_empty or not page_rect.contains(rect):
        return None
    return (round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2))


def extract_pdf_passages(pdf_path: Path, source_meta: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Extract clean, coordinate-verified MEB passages + sliding pairs from one PDF."""
    raw = pdf_path.read_bytes()
    checksum = hashlib.sha256(raw).hexdigest()
    passages: list[dict[str, Any]] = []
    seen_texts: set[str] = set()

    with pymupdf.open(stream=raw, filetype="pdf") as pdf:
        page_count = len(pdf)
        source_record = {
            **source_meta,
            "source_checksum": checksum,
            "relative_path": pdf_path.name,
            "page_count": page_count,
        }
        chapter_sections = extract_sections(pdf)
        for section in chapter_sections:
            for page_number in range(section["start"], min(section["end"], page_count) + 1):
                page = pdf[page_number - 1]
                page_rect = page.rect
                raw_blocks: list[dict[str, Any]] = []
                for block in page.get_text("blocks"):
                    if len(block) < 7 or block[6] != 0:
                        continue
                    raw_lines = block[4].splitlines()
                    text = _clean_pdf_text(block[4])
                    if not text:
                        continue
                    box = [round(float(n), 2) for n in block[:4]]
                    clean_lines = [line.strip() for line in raw_lines if line.strip()]
                    words_per_line = [len(line.split()) for line in clean_lines]
                    layout = {
                        "line_count": len(clean_lines),
                        "first_line_is_title": bool(clean_lines and not re.search(r"[.!?;:]", clean_lines[0]) and words_per_line[0] <= 8),
                    }
                    raw_blocks.append({"text": text, "bbox": box, "layout": layout})

                ordered = sorted(raw_blocks, key=lambda b: (b["bbox"][1], b["bbox"][0]))
                consumed: set[int] = set()
                recent_headings: list[dict[str, Any]] = []
                page_items: list[dict[str, Any]] = []

                for idx, blk in enumerate(ordered):
                    if idx in consumed:
                        continue
                    if _heading(blk["text"], blk["layout"]):
                        recent_headings.append(blk)
                        continue
                    if not _is_eligible_rag_block(blk["text"], blk["bbox"], page_rect.height):
                        continue

                    cur = {"text": blk["text"], "bbox": list(blk["bbox"])}
                    nxt = idx + 1
                    while nxt < len(ordered) and _same_column_continuation(cur, ordered[nxt]):
                        if _heading(ordered[nxt]["text"], ordered[nxt]["layout"]):
                            break
                        cur = {
                            "text": f"{cur['text']} {ordered[nxt]['text']}",
                            "bbox": _union_bbox(cur["bbox"], ordered[nxt]["bbox"]),
                        }
                        consumed.add(nxt)
                        nxt += 1
                        if _is_terminal_lesson_sentence(cur["text"]):
                            break

                    heading_text = ""
                    merged_bbox = cur["bbox"]
                    full_text = cur["text"]
                    matching_headings = [
                        (abs(cur["bbox"][1] - h["bbox"][3]), h_idx, h)
                        for h_idx, h in enumerate(recent_headings)
                        if _can_pair_heading(h["bbox"], cur["bbox"])
                    ]
                    if matching_headings:
                        matching_headings.sort(key=lambda row: row[0])
                        _, h_idx, matched_heading = matching_headings[0]
                        recent_headings.pop(h_idx)
                        heading_text = matched_heading["text"]
                        full_text = f"{heading_text} — {cur['text']}"
                        merged_bbox = _union_bbox(matched_heading["bbox"], cur["bbox"])

                    clamped = _clamp_bbox(merged_bbox, page_rect)
                    if clamped is None or len(full_text) > 1900:
                        continue
                    item = {
                        "source_id": source_record["id"],
                        "source_checksum": checksum,
                        "section_id": section["id"],
                        "section_title": section["title"],
                        "page": page_number,
                        "bbox": clamped,
                        "heading": heading_text,
                        "text": full_text,
                        "is_summary": pdf_path.name == "ayt-konu-ozetleri.pdf",
                        "is_window": False,
                    }
                    page_items.append(item)
                    if full_text not in seen_texts:
                        seen_texts.add(full_text)
                        passages.append(item)

                # Adjacent block windows inside same column capture multi-premise definitions/causes.
                for left, right in zip(page_items, page_items[1:]):
                    same_col = abs(left["bbox"][0] - right["bbox"][0]) <= 36
                    close_y = -4 <= right["bbox"][1] - left["bbox"][3] <= 36
                    if not (same_col and close_y):
                        continue
                    combined_text = f"{left['text']} {right['text']}"
                    if len(combined_text) > 1650 or combined_text in seen_texts:
                        continue
                    win_bbox = _clamp_bbox(_union_bbox(list(left["bbox"]), list(right["bbox"])), page_rect)
                    if win_bbox is None:
                        continue
                    seen_texts.add(combined_text)
                    passages.append({
                        "source_id": source_record["id"],
                        "source_checksum": checksum,
                        "section_id": section["id"],
                        "section_title": section["title"],
                        "page": page_number,
                        "bbox": win_bbox,
                        "heading": left["heading"] or right["heading"],
                        "text": combined_text,
                        "is_summary": left["is_summary"],
                        "is_window": True,
                    })

    return source_record, passages


class HybridHistoryRagIndex:
    """Fast in-memory Hybrid BM25 + Lazy Char N-Gram + Entity Ranker over MEB passages."""

    def __init__(self, sources_by_id: dict[str, dict[str, Any]], raw_passages: list[dict[str, Any]]) -> None:
        self.sources_by_id = sources_by_id
        self.docs: list[RagPassage] = []
        self.inv_body: dict[str, list[int]] = defaultdict(list)
        self.inv_title: dict[str, list[int]] = defaultdict(list)
        self._ngram_cache: dict[int, tuple[dict[str, float], float]] = {}
        df_body: Counter[str] = Counter()
        df_title: Counter[str] = Counter()

        for row in raw_passages:
            header = f"{row['section_title']} {row.get('heading') or ''}".strip()
            t_toks = tuple(normalize_tokens(header, expand_synonyms=False))
            b_toks = tuple(normalize_tokens(row["text"], expand_synonyms=False))
            if len(b_toks) < 4:
                continue
            tf_t = Counter(t_toks)
            tf_b = Counter(b_toks)
            for w in tf_b:
                df_body[w] += 1
            for w in tf_t:
                df_title[w] += 1
            di = len(self.docs)
            for w in tf_b:
                self.inv_body[w].append(di)
            for w in tf_t:
                self.inv_title[w].append(di)
            pid = hashlib.sha256(f"{row['source_id']}:{row['page']}:{row['bbox']}:{row['text']}".encode()).hexdigest()[:20]
            self.docs.append(RagPassage(
                passage_id=pid,
                source_id=row["source_id"],
                source_checksum=row["source_checksum"],
                section_id=row["section_id"],
                section_title=row["section_title"],
                page=int(row["page"]),
                bbox=tuple(row["bbox"]),
                text=row["text"],
                header_text=header,
                title_tokens=t_toks,
                body_tokens=b_toks,
                tf_title=tf_t,
                tf_body=tf_b,
                is_summary=bool(row.get("is_summary")),
                is_window=bool(row.get("is_window")),
            ))

        n_docs = max(1, len(self.docs))
        self.idf_body = {w: math.log(1.0 + (n_docs - c + 0.5) / (c + 0.5)) for w, c in df_body.items()}
        self.idf_title = {w: math.log(1.0 + (n_docs - c + 0.5) / (c + 0.5)) for w, c in df_title.items()}
        self.avg_body_len = sum(len(d.body_tokens) for d in self.docs) / n_docs
        self.avg_title_len = sum(len(d.title_tokens) for d in self.docs) / n_docs or 1.0

    def _doc_ngram_vec(self, di: int) -> tuple[dict[str, float], float]:
        cached = self._ngram_cache.get(di)
        if cached is not None:
            return cached
        doc = self.docs[di]
        counts = char_ngrams(f"{doc.header_text} {doc.text}", n=4)
        vec = {g: 1.0 + math.log(cnt) for g, cnt in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        cached = (vec, norm)
        self._ngram_cache[di] = cached
        return cached

    @classmethod
    def from_meb_root(cls, meb_root: Path, *, cache_path: Path | None = None) -> "HybridHistoryRagIndex":
        root = meb_root.resolve()
        expected_checksums: dict[str, str] = {}
        for filename in OFFICIAL_MEB_SOURCE_CATALOG:
            pdf_path = root / filename
            if pdf_path.is_file():
                with pdf_path.open("rb") as handle:
                    expected_checksums[filename] = hashlib.file_digest(handle, "sha256").hexdigest()
        if not expected_checksums:
            raise FileNotFoundError(f"MEB kaynak PDF dosyaları bulunamadı: {root}")

        if cache_path and cache_path.is_file():
            try:
                cached = json.loads(cache_path.read_text(encoding="utf-8"))
                if (
                    cached.get("schema") == "hybrid-rag-corpus-v1"
                    and cached.get("source_checksums") == expected_checksums
                ):
                    return cls(cached["sources_by_id"], cached["passages"])
            except (OSError, KeyError, json.JSONDecodeError):
                pass

        sources_by_id: dict[str, dict[str, Any]] = {}
        all_passages: list[dict[str, Any]] = []
        for filename, meta in OFFICIAL_MEB_SOURCE_CATALOG.items():
            pdf_path = root / filename
            if not pdf_path.is_file():
                continue
            src_record, passages = extract_pdf_passages(pdf_path, meta)
            sources_by_id[src_record["id"]] = src_record
            all_passages.extend(passages)
        if cache_path:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = cache_path.with_suffix(".tmp")
            tmp.write_text(
                json.dumps(
                    {
                        "schema": "hybrid-rag-corpus-v1",
                        "source_checksums": expected_checksums,
                        "sources_by_id": sources_by_id,
                        "passages": all_passages,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            tmp.replace(cache_path)
        return cls(sources_by_id, all_passages)

    def retrieve_evidence(
        self,
        *,
        question: str,
        choices: list[str],
        topic: str = "",
        max_evidence: int = 2,
    ) -> list[dict[str, Any]]:
        """Answer-key-isolated hybrid retrieval returning verified EvidenceReference dicts."""
        stem_tokens = normalize_tokens(question, expand_synonyms=True)
        choice_tokens = normalize_tokens(" ".join(choices), expand_synonyms=True)
        topic_tokens = normalize_tokens(topic, expand_synonyms=False)
        if not stem_tokens and not choice_tokens:
            return []

        query_weights: dict[str, float] = {}
        for t in stem_tokens:
            query_weights[t] = max(query_weights.get(t, 0.0), 1.65)
        for t in choice_tokens:
            query_weights[t] = max(query_weights.get(t, 0.0), 1.0)
        for t in topic_tokens:
            query_weights[t] = max(query_weights.get(t, 0.0), 0.7)

        distinct_q_terms = set(query_weights)
        core_stem_terms = set(normalize_tokens(question, expand_synonyms=False))
        choice_term_sets = [set(normalize_tokens(choice, expand_synonyms=False)) for choice in choices]
        core_q_terms = core_stem_terms | set().union(*choice_term_sets) if choice_term_sets else core_stem_terms
        entity_terms = set(normalize_tokens(" ".join(_PROPER_ENTITY_RE.findall(f"{question} {' '.join(choices)}")), expand_synonyms=False))
        q_folded = _ROMAN_WORD_RE.sub(lambda m: _ROMAN_TO_ARABIC.get(m.group(1).lower(), m.group(1)), tr_fold(f"{question} {' '.join(choices)}"))
        explicit_centuries = set(re.findall(r"\b(\d{1,2})\.\s*(?:yüzyıl|yy)\b", q_folded))

        # Fielded BM25 scoring across body + title/section headers
        bm25_scores: dict[int, float] = defaultdict(float)
        matched_terms_by_doc: dict[int, set[str]] = defaultdict(set)

        for term, qw in query_weights.items():
            if term in self.idf_body:
                idf = self.idf_body[term]
                for di in self.inv_body[term]:
                    doc = self.docs[di]
                    f = doc.tf_body[term]
                    dl = len(doc.body_tokens)
                    bm25_scores[di] += qw * idf * (f * 2.4) / (f + 1.4 * (0.25 + 0.75 * dl / self.avg_body_len))
                    matched_terms_by_doc[di].add(term)
            if term in self.idf_title:
                idf_t = self.idf_title[term]
                for di in self.inv_title[term]:
                    doc = self.docs[di]
                    f = doc.tf_title[term]
                    dl_t = len(doc.title_tokens) or 1
                    bm25_scores[di] += qw * 1.4 * idf_t * (f * 2.0) / (f + 1.2 * (0.3 + 0.7 * dl_t / self.avg_title_len))
                    matched_terms_by_doc[di].add(term)

        if not bm25_scores:
            return []

        top_bm25_ids = sorted(bm25_scores, key=lambda di: bm25_scores[di], reverse=True)[:48]
        max_bm25 = max(bm25_scores[di] for di in top_bm25_ids) or 1.0

        # Query char 4-gram TF vector focusing on stem + choices without diluting short stems
        q_grams = char_ngrams(f"{topic} {question} {' '.join(choices)}", n=4)
        q_vec = {g: 1.0 + math.log(cnt) for g, cnt in q_grams.items()}
        q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0

        stem_idf_sum = sum(self.idf_body.get(t, 2.0) for t in core_stem_terms) or 1.0
        core_idf_sum = sum(self.idf_body.get(t, 2.0) for t in core_q_terms) or 1.0
        max_query_idf = max((self.idf_body.get(t, 0.0) for t in distinct_q_terms), default=0.0)
        distinctive_threshold = min(3.4, max(0.2, max_query_idf * 0.55))
        scored_candidates: list[tuple[float, int, int, float, int]] = []

        for di in top_bm25_ids:
            doc = self.docs[di]
            doc_vocab = set(doc.tf_body) | set(doc.tf_title)
            matched_core = core_q_terms & doc_vocab
            matched_stem = core_stem_terms & doc_vocab
            matched_expanded = distinct_q_terms & matched_terms_by_doc[di]
            overlap_count = len(matched_expanded)
            if overlap_count < 3 and len(matched_core) < 2:
                continue

            # Require at least one non-trivial/distinctive historical term (or title match on a choice)
            title_vocab = set(doc.tf_title)
            choice_title_hit = any(cs and cs <= title_vocab for cs in choice_term_sets if len(cs) <= 3)
            distinctive_hits = sum(
                1 for t in matched_expanded
                if self.idf_body.get(t, 0.0) >= distinctive_threshold or t in title_vocab
            )
            if distinctive_hits == 0 and not choice_title_hit:
                continue

            norm_bm25 = bm25_scores[di] / max_bm25
            doc_vec, doc_norm = self._doc_ngram_vec(di)
            dot = sum(val * doc_vec.get(g, 0.0) for g, val in q_vec.items())
            cosine = dot / (q_norm * doc_norm)

            stem_cov = sum(self.idf_body.get(t, 2.0) for t in matched_stem) / stem_idf_sum if core_stem_terms else 0.0
            core_cov = sum(self.idf_body.get(t, 2.0) for t in matched_core) / core_idf_sum
            best_choice_cov = max(
                (len(cs & doc_vocab) / max(1, len(cs)) for cs in choice_term_sets if cs),
                default=0.0,
            )
            # Direct stem + choice bridge: a passage naming BOTH the question target and a choice
            # is vastly stronger than one repeating a generic word like "kuşatma" or "savaş".
            distinct_stem_hit = any(self.idf_body.get(t, 0.0) >= 2.2 for t in matched_stem)
            distinct_choice_hit = any(
                (cs & doc_vocab) and max(self.idf_body.get(t, 0.0) for t in (cs & doc_vocab)) >= 2.5
                for cs in choice_term_sets
            )
            bridge_bonus = 0.14 if (distinct_stem_hit and distinct_choice_hit) else 0.0
            definition_bonus = 0.12 if (choice_title_hit or (best_choice_cov >= 0.8 and len(doc.body_tokens) <= 18)) else 0.0
            focused_cov = max(core_cov, 0.60 * stem_cov + 0.40 * best_choice_cov)
            entity_cov = len(entity_terms & doc_vocab) / max(1, len(entity_terms))

            # Penalize matching an unrelated era (e.g. an Inkilap/WWII page for an Ottoman XV-XVII query)
            period_adj = 0.0
            if explicit_centuries:
                if any(c in doc_vocab for c in explicit_centuries):
                    period_adj += 0.05
                else:
                    doc_centuries = set(re.findall(r"\b(\d{1,2})\.\s*(?:yüzyıl|yy)\b", _ROMAN_WORD_RE.sub(lambda m: _ROMAN_TO_ARABIC.get(m.group(1).lower(), m.group(1)), tr_fold(f"{doc.header_text} {doc.text}"))))
                    if doc_centuries and not (explicit_centuries & doc_centuries):
                        period_adj -= 0.14
            if "osmanlı" in tr_fold(f"{topic} {question}") and doc.source_id == "inkilap-12-aday-eba.pdf":
                if not any(w in q_folded for w in ("mondros", "sevr", "mücadele", "kurtuluş", "balkan", "trablusgarp", "dünya savaş", "saltanat", "meşrutiyet", "sened-i ittifak")):
                    period_adj -= 0.18

            book_bonus = 0.03 if not doc.is_summary else 0.015
            window_penalty = 0.03 if doc.is_window else 0.0

            hybrid = (
                0.35 * norm_bm25
                + 0.22 * min(1.0, cosine * 2.8)
                + 0.21 * min(1.0, focused_cov * 1.8)
                + 0.12 * entity_cov
                + bridge_bonus
                + definition_bonus
                + book_bonus
                + period_adj
                - window_penalty
            )
            scored_candidates.append((hybrid, di, overlap_count, focused_cov, distinctive_hits))

        scored_candidates.sort(key=lambda item: (-item[0], self.docs[item[1]].page, item[1]))
        if not scored_candidates:
            return []

        best_score, best_di, best_overlap, best_focused_cov, best_distinct = scored_candidates[0]
        # Precision guard: require meaningful lexical + distinctive term support (scaled cleanly across corpus sizes).
        matched_core_best = len(core_q_terms & (set(self.docs[best_di].tf_body) | set(self.docs[best_di].tf_title)))
        if (
            best_overlap < 3
            or matched_core_best < 2
            or best_distinct < 1
            or best_focused_cov < 0.14
            or best_score < 0.45
        ):
            return []

        selected: list[dict[str, Any]] = []
        used_keys: set[tuple[str, int]] = set()
        used_sources: set[str] = set()

        for idx, (score, di, overlap_count, _cov, _dist) in enumerate(scored_candidates):
            if idx > 0 and (score < max(0.45, best_score * 0.75) or overlap_count < 3):
                continue
            doc = self.docs[di]
            page_key = (doc.source_id, doc.page)
            # For complementary evidence, prefer either another page or another MEB source.
            if page_key in used_keys:
                continue
            # Avoid picking only a window when its component already appeared on that page.
            role = "primary" if not selected else ("contrast" if doc.source_id not in used_sources else "context")
            selected.append({
                "source_checksum": doc.source_checksum,
                "page": doc.page,
                "bbox": list(doc.bbox),
                "source_id": doc.source_id,
                "source_kind": "meb_textbook",
                "quote": doc.text[:1950],
                "role": role,
            })
            used_keys.add(page_key)
            used_sources.add(doc.source_id)
            if len(selected) >= max_evidence:
                break

        return selected
