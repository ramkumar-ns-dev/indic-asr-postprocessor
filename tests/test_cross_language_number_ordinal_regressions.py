"""Cross-language regression test suite for digit sequences, ordinals, and ordinary prose across en, hi, ta, te, kn."""

import pytest
from indic_itn import IndicITNEngine, normalize_text


class TestCrossLanguageDigitSequences:
    """Verify digit sequences and repeated numbers behave correctly without regressions across all languages."""

    @pytest.mark.parametrize(
        ("lang", "input_text", "expected"),
        [
            # English digit sequences
            ("en", "nine eight seven six", "9876"),
            ("en", "two two", "22"),
            ("en", "two two three four", "2234"),
            ("en", "double two", "22"),
            # Hindi digit sequences
            ("hi", "नौ आठ सात छह", "9876"),
            ("hi", "दो दो", "22"),
            # Tamil digit sequences
            ("ta", "ஒன்பது எட்டு ஏழு ஆறு", "9876"),
            ("ta", "இரண்டு இரண்டு", "22"),
            # Kannada digit sequences
            ("kn", "ಒಂಬತ್ತು ಎಂಟು ಏಳು ಆರು", "9876"),
            ("kn", "ಎರಡು ಎರಡು", "22"),
            # Odia digit sequences
            ("or", "ନଅ ଆଠ ସାତ ଛଅ", "9876"),
            ("or", "ଦୁଇ ଦୁଇ", "22"),
            # Marathi digit sequences
            ("mr", "नऊ आठ सात सहा", "9876"),
            ("mr", "दोन दोन", "22"),
            # Punjabi digit sequences
            ("pa", "ਨੌਂ ਅੱਠ ਸੱਤ ਛੇ", "9876"),
            ("pa", "ਦੋ ਦੋ", "22"),
            # Telugu digit sequences vs distributive repeated numbers
            ("te", "తొమ్మిది ఎనిమిది ఏడు ఆరు", "9876"),
            ("te", "రెండు రెండు పుస్తకాలు ఇవ్వండి", "2 2 పుస్తకాలు ఇవ్వండి"),
            ("te", "రెండు మూడు", "23"),
            ("te", "డబుల్ తొమ్మిది", "99"),
        ],
    )
    def test_digit_sequences_and_repeated_numbers(
        self, lang: str, input_text: str, expected: str
    ) -> None:
        """Verify language-specific digit sequence or distributive number handling."""
        engine = IndicITNEngine(lang=lang)
        assert engine.normalize(input_text) == expected


class TestCrossLanguageOrdinalsAndProse:
    """Verify ordinal expressions and ordinary prose containing 'second' across all languages."""

    @pytest.mark.parametrize(
        ("lang", "input_text", "expected"),
        [
            # English ordinals and ordinary uses of second
            ("en", "I came second", "I came 2nd"),
            ("en", "wait a second", "wait a second"),
            ("en", "a second ago", "a second ago"),
            ("en", "second hand", "second hand"),
            ("en", "first class", "1st class"),
            ("en", "twenty first", "21st"),
            # Telugu ordinals and mixed-language speech
            ("te", "I came second", "I came 2nd"),
            ("te", "wait a second", "wait a second"),
            ("te", "a second ago", "a second ago"),
            ("te", "second hand", "second hand"),
            ("te", "నేను మొదటి స్థానంలో ఉన్నాను", "నేను 1 స్థానంలో ఉన్నాను"),
            ("te", "పన్నెండో తరగతి", "12 తరగతి"),
            ("te", "రెండో సారి", "2 సారి"),
            # Hindi preserves ordinary English prose, normalizes native ordinals
            ("hi", "I came second", "I came second"),
            ("hi", "wait a second", "wait a second"),
            ("hi", "a second ago", "a second ago"),
            ("hi", "second hand", "second hand"),
            ("hi", "कक्षा बारहवीं", "कक्षा 12"),
            # Tamil preserves ordinary English prose, normalizes native ordinals
            ("ta", "I came second", "I came second"),
            ("ta", "wait a second", "wait a second"),
            ("ta", "a second ago", "a second ago"),
            ("ta", "second hand", "second hand"),
            ("ta", "பன்னிரண்டாம் வகுப்பு", "12 வகுப்பு"),
            # Kannada preserves ordinary English prose, normalizes native ordinals
            ("kn", "I came second", "I came second"),
            ("kn", "wait a second", "wait a second"),
            ("kn", "a second ago", "a second ago"),
            ("kn", "second hand", "second hand"),
            ("kn", "ಹನ್ನೆರಡನೇ ತರಗತಿ", "12 ತರಗತಿ"),
            # Odia preserves ordinary English prose, normalizes native ordinals
            ("or", "I came second", "I came second"),
            ("or", "wait a second", "wait a second"),
            ("or", "a second ago", "a second ago"),
            ("or", "second hand", "second hand"),
            ("or", "ଦଶମ ଶ୍ରେଣୀ", "10 ଶ୍ରେଣୀ"),
            # Marathi preserves ordinary English prose, normalizes native ordinals
            ("mr", "I came second", "I came second"),
            ("mr", "wait a second", "wait a second"),
            ("mr", "a second ago", "a second ago"),
            ("mr", "second hand", "second hand"),
            ("mr", "दहावी इयत्ता", "10 इयत्ता"),
            # Punjabi preserves ordinary English prose, normalizes native ordinals
            ("pa", "I came second", "I came second"),
            ("pa", "wait a second", "wait a second"),
            ("pa", "a second ago", "a second ago"),
            ("pa", "second hand", "second hand"),
            ("pa", "ਦਸਵੀਂ ਜਮਾਤ", "10 ਜਮਾਤ"),
        ],
    )
    def test_ordinals_and_second_prose(
        self, lang: str, input_text: str, expected: str
    ) -> None:
        """Verify ordinary uses of 'second' and ordinal normalization across all languages."""
        assert normalize_text(input_text, language=lang) == expected


class TestOrdinaryProsePreservation:
    """Verify ordinary prose without numeric/ordinal expressions remains completely unchanged."""

    @pytest.mark.parametrize(
        ("lang", "text"),
        [
            ("en", "This is a simple sentence without numbers."),
            ("en", "Please hold on for a moment and stay tuned."),
            ("hi", "यह साधारण वाक्य है जिसमें कोई संख्या नहीं है।"),
            ("ta", "இது எண்களற்ற ஒரு எளிய வாக்கியம் ஆகும்."),
            ("te", "ఇది ఎటువంటి సంఖ్యలు లేని సాధారణ వాక్యం."),
            ("kn", "ಇದು ಯಾವುದೇ ಸಂಖ್ಯೆಗಳಿಲ್ಲದ ಸರಳ ವಾಕ್ಯವಾಗಿದೆ."),
            ("or", "ଏହା ସାଧାରଣ ବାକ୍ୟ ଯେଉଁଥିରେ କୌଣସି ସଂଖ୍ୟା ନାହିଁ।"),
            ("mr", "हे साधे वाक्य आहे ज्यामध्ये कोणतीही संख्या नाही."),
            ("pa", "ਇਹ ਸਾਧਾਰਨ ਵਾਕ ਹੈ ਜਿਸ ਵਿੱਚ ਕੋਈ ਸੰਖਿਆ ਨਹੀਂ ਹੈ।"),
        ],
    )
    def test_ordinary_prose_untouched(self, lang: str, text: str) -> None:
        """Verify non-numeric prose remains untouched across all languages."""
        assert normalize_text(text, language=lang) == text
