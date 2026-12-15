"""Regression test suite for reopened Telugu ITN year normalization and numeric time expressions.

Covers:
    - Case 1: Four-digit years, bound locative suffix 'లో', spaced 'లో', hybrid ASR forms, and spoken years.
    - Case 2: Numeric times (HH:MM, HH:MM:SS, AM/PM, am/pm), spoken inflected times (నిమిషాలకు, నిమిషానికి),
              and colloquial spoken times (పదీ పదికి).
    - Boundary and distinction tests: ordinary number expressions that share digits/words without being times.
    - Idempotency across all reported and boundary forms.
    - Public API parity: TeluguITN, IndicITN('te'), and normalize_text(..., 'te').
"""

from indic_itn import IndicITN, TeluguITN, normalize_text

# ==============================================================================
# Case 1: Four-Digit Years and Suffix 'లో' Handling
# ==============================================================================


def test_telugu_case1_year_with_lo_preservation() -> None:
    """Pre-transcribed numeric 4-digit years with attached and spaced 'లో' remain intact."""
    itn = TeluguITN()

    # Exact reopened report target: "1998 లో పుట్టాను"
    assert itn.normalize("1998 లో పుట్టాను") == "1998 లో పుట్టాను"
    assert itn.normalize("నేను 1998 లో పుట్టాను") == "నేను 1998 లో పుట్టాను"

    # Attached 'లో' convention: "1998లో పుట్టాను"
    assert itn.normalize("1998లో పుట్టాను") == "1998లో పుట్టాను"
    assert itn.normalize("నేను 1998లో పుట్టాను") == "నేను 1998లో పుట్టాను"

    # Other years with attached suffix 'లో'
    assert itn.normalize("2003లో") == "2003లో"
    assert itn.normalize("నేను 2003లో పుట్టాను") == "నేను 2003లో పుట్టాను"
    assert itn.normalize("2000లో") == "2000లో"
    assert itn.normalize("2010లో") == "2010లో"
    assert itn.normalize("2024లో") == "2024లో"
    assert itn.normalize("2025లో") == "2025లో"

    # Standalone years without suffix
    assert itn.normalize("1998") == "1998"
    assert itn.normalize("2000") == "2000"
    assert itn.normalize("2003") == "2003"
    assert itn.normalize("2024") == "2024"


def test_telugu_case1_hybrid_asr_and_spoken_years() -> None:
    """Hybrid ASR year transcripts and spoken year words normalize cleanly."""
    itn = TeluguITN()

    # Reported actual output from hybrid ASR: "పంతొమ్మిద తొంభై 8లో పుట్టాను"
    assert itn.normalize("పంతొమ్మిద తొంభై 8లో పుట్టాను") == "1998 లో పుట్టాను"
    assert itn.normalize("పంతొమ్మిది తొంభై 8లో పుట్టాను") == "1998 లో పుట్టాను"
    assert itn.normalize("19 తొంభై 8లో పుట్టాను") == "1998 లో పుట్టాను"
    assert itn.normalize("పంతొమ్మిద తొంబై 8లో పుట్టాను") == "1998 లో పుట్టాను"
    assert itn.normalize("పంతొమ్మిద తొంభై 8 లో పుట్టాను") == "1998 లో పుట్టాను"

    # Spoken century year expressions with attached 'లో'
    assert itn.normalize("పంతొమ్మిది తొంభై ఎనిమిదిలో పుట్టాను") == "1998లో పుట్టాను"
    assert itn.normalize("పంతొమ్మిది వందల తొంభై ఎనిమిదిలో పుట్టాను") == "1998లో పుట్టాను"

    # Spoken century year expressions with spaced 'లో'
    assert itn.normalize("పంతొమ్మిది తొంభై ఎనిమిది లో పుట్టాను") == "1998 లో పుట్టాను"
    assert itn.normalize("పంతొమ్మిది వందల తొంభై ఎనిమిది లో పుట్టాను") == "1998 లో పుట్టాను"

    # Prior established year expressions remain fully functional
    assert itn.normalize("నేను రెండు వేల మూడులో పుట్టాను") == "నేను 2003లో పుట్టాను"
    assert itn.normalize("నేను 2000 మూడులో పుట్టాను") == "నేను 2003లో పుట్టాను"
    assert itn.normalize("నేను 2000 3లో పుట్టాను") == "నేను 2003లో పుట్టాను"
    assert itn.normalize("నేను రెండు వేల ఒకటిలో పుట్టాను") == "నేను 2001లో పుట్టాను"
    assert itn.normalize("నేను 2000 ఒకటిలో పుట్టాను") == "నేను 2001లో పుట్టాను"
    assert itn.normalize("అతను రెండు వేల ఇరవై ఐదులో వచ్చాడు") == "అతను 2025లో వచ్చాడు"


# ==============================================================================
# Case 2: Numeric Time Expressions and Telugu Spoken Time
# ==============================================================================


def test_telugu_case2_numeric_time_preservation() -> None:
    """Pre-transcribed numeric time formats remain intact with exact casing preserved."""
    itn = TeluguITN()

    # Exact reopened report target: "10:10 AM"
    assert itn.normalize("10:10 AM") == "10:10 AM"
    assert itn.normalize("10:10 AM నాకు ముహూర్తం") == "10:10 AM నాకు ముహూర్తం"

    # Standard numeric times
    assert itn.normalize("10:10") == "10:10"
    assert itn.normalize("9:30 AM") == "9:30 AM"
    assert itn.normalize("12:45 PM") == "12:45 PM"

    # Lowercase am/pm preservation
    assert itn.normalize("10:10 am") == "10:10 am"
    assert itn.normalize("9:30 am") == "9:30 am"
    assert itn.normalize("12:45 pm") == "12:45 pm"

    # Times with seconds (:SS)
    assert itn.normalize("10:10:00 AM") == "10:10:00 AM"
    assert itn.normalize("10:10:00") == "10:10:00"
    assert itn.normalize("5:30:15 PM") == "5:30:15 PM"


def test_telugu_case2_spoken_time_expressions() -> None:
    """Telugu spoken time expressions and inflected minute suffixes normalize cleanly."""
    itn = TeluguITN()

    # Hour + minute with inflected 'నిమిషాలకు' / 'నిమిషానికి'
    assert (
        itn.normalize("10 గంటల 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది")
        == "10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది"
    )
    assert itn.normalize("10 గంటల 10 నిమిషాలకు") == "10:10 నిమిషాలకు"
    assert itn.normalize("10 గంటల 10 నిమిషానికి") == "10:10 నిమిషానికి"
    assert (
        itn.normalize("పది గంటల పది నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది")
        == "10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది"
    )
    assert itn.normalize("పది గంటల పది నిమిషాలకు") == "10:10 నిమిషాలకు"
    assert itn.normalize("పది గంటల పది నిమిషానికి") == "10:10 నిమిషానికి"

    # Standard spoken time without inflection
    assert itn.normalize("10 గంటల 10 నిమిషాలు") == "10:10"
    assert itn.normalize("పది గంటల పది నిమిషాలు") == "10:10"
    assert itn.normalize("ఐదు గంటల ముప్పై నిమిషాలు") == "5:30"
    assert itn.normalize("ఐదు గంటల ఇరవై నిమిషాలకు రండి") == "5:20 నిమిషాలకు రండి"

    # Colloquial spoken time: 'పదీ పదికి' -> '10:10 కి'
    assert itn.normalize("పదీ పదికి నాకు ముహూర్తం") == "10:10 కి నాకు ముహూర్తం"
    assert itn.normalize("ఐదీ ఇరవైకి రండి") == "5:20 కి రండి"
    assert itn.normalize("పన్నెండూ ముప్పైకి రండి") == "12:30 కి రండి"


def test_telugu_ordinary_number_expressions_boundary() -> None:
    """Ordinary Telugu number expressions containing 10 or other numerals must not be mistaken for times."""
    itn = TeluguITN()

    assert itn.normalize("10 మంది పిల్లలు") == "10 మంది పిల్లలు"
    assert itn.normalize("పది మంది పిల్లలు") == "10 మంది పిల్లలు"
    assert itn.normalize("10 పుస్తకాలు") == "10 పుస్తకాలు"
    assert itn.normalize("పది పుస్తకాలు") == "10 పుస్తకాలు"
    assert itn.normalize("10 రూపాయలు") == "₹10"
    assert itn.normalize("పది రూపాయలు") == "₹10"
    assert itn.normalize("10 రోజులు") == "10 రోజులు"
    assert itn.normalize("పది రోజులు") == "10 రోజులు"
    assert itn.normalize("10 కిలోలు") == "10 కిలోలు"

    # Dative marker 'కి' on ordinary count nouns
    assert itn.normalize("పది మందికి ఇవ్వండి") == "10 మందికి ఇవ్వండి"
    assert itn.normalize("నాకు పదికి పది మార్కులు వచ్చాయి") == "నాకు పదికి 10 మార్కులు వచ్చాయి"

    # Minute durations (not clock times)
    assert itn.normalize("5 నిమిషాలు") == "5 నిమిషాలు"
    assert itn.normalize("ఐదు నిమిషాలు") == "5 నిమిషాలు"
    assert itn.normalize("10 నిమిషాలు") == "10 నిమిషాలు"
    assert itn.normalize("పది నిమిషాలు") == "10 నిమిషాలు"
    assert itn.normalize("5 నిమిషాలకు") == "5 నిమిషాలకు"
    assert itn.normalize("ఐదు నిమిషాలకు") == "5 నిమిషాలకు"


# ==============================================================================
# Pipeline Idempotency & Public API Parity
# ==============================================================================


def test_telugu_case1_and_case2_idempotence() -> None:
    """All reported and surrounding regression cases must be strictly idempotent."""
    itn = TeluguITN()

    cases = [
        "1998 లో పుట్టాను",
        "1998లో పుట్టాను",
        "2003లో",
        "2000లో",
        "2010లో",
        "2024లో",
        "1998",
        "పంతొమ్మిద తొంభై 8లో పుట్టాను",
        "పంతొమ్మిది తొంభై 8లో పుట్టాను",
        "పంతొమ్మిది తొంభై ఎనిమిదిలో పుట్టాను",
        "పంతొమ్మిది వందల తొంభై ఎనిమిది లో పుట్టాను",
        "10:10 AM",
        "10:10",
        "10:10 AM నాకు ముహూర్తం",
        "10 గంటల 10 నిమిషాలకు",
        "10 గంటల 10 నిమిషాలు",
        "10 గంటల 10 నిమిషానికి",
        "పది గంటల పది నిమిషాలకు",
        "9:30 AM",
        "12:45 PM",
        "10:10:00 AM",
        "10:10:00",
        "పదీ పదికి నాకు ముహూర్తం",
    ]
    for text in cases:
        pass1 = itn.normalize(text)
        pass2 = itn.normalize(pass1)
        assert (
            pass1 == pass2
        ), f"Idempotence failed for '{text}': {pass1!r} != {pass2!r}"


def test_telugu_public_api_parity() -> None:
    """Parity between TeluguITN, IndicITN('te'), and normalize_text(..., 'te')."""
    cases = [
        "1998 లో పుట్టాను",
        "1998లో పుట్టాను",
        "2003లో",
        "2000లో",
        "2010లో",
        "2024లో",
        "1998",
        "పంతొమ్మిద తొంభై 8లో పుట్టాను",
        "10:10 AM",
        "10:10",
        "10:10 AM నాకు ముహూర్తం",
        "10 గంటల 10 నిమిషాలకు",
        "10 గంటల 10 నిమిషాలు",
        "9:30 AM",
        "12:45 PM",
        "పదీ పదికి నాకు ముహూర్తం",
    ]
    for text in cases:
        r_telugu = TeluguITN().normalize(text)
        r_indic = IndicITN(lang="te").normalize(text)
        r_public = normalize_text(text, "te")
        assert (
            r_telugu == r_indic == r_public
        ), f"Parity mismatch for '{text}': telugu={r_telugu!r}, indic={r_indic!r}, public={r_public!r}"
