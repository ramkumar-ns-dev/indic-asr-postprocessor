"""Unit tests for the Hindi resource files and loader."""

import pytest
from indic_itn.loader import load_hindi_resource


def test_load_numbers_resource() -> None:
    """Verify that numbers.json loads correctly and has required keys."""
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
    assert digits["ज़ीरो"] == 0
    assert digits["पांच"] == 5
    assert digits["पाँच"] == 5
    assert digits["छह"] == 6
    assert digits["छः"] == 6
    assert digits["छे"] == 6

    # Check some unique double digit numbers
    numbers = data["numbers"]
    assert numbers["ग्यारह"] == 11
    assert numbers["पच्चीस"] == 25
    assert numbers["निन्यानवे"] == 99

    # Check multipliers
    assert data["hundreds"]["सौ"] == 100
    assert data["multipliers"]["हजार"] == 1000
    assert data["multipliers"]["हज़ार"] == 1000
    assert data["lakh"]["लाख"] == 100000
    assert data["crore"]["करोड़"] == 10000000


def test_load_temporal_resource() -> None:
    """Verify that temporal.json loads correctly and has required keys."""
    data = load_hindi_resource("temporal")

    assert "weekdays" in data
    assert "months" in data

    # Check weekdays and variants
    weekdays = data["weekdays"]
    assert weekdays["सोमवार"] == 1
    assert weekdays["रविवार"] == 7
    assert weekdays["इतवार"] == 7

    # Check months and variants
    months = data["months"]
    assert months["जनवरी"] == 1
    assert months["फरवरी"] == 2
    assert months["फ़रवरी"] == 2
    assert months["दिसंबर"] == 12
    assert months["दिसम्बर"] == 12


def test_load_ordinals_resource() -> None:
    """Verify that ordinals.json loads correctly and has required keys."""
    data = load_hindi_resource("ordinals")

    assert "ordinals" in data

    ordinals = data["ordinals"]
    # Check masculine/feminine/plural/ASR variations
    assert ordinals["पहला"] == 1
    assert ordinals["पहली"] == 1
    assert ordinals["पहले"] == 1

    assert ordinals["पांचवां"] == 5
    assert ordinals["पाँचवाँ"] == 5
    assert ordinals["पाँचवें"] == 5
    assert ordinals["पाँचवीं"] == 5


def test_load_invalid_resource() -> None:
    """Verify that loading an invalid/non-existent resource raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_hindi_resource("non_existent_file")
