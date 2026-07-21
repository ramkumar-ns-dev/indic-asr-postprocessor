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
    assert parser.parse(entity3) == "7:00"

    # Modifier "डेढ़"
    entity4 = Entity("डेढ़ बजे", "time", 0, 8)
    assert parser.parse(entity4) == "1:30"

    # Modifier "डेढ़" (alternative spelling)
    entity4_alt = Entity("डेढ़ बजे", "time", 0, 8)
    assert parser.parse(entity4_alt) == "1:30"

    # Modifier "ढाई"
    entity5 = Entity("ढाई बजे", "time", 0, 8)
    assert parser.parse(entity5) == "2:30"

    # Modifier "साढ़े"
    entity6 = Entity("साढ़े पांच बजे", "time", 0, 14)
    assert parser.parse(entity6) == "5:30"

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
    assert parser.parse(entity11) == "सुबह 5:00"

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
    assert processor.normalize(text2) == "मीटिंग 7:00 है"

    text3 = "फिल्म सवा पांच शुरू होगी"
    assert processor.normalize(text3) == "फिल्म 5:15 शुरू होगी"

    text4 = "हम सुबह पांच बजे उठते हैं"
    assert processor.normalize(text4) == "हम सुबह 5:00 उठते हैं"

    text5 = "वह ढाई बजे आएगा"
    assert processor.normalize(text5) == "वह 2:30 आएगा"

    text6 = "समय पाँच बीस पी एम हुआ है"
    assert processor.normalize(text6) == "समय 5:20 pm हुआ है"

    text7 = "वह पाँच पीएम पर आएगा"
    assert processor.normalize(text7) == "वह 5:00 pm पर आएगा"

    text8 = "समय पाँच बीस ए.एम. हुआ है"
    assert processor.normalize(text8) == "समय 5:20 am हुआ है"
