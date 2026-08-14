"""Golden fixture test suite running parameterized JSON fixtures."""

import json
from pathlib import Path
from typing import Any, cast

import pytest
from indic_itn import normalize_text


def load_golden_fixtures() -> list[dict[str, Any]]:
    """Load JSON golden fixtures."""
    fixture_file = Path(__file__).parent / "fixtures" / "golden_tests.json"
    with open(fixture_file, encoding="utf-8") as f:
        return cast(list[dict[str, Any]], json.load(f))


@pytest.mark.parametrize("case", load_golden_fixtures(), ids=lambda c: c["id"])
def test_golden_fixtures(case: dict[str, Any]) -> None:
    """Run golden fixture normalization assertion."""
    lang = case["language"]
    inp = case["input"]
    expected = case["expected_output"]

    actual = normalize_text(inp, language=lang)
    assert actual == expected
