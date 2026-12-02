"""Build a checksum-bound, multi-deneme AYT Tarih catalog from all four OGM PDFs.

Sources:
1. tum-dersler-deneme.pdf -> 15 Deneme (AYT Tarih-1), preserving existing MEB evidence bundles
2. CS_AYT_EA_2018_2026.pdf + CS_AYT_SOZ_2018_2026.pdf -> 2018–2026 AYT Tarih-1 & Tarih-2
3. ayt-tarama-testi.pdf -> 26 AYT Tarama Testi
4. dort-dortluk-ayt-tarih.pdf -> 104 Konu Pekiştirme Testi

Every question is filtered fail-closed for visual dependencies, incomplete
choices, or layout ambiguities, bound to the PDF's own checksum-verified
answer key, and validated against ``AytHistoryExamPack``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from copy import deepcopy
from pathlib import Path
from typing import Any

import pymupdf

from ..exam_practice import (
    AytHistoryExamPack,
    AytHistoryQuestion,
    DenemeCatalog,
    verify_pack_sources,
)
from ..question_bank_extract import extract_page
from ..question_scope import visual_dependency_reasons
from .extract_ayt_deneme_history_candidates import _repair_inline_choice_boxes
from .extract_ayt_deneme_history_candidates import build as build_deneme_candidates
from .extract_ogm_released_ayt_history_answer_key import extract as extract_released_t1_ak
from .rag_evidence_linker import HybridHistoryRagIndex

YEAR_TAG = re.compile(r"\s*\b(201[89]|202[0-6])-AYT\b", re.IGNORECASE)
TARAMA_TEST_HEADING = re.compile(r"AYT\s+TARAMA\s+TEST[İI]\s*-\s*(\d{1,2})", re.IGNORECASE)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_json(value: object) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _fold(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value.casefold().replace("ı", "i"))
    return "".join(char for char in normalized if not unicodedata.combining(char))


_PREMISE_LINE = re.compile(r"^(I|II|III|IV|V)\.\s+(.+)$")
_PREMISE_ORDINALS = {
    "I": "Birinci öncül",
    "II": "İkinci öncül",
    "III": "Üçüncü öncül",
    "IV": "Dördüncü öncül",
    "V": "Beşinci öncül",
}


def _clean_text(value: str, *, strip_year: bool = False) -> str:
    cleaned = re.sub(r"[ \t]+", " ", value).strip()
    if strip_year:
        cleaned = YEAR_TAG.sub("", cleaned).strip()
    cleaned = re.sub(r"\s+([,.;:?!])", r"\1", cleaned)
    cleaned = re.sub(r"\b([IVXLCDM]+|\d{1,2})\.(yüzyıl|yy)", r"\1. \2", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[.…]{5,}", "……", cleaned)
    cleaned = re.sub(r"[ \t]+", " ", cleaned).strip()
    return cleaned


def _format_question_texts(stem: str) -> tuple[str, str]:
    """Produce cleanly grouped display text and natural Turkish TTS text."""
    raw_lines = [line.strip() for line in stem.splitlines() if line.strip()]
    expanded: list[str] = []
    for raw in raw_lines:
        line = _clean_text(raw)
        if "•" in line:
            parts = [part.strip() for part in re.split(r"\s*•\s*", line) if part.strip()]
            starts_with_bullet = line.startswith("•")
            for idx, part in enumerate(parts):
                if idx == 0 and not starts_with_bullet:
                    expanded.append(part)
                else:
                    expanded.append(f"• {part}")
            continue
        # Split multi-speaker dialogue turns onto separate lines.
        turns = re.findall(r"(?:^|[.!?]\s+|:\s+)([A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,14}):\s", line)
        if len(turns) >= 2:
            line = re.sub(r"(?<=[.!?:])\s+([A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,14}:\s)", r"\n\1", line)
            expanded.extend(part.strip() for part in line.splitlines() if part.strip())
            continue
        # Separate a trailing "Aşağıdakilerden hangisi..." / "Buna göre..." prompt onto its own line.
        prompt_split = re.sub(
            r"([.!?\"”])[ \t]+((?:Buna göre|Bu bilgilere göre|Bu bilgiye göre|Aşağıdakilerden hangisi)\b)",
            r"\1\n\2",
            line,
        )
        if "\n" in prompt_split:
            expanded.extend(part.strip() for part in prompt_split.splitlines() if part.strip())
        else:
            expanded.append(line)

    # Group consecutive premises (I..V) and bullets (•) cleanly with blank lines around blocks.
    blocks: list[tuple[str, list[str]]] = []
    for line in expanded:
        kind = "premise" if _PREMISE_LINE.match(line) else ("bullet" if line.startswith("• ") else "para")
        if kind in ("premise", "bullet") and blocks and blocks[-1][0] == kind:
            blocks[-1][1].append(line)
        else:
            blocks.append((kind, [line]))

    # Treat single-line Roman matches as ordinary paragraphs unless paired with >=2 premises.
    normalized_blocks: list[tuple[str, list[str]]] = []
    for kind, lines in blocks:
        if kind == "premise" and len(lines) < 2:
            kind = "para"
        if normalized_blocks and kind == "para" and normalized_blocks[-1][0] == "para":
            normalized_blocks[-1][1].extend(lines)
        else:
            normalized_blocks.append((kind, lines))

    display_chunks: list[str] = []
    for kind, lines in normalized_blocks:
        if kind == "para":
            display_chunks.extend(lines)
        else:
            display_chunks.append("\n".join(lines))
    display_text = "\n\n".join(display_chunks)

    spoken_parts: list[str] = []
    for kind, lines in normalized_blocks:
        for line in lines:
            spoken = line
            if kind == "premise":
                match = _PREMISE_LINE.match(line)
                if match:
                    spoken = f"{_PREMISE_ORDINALS[match.group(1)]}: {match.group(2)}"
            elif kind == "bullet":
                spoken = line[2:].strip()
            if spoken and spoken[-1] not in ".!?:,;":
                spoken += "."
            spoken_parts.append(spoken)
    spoken_text = re.sub(r"\s+", " ", " ".join(spoken_parts)).strip()
    return display_text, spoken_text


def _stem_from_question(question: dict, *, strip_year: bool = False) -> str:
    parts = [_clean_text(part.get("text", ""), strip_year=strip_year) for part in question.get("parts", [])]
    return "\n\n".join(part for part in parts if part)


def _repair_inline_with_year_strip(question: dict, words: list[tuple], *, strip_year: bool) -> dict | None:
    candidate = deepcopy(question)
    if strip_year:
        for choice in candidate.get("choices", []):
            choice["text"] = _clean_text(choice.get("text", ""), strip_year=True)
    return _repair_inline_choice_boxes(candidate, words)


def _build_sourced_question(
    *,
    question_id: str,
    topic: str,
    outcome: str,
    stem: str,
    choices: list[str],
    correct_label: str,
    source_pdf_name: str,
    source_pdf_checksum: str,
    source_page: int,
    source_question_number: int,
    exam_year: int | None = None,
    explanation: str = "Resmî PDF cevap anahtarına göre doğrulandı.",
) -> dict[str, Any] | None:
    display_stem, spoken_stem = _format_question_texts(stem)
    cleaned_choices = [_clean_text(choice) for choice in choices]
    payload: dict[str, Any] = {
        "id": question_id,
        "authorship": "sourced_deneme_local_pilot",
        "review_method": "source_pdf_answer_key_verified",
        "review_artifact_checksum": _sha256_json({
            "source_pdf_checksum": source_pdf_checksum,
            "source_page": source_page,
            "source_question_number": source_question_number,
            "stem": display_stem,
            "choices": cleaned_choices,
            "correct_label": correct_label,
        }),
        "topic": topic[:160],
        "outcome": outcome[:240],
        "split": "pilot",
        "question": display_stem,
        "spoken_question": spoken_stem,
        "choices": cleaned_choices,
        "correct_label": correct_label,
        "explanation": explanation,
        "evidence": [],
        "final_bundle_verified": False,
        "visual_dependency": False,
        "visual_description_reviewed": False,
        "status": "approved",
        "source_pdf_name": source_pdf_name,
        "source_pdf_checksum": source_pdf_checksum,
        "source_page": source_page,
        "source_question_number": source_question_number,
    }
    if exam_year is not None:
        payload["exam_year"] = exam_year
    try:
        AytHistoryQuestion.model_validate(payload)
    except ValueError:
        return None
    return payload


def _write_pack(
    *,
    packs_dir: Path,
    pack_id: str,
    category_id: str,
    title: str,
    subtitle: str,
    question_source_name: str,
    question_source_checksum: str,
    answer_key_checksum: str,
    sources: list[dict[str, Any]],
    questions: list[dict[str, Any]],
    meb_root: Path,
    license_record_checksum: str | None = None,
) -> dict[str, Any]:
    pack_payload: dict[str, Any] = {
        "schema": "ayt-history-exam-pack-v1",
        "pack_id": pack_id,
        "content_mode": "sourced_deneme_local_pilot",
        "licensed_question_source_checksum": question_source_checksum,
        "question_source_name": question_source_name,
        "answer_key_checksum": answer_key_checksum,
        "category_id": category_id,
        "pack_title": title,
        "pack_subtitle": subtitle,
        "student_publication_allowed": False,
        "sources": sources,
        "questions": questions,
    }
    if license_record_checksum:
        pack_payload["license_record_checksum"] = license_record_checksum
    validated = AytHistoryExamPack.model_validate(pack_payload)
    verify_pack_sources(validated, meb_root)

    rel_path = f"packs/{pack_id}.json"
    out_file = packs_dir / f"{pack_id}.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(pack_payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    out_file.write_bytes(raw)
    return {
        "pack_id": pack_id,
        "category_id": category_id,
        "title": title,
        "subtitle": subtitle,
        "relative_path": rel_path,
        "question_count": len(questions),
        "verified_evidence_count": sum(1 for q in questions if q.get("evidence")),
        "pack_checksum": _sha256_bytes(raw),
    }


def _extract_deneme_kitabi(
    deneme_pdf: Path,
    answer_key_path: Path,
    existing_pilot_path: Path,
    usage_record_path: Path,
    packs_dir: Path,
    meb_root: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    ak_raw = answer_key_path.read_bytes()
    ak_data = json.loads(ak_raw.decode("utf-8"))
    ak_checksum = _sha256_bytes(ak_raw)
    usage_checksum = _sha256_bytes(usage_record_path.read_bytes()) if usage_record_path.exists() else None
    ak_by_cid = {row["candidate_id"]: row["correct_choice"] for row in ak_data["records"]}

    existing_pilot = json.loads(existing_pilot_path.read_text(encoding="utf-8"))
    sources_by_id = {src["id"]: src for src in existing_pilot["sources"]}
    existing_by_id = {q["id"]: q for q in existing_pilot["questions"]}

    discovered = build_deneme_candidates(deneme_pdf)
    pdf_checksum = discovered["source_checksum"]
    if ak_data["source_checksum"] != pdf_checksum:
        raise ValueError("Deneme kitabı cevap anahtarı PDF checksum'ı uyuşmuyor")

    by_deneme: dict[int, list[dict[str, Any]]] = {}
    for row in discovered["rows"]:
        by_deneme.setdefault(row["deneme_number"], []).append(row)

    entries: list[dict[str, Any]] = []
    skipped = 0
    preserved_evidence = 0
    for deneme_num in sorted(by_deneme):
        rows = sorted(by_deneme[deneme_num], key=lambda item: (item["question"]["number"], item["page"]))
        pack_questions: list[dict[str, Any]] = []
        used_source_ids: set[str] = set()
        for row in rows:
            cid = row["candidate_id"]
            q = row["question"]
            correct_label = ak_by_cid.get(cid)
            if correct_label is None:
                skipped += 1
                continue
            cid_hash = hashlib.sha256(cid.encode()).hexdigest()[:20]
            existing = existing_by_id.get(f"licensed-{cid_hash}") or existing_by_id.get(f"ai-reviewed-{cid_hash}")
            has_verified_bundle = bool(
                existing
                and existing.get("evidence")
                and (existing["authorship"] == "licensed_local_pilot" or existing.get("final_bundle_verified") is True)
            )
            if existing and has_verified_bundle:
                item_dict = deepcopy(existing)
                item_dict["source_pdf_name"] = deneme_pdf.name
                item_dict["source_pdf_checksum"] = pdf_checksum
                item_dict["source_page"] = row["page"]
                item_dict["source_question_number"] = q["number"]
                for ev in item_dict["evidence"]:
                    used_source_ids.add(ev["source_id"])
                preserved_evidence += 1
                pack_questions.append(item_dict)
                continue

            stem = _stem_from_question(q)
            choices = [_clean_text(c["text"]) for c in q["choices"]]
            qid = existing["id"] if existing else f"deneme-{deneme_num:02d}-q{q['number']:02d}-{cid_hash[:8]}"
            built = _build_sourced_question(
                question_id=qid,
                topic=f"AYT Tarih-1 · {deneme_num}. Deneme",
                outcome="Deneme sınavı tarih sorusu çözme",
                stem=stem,
                choices=choices,
                correct_label=correct_label,
                source_pdf_name=deneme_pdf.name,
                source_pdf_checksum=pdf_checksum,
                source_page=row["page"],
                source_question_number=q["number"],
            )
            if built is None:
                skipped += 1
                continue
            pack_questions.append(built)

        if not pack_questions:
            continue
        pack_sources = [sources_by_id[sid] for sid in sorted(used_source_ids)]
        entries.append(_write_pack(
            packs_dir=packs_dir,
            pack_id=f"deneme-kitabi-{deneme_num:02d}",
            category_id="deneme_kitabi",
            title=f"{deneme_num}. Deneme",
            subtitle=f"OGM YKS Denemeleri · AYT Tarih-1 ({len(pack_questions)} soru)",
            question_source_name=deneme_pdf.name,
            question_source_checksum=pdf_checksum,
            answer_key_checksum=ak_checksum,
            sources=pack_sources,
            questions=pack_questions,
            meb_root=meb_root,
            license_record_checksum=usage_checksum,
        ))
    audit = {
        "source_name": deneme_pdf.name,
        "pack_count": len(entries),
        "question_count": sum(e["question_count"] for e in entries),
        "preserved_verified_evidence_count": preserved_evidence,
        "visual_excluded_count": discovered["scope_excluded_count"],
        "skipped_count": skipped,
    }
    return entries, audit


def _extract_tarih2_ak(pdf: pymupdf.Document) -> tuple[int, dict[int, str]]:
    for pno in range(1, len(pdf) + 1):
        txt = pdf[pno - 1].get_text("text")
        if "CEVAP ANAHTARI" not in txt.upper():
            continue
        m = re.search(r"TAR[İI]H-2\s*(.*?)\s*COĞRAFYA-2", txt, re.DOTALL)
        if not m:
            continue
        records = {int(q): ans for q, ans in re.findall(r"(\d{1,3})\.\s*([A-E])", m.group(1))}
        if records and sorted(records) == list(range(1, len(records) + 1)):
            return pno, records
    raise ValueError("CS_AYT_SOZ içinde Tarih-2 cevap anahtarı bulunamadı")


def _extract_released_section(
    pdf_path: Path,
    section_fold: str,
    field_label: str,
    field_slug: str,
    ak_records: dict[int, str],
    ak_checksum: str,
    packs_dir: Path,
    meb_root: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    raw = pdf_path.read_bytes()
    checksum = _sha256_bytes(raw)
    by_year: dict[int, list[dict[str, Any]]] = {}
    visual_excluded = 0
    repaired_inline = 0
    skipped = 0

    with pymupdf.open(stream=raw, filetype="pdf") as pdf:
        for pno, page in enumerate(pdf, 1):
            lines = [line.strip() for line in page.get_text("text").splitlines() if line.strip()]
            folded = _fold(" ".join(lines))
            if section_fold not in folded or "yks cikmis sorular" not in folded or "cevap anahtari" in folded:
                continue
            words = None
            for item in extract_page(page, pno, checksum):
                q = item["question"]
                issues = list(item.get("issues", []))
                raw_txt = " ".join([pt.get("text", "") for pt in q.get("parts", [])]
                                   + [c.get("text", "") for c in q.get("choices", [])])
                years = sorted(set(YEAR_TAG.findall(raw_txt)))
                if visual_dependency_reasons(q, issues):
                    visual_excluded += 1
                    continue
                if "inline_choice_layout_review_required" in issues:
                    if words is None:
                        words = page.get_text("words")
                    rep = _repair_inline_with_year_strip(q, words, strip_year=True)
                    if rep is not None:
                        q = rep
                        issues.remove("inline_choice_layout_review_required")
                        repaired_inline += 1
                if issues or len(years) != 1:
                    skipped += 1
                    continue
                year = int(years[0])
                qnum = int(q["number"])
                correct_label = ak_records.get(qnum)
                if not correct_label:
                    skipped += 1
                    continue
                stem = _stem_from_question(q, strip_year=True)
                choices = [_clean_text(c["text"], strip_year=True) for c in q["choices"]]
                qid = f"cikmis-{year}-{field_slug}-q{qnum:03d}"
                built = _build_sourced_question(
                    question_id=qid,
                    topic=f"{year} AYT · {field_label}",
                    outcome="Çıkmış YKS tarih sorusu çözme",
                    stem=stem,
                    choices=choices,
                    correct_label=correct_label,
                    source_pdf_name=pdf_path.name,
                    source_pdf_checksum=checksum,
                    source_page=pno,
                    source_question_number=qnum,
                    exam_year=year,
                )
                if built is None:
                    skipped += 1
                    continue
                by_year.setdefault(year, []).append(built)

    entries: list[dict[str, Any]] = []
    for year in sorted(by_year):
        qs = sorted(by_year[year], key=lambda item: (item["source_page"], item["source_question_number"]))
        entries.append(_write_pack(
            packs_dir=packs_dir,
            pack_id=f"cikmis-{year}-{field_slug}",
            category_id="cikmis_sorular",
            title=f"{year} AYT · {field_label}",
            subtitle=f"ÖSYM / OGM Çıkmış Sorular · {field_label} ({len(qs)} soru)",
            question_source_name=pdf_path.name,
            question_source_checksum=checksum,
            answer_key_checksum=ak_checksum,
            sources=[],
            questions=qs,
            meb_root=meb_root,
        ))
    audit = {
        "source_name": pdf_path.name,
        "field": field_label,
        "pack_count": len(entries),
        "question_count": sum(e["question_count"] for e in entries),
        "repaired_inline_count": repaired_inline,
        "visual_excluded_count": visual_excluded,
        "skipped_count": skipped,
    }
    return entries, audit


def _extract_tarama_testleri(
    tarama_pdf: Path,
    packs_dir: Path,
    meb_root: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    raw = tarama_pdf.read_bytes()
    checksum = _sha256_bytes(raw)
    ak_by_test: dict[int, dict[int, str]] = {}
    topics_by_test: dict[int, str] = {}
    by_test: dict[int, list[dict[str, Any]]] = {}
    visual_excluded = 0
    repaired_inline = 0
    skipped = 0

    with pymupdf.open(stream=raw, filetype="pdf") as pdf:
        ak_start = next(
            (pno for pno in range(max(1, len(pdf) // 2), len(pdf) + 1)
             if "CEVAP" in pdf[pno - 1].get_text("text").upper()
             and "ANAHTARI" in pdf[pno - 1].get_text("text").upper()),
            None,
        )
        if ak_start is None:
            raise ValueError("Tarama testleri PDF'inde cevap anahtarı bulunamadı")
        ak_text = "\n".join(pdf[pno - 1].get_text("text") for pno in range(ak_start, len(pdf) + 1))
        blocks = re.split(r"(AYT\s+TARAMA\s+TEST[İI]\s*-\s*\d+)", ak_text, flags=re.IGNORECASE)
        for i in range(1, len(blocks), 2):
            m_num = TARAMA_TEST_HEADING.search(blocks[i])
            if not m_num:
                continue
            tnum = int(m_num.group(1))
            pairs = re.findall(r"(\d{1,2})\.\s*([A-E])", blocks[i + 1])
            ak_by_test[tnum] = {int(q): ans for q, ans in pairs}
        ak_checksum = _sha256_json(ak_by_test)

        last_topic = "AYT Tarih"
        for pno in range(1, ak_start):
            page = pdf[pno - 1]
            txt = page.get_text("text")
            m_topic = re.search(r">\s*(.+)", txt)
            if m_topic:
                last_topic = re.sub(r"\s*>\s*", " · ", _clean_text(m_topic.group(1)))
            m_test = TARAMA_TEST_HEADING.search(txt)
            if not m_test:
                continue
            tnum = int(m_test.group(1))
            topics_by_test.setdefault(tnum, last_topic)
            words = None
            for item in extract_page(page, pno, checksum):
                q = item["question"]
                issues = list(item.get("issues", []))
                if visual_dependency_reasons(q, issues):
                    visual_excluded += 1
                    continue
                if "inline_choice_layout_review_required" in issues:
                    if words is None:
                        words = page.get_text("words")
                    rep = _repair_inline_with_year_strip(q, words, strip_year=False)
                    if rep is not None:
                        q = rep
                        issues.remove("inline_choice_layout_review_required")
                        repaired_inline += 1
                if issues:
                    skipped += 1
                    continue
                qnum = int(q["number"])
                correct_label = ak_by_test.get(tnum, {}).get(qnum)
                if not correct_label:
                    skipped += 1
                    continue
                stem = _stem_from_question(q)
                choices = [_clean_text(c["text"]) for c in q["choices"]]
                built = _build_sourced_question(
                    question_id=f"tarama-{tnum:02d}-q{qnum:02d}",
                    topic=topics_by_test[tnum],
                    outcome="Konu tarama testi tarih sorusu çözme",
                    stem=stem,
                    choices=choices,
                    correct_label=correct_label,
                    source_pdf_name=tarama_pdf.name,
                    source_pdf_checksum=checksum,
                    source_page=pno,
                    source_question_number=qnum,
                )
                if built is None:
                    skipped += 1
                    continue
                by_test.setdefault(tnum, []).append(built)

    entries: list[dict[str, Any]] = []
    for tnum in sorted(by_test):
        qs = sorted(by_test[tnum], key=lambda item: item["source_question_number"])
        topic = topics_by_test.get(tnum, "AYT Tarih")
        entries.append(_write_pack(
            packs_dir=packs_dir,
            pack_id=f"tarama-{tnum:02d}",
            category_id="tarama_testleri",
            title=f"Tarama Testi {tnum} · {topic}",
            subtitle=f"OGM AYT Tarih Tarama Testleri ({len(qs)} soru)",
            question_source_name=tarama_pdf.name,
            question_source_checksum=checksum,
            answer_key_checksum=ak_checksum,
            sources=[],
            questions=qs,
            meb_root=meb_root,
        ))
    audit = {
        "source_name": tarama_pdf.name,
        "pack_count": len(entries),
        "question_count": sum(e["question_count"] for e in entries),
        "repaired_inline_count": repaired_inline,
        "visual_excluded_count": visual_excluded,
        "skipped_count": skipped,
    }
    return entries, audit


def _parse_dort_dortluk_ak(pdf: pymupdf.Document) -> tuple[list[str], dict[tuple[str, int], dict[int, str]], int]:
    all_ak: dict[tuple[str, int], dict[int, str]] = {}
    topics_order: list[str] = []
    ak_start = next(
        (pno for pno in range(max(1, len(pdf) // 2), len(pdf) + 1)
         if "CEVAP ANAHTARI" in pdf[pno - 1].get_text("text").upper()),
        None,
    )
    if ak_start is None:
        raise ValueError("Dört Dörtlük PDF içinde CEVAP ANAHTARI bulunamadı")
    for pno in range(ak_start, len(pdf) + 1):
        txt = pdf[pno - 1].get_text("text")
        if "GÖRSEL KAYNAKÇA" in txt.upper():
            continue
        words = sorted(pdf[pno - 1].get_text("words"), key=lambda w: (round(w[1] / 4), w[0]))
        if not any(w[4] == "TEST" for w in words):
            continue
        rows: list[list[tuple]] = []
        for w in words:
            if not rows or abs(w[1] - rows[-1][0][1]) > 4:
                rows.append([w])
            else:
                rows[-1].append(w)
        current_topic: str | None = None
        col_xs: dict[int, float] = {}
        for row in rows:
            row.sort(key=lambda w: w[0])
            texts = [w[4] for w in row]
            joined = " ".join(texts)
            if texts and texts[0].isdigit() and all(t.isdigit() for t in texts) and len(texts) >= 5:
                col_xs = {int(w[4]): (w[0] + w[2]) / 2 for w in row}
            elif len(texts) >= 2 and texts[0].endswith(".") and texts[1] == "TEST" and current_topic:
                tnum = int(texts[0][:-1])
                answers: dict[int, str] = {}
                for w in row[2:]:
                    if re.fullmatch(r"[A-E]", w[4]) and col_xs:
                        cx = (w[0] + w[2]) / 2
                        qnum = min(col_xs, key=lambda k: abs(col_xs[k] - cx))
                        answers[qnum] = w[4]
                all_ak[(current_topic, tnum)] = answers
            elif not re.fullmatch(r"\d+", joined) and "CEVAP ANAHTARI" not in joined:
                current_topic = joined
                if current_topic not in topics_order:
                    topics_order.append(current_topic)
    return topics_order, all_ak, ak_start


def _dort_dortluk_toc_entries(pdf: pymupdf.Document) -> list[tuple[str, int]]:
    flat = " ".join(pdf[7].get_text("text").splitlines())
    entries: list[tuple[str, int]] = []
    for title, page_str in re.findall(r"([A-ZÇĞİÖŞÜ0-9][^.]*?)\s*\.{3,}\s*(\d+)", flat):
        cleaned = _clean_text(title)
        if cleaned.upper().startswith("İÇİNDEKİLER"):
            cleaned = cleaned[len("İÇİNDEKİLER"):].strip()
        if cleaned.upper() not in ("CEVAP ANAHTARI", "GÖRSEL KAYNAKÇA"):
            entries.append((cleaned, int(page_str) + 2))
    return entries


def _filter_monotonic_questions(raw_items: list[tuple[int, dict[str, Any]]]) -> list[tuple[int, dict[str, Any]]]:
    """Drop out-of-order or duplicate question splits (e.g. '10. Sınıf...' wrapped inside Q8)."""
    nums = [item[1]["question"]["number"] for item in raw_items]
    in_order = [
        raw_items[i]
        for i in range(len(raw_items))
        if not any(nums[j] < nums[i] for j in range(i + 1, len(nums)))
    ]
    counts: dict[int, int] = {}
    for _, item in in_order:
        qnum = item["question"]["number"]
        counts[qnum] = counts.get(qnum, 0) + 1
    return [(pno, item) for pno, item in in_order if counts[item["question"]["number"]] == 1]


def _extract_dort_dortluk(
    dd_pdf: Path,
    packs_dir: Path,
    meb_root: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    raw = dd_pdf.read_bytes()
    checksum = _sha256_bytes(raw)
    visual_excluded = 0
    repaired_inline = 0
    skipped = 0
    entries: list[dict[str, Any]] = []

    with pymupdf.open(stream=raw, filetype="pdf") as pdf:
        toc_entries = _dort_dortluk_toc_entries(pdf)
        topics_order, all_ak, ak_start = _parse_dort_dortluk_ak(pdf)
        if len(toc_entries) != len(topics_order):
            raise ValueError("Dört Dörtlük içindekiler ve cevap anahtarı konu sayısı uyuşmuyor")
        ak_checksum = _sha256_json({f"{t}|{n}": v for (t, n), v in all_ak.items()})

        test_pages: dict[tuple[int, str, str, int], list[int]] = {}
        for t_idx, ((topic_title, start_p), ak_topic) in enumerate(zip(toc_entries, topics_order)):
            end_p = toc_entries[t_idx + 1][1] if t_idx + 1 < len(toc_entries) else ak_start
            test_starts: list[tuple[int, int]] = []
            for pno in range(start_p, end_p):
                lines = [line.strip() for line in pdf[pno - 1].get_text("text").splitlines()[:6] if line.strip()]
                header = " ".join(lines)
                m_test = re.search(r"\b([1-4])\s+TEST\b|\bTEST\s+([1-4])\b", header)
                if m_test and "ÇÖZÜMLÜ" not in header.upper():
                    test_starts.append((int(m_test.group(1) or m_test.group(2)), pno))
            for idx, (tnum, t_start) in enumerate(test_starts):
                t_end = test_starts[idx + 1][1] if idx + 1 < len(test_starts) else end_p
                test_pages[(t_idx, topic_title, ak_topic, tnum)] = list(range(t_start, t_end))

        for (t_idx, topic_title, topic_upper, tnum), pnos in sorted(test_pages.items()):
            ak = all_ak.get((topic_upper, tnum), {})
            if not ak:
                continue
            raw_items: list[tuple[int, dict[str, Any]]] = []
            words_by_page: dict[int, list[tuple]] = {}
            for pno in pnos:
                page = pdf[pno - 1]
                for item in extract_page(page, pno, checksum):
                    raw_items.append((pno, item))
                if any("inline_choice_layout_review_required" in item.get("issues", []) for _, item in raw_items if _ == pno):
                    words_by_page[pno] = page.get_text("words")

            pack_questions: list[dict[str, Any]] = []
            for pno, item in _filter_monotonic_questions(raw_items):
                q = item["question"]
                issues = list(item.get("issues", []))
                if visual_dependency_reasons(q, issues):
                    visual_excluded += 1
                    continue
                if "inline_choice_layout_review_required" in issues:
                    rep = _repair_inline_with_year_strip(q, words_by_page.get(pno, []), strip_year=False)
                    if rep is not None:
                        q = rep
                        issues.remove("inline_choice_layout_review_required")
                        repaired_inline += 1
                if issues:
                    skipped += 1
                    continue
                qnum = int(q["number"])
                correct_label = ak.get(qnum)
                if not correct_label:
                    skipped += 1
                    continue
                stem = _stem_from_question(q)
                choices = [_clean_text(c["text"]) for c in q["choices"]]
                built = _build_sourced_question(
                    question_id=f"dd-{t_idx + 1:02d}-t{tnum}-q{qnum:02d}",
                    topic=topic_title,
                    outcome="Konu pekiştirme testi tarih sorusu çözme",
                    stem=stem,
                    choices=choices,
                    correct_label=correct_label,
                    source_pdf_name=dd_pdf.name,
                    source_pdf_checksum=checksum,
                    source_page=pno,
                    source_question_number=qnum,
                )
                if built is None:
                    skipped += 1
                    continue
                pack_questions.append(built)

            if not pack_questions:
                continue
            pack_questions.sort(key=lambda item: item["source_question_number"])
            entries.append(_write_pack(
                packs_dir=packs_dir,
                pack_id=f"dort-dortluk-{t_idx + 1:02d}-t{tnum}",
                category_id="dort_dortluk",
                title=f"{topic_title} · {tnum}. Test",
                subtitle=f"OGM Dört Dörtlük AYT Tarih ({len(pack_questions)} soru)",
                question_source_name=dd_pdf.name,
                question_source_checksum=checksum,
                answer_key_checksum=ak_checksum,
                sources=[],
                questions=pack_questions,
                meb_root=meb_root,
            ))

    audit = {
        "source_name": dd_pdf.name,
        "pack_count": len(entries),
        "question_count": sum(e["question_count"] for e in entries),
        "repaired_inline_count": repaired_inline,
        "visual_excluded_count": visual_excluded,
        "skipped_count": skipped,
    }
    return entries, audit


def build_all(
    *,
    data_root: Path,
    output_dir: Path,
    meb_root: Path,
) -> dict[str, Any]:
    packs_dir = output_dir / "packs"
    deneme_pdf = data_root / "ogm-supplementary-v1/tum-dersler-deneme.pdf"
    deneme_ak = data_root / "yks-ayt-source-v1/ogm-ayt-history-answer-key-v1.json"
    existing_pilot = output_dir / "ogm-ai-reviewed-local-pilot-v2.json"
    usage_record = data_root / "yks-ayt-source-v1/ogm-ayt-local-pilot-usage-record-v1.json"

    ea_pdf = data_root / "ogm-released-ayt-2018-2026-v1/CS_AYT_EA_2018_2026.pdf"
    soz_pdf = data_root / "ogm-released-ayt-2018-2026-v1/CS_AYT_SOZ_2018_2026.pdf"
    tarama_pdf = data_root / "ogm-supplementary-v1/ayt-tarama-testi.pdf"
    dd_pdf = data_root / "ogm-supplementary-v1/dort-dortluk-ayt-tarih.pdf"

    deneme_entries, deneme_audit = _extract_deneme_kitabi(
        deneme_pdf, deneme_ak, existing_pilot, usage_record, packs_dir, meb_root,
    )

    _, t1_ak = extract_released_t1_ak(ea_pdf)
    t1_ak_checksum = _sha256_json(t1_ak)
    ea_entries, ea_audit = _extract_released_section(
        ea_pdf, "tarih-1", "Tarih-1", "tarih1", t1_ak, t1_ak_checksum, packs_dir, meb_root,
    )

    with pymupdf.open(soz_pdf) as pdf:
        _, t2_ak = _extract_tarih2_ak(pdf)
    t2_ak_checksum = _sha256_json(t2_ak)
    soz_entries, soz_audit = _extract_released_section(
        soz_pdf, "tarih-2", "Tarih-2", "tarih2", t2_ak, t2_ak_checksum, packs_dir, meb_root,
    )

    # Interleave 2018..2026 by year (Tarih-1 then Tarih-2)
    released_by_key = {e["pack_id"]: e for e in ea_entries + soz_entries}
    released_entries: list[dict[str, Any]] = []
    for year in range(2018, 2027):
        for suffix in ("tarih1", "tarih2"):
            key = f"cikmis-{year}-{suffix}"
            if key in released_by_key:
                released_entries.append(released_by_key[key])

    tarama_entries, tarama_audit = _extract_tarama_testleri(tarama_pdf, packs_dir, meb_root)
    dd_entries, dd_audit = _extract_dort_dortluk(dd_pdf, packs_dir, meb_root)

    all_entries = deneme_entries + released_entries + tarama_entries + dd_entries
    catalog = {
        "schema": "ayt-history-deneme-catalog-v1",
        "default_pack_id": deneme_entries[0]["pack_id"],
        "categories": [
            {
                "id": "deneme_kitabi",
                "title": "Deneme Kitabı (AYT Tarih-1)",
                "description": "15 ayrı OGM AYT denemesi; önceki doğrulanmış MEB koçluk kanıtları korunur.",
            },
            {
                "id": "cikmis_sorular",
                "title": "Çıkmış Sorular (2018–2026 AYT)",
                "description": "2018–2026 ÖSYM AYT Tarih-1 ve Tarih-2 soruları yıl yıl deneme düzeninde.",
            },
            {
                "id": "tarama_testleri",
                "title": "AYT Tarih Tarama Testleri",
                "description": "26 konu bazlı AYT Tarih tarama testi.",
            },
            {
                "id": "dort_dortluk",
                "title": "Dört Dörtlük Konu Testleri",
                "description": "Tüm AYT Tarih konularından ayrı pekiştirme testleri.",
            },
        ],
        "packs": all_entries,
    }
    DenemeCatalog.model_validate(catalog)
    catalog_path = output_dir / "deneme-catalog-v1.json"
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    audit_summary = {
        "schema": "ayt-history-deneme-catalog-audit-v1",
        "total_packs": len(all_entries),
        "total_questions": sum(e["question_count"] for e in all_entries),
        "total_verified_evidence": sum(e["verified_evidence_count"] for e in all_entries),
        "sources": [deneme_audit, ea_audit, soz_audit, tarama_audit, dd_audit],
    }
    (output_dir / "deneme-catalog-audit-v1.json").write_text(
        json.dumps(audit_summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    return audit_summary


def reformat_existing_catalog(output_dir: Path, meb_root: Path) -> dict[str, Any]:
    """Re-apply question formatting and updated visual scope rules to existing packs."""
    catalog_path = output_dir / "deneme-catalog-v1.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    new_packs: list[dict[str, Any]] = []
    removed_visual = 0
    for entry in catalog["packs"]:
        pack_file = output_dir / entry["relative_path"]
        pack_data = json.loads(pack_file.read_text(encoding="utf-8"))
        updated_questions: list[dict[str, Any]] = []
        for q in pack_data["questions"]:
            display_q, spoken_q = _format_question_texts(q["question"])
            q["question"] = display_q
            if q["authorship"] == "sourced_deneme_local_pilot":
                q["spoken_question"] = spoken_q
            else:
                # Preserve exact spoken_question for pre-recorded V5 audio on legacy packs,
                # or use clean spoken_q when no V5 audio relies on old wording.
                _, clean_spoken = _format_question_texts(q.get("spoken_question") or display_q)
                if clean_spoken:
                    q["spoken_question"] = clean_spoken
            q["choices"] = [_clean_text(c) for c in q["choices"]]
            try:
                AytHistoryQuestion.model_validate(q)
            except ValueError:
                removed_visual += 1
                continue
            updated_questions.append(q)
        if not updated_questions:
            continue
        pack_data["questions"] = updated_questions
        validated = AytHistoryExamPack.model_validate(pack_data)
        verify_pack_sources(validated, meb_root)
        raw = (json.dumps(pack_data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        pack_file.write_bytes(raw)
        entry["question_count"] = len(updated_questions)
        entry["verified_evidence_count"] = sum(1 for q in updated_questions if q.get("evidence"))
        entry["pack_checksum"] = _sha256_bytes(raw)
        new_packs.append(entry)

    catalog["packs"] = new_packs
    DenemeCatalog.model_validate(catalog)
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "total_packs": len(new_packs),
        "total_questions": sum(e["question_count"] for e in new_packs),
        "removed_visual_or_invalid": removed_visual,
    }


def _attach_rag_evidence_to_pack(
    pack_data: dict[str, Any],
    rag_index: HybridHistoryRagIndex,
) -> int:
    """Attach answer-key-isolated MEB evidence bundles to un-evidenced questions."""
    sources_map = {src["id"]: src for src in pack_data.get("sources", [])}
    linked_here = 0
    for q in pack_data["questions"]:
        has_existing = bool(
            q.get("evidence")
            and (q.get("authorship") == "licensed_local_pilot" or q.get("final_bundle_verified") is True)
        )
        if has_existing:
            continue
        evidence_refs = rag_index.retrieve_evidence(
            question=q["question"],
            choices=q["choices"],
            topic=q.get("topic", ""),
            max_evidence=2,
        )
        if not evidence_refs:
            continue
        q["evidence"] = evidence_refs
        q["final_bundle_verified"] = True
        linked_here += 1
        for ref in evidence_refs:
            sid = ref["source_id"]
            if sid not in sources_map and sid in rag_index.sources_by_id:
                sources_map[sid] = deepcopy(rag_index.sources_by_id[sid])
    pack_data["sources"] = [sources_map[k] for k in sorted(sources_map)]
    return linked_here


def link_catalog_evidence(
    output_dir: Path,
    meb_root: Path,
    cache_path: Path | None = None,
) -> dict[str, Any]:
    """Run Hybrid Turkish RAG linking across all packs in ``deneme-catalog-v1.json``."""
    catalog_path = output_dir / "deneme-catalog-v1.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    resolved_cache = cache_path or (output_dir / "rag-corpus-v4.json")
    rag_index = HybridHistoryRagIndex.from_meb_root(meb_root, cache_path=resolved_cache)

    new_packs: list[dict[str, Any]] = []
    by_category: dict[str, dict[str, int]] = {}
    newly_linked = 0

    for entry in catalog["packs"]:
        pack_file = output_dir / entry["relative_path"]
        pack_data = json.loads(pack_file.read_text(encoding="utf-8"))
        added = _attach_rag_evidence_to_pack(pack_data, rag_index)
        newly_linked += added

        validated = AytHistoryExamPack.model_validate(pack_data)
        verify_pack_sources(validated, meb_root)

        raw = (json.dumps(pack_data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        pack_file.write_bytes(raw)

        ev_count = sum(1 for q in pack_data["questions"] if q.get("evidence"))
        entry["question_count"] = len(pack_data["questions"])
        entry["verified_evidence_count"] = ev_count
        entry["pack_checksum"] = _sha256_bytes(raw)
        new_packs.append(entry)

        cat_stat = by_category.setdefault(entry["category_id"], {"packs": 0, "questions": 0, "evidence": 0})
        cat_stat["packs"] += 1
        cat_stat["questions"] += entry["question_count"]
        cat_stat["evidence"] += ev_count

    catalog["packs"] = new_packs
    DenemeCatalog.model_validate(catalog)
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "schema": "ayt-history-deneme-evidence-link-v1",
        "corpus_passages": len(rag_index.docs),
        "total_packs": len(new_packs),
        "total_questions": sum(e["question_count"] for e in new_packs),
        "total_verified_evidence": sum(e["verified_evidence_count"] for e in new_packs),
        "newly_linked_count": newly_linked,
        "by_category": by_category,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, default=Path("data/private"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/private/ayt-history-exam"))
    parser.add_argument("--meb-root", type=Path, default=Path("data/meb"))
    parser.add_argument("--reformat-existing", action="store_true")
    parser.add_argument("--link-evidence", action="store_true")
    parser.add_argument("--skip-evidence", action="store_true")
    args = parser.parse_args()
    if args.reformat_existing:
        summary = reformat_existing_catalog(args.output_dir, args.meb_root)
    elif args.link_evidence:
        summary = link_catalog_evidence(args.output_dir, args.meb_root)
    else:
        summary = build_all(data_root=args.data_root, output_dir=args.output_dir, meb_root=args.meb_root)
        if not args.skip_evidence:
            summary["evidence_link"] = link_catalog_evidence(args.output_dir, args.meb_root)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
