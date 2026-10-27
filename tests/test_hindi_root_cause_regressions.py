"""Comprehensive regression and safety invariant test suite for Hindi ITN pipeline fixes.

Guarantees:
1. Contextual percentage resolution (अंडर परसेंट -> 100%) without global corruption.
2. Phone number string integrity (no zero loss, no digit collapsing, preservation of existing numbers).
3. Elimination of spurious 1004 / 100 scale injection on 4 o'clock / time / number.
4. Elimination of spurious 1000 injection on postposition 'के' while protecting literal 1000.
5. Strict separation of ordinals from cardinal numbers (thusre/दूसरे preservation).
6. Negative vocabulary tests and safety invariant assertions.
7. Verification that Tamil, Telugu, and Kannada pipelines remain 100% stable.
"""

from indic_itn import HindiITN, KannadaITN, TamilITN, TeluguITN

# ============================================================================
# FAILURE 1: Percentage & Cross-Script Contextual Resolution
# ============================================================================


def test_failure_1_percentage_contextual_resolution() -> None:
    """Test A: 'मैरा स्कूल अंडर परसेंट मार्क है' -> 'मैरा स्कूल 100% मार्क है'."""
    itn = HindiITN()

    # Contextual percentage with ASR hundred variants
    assert itn.normalize("मैरा स्कूल अंडर परसेंट मार्क है") == "मैरा स्कूल 100% मार्क है"
    assert itn.normalize("कक्षा में हंड्रेड परसेंट अंक मिले") == "कक्षा में 100% अंक मिले"
    assert itn.normalize("सौ प्रतिशत") == "100%"
    assert itn.normalize("पचास प्रतिशत") == "50%"
    assert itn.normalize("पच्चीस प्रतिशत") == "25%"
    assert itn.normalize("50 percent") == "50%"

    # CRITICAL: 'अंडर' in NON-percentage context must NOT become 100
    assert itn.normalize("अंडर 19 क्रिकेट मैच") == "अंडर 19 क्रिकेट मैच"
    assert itn.normalize("कार के अंडर") == "कार के अंडर"
    assert itn.normalize("अंडर") == "अंडर"


# ============================================================================
# FAILURE 2: Phone Number Digit Preservation & String Representation
# ============================================================================


def test_failure_2_phone_number_digit_preservation() -> None:
    """Test B: Phone numbers preserve every digit, zero, and repetition without mathematical parsing."""
    itn = HindiITN()

    # Written phone numbers preserved exactly
    assert itn.normalize("फोन नंबर 9566850312") == "फोन नंबर 9566850312"
    assert itn.normalize("फोन नंबर 95665312") == "फोन नंबर 95665312"
    assert itn.normalize("9566850312") == "9566850312"
    assert itn.normalize("+91 9566850312") == "+91 9566850312"
    assert itn.normalize("+919566850312") == "+919566850312"

    # Spoken phone numbers with zeros and repeated digits
    spoken_phone = "फोन नंबर नौ पाँच छह छह आठ पाँच शून्य तीन एक दो"
    assert itn.normalize(spoken_phone) == "फोन नंबर 9566850312"

    # Mixed English/Hindi spoken tokens
    mixed_phone_1 = "फोन नंबर nine five double six eight five zero three one two"
    assert itn.normalize(mixed_phone_1) == "फोन नंबर 9566850312"

    mixed_phone_2 = "फोन नंबर 95668 पाँच zero three one two"
    assert itn.normalize(mixed_phone_2) == "फोन नंबर 9566850312"

    # Leading zero preservation
    leading_zero_phone = "फोन नंबर शून्य नौ आठ सात छह पाँच चार तीन दो एक"
    assert itn.normalize(leading_zero_phone) == "फोन नंबर 0987654321"


# ============================================================================
# FAILURE 3: 4 o'clock & Scale Rule Safety (No Spurious 1004 / 104)
# ============================================================================


def test_failure_3_scale_rule_safety_and_4_oclock() -> None:
    """Test C: '4 o'clock' and 'चार' must never introduce implicit 100 or 1000."""
    itn = HindiITN()

    # Evening 4 o'clock
    text_4pm = "मैं शाम के 4 बजे विद्यालय में शिक्षाग्रह संगठन"
    assert itn.normalize(text_4pm) == "मैं शाम के 4:00 बजे विद्यालय में शिक्षाग्रह संगठन"

    # Multi-occurrence sentence with dates and times
    multi_sent = "शाम के 4 बजे विद्यालय पहुंचे विद्यालय में शिक्षाग्रह संगठन और चर्चा 22 जनवरी 2026 में शाम के 4 बजे हुई थी"
    assert (
        itn.normalize(multi_sent)
        == "शाम के 4:00 बजे विद्यालय पहुंचे विद्यालय में शिक्षाग्रह संगठन और चर्चा 22 जनवरी 2026 में शाम के 4:00 बजे हुई थी"
    )

    # Spoken numbers must NEVER inject multipliers
    assert itn.normalize("चार बजे") == "4:00 बजे"
    assert itn.normalize("चार") == "4"
    assert itn.normalize("पाँच") == "5"
    assert itn.normalize("दस") == "10"
    assert itn.normalize("छह") == "6"

    # Grounded scale words ONLY produced when source text contains explicit scale
    assert itn.normalize("एक सौ चार") == "104"
    assert itn.normalize("एक हजार चार") == "1004"
    assert itn.normalize("एक सौ") == "100"
    assert itn.normalize("एक हजार") == "1000"


# ============================================================================
# FAILURE 4: Postposition 'के' Safety & 1000 Protection
# ============================================================================


def test_failure_4_postposition_ke_and_1000_protection() -> None:
    """Test D: 'मेरे घर के लिए' must not inject 1000; literal 1000 must be preserved."""
    itn = HindiITN()

    # Hindi genitive postposition 'के'
    assert itn.normalize("मेरे घर के लिए") == "मेरे घर के लिए"
    assert itn.normalize("घर के पास") == "घर के पास"
    assert itn.normalize("स्कूल के बच्चे") == "स्कूल के बच्चे"

    # Literal written digits 1000 must be preserved
    assert itn.normalize("मेरे घर 1000 लिए") == "मेरे घर 1000 लिए"
    assert itn.normalize("₹1000") == "₹1,000"
    assert itn.normalize("1000") == "1000"

    # Explicit spoken thousand
    assert itn.normalize("एक हजार रुपये") == "₹1,000"


# ============================================================================
# FAILURE 5: Ordinal vs Cardinal Separation & 'thusre' Safety
# ============================================================================


def test_failure_5_ordinal_cardinal_separation_and_thusre() -> None:
    """Test E: 'thusre' and natural Hindi ordinals must not be collapsed to cardinal integers."""
    itn = HindiITN()

    # Unknown/transliterated words must remain unchanged
    assert itn.normalize("thusre") == "thusre"
    assert itn.normalize("dusre") == "dusre"
    assert itn.normalize("doosre") == "doosre"

    # Natural Hindi words must NOT become raw digits 2 or 1
    assert itn.normalize("दूसरे दिन") == "दूसरे दिन"
    assert itn.normalize("दूसरे लोग") == "दूसरे लोग"
    assert itn.normalize("पहले") == "पहले"
    assert itn.normalize("पहला कदम") == "पहला कदम"


# ============================================================================
# Negative Vocabulary & Context Preservation Tests
# ============================================================================


def test_negative_vocabulary_preservation() -> None:
    """Test F: General words must not be spontaneously transformed into numbers."""
    itn = HindiITN()

    words = [
        "thusre",
        "school",
        "market",
        "ghar",
        "शाम",
        "विद्यालय",
        "शिक्षाग्रह",
        "संगठन",
        "मार्क",
        "लिए",
        "घर",
        "मेरे",
    ]
    for word in words:
        assert (
            itn.normalize(word) == word
        ), f"Word '{word}' was incorrectly normalized to '{itn.normalize(word)}'"


# ============================================================================
# Safety Invariants & Diagnostic Provenance
# ============================================================================


def test_safety_invariants_and_diagnostics() -> None:
    """Test G: Automated invariant assertions."""
    itn = HindiITN()

    # Invariant 1: No numeric entity without source number tokens
    diag_plain = itn.normalize("मेरे घर के लिए", debug=True)
    assert isinstance(diag_plain, dict)
    assert len(diag_plain.get("detected_entities", [])) == 0

    # Invariant 2: Phone number entities are strings
    diag_phone = itn.normalize("फोन नंबर 9566850312", debug=True)
    assert isinstance(diag_phone, dict)
    phone_entities = [
        e
        for e in diag_phone.get("detected_entities", [])
        if e["entity_type"] == "phone"
    ]
    assert len(phone_entities) >= 1
    assert phone_entities[0]["normalized"] == "9566850312"

    # Invariant 3: Single digit 'चार' has source provenance and no implicit scale
    diag_four = itn.normalize("चार", debug=True)
    assert isinstance(diag_four, dict)
    assert diag_four["normalized_text"] == "4"


# ============================================================================
# Cross-Language Verification: Tamil, Telugu, Kannada
# ============================================================================


def test_cross_language_zero_regression() -> None:
    """Test H: Verify Tamil, Telugu, and Kannada pipelines remain 100% functional."""
    ta = TamilITN()
    te = TeluguITN()
    kn = KannadaITN()

    # Tamil
    assert ta.normalize("இரண்டு") == "2"
    assert ta.normalize("இரண்டு நூறு ரூபாய்") == "₹200"
    assert ta.normalize("ஐந்து சதவீதம்") == "5%"
    assert ta.normalize("மூன்று புள்ளி ஒன்று நான்கு") == "3.14"
    assert (
        ta.normalize("என் போன் நம்பர் ஒன்பது எட்டு ஏழு ஆறு ஐந்து நான்கு மூன்று இரண்டு ஒன்று பூஜ்யம்")
        == "என் போன் நம்பர் 9876543210"
    )

    # Telugu
    assert te.normalize("రెండు") == "2"
    assert te.normalize("రెండు వందల రూపాయలు") == "₹200"
    assert te.normalize("ఐదు శాతం") == "5%"
    assert (
        te.normalize("నా ఫోన్ నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా ఉంది")
        == "నా ఫోన్ నంబర్ 9876543210 ఉంది"
    )

    # Kannada
    assert kn.normalize("ಎರಡು") == "2"
    assert kn.normalize("ಎರಡು ನೂರು ರೂಪಾಯಿ") == "₹200"
    assert kn.normalize("ಐದು ಶೇಕಡಾ") == "5%"
    assert (
        kn.normalize("ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ಒಂಬತ್ತು ಎಂಟು ಏಳು ಆರು ಐದು ನಾಲ್ಕು ಮೂರು ಎರಡು ಒಂದು ಸೊನ್ನೆ")
        == "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ 9876543210"
    )
