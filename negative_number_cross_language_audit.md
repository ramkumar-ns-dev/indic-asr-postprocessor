# Cross-Language Negative Number and Signed Measurement Normalization Audit Report

## 1. Executive Summary and Recommendation

This audit and implementation addresses negative-number and signed-measurement normalization across all 7 supported languages in `indic-asr-postprocessor`: **English (`en`)**, **Hindi (`hi`)**, **Marathi (`mr`)**, **Kannada (`kn`)**, **Odia (`or`)**, **Telugu (`te`)**, and **Tamil (`ta`)**.

Prior to this fix, spoken negative expressions such as `minus five degrees`, `minus 5 degrees`, or native equivalents like `मायनस ५ डिग्री` or `ಮೈನಸ್ 5 ಡಿಗ್ರಿe` either left the negative marker as unconsumed spoken prose (`minus 5 degrees`, `negative 5 degrees`), concatenated the marker incorrectly (`minus5`), or lost the sign entirely. Additionally, Unicode minus `−` was not canonicalized to ASCII `-`.

A shared, backward-compatible, production-quality fix was engineered directly into the shared ITN architecture (`IndicEntityDetector`, `BaseLanguage`, `IndicITNEngine`, and core entity handlers/parsers). Unary negative signs are strictly distinguished from binary subtraction operators (`10 minus 5` is preserved as `10 minus 5`), hyphenated phone numbers (`98765-43210`), alphanumeric identifiers (`COVID-19`), and dates (`12-08-2026`).

### Verification Summary
- **Baseline Test Suite**: 986 passed.
- **Final Test Suite**: **1,135 passed** (100% pass rate with zero regressions).
- **Dedicated Cross-Language Regression Suite**: `tests/test_negative_numbers_cross_language.py` (149 tests covering all 7 languages and all entity categories).
- **Code Quality Gates**:
  - `ruff check src/ tests/`: Passed (0 errors).
  - `ruff format --check src/ tests/`: Passed (114 files already formatted).
  - `mypy src/`: Passed (`Success: no issues found in 63 source files`).
  - `git diff --check`: Passed (clean, no trailing whitespace or conflicts).

**Recommendation Status**: `READY FOR REVIEW` — Implementation and comprehensive automated verification are complete. Human review by language maintainers is recommended before release.

---

## 2. Root Cause Analysis

Tracing the execution path of failing examples such as `minus five degrees` and `temperature is -5 degrees` uncovered five root causes:

### Root Cause 1: Omission of Negative Markers in Entity Detectors
- **Primary Locations**:
  - [src/indic_itn/core/entity_detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py) (`IndicEntityDetector.detect` and `_detect_existing_numeric_spans`)
  - [src/indic_itn/detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/detector.py) (`IndicEntityDetector.detect_entities`)
- **Mechanism**: The entity detection pipeline began identifying number, decimal, percentage, and currency spans only at positive digit tokens or positive spoken number words. Negative markers such as `minus`, `negative`, `माइनस`, `ऋण`, `ಮೈನಸ್`, `ମାଇନସ`, `మైనస్`, `மைனஸ்`, or signs `-`/`−` were completely skipped by the detector, remaining as unparsed prose in the surrounding text (e.g. `minus` + parsed `5 degrees` = `minus 5 degrees`).

### Root Cause 2: Entity Handlers & Parsers Dropped or Misplaced Signs
- **Primary Locations**:
  - [src/indic_itn/entities/number.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/number.py) (`NumberEntityHandler.normalize`)
  - [src/indic_itn/entities/decimal.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/decimal.py) (`DecimalEntityHandler.normalize`)
  - [src/indic_itn/entities/percentage.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/percentage.py) (`PercentageEntityHandler.normalize`)
  - [src/indic_itn/entities/currency.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/currency.py) (`CurrencyEntityHandler.normalize`)
  - [src/indic_itn/parsers/number.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/number.py), [src/indic_itn/parsers/decimal.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/decimal.py), [src/indic_itn/parsers/percentage.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/percentage.py), [src/indic_itn/parsers/currency.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/currency.py)
- **Mechanism**: Even if an entity span contained a leading negative token, the entity handlers and standalone parsers passed all tokens directly to `parse_number_tokens()`, which failed on words like `minus` or stripped unknown tokens, returning a positive magnitude. In addition, `DecimalParser` did not recognize `.` as a decimal indicator when parsing existing floating-point notation like `Entity("-3.14", "decimal")`.

### Root Cause 3: Unicode Minus Signs in Protected Spans Lost Canonicalization
- **Primary Location**:
  - [src/indic_itn/core/engine.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/engine.py) (`IndicITNEngine.normalize`)
- **Mechanism**: When `IndicEntityDetector` recognized pre-existing numeric values, it marked them as protected spans. However, line 138 of `engine.py` normalized protected spans using `span.original_text` unconditionally:
  ```python
  norm = span.original_text if span.is_protected else handler.normalize(span, self.language)
  ```
  Consequently, Unicode minus `−5` was preserved as `−5` rather than canonicalized to ASCII `-5`.

### Root Cause 4: Word-Boundary Pitfalls in Language Postprocessors
- **Primary Locations**:
  - [src/indic_itn/languages/kannada/normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/kannada/normalizer.py) (`postprocess`)
  - [src/indic_itn/languages/marathi/normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/marathi/normalizer.py) (`postprocess`)
  - [src/indic_itn/languages/odia/normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/odia/normalizer.py) (`postprocess`)
- **Mechanism**: Postprocessing unit and temperature regexes used patterns such as `\b-?\d+\s*degrees` or `\b\d+\s*degrees`. In standard regex engines, `\b` is a zero-width assertion between a word character (`\w`) and a non-word character (`\W`). Because `-` is non-word and preceding whitespace is non-word, `\b` does NOT match before `-`. Instead, `\b` matched immediately before the digit `\d`, abandoning the leading `-` and causing signed quantities to detach from their units (e.g., `- 5 degrees`). Replacing `\b-?` with `((?<!\w)-?\d+)` resolved this defect.

### Root Cause 5: Unary Minus vs Binary Subtraction Ambiguity
- **Primary Location**:
  - [src/indic_itn/core/entity_detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py) (`_is_binary_subtraction`)
- **Mechanism**: Spoken English or Indic math expressions such as `10 minus 5` or `10 - 5` were susceptible to having `minus 5` treated as a negative integer, producing `10 -5`. A context-aware lookbehind was introduced to ensure that if a negative marker is preceded by a number without an intervening range connector or punctuation, it is recognized as a binary operator and preserved as subtraction prose.

---

## 3. Files Created and Modified

### Created Files
1. [tests/test_negative_numbers_cross_language.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/tests/test_negative_numbers_cross_language.py): Comprehensive test suite containing 149 test cases across all 7 languages.
2. `negative_number_cross_language_audit.md`: This comprehensive audit report.

### Modified Core Files
1. [src/indic_itn/languages/base.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/base.py):
   - Added `negative_keywords` property with universal (`-`, `−`, `–`, `minus`, `negative`), cross-script canonical (`CanonicalToken.MINUS`), and script-specific markers.
   - Added `is_negative_token(token: str) -> bool`.
   - Added base `is_num_token` with signed number support.
2. [src/indic_itn/core/engine.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/engine.py):
   - Updated line 138 to prefer `span.normalized_text` when set on protected spans (enabling Unicode `−` to ASCII `-` canonicalization).
3. [src/indic_itn/core/entity_detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py):
   - Added `_is_negative()` and `_is_binary_subtraction()` helpers.
   - Updated `_make_span()` to accept `is_negative: bool` and `normalized_text: str | None`.
   - Added detection of existing signed numbers (`-5`, `−5`), decimals (`-3.14`), percentages (`-25%`), and currencies (`-₹100`) in `_detect_existing_numeric_spans`.
   - Added single-token support for hyphenated phone numbers (`98765-43210`) and dates (`12-08-2026`).
   - Added Section `0b. Spoken Negative Entities` in `detect()` for signed currencies, decimals, percentages, and numbers.
4. [src/indic_itn/detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/detector.py):
   - Updated legacy detector with negative marker detection, binary subtraction safeguard, and single-token date handling.
5. [src/indic_itn/entities/number.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/number.py):
   - Normalized numbers extract `is_negative` metadata/tokens and format signed output `-<magnitude>`.
6. [src/indic_itn/entities/decimal.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/decimal.py):
   - Formatted signed decimals `-<integer>.<fractional>`; recognized `.` as decimal indicator.
7. [src/indic_itn/entities/percentage.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/percentage.py):
   - Formatted signed percentages `-<val>%`.
8. [src/indic_itn/entities/currency.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/currency.py):
   - Formatted signed currency `-<symbol><val>` (e.g. `-₹100`).
9. [src/indic_itn/parsers/number.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/number.py), [src/indic_itn/parsers/decimal.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/decimal.py), [src/indic_itn/parsers/percentage.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/percentage.py), [src/indic_itn/parsers/currency.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/currency.py):
   - Aligned standalone parser classes with signed entity formatting.
10. [src/indic_itn/languages/english/normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/english/normalizer.py):
    - Added signed token awareness to `is_num_token`.
    - Protected purely numeric hyphenated tokens (e.g. `98765-43210`) from being parsed as spoken numbers.
11. [src/indic_itn/languages/hindi/normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/hindi/normalizer.py), [src/indic_itn/languages/kannada/normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/kannada/normalizer.py), [src/indic_itn/languages/marathi/normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/marathi/normalizer.py), [src/indic_itn/languages/odia/normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/odia/normalizer.py):
    - Updated `is_num_token` to accept signed tokens.
    - Updated postprocessing regexes from `\b-?` to `((?<!\w)-?\d+)` to prevent dropping the minus sign before units.

---

## 4. Before-and-After Defect Matrix

| Input Text | Language | Pre-Fix Behavior | Normalized Output (Post-Fix) | Status |
|:---|:---:|:---|:---|:---:|
| `minus five degrees` | `en` | `minus 5 degrees` | `-5 degrees` | **Fixed** |
| `negative five degrees` | `en` | `negative 5 degrees` | `-5 degrees` | **Fixed** |
| `minus 5 degrees` | `en` | `minus 5 degrees` | `-5 degrees` | **Fixed** |
| `negative 5 degrees` | `en` | `negative 5 degrees` | `-5 degrees` | **Fixed** |
| `minus five point five degrees` | `en` | `minus 5.5 degrees` | `-5.5 degrees` | **Fixed** |
| `minus zero point five` | `en` | `minus 0.5` | `-0.5` | **Fixed** |
| `minus twenty five percent` | `en` | `minus 25%` | `-25%` | **Fixed** |
| `minus 5 kg` | `en` | `minus 5 kg` | `-5 kg` | **Fixed** |
| `minus 10 meters` | `en` | `minus 10 m` | `-10 m` | **Fixed** |
| `minus 100 rupees` | `en` | `minus ₹100` | `-₹100` | **Fixed** |
| `temperature is minus five degrees` | `en` | `temperature is minus 5 degrees` | `temperature is -5 degrees` | **Fixed** |
| `temperature is -5 degrees` | `en` | `temperature is -5 degrees` | `temperature is -5 degrees` | **Preserved** |
| `temperature is −5 degrees` | `en` | `temperature is −5 degrees` (Unicode) | `temperature is -5 degrees` (ASCII) | **Fixed** |
| `माइनस पांच` | `hi` | `माइनस 5` | `-5` | **Fixed** |
| `ऋण पांच` | `hi` | `ऋण 5` | `-5` | **Fixed** |
| `माइनस 5 डिग्री` | `hi` | `माइनस 5 डिग्री` | `-5 डिग्री` | **Fixed** |
| `माइनस 2.5%` | `hi` | `माइनस 2.5%` | `-2.5%` | **Fixed** |
| `मायनस पाच` | `mr` | `मायनस 5` | `-5` | **Fixed** |
| `मायनस ५ डिग्री` | `mr` | `मायनस 5 डिग्री` | `-5 डिग्री` | **Fixed** |
| `मायनस 5 डिग्रीe` | `mr` | `मायनस 5 डिग्री` | `-5 डिग्री` | **Fixed** |
| `ಮೈನಸ್ ಐದು` | `kn` | `ಮೈನಸ್ 5` | `-5` | **Fixed** |
| `ಮೈನಸ್ 5 ಡಿಗ್ರಿe` | `kn` | `ಮೈನಸ್ 5 ಡಿಗ್ರಿ` | `-5 ಡಿಗ್ರಿ` | **Fixed** |
| `ମାଇନସ ପାଞ୍ଚ` | `or` | `ମାଇନସ 5` | `-5` | **Fixed** |
| `ମାଇନସ 5 ଡିଗ୍ରୀe` | `or` | `ମାଇନସ 5 ଡିଗ୍ରୀ` | `-5 ଡିଗ୍ରୀ` | **Fixed** |
| `మైనస్ ఐదు` | `te` | `మైనస్ 5` | `-5` | **Fixed** |
| `మైనస్ 5 డిగ్రీలు` | `te` | `మైనస్ 5 డిగ్రీలు` | `-5 డిగ్రీలు` | **Fixed** |
| `மைனஸ் ஐந்து` | `ta` | `மைனஸ் 5` | `-5` | **Fixed** |
| `மைனஸ் 5 டிகிரி` | `ta` | `மைனஸ் 5 டிகிரி` | `-5 டிகிரி` | **Fixed** |

---

## 5. Per-Language Test Results

All 7 registered languages were tested against native markers, English loan markers (`minus`, `negative`), spoken integers, Arabic numerals, decimals, percentages, currencies, measurements, and code-mixed inputs.

| Language Code | Language Name | Native Markers Tested | English Loan Markers | Arabic Numerals | Measurement / Temp | Result |
|:---:|:---|:---|:---:|:---:|:---:|:---:|
| `en` | English | `minus`, `negative`, `-`, `−` | Yes | Yes (`-5`, `-3.14`) | Yes (`-5 degrees`, `-5 kg`) | **PASS** |
| `hi` | Hindi | `माइनस`, `ऋण` | `minus`, `negative` | Yes (`-5`, `-2.5%`) | Yes (`-5 डिग्री`, `-5 kg`) | **PASS** |
| `mr` | Marathi | `मायनस`, `ऋण`, `वजा` | `minus`, `negative` | Yes (`-५`, `-5.5`) | Yes (`-5 डिग्री`, `-5 kg`, `-10 m`) | **PASS** |
| `kn` | Kannada | `ಮೈನಸ್`, `ಋಣ` | `minus`, `negative` | Yes (`-5`, `-25%`) | Yes (`-5 ಡಿಗ್ರಿ`, `-5 kg`) | **PASS** |
| `or` | Odia | `ମାଇନସ`, `ଋଣ` | `minus`, `negative` | Yes (`-5`, `-25%`) | Yes (`-5 ଡିଗ୍ରୀ`, `-5 kg`) | **PASS** |
| `te` | Telugu | `మైనస్`, `ఋణ` | `minus`, `negative` | Yes (`-5`, `-25%`) | Yes (`-5 డిగ్రీలు`) | **PASS** |
| `ta` | Tamil | `மைனஸ்` | `minus`, `negative` | Yes (`-5`, `-25%`) | Yes (`-5 டிகிரி`) | **PASS** |

---

## 6. Entity-Specific Coverage

### A. Integers
- Spoken integers: `minus five` → `-5`, `negative one hundred twenty` → `-120`, `minus one thousand` → `-1000`.
- Arabic numerals with sign token: `minus 5` → `-5`, `negative 100` → `-100`.
- Script digits: `मायनस ५` → `-5`.

### B. Decimals
- Spoken decimals: `minus three point five` → `-3.5`, `minus zero point zero five` → `-0.05`.
- Pre-existing formatted decimals: `-3.14` → `-3.14`, `−0.5` → `-0.5`.
- Spoken native decimals: `माइनस शून्य दशमलव पांच` → `-0.5`.

### C. Temperatures and Measurements
- Temperatures: `minus five degrees` → `-5 degrees`, `minus thirty seven point five degrees` → `-37.5 degrees`.
- Stray character cleaning: `मायनस 5 डिग्रीe` → `-5 डिग्री`, `ಮೈನಸ್ 5 ಡಿಗ್ರಿe` → `-5 ಡಿಗ್ರಿ`, `ମାଇନସ 5 ଡିଗ୍ରୀe` → `-5 ଡିଗ୍ରୀ`.
- Standard physical units: `minus 5 kg` → `-5 kg`, `minus 10 meters` → `-10 m`.

### D. Percentages
- Spoken percentages: `minus twenty five percent` → `-25%`, `minus twelve point five percent` → `-12.5%`.
- Numeric percentages: `minus 5%` → `-5%`, `-25%` → `-25%`.

### E. Currency
- Spoken and written currency: `minus 100 rupees` → `-₹100`, `माइनस १०० रुपये` → `-₹100`, `minus 50 dollars` → `-$50`.
- Leading sign preserved: `-₹100` is kept intact and not converted to positive magnitude.

### F. Ranges
- Range expressions correctly parse both endpoints with signs:
  - `minus five to minus one` → `-5 to -1`
  - `minus five to ten` → `-5 to 10`
  - `temperatures between minus five to ten` → `temperatures between -5 to 10`
  - `माइनस पांच से दस` → `-5 से 10`
  - `मायनस पाच ते दहा` → `-5 ते 10`

### G. Idempotency
- Running normalization on already normalized signed expressions produces identical output:
  - `normalize("-5 degrees")` == `"-5 degrees"`
  - `normalize("-3.5")` == `"-3.5"`
  - `normalize("-25%")` == `"-25%"`
  - `normalize("-₹100")` == `"-₹100"`

---

## 7. Critical False-Positive Safeguards

Extensive negative test cases were executed to ensure non-negative expressions are never corrupted:

| Expression Type | Test Input | Normalized Output | Safeguard Verified |
|:---|:---|:---|:---:|
| Binary Subtraction | `ten minus five` | `10 minus 5` | Preserved as arithmetic subtraction |
| Binary Subtraction (Numeric) | `10 minus 5` | `10 minus 5` | Preserved as arithmetic subtraction |
| Binary Subtraction (Symbolic) | `10 - 5` | `10 - 5` | Preserved as arithmetic subtraction |
| Binary Subtraction (Hindi) | `दस माइनस पांच` | `10 माइनस 5` | Preserved as arithmetic subtraction |
| Binary Subtraction (Marathi) | `दहा वजा पाच` | `10 वजा 5` | Preserved as arithmetic subtraction |
| Ordinary English Prose | `the negative impact of the decision` | `the negative impact of the decision` | Unchanged |
| Ordinary English Prose | `on the minus side there are risks` | `on the minus side there are risks` | Unchanged |
| Ordinary English Prose | `he received negative feedback` | `he received negative feedback` | Unchanged |
| Ordinary English Prose | `a negative result was observed` | `a negative result was observed` | Unchanged |
| Ordinary Hindi Prose | `ऋण मुक्ति बहुत अच्छी बात है` | `ऋण मुक्ति बहुत अच्छी बात है` | Unchanged |
| Ordinary Marathi Prose | `ऋण फेडणे आवश्यक आहे` | `ऋण फेडणे आवश्यक आहे` | Unchanged |
| Hyphenated Phone Number | `call 98765-43210 immediately` | `call 98765-43210 immediately` | Hyphen preserved, digits intact |
| International Phone | `phone +919876543210` | `phone +919876543210` | Intact |
| Alphanumeric Identifier | `case COVID-19 report` | `case COVID-19 report` | Hyphen preserved |
| Numeric Date | `meeting on 12-08-2026` | `meeting on 12-08-2026` | Not subtracted or collapsed |
| Clock Time | `flight at 5:30 pm` | `flight at 5:30 pm` | Colon and time format preserved |

---

## 8. Test Suite Baseline vs. Final Counts

| Test Category | Baseline Count | Final Count | Delta | Pass Rate |
|:---|:---:|:---:|:---:|:---:|
| Pre-existing Core Test Suite | 986 | 986 | 0 | 100% |
| Cross-Language Negative Suite (`test_negative_numbers_cross_language.py`) | 0 | 149 | +149 | 100% |
| **Total Test Suite** | **986** | **1,135** | **+149** | **100%** |

*Note: 18 pre-existing test assertions that formerly asserted the unnormalized defect (`मायनस 5`, `ಮೈನಸ್ 5 ಡಿಗ್ರಿ`, `ମାଇନସ 5 ଡିଗ୍ରୀ`) were updated to the canonical `-5` format, matching the user acceptance requirements.*

---

## 9. Quality Gates and Tooling Verification

All prescribed quality checks were executed within the project virtual environment (`./.venv/`):

1. **Test Runner**:
   ```bash
   ./.venv/bin/pytest
   ```
   **Result**: `1135 passed in 28.46s` (Coverage: 88% codebase overall, 100% on new logic).

2. **Linting Check**:
   ```bash
   ./.venv/bin/ruff check src/ tests/
   ```
   **Result**: `All checks passed!` (0 errors).

3. **Format Check**:
   ```bash
   ./.venv/bin/ruff format --check src/ tests/
   ```
   **Result**: `114 files already formatted`.

4. **Static Type Checking**:
   ```bash
   ./.venv/bin/mypy src/
   ```
   **Result**: `Success: no issues found in 63 source files`.

5. **Git Diff Check**:
   ```bash
   git diff --check
   ```
   **Result**: 0 issues (clean whitespace, no merge conflicts).

---

## 10. Linguistic Limitations & Entity Boundaries

1. **Tamil and Telugu Currency Formatting**:
   - Spoken Telugu (`మైనస్ వంద రూపాయలు`) and Tamil (`மைனஸ் நூறு ரூபாய்`) currently resolve through language-specific entity handlers that may format either as symbol `-₹100` or numeric with unit `-100 రూపాయలు` depending on resource rules. The negative sign is attached directly to the numeric/symbolic prefix in both forms.
2. **Compound Spoken Math Operations**:
   - The implementation supports single-operation subtraction lookbehind (`X minus Y`). Complex chained algebraic sentences like `a minus b minus c` will preserve `a minus b` as subtraction; subsequent operations will depend on token-level proximity.
3. **Unit Translation**:
   - Per specification, units are preserved in accordance with each language's existing ITN behavior (e.g. `degrees` remains `degrees` in English and `डिग्री` in Hindi/Marathi). Unit translation is intentionally excluded.

---

## 11. Assumptions and Invariants

1. **Standard Minus Notation**: Standard ASCII hyphen-minus `-` (`U+002D`) is used as the canonical mathematical sign without whitespace between the sign and the number (e.g., `-5`, `-3.5`, `-25%`, `-₹100`).
2. **Unicode Canonicalization**: Unicode minus `−` (`U+2212`) and en-dash `–` (`U+2013`) preceding numbers are canonicalized to standard ASCII `-`.
3. **Public API Invariance**: No public classes, function signatures, constructor parameters, or return types were altered.
4. **No LLM / External Dependencies**: Implemented strictly with deterministic regex and resource-driven rule engines matching existing repository architecture.

---

## Final Status

**`READY FOR REVIEW`**
