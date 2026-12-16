"""Local, source-coordinate multi-book MEB history library reader.

Supports all available MEB history textbooks (9, 10, 11, 12 İnkılap, AYT Konu Özetleri)
with source-coordinate regions, Turkish TTS audio, unit jump navigation, and full-text search.
"""

from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path

import pymupdf
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response

from .demo_audio import resolve_demo_audio
from .history_speech import history_spoken_text
from .local_tts import LocalTtsUnavailable, synthesize_history_text

MEB_ROOT = Path(os.getenv("AYT_HISTORY_SOURCE_ROOT", "/private/meb"))

BOOKS: dict[str, dict] = {
    "tarih-9": {
        "id": "tarih-9",
        "grade": "9. Sınıf",
        "short_title": "9. Sınıf Tarih",
        "title": "Tarih 9. Sınıf Ders Kitabı (MEB)",
        "filename": "tarih-9sinif-ders-kitabi_20261006.pdf",
        "source_url": "https://tymm.meb.gov.tr/kitap/43/tarih-9.sinif-ders-kitabi",
        "book_type": "textbook",
        "default_page": 14,
        "summary": "Tarih bilimi, eski çağ uygarlıkları ve ilk Türk devletleri.",
    },
    "tarih-10": {
        "id": "tarih-10",
        "grade": "10. Sınıf",
        "short_title": "10. Sınıf Tarih",
        "title": "Tarih 10. Sınıf Ders Kitabı (MEB)",
        "filename": "tarih-10sinif-ders-kitabi_20261013.pdf",
        "source_url": "https://ogmmateryal.eba.gov.tr",
        "book_type": "textbook",
        "default_page": 14,
        "summary": "Anadolu'nun Türkleşmesi, Beylikler, Osmanlı'nın kuruluşu ve yükselmesi.",
    },
    "tarih-11": {
        "id": "tarih-11",
        "grade": "11. Sınıf",
        "short_title": "11. Sınıf Tarih",
        "title": "Tarih 11. Sınıf Ders Kitabı (MEB)",
        "filename": "tarih-11sinif-ders-kitabi_20260908.pdf",
        "source_url": "https://ogmmateryal.eba.gov.tr",
        "book_type": "textbook",
        "default_page": 14,
        "summary": "XVII–XIX. yüzyıl Osmanlı siyaseti, ıslahatlar, Tanzimat ve Meşrutiyet.",
    },
    "inkilap-12": {
        "id": "inkilap-12",
        "grade": "12. Sınıf",
        "short_title": "12. Sınıf İnkılap",
        "title": "T.C. İnkılap Tarihi ve Atatürkçülük 12. Sınıf (MEB)",
        "filename": "inkilap-12-aday-eba.pdf",
        "source_url": "https://ogmmateryal.eba.gov.tr",
        "book_type": "textbook",
        "default_page": 14,
        "summary": "XX. yüzyıl başlarında Osmanlı, Millî Mücadele, Atatürk ilkeleri ve inkılapları.",
    },
    "ayt-ozet": {
        "id": "ayt-ozet",
        "grade": "AYT Tekrar",
        "short_title": "AYT Konu Özetleri",
        "title": "AYT Tarih Konu Özetleri (MEB / OGM)",
        "filename": "ayt-konu-ozetleri.pdf",
        "source_url": "https://ogmmateryal.eba.gov.tr",
        "book_type": "summary",
        "default_page": 5,
        "summary": "Sınav öncesi hızlı tekrar için özet AYT Tarih konu notları.",
    },
}

DEFAULT_BOOK_ID = "tarih-9"
BOOK = MEB_ROOT / BOOKS[DEFAULT_BOOK_ID]["filename"]
TITLE = BOOKS[DEFAULT_BOOK_ID]["title"]
SOURCE_URL = BOOKS[DEFAULT_BOOK_ID]["source_url"]


def _local_development_only():
    if os.getenv("APP_ENV", "development") == "production":
        raise HTTPException(503, "Tarih kaynağı üretim erişimine açılmadı")


router = APIRouter(
    prefix="/v1/history",
    tags=["history"],
    dependencies=[Depends(_local_development_only)],
)


def _book_entry(book_id: str) -> tuple[dict, Path]:
    entry = BOOKS.get(book_id)
    if entry is None:
        raise HTTPException(404, "İstenen MEB tarih kitabı bulunamadı")
    path = MEB_ROOT / entry["filename"]
    if not path.is_file():
        raise HTTPException(503, f"{entry['title']} sunucuda bulunamadı")
    return entry, path


def _pdf(book_id: str = DEFAULT_BOOK_ID):
    _, path = _book_entry(book_id)
    return pymupdf.open(path)


def _box(value):
    return [round(float(number), 2) for number in value]


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("\xad", "")).strip()


def _fold_tr(value: str) -> str:
    return (
        (value or "")
        .replace("İ", "i")
        .replace("I", "ı")
        .casefold()
    )


def _join_lines(lines: list[str]) -> str:
    result = ""
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if result.endswith("\xad") or (result.endswith("-") and line[:1].islower()):
            result = result[:-1] + line
        else:
            result += (" " if result else "") + line
    return _clean(result)


def _union(rects):
    return _box(
        (
            min(r[0] for r in rects),
            min(r[1] for r in rects),
            max(r[2] for r in rects),
            max(r[3] for r in rects),
        )
    )


def _kind(text: str) -> str:
    if re.match(r"^Kaynak\s+[A-ZÇĞİÖŞÜ]$", text):
        return "source_label"
    if re.match(r"^\d+[.)]\s", text) or text.startswith("•"):
        return "question_or_instruction"
    if "Tarihsel bilginin üretim sürecine ilişkin tespitleriniz" in text:
        return "worksheet_label"
    if len(text) < 85 and (text.isupper() or "Ünite" in text or "ÜNİTE" in text):
        return "heading"
    if re.match(r"^.{2,35},\s*\d{4},\s*s\.", text):
        return "citation"
    return "paragraph"


def _text_regions(page):
    regions = []
    for block in page.get_text("dict")["blocks"]:
        if block["type"] != 0:
            continue
        groups = []
        current = []
        previous = None
        for line in block["lines"]:
            label = "".join(span["text"] for span in line["spans"])
            if not _clean(label):
                continue
            box = line["bbox"]
            split = previous and (
                abs(box[0] - previous[0]) > 65
                or box[1] - previous[3] > 24
                or bool(re.match(r"^\d+[.)]\s", label)) and bool(current)
            )
            if split and current:
                groups.append(current)
                current = []
            current.append((box, label))
            previous = box
        if current:
            groups.append(current)
        block_regions = []
        for group in groups:
            text = _join_lines([line for _, line in group])
            if not text:
                continue
            box = _union([box for box, _ in group])
            if box[1] > page.rect.height - 48 or box[3] < 40:
                continue
            region = {
                "kind": _kind(text),
                "bbox": box,
                "text": text,
                "spoken_text": text,
                "description": None,
                "description_status": "not_applicable",
                "caption_id": None,
            }
            regions.append(region)
            block_regions.append((region, group))
        for index in range(len(block_regions) - 1):
            first, first_lines = block_regions[index]
            second, _ = block_regions[index + 1]
            tail = first_lines[-1][1].rstrip()
            if first["kind"] == second["kind"] == "paragraph" and tail.endswith(("\xad", "-")):
                joined = _join_lines([tail, second["text"]])
                joined = (
                    first["text"][: -len(_clean(tail))] + joined
                    if len(_clean(tail)) < len(first["text"])
                    else joined
                )
                first["spoken_text"] = second["spoken_text"] = joined
    return regions


def _horizontal_overlap(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0]))


def _visual_regions(page, text_regions):
    visuals = []
    images = [block for block in page.get_text("dict")["blocks"] if block["type"] == 1]
    for image in images:
        box = _box(image["bbox"])
        if (box[2] - box[0]) < 42 or (box[3] - box[1]) < 42:
            continue
        candidates = []
        for region in text_regions:
            other = region["bbox"]
            overlap = _horizontal_overlap(box, other)
            if overlap < min(box[2] - box[0], other[2] - other[0]) * 0.4:
                continue
            distance = other[1] - box[3]
            if -5 <= distance <= 35 and len(region["text"]) < 500:
                candidates.append((distance, region))
        caption = min(candidates, key=lambda item: item[0])[1] if candidates else None
        visuals.append(
            {
                "kind": "visual",
                "bbox": box,
                "text": "",
                "spoken_text": caption["text"] if caption else "",
                "description": None,
                "description_status": "needs_review",
                "caption_id": None,
                "_caption": caption,
            }
        )
    return visuals


@lru_cache(maxsize=16)
def _book_page_texts(book_id: str) -> tuple[str, ...]:
    with _pdf(book_id) as pdf:
        return tuple(_clean(pdf[i].get_text("text")) for i in range(pdf.page_count))


@lru_cache(maxsize=16)
def _book_units(book_id: str) -> list[dict]:
    """Detect unit/chapter jump points automatically from PDF headings."""
    pages = _book_page_texts(book_id)
    units: list[dict] = []
    seen_nums: set[str] = set()
    for idx, text in enumerate(pages):
        page_num = idx + 1
        if page_num < 10 and book_id != "ayt-ozet":
            continue
        m = re.search(
            r"\b([1-9])\.\s*(?:ÜNİTE|Ünite|TEMA|Tema)\b\s*[:\-–]?\s*([A-ZÇĞİÖŞÜa-zçğıöşü0-9'’,\s]{3,65})",
            text,
        )
        if m:
            unit_no = m.group(1)
            if unit_no not in seen_nums:
                seen_nums.add(unit_no)
                subtitle = _clean(m.group(2)).split("  ")[0][:55].rstrip(".,;:")
                kind_lbl = "Tema" if "tema" in m.group(0).casefold() else "Ünite"
                units.append({"label": f"{unit_no}. {kind_lbl}: {subtitle}", "page": page_num})
    if not units and len(pages) >= 20:
        # Provide evenly spaced section landmarks when explicit ÜNİTE headers aren't present
        step = max(20, len(pages) // 6)
        for p in range(1, len(pages) + 1, step):
            snippet = pages[p - 1][:50].strip() or f"Sayfa {p}"
            units.append({"label": f"Sayfa {p} — {snippet}", "page": p})
    return units[:12]


@lru_cache(maxsize=256)
def _page_data(book_id: str, page_number: int):
    with _pdf(book_id) as pdf:
        if page_number < 1 or page_number > pdf.page_count:
            raise HTTPException(404, "Sayfa bulunamadı")
        page = pdf[page_number - 1]
        regions = _text_regions(page)
        regions.extend(_visual_regions(page, regions))
        for link in page.get_links():
            uri = link.get("uri")
            if not uri or not uri.startswith(("https://", "http://")):
                continue
            regions.append(
                {
                    "kind": "external_link",
                    "bbox": _box(link["from"]),
                    "text": uri,
                    "spoken_text": "Dış bağlantı: " + uri,
                    "description": None,
                    "description_status": "not_applicable",
                    "caption_id": None,
                }
            )
        for visual in (item for item in regions if item["kind"] == "visual"):
            for link in (item for item in regions if item["kind"] == "external_link"):
                a, b = visual["bbox"], link["bbox"]
                overlap = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
                if overlap > (a[2] - a[0]) * (a[3] - a[1]) * 0.7:
                    visual["kind"] = "qr_code"
                    visual["spoken_text"] = "Karekod. Bağlantı ayrıca seçilebilir."
                    visual["description_status"] = "not_applicable"
                    break
        regions.sort(key=lambda region: (region["bbox"][1], region["bbox"][0]))
        for index, region in enumerate(regions, 1):
            region["id"] = f"p{page_number}-r{index}"
            region["reading_order"] = index
        for region in regions:
            if region["kind"] in {"visual", "qr_code"}:
                caption = region.pop("_caption")
            if region["kind"] == "visual":
                if caption:
                    region["caption_id"] = caption["id"]
                    region["spoken_text"] = "Görsel. Alt yazı: " + caption["text"]
                else:
                    region["spoken_text"] = "Görsel. Doğrulanmış betimleme henüz yok."
            if region["kind"] in {"visual", "qr_code", "paragraph"}:
                nearby = [
                    item
                    for item in regions
                    if item["kind"] == "source_label"
                    and -10 <= region["bbox"][1] - item["bbox"][3] <= 30
                    and min(abs(region["bbox"][0] - item["bbox"][0]), abs(region["bbox"][2] - item["bbox"][0])) <= 35
                ]
                region["source_label_id"] = (
                    min(nearby, key=lambda item: abs(region["bbox"][1] - item["bbox"][3]))["id"]
                    if nearby
                    else None
                )
            region["spoken_text"] = history_spoken_text(region["spoken_text"])
        return {
            "book_id": book_id,
            "page": page_number,
            "width": round(page.rect.width, 2),
            "height": round(page.rect.height, 2),
            "regions": regions,
        }


def _book_metadata_payload(book_id: str) -> dict:
    entry, _ = _book_entry(book_id)
    with _pdf(book_id) as pdf:
        page_count = pdf.page_count
    return {
        "id": entry["id"],
        "grade": entry["grade"],
        "short_title": entry["short_title"],
        "title": entry["title"],
        "summary": entry["summary"],
        "page_count": page_count,
        "default_page": min(entry["default_page"], page_count),
        "source_url": entry["source_url"],
        "book_type": entry["book_type"],
        "units": _book_units(book_id),
        "notice": "MEB kitabından yerel çalışma kopyası. Otomatik görsel betimlemesi doğrulanmadan sunulmaz.",
    }


@router.get("/books")
def list_books():
    available = []
    for book_id, entry in BOOKS.items():
        if (MEB_ROOT / entry["filename"]).is_file():
            available.append(_book_metadata_payload(book_id))
    return {"books": available}


@router.get("/books/{book_id}")
def book_detail(book_id: str):
    return _book_metadata_payload(book_id)


@router.get("/books/{book_id}/pages/{page_number}")
def book_page_regions(book_id: str, page_number: int):
    return _page_data(book_id, page_number)


@router.get("/books/{book_id}/pages/{page_number}/regions/{region_id}/audio")
def book_region_audio(book_id: str, page_number: int, region_id: str):
    """Read only source-derived text; never synthesize a client-supplied string."""
    _, book_path = _book_entry(book_id)
    region = next((item for item in _page_data(book_id, page_number)["regions"] if item["id"] == region_id), None)
    if region is None or not region["spoken_text"] or region["kind"] == "external_link":
        raise HTTPException(404, "Okunabilir kaynak bölümü bulunamadı")
    try:
        spoken = history_spoken_text(region["spoken_text"])
        audio = resolve_demo_audio(f"history:{book_id}", region_id, spoken, book_path) or synthesize_history_text(spoken)
    except LocalTtsUnavailable:
        raise HTTPException(503, "Yerel Türkçe ses motoru kullanılamıyor") from None
    return Response(
        audio,
        media_type="audio/wav",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )


@router.get("/books/{book_id}/pages/{page_number}/image")
def book_page_image(book_id: str, page_number: int):
    with _pdf(book_id) as pdf:
        if page_number < 1 or page_number > pdf.page_count:
            raise HTTPException(404, "Sayfa bulunamadı")
        pixmap = pdf[page_number - 1].get_pixmap(matrix=pymupdf.Matrix(1.35, 1.35), alpha=False)
        return Response(
            pixmap.tobytes("png"),
            media_type="image/png",
            headers={"Cache-Control": "private, max-age=3600"},
        )


@router.get("/books/{book_id}/search")
def search_book(
    book_id: str,
    q: str = Query(..., min_length=2, max_length=100),
    limit: int = Query(12, ge=1, le=30),
):
    _book_entry(book_id)
    needle = _fold_tr(_clean(q))
    if len(needle) < 2:
        raise HTTPException(400, "En az 2 karakterlik arama terimi girin")
    pages = _book_page_texts(book_id)
    hits = []
    for idx, text in enumerate(pages):
        folded = _fold_tr(text)
        pos = folded.find(needle)
        if pos == -1:
            continue
        start = max(0, pos - 70)
        end = min(len(text), pos + len(needle) + 110)
        snippet = ("…" if start > 0 else "") + text[start:end].strip() + ("…" if end < len(text) else "")
        hits.append(
            {
                "page": idx + 1,
                "match_count": folded.count(needle),
                "snippet": snippet,
            }
        )
        if len(hits) >= limit:
            break
    return {"book_id": book_id, "query": q, "total_shown": len(hits), "results": hits}


# Legacy aliases for 9th-grade default routes
@router.get("/book")
def book_metadata():
    return _book_metadata_payload(DEFAULT_BOOK_ID)


@router.get("/pages/{page_number}")
def page_regions(page_number: int):
    return _page_data(DEFAULT_BOOK_ID, page_number)


@router.get("/pages/{page_number}/regions/{region_id}/audio")
def region_audio(page_number: int, region_id: str):
    return book_region_audio(DEFAULT_BOOK_ID, page_number, region_id)


@router.get("/pages/{page_number}/image")
def page_image(page_number: int):
    return book_page_image(DEFAULT_BOOK_ID, page_number)
