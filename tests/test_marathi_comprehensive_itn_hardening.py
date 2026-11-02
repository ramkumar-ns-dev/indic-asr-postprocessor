"""Comprehensive Marathi ITN hardening and regression test suite.

Covers all 13 audit categories:
- Category A: Spoken Decimal and Fraction Normalization
- Category B: Measurement Units and Mixed-Script ASR Artifacts
- Category C: Spoken Years (1900-2099) with grammatical suffixes
- Category D: Number Ranges and Grammatical Inflections
- Category E: Negative Numbers
- Category F: English Number Words Transcribed in Marathi Script
- Category G: English 'And' Numeric Connector
- Category H: Native and Mixed-Script Numbers
- Category I: Dates, Months and Years
- Category J: Time and Duration
- Category K: Currency
- Category L: Phone Numbers, OTPs, PINs and Identifiers
- Category M: Ordinary Prose Protection, Ambiguity, and Idempotency
"""

import pytest
from indic_itn import IndicITN, MarathiITN, normalize_text


@pytest.fixture(scope="module")
def itn() -> MarathiITN:
    """Fixture providing a MarathiITN normalizer."""
    return MarathiITN()


# ==============================================================================
# Category A: Spoken Decimal and Fraction Normalization (26 tests)
# ==============================================================================


class TestFractionsAndDecimals:
    """Audit and verify Marathi fractions, spoken decimals, and half expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("दीड", "1.5"),
            ("अडीच", "2.5"),
            ("सव्वा", "1.25"),
            ("पाव", "0.25"),
            ("अर्धा", "0.5"),
            ("अर्धी", "0.5"),
            ("अर्धे", "0.5"),
            ("पाऊण", "0.75"),
            ("साडेतीन", "3.5"),
            ("साडेचार", "4.5"),
            ("साडेपाच", "5.5"),
            ("साडेसहा", "6.5"),
            ("साडेसात", "7.5"),
            ("साडेआठ", "8.5"),
            ("साडेनऊ", "9.5"),
            ("सव्वादोन", "2.25"),
            ("सव्वातीन", "3.25"),
            ("सव्वाचार", "4.25"),
            ("पावणेदोन", "1.75"),
            ("पावणेतीन", "2.75"),
            ("पावणेचार", "3.75"),
            ("पावणेपाच", "4.75"),
            ("दोन पॉईंट पाच", "2.5"),
            ("शून्य दशांश पाच", "0.5"),
            ("तीन पॉईंट एक चार", "3.14"),
            ("साडेतीन हजार", "3500"),
        ],
    )
    def test_fraction_and_decimal_normalization(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify standalone and compound fractions and decimal words normalize correctly."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category B: Measurement Units and Mixed-Script ASR Artifacts (26 tests)
# ==============================================================================


class TestMeasurementUnitsAndMixedScript:
    """Audit and verify Marathi measurement units and mixed-script ASR artifacts."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("1 kilometer", "1 km"),
            ("2 kilometers", "2 km"),
            ("5 meters", "5 m"),
            ("10 centimeters", "10 cm"),
            ("2 kilograms", "2 kg"),
            ("500 grams", "500 g"),
            ("५०० ग्रॅम", "500 g"),
            ("५०० ग्राम", "500 g"),
            ("1 liter", "1 L"),
            ("2.5 liters", "2.5 L"),
            ("1 kिlometer", "1 km"),
            ("2 kिlogram", "2 kg"),
            ("५ kिlometer", "5 km"),
            ("पाच किलोमीटर", "5 km"),
            ("पाच किलोग्राम", "5 kg"),
            ("दहा मीटर", "10 m"),
            ("वीस सेंटीमीटर", "20 cm"),
            ("१० मिलीमीटर", "10 mm"),
            ("दहा लिटर", "10 लिटर"),
            ("अडीच किलो", "2.5 किलो"),
            ("मायनस पाच अंश", "-5 अंश"),
            ("मायनस 5 डिग्री", "-5 डिग्री"),
            ("मायनस 5 डिग्रीe", "-5 डिग्री"),
            ("मायनस 5 अंशe", "-5 अंश"),
            ("५०० ग्रामपंचायत", "500 ग्रामपंचायत"),
            ("किलोमीटर पळणे", "किलोमीटर पळणे"),
        ],
    )
    def test_measurement_unit_normalization(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify measurement units, mixed-script artifacts, and prose protection."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category C: Spoken Years: 1900-2099 (32 tests)
# ==============================================================================


class TestSpokenYears:
    """Audit and verify Marathi spoken year recognition and attached grammatical suffixes."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("एकोणीसशे", "1900"),
            ("एकोणीसशे एक", "1901"),
            ("एकोणीसशे सत्तेचाळीस", "1947"),
            ("एकोणीसशे नव्वद", "1990"),
            ("एकोणीसशे पंच्याण्णव", "1995"),
            ("एकोणीसशे शहाण्णव", "1996"),
            ("एकोणीसशे सत्याण्णव", "1997"),
            ("एकोणीसशे अठ्ठ्याण्णव", "1998"),
            ("एकोणीसशे नव्व्याण्णव", "1999"),
            ("दोन हजार", "2000"),
            ("दोन हजार एक", "2001"),
            ("दोन हजार चार", "2004"),
            ("दोन हजार दहा", "2010"),
            ("दोन हजार वीस", "2020"),
            ("दोन हजार पंचवीस", "2025"),
            ("दोन हजार सव्वीस", "2026"),
            ("1000 नऊशे सत्तेचाळीस", "1947"),
            ("नाइन्टीन नाइंटी एट", "1998"),
            ("नाइन्टीन फोर्टीन", "1914"),
            ("नाइन्टीन फोर्टी सेव्हन", "1947"),
            ("नाइन्टीन ओ फोर", "1904"),
            ("नाइन्टीन ओ वन", "1901"),
            ("ट्वेंटी ट्वेंटी सिक्स", "2026"),
            ("ट्वेंटी ट्वेंटी", "2020"),
            ("ट्वेंटी टेन", "2010"),
            ("ट्वेंटी ओ फोर", "2004"),
            ("१९४७मध्ये", "1947 मध्ये"),
            ("१९४७साली", "1947 साली"),
            ("२०२६मध्ये", "2026 मध्ये"),
            ("एकोणीसशे सत्तेचाळीसमध्ये", "1947 मध्ये"),
            (
                "भारताला १९४७साली स्वातंत्र्य मिळाले.",
                "भारताला 1947 साली स्वातंत्र्य मिळाले.",
            ),
            ("माझा जन्म १९९८ मध्ये झाला.", "माझा जन्म 1998 मध्ये झाला."),
        ],
    )
    def test_spoken_year_normalization(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify spoken four-digit years and attached suffixes in Marathi."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category D: Number Ranges and Grammatical Inflections (22 tests)
# ==============================================================================


class TestNumberRangesAndInflections:
    """Audit and verify Marathi number ranges and inflected forms with पासून and पर्यंत."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("1 ते 2", "1 ते 2"),
            ("2 ते 5", "2 ते 5"),
            ("5 ते 10", "5 ते 10"),
            ("10 ते 20", "10 ते 20"),
            ("15 ते 25", "15 ते 25"),
            ("25 ते 30", "25 ते 30"),
            ("100 ते 200", "100 ते 200"),
            ("दोन ते पाच", "2 ते 5"),
            ("पाच ते दहा", "5 ते 10"),
            ("शंभर ते दोनशे", "100 ते 200"),
            ("५ते१०", "5 ते 10"),
            ("1ते2", "1 ते 2"),
            ("पाचतेदहा", "5 ते 10"),
            ("1 पासून 2 पर्यंत", "1 पासून 2 पर्यंत"),
            ("५ पासून १० पर्यंत", "5 पासून 10 पर्यंत"),
            ("एकापासून दोनपर्यंत", "1 पासून 2 पर्यंत"),
            ("दोनपासून पाचपर्यंत", "2 पासून 5 पर्यंत"),
            ("पाचपासून दहापर्यंत", "5 पासून 10 पर्यंत"),
            ("दहापासून वीसपर्यंत", "10 पासून 20 पर्यंत"),
            ("पंधरापासून पंचवीसपर्यंत", "15 पासून 25 पर्यंत"),
            ("वीसपासून तीसपर्यंत", "20 पासून 30 पर्यंत"),
            ("दहापर्यंत", "10 पर्यंत"),
        ],
    )
    def test_number_ranges_and_inflections(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify range normalization, inflected number stems, and connectors."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category E: Negative Numbers (22 tests)
# ==============================================================================


class TestNegativeNumbers:
    """Audit and verify Marathi negative numbers, decimals, and temperature expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("मायनस 5", "-5"),
            ("मायनस 10", "-10"),
            ("मायनस 2.5", "-2.5"),
            ("ऋण 5", "-5"),
            ("उणे 5", "-5"),
            ("minus 10", "-10"),
            ("नेगेटिव्ह 5", "-5"),
            ("नेगेटिव 10", "-10"),
            ("निगेटिव्ह 20", "-20"),
            ("मायनस पाच", "-5"),
            ("ऋण दहा", "-10"),
            ("उणे वीस", "-20"),
            ("minus पाच", "-5"),
            ("negative दहा", "-10"),
            ("मायनस 0.5", "-0.5"),
            ("नेगेटिव्ह 2.5", "-2.5"),
            ("minus 0.5", "-0.5"),
            ("-5", "-5"),
            ("−10", "-10"),
            ("मायनस पाच अंश", "-5 अंश"),
            ("मायनस 5 डिग्री", "-5 डिग्री"),
            ("मायनस 2.5 kg", "-2.5 kg"),
        ],
    )
    def test_negative_numbers_normalization(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify negative integers, decimals, measurements, and indicators."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category F: English Phonetic Numbers (26 tests)
# ==============================================================================


class TestEnglishPhoneticNumbers:
    """Audit and verify English numbers transcribed into Devanagari script."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("झिरो", "0"),
            ("वन", "1"),
            ("टू", "2"),
            ("थ्री", "3"),
            ("फोर", "4"),
            ("फाइव्ह", "5"),
            ("सिक्स", "6"),
            ("सेव्हन", "7"),
            ("एट", "8"),
            ("नाइन", "9"),
            ("टेन", "10"),
            ("इलेव्हन", "11"),
            ("ट्वेल्व्ह", "12"),
            ("थर्टीन", "13"),
            ("फोर्टीन", "14"),
            ("फिफ्टीन", "15"),
            ("सिक्सटीन", "16"),
            ("सेव्हन्टीन", "17"),
            ("एटीन", "18"),
            ("नाइन्टीन", "19"),
            ("ट्वेंटी", "20"),
            ("थर्टी", "30"),
            ("ट्वेंटी फाइव्ह", "25"),
            ("थर्टी सेव्हन", "37"),
            ("फोर्टी फाइव्ह", "45"),
            ("नाइन्टी नाइन", "99"),
        ],
    )
    def test_english_phonetic_numbers_normalization(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify phonetic English number words transcribed in Devanagari."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category G: English 'And' Numeric Connector (16 tests)
# ==============================================================================


class TestEnglishAndConnector:
    """Audit and verify English 'and' / 'अँड' numeric connector composition."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("100 and 57", "157"),
            ("100 and 5", "105"),
            ("5,500 and 54", "5,554"),
            ("100 अँड 57", "157"),
            ("100 अँड 5", "105"),
            ("5,500 अँड 54", "5,554"),
            ("One hundred and fifty-seven", "157"),
            ("One thousand and fifty", "1050"),
            ("One thousand and five hundred", "1500"),
            ("वन हंड्रेड अँड फाइव्ह", "105"),
            ("वन थाउजंड अँड फिफ्टी", "1050"),
            ("वन हंड्रेड अँड फिफ्टी सेव्हन", "157"),
            ("शंभर अँड पाच", "105"),
            ("राम आणि शाम", "राम आणि शाम"),
            ("राम अँड शाम", "राम अँड शाम"),
            ("वन हंड्रेड अँड ट्वेंटी", "120"),
        ],
    )
    def test_english_and_connector_normalization(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify numeric connector 'and' composition and non-numeric prose preservation."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category H: Native Marathi and Mixed-Script Numbers (26 tests)
# ==============================================================================


class TestNativeMarathiAndMixedScriptNumbers:
    """Audit and verify native Marathi numerals and number composition across boundaries."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("०", "0"),
            ("५", "5"),
            ("२५", "25"),
            ("१००", "100"),
            ("एकवीस", "21"),
            ("बत्तीस", "32"),
            ("पस्तीस", "35"),
            ("सत्ताचाळीस", "47"),
            ("पंचावन्न", "55"),
            ("सहासष्ठ", "66"),
            ("पंचाहत्तर", "75"),
            ("चौऱ्याऐंशी", "84"),
            ("नव्व्याण्णव", "99"),
            ("एकशे", "100"),
            ("दीडशे", "150"),
            ("दोनशे", "200"),
            ("अडीचशे", "250"),
            ("पाचशे", "500"),
            ("नऊशे", "900"),
            ("एक हजार", "1000"),
            ("दहा हजार", "10000"),
            ("एक लाख", "100000"),
            ("दहा लाख", "1000000"),
            ("एक कोटी", "10000000"),
            ("एक अब्ज", "1000000000"),
            ("५ हजार", "5000"),
        ],
    )
    def test_native_numbers_composition(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify native numerals, compound numbers 21-99, and higher order scales."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category I: Dates, Months, and Years (26 tests)
# ==============================================================================


class TestDatesMonthsYears:
    """Audit and verify Marathi dates, months, calendar formats, and variants."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("१५/०८/१९४७", "15/08/1947"),
            ("२६-०१-१९५०", "26-01-1950"),
            ("०१.०१.२०२६", "01.01.2026"),
            ("१५ ऑगस्ट १९४७", "15 ऑगस्ट 1947"),
            ("२५ डिसेंबर २०२५", "25 डिसेंबर 2025"),
            ("२ ऑक्टोबर १८६९", "2 ऑक्टोबर 1869"),
            ("१ जानेवारी २०२६", "1 जानेवारी 2026"),
            ("२९ फेब्रुवारी २०२४", "29 फेब्रुवारी 2024"),
            ("३१ एप्रिल २०२३", "31 एप्रिल 2023"),
            ("१० फेब्रुवारी २०२४", "10 फेब्रुवारी 2024"),
            ("१० फेब्रुआरी २०२४", "10 फेब्रुआरी 2024"),
            ("५ मार्च २०२३", "5 मार्च 2023"),
            ("२० जून २०२२", "20 जून 2022"),
            ("२५ डिसेम्बर २०२५", "25 डिसेम्बर 2025"),
            ("१५ आगस्ट १९४७", "15 आगस्ट 1947"),
            ("२ आक्टोबर १८६९", "2 आक्टोबर 1869"),
            ("१५ ते २० ऑगस्ट", "15 ते 20 ऑगस्ट"),
            ("१ ते ५ मे", "1 ते 5 मे"),
            ("पंधरा एप्रिल तारीख", "15 एप्रिल"),
            ("दोन ऑक्टोबर", "2 ऑक्टोबर"),
            ("सोमवार", "सोमवार"),
            ("रविवार", "रविवार"),
            ("१५ ऑगस्ट", "15 ऑगस्ट"),
            ("२६ जानेवारी", "26 जानेवारी"),
            ("१५ ऑगस्ट २०२४", "15 ऑगस्ट 2024"),
            ("२५ डिसेंबर", "25 डिसेंबर"),
        ],
    )
    def test_dates_months_years_normalization(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify full dates, partial dates, month variants, and calendar ranges."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category J: Time and Duration (22 tests)
# ==============================================================================


class TestTimeAndDuration:
    """Audit and verify Marathi clock times, period indicators, and durations."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("सकाळी ९ वाजता", "सकाळी 9:00"),
            ("दुपारी २ वाजता", "दुपारी 2:00"),
            ("रात्री ८ वाजता", "रात्री 8:00"),
            ("संध्याकाळी ५ वाजून ३० मिनिटे", "संध्याकाळी 5:30"),
            ("दीड वाजता", "1:30"),
            ("अडीच वाजता", "2:30"),
            ("साडेतीन वाजता", "3:30"),
            ("पावणेचार वाजता", "3:45"),
            ("सव्वाचार वाजता", "4:15"),
            ("साडे पाच वाजता", "5:30"),
            ("२ तास ३० मिनिटे", "2 तास 30 मिनिटे"),
            ("४५ सेकंद", "45 सेकंद"),
            ("दीड तास", "1:30 तास"),
            ("अडीच तास", "2:30 तास"),
            ("साडेतीन तास", "3:30 तास"),
            ("दोन तास", "2 तास"),
            ("अर्धा तास", "0:30 तास"),
            ("पाऊण तास", "0:45 तास"),
            ("पाव तास", "0:15 तास"),
            ("५ तास", "5 तास"),
            ("१० मिनिटे", "10 मिनिटे"),
            ("३० सेकंद", "30 सेकंद"),
        ],
    )
    def test_time_and_duration_normalization(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify clock times vs duration distinction and fractional modifier handling."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category K: Currency Normalization (12 tests)
# ==============================================================================


class TestCurrencyNormalization:
    """Audit and verify Marathi currency normalization and Indian numeral grouping."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("₹1000", "₹1,000"),
            ("₹100000", "₹1,00,000"),
            ("₹10000000", "₹1,00,00,000"),
            ("हजार रुपये", "₹1,000"),
            ("एक लाख रुपये", "₹1,00,000"),
            ("दहा लाख रुपये", "₹10,00,000"),
            ("एक कोटी रुपये", "₹1,00,00,000"),
            ("५०० रुपये", "₹500"),
            ("500 रुपये", "₹500"),
            ("दोन हजार रुपये", "₹2,000"),
            ("साडेतीन हजार रुपये", "₹3,500"),
            ("अडीच लाख रुपये", "₹2,50,000"),
        ],
    )
    def test_currency_formatting(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify currency amount parsing and comma separation."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category L: Phone Numbers, OTPs, PINs, and Identifiers (12 tests)
# ==============================================================================


class TestPhoneOtpPinProtection:
    """Audit and verify phone numbers, OTPs, PINs, and ID preservation."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("माझा मोबाईल नंबर ९८७६५४३२१० आहे", "माझा मोबाईल नंबर 9876543210 आहे"),
            ("माझा फोन नंबर 9876543210 आहे", "माझा फोन नंबर 9876543210 आहे"),
            ("दूरध्वनी ९८७६५४३२१०", "दूरध्वनी 9876543210"),
            ("ओटीपी १२३४ आहे", "ओटीपी 1234 आहे"),
            ("OTP 543210 आहे", "OTP 543210 आहे"),
            ("पिन कोड ४११०३८ आहे", "पिन कोड 411038 आहे"),
            ("पिनकोड 411038 आहे", "पिनकोड 411038 आहे"),
            ("खाते क्रमांक १२३४५६७८९०१२", "खाते क्रमांक 123456789012"),
            ("रेफरन्स नंबर 987654321", "रेफरन्स नंबर 987654321"),
            ("कोड ABC1234XYZ", "कोड ABC1234XYZ"),
            ("फोन नंबर: ९, ८, ७, ६, ५, ४, ३, २, १, ०", "फोन नंबर: 9876543210"),
            ("पिन नंबर: १, २, ३, ४", "पिन नंबर: 1234"),
        ],
    )
    def test_identifier_protection(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify digit sequences in identifiers are preserved without punctuation insertion."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category M: Ordinary Marathi Prose Protection and Idempotency (24 tests)
# ==============================================================================


class TestProseProtectionAndIdempotency:
    """Audit and verify Marathi ordinary prose protection, ambiguity handling, and idempotency."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("आमच्या ग्रामपंचायतीची निवडणूक आहे", "आमच्या ग्रामपंचायतीची निवडणूक आहे"),
            ("ग्राम पंचायत निवडणूक", "ग्राम पंचायत निवडणूक"),
            ("ग्रामसेवक गावात आले", "ग्रामसेवक गावात आले"),
            ("किलोमीटर पळणे सोपे नाही", "किलोमीटर पळणे सोपे नाही"),
            ("तो आणि ते आले", "तो आणि ते आले"),
            ("ते पुस्तक माझे आहे", "ते पुस्तक माझे आहे"),
            ("तो म्हणाला की ते बरोबर आहे", "तो म्हणाला की ते बरोबर आहे"),
            ("घरापासून शाळेपर्यंत", "घरापासून शाळेपर्यंत"),
            ("सकाळपासून संध्याकाळपर्यंत", "सकाळपासून संध्याकाळपर्यंत"),
            ("पुण्यापासून मुंबईपर्यंत", "पुण्यापासून मुंबईपर्यंत"),
            ("गाव ते शहर", "गाव ते शहर"),
            ("एका गावात एक राजा होता", "एका गावात 1 राजा होता"),
            ("माझा जन्म १९९८ मध्ये झाला.", "माझा जन्म 1998 मध्ये झाला."),
            (
                "भारताला 1947 साली स्वातंत्र्य मिळाले.",
                "भारताला 1947 साली स्वातंत्र्य मिळाले.",
            ),
            ("हे 2026 मध्ये घडले.", "हे 2026 मध्ये घडले."),
            ("किंमत अडीच हजार", "किंमत 2500"),
            ("त्याच्याकडे पाचशे रुपये आहेत", "त्याच्याकडे ₹500 आहेत"),
            ("तो साडेतीन वाजता येईल", "तो 3:30 येईल"),
            ("चर्चा दीड तास चालली", "चर्चा 1:30 तास चालली"),
            ("५०० ग्रॅम साखर आणा", "500 g साखर आणा"),
        ],
    )
    def test_prose_preservation(
        self, itn: MarathiITN, input_text: str, expected: str
    ) -> None:
        """Verify ordinary prose, homographs, and non-numeric sentences remain intact."""
        assert itn.normalize(input_text) == expected

    @pytest.mark.parametrize(
        "sample",
        [
            "माझा जन्म 1998 मध्ये झाला.",
            "भारताला 1947 साली स्वातंत्र्य मिळाले.",
            "तो 3:30 वाजता येईल",
            "किंमत ₹3,500 आहे",
            "अंतर 5 km आहे",
            "वजन 500 g आहे",
            "तापमान -5 डिग्री आहे",
            "1 पासून 2 पर्यंत",
        ],
    )
    def test_idempotency(self, itn: MarathiITN, sample: str) -> None:
        """Verify that normalizing normalized text is strictly idempotent."""
        once = itn.normalize(sample)
        twice = itn.normalize(once)
        assert once == twice

    def test_public_apis(self) -> None:
        """Verify public API entrypoints normalize_text and IndicITN."""
        assert normalize_text("साडेतीन", language="mr") == "3.5"
        engine = IndicITN(lang="mr")
        assert engine.normalize("साडेतीन") == "3.5"
