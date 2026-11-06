"""Integration tests for native script digits across all Indic language ITN pipelines."""

from indic_itn import HindiITN, KannadaITN, PunjabiITN, TamilITN, TeluguITN


def test_hindi_native_digits() -> None:
    """Test HindiITN with Devanagari script digits (०-९)."""
    itn = HindiITN()

    assert itn.normalize("कक्षा २") == "कक्षा 2"
    assert itn.normalize("५०० रुपये") == "₹500"
    assert itn.normalize("२५ दिसंबर २०२५") == "25 दिसंबर 2025"
    assert itn.normalize("९.५") == "9.5"
    assert itn.normalize("२५%") == "25%"


def test_telugu_native_digits() -> None:
    """Test TeluguITN with Telugu script digits (౦-౯)."""
    itn = TeluguITN()

    assert itn.normalize("తరగతి ౨") == "తరగతి 2"
    assert itn.normalize("౫౦౦ రూపాయలు") == "₹500"
    assert itn.normalize("౨౫ డిసెంబర్ ౨౦౨౫") == "25 డిసెంబర్ 2025"
    assert itn.normalize("౯.౫") == "9.5"
    assert itn.normalize("౨౫%") == "25%"


def test_kannada_native_digits() -> None:
    """Test KannadaITN with Kannada script digits (೦-೯)."""
    itn = KannadaITN()

    assert itn.normalize("ತರಗತಿ ೨") == "ತರಗತಿ 2"
    assert itn.normalize("೫೦೦ ರೂಪಾಯಿ") == "₹500"
    assert itn.normalize("೨೫ ಡಿಸೆಂಬರ್ ೨೦೨೫") == "25 ಡಿಸೆಂಬರ್ 2025"
    assert itn.normalize("೯.೫") == "9.5"
    assert itn.normalize("೨೫%") == "25%"


def test_tamil_native_digits() -> None:
    """Test TamilITN with Tamil script digits (௦-௯)."""
    itn = TamilITN()

    assert itn.normalize("வகுப்பு ௨") == "வகுப்பு 2"
    assert itn.normalize("௫௦௦ ரூபாய்") == "₹500"
    assert itn.normalize("௨௫ டிசம்பர் ௨௦௨௫") == "25 டிசம்பர் 2025"
    assert itn.normalize("௯.௫") == "9.5"
    assert itn.normalize("௨௫%") == "25%"


def test_punjabi_native_digits() -> None:
    """Test PunjabiITN with Gurmukhi script digits (੦-੯)."""
    itn = PunjabiITN()

    assert itn.normalize("ਜਮਾਤ ੨") == "ਜਮਾਤ 2"
    assert itn.normalize("੫੦੦ ਰੁਪਏ") == "₹500"
    assert itn.normalize("੨੫ ਦਸੰਬਰ ੨੦੨੫") == "25 ਦਸੰਬਰ 2025"
    assert itn.normalize("੯.੫") == "9.5"
    assert itn.normalize("੨੫%") == "25%"
