# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.4.1] - 2026-11-17

### Added
- **Odia (`or`) Comprehensive ITN Hardening & Production Readiness**:
  - Added generalized normalization and classifier attachment handling for English cross-script numerals (`ନାଇନଟି` -> `9ଟି`, `ଇଲେଭେନଟି` -> `11ଟି`, `ଟ୍ୱେଲଭଟି` -> `12ଟି`, `ଫୋରଟି` -> `4ଟି`).
  - Added strict preservation for Odia demonstrative pronouns (`ଏଇଟା`, `ଏଇଟି`) against spurious numeric conversion.
  - Handled inflected time expressions with conditional verbal participle endings (`ସେ ତିନିଟା ବାଜିଲେ ବାହାରିବେ` -> `ସେ 3:00 ବାହାରିବେ`).
  - Expanded support for large spoken currency figures (`ପଞ୍ଚସ୍ତରୀ ହଜାର ଟଙ୍କା` -> `₹75,000`).
  - Enhanced native Odia and cross-script English numbers and keywords mappings under `resources/or/` and `resources/cross_script_english/or/`.
  - Added comprehensive Stage 4 regression suite `tests/test_odia_stage4.py` (223 tests) and `tests/test_odia_generalized_normalization.py`.

## [0.4.0] - 2026-11-06

### Added
- **Punjabi (`pa`) Language Support (Gurmukhi Script)**:
  - Full first-class Inverse Text Normalization support for Punjabi with `PunjabiITN`, `PunjabiTokenizer`, `PunjabiEntityDetector`, and `load_punjabi_resource`.
  - Comprehensive Gurmukhi resource mappings under `resources/pa/`: numbers (`numbers.json`), ordinals (`ordinals.json`), temporal (`temporal.json`), and keywords (`keywords.json`).
  - Cross-script English resource dictionaries under `resources/cross_script_english/pa/` for currency, dates, numbers, operators, ordinals, percentage, time, and units.
  - Native Gurmukhi digit conversion and preservation support.
  - Dedicated test suites covering basic and structured entities (`test_punjabi_itn.py`, `test_punjabi_parsers.py`, `test_punjabi_stage3.py`).

### Fixed
- **Odia (`or`) Bug Fixes & Refinements**:
  - Enhanced Odia normalizer with improved cross-script number and time mappings.
  - Corrected century and scale mappings in English cross-script Odia resources.
  - Added regression test suite `test_odia_stage2.py` (396 tests).

## [0.3.5] - 2026-11-04

### Added
- **Marathi (`mr`) Comprehensive ITN Audit & Targeted Production Hardening**:
  - Full support for compound fraction expressions without space (`साडेतीन` -> `3.5`, `साडेचार` -> `4.5`, `सव्वादोन` -> `2.25`, `पावणेचार` -> `3.75`) and their interaction with scales (`साडेतीन हजार` -> `3500`, `साडेतीन हजार रुपये` -> `₹3,500`), clock times (`साडेतीन वाजता` -> `3:30`), and durations (`साडेतीन तास` -> `3:30 तास`).
  - Standardized canonical unit abbreviations for grams (`500 grams` / `५०० ग्रॅम` / `५०० ग्राम` -> `500 g`), liters (`1 liter` -> `1 L`), and mixed-script ASR artifacts (`1 kिlometer` -> `1 km`, `2 kिlogram` -> `2 kg`), with negative lookahead protecting Marathi `ग्राम` in words like `ग्रामपंचायत`, `ग्रामसेवक`, and `ग्रामसभा`.
  - Added spoken four-digit year normalization (1900–2099) for hybrid millennium ASR forms (`1000 नऊशे सत्तेचाळीस` -> `1947`), spoken English century pairs in Devanagari (`नाइन्टीन नाइंटी एट` -> `1998`, `ट्वेंटी ट्वेंटी सिक्स` -> `2026`), and bound grammatical suffixes on years and numbers (`१९४७मध्ये` -> `1947 मध्ये`, `१९४७साली` -> `1947 साली`, `२०२६मध्ये` -> `2026 मध्ये`).
  - Added support for unspaced range connector `ते` (`५ते१०` -> `5 ते 10`, `1ते2` -> `1 ते 2`) and inflected number stems with ablative `-पासून` and terminative `-पर्यंत` (`एकापासून दोनपर्यंत` -> `1 पासून 2 पर्यंत`, `दोनपासून पाचपर्यंत` -> `2 पासून 5 पर्यंत`).
  - Added phonetic negative loanwords (`नेगेटिव्ह`, `नेगेटिव`, `निगेटिव्ह`, `निगेटिव`) and cleaned temperature suffix artifacts (`अंशe`).
  - Handled English "and" / `अँड` numeric connector composition (`100 and 57` -> `157`, `5,500 and 54` -> `5,554`, `वन हंड्रेड अँड फाइव्ह` -> `105`).
  - Added dedicated comprehensive test suite: `tests/test_marathi_comprehensive_itn_hardening.py` (297 tests).
- **Odia (`or`) Comprehensive ITN Audit & Targeted Production Hardening**:
  - Standardized canonical unit abbreviations for grams (`୫୦୦ ଗ୍ରାମ` -> `500 g`) and liters (`୧ ଲିଟର` -> `1 L`), with safeguards protecting `ଗ୍ରାମ ପଞ୍ଚାୟତ`.
  - Added spoken year recognition for hybrid millennium sequences (`1000 ନଅ ଶହ ସତଚାଳିଶ` -> `1947`), English century pairs (`ନାଇନଟିନ ନାଇଣ୍ଟି ଏଇଟ` -> `1998`), and bound grammatical suffixes (`୧୯୪୭ରେ` -> `1947ରେ`).
  - Fixed range postposition `-ରୁ` detachment with strict two-sided numeric endpoint validation to protect ordinary Odia prose (`କଟକରୁ ଭୁବନେଶ୍ୱର`, `ଘରୁ ବାହାରିଲେ`).
  - Added negative loanword indicators (`ନେଗେଟିଭ`, `ନେଗେଟିଭ୍`).
  - Handled English connector "and" / `ଏଣ୍ଡ` composition (`100 and 57` -> `157`, `୫,୫୦୦ and ୫୪` -> `5,554`).
  - Added dedicated comprehensive test suite: `tests/test_odia_comprehensive_itn_hardening.py`.

## [0.3.4] - 2026-10-31

### Added
- **Tamil (`ta`) ITN Hardening**:
  - Comprehensive coverage for spoken Tamil cardinal and ordinal numbers, including pure Tamil script, phonetic English words, and mixed-script forms.
  - Spoken year, date, percentage, and time normalizations with robust handling for negative numbers and ambiguous boundary conditions.
  - Added dedicated test suites: `test_tamil_comprehensive_number_normalization.py`, `test_tamil_dates_years_time_regressions.py`, `test_tamil_english_phonetic_numbers.py`, `test_tamil_mixed_script_numbers.py`, and `test_tamil_negative_and_ambiguity_cases.py`.
- **Kannada (`kn`) Targeted ITN Normalization & Hardening**:
  - Added support for orthographic fraction base variants ending in `ವರೇ` (e.g., `ಒಂದೂವರೇ`, `ಎರಡೂವರೇ`).
  - Added grammatical case suffix parsing (`ರಲ್ಲಿ`, `ದಲ್ಲಿ`, `ನೇ`, `ರ`, `ಕ್ಕೆ`, `ಗೆ`) for numeric and year tokens.
  - Handled spoken four-digit century year forms (e.g., `1000 ಒಂಬೈನೂರ...` -> `19XX`, `ಹತ್ತೊಂಬೈನೂರು` -> `1900`).
  - Standardized canonical unit abbreviations (`km`, `kg`, `g`, `L`, `m`, `cm`).
  - Added regression test suite `test_kannada_targeted_itn_regressions.py`.

### Fixed
- **Hindi (`hi`) Indefinite Article Normalization**:
  - Preserved Hindi indefinite article 'एक' before count/non-count nouns (e.g., "एक समस्या", "एक किताब") to prevent spurious numeric conversion to '1'.
  - Added regression test suite `test_hindi_indefinite_article_regression.py`.

## [0.3.3] - 2026-10-27

### Added
- **Currency Formatting Post-Processing Layer**:
  - Non-invasive, default-on currency formatting layer adding thousands-separators to normalized currency expressions across all supported languages (e.g., `₹1,000`, `₹5,60,000`, `$1,000,000`).
  - Supports both Indian numbering format (`grouping="indian"`, default) and International standard grouping (`grouping="international"`).
  - Configurable via `PipelineConfig(format_currency=True/False, currency_grouping="indian"/"international")` with factory preset `PipelineConfig.for_voice_conversation()`.
  - Exported standalone utilities `format_currency_amounts` and `CurrencyFormatter` at the package root (`from indic_itn import format_currency_amounts, CurrencyFormatter`).
  - Idempotent execution preventing double-formatting on pre-formatted or mixed text.

### Fixed
- **Telugu Year Normalization**:
  - Fixed spoken four-digit year expressions in Telugu ITN to normalize accurately without spurious space separation or scale duplication.

## [0.3.2] - 2026-10-26

### Added
- **Marathi (`mr`) Language Support**:
  - Full Inverse Text Normalization support with `MarathiITN`, `MarathiTokenizer`, `MarathiEntityDetector`, and `load_marathi_resource`.
  - Comprehensive Marathi resource dictionaries (`numbers.json`, `ordinals.json`, `temporal.json`, `keywords.json`, and cross-script English mappings).
  - Dedicated Marathi test suites covering basic entities, structured formats, and real-world conversational transcripts.
- **Odia (`or`) Language Support**:
  - Full Inverse Text Normalization support with `OdiaITN`, `OdiaTokenizer`, `OdiaEntityDetector`, and `load_odia_resource`.
  - Complete Odia resource dictionaries and cross-script mappings (`numbers.json`, `ordinals.json`, `temporal.json`, `keywords.json`).
  - Dedicated Odia test suites covering numbers, currency, dates, times, decimals, and structured entities.
- **Cross-Language Negative Number & Subtraction Support**:
  - Added support for negative numbers and signed values across all languages (`-5`, `-10°C`, `माइनस ५`, `ऋण`, etc.).
  - Preserved binary subtraction expressions and mathematical range invariants.
  - Added cross-language regression test suite `test_negative_numbers_cross_language.py`.
- **Hindi Reduplicated Number Expressions**:
  - Added normalization support for repeated/reduplicated number expressions (e.g., `एक एक` -> `1 1`, `दो दो` -> `2 2`) in Hindi ITN.
- **Kannada English Numeral Preservation**:
  - Added regression tests and verification ensuring ASCII/English numerals are strictly preserved in Kannada transcripts.

### Fixed
- **English Time Formatting & Compact Timestamps**:
  - Compact 3-digit and 4-digit token parsing with strict boundary validation (`0800` -> `8:00 am`, `1430` -> `2:30 pm`).
  - Preserved existing colon-formatted timestamps (`12:45 PM`) without unwanted lowercasing or corruption.
- **Telugu Language-Specific ITN Enhancements**:
  - Improved number and ordinal normalization patterns and resources, with dedicated regression suite.

## [0.3.1] - 2026-10-20

### Added
- **Kannada (`kn`) ITN Normalizer & Audit Improvements**:
  - Full dedicated `KannadaNormalizer` supporting Kannada conversational patterns, ordinals, time, duration, and fractions.
  - Preprocessing hooks and float handling for time entities.
  - Comprehensive Kannada keywords and numbers resource mappings.
  - Regression test suite `test_kannada_audit_regression.py`.

### Fixed
- **Telugu (`te`) ITN Normalization Fixes**:
  - Improved number and ordinal normalization patterns and resources.
  - Cross-language number & ordinal regression test coverage and dedicated Telugu ITN test suite.

## [0.3.0] - 2026-10-16

### Added
- **English (`en`) Language Support**: First-class support for English inverse text normalization with `EnglishITN`, `EnglishTokenizer`, `EnglishEntityDetector`, and `load_english_resource`.
- **English Resource Dictionaries**: Added `resources/en/` JSON mappings for `numbers.json` (cardinals, tens, hundreds, thousands, millions, billions), `ordinals.json`, `temporal.json` (months, weekdays, relative time, am/pm), and `keywords.json`.
- **Language Detection for English/Latin**: Updated `detect_language` and `auto_normalize_text` to reliably detect Latin text as English (`en`).
- **English Entity Normalization**:
  - Currency formatting for dollars (`$`) and rupees (`₹` / `Rs.`).
  - Dates with ordinal day support (e.g., `July 15th, 2024` -> `15 July 2024` / `July 15, 2024`).
  - Spoken fractions and compound words (e.g., `one and a half`, `three quarters`, `twenty-five`).
- **Comprehensive English Test Suite**: Added 350+ test cases covering English numbers, phone numbers, currencies, dates, times, fractions, and multi-entity sentences.

### Fixed
- **Supported Languages Listing**: Filtered internal helper directories (e.g., `cross_script_english`) from `get_supported_languages()` to only return valid ISO language codes (`['en', 'hi', 'kn', 'ta', 'te']`).

## [0.2.10] - 2026-08-24

### Added
- **Duration Normalization Support**: Added `DurationEntity` for handling spoken durations across Indic languages.
- **Hindi Fractional Numbers & Duration Suites**: Expanded Hindi fraction normalization (डेढ़, ढाई, साढ़े, पौने, सवा) and regression test suite `test_hindi_fractional_and_duration.py`.

## [0.2.9] - 2026-08-19

### Changed
- **Time Suffix Normalization & Regression Adjustments**: Updated time normalization to preserve natural language suffix markers (e.g. `बजे`) for contextual consistency across spoken transcripts.

## [0.2.8] - 2026-08-17

### Added
- **Automatic Language Detection**: Added `detect_language`, `auto_normalize_text`, and `LanguageDetectionResult` in `src/indic_itn/core/language_detector.py` for script-based detection across Indic languages.
- **Root Cause Regressions & Scale Rule Safety**: Fixed time parsing and scale rule safety (guarding against spurious multipliers on digits/times) with comprehensive regression tests.

## [0.2.7] - 2026-08-14

### Added
- **Cross-Script & Canonical Form Transformation Engine**: Added `src/indic_itn/core/canonical.py` and `cross_script.py` for handling cross-script numbers and English words transcribed into Indic scripts.
- **ASR Real-World Regression Test Suite**: Comprehensive real-world ASR regression tests and fixtures across Hindi, Tamil, Telugu, and Kannada.

## [0.2.6] - 2026-08-14

### Added
- **ASCII Numeric Digit Preservation**: Robust preservation for existing numeric/phone/account digits while normalizing spoken words in multilingual contexts.
- **Comprehensive Preservation Test Suite**: Added 30+ regression tests in `test_numeric_preservation.py`.

## [0.2.5] - 2026-08-14

### Changed
- **Pipeline and Multi-Lingual Architecture Enhancements**: Unified engine refactor, extended post-processing normalization, improved date, currency, phone, decimal, time entity detector handling and language registry support.

## [0.2.4] - 2026-08-13

### Fixed
- **Multi-Lingual Parity Across All 4 Languages**: Extended all real-time ASR fixes (spoken phone sequences, ordinals up to 100th, date words, currency symbols & possessives, hundred combinations) equally across **Hindi (`HindiITN`)**, **Telugu (`TeluguITN`)**, **Kannada (`KannadaITN`)**, and **Tamil (`TamilITN`)**.
- **Phone Parser Coefficient Handling**: Single-digit coefficient check added for multiplier phrases in phone numbers, ensuring digits like `71` in `90 71 800` are preserved as digits rather than multiplied.
- **Possessive Currency Terms**: Added possessive and inflected rupee words across Hindi (रुपयों), Telugu (రూపాయల), Kannada (ರೂಪಾಯಿಗಳ), and Tamil (ரூபாய்க்கு).
- **Comprehensive Ordinal Suffices**: Added Hindi `वें` suffix and expanded ordinals up to 100th across Hindi, Telugu, and Kannada.

## [0.2.3] - 2026-08-13

### Fixed
- **Real-Time Spoken Phone Sequences**: Included hundreds (`hundreds`) category into `PhoneParser` and `OtpParser` word mapping, resolving sequence parsing for mixed spoken/written numbers (e.g. `தொண்ணூத்தி 71 எட்நூத்தி 50 முன்னூத்தி பன்னெண்டு` -> `90718005030012`).
- **Comprehensive Hundreds & Inflected Tens Vocabulary**: Expanded Tamil (`ta`), Telugu (`te`), Kannada (`kn`), and Hindi (`hi`) resources with full 100-900 hundreds (e.g. ஐநூறு, ஐநூற்று, எட்நூத்தி, முன்னூத்தி) and inflected tens (தொண்ணூத்தி, இருபத்தி, ஐம்பத்தி, etc.).
- **Indic Ordinals Support (1st to 100th)**: Expanded ordinal dictionaries and updated `_is_num` & `NumberParser` regex to strip Indic ordinal suffixes (`ஆம்`, `ஆவது`, `வது`, `వ`, `నే`, `वां`, `वा`, etc.), fixing class ordinals (e.g. `பன்னிரண்டாம் வகுப்பு` -> `12`).
- **Spoken Dates with Context Indicators**: Enhanced `IndicEntityDetector` and `DateParser` to handle date context words (`தேதி`, `तारीख`, `తేదీ`, `ದಿನಾಂಕ`, `date`) and ordinal day representations (e.g. `ஏப்ரல் பதினைந்தாம் தேதி` -> `ஏப்ரல் 15`).
- **Currency Symbols & Spoken Words**: Preserved existing `₹` symbol tokens during parsing and enabled full conversion of spoken hundred/thousand currency terms (e.g. `₹1000` -> `₹1000`, `ஐநூறு ரூபாய்` -> `₹500`).

## [0.2.2] - 2026-08-13

### Added
- **Full Tamil ITN Pipeline (`TamilITN`)**: Added resource files, detector, tokenizer, and all 8 entity parsers for Tamil.
- **English Code-Mixing Support**: Added robust parsing for English words and numbers across Hindi, Tamil, Telugu, and Kannada.
- **Native Script Digits**: Full support for converting native script digits (`०-९`, `౦-౯`, `೦-೯`, `௦-௯`) into standard ASCII numbers.
- **Prefix Currency & Ordinals**: Support for prefix currency ("rs 500", "rupees 500") and ordinal date suffixes ("25th December").
- **Dedicated Hindi Test Suite**: Added `test_hindi_itn.py` and `test_hindi_parsers.py`.

## [0.2.0] - 2026-07-21

### Added
- **Multi-Lingual ITN Support**:
  - Full Inverse Text Normalization support for **Hindi (`HindiITN`)**, **Telugu (`TeluguITN`)**, and **Kannada (`KannadaITN`)**.
  - Support for all 8 entity types across languages: **currency, date, decimal, number, OTP, percentage, phone, and time**.
- **100% Data-Driven Multi-Lingual Architecture**:
  - Unified `IndicITN(lang="...")` pipeline factory supporting any Indic language via data resources.
  - Resource keyword specifications (`keywords.json`) under `src/indic_itn/resources/<lang>/`.
  - Zero Python code changes required to add new Indic languages (proven with Tamil `ta` resource addition).
- **Comprehensive Verification**:
  - 71 unit and integration tests passing with 100% code coverage across all package files.

## [0.1.0] - 2026-07-02

### Added
- Initial project structure setup.
- Package tooling and configurations (`pyproject.toml`, Ruff, Black, MyPy, Pytest, pre-commit).
- GitHub Actions CI workflow.
- Skeleton class `HindiITN` with type hints and Google-style docstrings.
