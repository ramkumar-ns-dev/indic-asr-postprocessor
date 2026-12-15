"""Regression test suite for Telugu ITN language-specific bug audit and fixes.

Covers:
    Group A: Birth year and year preservation (2003లో, 1998లో, 2025లో, spoken years with suffix 'లో')
    Group B: Telugu number-five variants (ఐదు, అయిదు, candidate ASR forms అఐదు, యిదు)
    Group C: Mixed numeric and spoken-number ranges (నడుమ, నుంచి, నుండి, వరకు)
    Group D: Telugu time handling (HH:MM, AM/PM, నిమిషాలకు, spoken time expressions)
    Group E: Negative and cross-feature regression protection (minus numbers, currency, dates, ordinals)
"""

from indic_itn import TeluguITN

# ==============================================================================
# Group A: Year Preservation and Suffix 'లో' Handling
# ==============================================================================


def test_telugu_year_preservation_existing_numeric() -> None:
    """Pre-transcribed 4-digit numeric years with attached 'లో' must be preserved."""
    itn = TeluguITN()

    assert itn.normalize("నేను 2003లో పుట్టాను") == "నేను 2003లో పుట్టాను"
    assert itn.normalize("నేను 1998లో పుట్టాను") == "నేను 1998లో పుట్టాను"
    assert itn.normalize("అతను 2025లో వచ్చాడు") == "అతను 2025లో వచ్చాడు"
    assert itn.normalize("2000లో") == "2000లో"
    assert itn.normalize("2003లో") == "2003లో"
    assert itn.normalize("2025లో") == "2025లో"
    assert itn.normalize("1998లో") == "1998లో"

    # Year with space before 'లో' preserved as spaced
    assert itn.normalize("నేను 2003 లో పుట్టాను") == "నేను 2003 లో పుట్టాను"


def test_telugu_spoken_year_normalization() -> None:
    """Spoken Telugu years with bound 'లో' must normalize to 4-digit year with attached 'లో'."""
    itn = TeluguITN()

    # Spoken year expressions
    assert itn.normalize("నేను రెండు వేల మూడులో పుట్టాను") == "నేను 2003లో పుట్టాను"
    assert itn.normalize("నేను రెండు వేల ఒకటిలో పుట్టాను") == "నేను 2001లో పుట్టాను"
    assert itn.normalize("అతను రెండు వేల ఇరవై ఐదులో వచ్చాడు") == "అతను 2025లో వచ్చాడు"
    assert itn.normalize("అతను రెండు వేల ఇరవై అయిదులో వచ్చాడు") == "అతను 2025లో వచ్చాడు"

    # ASR partial numeric years followed by spoken or digit + 'లో'
    assert itn.normalize("నేను 2000 మూడులో పుట్టాను") == "నేను 2003లో పుట్టాను"
    assert itn.normalize("నేను 2000 ఒకటిలో పుట్టాను") == "నేను 2001లో పుట్టాను"
    assert itn.normalize("నేను 2000 3లో పుట్టాను") == "నేను 2003లో పుట్టాను"
    assert itn.normalize("నేను 2000 1లో పుట్టాను") == "నేను 2001లో పుట్టాను"


def test_telugu_general_numeral_locative_suffix() -> None:
    """Telugu numerals followed by bound locative 'లో' normalize cleanly without losing suffix."""
    itn = TeluguITN()

    assert itn.normalize("తరగతి మూడులో") == "తరగతి 3లో"
    assert itn.normalize("గది రెండులో") == "గది 2లో"
    assert itn.normalize("పాఠం ఒకటిలో") == "పాఠం 1లో"
    assert itn.normalize("ఐదులో") == "5లో"
    assert itn.normalize("అయిదులో") == "5లో"

    # Non-numeral words ending in 'లో' must NOT be affected
    assert itn.normalize("ఇంటిలో") == "ఇంటిలో"
    assert itn.normalize("బడిలో") == "బడిలో"
    assert itn.normalize("కాలేజీలో") == "కాలేజీలో"
    assert itn.normalize("పుట్టాను") == "పుట్టాను"


def test_telugu_year_normalization_idempotence() -> None:
    """Year normalization must be idempotent across multiple passes."""
    itn = TeluguITN()

    cases = [
        "నేను 2003లో పుట్టాను",
        "నేను 1998లో పుట్టాను",
        "అతను 2025లో వచ్చాడు",
        "2000లో",
        "నేను రెండు వేల మూడులో పుట్టాను",
        "నేను 2000 మూడులో పుట్టాను",
    ]
    for text in cases:
        pass1 = itn.normalize(text)
        pass2 = itn.normalize(pass1)
        assert pass1 == pass2, f"Failed idempotence for '{text}': {pass1} != {pass2}"


# ==============================================================================
# Group B: Telugu Number-Five Variants
# ==============================================================================


def test_telugu_number_five_standard_aidu() -> None:
    """Test standard Telugu form 'ఐదు'."""
    itn = TeluguITN()

    # Standalone
    assert itn.normalize("ఐదు") == "5"

    # Number followed by నుంచి / నుండి
    assert itn.normalize("ఐదు నుంచి 10 పేజీలు") == "5 నుంచి 10 పేజీలు"
    assert itn.normalize("ఐదు నుండి 10") == "5 నుండి 10"

    # Number followed by nouns / units
    assert itn.normalize("ఐదు పేజీలు") == "5 పేజీలు"
    assert itn.normalize("ఐదు కేజీలు") == "5 కేజీలు"

    # Negative temperature
    assert itn.normalize("మైనస్ ఐదు డిగ్రీలు") == "-5 డిగ్రీలు"
    assert itn.normalize("మైనస్ ఐదు") == "-5"


def test_telugu_number_five_variant_ayidu() -> None:
    """Test legitimate standard Telugu orthographic variant 'అయిదు'."""
    itn = TeluguITN()

    # Standalone
    assert itn.normalize("అయిదు") == "5"

    # Number followed by నుంచి / నుండి
    assert itn.normalize("అయిదు నుంచి 10 పేజీలు") == "5 నుంచి 10 పేజీలు"
    assert itn.normalize("అయిదు నుండి 10") == "5 నుండి 10"

    # In full sentence with postpositions and units
    assert (
        itn.normalize("నేను అయిదు నుంచి 10 పేజీల వరకు చదివాను")
        == "నేను 5 నుంచి 10 పేజీల వరకు చదివాను"
    )

    # Number followed by nouns / units
    assert itn.normalize("అయిదు పేజీలు") == "5 పేజీలు"
    assert itn.normalize("అయిదు కేజీలు") == "5 కేజీలు"

    # Compound numbers with అయిదు
    assert itn.normalize("ఇరవై అయిదు") == "25"
    assert itn.normalize("ముప్పై అయిదు") == "35"
    assert itn.normalize("నలభై అయిదు") == "45"
    assert itn.normalize("యాభై అయిదు") == "55"

    # Negative temperature context
    assert itn.normalize("ఈ రోజు ఉష్ణోగ్రత మైనస్ అయిదు డిగ్రీలు") == "ఈ రోజు ఉష్ణోగ్రత -5 డిగ్రీలు"
    assert itn.normalize("మైనస్ అయిదు డిగ్రీలు") == "-5 డిగ్రీలు"
    assert itn.normalize("మైనస్ అయిదు") == "-5"


def test_telugu_number_five_asr_variant_aaidu() -> None:
    """Test candidate ASR variant 'అఐదు' (glottal stutter/concatenation artifact)."""
    itn = TeluguITN()

    # Standalone
    assert itn.normalize("అఐదు") == "5"

    # In reported sentence context
    assert (
        itn.normalize("నేను అఐదు నుంచి 10 పేజీల వరకు చదివాను")
        == "నేను 5 నుంచి 10 పేజీల వరకు చదివాను"
    )
    assert itn.normalize("అఐదు నుంచి 10 పేజీలు") == "5 నుంచి 10 పేజీలు"


def test_telugu_number_five_asr_variant_yidu() -> None:
    """Test candidate ASR variant 'యిదు' (colloquial phonetic initial-glide artifact)."""
    itn = TeluguITN()

    # Standalone
    assert itn.normalize("యిదు") == "5"

    # In reported sentence context
    assert itn.normalize("నేను యిదు నుంచి 10 పేజీలు చదివాను") == "నేను 5 నుంచి 10 పేజీలు చదివాను"
    assert itn.normalize("యిదు నుంచి 10 పేజీలు") == "5 నుంచి 10 పేజీలు"


# ==============================================================================
# Group C: Mixed Numeric and Spoken-Number Ranges
# ==============================================================================


def test_telugu_mixed_numeric_and_spoken_ranges() -> None:
    """Range normalization must preserve both endpoints and retain Telugu context."""
    itn = TeluguITN()

    # Both endpoints numeric
    assert itn.normalize("2 నుంచి 3 కేజీలు") == "2 నుంచి 3 కేజీలు"
    assert itn.normalize("నేను 2 నుంచి 3 కేజీలు చదివాను") == "నేను 2 నుంచి 3 కేజీలు చదివాను"
    assert itn.normalize("5 నుంచి 10 పేజీలు") == "5 నుంచి 10 పేజీలు"

    # Mixed spoken and numeric endpoints
    assert itn.normalize("ఐదు నుంచి 10 పేజీలు") == "5 నుంచి 10 పేజీలు"
    assert itn.normalize("అయిదు నుంచి 10 పేజీలు") == "5 నుంచి 10 పేజీలు"
    assert itn.normalize("యిదు నుంచి 10 పేజీలు") == "5 నుంచి 10 పేజీలు"
    assert itn.normalize("5 నుంచి పది పేజీలు") == "5 నుంచి 10 పేజీలు"

    # Spoken-spoken endpoints
    assert itn.normalize("ఐదు నుంచి పది పేజీలు") == "5 నుంచి 10 పేజీలు"
    assert itn.normalize("రెండు నుండి మూడు కేజీలు") == "2 నుండి 3 కేజీలు"

    # Range with వరకు
    assert (
        itn.normalize("నేను అఐదు నుంచి 10 పేజీల వరకు చదివాను")
        == "నేను 5 నుంచి 10 పేజీల వరకు చదివాను"
    )
    assert itn.normalize("పేజీలు ఐదు నుంచి పది వరకు చదవండి") == "పేజీలు 5 నుంచి 10 వరకు చదవండి"
    assert itn.normalize("పేజీలు 5 నుండి 10 వరకు చదవండి") == "పేజీలు 5 నుండి 10 వరకు చదవండి"

    # Unit preservation
    assert itn.normalize("2 నుంచి 3 కిలోలు") == "2 నుంచి 3 కిలోలు"
    assert itn.normalize("రెండు నుంచి మూడు కిలోమీటర్లు") == "2 నుంచి 3 కిలోమీటర్లు"


# ==============================================================================
# Group D: Telugu Time Handling
# ==============================================================================


def test_telugu_time_numeric_preservation() -> None:
    """Pre-transcribed HH:MM times and AM/PM strings must remain intact."""
    itn = TeluguITN()

    assert itn.normalize("10:00") == "10:00"
    assert itn.normalize("10:10") == "10:10"
    assert itn.normalize("10:30") == "10:30"
    assert itn.normalize("12:45") == "12:45"
    assert itn.normalize("10:10 am") == "10:10 am"
    assert itn.normalize("10:10 am i need to do work") == "10:10 am i need to do work"

    # Numeric time followed by Telugu prose
    assert (
        itn.normalize("10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది")
        == "10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది"
    )

    # Pre-existing 10:00 followed by minutes preserved without inventing minutes
    assert (
        itn.normalize("10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది")
        == "10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది"
    )


def test_telugu_spoken_time_with_nimishalaku() -> None:
    """Spoken Telugu time with inflected 'నిమిషాలకు' normalizes to HH:MM followed by 'నిమిషాలకు'."""
    itn = TeluguITN()

    assert (
        itn.normalize("10 గంటల 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది")
        == "10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది"
    )
    assert (
        itn.normalize("పది గంటల పది నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది")
        == "10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది"
    )
    assert itn.normalize("ఐదు గంటల ఇరవై నిమిషాలకు రండి") == "5:20 నిమిషాలకు రండి"


def test_telugu_spoken_time_standard() -> None:
    """Standard spoken Telugu time without inflection normalizes to HH:MM."""
    itn = TeluguITN()

    assert itn.normalize("10 గంటల 10 నిమిషాలు") == "10:10"
    assert itn.normalize("పది గంటల పది నిమిషాలు") == "10:10"
    assert itn.normalize("ఐదు గంటల ముప్పై నిమిషాలు") == "5:30"
    assert itn.normalize("ఏడు గంటలకు") == "7:00"


def test_telugu_standalone_minute_durations() -> None:
    """Standalone minute expressions must not be mistaken for clock times."""
    itn = TeluguITN()

    assert itn.normalize("5 నిమిషాలు") == "5 నిమిషాలు"
    assert itn.normalize("ఐదు నిమిషాలు") == "5 నిమిషాలు"
    assert itn.normalize("5 నిమిషాలకు") == "5 నిమిషాలకు"
    assert itn.normalize("ఐదు నిమిషాలకు") == "5 నిమిషాలకు"


# ==============================================================================
# Group E: Negative and Cross-Feature Regression Protection
# ==============================================================================


def test_telugu_negative_number_regressions() -> None:
    """Retest Telugu negative numbers with both 'ఐదు' and 'అయిదు'."""
    itn = TeluguITN()

    assert itn.normalize("మైనస్ ఐదు") == "-5"
    assert itn.normalize("మైనస్ అయిదు") == "-5"
    assert itn.normalize("మైనస్ ఐదు డిగ్రీలు") == "-5 డిగ్రీలు"
    assert itn.normalize("మైనస్ అయిదు డిగ్రీలు") == "-5 డిగ్రీలు"
    assert itn.normalize("మైనస్ పది") == "-10"

    # Signed ranges
    assert itn.normalize("-5 నుంచి 10 డిగ్రీలు") == "-5 నుంచి 10 డిగ్రీలు"
    assert itn.normalize("మైనస్ 5 నుంచి 10") == "-5 నుంచి 10"


def test_telugu_cross_entity_preservation() -> None:
    """Ensure dates, phone numbers, currency, ordinals, and prose remain intact."""
    itn = TeluguITN()

    # Dates
    assert itn.normalize("ఇరవై ఐదు డిసెంబర్ రెండు వేల ఇరవై ఐదు") == "25 డిసెంబర్ 2025"
    assert itn.normalize("డిసెంబర్ ఇరవై ఐదు") == "డిసెంబర్ 25"

    # Phone numbers
    assert (
        itn.normalize("నా నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా")
        == "నా నంబర్ 9876543210"
    )

    # Currency
    assert itn.normalize("ఐదు లక్షల అరవై వేల రూపాయలు") == "₹5,60,000"
    assert itn.normalize("రెండు వందల రూపాయలు") == "₹200"

    # Ordinals
    assert itn.normalize("నేను రెండో స్థానంలో వచ్చాను") == "నేను 2 స్థానంలో వచ్చాను"
    assert itn.normalize("నేను మొదటి స్థానంలో ఉన్నాను") == "నేను 1 స్థానంలో ఉన్నాను"

    # Prose preservation
    assert itn.normalize("నేను స్కూల్ కి వెళ్లాను") == "నేను స్కూల్ కి వెళ్లాను"
    assert itn.normalize("మార్కెట్ లో కొన్నాను") == "మార్కెట్ లో కొన్నాను"
