"""Dedicated test suite for Telugu Cross-Script English ITN normalization."""

import pytest
from indic_itn import TeluguITN
from indic_itn.config.defaults import PipelineConfig


@pytest.fixture
def itn() -> TeluguITN:
    """Fixture providing a TeluguITN normalizer."""
    return TeluguITN()


def test_telugu_percentage_mandatory(itn: TeluguITN) -> None:
    """Test: హండ్రెడ్ పర్సెంట్ -> 100%."""
    assert itn.normalize("హండ్రెడ్ పర్సెంట్") == "100%"
    assert itn.normalize("ట్వంటీ ఫైవ్ పర్సెంట్") == "25%"


def test_telugu_phone_and_double(itn: TeluguITN) -> None:
    """Test: నైన్ ఫైవ్ డబుల్ సిక్స్ -> 9566."""
    assert itn.normalize("నైన్ ఫైవ్ డబుల్ సిక్స్") == "9566"
    assert (
        itn.normalize("నా ఫోన్ నంబర్ నైన్ ఎయిట్ సెవెన్ సిక్స్ ఫైవ్ ఫోర్ త్రీ టూ వన్ జీరో")
        == "నా ఫోన్ నంబర్ 9876543210"
    )


def test_telugu_decimal_percentage(itn: TeluguITN) -> None:
    """Test: నైన్ పాయింట్ ఫైవ్ పర్సెంట్ -> 9.5%."""
    assert itn.normalize("నైన్ పాయింట్ ఫైవ్ పర్సెంట్") == "9.5%"


def test_telugu_currency(itn: TeluguITN) -> None:
    """Test: ఫైవ్ హండ్రెడ్ రూపీస్ -> ₹500."""
    assert itn.normalize("ఫైవ్ హండ్రెడ్ రూపీస్") == "₹500"


def test_telugu_percentage_format_word() -> None:
    """Test Telugu word format for percentage."""
    word_itn = TeluguITN(config=PipelineConfig(percentage_format="word"))
    assert word_itn.normalize("హండ్రెడ్ పర్సెంట్") == "100 percent"
