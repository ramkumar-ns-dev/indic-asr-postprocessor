"""Comprehensive unit and integration test suite for Odia (or) ITN structured entities (Stage 2).

Categories covered:
1. Dates, months, and years (Day-Month-Year, partial dates, month variants, weekdays, numeric dates).
2. Clock times (hours with minutes, baji hour markers, modifiers, am/pm, clock time vs duration distinction).
3. Durations (hours, minutes, seconds, fractional durations like dedha ghanta -> 1:30 ghanta).
4. Currency and monetary amounts (rupees, paise, fractional scales, numeric digits, ₹ formatting).
5. Percentages (spoken, fractional, decimal, satakada indicator, % formatting).
6. Measurement units (km, kg, m, cm, mm, volume, temperature, preservation of non-measurement unit words).
7. Numeric ranges, negative values, and Odia grammatical suffix preservation.
8. Standalone parser tests (OdiaCurrencyParser, OdiaDateParser, OdiaPercentageParser, OdiaTimeParser).
9. Cross-language non-regression verification.
"""

import pytest
from indic_itn import HindiITN, KannadaITN, OdiaITN, TamilITN, TeluguITN
from indic_itn.base import Entity
from indic_itn.parsers import (
    OdiaCurrencyParser,
    OdiaDateParser,
    OdiaPercentageParser,
    OdiaTimeParser,
)


class TestOdiaDatesMonthsYears:
    """Test Odia date normalization across full, partial, and numeric formats."""

    @pytest.fixture
    def itn(self) -> OdiaITN:
        """Fixture providing OdiaITN normalizer."""
        return OdiaITN()

    def test_full_date_spoken_and_digits(self, itn: OdiaITN) -> None:
        """Verify full date expressions with spoken words and native digits."""
        assert itn.normalize("୨୫ ଡିସେମ୍ବର ୨୦୨୫") == "25 ଡିସେମ୍ବର 2025"
        assert itn.normalize("ପଚିଶ ଡିସେମ୍ବର ଦୁଇ ହଜାର ପଚିଶ") == "25 ଡିସେମ୍ବର 2025"
        assert itn.normalize("୧୫ ଅଗଷ୍ଟ ୧୯୪୭") == "15 ଅଗଷ୍ଟ 1947"
        assert itn.normalize("ପନ୍ଦର ଅଗଷ୍ଟ ଉଣାଇଶ ଶହ ସତଚାଳିଶ") == "15 ଅଗଷ୍ଟ 1947"
        assert itn.normalize("୧ ଜାନୁଆରୀ ୨୦୨୬") == "1 ଜାନୁଆରୀ 2026"

    def test_partial_dates_with_date_words(self, itn: OdiaITN) -> None:
        """Verify partial date expressions with date markers like ତାରିଖ, ଦିନାଙ୍କ."""
        assert itn.normalize("ପନ୍ଦର ଏପ୍ରିଲ ତାରିଖ") == "15 ଏପ୍ରିଲ"
        assert itn.normalize("୧୫ ଏପ୍ରିଲ ତାରିଖ") == "15 ଏପ୍ରିଲ"
        assert itn.normalize("ଏପ୍ରିଲ ପନ୍ଦର") == "ଏପ୍ରିଲ 15"
        assert itn.normalize("ଦୁଇ ଅକ୍ଟୋବର") == "2 ଅକ୍ଟୋବର"

    def test_odia_month_spelling_variants(self, itn: OdiaITN) -> None:
        """Verify Odia month variations (e.g. ଫେବୃଆରୀ, ଫେବୃଆରି, ଡିସେମ୍ଵର)."""
        assert itn.normalize("୧୦ ଫେବୃଆରୀ ୨୦୨୪") == "10 ଫେବୃଆରୀ 2024"
        assert itn.normalize("୧୦ ଫେବୃଆରି ୨୦୨୪") == "10 ଫେବୃଆରି 2024"
        assert itn.normalize("୫ ମାର୍ଚ୍ଚ ୨୦୨୩") == "5 ମାର୍ଚ୍ଚ 2023"
        assert itn.normalize("୨୦ ଜୁନ ୨୦୨୨") == "20 ଜୁନ 2022"
        assert itn.normalize("୨୫ ଡିସେମ୍ଵର ୨୦୨୫") == "25 ଡିସେମ୍ଵର 2025"

    def test_weekdays(self, itn: OdiaITN) -> None:
        """Verify standalone weekdays are recognized as date entities."""
        assert itn.normalize("ସୋମବାର") == "ସୋମବାର"
        assert itn.normalize("ରବିବାର") == "ରବିବାର"
        assert itn.normalize("ଆଜି ସୋମବାର ଅଟେ") == "ଆଜି ସୋମବାର ଅଟେ"

    def test_numeric_date_preservation(self, itn: OdiaITN) -> None:
        """Verify pre-formatted slash or dash dates are preserved."""
        assert itn.normalize("15/08/1947") == "15/08/1947"
        assert itn.normalize("25-12-2025") == "25-12-2025"


class TestOdiaClockTimes:
    """Test Odia clock time normalization with hour connectors, minutes, and modifiers."""

    @pytest.fixture
    def itn(self) -> OdiaITN:
        """Fixture providing OdiaITN normalizer."""
        return OdiaITN()

    def test_spoken_hour_and_minute(self, itn: OdiaITN) -> None:
        """Verify spoken hour and minute combinations."""
        assert itn.normalize("ପାଞ୍ଚ ବାଜି ତିରିଶ ମିନିଟ") == "5:30"
        assert itn.normalize("ପାଞ୍ଚଟା ବାଜି ତିରିଶ ମିନିଟ") == "5:30"
        assert itn.normalize("ପାଞ୍ଚ ବାଜି ପାଞ୍ଚ ମିନିଟ") == "5:05"
        assert itn.normalize("ପାଞ୍ଚଟା ବାଜି ପାଞ୍ଚ ମିନିଟ") == "5:05"
        assert itn.normalize("ଦଶ ବାଜି ପନ୍ଦର ମିନିଟ") == "10:15"
        assert itn.normalize("ଦଶଟା ବାଜି ପନ୍ଦର ମିନିଟ") == "10:15"
        assert itn.normalize("ଦୁଇ ବାଜି ପଞ୍ଚଚାଳିଶ ମିନିଟ") == "2:45"

    def test_hour_only_with_baji(self, itn: OdiaITN) -> None:
        """Verify hour-only clock times with ବାଜି or ବାଜିଛି."""
        assert itn.normalize("ସାତ ବାଜିଛି") == "7:00"
        assert itn.normalize("ସାତଟା ବାଜିଛି") == "7:00"
        assert itn.normalize("ପାଞ୍ଚ ବାଜିଲା") == "5:00"
        assert itn.normalize("ପାଞ୍ଚଟା ବାଜିଲା") == "5:00"

    def test_clock_time_modifiers(self, itn: OdiaITN) -> None:
        """Verify half-hour and quarter-hour clock times."""
        assert itn.normalize("ଦେଢ଼ଟା") == "1:30"
        assert itn.normalize("ଦେଢଟା") == "1:30"
        assert itn.normalize("ଅଢ଼େଇଟା") == "2:30"
        assert itn.normalize("ଅଢେଇଟା") == "2:30"
        assert itn.normalize("ସାଢ଼େ ପାଞ୍ଚଟା") == "5:30"
        assert itn.normalize("ସବା ପାଞ୍ଚଟା") == "5:15"
        assert itn.normalize("ପୌଣେ ଛଅଟା") == "5:45"
        assert itn.normalize("ପୌଣେ ଏକଟା") == "12:45"

    def test_clock_times_with_period(self, itn: OdiaITN) -> None:
        """Verify clock times with am/pm or period markers."""
        assert itn.normalize("10:30 am") == "10:30 am"
        assert itn.normalize("5:00 pm") == "5:00 pm"
        assert itn.normalize("ସକାଳ 5:00") == "ସକାଳ 5:00"
        assert itn.normalize("ସନ୍ଧ୍ୟା 7:00") == "ସନ୍ଧ୍ୟା 7:00"


class TestOdiaDurations:
    """Test Odia durations preserving source units and distinguishing from clock times."""

    @pytest.fixture
    def itn(self) -> OdiaITN:
        """Fixture providing OdiaITN normalizer."""
        return OdiaITN()

    def test_fractional_durations(self, itn: OdiaITN) -> None:
        """Verify fractional duration expressions format to H:MM with preserved unit."""
        assert itn.normalize("ଦେଢ଼ ଘଣ୍ଟା") == "1:30 ଘଣ୍ଟା"
        assert itn.normalize("ଦେଢ ଘଣ୍ଟା") == "1:30 ଘଣ୍ଟା"
        assert itn.normalize("ଦେଢ଼ ଘଣ୍ଟେ") == "1:30 ଘଣ୍ଟେ"
        assert itn.normalize("ଅଢ଼େଇ ଘଣ୍ଟା") == "2:30 ଘଣ୍ଟା"
        assert itn.normalize("ଅଢେଇ ଘଣ୍ଟା") == "2:30 ଘଣ୍ଟା"
        assert itn.normalize("ସାଢ଼େ ପାଞ୍ଚ ଘଣ୍ଟା") == "5:30 ଘଣ୍ଟା"
        assert itn.normalize("ସବା ଘଣ୍ଟା") == "1:15 ଘଣ୍ଟା"

    def test_integer_durations(self, itn: OdiaITN) -> None:
        """Verify integer duration units in hours, minutes, and seconds."""
        assert itn.normalize("ଏକ ଘଣ୍ଟା") == "1 ଘଣ୍ଟା"
        assert itn.normalize("ଗୋଟିଏ ଘଣ୍ଟା") == "1 ଘଣ୍ଟା"
        assert itn.normalize("ଦୁଇ ଘଣ୍ଟା") == "2 ଘଣ୍ଟା"
        assert itn.normalize("ପାଞ୍ଚ ଘଣ୍ଟା") == "5 ଘଣ୍ଟା"
        assert itn.normalize("ପନ୍ଦର ମିନିଟ") == "15 ମିନିଟ"
        assert itn.normalize("ତିରିଶ ସେକେଣ୍ଡ") == "30 ସେକେଣ୍ଡ"

    def test_duration_in_full_sentences(self, itn: OdiaITN) -> None:
        """Verify duration expressions inside sentences preserve context words."""
        assert itn.normalize("ଚର୍ଚ୍ଚା ଦେଢ଼ ଘଣ୍ଟା ଚାଲିଲା") == "ଚର୍ଚ୍ଚା 1:30 ଘଣ୍ଟା ଚାଲିଲା"
        assert itn.normalize("ବୈଠକ ଅଢ଼େଇ ଘଣ୍ଟା ଚାଲିଲା") == "ବୈଠକ 2:30 ଘଣ୍ଟା ଚାଲିଲା"
        assert itn.normalize("ଭାଷଣ ଦୁଇ ଘଣ୍ଟା ଚାଲିଲା") == "ଭାଷଣ 2 ଘଣ୍ଟା ଚାଲିଲା"

    def test_clock_time_vs_duration_separation(self, itn: OdiaITN) -> None:
        """Verify strict separation between clock time, duration, and standalone fractions."""
        # Standalone fraction: Stage 1 behavior preserved
        assert itn.normalize("ଦେଢ଼") == "1.5"
        assert itn.normalize("ଅଢ଼େଇ") == "2.5"
        assert itn.normalize("ସାଢ଼େ ପାଞ୍ଚ") == "5.5"

        # Duration: preserves unit and converts to H:MM unit
        assert itn.normalize("ଦେଢ଼ ଘଣ୍ଟା") == "1:30 ଘଣ୍ଟା"
        assert itn.normalize("ଅଢ଼େଇ ଘଣ୍ଟା") == "2:30 ଘଣ୍ଟା"

        # Clock time: formats to HH:MM notation
        assert itn.normalize("ଦେଢ଼ଟା") == "1:30"
        assert itn.normalize("ଅଢ଼େଇଟା") == "2:30"
        assert itn.normalize("ସାଢ଼େ ପାଞ୍ଚଟା") == "5:30"


class TestOdiaCurrency:
    """Test Odia currency normalization to canonical ₹ symbol notation."""

    @pytest.fixture
    def itn(self) -> OdiaITN:
        """Fixture providing OdiaITN normalizer."""
        return OdiaITN()

    def test_rupees_and_paise(self, itn: OdiaITN) -> None:
        """Verify spoken rupees, paise, and compound monetary amounts."""
        assert itn.normalize("ପାଞ୍ଚ ଶହ ଟଙ୍କା") == "₹500"
        assert itn.normalize("ଦୁଇ ଶହ ଟଙ୍କା") == "₹200"
        assert itn.normalize("ପଚାଶ ଟଙ୍କା କୋଡ଼ିଏ ପଇସା") == "₹50.20"
        assert itn.normalize("ଏକ ଶହ ଟଙ୍କା ପଚାଶ ପଇସା") == "₹100.50"
        assert itn.normalize("ପାଞ୍ଚ ଲକ୍ଷ ଷାଠିଏ ହଜାର ଟଙ୍କା") == "₹560000"

    def test_currency_with_fractional_scales(self, itn: OdiaITN) -> None:
        """Verify currency with fractional scale modifiers."""
        assert itn.normalize("ଦେଢ଼ ଶହ ଟଙ୍କା") == "₹150"
        assert itn.normalize("ସବା ଶହ ଟଙ୍କା") == "₹125"
        assert itn.normalize("ଅଢ଼େଇ ହଜାର ଟଙ୍କା") == "₹2500"
        assert itn.normalize("ସାଢ଼େ ପାଞ୍ଚ ଶହ ଟଙ୍କା") == "₹550"
        assert itn.normalize("ଦେଢ଼ ଲକ୍ଷ ଟଙ୍କା") == "₹150000"

    def test_digits_and_existing_currency(self, itn: OdiaITN) -> None:
        """Verify currency with native digits and already-normalized inputs."""
        assert itn.normalize("୫୦୦ ଟଙ୍କା") == "₹500"
        assert itn.normalize("500 rupees") == "₹500"
        assert itn.normalize("₹1000") == "₹1000"
        assert itn.normalize("₹୧୦୦୦") == "₹1000"
        assert itn.normalize("₹50.20") == "₹50.20"

    def test_currency_in_sentence(self, itn: OdiaITN) -> None:
        """Verify currency expressions inside sentences."""
        assert itn.normalize("ମୁଁ ଦୁଇ ଶହ ଟଙ୍କା ଦେଲି") == "ମୁଁ ₹200 ଦେଲି"
        assert itn.normalize("ଦେଢ଼ ଶହ ଟଙ୍କା ଖର୍ଚ୍ଚ ହେଲା") == "₹150 ଖର୍ଚ୍ଚ ହେଲା"


class TestOdiaPercentages:
    """Test Odia percentage normalization to % symbol notation."""

    @pytest.fixture
    def itn(self) -> OdiaITN:
        """Fixture providing OdiaITN normalizer."""
        return OdiaITN()

    def test_spoken_percentages(self, itn: OdiaITN) -> None:
        """Verify integer spoken percentages with ପ୍ରତିଶତ."""
        assert itn.normalize("ପଚିଶ ପ୍ରତିଶତ") == "25%"
        assert itn.normalize("ଶହେ ପ୍ରତିଶତ") == "100%"
        assert itn.normalize("ଶହ ପ୍ରତିଶତ") == "100%"
        assert itn.normalize("ପଚାଶ ପ୍ରତିଶତ") == "50%"
        assert itn.normalize("ଦଶ ପ୍ରତିଶତ") == "10%"

    def test_satakada_percentage_indicator(self, itn: OdiaITN) -> None:
        """Verify spoken percentages with Odia ଶତକଡ଼ା."""
        assert itn.normalize("ପଚିଶ ଶତକଡ଼ା") == "25%"
        assert itn.normalize("ଦଶ ଶତକଡ଼ା") == "10%"
        assert itn.normalize("ଶହେ ଶତକଡ଼ା") == "100%"

    def test_fractional_and_decimal_percentages(self, itn: OdiaITN) -> None:
        """Verify fractional and decimal percentages."""
        assert itn.normalize("ଦେଢ଼ ପ୍ରତିଶତ") == "1.5%"
        assert itn.normalize("ଅଢ଼େଇ ପ୍ରତିଶତ") == "2.5%"
        assert itn.normalize("ସାଢ଼େ ପାଞ୍ଚ ପ୍ରତିଶତ") == "5.5%"
        assert itn.normalize("ନଅ ଦଶମିକ ପାଞ୍ଚ ପ୍ରତିଶତ") == "9.5%"
        assert itn.normalize("ତିନି ଦଶମିକ ଏକ ଚାରି ପ୍ରତିଶତ") == "3.14%"

    def test_existing_percentages(self, itn: OdiaITN) -> None:
        """Verify already-formatted percentage preservation."""
        assert itn.normalize("25%") == "25%"
        assert itn.normalize("100%") == "100%"
        assert itn.normalize("1.5%") == "1.5%"
        assert itn.normalize("50 percent") == "50%"
        assert itn.normalize("ମୁଁ ୨.୫% ସୁଧ ଦେଲି") == "ମୁଁ 2.5% ସୁଧ ଦେଲି"


class TestOdiaMeasurementUnits:
    """Test Odia measurement units normalization and canonical abbreviation."""

    @pytest.fixture
    def itn(self) -> OdiaITN:
        """Fixture providing OdiaITN normalizer."""
        return OdiaITN()

    def test_distance_units(self, itn: OdiaITN) -> None:
        """Verify distance units normalize to km, m, cm, mm."""
        assert itn.normalize("ପାଞ୍ଚ କିଲୋମିଟର") == "5 km"
        assert itn.normalize("୧ କିଲୋମିଟର") == "1 km"
        assert itn.normalize("ଦୁଇ କିଲୋମିଟର") == "2 km"
        assert itn.normalize("ଦେଢ଼ କିଲୋମିଟର") == "1.5 km"
        assert itn.normalize("5 km") == "5 km"
        assert itn.normalize("ଦଶ ମିଟର") == "10 m"
        assert itn.normalize("କୋଡ଼ିଏ ସେଣ୍ଟିମିଟର") == "20 cm"
        assert itn.normalize("୧୦ ମିଲିମିଟର") == "10 mm"

    def test_mass_and_volume_units(self, itn: OdiaITN) -> None:
        """Verify mass and volume units."""
        assert itn.normalize("ପାଞ୍ଚ କିଲୋଗ୍ରାମ") == "5 kg"
        assert itn.normalize("୧୦ କେଜି") == "10 kg"
        assert itn.normalize("ଦଶ ଲିଟର") == "10 ଲିଟର"

    def test_temperature_units(self, itn: OdiaITN) -> None:
        """Verify temperature units and negative values."""
        assert itn.normalize("ମାଇନସ ୫ ଡିଗ୍ରୀ") == "ମାଇନସ 5 ଡିଗ୍ରୀ"
        assert itn.normalize("ମାଇନସ ପାଞ୍ଚ ଡିଗ୍ରୀ") == "ମାଇନସ 5 ଡିଗ୍ରୀ"
        assert itn.normalize("ମାଇନସ ୧୦ ଡିଗ୍ରୀ") == "ମାଇନସ 10 ଡିଗ୍ରୀ"

    def test_non_measurement_contexts(self, itn: OdiaITN) -> None:
        """Verify unit words without numbers are preserved as ordinary words."""
        assert itn.normalize("କିଲୋମିଟର ଦୌଡ଼ିବା") == "କିଲୋମିଟର ଦୌଡ଼ିବା"


class TestOdiaRangesAndNegatives:
    """Test numeric ranges, negative numbers, and grammatical suffix handling."""

    @pytest.fixture
    def itn(self) -> OdiaITN:
        """Fixture providing OdiaITN normalizer."""
        return OdiaITN()

    def test_numeric_ranges(self, itn: OdiaITN) -> None:
        """Verify numeric ranges with 'ରୁ' / '-ରୁ'."""
        assert itn.normalize("ପାଞ୍ଚ ରୁ ଦଶ") == "5 ରୁ 10"
        assert itn.normalize("ପାଞ୍ଚରୁ ଦଶ") == "5 ରୁ 10"
        assert itn.normalize("୫ ରୁ ୧୦") == "5 ରୁ 10"
        assert itn.normalize("୫ରୁ ୧୦") == "5 ରୁ 10"
        assert itn.normalize("ପୃଷ୍ଠା ପାଞ୍ଚ ରୁ ଦଶ ପଢ଼ନ୍ତୁ") == "ପୃଷ୍ଠା 5 ରୁ 10 ପଢ଼ନ୍ତୁ"

    def test_negative_numbers(self, itn: OdiaITN) -> None:
        """Verify negative values with ମାଇନସ."""
        assert itn.normalize("ମାଇନସ ପାଞ୍ଚ") == "ମାଇନସ 5"
        assert itn.normalize("ମାଇନସ ୧୦") == "ମାଇନସ 10"

    def test_ordinary_words_with_suffixes_preserved(self, itn: OdiaITN) -> None:
        """Verify ordinary non-number words are never corrupted by suffix rules."""
        assert itn.normalize("ଘର ବାଟ କଟକ") == "ଘର ବାଟ କଟକ"
        assert itn.normalize("ପାଞ୍ଚଟା ବହି") == "ପାଞ୍ଚଟା ବହି"
        assert itn.normalize("୫ଟା ବହି") == "୫ଟା ବହି"


class TestOdiaStandaloneParsers:
    """Verify standalone Odia parsers directly with Entity inputs."""

    def test_odia_currency_parser(self) -> None:
        """Test OdiaCurrencyParser directly."""
        parser = OdiaCurrencyParser()
        assert parser.entity_type == "currency"
        e1 = Entity("ପାଞ୍ଚ ଶହ ଟଙ୍କା", "currency", 0, 13)
        assert parser.parse(e1) == "₹500"
        e2 = Entity("ପଚାଶ ଟଙ୍କା କୋଡ଼ିଏ ପଇସା", "currency", 0, 22)
        assert parser.parse(e2) == "₹50.20"

    def test_odia_date_parser(self) -> None:
        """Test OdiaDateParser directly."""
        parser = OdiaDateParser()
        assert parser.entity_type == "date"
        e1 = Entity("୨୫ ଡିସେମ୍ବର ୨୦୨୫", "date", 0, 16)
        assert parser.parse(e1) == "25 ଡିସେମ୍ବର 2025"
        e2 = Entity("ପନ୍ଦର ଏପ୍ରିଲ ତାରିଖ", "date", 0, 17)
        assert parser.parse(e2) == "15 ଏପ୍ରିଲ"

    def test_odia_percentage_parser(self) -> None:
        """Test OdiaPercentageParser directly."""
        parser = OdiaPercentageParser()
        assert parser.entity_type == "percentage"
        e1 = Entity("ପଚିଶ ପ୍ରତିଶତ", "percentage", 0, 12)
        assert parser.parse(e1) == "25%"
        e2 = Entity("ଦଶ ଶତକଡ଼ା", "percentage", 0, 9)
        assert parser.parse(e2) == "10%"

    def test_odia_time_parser(self) -> None:
        """Test OdiaTimeParser directly."""
        parser = OdiaTimeParser()
        assert parser.entity_type == "time"
        e1 = Entity("ପାଞ୍ଚ ବାଜି ତିରିଶ ମିନିଟ", "time", 0, 22)
        assert parser.parse(e1) == "5:30"
        e2 = Entity("ସାତ ବାଜିଛି", "time", 0, 9)
        assert parser.parse(e2) == "7:00"


class TestOdiaPipelineFullSentencesAndMultiEntity:
    """Verify mixed and complex real-time full sentence inputs in Odia."""

    @pytest.fixture
    def itn(self) -> OdiaITN:
        """Fixture providing OdiaITN normalizer."""
        return OdiaITN()

    def test_multiple_structured_entities_in_sentence(self, itn: OdiaITN) -> None:
        """Test sentence containing date, time, currency, and percentage."""
        text = (
            "ମୋର ଜନ୍ମ ୨୫ ଡିସେମ୍ବର ୨୦୨୫ ରେ ହୋଇଥିଲା ଏବଂ "
            "ମୁଁ ପାଞ୍ଚ ଶହ ଟଙ୍କା ଦେଇ ପଚିଶ ପ୍ରତିଶତ ରିହାତି ପାଇଲି"
        )
        expected = "ମୋର ଜନ୍ମ 25 ଡିସେମ୍ବର 2025 ରେ ହୋଇଥିଲା ଏବଂ ମୁଁ ₹500 ଦେଇ 25% ରିହାତି ପାଇଲି"
        assert itn.normalize(text) == expected

    def test_cross_language_zero_regression(self) -> None:
        """Verify English, Hindi, Tamil, Telugu, and Kannada pass without deviation."""
        hi_itn = HindiITN()
        assert hi_itn.normalize("पाँच लाख साठ हजार रुपये") == "₹560000"
        assert hi_itn.normalize("डेढ़ घंटे") == "1:30 घंटे"
        assert hi_itn.normalize("पच्चीस प्रतिशत") == "25%"

        te_itn = TeluguITN()
        assert te_itn.normalize("రెండు వందల రూపాయలు") == "₹200"
        assert te_itn.normalize("ఇరవై ఐదు శాతం") == "25%"

        kn_itn = KannadaITN()
        assert kn_itn.normalize("1 kilometer") == "1 km"
        assert kn_itn.normalize("5 ಕಿಲೋಗ್ರಾಮ್") == "5 kg"

        ta_itn = TamilITN()
        assert ta_itn.normalize("10:30 am") == "10:30 am"
