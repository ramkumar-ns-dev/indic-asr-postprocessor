"""Unit tests for the TimeParser and time normalization flow."""

from indic_itn import HindiITN
from indic_itn.base import Entity
from indic_itn.parsers.time import TimeParser


def test_time_parser_standalone() -> None:
    """Verify TimeParser formats spoken time expressions correctly."""
    parser = TimeParser()

    # Spoken hour and minute
    entity1 = Entity("पाँच बजकर तीस मिनट", "time", 0, 19)
    assert parser.parse(entity1) == "5:30"

    # Spoken hour and padded single digit minute
    entity2 = Entity("पाँच बजकर पाँच मिनट", "time", 0, 19)
    assert parser.parse(entity2) == "5:05"

    # Spoken hour only
    entity3 = Entity("सात बजे", "time", 0, 7)
    assert parser.parse(entity3) == "7:00 बजे"

    # Modifier "डेढ़"
    entity4 = Entity("डेढ़ बजे", "time", 0, 8)
    assert parser.parse(entity4) == "1:30 बजे"

    # Modifier "डेढ़" (alternative spelling)
    entity4_alt = Entity("डेढ़ बजे", "time", 0, 8)
    assert parser.parse(entity4_alt) == "1:30 बजे"

    # Modifier "ढाई"
    entity5 = Entity("ढाई बजे", "time", 0, 8)
    assert parser.parse(entity5) == "2:30 बजे"

    # Modifier "साढ़े"
    entity6 = Entity("साढ़े पांच बजे", "time", 0, 14)
    assert parser.parse(entity6) == "5:30 बजे"

    # Modifier "सवा"
    entity7 = Entity("सवा पांच", "time", 0, 8)
    assert parser.parse(entity7) == "5:15"

    # Modifier "पौने" normal case
    entity8 = Entity("पौने छह", "time", 0, 7)
    assert parser.parse(entity8) == "5:45"

    # Modifier "पौने" two
    entity9 = Entity("पौने दो", "time", 0, 7)
    assert parser.parse(entity9) == "1:45"

    # Modifier "पौने" one
    entity10 = Entity("पौने एक", "time", 0, 7)
    assert parser.parse(entity10) == "12:45"

    # Period prefix
    entity11 = Entity("सुबह पांच बजे", "time", 0, 13)
    assert parser.parse(entity11) == "सुबह 5:00 बजे"

    # Period suffix
    entity12 = Entity("5 pm", "time", 0, 4)
    assert parser.parse(entity12) == "5:00 pm"

    # Duration fallback
    entity13 = Entity("पांच मिनट", "time", 0, 9)
    assert parser.parse(entity13) == "5 मिनट"

    # General fallback
    entity14 = Entity("कोई समय", "time", 0, 7)
    assert parser.parse(entity14) == "कोई समय"

    # Modifier period prefix
    entity15 = Entity("सुबह साढ़े पांच", "time", 0, 15)
    assert parser.parse(entity15) == "सुबह 5:30"

    # Modifier period suffix
    entity16 = Entity("साढ़े पांच pm", "time", 0, 12)
    assert parser.parse(entity16) == "5:30 pm"

    # Bajkar period prefix
    entity17 = Entity("सुबह पांच बजकर तीस मिनट", "time", 0, 24)
    assert parser.parse(entity17) == "सुबह 5:30"

    # Bajkar period suffix
    entity18 = Entity("पांच बजकर तीस मिनट pm", "time", 0, 21)
    assert parser.parse(entity18) == "5:30 pm"

    # Baje period suffix
    entity19 = Entity("पांच बजे pm", "time", 0, 11)
    assert parser.parse(entity19) == "5:00 pm"

    # Period + number prefix
    entity20 = Entity("सुबह पांच", "time", 0, 9)
    assert parser.parse(entity20) == "सुबह 5:00"

    # Devanagari period suffix with split tokens
    entity21 = Entity("पाँच बीस पी एम", "time", 0, 14)
    assert parser.parse(entity21) == "5:20 pm"

    # Devanagari period suffix AM
    entity22 = Entity("पाँच बीस ए.एम.", "time", 0, 14)
    assert parser.parse(entity22) == "am 5:20" or parser.parse(entity22) == "5:20 am"

    # Single-token Devanagari period suffix
    entity23 = Entity("पाँच पीएम", "time", 0, 9)
    assert parser.parse(entity23) == "5:00 pm"

    # Single-token Devanagari period suffix AM
    entity24 = Entity("पाँच एएम", "time", 0, 8)
    assert parser.parse(entity24) == "5:00 am"

    # Two-token period prefix
    entity25 = Entity("ए एम पाँच", "time", 0, 9)
    assert parser.parse(entity25) == "am 5:00"

    # Two-token period prefix with double-number clock sequence
    entity26 = Entity("ए एम पाँच बीस", "time", 0, 13)
    assert parser.parse(entity26) == "am 5:20"


def test_time_normalization_pipeline() -> None:
    """Verify time normalization matches in full sentence contexts."""
    processor = HindiITN()

    text1 = "वह पाँच बजकर तीस मिनट पर आएगा"
    assert processor.normalize(text1) == "वह 5:30 पर आएगा"

    text2 = "मीटिंग सात बजे है"
    assert processor.normalize(text2) == "मीटिंग 7:00 बजे है"

    text3 = "फिल्म सवा पांच बजे शुरू होगी"
    assert processor.normalize(text3) == "फिल्म 5:15 बजे शुरू होगी"

    text4 = "हम सुबह पांच बजे उठते हैं"
    assert processor.normalize(text4) == "हम सुबह 5:00 बजे उठते हैं"

    text5 = "वह ढाई बजे आएगा"
    assert processor.normalize(text5) == "वह 2:30 बजे आएगा"

    text6 = "समय पाँच बीस पी एम हुआ है"
    assert processor.normalize(text6) == "समय 5:20 pm हुआ है"

    text7 = "वह पाँच पीएम पर आएगा"
    assert processor.normalize(text7) == "वह 5:00 pm पर आएगा"

    text8 = "समय पाँच बीस ए.एम. हुआ है"
    assert processor.normalize(text8) == "समय 5:20 am हुआ है"


def compute_context_preservation_accuracy(
    input_text: str,
    output_text: str,
    unrelated_tokens: list[str],
) -> float:
    """Calculate percentage of non-normalized source tokens that remain in the output."""
    if not unrelated_tokens:
        return 100.0
    preserved = sum(1 for tok in unrelated_tokens if tok in output_text)
    return (preserved / len(unrelated_tokens)) * 100.0


def test_critical_baje_context_preservation_suite() -> None:
    """Verify all 16 time & contextual preservation requirements from critical user request."""
    itn = HindiITN()

    # 1. शाम के 4 बजे -> शाम के 4:00 बजे
    assert itn.normalize("शाम के 4 बजे") == "शाम के 4:00 बजे"

    # 2. शाम के 4:00 बजे -> शाम के 4:00 बजे
    assert itn.normalize("शाम के 4:00 बजे") == "शाम के 4:00 बजे"

    # 3. सुबह के 8 बजे -> सुबह के 8:00 बजे
    assert itn.normalize("सुबह के 8 बजे स्कूल गई") == "सुबह के 8:00 बजे स्कूल गई"

    # 4. रात के 10 बजे -> रात के 10:00 बजे
    assert itn.normalize("रात के 10 बजे घर पहुंचे") == "रात के 10:00 बजे घर पहुंचे"

    # 5. दोपहर के 2 बजे -> दोपहर के 2:00 बजे
    assert itn.normalize("दोपहर के 2 बजे बैठक हुई") == "दोपहर के 2:00 बजे बैठक हुई"

    # 6. 4 बजे -> 4:00 बजे
    assert itn.normalize("4 बजे") == "4:00 बजे"

    # 7. 4:00 बजे -> 4:00 बजे
    assert itn.normalize("4:00 बजे") == "4:00 बजे"

    # 8. 4:00 -> 4:00 (do not add बजे)
    assert itn.normalize("4:00") == "4:00"

    # 9. शाम 4 PM -> शाम 4:00 pm (do not add बजे)
    assert itn.normalize("शाम 4 PM") in ("शाम 4:00 pm", "शाम 4:00 PM")

    # 10. शाम के 4 PM -> शाम के 4:00 pm विद्यालय पहुंची
    assert itn.normalize("शाम के 4 PM विद्यालय पहुंची") in (
        "शाम के 4:00 pm विद्यालय पहुंची",
        "शाम के 4:00 PM विद्यालय पहुंची",
    )

    # 11. 4 बजकर 30 मिनट -> 4:30
    assert itn.normalize("4 बजकर 30 मिनट") == "4:30"
    assert (
        itn.normalize("शाम के 4 बजकर 30 मिनट विद्यालय पहुंची") == "शाम के 4:30 विद्यालय पहुंची"
    )

    # 12. Full production acceptance test
    prod_input = (
        "मैं शाम के 4 बजे विद्यालय पहुंची विद्यालय में अः शिक्षा ग्रह संगठन और "
        "चर्चा 22 जनवरी 2026 में शाम के 4 बजे हुई थी उसके लिए काफी सारे लोग "
        "चर्चा में शामिल हुए थे स्कूल से लेकर जाने के लिए सर पंच उप सरपंच और भी कई सदस्य आए थे"
    )
    expected_prod = (
        "मैं शाम के 4:00 बजे विद्यालय पहुंची विद्यालय में अः शिक्षा ग्रह संगठन और "
        "चर्चा 22 जनवरी 2026 में शाम के 4:00 बजे हुई थी उसके लिए काफी सारे लोग "
        "चर्चा में शामिल हुए थे स्कूल से लेकर जाने के लिए सर पंच उप सरपंच और भी कई सदस्य आए थे"
    )
    res_prod = itn.normalize(prod_input)
    assert res_prod == expected_prod

    # Also test already-numeric variations
    prod_num_input = (
        "मैं शाम के 4:00 बजे विद्यालय पहुंची विद्यालय में अः शिक्षा ग्रह संगठन और "
        "चर्चा 22 जनवरी 2026 में शाम के 4:00 बजे हुई थी उसके लिए काफी सारे लोग "
        "चर्चा में शामिल हुए थे स्कूल से लेकर जाने के लिए सर पंच उप सरपंच और भी कई सदस्य आए थे"
    )
    assert itn.normalize(prod_num_input) == expected_prod

    # 13. Multiple time expressions in one sentence
    multi_time = "सुबह के 9 बजे से शाम के 5 बजे तक कार्यालय खुला है"
    assert itn.normalize(multi_time) == "सुबह के 9:00 बजे से शाम के 5:00 बजे तक कार्यालय खुला है"

    # 14. Time + date
    time_date = "22 जनवरी 2026 को शाम के 4 बजे बैठक होगी"
    assert itn.normalize(time_date) == "22 जनवरी 2026 को शाम के 4:00 बजे बैठक होगी"

    # 15. Time + percentage
    time_pct = "शाम के 4 बजे 100 प्रतिशत उपस्थिति थी"
    assert itn.normalize(time_pct) == "शाम के 4:00 बजे 100% उपस्थिति थी"

    # 16. Time + phone number
    time_phone = "शाम के 4 बजे फोन नंबर 9566850312 पर कॉल करें"
    assert itn.normalize(time_phone) == "शाम के 4:00 बजे फोन नंबर 9566850312 पर कॉल करें"

    # Context Preservation Accuracy metric verification (Target: 100%)
    unrelated = [
        "मैं",
        "शाम",
        "के",
        "विद्यालय",
        "पहुंची",
        "विद्यालय",
        "में",
        "अः",
        "शिक्षा",
        "ग्रह",
        "संगठन",
        "और",
        "चर्चा",
        "22",
        "जनवरी",
        "2026",
        "में",
        "हुई",
        "थी",
        "उसके",
        "लिए",
        "काफी",
        "सारे",
        "लोग",
        "शामिल",
        "हुए",
        "थे",
        "स्कूल",
        "से",
        "लेकर",
        "जाने",
        "के",
        "लिए",
        "सर",
        "पंच",
        "उप",
        "सरपंच",
        "और",
        "भी",
        "कई",
        "सदस्य",
        "आए",
        "थे",
    ]
    accuracy = compute_context_preservation_accuracy(prod_input, res_prod, unrelated)
    assert (
        accuracy == 100.0
    ), f"Expected 100% Context Preservation Accuracy, got {accuracy}%"


def test_mandatory_hindi_time_user_requirements() -> None:
    """Verify all mandatory Hindi time test specifications from user request."""
    itn = HindiITN()

    # Test 1: चार बजे -> 4:00 बजे
    assert itn.normalize("चार बजे") == "4:00 बजे"

    # Test 2: शाम चार बजे -> शाम 4:00 बजे
    assert itn.normalize("शाम चार बजे") == "शाम 4:00 बजे"

    # Test 3: सुबह चार बजे -> सुबह 4:00 बजे
    assert itn.normalize("सुबह चार बजे") == "सुबह 4:00 बजे"

    # Test 4: रात चार बजे -> रात 4:00 बजे
    assert itn.normalize("रात चार बजे") == "रात 4:00 बजे"

    # Test 5: चार बजकर तीस मिनट -> 4:30
    assert itn.normalize("चार बजकर तीस मिनट") == "4:30"

    # Test 6: शाम 4 बजे -> शाम 4:00 बजे
    assert itn.normalize("शाम 4 बजे") == "शाम 4:00 बजे"

    # Test 7: शाम 4:00 बजे -> शाम 4:00 बजे (unchanged existing numeric time)
    assert itn.normalize("शाम 4:00 बजे") == "शाम 4:00 बजे"

    # Test 8: शाम 04:00 बजे -> शाम 04:00 बजे (preserve leading zero)
    assert itn.normalize("शाम 04:00 बजे") == "शाम 04:00 बजे"

    # Test 9: शाम 10 बजे -> शाम 10:00 बजे (must NOT become 10010:00)
    assert itn.normalize("शाम 10 बजे") == "शाम 10:00 बजे"

    # Test 10: शाम 12 बजे -> शाम 12:00 बजे (must NOT become 10012:00)
    assert itn.normalize("शाम 12 बजे") == "शाम 12:00 बजे"

    # Test 11: चार बजे विद्यालय पहुंचे -> 4:00 बजे विद्यालय पहुंचे (no surrounding text lost)
    assert itn.normalize("चार बजे विद्यालय पहुंचे") == "4:00 बजे विद्यालय पहुंचे"

    # Exact reported sentence & raw ASR variations
    reported_sentence = "मैं शाम के 4 बजे विद्यालय में शिक्षाग्रह संगठन"
    res = itn.normalize(reported_sentence)
    assert "1004" not in res
    assert "104" not in res
    assert "4:00 बजे" in res

    # Scale invariant tests
    assert itn.normalize("चार") == "4"
    assert itn.normalize("चार सौ") == "400"
    assert itn.normalize("चार हजार") == "4000"
    assert itn.normalize("चार सौ चार") == "404"
    assert itn.normalize("चार हजार चार") == "4004"
