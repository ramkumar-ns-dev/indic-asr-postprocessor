"""Stage 3 tests for Odia ITN: Phone numbers, OTPs, mixed-script handling, and hardening."""

import pytest
from indic_itn import OdiaITN
from indic_itn.base import Entity
from indic_itn.parsers import OdiaOtpParser, OdiaPhoneParser


@pytest.fixture
def itn() -> OdiaITN:
    """Fixture providing an OdiaITN normalizer."""
    return OdiaITN()


# ==============================================================================
# 1. Phone Numbers
# ==============================================================================


class TestOdiaPhoneNumbers:
    """Test suite for Odia phone number normalization."""

    def test_spoken_10_digit_mobile_number(self, itn: OdiaITN) -> None:
        """Verify spoken 10-digit mobile number with phone context."""
        text = "ମୋ ଫୋନ ନମ୍ବର ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ ଅଟେ"
        assert itn.normalize(text) == "ମୋ ଫୋନ ନମ୍ବର 9876543210 ଅଟେ"

    def test_spoken_mobile_word_variants(self, itn: OdiaITN) -> None:
        """Verify different Odia context words for mobile and phone."""
        assert (
            itn.normalize("ମୋବାଇଲ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ")
            == "ମୋବାଇଲ 9876543210"
        )
        assert (
            itn.normalize("ମୋବାଇଲ୍ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ")
            == "ମୋବାଇଲ୍ 9876543210"
        )
        assert (
            itn.normalize("ଫୋନ୍ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ") == "ଫୋନ୍ 9876543210"
        )
        assert (
            itn.normalize("ଟେଲିଫୋନ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ")
            == "ଟେଲିଫୋନ 9876543210"
        )
        assert (
            itn.normalize("ସମ୍ପର୍କ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ")
            == "ସମ୍ପର୍କ 9876543210"
        )

    def test_native_script_digits_phone(self, itn: OdiaITN) -> None:
        """Verify 10-digit phone number in Odia script digits."""
        assert itn.normalize("ମୋ ଫୋନ ନମ୍ବର ୯୮୭୬୫୪୩୨୧୦") == "ମୋ ଫୋନ ନମ୍ବର 9876543210"

    def test_leading_zero_phone_number(self, itn: OdiaITN) -> None:
        """Verify leading zero in phone numbers is preserved."""
        assert (
            itn.normalize("ଫୋନ ଶୂନ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ")
            == "ଫୋନ 09876543210"
        )
        assert itn.normalize("ଫୋନ ନମ୍ବର 09876543210") == "ଫୋନ ନମ୍ବର 09876543210"

    def test_repeated_digits_double_triple(self, itn: OdiaITN) -> None:
        """Verify double and triple digit modifiers in phone numbers."""
        # Double: 9987654321
        assert (
            itn.normalize("ମୋବାଇଲ ନମ୍ବର ଡବଲ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ")
            == "ମୋବାଇଲ ନମ୍ବର 9987654321"
        )
        assert (
            itn.normalize("ମୋବାଇଲ ନମ୍ବର ଡବଲ୍ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ")
            == "ମୋବାଇଲ ନମ୍ବର 9987654321"
        )
        # Triple: 9997654321
        assert (
            itn.normalize("ମୋବାଇଲ ନମ୍ବର ଟ୍ରିପଲ ନଅ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ")
            == "ମୋବାଇଲ ନମ୍ବର 9997654321"
        )
        assert (
            itn.normalize("ମୋବାଇଲ ନମ୍ବର ଟ୍ରିପଲ୍ ନଅ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ")
            == "ମୋବାଇଲ ନମ୍ବର 9997654321"
        )

    def test_spoken_plus_country_code(self, itn: OdiaITN) -> None:
        """Verify spoken plus prefix with country code."""
        assert itn.normalize("ପ୍ଲସ 91 9876543210") == "+919876543210"
        assert (
            itn.normalize("ପ୍ଲସ ନାଇନ ୱାନ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ")
            == "+919876543210"
        )
        assert itn.normalize("ପ୍ଲସ୍ ୯୧ ୯୮୭୬୫୪୩୨୧୦") == "+919876543210"

    def test_existing_phone_formats_preservation(self, itn: OdiaITN) -> None:
        """Verify existing formatted phone numbers remain intact."""
        assert itn.normalize("ମୋ ଫୋନ +919876543210") == "ମୋ ଫୋନ +919876543210"
        assert itn.normalize("ମୋ ଫୋନ 09876543210") == "ମୋ ଫୋନ 09876543210"
        assert itn.normalize("ମୋ ଫୋନ 98765-43210") == "ମୋ ଫୋନ 98765-43210"
        assert itn.normalize("ମୋ ଫୋନ 98765 43210") == "ମୋ ଫୋନ 98765 43210"

    def test_pause_comma_cleanup_with_phone_context(self, itn: OdiaITN) -> None:
        """Verify pause commas inserted by ASR after phone context are normalized."""
        assert (
            itn.normalize("ମୋ ଫୋନ ନମ୍ବର ନଅ, ଆଠ, ସାତ, ଛଅ, ପାଞ୍ଚ, ଚାରି, ତିନି, ଦୁଇ, ଏକ, ଶୂନ")
            == "ମୋ ଫୋନ ନମ୍ବର 9876543210"
        )
        assert itn.normalize("ଫୋନ ନମ୍ବର 990, 21, 243 62") == "ଫୋନ ନମ୍ବର 9902124362"
        assert itn.normalize("ମୋବାଇଲ ନମ୍ବର ୯୯୦, ୨୧, ୨୪୩ ୬୨") == "ମୋବାଇଲ ନମ୍ବର 9902124362"

    def test_negative_comma_numbers_without_phone_context(self, itn: OdiaITN) -> None:
        """Verify raw comma-separated numbers without phone context are not merged into phone numbers."""
        res = itn.normalize("990, 21, 243, 62")
        assert "990" in res and "21" in res and "," in res

        res_words = itn.normalize("ନଅ, ଆଠ, ସାତ")
        assert "9" in res_words and "8" in res_words and "7" in res_words

    def test_standalone_odia_phone_parser(self) -> None:
        """Verify OdiaPhoneParser operates correctly as a standalone BaseParser."""
        parser = OdiaPhoneParser()
        assert parser.entity_type == "phone"

        entity = Entity("ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ", "phone", 0, 40)
        assert parser.parse(entity) == "9876543210"

        entity_plus = Entity(
            "ପ୍ଲସ ନଅ ଏକ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ", "phone", 0, 46
        )
        assert parser.parse(entity_plus) == "+919876543210"


# ==============================================================================
# 2. OTPs and Identifiers
# ==============================================================================


class TestOdiaOtpsAndIdentifiers:
    """Test suite for Odia OTP, PIN, and identifier normalization."""

    def test_spoken_otp_digits(self, itn: OdiaITN) -> None:
        """Verify 6-digit and 4-digit spoken OTPs."""
        assert itn.normalize("ମୋ ଓଟିପି ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଅଟେ") == "ମୋ ଓଟିପି 654321 ଅଟେ"
        assert itn.normalize("ଆପଣଙ୍କ OTP ଚାରି ତିନି ଦୁଇ ଏକ ଅଟେ") == "ଆପଣଙ୍କ OTP 4321 ଅଟେ"

    def test_otp_with_native_script_digits(self, itn: OdiaITN) -> None:
        """Verify OTP with Odia script digits."""
        assert itn.normalize("ଓଟିପି ୬ ୫ ୪ ୩ ୨ ୧") == "ଓଟିପି 654321"

    def test_otp_with_leading_zeros(self, itn: OdiaITN) -> None:
        """Verify leading zeroes in OTP are preserved."""
        assert itn.normalize("ଓଟିପି ଶୂନ ପାଞ୍ଚ ଦୁଇ ଏକ") == "ଓଟିପି 0521"
        assert itn.normalize("ମୋ OTP 0123 ଅଟେ") == "ମୋ OTP 0123 ଅଟେ"

    def test_otp_repeated_digits(self, itn: OdiaITN) -> None:
        """Verify double modifier in OTP."""
        assert itn.normalize("ଓଟିପି ଡବଲ ଏକ ଦୁଇ ତିନି") == "ଓଟିପି 1123"

    def test_verification_code_and_security_code(self, itn: OdiaITN) -> None:
        """Verify spoken phrases for verification codes and security codes."""
        assert (
            itn.normalize("ଭେରିଫିକେସନ କୋଡ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ") == "ଭେରିଫିକେସନ କୋଡ 654321"
        )
        assert itn.normalize("ସୁରକ୍ଷା କୋଡ ଚାରି ତିନି ଦୁଇ ଏକ") == "ସୁରକ୍ଷା କୋଡ 4321"

    def test_pin_and_code_identifiers(self, itn: OdiaITN) -> None:
        """Verify PIN and code contexts."""
        assert itn.normalize("ମୋ ପିନ ଏକ ଦୁଇ ତିନି ଚାରି") == "ମୋ ପିନ 1234"
        assert itn.normalize("ମୋ ପିନ୍ ନମ୍ବର ୪ ୩ ୨ ୧") == "ମୋ ପିନ୍ ନମ୍ବର 4321"
        assert itn.normalize("କୋଡ ୧ ୨ ୩ ୪") == "କୋଡ 1234"

    def test_pause_comma_cleanup_in_otp(self, itn: OdiaITN) -> None:
        """Verify pause commas in spoken OTP are removed."""
        assert (
            itn.normalize("ମୋ ଓଟିପି ଛଅ, ପାଞ୍ଚ, ଚାରି, ତିନି, ଦୁଇ, ଏକ ଅଟେ") == "ମୋ ଓଟିପି 654321 ଅଟେ"
        )

    def test_incomplete_otp_does_not_guess(self, itn: OdiaITN) -> None:
        """Verify incomplete 2-digit OTP is not guessed or padded."""
        res = itn.normalize("ମୋ ଓଟିପି ଏକ ଦୁଇ ଅଟେ")
        assert res == "ମୋ ଓଟିପି 12 ଅଟେ"

    def test_standalone_odia_otp_parser(self) -> None:
        """Verify OdiaOtpParser operates correctly as a standalone BaseParser."""
        parser = OdiaOtpParser()
        assert parser.entity_type == "otp"

        entity = Entity("ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ", "otp", 0, 25)
        assert parser.parse(entity) == "654321"

        entity_script = Entity("୯୮୭୬", "otp", 0, 4)
        assert parser.parse(entity_script) == "9876"


# ==============================================================================
# 3. Mixed Odia-English Speech
# ==============================================================================


class TestOdiaMixedSpeech:
    """Test suite for mixed Odia-English code-mixed normalization."""

    def test_odia_sentences_with_english_nouns(self, itn: OdiaITN) -> None:
        """Verify Odia sentence structure with English nouns."""
        assert itn.normalize("ମୋ ପାଖରେ five books ଅଛି") == "ମୋ ପାଖରେ 5 books ଅଛି"
        assert itn.normalize("ମୋ ପାଖରେ ପାଞ୍ଚ books ଅଛି") == "ମୋ ପାଖରେ 5 books ଅଛି"
        assert itn.normalize("ସେ office ରେ କାମ କରନ୍ତି") == "ସେ office ରେ କାମ କରନ୍ତି"

    def test_english_sentence_with_odia_numbers(self, itn: OdiaITN) -> None:
        """Verify English sentence containing spoken Odia numbers."""
        assert itn.normalize("I have ପାଞ୍ଚ apples") == "I have 5 apples"
        assert (
            itn.normalize("My phone number is ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ")
            == "My phone number is 9876543210"
        )

    def test_odia_numbers_with_english_units(self, itn: OdiaITN) -> None:
        """Verify Odia number words followed by English units."""
        assert itn.normalize("୫ kg ଚାଉଳ") == "5 kg ଚାଉଳ"
        assert itn.normalize("ପାଞ୍ଚ kg ଚାଉଳ") == "5 kg ଚାଉଳ"
        assert itn.normalize("ଦଶ km ରାସ୍ତା") == "10 km ରାସ୍ତା"

    def test_english_numbers_with_odia_nouns(self, itn: OdiaITN) -> None:
        """Verify English number words followed by Odia nouns and currency."""
        assert itn.normalize("five ବହି") == "5 ବହି"
        assert itn.normalize("two hundred ଟଙ୍କା") == "₹200"
        assert itn.normalize("two hours ଘଣ୍ଟା") == "2 hours ଘଣ୍ଟା"

    def test_english_acronyms_in_odia_text(self, itn: OdiaITN) -> None:
        """Verify acronyms like OTP, PIN, ATM, GST in Odia text."""
        assert itn.normalize("ମୋ OTP ହେଉଛି 1234") == "ମୋ OTP ହେଉଛି 1234"
        assert itn.normalize("ମୋ PIN ନମ୍ବର 4321") == "ମୋ PIN ନମ୍ବର 4321"
        assert itn.normalize("ATM ରୁ 500 ଟଙ୍କା ଉଠାଇଲେ") == "ATM ରୁ ₹500 ଉଠାଇଲେ"
        assert (
            itn.normalize("ମୋ email address xyz@gmail.com ଅଟେ")
            == "ମୋ email address xyz@gmail.com ଅଟେ"
        )

    def test_already_normalized_values_in_odia(self, itn: OdiaITN) -> None:
        """Verify already-normalized currency, dates, and times inside Odia sentences."""
        assert itn.normalize("ସେ ₹500 ଦେଲେ") == "ସେ ₹500 ଦେଲେ"
        assert itn.normalize("ଆଜି 25 December 2025 ଅଟେ") == "ଆଜି 25 December 2025 ଅଟେ"
        assert itn.normalize("ସମୟ 5:30 pm ହୋଇଛି") == "ସମୟ 5:30 pm ହୋଇଛି"
        assert itn.normalize("ତାଙ୍କ ବୟସ 25 ବର୍ଷ") == "ତାଙ୍କ ବୟସ 25 ବର୍ଷ"


# ==============================================================================
# 4. Noisy and Malformed Input Handling
# ==============================================================================


class TestOdiaNoisyAndMalformedInput:
    """Test suite for noisy ASR artifacts and ordinary prose protection."""

    def test_repeated_words(self, itn: OdiaITN) -> None:
        """Verify repeated words in speech do not cause crashes or incorrect parsing."""
        assert itn.normalize("ମୋ ମୋ ଫୋନ ନମ୍ବର 9876543210") == "ମୋ ମୋ ଫୋନ ନମ୍ବର 9876543210"
        assert itn.normalize("ନଅ ନଅ ଆଠ") == "998"

    def test_extra_whitespace(self, itn: OdiaITN) -> None:
        """Verify extra whitespace is cleaned appropriately."""
        assert (
            itn.normalize("ମୋ   ଫୋନ    ନମ୍ବର   9876543210") == "ମୋ ଫୋନ ନମ୍ବର 9876543210"
        )
        assert itn.normalize("ନଅ    ଆଠ   ସାତ   ଛଅ   ପାଞ୍ଚ") == "98765"

    def test_stray_latin_letters_on_units(self, itn: OdiaITN) -> None:
        """Verify stray Latin letter after unit is cleaned."""
        assert itn.normalize("ମାଇନସ 5 ଡିଗ୍ରୀe") == "ମାଇନସ 5 ଡିଗ୍ରୀ"

    def test_unknown_tokens_in_sequence(self, itn: OdiaITN) -> None:
        """Verify unknown tokens are preserved without crashing."""
        assert itn.normalize("ପାଞ୍ଚ xyz ଦଶ") == "5 xyz 10"

    def test_ordinary_prose_protection(self, itn: OdiaITN) -> None:
        """Verify non-numeric ordinary prose remains untouched."""
        assert itn.normalize("ସେମାନେ ଚାରିଆଡ଼େ ଖୋଜିଲେ") == "ସେମାନେ ଚାରିଆଡ଼େ ଖୋଜିଲେ"
        assert itn.normalize("ଘର ବାଟ କଟକ") == "ଘର ବାଟ କଟକ"
        assert itn.normalize("ପାଞ୍ଚଟା ବହି") == "ପାଞ୍ଚଟା ବହି"
        assert itn.normalize("ସେ ଆସିଲେ ଏବଂ ଗଲେ") == "ସେ ଆସିଲେ ଏବଂ ଗଲେ"


# ==============================================================================
# 5. Stage 1 & 2 Regressions
# ==============================================================================


class TestOdiaStage1And2Regressions:
    """Verify all Stage 1 and Stage 2 behaviors are strictly preserved."""

    def test_cardinals_and_scales(self, itn: OdiaITN) -> None:
        """Verify Stage 1 cardinal numbers and compound scale composition."""
        assert itn.normalize("ଏକ ଶହ ପଚିଶ") == "125"
        assert itn.normalize("ଦୁଇ ହଜାର ଚାରି") == "2004"
        assert itn.normalize("ପାଞ୍ଚ ଲକ୍ଷ") == "500000"

    def test_decimals_and_fractions(self, itn: OdiaITN) -> None:
        """Verify Stage 1 decimals and fractional values."""
        assert itn.normalize("ତିନି ଦଶମିକ ଏକ ଚାରି") == "3.14"
        assert itn.normalize("ଦେଢ଼") == "1.5"
        assert itn.normalize("ଅଢ଼େଇ") == "2.5"
        assert itn.normalize("ସାଢ଼େ ପାଞ୍ଚ") == "5.5"

    def test_ordinals(self, itn: OdiaITN) -> None:
        """Verify Stage 1 ordinal numbers."""
        assert itn.normalize("ପ୍ରଥମ ସ୍ଥାନ") == "1 ସ୍ଥାନ"
        assert itn.normalize("ଦ୍ୱିତୀୟ ଶ୍ରେଣୀ") == "2 ଶ୍ରେଣୀ"
        assert itn.normalize("ତୃତୀୟ ଭାଗ") == "3 ଭାଗ"

    def test_dates(self, itn: OdiaITN) -> None:
        """Verify Stage 2 date normalization."""
        assert itn.normalize("୧୫ ଅଗଷ୍ଟ ୧୯୪୭") == "15 ଅଗଷ୍ଟ 1947"
        assert itn.normalize("୨୬ ଜାନୁଆରୀ ୧୯୫୦") == "26 ଜାନୁଆରୀ 1950"
        assert itn.normalize("୧ ଜାନୁଆରୀ ୨୦୨୬") == "1 ଜାନୁଆରୀ 2026"

    def test_clock_times_vs_durations(self, itn: OdiaITN) -> None:
        """Verify Stage 2 clock times vs durations semantic distinction."""
        # Clock time
        assert itn.normalize("ଦେଢ଼ଟା") == "1:30"
        assert itn.normalize("ଅଢ଼େଇଟା") == "2:30"
        assert itn.normalize("ପାଞ୍ଚଟା ବାଜି ତିରିଶ ମିନିଟ") == "5:30"
        # Duration
        assert itn.normalize("ଦେଢ଼ ଘଣ୍ଟା") == "1:30 ଘଣ୍ଟା"
        assert itn.normalize("ଅଢ଼େଇ ଘଣ୍ଟା") == "2:30 ଘଣ୍ଟା"

    def test_currency(self, itn: OdiaITN) -> None:
        """Verify Stage 2 monetary values with rupee symbol."""
        assert itn.normalize("ପାଞ୍ଚ ଶହ ଟଙ୍କା") == "₹500"
        assert itn.normalize("ଦୁଇ ହଜାର ଟଙ୍କା") == "₹2000"

    def test_percentages(self, itn: OdiaITN) -> None:
        """Verify Stage 2 percentage normalization with % symbol."""
        assert itn.normalize("ପଚିଶ ପ୍ରତିଶତ") == "25%"
        assert itn.normalize("ପଚିଶ ଶତକଡ଼ା") == "25%"

    def test_measurement_units(self, itn: OdiaITN) -> None:
        """Verify Stage 2 canonical unit normalization."""
        assert itn.normalize("୫ କିଲୋମିଟର") == "5 km"
        assert itn.normalize("୧୦ କିଲୋଗ୍ରାମ") == "10 kg"
        assert itn.normalize("୨୦ ମିଟର") == "20 m"

    def test_ranges_and_negative_values(self, itn: OdiaITN) -> None:
        """Verify Stage 2 numeric ranges and negative values."""
        assert itn.normalize("୫ରୁ ୧୦") == "5 ରୁ 10"
        assert itn.normalize("ପାଞ୍ଚରୁ ଦଶ") == "5 ରୁ 10"
        assert itn.normalize("ମାଇନସ ୫ ଡିଗ୍ରୀ") == "ମାଇନସ 5 ଡିଗ୍ରୀ"
