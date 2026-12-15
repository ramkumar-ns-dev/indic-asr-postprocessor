"""Comprehensive test suite for Tamil Years, Dates, Months, Time, and Durations.

Covers:
- Category D: Years (Spoken Tamil years, mixed digits, English phonetic years, 1900-2099 matrix).
- Category E: Months and Dates (Tamil calendar months, Gregorian months, numeric dates, separators).
- Category F: Time and Durations (Native Tamil time, English phonetic time, 12/24-hour numeric formats, durations).
"""

import pytest
from indic_itn import TamilITN


@pytest.fixture
def itn() -> TamilITN:
    """Fixture providing a TamilITN normalizer."""
    return TamilITN()


class TestTamilSpokenYears:
    """Comprehensive test matrix for spoken and mixed year expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Spoken Tamil years
            ("ஆயிரத்து தொள்ளாயிரத்து தொண்ணூற்று ஆறு", "1996"),
            ("இரண்டாயிரத்து நான்கு", "2004"),
            ("இரண்டாயிரத்து இருபத்தாறு", "2026"),
            ("இரண்டாயிரத்து இருபத்தி ஐந்து", "2025"),
            ("இரண்டாயிரத்து இருபத்தேழு", "2027"),
            ("இரண்டாயிரத்து ஒன்று", "2001"),
            ("இரண்டாயிரத்து இரண்டு", "2002"),
            ("இரண்டாயிரத்து பத்து", "2010"),
            ("இரண்டாயிரத்து இருபது", "2020"),
            ("இரண்டாயிரத்து முப்பது", "2030"),
            ("இரண்டாயிரத்து ஐம்பது", "2050"),
            ("இரண்டாயிரத்து தொண்ணூற்று ஒன்பது", "2099"),
            # Mixed Tamil and digits
            ("இரண்டாயிரத்து 4", "2004"),
            ("ஆயிரத்து தொள்ளாயிரத்து 96", "1996"),
            ("19 நூற்று 96", "1996"),
            # English numbers transcribed in Tamil script
            ("நைன்ட்டீன் நைன்ட்டி சிக்ஸ்", "1996"),
            ("ட்வென்டி ட்வென்டி ஃபைவ்", "2025"),
            ("ட்வென்டி ட்வென்டி சிக்ஸ்", "2026"),
            ("நைன்ட்டீன் எய்ட்டி ஃபோர்", "1984"),
            ("நைன்ட்டீன் நைன்ட்டி நைன்", "1999"),
            ("ட்வென்டி ட்வென்டி", "2020"),
            ("ட்வென்டி தர்ட்டி", "2030"),
            # English year expressions in Tamil context
            ("nineteen ninety six", "1996"),
            ("two thousand four", "2004"),
            ("twenty twenty five", "2025"),
            ("twenty twenty six", "2026"),
            ("nineteen eighty four", "1984"),
            ("nineteen ninety nine", "1999"),
            ("twenty ten", "2010"),
            ("twenty twenty", "2020"),
            ("twenty thirty", "2030"),
        ],
    )
    def test_spoken_and_mixed_years(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Verify spoken, mixed, and English phonetic years normalize correctly."""
        assert itn.normalize(input_text) == expected


class TestTamilMonthsAndDates:
    """Comprehensive test matrix for Tamil calendar months, Gregorian months, and date expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # All 12 Tamil calendar months
            ("பதினைந்து சித்திரை", "15 சித்திரை"),
            ("சித்திரை பதினைந்து", "சித்திரை 15"),
            ("ஒன்று வைகாசி", "1 வைகாசி"),
            ("பத்து ஆனி", "10 ஆனி"),
            ("பதினைந்து ஆடி", "15 ஆடி"),
            ("இருபது ஆவணி", "20 ஆவணி"),
            ("ஐந்து புரட்டாசி", "5 புரட்டாசி"),
            ("பத்து ஐப்பசி", "10 ஐப்பசி"),
            ("இருபத்தைந்து கார்த்திகை", "25 கார்த்திகை"),
            ("இருபத்தைந்து கார்திகை", "25 கார்திகை"),
            ("ஒன்று மார்கழி", "1 மார்கழி"),
            ("தை ஒன்று", "தை 1"),
            ("பதினைந்து மாசி", "15 மாசி"),
            ("இருபது பங்குனி", "20 பங்குனி"),
            # Gregorian months in Tamil script
            ("பதினைந்து ஆகஸ்ட்", "15 ஆகஸ்ட்"),
            ("ஆகஸ்ட் பதினைந்து", "ஆகஸ்ட் 15"),
            ("பதினைந்து ஆகஸ்ட் 1947", "15 ஆகஸ்ட் 1947"),
            ("ஜனவரி 26 1950", "ஜனவரி 26 1950"),
            ("மார்ச் 7 2025", "மார்ச் 7 2025"),
            ("டிசம்பர் 5 2022", "டிசம்பர் 5 2022"),
            ("அக்டோபர் 2 1869", "அக்டோபர் 2 1869"),
            ("மே ஒன்று", "மே 1"),
            ("1 சித்திரை 2024", "1 சித்திரை 2024"),
            # Numeric dates
            ("15/08/1947", "15/08/1947"),
            ("15-08-1947", "15-08-1947"),
            ("15.08.1947", "15.08.1947"),
            ("2025-03-07", "2025-03-07"),
            ("2026-10-31", "2026-10-31"),
            ("01/01/2000", "01/01/2000"),
            ("29/02/2024", "29/02/2024"),
            ("31/12/1999", "31/12/1999"),
            ("15/08/47", "15/08/47"),
            ("15-08-25", "15-08-25"),
            # Date ranges and non-date four-digit quantities
            ("15 ஆகஸ்ட் முதல் 20 ஆகஸ்ட் வரை", "15 ஆகஸ்ட் முதல் 20 ஆகஸ்ட் வரை"),
            ("அவரிடம் 2025 புத்தகங்கள் உள்ளன", "அவரிடம் 2025 புத்தகங்கள் உள்ளன"),
            ("அறை எண் 1996", "அறை எண் 1996"),
        ],
    )
    def test_months_and_dates(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Verify Tamil calendar months, Gregorian dates, and numeric dates normalize correctly."""
        assert itn.normalize(input_text) == expected


class TestTamilTimeAndDurations:
    """Comprehensive test matrix for native and phonetic time and duration expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Spoken Tamil clock times
            ("ஐந்து மணி", "5:00"),
            ("ஐந்து மணிக்கு", "5:00"),
            ("ஐந்து முப்பது", "5:30"),
            ("காலை ஏழு மணி", "காலை 7:00"),
            ("மாலை ஆறு மணி", "மாலை 6:00"),
            ("இரவு பத்து மணி", "இரவு 10:00"),
            ("பத்து பதினைந்து", "10:15"),
            # English phonetic time expressions
            ("செவன் ஏஎம்", "7:00 am"),
            ("சிக்ஸ் தர்ட்டி பிஎம்", "6:30 pm"),
            ("டென் ஃபிப்டீன்", "10:15"),
            ("ட்வெல்வ் தர்ட்டி", "12:30"),
            # Numeric clock times
            ("10:10", "10:10"),
            ("10:10 AM", "10:10 AM"),
            ("5:30 PM", "5:30 PM"),
            ("00:00", "00:00"),
            ("12:00 AM", "12:00 AM"),
            ("12:00 PM", "12:00 PM"),
            ("23:59", "23:59"),
            # Durations
            ("பதினைந்து நிமிடம்", "15 நிமிடம்"),
            ("இருபது நிமிடங்கள்", "20 நிமிடங்கள்"),
            ("இரண்டு மணி நேரம்", "2 மணி நேரம்"),
            ("30 வினாடிகள்", "30 வினாடிகள்"),
            ("1 hour 30 minutes", "1 hour 30 minutes"),
            ("90 minutes", "90 minutes"),
        ],
    )
    def test_time_and_durations(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Verify time, AM/PM, numeric clock formats, and durations normalize correctly."""
        assert itn.normalize(input_text) == expected
