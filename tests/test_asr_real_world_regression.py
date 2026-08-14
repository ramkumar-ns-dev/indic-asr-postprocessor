"""Regression test runner evaluating real-world ASR pipeline records across Indian languages."""

import json
from pathlib import Path
from typing import Any

import pytest
from indic_itn import IndicITN

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "asr_real_world"


def load_all_fixtures() -> list[dict[str, Any]]:
    """Load all JSON test fixtures from asr_real_world directory."""
    records: list[dict[str, Any]] = []
    if not FIXTURES_DIR.exists():
        return records
    for json_file in FIXTURES_DIR.glob("*.json"):
        with json_file.open(encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                records.extend(data)
    return records


ALL_FIXTURES = load_all_fixtures()


@pytest.mark.parametrize(
    "record",
    ALL_FIXTURES,
    ids=lambda r: f"{r['language']}-{r['entity']}-{r['raw_asr'][:20]}",
)
def test_real_world_asr_record(record: dict[str, Any]) -> None:
    """Evaluate normalization accuracy against real-world ASR fixture."""
    lang = record["language"]
    raw_text = record["raw_asr"]
    expected = record["expected_output"]

    itn = IndicITN(lang=lang)
    result = itn.normalize(raw_text)
    assert result == expected, f"Failed on fixture: {record.get('notes', '')}"
