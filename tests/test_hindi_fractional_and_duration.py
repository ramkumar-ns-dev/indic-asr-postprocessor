"""Comprehensive unit and integration tests for Hindi ITN fractional numbers, duration, percentage, currency, and decimal protection.

Guarantees:
1. Semantic fractional parsing (डेढ़ सौ -> 150, सवा सौ -> 125, ढाई सौ -> 250, साढ़े पाँच सौ -> 550).
2. Clean separation of DURATION (डेढ़ घंटे -> 1:30 घंटे) from CLOCK_TIME (डेढ़ बजे -> 1:30 बजे).
3. Preservation of duration units (घंटे, घंटा, मिनट, सेकंड) without accidental deletion.
4. Directional ITN for percentages (डेढ़ प्रतिशत -> 1.5%, 1.5% -> 1.5% unchanged).
5. Currency with fractional scaling (डेढ़ सौ रुपये -> ₹150, सवा सौ रुपये -> ₹125, ₹150 -> ₹150).
6. Written decimal protection (1.5 -> 1.5, 2.5 -> 2.5).
7. Cross-language stability (Tamil, Telugu, Kannada pipelines 100% functional).
"""

from indic_itn import HindiITN, KannadaITN, TamilITN, TeluguITN


def test_hindi_fractional_numbers_standalone() -> None:
    """Test standalone fractional numbers in Hindi."""
    itn = HindiITN()

    assert itn.normalize("डेढ़") == "1.5"
    assert itn.normalize("डेढ़") == "1.5"
    assert itn.normalize("सवा") == "1.25"
    assert itn.normalize("ढाई") == "2.5"
    assert itn.normalize("साढ़े पाँच") == "5.5"
    assert itn.normalize("साढ़े पांच") == "5.5"
    assert itn.normalize("साढ़े दस") == "10.5"
    assert itn.normalize("सवा एक") == "1.25"
    assert itn.normalize("सवा दो") == "2.25"
    assert itn.normalize("सवा पाँच") == "5.25"


def test_hindi_fractional_numbers_with_scales() -> None:
    """Test fractional numbers combined with hundred, thousand, lakh, crore scales."""
    itn = HindiITN()

    # Hundreds
    assert itn.normalize("डेढ़ सौ") == "150"
    assert itn.normalize("सवा सौ") == "125"
    assert itn.normalize("ढाई सौ") == "250"
    assert itn.normalize("साढ़े पाँच सौ") == "550"
    assert itn.normalize("साढ़े पांच सौ") == "550"

    # Thousands
    assert itn.normalize("डेढ़ हजार") == "1500"
    assert itn.normalize("डेढ़ हज़ार") == "1500"
    assert itn.normalize("सवा हजार") == "1250"
    assert itn.normalize("सवा हज़ार") == "1250"
    assert itn.normalize("ढाई हजार") == "2500"
    assert itn.normalize("ढाई हज़ार") == "2500"

    # Lakhs
    assert itn.normalize("डेढ़ लाख") == "150000"
    assert itn.normalize("सवा लाख") == "125000"
    assert itn.normalize("ढाई लाख") == "250000"

    # Crores
    assert itn.normalize("डेढ़ करोड़") == "15000000"
    assert itn.normalize("सवा करोड़") == "12500000"
    assert itn.normalize("ढाई करोड़") == "25000000"


def test_hindi_duration_preservation() -> None:
    """Test duration expressions preserving source units (घंटे, घंटा, मिनट, etc.)."""
    itn = HindiITN()

    # Singular and plural units
    assert itn.normalize("डेढ़ घंटे") == "1:30 घंटे"
    assert itn.normalize("डेढ़ घंटा") == "1:30 घंटा"
    assert itn.normalize("ढाई घंटे") == "2:30 घंटे"
    assert itn.normalize("ढाई घंटा") == "2:30 घंटा"
    assert itn.normalize("साढ़े पाँच घंटे") == "5:30 घंटे"
    assert itn.normalize("साढ़े पाँच घंटा") == "5:30 घंटा"
    assert itn.normalize("एक घंटा") == "1 घंटा"
    assert itn.normalize("दो घंटे") == "2 घंटे"
    assert itn.normalize("पाँच घंटे") == "5 घंटे"
    assert itn.normalize("पंद्रह मिनट") == "15 मिनट"
    assert itn.normalize("तीस सेकंड") == "30 सेकंड"


def test_hindi_duration_in_full_sentences() -> None:
    """Test duration normalization in full sentence context preserving context words."""
    itn = HindiITN()

    assert itn.normalize("डेढ़ घंटे वहाँ चर्चा चली") == "1:30 घंटे वहाँ चर्चा चली"
    assert itn.normalize("चर्चा डेढ़ घंटे चली") == "चर्चा 1:30 घंटे चली"
    assert itn.normalize("बैठक ढाई घंटे चली") == "बैठक 2:30 घंटे चली"
    assert itn.normalize("भाषण दो घंटे चला") == "भाषण 2 घंटे चला"


def test_hindi_duration_vs_clock_time_separation() -> None:
    """Test that DURATION and CLOCK_TIME entities are distinct."""
    itn = HindiITN()

    # Clock time
    assert itn.normalize("शाम के चार बजे") == "शाम के 4:00 बजे"
    assert itn.normalize("चार बजे") == "4:00 बजे"
    assert itn.normalize("डेढ़ बजे") == "1:30 बजे"
    assert itn.normalize("ढाई बजे") == "2:30 बजे"
    assert itn.normalize("साढ़े पांच बजे") == "5:30 बजे"

    # Duration
    assert itn.normalize("डेढ़ घंटे") == "1:30 घंटे"
    assert itn.normalize("ढाई घंटे") == "2:30 घंटे"
    assert itn.normalize("साढ़े पाँच घंटे") == "5:30 घंटे"


def test_hindi_percentage_spoken_and_numeric() -> None:
    """Test percentage normalization and strict numeric preservation."""
    itn = HindiITN()

    # Spoken percentages
    assert itn.normalize("सौ प्रतिशत") == "100%"
    assert itn.normalize("दस प्रतिशत") == "10%"
    assert itn.normalize("डेढ़ प्रतिशत") == "1.5%"
    assert itn.normalize("ढाई प्रतिशत") == "2.5%"
    assert itn.normalize("सवा प्रतिशत") == "1.25%"
    assert itn.normalize("साढ़े पाँच प्रतिशत") == "5.5%"

    # Already written numeric percentages must remain numeric
    assert itn.normalize("1.5%") == "1.5%"
    assert itn.normalize("2.5%") == "2.5%"
    assert itn.normalize("10%") == "10%"
    assert itn.normalize("100%") == "100%"
    assert itn.normalize("25%") == "25%"
    assert itn.normalize("0.5%") == "0.5%"
    assert itn.normalize("10.5%") == "10.5%"
    assert itn.normalize("25.25%") == "25.25%"

    # Full sentences
    assert itn.normalize("मैंने 2.5% ब्याज दिया") == "मैंने 2.5% ब्याज दिया"
    assert itn.normalize("मैंने ढाई प्रतिशत ब्याज दिया") == "मैंने 2.5% ब्याज दिया"


def test_hindi_currency_fractional_and_numeric() -> None:
    """Test currency normalization with fractional scales and written currency protection."""
    itn = HindiITN()

    # Spoken currency with fractional scales
    assert itn.normalize("डेढ़ सौ रुपये") == "₹150"
    assert itn.normalize("सवा सौ रुपये") == "₹125"
    assert itn.normalize("ढाई सौ रुपये") == "₹250"
    assert itn.normalize("साढ़े पाँच सौ रुपये") == "₹550"
    assert itn.normalize("डेढ़ हजार रुपये") == "₹1,500"
    assert itn.normalize("सवा हजार रुपये") == "₹1,250"
    assert itn.normalize("ढाई हजार रुपये") == "₹2,500"

    # Full sentences
    assert itn.normalize("डेढ़ सौ रुपये खर्च हुए") == "₹150 खर्च हुए"
    assert itn.normalize("साढ़े पाँच सौ रुपये दिए") == "₹550 दिए"
    assert itn.normalize("सवा सौ रुपये मिले") == "₹125 मिले"

    # Existing numeric currency
    assert itn.normalize("₹100") == "₹100"
    assert itn.normalize("₹125") == "₹125"
    assert itn.normalize("₹150") == "₹150"
    assert itn.normalize("₹550") == "₹550"
    assert itn.normalize("₹1500") == "₹1,500"


def test_hindi_decimals_preservation() -> None:
    """Test written decimal numbers are protected and never converted to words."""
    itn = HindiITN()

    assert itn.normalize("1.5") == "1.5"
    assert itn.normalize("2.5") == "2.5"
    assert itn.normalize("5.5") == "5.5"
    assert itn.normalize("10.25") == "10.25"


def test_hindi_negative_tests() -> None:
    """Verify negative constraints (no reverse ITN, no partial corruptions)."""
    itn = HindiITN()

    # Must NOT produce partial or reversed output
    assert itn.normalize("डेढ़ सौ") != "डेढ़ 100"
    assert itn.normalize("डेढ़ सौ") == "150"

    assert itn.normalize("डेढ़ घंटे") != "1:30"
    assert itn.normalize("डेढ़ घंटे") == "1:30 घंटे"

    assert itn.normalize("1.5%") != "डेढ़ प्रतिशत"
    assert itn.normalize("1.5%") == "1.5%"

    assert itn.normalize("2.5%") != "ढाई प्रतिशत"
    assert itn.normalize("2.5%") == "2.5%"

    assert itn.normalize("₹150") != "डेढ़ ₹100"
    assert itn.normalize("₹150") == "₹150"


def test_cross_language_invariance() -> None:
    """Verify that Tamil, Telugu, and Kannada ITN pipelines are completely unmodified."""
    ta = TamilITN()
    te = TeluguITN()
    kn = KannadaITN()

    # Tamil
    assert ta.normalize("இரண்டு") == "2"
    assert ta.normalize("இரண்டு நூறு ரூபாய்") == "₹200"
    assert ta.normalize("ஐந்து சதவீதம்") == "5%"
    assert ta.normalize("மூன்று புள்ளி ஒன்று நான்கு") == "3.14"
    assert ta.normalize("ஐந்து மணிக்கு") == "5:00"

    # Telugu
    assert te.normalize("రెండు") == "2"
    assert te.normalize("రెండు వందల రూపాయలు") == "₹200"
    assert te.normalize("ఐదు శాతం") == "5%"
    assert te.normalize("ఐదు గంటల ముప్పై నిమిషాలు") == "5:30"

    # Kannada
    assert kn.normalize("ಎರಡು") == "2"
    assert kn.normalize("ಎರಡು ನೂರು ರೂಪಾಯಿ") == "₹200"
    assert kn.normalize("ಐದು ಶೇಕಡಾ") == "5%"
    assert kn.normalize("ಐದು ಗಂಟೆಗೆ") == "5:00"
