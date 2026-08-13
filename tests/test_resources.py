"""Unit tests for resource files and loader (Hindi & Telugu)."""

import pytest
from indic_itn.loader import load_hindi_resource, load_resource, load_telugu_resource


def test_load_numbers_resource() -> None:
    """Verify that numbers.json loads correctly for Hindi and Telugu."""
    data = load_hindi_resource("numbers")

    # Check key mappings
    assert "digits" in data
    assert "numbers" in data
    assert "tens" in data
    assert "hundreds" in data
    assert "multipliers" in data
    assert "lakh" in data
    assert "crore" in data

    # Check spelling variations of key digits
    digits = data["digits"]
    assert digits["शून्य"] == 0
    assert digits["जीरो"] == 0
    assert digits["पांच"] == 5

    te_data = load_telugu_resource("numbers")
    assert te_data["digits"]["సున్నా"] == 0
    assert te_data["digits"]["ఒకటి"] == 1
    assert te_data["numbers"]["ఇరవై"] == 20
    assert te_data["hundreds"]["వంద"] == 100
    assert te_data["multipliers"]["వేల"] == 1000
    assert te_data["lakh"]["లక్ష"] == 100000
    assert te_data["crore"]["కోటి"] == 10000000


def test_load_temporal_resource() -> None:
    """Verify that temporal.json loads correctly for Hindi and Telugu."""
    data = load_hindi_resource("temporal")

    assert "weekdays" in data
    assert "months" in data

    te_data = load_resource("te", "temporal")
    assert te_data["weekdays"]["సోమవారం"] == 1
    assert te_data["months"]["డిసెంబర్"] == 12


def test_load_ordinals_resource() -> None:
    """Verify that ordinals.json loads correctly for Hindi and Telugu."""
    data = load_hindi_resource("ordinals")
    assert "ordinals" in data

    te_data = load_telugu_resource("ordinals")
    assert te_data["ordinals"]["మొదటి"] == 1
    assert te_data["ordinals"]["రెండో"] == 2


def test_load_invalid_resource() -> None:
    """Verify that loading an invalid/non-existent resource raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_hindi_resource("non_existent_file")
    with pytest.raises(FileNotFoundError):
        load_telugu_resource("non_existent_file")


def test_get_supported_languages() -> None:
    """Verify that get_supported_languages returns available language codes."""
    from indic_itn import IndicITN, get_supported_languages

    langs = get_supported_languages()
    assert isinstance(langs, list)
    assert "hi" in langs
    assert "te" in langs
    assert "kn" in langs
    assert "ta" in langs
    assert IndicITN.get_supported_languages() == langs
