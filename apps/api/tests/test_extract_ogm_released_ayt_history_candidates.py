from pathlib import Path

import pymupdf
import pytest

from app.pipeline.extract_ogm_released_ayt_history_candidates import _history_question_page, build


@pytest.fixture
def released_ea_pdf():
    source = Path("data/private/ogm-released-ayt-2018-2026-v1/CS_AYT_EA_2018_2026.pdf")
    if not source.exists():
        pytest.skip("Private OGM released AYT EA PDF is not available in this checkout")
    return source


def test_identifies_the_printed_history_section_but_not_the_contents(released_ea_pdf: Path):
    with pymupdf.open(released_ea_pdf) as pdf:
        assert _history_question_page(pdf[8]) is False
        assert _history_question_page(pdf[88]) is True
        assert _history_question_page(pdf[108]) is False
        assert _history_question_page(pdf[226]) is False


def test_stages_history_questions_without_accessing_an_answer_key(released_ea_pdf: Path):
    result = build(released_ea_pdf, source_kind="ogm_released_ayt_ea_2018_2026")
    assert result["history_pages"] == list(range(89, 109))
    assert result["candidate_count"] + result["review_count"] == 90
    assert result["answer_key_accessed"] is False
    assert result["worked_explanation_accessed"] is False
    assert all(row["printed_section"] == "Tarih-1" for row in result["rows"])
    assert all(2018 <= row["exam_year"] <= 2026 for row in result["rows"])
