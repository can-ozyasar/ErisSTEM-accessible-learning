from pathlib import Path

import pytest

from app.pipeline.extract_ogm_released_ayt_history_answer_key import extract


def test_extracts_the_printed_ea_history_answer_key():
    source = Path("data/private/ogm-released-ayt-2018-2026-v1/CS_AYT_EA_2018_2026.pdf")
    if not source.exists():
        pytest.skip("Private OGM released AYT EA PDF is not available in this checkout")
    page, records = extract(source)
    assert page == 227
    assert sorted(records) == list(range(1, 90))
    assert set(records.values()) <= set("ABCDE")
