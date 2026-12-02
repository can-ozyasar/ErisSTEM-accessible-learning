"""Unit tests for Turkish history Hybrid RAG evidence linking."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pymupdf

from app.pipeline.rag_evidence_linker import (
    HybridHistoryRagIndex,
    _can_pair_heading,
    _is_eligible_rag_block,
    extract_pdf_passages,
    normalize_tokens,
)


def test_normalize_tokens_handles_turkish_morphology_roman_and_synonyms():
    toks = normalize_tokens("II. Göktürk Devleti'nde Kutluk Kağan ve Mondros Mütarekesi", expand_synonyms=True)
    assert "2" in toks
    assert "göktürk" in toks
    assert "köktürk" in toks
    assert "kutluk" in toks
    assert "mütareke" in toks
    assert "ateşkes" in toks


def test_lowercase_lesson_subitems_are_retained_while_exam_choices_excluded():
    mavri = "b. Mavri Mira Cemiyeti: Fener Rum Patrikhanesi ve İngilizlerin desteğiyle kurulan cemiyetin amacı Megali İdea'yı gerçekleştirmekti."
    assert _is_eligible_rag_block(mavri, [79.0, 200.0, 400.0, 260.0], 780.0)
    choice = "A) Megali İdea düşüncesi doğrultusunda Anadolu'yu işgal etmek istemiştir."
    assert not _is_eligible_rag_block(choice, [79.0, 200.0, 400.0, 260.0], 780.0)


def test_centered_heading_pairs_with_definition_card():
    heading_box = [368.2, 413.0, 411.7, 425.9]
    body_box = [342.8, 431.4, 489.0, 453.9]
    assert _can_pair_heading(heading_box, body_box)


def test_hybrid_rag_extracts_from_pdf_and_abstains_on_unrelated(tmp_path: Path):
    pdf_path = tmp_path / "meb-mini.pdf"
    with pymupdf.open() as doc:
        p1 = doc.new_page(width=595, height=842)
        p1.insert_htmlbox((60, 100, 520, 220), "<p>İÇİNDEKİLER<br>1.1. Tarih Bilimi .......... 2<br>1.2. İlk Uygarlıklar .......... 3<br>1.3. Millî Mücadele .......... 4</p>")
        p2 = doc.new_page(width=595, height=842)
        p2.insert_htmlbox((60, 80, 520, 110), "<p>1.1. Tarih Bilimi</p>")
        p2.insert_htmlbox((180, 140, 320, 165), "<p>Paleografi</p>")
        p2.insert_htmlbox((140, 170, 480, 230), "<p>Geçmişte kullanılan yazı çeşitlerini ve belgelerin yazılarını inceleyen bilim dalıdır.</p>")
        p3 = doc.new_page(width=595, height=842)
        p3.insert_htmlbox((60, 80, 520, 110), "<p>1.2. İlk Uygarlıklar</p>")
        p3.insert_htmlbox((60, 130, 520, 210), "<p>İtalya Yarımadası'nda kurulan Roma Devleti'nin ilk yazılı kanunları 12 Levha Kanunları'dır ve patrici plep mücadelesi sonunda hazırlanmıştır.</p>")
        p4 = doc.new_page(width=595, height=842)
        p4.insert_htmlbox((60, 80, 520, 110), "<p>1.3. Millî Mücadele</p>")
        p4.insert_htmlbox((60, 130, 520, 210), "<p>b. Mavri Mira Cemiyeti: Fener Rum Patrikhanesi ve İngilizlerin desteğiyle Megali İdea amacıyla kuruldu.</p>")
        doc.save(pdf_path)

    checksum = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    meta = {
        "id": "meb-mini-source",
        "kind": "meb_textbook",
        "title": "MEB Mini Test Kitabı",
        "canonical_url": "https://tymm.meb.gov.tr/kitap/mini",
    }
    src_rec, passages = extract_pdf_passages(pdf_path, meta)
    assert src_rec["source_checksum"] == checksum
    assert any("Paleografi" in p["text"] for p in passages)
    assert any("Mavri Mira" in p["text"] for p in passages)

    rag = HybridHistoryRagIndex({src_rec["id"]: src_rec}, passages)
    ev1 = rag.retrieve_evidence(
        question="Tarih bilimi ferman ve beratların yazılarını okuyabilmek için hangisinden yararlanır?",
        choices=["Paleografi", "Nümismatik", "Antropoloji", "Epigrafi", "Coğrafya"],
        topic="Tarih Bilimi",
    )
    assert ev1 and ev1[0]["page"] == 2 and "Paleografi" in ev1[0]["quote"]

    ev2 = rag.retrieve_evidence(
        question="Patriciler ile plepler arasındaki eşitsizliği gidermek için hangi Roma hukuku düzenlemesi yapıldı?",
        choices=["12 Levha Kanunları", "Hammurabi Kanunları", "Hitit Kanunları", "Cengiz Yasası", "Urgakina Kanunları"],
        topic="İlk Çağ",
    )
    assert ev2 and ev2[0]["page"] == 3 and "12 Levha" in ev2[0]["quote"]

    unrelated = rag.retrieve_evidence(
        question="Kuantum mekaniğinde Schrödinger dalga denklemi hangi fiziksel büyüklüğü betimler?",
        choices=["Açısal momentum", "Dalga fonksiyonu", "Termodinamik entropi", "Manyetik akı", "Fotoelektrik eşik"],
        topic="Fizik",
    )
    assert unrelated == []


def test_attach_rag_evidence_preserves_existing_verified_and_links_missing(tmp_path: Path):
    from app.pipeline.build_deneme_catalog import _attach_rag_evidence_to_pack

    pdf_path = tmp_path / "meb-link.pdf"
    with pymupdf.open() as doc:
        p1 = doc.new_page(width=595, height=842)
        p1.insert_htmlbox((60, 100, 520, 180), "<p>İÇİNDEKİLER<br>1.1. Tarih Bilimi .......... 2<br>1.2. Ekonomi .......... 2<br>1.3. Sosyal Hayat .......... 2</p>")
        p2 = doc.new_page(width=595, height=842)
        p2.insert_htmlbox((60, 80, 520, 110), "<p>1.1. Tarih Bilimi</p>")
        p2.insert_htmlbox((60, 130, 520, 210), "<p>Nümismatik geçmişteki devletlerin paralarını inceleyerek siyasi ve ekonomik tarih hakkında bilgi verir.</p>")
        doc.save(pdf_path)

    meta = {"id": "meb-link-src", "kind": "meb_textbook", "title": "MEB Test", "canonical_url": "https://tymm.meb.gov.tr/kitap/link"}
    src_rec, passages = extract_pdf_passages(pdf_path, meta)
    rag = HybridHistoryRagIndex({src_rec["id"]: src_rec}, passages)

    legacy_ev = [{"source_checksum": "a" * 64, "page": 1, "bbox": [1, 1, 10, 10], "source_id": "legacy-src", "source_kind": "meb_textbook", "quote": "Önceden onaylı MEB kanıtı burada duruyor.", "role": "primary"}]
    pack_data = {
        "sources": [{"id": "legacy-src", "kind": "meb_textbook", "title": "Legacy", "canonical_url": "https://tymm.meb.gov.tr/k", "source_checksum": "a" * 64, "relative_path": "l.pdf", "page_count": 10}],
        "questions": [
            {"id": "q-legacy", "authorship": "licensed_local_pilot", "topic": "Tarih", "question": "Eski soru", "choices": ["A", "B", "C", "D", "E"], "evidence": legacy_ev, "final_bundle_verified": True},
            {"id": "q-new", "authorship": "sourced_deneme_local_pilot", "topic": "Tarih Bilimi", "question": "Devletlerin paralarını inceleyerek ekonomik tarih hakkında bilgi veren bilim hangisidir?", "choices": ["Nümismatik", "Coğrafya", "Sosyoloji", "Psikoloji", "Mantık"], "evidence": [], "final_bundle_verified": False},
        ],
    }
    linked = _attach_rag_evidence_to_pack(pack_data, rag)
    assert linked == 1
    assert pack_data["questions"][0]["evidence"] == legacy_ev
    assert pack_data["questions"][1]["final_bundle_verified"] is True
    assert pack_data["questions"][1]["evidence"][0]["source_id"] == "meb-link-src"
    assert {s["id"] for s in pack_data["sources"]} == {"legacy-src", "meb-link-src"}
