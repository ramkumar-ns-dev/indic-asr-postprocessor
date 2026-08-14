"""Dedicated test suite for Hindi Cross-Script English ITN normalization."""

import pytest
from indic_itn import HindiITN
from indic_itn.config.defaults import PipelineConfig


@pytest.fixture
def itn() -> HindiITN:
    """Fixture providing a HindiITN normalizer."""
    return HindiITN()


def test_hindi_percentage_mandatory(itn: HindiITN) -> None:
    """Test: हंड्रेड परसेंट -> 100%."""
    assert itn.normalize("हंड्रेड परसेंट") == "100%"
    assert itn.normalize("ट्वेंटी फाइव परसेंट") == "25%"


def test_hindi_phone_and_double(itn: HindiITN) -> None:
    """Test: नाइन फाइव डबल सिक्स -> 9566."""
    assert itn.normalize("नाइन फाइव डबल सिक्स") == "9566"
    assert (
        itn.normalize("मेरा फोन नंबर नाइन एट सेवन सिक्स फाइव फोर थ्री टू वन जीरो है")
        == "मेरा फोन नंबर 9876543210 है"
    )


def test_hindi_decimal_percentage(itn: HindiITN) -> None:
    """Test: नाइन पॉइंट फाइव परसेंट -> 9.5%."""
    assert itn.normalize("नाइन पॉइंट फाइव परसेंट") == "9.5%"


def test_hindi_currency(itn: HindiITN) -> None:
    """Test: फाइव हंड्रेड रुपीस -> ₹500."""
    assert itn.normalize("फाइव हंड्रेड रुपीस") == "₹500"


def test_hindi_time(itn: HindiITN) -> None:
    """Test: फाइव पीएम -> 5:00 pm."""
    res = itn.normalize("फाइव पीएम")
    assert res in ("5 pm", "5:00 pm")


def test_hindi_percentage_format_word() -> None:
    """Test percentage format word configuration in Hindi."""
    word_itn = HindiITN(config=PipelineConfig(percentage_format="word"))
    assert word_itn.normalize("हंड्रेड परसेंट") == "100 percent"
