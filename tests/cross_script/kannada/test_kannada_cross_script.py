"""Dedicated test suite for Kannada Cross-Script English ITN normalization."""

import pytest
from indic_itn import KannadaITN
from indic_itn.config.defaults import PipelineConfig


@pytest.fixture
def itn() -> KannadaITN:
    """Fixture providing a KannadaITN normalizer."""
    return KannadaITN()


def test_kannada_percentage_mandatory(itn: KannadaITN) -> None:
    """Test: ಹಂಡ್ರೆಡ್ ಪರ್ಸೆಂಟ್ -> 100%."""
    assert itn.normalize("ಹಂಡ್ರೆಡ್ ಪರ್ಸೆಂಟ್") == "100%"
    assert itn.normalize("ಟ್ವೆಂಟಿ ಫೈವ್ ಪರ್ಸೆಂಟ್") == "25%"


def test_kannada_phone_and_double(itn: KannadaITN) -> None:
    """Test: ನೈನ್ ಫೈವ್ ಡಬಲ್ ಸಿಕ್ಸ್ -> 9566."""
    assert itn.normalize("ನೈನ್ ಫೈವ್ ಡಬಲ್ ಸಿಕ್ಸ್") == "9566"
    assert (
        itn.normalize("ನನ್ನ ಫೋನ್ ನಂಬರ್ ನೈನ್ ಏಟ್ ಸೆವೆನ್ ಸಿಕ್ಸ್ ಫೈವ್ ಫೋರ್ ತ್ರೀ ಟೂ ಒನ್ ಜೀರೋ")
        == "ನನ್ನ ಫೋನ್ ನಂಬರ್ 9876543210"
    )


def test_kannada_decimal_percentage(itn: KannadaITN) -> None:
    """Test: ನೈನ್ ಪಾಯಿಂಟ್ ಫೈವ್ ಪರ್ಸೆಂಟ್ -> 9.5%."""
    assert itn.normalize("ನೈನ್ ಪಾಯಿಂಟ್ ಫೈವ್ ಪರ್ಸೆಂಟ್") == "9.5%"


def test_kannada_currency(itn: KannadaITN) -> None:
    """Test: ಫೈವ್ ಹಂಡ್ರೆಡ್ ರೂಪೀಸ್ -> ₹500."""
    assert itn.normalize("ಫೈವ್ ಹಂಡ್ರೆಡ್ ರೂಪೀಸ್") == "₹500"


def test_kannada_percentage_format_word() -> None:
    """Test Kannada word format for percentage."""
    word_itn = KannadaITN(config=PipelineConfig(percentage_format="word"))
    assert word_itn.normalize("ಹಂಡ್ರೆಡ್ ಪರ್ಸೆಂಟ್") == "100 percent"
