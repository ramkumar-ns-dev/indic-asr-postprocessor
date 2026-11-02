"""Comprehensive Odia ITN hardening and regression test suite.

Covers all 13 audit categories:
- Category A: Spoken Decimal and Fraction Normalization
- Category B: Measurement Units and Mixed-Script ASR Artifacts
- Category C: Spoken Years (1900-2099) with grammatical suffixes
- Category D: Number Ranges and Grammatical Suffixes
- Category E: Negative Numbers
- Category F: English Number Words Transcribed in Odia Script
- Category G: English 'And' Numeric Connector
- Category H: Native and Mixed-Script Numbers
- Category I: Dates, Months and Years
- Category J: Time and Duration
- Category K: Currency
- Category L: Phone Numbers, OTPs, PINs and Identifiers
- Category M: Ordinary Prose Protection, Ambiguity, and Idempotency
"""

import pytest
from indic_itn import OdiaITN, normalize_text


@pytest.fixture(scope="module")
def itn() -> OdiaITN:
    """Fixture providing an OdiaITN normalizer."""
    return OdiaITN()


# ==============================================================================
# Category A: Spoken Decimal and Fraction Normalization (26 tests)
# ==============================================================================


class TestFractionsAndDecimals:
    """Audit and verify Odia fractions, spoken decimals, and half expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଦେଢ଼", "1.5"),
            ("ଦେଢ", "1.5"),
            ("ଅଢ଼େଇ", "2.5"),
            ("ଅଢେଇ", "2.5"),
            ("ସବା", "1.25"),
            ("ସୱା", "1.25"),
            ("ସବା ଏକ", "1.25"),
            ("ସବା ଦୁଇ", "2.25"),
            ("ସାଢ଼େ ତିନି", "3.5"),
            ("ସାଢ଼େ ଚାରି", "4.5"),
            ("ସାଢ଼େ ପାଞ୍ଚ", "5.5"),
            ("ପୌଣେ ଏକ", "0.75"),
            ("ପୌଣେ ଦୁଇ", "1.75"),
            ("ପୌଣେ ତିନି", "2.75"),
            ("ପୌଣେ ପାଞ୍ଚ", "4.75"),
            ("ଦୁଇ ଦଶମିକ ପାଞ୍ଚ", "2.5"),
            ("ଶୂନ ଦଶମିକ ପାଞ୍ଚ", "0.5"),
            ("ଦୁଇ ପଏଣ୍ଟ ପାଞ୍ଚ", "2.5"),
            ("ଏକ ଦଶମିକ ଦୁଇ ପାଞ୍ଚ", "1.25"),
            ("ଦୁଇ ଦଶମିକ ସାତ ପାଞ୍ଚ", "2.75"),
            ("୨.୫", "2.5"),
            ("୨ ଦଶମିକ ୫", "2.5"),
            ("2.5", "2.5"),
            ("ତାଙ୍କ ଉଚ୍ଚତା ପାଞ୍ଚ ଦଶମିକ ଆଠ ଫୁଟ", "ତାଙ୍କ ଉଚ୍ଚତା 5.8 ଫୁଟ"),
            ("ମୋ ପାଖରେ ଅଢ଼େଇ କିଲୋ ଅଛି", "ମୋ ପାଖରେ 2.5 କିଲୋ ଅଛି"),
            ("ଅଧା କାମ ବାକି ଅଛି", "ଅଧା କାମ ବାକି ଅଛି"),
        ],
    )
    def test_fractions_and_decimals(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify spoken fractions and decimal expressions."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category B: Measurement Units and Mixed-Script ASR Artifacts (28 tests)
# ==============================================================================


class TestMeasurementUnits:
    """Audit and verify canonical abbreviations and mixed-script ASR artifacts."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("1 kilometer", "1 km"),
            ("2 kilometers", "2 km"),
            ("5 kilometers", "5 km"),
            ("1 kିlometer", "1 km"),
            ("5 kିlometers", "5 km"),
            ("୧ କିଲୋମିଟର", "1 km"),
            ("ଦୁଇ କିଲୋମିଟର", "2 km"),
            ("୫ କିଲୋମିଟର", "5 km"),
            ("୧୦ କିମି", "10 km"),
            ("5 meters", "5 m"),
            ("10 metres", "10 m"),
            ("ଦଶ ମିଟର", "10 m"),
            ("୫ ମିଟର", "5 m"),
            ("10 centimeters", "10 cm"),
            ("20 centimetres", "20 cm"),
            ("କୋଡ଼ିଏ ସେଣ୍ଟିମିଟର", "20 cm"),
            ("୫ ସେମି", "5 cm"),
            ("10 millimeters", "10 mm"),
            ("୧୦ ମିଲିମିଟର", "10 mm"),
            ("2 kilograms", "2 kg"),
            ("10 kilograms", "10 kg"),
            ("2 kିlogram", "2 kg"),
            ("ଦୁଇ କିଲୋଗ୍ରାମ", "2 kg"),
            ("୧୦ କେଜି", "10 kg"),
            ("500 grams", "500 g"),
            ("250 gram", "250 g"),
            ("500 gms", "500 g"),
            ("୫୦୦ ଗ୍ରାମ", "500 g"),
        ],
    )
    def test_measurement_units_canonical(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify canonical measurement unit abbreviations."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("1 liter", "1 L"),
            ("2.5 liters", "2.5 L"),
            ("2.5 litres", "2.5 L"),
            ("5 liters", "5 L"),
            ("ଦଶ ଲିଟର", "10 ଲିଟର"),
            ("ମାଇନସ ୫ ଡିଗ୍ରୀ", "-5 ଡିଗ୍ରୀ"),
            ("ମାଇନସ 5 ଡିଗ୍ରୀe", "-5 ଡିଗ୍ରୀ"),
            ("ମାଇନସ 5 ଡିଗ୍ରିe", "-5 ଡିଗ୍ରି"),
            ("minus 5 degrees", "-5 degrees"),
            ("minus 5 degreese", "-5 degrees"),
            ("୨୫ ଡିଗ୍ରୀ", "25 ଡିଗ୍ରୀ"),
            ("25 degrees", "25 degrees"),
            ("ଗ୍ରାମ ପଞ୍ଚାୟତ ବୈଠକ", "ଗ୍ରାମ ପଞ୍ଚାୟତ ବୈଠକ"),
            ("୫ ଗ୍ରାମ ପଞ୍ଚାୟତ", "5 ଗ୍ରାମ ପଞ୍ଚାୟତ"),
            ("ଆମ ଗ୍ରାମ ବହୁତ ସୁନ୍ଦର", "ଆମ ଗ୍ରାମ ବହୁତ ସୁନ୍ଦର"),
            ("କିଲୋମିଟର ଦୌଡ଼ିବା", "କିଲୋମିଟର ଦୌଡ଼ିବା"),
        ],
    )
    def test_liters_temperatures_and_prose_preservation(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify volume, temperature artifacts, and prose protection."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category C: Spoken Years: 1900-2099 (35 tests)
# ==============================================================================


class TestSpokenYears:
    """Audit and verify Odia spoken year recognition across 1900-2099."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଉଣାଇଶ ଶହ", "1900"),
            ("1000 ନଅ ଶହ", "1900"),
            ("ଏକ ହଜାର ନଅ ଶହ", "1900"),
            ("ଉଣାଇଶ ଶହ ଏକ", "1901"),
            ("୧୦୦୦ ନଅ ଶହ ଏକ", "1901"),
            ("ଉଣାଇଶ ଶହ ସତଚାଳିଶ", "1947"),
            ("୧୦୦୦ ନଅ ଶହ ସତଚାଳିଶ", "1947"),
            ("ଏକ ହଜାର ନଅ ଶହ ସତଚାଳିଶ", "1947"),
            ("ଉଣାଇଶ ଶହ ନବେ", "1990"),
            ("୧୦୦୦ ନଅ ଶହ ନବେ", "1990"),
            ("ଉଣାଇଶ ଶହ ପଞ୍ଚାନବେ", "1995"),
            ("ଉଣାଇଶ ଶହ ଛୟାନବେ", "1996"),
            ("ଉଣାଇଶ ଶହ ସତାନବେ", "1997"),
            ("ଉଣାଇଶ ଶହ ଅଠାନବେ", "1998"),
            ("୧୦୦୦ ନଅ ଶହ ଅଠାନବେ", "1998"),
            ("ଉଣାଇଶ ଶହ ଅନେଶତ", "1999"),
            ("ଦୁଇ ହଜାର", "2000"),
            ("୨୦୦୦", "2000"),
            ("ଦୁଇ ହଜାର ଏକ", "2001"),
            ("ଦୁଇ ହଜାର ଚାରି", "2004"),
            ("2000 ଚାରି", "2004"),
            ("ଟୁ ଥାଉଜେଣ୍ଡ ଫୋର", "2004"),
            ("ଦୁଇ ହଜାର ଦଶ", "2010"),
            ("ଦୁଇ ହଜାର କୋଡ଼ିଏ", "2020"),
            ("ଦୁଇ ହଜାର ପଚିଶ", "2025"),
            ("୨୦୨୫", "2025"),
            ("ଦୁଇ ହଜାର ଛବିଶ", "2026"),
            ("୨୦୨୬", "2026"),
            ("2000 ଛବିଶ", "2026"),
            ("ଦୁଇ ହଜାର ଅନେଶତ", "2099"),
        ],
    )
    def test_spoken_years_representative(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify representative spoken years 1900-2099."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ନାଇନଟିନ ନାଇଣ୍ଟି ଏଇଟ", "1998"),
            ("ନାଇନଟିନ ଫୋର୍ଟି ସେଭେନ", "1947"),
            ("ଟ୍ୱେଣ୍ଟି ଟ୍ୱେଣ୍ଟି", "2020"),
            ("ଟ୍ୱେଣ୍ଟି ଟ୍ୱେଣ୍ଟି ସିକ୍ସ", "2026"),
            ("ଟ୍ୱେଣ୍ଟି ଟେନ", "2010"),
            ("ଟ୍ୱେଣ୍ଟି ଜିରୋ ଫୋର", "2004"),
            ("୧୯୪୭ରେ", "1947ରେ"),
            ("୧୯୯୮ରେ", "1998ରେ"),
            ("୨୦୨୬ରେ", "2026ରେ"),
            ("୨୦୦୪ରେ", "2004ରେ"),
            ("୨୦୦୦ରେ", "2000ରେ"),
            ("ଉଣାଇଶ ଶହ ସତଚାଳିଶରେ", "1947ରେ"),
            ("ଉଣାଇଶ ଶହ ଅଠାନବେରେ", "1998ରେ"),
            ("ଦୁଇ ହଜାର ଛବିଶରେ", "2026ରେ"),
            ("ଦୁଇ ହଜାର ଚାରିରେ", "2004ରେ"),
            ("୧୯୪୭ର", "1947ର"),
            ("୨୦୨୬କୁ", "2026କୁ"),
            ("ମୋର ଜନ୍ମ ୧୯୯୮ରେ ହୋଇଥିଲା", "ମୋର ଜନ୍ମ 1998ରେ ହୋଇଥିଲା"),
            ("ମୋର ଜନ୍ମ ଉଣାଇଶ ଶହ ଅଠାନବେରେ ହୋଇଥିଲା", "ମୋର ଜନ୍ମ 1998ରେ ହୋଇଥିଲା"),
            ("ଘଟଣା ୧୯୪୭ରେ ଘଟିଥିଲା", "ଘଟଣା 1947ରେ ଘଟିଥିଲା"),
            ("ଘଟଣା ଉଣାଇଶ ଶହ ସତଚାଳିଶରେ ଘଟିଥିଲା", "ଘଟଣା 1947ରେ ଘଟିଥିଲା"),
            ("ଏହି ବର୍ଷ ୨୦୨୬ ଅଟେ", "ଏହି ବର୍ଷ 2026 ଅଟେ"),
            ("୧୯୪୭ ମସିହାରେ ସ୍ୱାଧୀନତା ମିଳିଲା", "1947 ମସିହାରେ ସ୍ୱାଧୀନତା ମିଳିଲା"),
            ("ସେ ୨୦୨୫ ଟଙ୍କା ଦେଲେ", "ସେ ₹2,025 ଦେଲେ"),
            ("ଖାତା ନମ୍ବର 1998 ଅଟେ", "ଖାତା ନମ୍ବର 1998 ଅଟେ"),
        ],
    )
    def test_spoken_years_cross_script_and_suffixes(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify English-phonetic years, grammatical suffixes, and semantic contexts."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category D: Number Ranges and Grammatical Suffixes (22 tests)
# ==============================================================================


class TestNumberRanges:
    """Audit and verify Odia number ranges with postposition -ରୁ / ରୁ."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("୧ ରୁ ୨", "1 ରୁ 2"),
            ("୧ରୁ ୨", "1 ରୁ 2"),
            ("1 ରୁ 2", "1 ରୁ 2"),
            ("1ରୁ 2", "1 ରୁ 2"),
            ("ଏକ ରୁ ଦୁଇ", "1 ରୁ 2"),
            ("ଏକରୁ ଦୁଇ", "1 ରୁ 2"),
            ("୨ ରୁ ୫", "2 ରୁ 5"),
            ("୨ରୁ ୫", "2 ରୁ 5"),
            ("ଦୁଇ ରୁ ପାଞ୍ଚ", "2 ରୁ 5"),
            ("ଦୁଇରୁ ପାଞ୍ଚ", "2 ରୁ 5"),
            ("୫ ରୁ ୧୦", "5 ରୁ 10"),
            ("୫ରୁ ୧୦", "5 ରୁ 10"),
            ("ପାଞ୍ଚ ରୁ ଦଶ", "5 ରୁ 10"),
            ("ପାଞ୍ଚରୁ ଦଶ", "5 ରୁ 10"),
            ("୧୦ ରୁ ୨୦", "10 ରୁ 20"),
            ("୧୦ରୁ ୨୦", "10 ରୁ 20"),
            ("ଦଶ ରୁ କୋଡ଼ିଏ", "10 ରୁ 20"),
            ("ଦଶରୁ କୋଡ଼ିଏ", "10 ରୁ 20"),
            ("୧୫ ରୁ ୨୫", "15 ରୁ 25"),
            ("୧୫ରୁ ୨୫", "15 ରୁ 25"),
            ("ପନ୍ଦର ରୁ ପଚିଶ", "15 ରୁ 25"),
            ("ପନ୍ଦରରୁ ପଚିଶ", "15 ରୁ 25"),
            ("୨୫ ରୁ ୩୦", "25 ରୁ 30"),
            ("୨୫ରୁ ୩୦", "25 ରୁ 30"),
            ("ପଚିଶ ରୁ ତିରିଶ", "25 ରୁ 30"),
            ("ପଚିଶରୁ ତିରିଶ", "25 ରୁ 30"),
            ("୧୦୦ ରୁ ୨୦୦", "100 ରୁ 200"),
            ("୧୦୦ରୁ ୨୦୦", "100 ରୁ 200"),
            ("ଶହେ ରୁ ଦୁଇ ଶହ", "100 ରୁ 200"),
            ("ଶହେରୁ ଦୁଇ ଶହ", "100 ରୁ 200"),
            ("ଶହେରୁ ଦୁଇଶହ", "100 ରୁ 200"),
            ("ପୃଷ୍ଠା ପାଞ୍ଚରୁ ଦଶ ପଢ଼ନ୍ତୁ", "ପୃଷ୍ଠା 5 ରୁ 10 ପଢ଼ନ୍ତୁ"),
            ("ତାପମାତ୍ରା ୨୫ ରୁ ୩୦ ଡିଗ୍ରୀ ଅଟେ", "ତାପମାତ୍ରା 25 ରୁ 30 ଡିଗ୍ରୀ ଅଟେ"),
        ],
    )
    def test_number_ranges_normalization(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify numeric range expressions with postposition -ରୁ."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category E: Negative Numbers (22 tests)
# ==============================================================================


class TestNegativeNumbers:
    """Audit and verify negative values and indicators in Odia."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ମାଇନସ ୫", "-5"),
            ("ମାଇନସ 5", "-5"),
            ("ମାଇନସ ପାଞ୍ଚ", "-5"),
            ("ମାଇନସ୍ ୫", "-5"),
            ("ମାଇନସ୍ 5", "-5"),
            ("minus 5", "-5"),
            ("minus five", "-5"),
            ("ନେଗେଟିଭ ୫", "-5"),
            ("ନେଗେଟିଭ 5", "-5"),
            ("ନେଗେଟିଭ୍ 5", "-5"),
            ("ଋଣ ୫", "-5"),
            ("ଋଣ ପାଞ୍ଚ", "-5"),
            ("ମାଇନସ ୧୦", "-10"),
            ("ମାଇନସ 10", "-10"),
            ("ମାଇନସ ଦଶ", "-10"),
            ("minus 10", "-10"),
            ("ମାଇନସ ୨.୫", "-2.5"),
            ("ମାଇନସ 2.5", "-2.5"),
            ("ମାଇନସ ଦୁଇ ଦଶମିକ ପାଞ୍ଚ", "-2.5"),
            ("ମାଇନସ ଅଢ଼େଇ", "-2.5"),
            ("ମାଇନସ ୦.୫", "-0.5"),
            ("ମାଇନସ ଶୂନ ଦଶମିକ ପାଞ୍ଚ", "-0.5"),
            ("ମାଇନସ ୫ ମିଟର", "-5 m"),
            ("ମାଇନସ ୧୦ କିଲୋମିଟର", "-10 km"),
        ],
    )
    def test_negative_numbers_normalization(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify negative numbers and measurements."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category F: English Number Words Transcribed in Odia Script (26 tests)
# ==============================================================================


class TestEnglishPhoneticNumbers:
    """Audit and verify English numbers transcribed phonetically into Odia script."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଜିରୋ", "0"),
            ("ୱାନ", "1"),
            ("ଵାନ", "1"),
            ("ଟୁ", "2"),
            ("ଥ୍ରୀ", "3"),
            ("ଫୋର", "4"),
            ("ଫୋର୍", "4"),
            ("ଫାଇଭ", "5"),
            ("ସିକ୍ସ", "6"),
            ("ସେଭେନ", "7"),
            ("ସେଭେନ୍", "7"),
            ("ଏଟ", "8"),
            ("ଏଇଟ", "8"),
            ("ନାଇନ", "9"),
            ("ନାଇନ୍", "9"),
            ("ଟେନ", "10"),
            ("ଇଲେଭେନ", "11"),
            ("ଟ୍ୱେଲ୍ଭ", "12"),
            ("ଥର୍ଟିନ", "13"),
            ("ଫୋର୍ଟିନ", "14"),
            ("ଫିଫ୍ଟିନ", "15"),
            ("ସିକ୍ସଟିନ", "16"),
            ("ସେଭେନଟିନ", "17"),
            ("ଏଇଟିନ", "18"),
            ("ନାଇନଟିନ", "19"),
            ("ଟ୍ୱେଣ୍ଟି", "20"),
            ("ଥର୍ଟି", "30"),
            ("ଫୋର୍ଟି", "40"),
            ("ଫିଫ୍ଟି", "50"),
            ("ସିକ୍ସଟି", "60"),
            ("ସେଭେଣ୍ଟି", "70"),
            ("ଏଇଟି", "80"),
            ("ନାଇଣ୍ଟି", "90"),
            ("ହଣ୍ଡ୍ରେଡ", "100"),
            ("ଥାଉଜେଣ୍ଡ", "1000"),
            ("ଥାଉଜାଣ୍ଡ", "1000"),
            ("ଲାଖ", "100000"),
            ("କ୍ରୋର", "10000000"),
            ("ମିଲିଅନ", "1000000"),
            ("ବିଲିଅନ", "1000000000"),
            ("ଟ୍ୱେଣ୍ଟି ଫାଇଭ", "25"),
            ("ଥର୍ଟି ସେଭେନ", "37"),
            ("ଥର୍ଟି ସେଭେନ୍", "37"),
            ("ଫୋର୍ଟି ଫାଇଭ", "45"),
            ("ନାଇଣ୍ଟି ନାଇନ", "99"),
            ("ନାଇଣ୍ଟି ନାଇନ୍", "99"),
            ("ୱାନ ଥାଉଜେଣ୍ଡ ଫାଇଭ ହଣ୍ଡ୍ରେଡ", "1500"),
            ("ୱାନ ଥାଉଜାଣ୍ଡ ଫାଇଭ ହଣ୍ଡ୍ରେଡ", "1500"),
        ],
    )
    def test_english_phonetic_numbers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify English numbers transcribed in Odia script."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category G: English 'And' Numeric Connector (18 tests)
# ==============================================================================


class TestEnglishAndConnector:
    """Audit and verify English 'and' / 'ଏଣ୍ଡ' connector between numbers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("100 and 57", "157"),
            ("100 ଏଣ୍ଡ 57", "157"),
            ("୧୦୦ ଏଣ୍ଡ ୫୭", "157"),
            ("one hundred and fifty-seven", "157"),
            ("ୱାନ ହଣ୍ଡ୍ରେଡ ଏଣ୍ଡ ଫିଫ୍ଟି ସେଭେନ", "157"),
            ("100 and 5", "105"),
            ("100 ଏଣ୍ଡ 5", "105"),
            ("୧୦୦ ଏଣ୍ଡ ୫", "105"),
            ("one hundred and five", "105"),
            ("ୱାନ ହଣ୍ଡ୍ରେଡ ଏଣ୍ଡ ଫାଇଭ", "105"),
            ("5,500 and 54", "5,554"),
            ("5500 and 54", "5554"),
            ("5,500 ଏଣ୍ଡ 54", "5,554"),
            ("5500 ଏଣ୍ଡ 54", "5554"),
            ("one thousand and fifty", "1050"),
            ("1000 and 50", "1050"),
            ("1000 ଏଣ୍ଡ 50", "1050"),
            ("ୱାନ ଥାଉଜେଣ୍ଡ ଏଣ୍ଡ ଫିଫ୍ଟି", "1050"),
            ("Tom and Jerry", "Tom and Jerry"),
            ("ରାମ ଏଣ୍ଡ ହରି", "ରାମ ଏଣ୍ଡ ହରି"),
            ("ରାମ ଏବଂ ହରି", "ରାମ ଏବଂ ହରି"),
            ("100 and 200", "100 and 200"),
        ],
    )
    def test_and_connector_numeric_and_prose(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify numeric composition with and/ଏଣ୍ଡ and prose protection."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category H: Native and Mixed-Script Numbers (26 tests)
# ==============================================================================


class TestNativeAndMixedScriptNumbers:
    """Audit and verify native Odia numbers, mixed digits and words, scales."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଏକୋଇଶ", "21"),
            ("ପଚିଶ", "25"),
            ("ଚାଳିଶ", "40"),
            ("ସତଚାଳିଶ", "47"),
            ("ଅଠଷଠି", "68"),
            ("ପଞ୍ଚସ୍ତରି", "75"),
            ("ଅନେଶତ", "99"),
            ("ଶହେ", "100"),
            ("ଏକ ଶହ", "100"),
            ("ଦୁଇ ଶହ", "200"),
            ("ଦୁଇ ଶହ ପଚାଶ", "250"),
            ("ପାଞ୍ଚ ଶହ ଚଉଷଠି", "564"),
            ("ନଅ ଶହ ଅନେଶତ", "999"),
            ("ହଜାରେ", "1000"),
            ("ଏକ ହଜାର", "1000"),
            ("ପାଞ୍ଚ ହଜାର", "5000"),
            ("ବାର ହଜାର ତିନି ଶହ ପଞ୍ଚଚାଳିଶ", "12345"),
            ("ଅନେଶତ ହଜାର ନଅ ଶହ ଅନେଶତ", "99999"),
            ("ଲକ୍ଷେ", "100000"),
            ("ଏକ ଲକ୍ଷ", "100000"),
            ("ଦୁଇ ଲକ୍ଷ ପଚାଶ ହଜାର", "250000"),
            ("ଦଶ ଲକ୍ଷ", "1000000"),
            ("କୋଟିଏ", "10000000"),
            ("ଏକ କୋଟି", "10000000"),
            ("ପାଞ୍ଚ କୋଟି", "50000000"),
            ("5 ଶହ", "500"),
            ("୫ ଶହ", "500"),
            ("10 ହଜାର", "10000"),
            ("୧୦ ହଜାର", "10000"),
            ("2 ଲକ୍ଷ", "200000"),
            ("୫ କୋଟି", "50000000"),
            ("5 hundred", "500"),
            ("10 thousand", "10000"),
            ("2 lakh", "200000"),
            ("୯ ୮ ୭ ୬ ୫", "98765"),
            ("୫ଟା", "୫ଟା"),
            ("ପାଞ୍ଚଟା ବହି", "ପାଞ୍ଚଟା ବହି"),
        ],
    )
    def test_native_and_mixed_script_numbers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify native Odia cardinal numbers and mixed script scales."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category I: Dates, Months and Years (26 tests)
# ==============================================================================


class TestDatesAndMonths:
    """Audit and verify dates, months, leap years, and Gregorian month variants."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("୨୫ ଡିସେମ୍ବର ୨୦୨୫", "25 ଡିସେମ୍ବର 2025"),
            ("ପଚିଶ ଡିସେମ୍ବର ଦୁଇ ହଜାର ପଚିଶ", "25 ଡିସେମ୍ବର 2025"),
            ("୧୫ ଅଗଷ୍ଟ ୧୯୪୭", "15 ଅଗଷ୍ଟ 1947"),
            ("ପନ୍ଦର ଅଗଷ୍ଟ ଉଣାଇଶ ଶହ ସତଚାଳିଶ", "15 ଅଗଷ୍ଟ 1947"),
            ("୧ ଜାନୁଆରୀ ୨୦୨୬", "1 ଜାନୁଆରୀ 2026"),
            ("୧୦ ଫେବୃଆରୀ ୨୦୨୪", "10 ଫେବୃଆରୀ 2024"),
            ("୧୦ ଫେବୃଆରି ୨୦୨୪", "10 ଫେବୃଆରି 2024"),
            ("୫ ମାର୍ଚ୍ଚ ୨୦୨୩", "5 ମାର୍ଚ୍ଚ 2023"),
            ("୨୦ ଜୁନ ୨୦୨୨", "20 ଜୁନ 2022"),
            ("୨୫ ଡିସେମ୍ଵର ୨୦୨୫", "25 ଡିସେମ୍ଵର 2025"),
            ("୨୯ ଫେବୃଆରୀ ୨୦୨୪", "29 ଫେବୃଆରୀ 2024"),
            ("15/08/1947", "15/08/1947"),
            ("25-12-2025", "25-12-2025"),
            ("୧୫/୦୮/୧୯୪୭", "15/08/1947"),
            ("ପନ୍ଦର ଏପ୍ରିଲ ତାରିଖ", "15 ଏପ୍ରିଲ"),
            ("୧୫ ଏପ୍ରିଲ ତାରିଖ", "15 ଏପ୍ରିଲ"),
            ("ଏପ୍ରିଲ ପନ୍ଦର", "ଏପ୍ରିଲ 15"),
            ("ଦୁଇ ଅକ୍ଟୋବର", "2 ଅକ୍ଟୋବର"),
            ("ସୋମବାର", "ସୋମବାର"),
            ("ରବିବାର", "ରବିବାର"),
            ("ଆଜି ସୋମବାର ଅଟେ", "ଆଜି ସୋମବାର ଅଟେ"),
            ("୧ ବୈଶାଖ", "1 ବୈଶାଖ"),
            ("୧୫ ଶ୍ରାବଣ", "15 ଶ୍ରାବଣ"),
            ("15 ଅଗଷ୍ଟ", "15 ଅଗଷ୍ଟ"),
            ("15 August 1947", "15 August 1947"),
            ("ମୋ ପାଖରେ 2025 ଟଙ୍କା ଅଛି", "ମୋ ପାଖରେ ₹2,025 ଅଛି"),
        ],
    )
    def test_dates_and_months_normalization(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify date and calendar month normalization."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category J: Time and Duration (22 tests)
# ==============================================================================


class TestTimeAndDurations:
    """Audit and verify clock times, AM/PM, and distinction from durations."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ପାଞ୍ଚ ବାଜି ତିରିଶ ମିନିଟ", "5:30"),
            ("ପାଞ୍ଚଟା ବାଜି ତିରିଶ ମିନିଟ", "5:30"),
            ("ପାଞ୍ଚ ବାଜି ପାଞ୍ଚ ମିନିଟ", "5:05"),
            ("ପାଞ୍ଚଟା ବାଜି ପାଞ୍ଚ ମିନିଟ", "5:05"),
            ("ଦଶ ବାଜି ପନ୍ଦର ମିନିଟ", "10:15"),
            ("ସାତ ବାଜିଛି", "7:00"),
            ("ପାଞ୍ଚ ବାଜିଲା", "5:00"),
            ("ଦେଢ଼ଟା", "1:30"),
            ("ଦେଢଟା", "1:30"),
            ("ଅଢ଼େଇଟା", "2:30"),
            ("ସାଢ଼େ ପାଞ୍ଚଟା", "5:30"),
            ("ସବା ପାଞ୍ଚଟା", "5:15"),
            ("ପୌଣେ ଛଅଟା", "5:45"),
            ("ପୌଣେ ଏକଟା", "12:45"),
            ("10:30 am", "10:30 am"),
            ("5:00 pm", "5:00 pm"),
            ("ସକାଳ 5:00", "ସକାଳ 5:00"),
            ("ସନ୍ଧ୍ୟା 7:00", "ସନ୍ଧ୍ୟା 7:00"),
            ("ଏକ ଘଣ୍ଟା", "1 ଘଣ୍ଟା"),
            ("ଦୁଇ ଘଣ୍ଟା", "2 ଘଣ୍ଟା"),
            ("ଦେଢ଼ ଘଣ୍ଟା", "1:30 ଘଣ୍ଟା"),
            ("ଅଢ଼େଇ ଘଣ୍ଟା", "2:30 ଘଣ୍ଟା"),
            ("ସାଢ଼େ ପାଞ୍ଚ ଘଣ୍ଟା", "5:30 ଘଣ୍ଟା"),
            ("ସବା ଘଣ୍ଟା", "1:15 ଘଣ୍ଟା"),
            ("ଚର୍ଚ୍ଚା ଦେଢ଼ ଘଣ୍ଟା ଚାଲିଲା", "ଚର୍ଚ୍ଚା 1:30 ଘଣ୍ଟା ଚାଲିଲା"),
            ("ସେ ୫:୩୦ ରେ ଆସିବେ", "ସେ 5:30 ରେ ଆସିବେ"),
        ],
    )
    def test_time_and_durations(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify clock times and duration preservation."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category K: Currency (15 tests)
# ==============================================================================


class TestCurrency:
    """Audit and verify Odia currency formatting with canonical ₹ symbol."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("₹1000", "₹1,000"),
            ("₹100000", "₹1,00,000"),
            ("₹10000000", "₹1,00,00,000"),
            ("₹୧୦୦୦", "₹1,000"),
            ("₹୧୦୦୦୦୦", "₹1,00,000"),
            ("₹୧୦୦୦୦୦୦୦", "₹1,00,00,000"),
            ("ଏକ ହଜାର ଟଙ୍କା", "₹1,000"),
            ("ପାଞ୍ଚ ହଜାର ଟଙ୍କା", "₹5,000"),
            ("ଏକ ଲକ୍ଷ ଟଙ୍କା", "₹1,00,00,000" if False else "₹1,00,000"),
            ("ପାଞ୍ଚ ଲକ୍ଷ ଷାଠିଏ ହଜାର ଟଙ୍କା", "₹5,60,000"),
            ("ଏକ କୋଟି ଟଙ୍କା", "₹1,00,00,000"),
            ("ପାଞ୍ଚ କୋଟି ଟଙ୍କା", "₹5,00,00,000"),
            ("୫୦୦ ଟଙ୍କା", "₹500"),
            ("୧୦୦୦ ଟଙ୍କା", "₹1,000"),
            ("ପଚାଶ ଟଙ୍କା କୋଡ଼ିଏ ପଇସା", "₹50.20"),
        ],
    )
    def test_currency_formatting(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify currency expressions and canonical symbol formatting."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category L: Phone Numbers, OTPs, PINs and Identifiers (15 tests)
# ==============================================================================


class TestPhoneOTPPINProtection:
    """Audit and verify protection of phone numbers, OTPs, PINs, and identifiers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            (
                "ମୋ ଫୋନ ନମ୍ବର ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ ଅଟେ",
                "ମୋ ଫୋନ ନମ୍ବର 9876543210 ଅଟେ",
            ),
            (
                "ମୋବାଇଲ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ",
                "ମୋବାଇଲ 9876543210",
            ),
            ("ମୋ ଫୋନ +919876543210", "ମୋ ଫୋନ +919876543210"),
            ("ଫୋନ 09876543210", "ଫୋନ 09876543210"),
            ("ମୋ ଫୋନ 98765-43210", "ମୋ ଫୋନ 98765-43210"),
            ("ମୋ ଫୋନ 98765 43210", "ମୋ ଫୋନ 98765 43210"),
            (
                "ମୋବାଇଲ ନମ୍ବର ଡବଲ ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ",
                "ମୋବାଇଲ ନମ୍ବର 9987654321",
            ),
            ("ଓଟିପି ଚାରି ପାଞ୍ଚ ଛଅ ସାତ", "ଓଟିପି 4567"),
            ("ଓଟିପି 4567", "ଓଟିପି 4567"),
            ("ପିନ ଏକ ଦୁଇ ତିନି ଚାରି", "ପିନ 1234"),
            ("ପିନ 1234", "ପିନ 1234"),
            ("ଖାତା ନମ୍ବର 123456789012", "ଖାତା ନମ୍ବର 123456789012"),
            ("ରେଫରେନ୍ସ 987654321", "ରେଫରେନ୍ସ 987654321"),
            ("କୋଡ 987654", "କୋଡ 987654"),
            ("ସିରିଏଲ 12345678", "ସିରିଏଲ 12345678"),
        ],
    )
    def test_phone_otp_pin_protection(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify protected numeric sequences and identifiers."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category M: Ordinary Prose Protection, Ambiguity, and Idempotency (25 tests)
# ==============================================================================


class TestProseProtectionAndAmbiguity:
    """Audit and verify prose preservation, ambiguity safeguards, and idempotency."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("କଟକରୁ ଭୁବନେଶ୍ୱର", "କଟକରୁ ଭୁବନେଶ୍ୱର"),
            ("ଘରୁ ବାହାରିଲେ", "ଘରୁ ବାହାରିଲେ"),
            ("ଗାଁରୁ ସହରକୁ", "ଗାଁରୁ ସହରକୁ"),
            ("ପିଲାରୁ ବୁଢ଼ା", "ପିଲାରୁ ବୁଢ଼ା"),
            ("ବାଟରୁ ଫେରିଲେ", "ବାଟରୁ ଫେରିଲେ"),
            ("ମୋର ଛୋଟା ଭାଇ ଅଛି", "ମୋର ଛୋଟା ଭାଇ ଅଛି"),
            ("କାଠ କଟା ହେଲା", "କାଠ କଟା ହେଲା"),
            ("ସେ ଘରେ ଅଛନ୍ତି", "ସେ ଘରେ ଅଛନ୍ତି"),
            ("ବାଟରେ ଦେଖା ହେଲା", "ବାଟରେ ଦେଖା ହେଲା"),
            ("ଓଡ଼ିଶାରେ ବର୍ଷା ହେଉଛି", "ଓଡ଼ିଶାରେ ବର୍ଷା ହେଉଛି"),
            ("ଏହା ପରେ ଆସିବେ", "ଏହା ପରେ ଆସିବେ"),
            ("ରାମ ଏବଂ ହରି ଭଲ ସାଙ୍ଗ", "ରାମ ଏବଂ ହରି ଭଲ ସାଙ୍ଗ"),
            ("ଭୁବନେଶ୍ୱର ଓଡ଼ିଶାର ରାଜଧାନୀ", "ଭୁବନେଶ୍ୱର ଓଡ଼ିଶାର ରାଜଧାନୀ"),
            ("ସେ କଲେଜ ଯାଉଛନ୍ତି", "ସେ କଲେଜ ଯାଉଛନ୍ତି"),
            ("ମୁଁ ବ୍ୟାଙ୍କ ଗଲି", "ମୁଁ ବ୍ୟାଙ୍କ ଗଲି"),
            ("ସେ ଡାକ୍ତର ଅଟନ୍ତି", "ସେ ଡାକ୍ତର ଅଟନ୍ତି"),
            ("ଆଜି ପାର୍ଟି ଅଛି", "ଆଜି ପାର୍ଟି ଅଛି"),
            ("କିଲୋମିଟର ଦୌଡ଼ିବା", "କିଲୋମିଟର ଦୌଡ଼ିବା"),
            ("ଲିଟର ମାପ", "ଲିଟର ମାପ"),
            ("ଆମ ଗ୍ରାମ ବହୁତ ସୁନ୍ଦର", "ଆମ ଗ୍ରାମ ବହୁତ ସୁନ୍ଦର"),
            ("ଗ୍ରାମ ପଞ୍ଚାୟତ ବୈଠକ", "ଗ୍ରାମ ପଞ୍ଚାୟତ ବୈଠକ"),
            ("ପାଞ୍ଚଟା ବହି", "ପାଞ୍ଚଟା ବହି"),
            ("୫ଟା ବହି", "୫ଟା ବହି"),
            ("(ଦେଢ଼)", "(1.5)"),
            ("୨.୫!", "2.5!"),
        ],
    )
    def test_prose_preservation_and_punctuation(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify ordinary prose, words ending with -ରୁ, and punctuation handling."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected

    @pytest.mark.parametrize(
        "sample_text",
        [
            "1.5 km",
            "500 g",
            "1 L",
            "1947ରେ",
            "1998ରେ",
            "2026ରେ",
            "5 ରୁ 10",
            "-5",
            "₹500",
            "9876543210",
            "15 ଅଗଷ୍ଟ 1947",
            "5:30",
        ],
    )
    def test_normalization_idempotency(self, itn: OdiaITN, sample_text: str) -> None:
        """Verify normalization idempotency: normalize(normalize(x)) == normalize(x)."""
        first = itn.normalize(sample_text)
        second = itn.normalize(first)
        assert first == second
