"""Stage 3 tests for Marathi ITN: Phone numbers, OTPs, mixed-script handling, and hardening."""

import pytest
from indic_itn import (
    EnglishITN,
    HindiITN,
    KannadaITN,
    MarathiITN,
    OdiaITN,
    TamilITN,
    TeluguITN,
)
from indic_itn.base import Entity
from indic_itn.parsers import MarathiOtpParser, MarathiPhoneParser


@pytest.fixture
def itn() -> MarathiITN:
    """Fixture providing a MarathiITN normalizer."""
    return MarathiITN()


# ==============================================================================
# 1. Phone Numbers
# ==============================================================================


class TestMarathiPhoneNumbers:
    """Test suite for Marathi phone number normalization."""

    def test_spoken_10_digit_mobile_number(self, itn: MarathiITN) -> None:
        """Verify spoken 10-digit mobile number with phone context."""
        text = "माझा फोन नंबर नऊ आठ सात सहा पाच चार तीन दोन एक शून्य आहे"
        assert itn.normalize(text) == "माझा फोन नंबर 9876543210 आहे"

    def test_spoken_mobile_word_variants(self, itn: MarathiITN) -> None:
        """Verify different Marathi context words for mobile and phone."""
        assert (
            itn.normalize("मोबाईल नऊ आठ सात सहा पाच चार तीन दोन एक शून्य")
            == "मोबाईल 9876543210"
        )
        assert (
            itn.normalize("मोबाइल नऊ आठ सात सहा पाच चार तीन दोन एक शून्य")
            == "मोबाइल 9876543210"
        )
        assert (
            itn.normalize("फोन नऊ आठ सात सहा पाच चार तीन दोन एक शून्य")
            == "फोन 9876543210"
        )
        assert (
            itn.normalize("दूरध्वनी नऊ आठ सात सहा पाच चार तीन दोन एक शून्य")
            == "दूरध्वनी 9876543210"
        )
        assert (
            itn.normalize("संपर्क नऊ आठ सात सहा पाच चार तीन दोन एक शून्य")
            == "संपर्क 9876543210"
        )
        assert (
            itn.normalize("टेलिफोन नऊ आठ सात सहा पाच चार तीन दोन एक शून्य")
            == "टेलिफोन 9876543210"
        )

    def test_native_script_digits_phone(self, itn: MarathiITN) -> None:
        """Verify 10-digit phone number in Devanagari script digits."""
        assert itn.normalize("माझा फोन नंबर ९८७६५४३२१०") == "माझा फोन नंबर 9876543210"

    def test_leading_zero_phone_number(self, itn: MarathiITN) -> None:
        """Verify leading zero in phone numbers is preserved."""
        assert (
            itn.normalize("फोन शून्य नऊ आठ सात सहा पाच चार तीन दोन एक शून्य")
            == "फोन 09876543210"
        )
        assert itn.normalize("फोन नंबर 09876543210") == "फोन नंबर 09876543210"

    def test_repeated_digits_double_triple(self, itn: MarathiITN) -> None:
        """Verify double and triple digit modifiers in phone numbers."""
        # Double: 9987654321
        assert (
            itn.normalize("मोबाईल नंबर डबल नऊ आठ सात सहा पाच चार तीन दोन एक")
            == "मोबाईल नंबर 9987654321"
        )
        # Triple: 9997654321
        assert (
            itn.normalize("मोबाईल नंबर ट्रिपल नऊ सात सहा पाच चार तीन दोन एक")
            == "मोबाईल नंबर 9997654321"
        )

    def test_spoken_plus_country_code(self, itn: MarathiITN) -> None:
        """Verify spoken plus prefix with country code."""
        assert itn.normalize("प्लस 91 9876543210") == "+919876543210"
        assert (
            itn.normalize("प्लस नऊ एक नऊ आठ सात सहा पाच चार तीन दोन एक शून्य")
            == "+919876543210"
        )
        assert itn.normalize("प्लस ९१ ९८७६५४३२१०") == "+919876543210"

    def test_existing_phone_formats_preservation(self, itn: MarathiITN) -> None:
        """Verify existing formatted phone numbers remain intact."""
        assert itn.normalize("माझा फोन +919876543210") == "माझा फोन +919876543210"
        assert itn.normalize("माझा फोन 09876543210") == "माझा फोन 09876543210"
        assert itn.normalize("माझा फोन 98765-43210") == "माझा फोन 98765-43210"
        assert itn.normalize("माझा फोन 98765 43210") == "माझा फोन 98765 43210"

    def test_pause_comma_cleanup_with_phone_context(self, itn: MarathiITN) -> None:
        """Verify pause commas inserted by ASR after phone context are normalized."""
        assert (
            itn.normalize(
                "माझा फोन नंबर नऊ, आठ, सात, सहा, पाच, चार, तीन, दोन, एक, शून्य आहे"
            )
            == "माझा फोन नंबर 9876543210 आहे"
        )
        assert itn.normalize("फोन नंबर 990, 21, 243 62") == "फोन नंबर 9902124362"
        assert itn.normalize("मोबाईल नंबर ९९०, २१, २४३ ६२") == "मोबाईल नंबर 9902124362"

    def test_negative_comma_numbers_without_phone_context(
        self, itn: MarathiITN
    ) -> None:
        """Verify raw comma-separated numbers without phone context are not merged into phone numbers."""
        res = itn.normalize("990, 21, 243, 62")
        assert "990" in res and "21" in res and "," in res

        res_words = itn.normalize("नऊ, आठ, सात")
        assert "9" in res_words and "8" in res_words and "7" in res_words

    def test_standalone_marathi_phone_parser(self) -> None:
        """Verify MarathiPhoneParser operates correctly as a standalone BaseParser."""
        parser = MarathiPhoneParser()
        assert parser.entity_type == "phone"

        entity = Entity("नऊ आठ सात सहा पाच चार तीन दोन एक शून्य", "phone", 0, 40)
        assert parser.parse(entity) == "9876543210"

        entity_plus = Entity(
            "प्लस नऊ एक नऊ आठ सात सहा पाच चार तीन दोन एक शून्य", "phone", 0, 46
        )
        assert parser.parse(entity_plus) == "+919876543210"


# ==============================================================================
# 2. OTPs and Identifiers
# ==============================================================================


class TestMarathiOtpsAndIdentifiers:
    """Test suite for Marathi OTP, PIN, and identifier normalization."""

    def test_spoken_otp_digits(self, itn: MarathiITN) -> None:
        """Verify 6-digit and 4-digit spoken OTPs."""
        assert (
            itn.normalize("माझा ओटीपी सहा पाच चार तीन दोन एक आहे")
            == "माझा ओटीपी 654321 आहे"
        )
        assert itn.normalize("तुमचा OTP चार तीन दोन एक आहे") == "तुमचा OTP 4321 आहे"

    def test_otp_with_native_script_digits(self, itn: MarathiITN) -> None:
        """Verify OTP with Devanagari script digits."""
        assert itn.normalize("ओटीपी ६ ५ ४ ३ २ १") == "ओटीपी 654321"

    def test_otp_with_leading_zeros(self, itn: MarathiITN) -> None:
        """Verify leading zeroes in OTP are preserved."""
        assert itn.normalize("ओटीपी शून्य पाच दोन एक") == "ओटीपी 0521"
        assert itn.normalize("माझा OTP 0123 आहे") == "माझा OTP 0123 आहे"

    def test_otp_repeated_digits(self, itn: MarathiITN) -> None:
        """Verify double modifier in OTP."""
        assert itn.normalize("ओटीपी डबल एक दोन तीन") == "ओटीपी 1123"

    def test_verification_code_and_security_code(self, itn: MarathiITN) -> None:
        """Verify spoken phrases for verification codes and security codes."""
        assert (
            itn.normalize("वेरिफिकेशन कोड सहा पाच चार तीन दोन एक")
            == "वेरिफिकेशन कोड 654321"
        )
        assert itn.normalize("सुरक्षा कोड चार तीन दोन एक") == "सुरक्षा कोड 4321"

    def test_pin_and_code_identifiers(self, itn: MarathiITN) -> None:
        """Verify PIN and code contexts."""
        assert itn.normalize("माझा पिन एक दोन तीन चार") == "माझा पिन 1234"
        assert itn.normalize("माझा पिन नंबर ४ ३ २ १") == "माझा पिन नंबर 4321"
        assert itn.normalize("पिन कोड ४११०४१") == "पिन कोड 411041"
        assert itn.normalize("पिनकोड ४११०४१") == "पिनकोड 411041"
        assert itn.normalize("कोड १ २ ३ ४") == "कोड 1234"

    def test_pause_comma_cleanup_in_otp(self, itn: MarathiITN) -> None:
        """Verify pause commas in spoken OTP are removed."""
        assert (
            itn.normalize("माझा ओटीपी सहा, पाच, चार, तीन, दोन, एक आहे")
            == "माझा ओटीपी 654321 आहे"
        )

    def test_incomplete_otp_does_not_guess(self, itn: MarathiITN) -> None:
        """Verify incomplete 2-digit OTP is not guessed or padded."""
        res = itn.normalize("माझा ओटीपी एक दोन आहे")
        assert res == "माझा ओटीपी 12 आहे"

    def test_standalone_marathi_otp_parser(self) -> None:
        """Verify MarathiOtpParser operates correctly as a standalone BaseParser."""
        parser = MarathiOtpParser()
        assert parser.entity_type == "otp"

        entity = Entity("सहा पाच चार तीन दोन एक", "otp", 0, 25)
        assert parser.parse(entity) == "654321"

        entity_script = Entity("९८७६", "otp", 0, 4)
        assert parser.parse(entity_script) == "9876"


# ==============================================================================
# 3. Mixed Marathi-English Speech
# ==============================================================================


class TestMarathiMixedSpeech:
    """Test suite for mixed Marathi-English code-mixed normalization."""

    def test_marathi_sentences_with_english_nouns(self, itn: MarathiITN) -> None:
        """Verify Marathi sentence structure with English nouns."""
        assert itn.normalize("माझ्याकडे five books आहेत") == "माझ्याकडे 5 books आहेत"
        assert itn.normalize("माझ्याकडे पाच books आहेत") == "माझ्याकडे 5 books आहेत"
        assert itn.normalize("तो office मध्ये काम करतो") == "तो office मध्ये काम करतो"

    def test_english_sentence_with_marathi_numbers(self, itn: MarathiITN) -> None:
        """Verify English sentence containing spoken Marathi numbers."""
        assert itn.normalize("I have पाच apples") == "I have 5 apples"
        assert (
            itn.normalize("My phone number is नऊ आठ सात सहा पाच चार तीन दोन एक शून्य")
            == "My phone number is 9876543210"
        )

    def test_marathi_numbers_with_english_units(self, itn: MarathiITN) -> None:
        """Verify Marathi number words followed by English units."""
        assert itn.normalize("५ kg तांदूळ") == "5 kg तांदूळ"
        assert itn.normalize("पाच kg तांदूळ") == "5 kg तांदूळ"
        assert itn.normalize("दहा km रस्ता") == "10 km रस्ता"

    def test_english_numbers_with_marathi_nouns(self, itn: MarathiITN) -> None:
        """Verify English number words followed by Marathi nouns and currency."""
        assert itn.normalize("five पुस्तके") == "5 पुस्तके"
        assert itn.normalize("two hundred रुपये") == "₹200"
        assert itn.normalize("two hours तास") == "2 hours तास"

    def test_english_acronyms_in_marathi_text(self, itn: MarathiITN) -> None:
        """Verify acronyms like OTP, PIN, ATM, GST in Marathi text."""
        assert itn.normalize("माझा OTP आहे 1234") == "माझा OTP आहे 1234"
        assert itn.normalize("माझा PIN नंबर 4321") == "माझा PIN नंबर 4321"
        assert itn.normalize("ATM मधून 500 रुपये काढले") == "ATM मधून ₹500 काढले"
        assert (
            itn.normalize("माझा email address xyz@gmail.com आहे")
            == "माझा email address xyz@gmail.com आहे"
        )

    def test_already_normalized_values_in_marathi(self, itn: MarathiITN) -> None:
        """Verify already-normalized currency, dates, and times inside Marathi sentences."""
        assert itn.normalize("त्यांनी ₹500 दिले") == "त्यांनी ₹500 दिले"
        assert itn.normalize("आज 25 December 2025 आहे") == "आज 25 December 2025 आहे"
        assert itn.normalize("वेळ 5:30 pm झाली आहे") == "वेळ 5:30 pm झाली आहे"
        assert itn.normalize("त्यांचे वय 25 वर्षे") == "त्यांचे वय 25 वर्षे"


# ==============================================================================
# 4. Noisy and Malformed Input Handling
# ==============================================================================


class TestMarathiNoisyAndMalformedInput:
    """Test suite for noisy ASR artifacts and ordinary prose protection."""

    def test_repeated_words(self, itn: MarathiITN) -> None:
        """Verify repeated words in speech do not cause crashes or incorrect parsing."""
        assert (
            itn.normalize("माझा माझा फोन नंबर 9876543210")
            == "माझा माझा फोन नंबर 9876543210"
        )
        assert itn.normalize("नऊ नऊ आठ") == "998"

    def test_extra_whitespace(self, itn: MarathiITN) -> None:
        """Verify extra whitespace is cleaned appropriately."""
        assert (
            itn.normalize("माझा   फोन    नंबर   9876543210") == "माझा फोन नंबर 9876543210"
        )
        assert itn.normalize("नऊ    आठ   सात   सहा   पाच") == "98765"

    def test_stray_latin_letters_on_units(self, itn: MarathiITN) -> None:
        """Verify stray Latin letter after unit is cleaned."""
        assert itn.normalize("मायनस 5 डिग्रीe") == "मायनस 5 डिग्री"

    def test_unknown_tokens_in_sequence(self, itn: MarathiITN) -> None:
        """Verify unknown tokens are preserved without crashing."""
        assert itn.normalize("पाच xyz दहा") == "5 xyz 10"

    def test_ordinary_prose_protection(self, itn: MarathiITN) -> None:
        """Verify non-numeric ordinary prose remains untouched."""
        assert itn.normalize("ते सर्वत्र शोधत होते") == "ते सर्वत्र शोधत होते"
        assert itn.normalize("घर रस्ता पुणे") == "घर रस्ता पुणे"
        assert itn.normalize("तो आला आणि गेला") == "तो आला आणि गेला"


# ==============================================================================
# 5. Stage 1 & 2 Regressions
# ==============================================================================


class TestMarathiStage1And2Regressions:
    """Verify all Stage 1 and Stage 2 behaviors are strictly preserved."""

    def test_cardinals_and_scales(self, itn: MarathiITN) -> None:
        """Verify Stage 1 cardinal numbers and compound scale composition."""
        assert itn.normalize("एकशे पंचवीस") == "125"
        assert itn.normalize("दोन हजार चार") == "2004"
        assert itn.normalize("पाच लाख") == "500000"
        assert itn.normalize("दोन करोड") == "20000000"

    def test_decimals_and_fractions(self, itn: MarathiITN) -> None:
        """Verify Stage 1 decimals and fractional values."""
        assert itn.normalize("तीन दशांश एक चार") == "3.14"
        assert itn.normalize("दीड") == "1.5"
        assert itn.normalize("अडीच") == "2.5"
        assert itn.normalize("साडे पाच") == "5.5"

    def test_ordinals(self, itn: MarathiITN) -> None:
        """Verify Stage 1 ordinal numbers."""
        assert itn.normalize("पहिला क्रमांक") == "1 क्रमांक"
        assert itn.normalize("दुसरा वर्ग") == "2 वर्ग"
        assert itn.normalize("तिसरा भाग") == "3 भाग"

    def test_dates(self, itn: MarathiITN) -> None:
        """Verify Stage 2 date normalization."""
        assert itn.normalize("१५ ऑगस्ट १९४७") == "15 ऑगस्ट 1947"
        assert itn.normalize("२६ जानेवारी १९५०") == "26 जानेवारी 1950"
        assert itn.normalize("१ जानेवारी २०२६") == "1 जानेवारी 2026"

    def test_clock_times_vs_durations(self, itn: MarathiITN) -> None:
        """Verify Stage 2 clock times vs durations semantic distinction."""
        # Clock time
        assert itn.normalize("दीड वाजता") == "1:30"
        assert itn.normalize("अडीच वाजता") == "2:30"
        assert itn.normalize("पाच वाजून तीस मिनिटे") == "5:30"
        # Duration
        assert itn.normalize("दीड तास") == "1:30 तास"
        assert itn.normalize("अडीच तास") == "2:30 तास"

    def test_currency(self, itn: MarathiITN) -> None:
        """Verify Stage 2 monetary values with rupee symbol."""
        assert itn.normalize("पाचशे रुपये") == "₹500"
        assert itn.normalize("दोन हजार रुपये") == "₹2000"

    def test_percentages(self, itn: MarathiITN) -> None:
        """Verify Stage 2 percentage normalization with % symbol."""
        assert itn.normalize("पंचवीस टक्के") == "25%"

    def test_measurement_units(self, itn: MarathiITN) -> None:
        """Verify Stage 2 canonical unit normalization."""
        assert itn.normalize("५ किलोमीटर") == "5 km"
        assert itn.normalize("१० किलोग्राम") == "10 kg"
        assert itn.normalize("२० मीटर") == "20 m"

    def test_ranges_and_negative_values(self, itn: MarathiITN) -> None:
        """Verify Stage 2 numeric ranges and negative values."""
        assert itn.normalize("५ ते १०") == "5 ते 10"
        assert itn.normalize("पाच ते दहा") == "5 ते 10"
        assert itn.normalize("मायनस ५ डिग्री") == "मायनस 5 डिग्री"


# ==============================================================================
# 6. Cross-Language Zero-Regression Suite
# ==============================================================================


class TestCrossLanguageZeroRegression:
    """Verify other supported Indic languages are completely unaffected."""

    def test_english_regression(self) -> None:
        """Verify English ITN basic pipeline."""
        en = EnglishITN()
        assert en.normalize("I have five apples") == "I have 5 apples"
        assert en.normalize("call me at 9876543210") == "call me at 9876543210"

    def test_hindi_regression(self) -> None:
        """Verify Hindi ITN basic pipeline."""
        hi = HindiITN()
        assert (
            hi.normalize("मेरा फोन नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है")
            == "मेरा फोन नंबर 9876543210 है"
        )
        assert hi.normalize("मेरा ओटीपी छह पाँच चार तीन दो एक है") == "मेरा ओटीपी 654321 है"
        assert hi.normalize("पाँच सौ रुपये") == "₹500"

    def test_odia_regression(self) -> None:
        """Verify Odia ITN basic pipeline."""
        od = OdiaITN()
        assert (
            od.normalize("ମୋ ଫୋନ ନମ୍ବର ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ ଅଟେ")
            == "ମୋ ଫୋନ ନମ୍ବର 9876543210 ଅଟେ"
        )
        assert od.normalize("ମୋ ଓଟିପି ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଅଟେ") == "ମୋ ଓଟିପି 654321 ଅଟେ"
        assert od.normalize("ପାଞ୍ଚ ଶହ ଟଙ୍କା") == "₹500"

    def test_telugu_regression(self) -> None:
        """Verify Telugu ITN basic pipeline."""
        te = TeluguITN()
        assert (
            te.normalize("నా ఫోన్ నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా")
            == "నా ఫోన్ నంబర్ 9876543210"
        )

    def test_kannada_regression(self) -> None:
        """Verify Kannada ITN basic pipeline."""
        kn = KannadaITN()
        assert (
            kn.normalize(
                "ನನ್ನ ಫೋನ್ ಸಂಖ್ಯೆ ಒಂಬತ್ತು ಎಂಟು ಏಳು ಆರು ಐದು ನಾಲ್ಕು ಮೂರು ಎರಡು ಒಂದು ಸೊನ್ನೆ"
            )
            == "ನನ್ನ ಫೋನ್ ಸಂಖ್ಯೆ 9876543210"
        )

    def test_tamil_regression(self) -> None:
        """Verify Tamil ITN normalizer initialization."""
        ta = TamilITN()
        assert ta is not None
