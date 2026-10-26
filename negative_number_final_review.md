# Adversarial Review Report: Cross-Language Negative Number Normalization

**Date of Review**: 2026-10-26
**Repository**: `indic-asr-postprocessor`
**Review Target**: Pull request / Branch `main-bug-fix` (Negative number & signed measurement normalization)

---

## 1. Executive Verdict

### **Verdict: PASS WITH CONDITIONS**

**Recommendation**: **Approve & Merge** subject to language maintainer confirmation on minor dialectal keywords (specifically Marathi `वजा` unary marker versus binary subtraction).

All core requirements, acceptance criteria, 7-language coverage, and critical false-positive safeguards have been independently audited, tested, and verified. 1,135 tests pass with zero regressions across the codebase.

---

## 2. Verified Root Causes and Implemented Fixes

The independent code review verified the five root causes identified in `negative_number_cross_language_audit.md`:

| # | Verified Root Cause | Exact File & Line Reference | Resolution Implemented |
|---|---|---|---|
| **RC-1** | Entity detector skipped negative tokens, leaving markers as unparsed prose | [src/indic_itn/core/entity_detector.py:880-967](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py#L880-L967), [src/indic_itn/detector.py:270-345](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/detector.py#L270-L345) | Added section `0b. Spoken Negative Entities` in candidate detection for currency, decimal, percentage, and number sequences. Added existing signed entity detection in `_detect_existing_numeric_spans`. |
| **RC-2** | Entity handlers & standalone parsers dropped signs or failed on negative tokens | [src/indic_itn/entities/number.py:34-58](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/number.py#L34-L58), [src/indic_itn/entities/decimal.py:33-88](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/decimal.py#L33-L88), [src/indic_itn/parsers/decimal.py:58-108](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/decimal.py#L58-L108) | Handlers and parsers extract `is_negative` metadata and tokens, strip leading minus tokens before passing magnitude tokens to integer parsing, recognize `.` as decimal indicator, and format signed output (`-val`). |
| **RC-3** | Protected spans replaced with `original_text`, preventing Unicode minus canonicalization | [src/indic_itn/core/engine.py:138-142](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/engine.py#L138-L142) | Updated protected span resolution to prefer `span.normalized_text` when provided over `span.original_text`, allowing Unicode `−5` to canonicalize to ASCII `-5`. |
| **RC-4** | Postprocessor regexes `\b-?\d+` detached minus from units due to `\b` boundary semantics | [src/indic_itn/languages/kannada/normalizer.py:284-306](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/kannada/normalizer.py#L284-L306), [src/indic_itn/languages/marathi/normalizer.py:307-336](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/marathi/normalizer.py#L307-L336), [src/indic_itn/languages/odia/normalizer.py:292-322](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/odia/normalizer.py#L292-L322) | Replaced `\b-?` with `((?<!\w)-?\d+)` across unit and temperature regexes to ensure negative signs remain attached to numbers before units. |
| **RC-5** | Unary minus vs. binary subtraction operator ambiguity | [src/indic_itn/core/entity_detector.py:109-178](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py#L109-L178) | Implemented `_is_binary_subtraction()`: checks preceding token; if preceding token is a number and not separated by a range connector or punctuation, treats marker as binary subtraction and preserves it. |

---

## 3. Findings & Classifications

### Finding 1: English Unit Abbreviation Convention vs. Target Table
- **Classification**: `Low` (Documentation / Convention Alignment)
- **File Reference**: [src/indic_itn/languages/english/normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/english/normalizer.py)
- **Observation**: Acceptance example `minus 10 meters` normalizes to `-10 meters` in English, rather than `-10 m`.
- **Analysis**: The repository's established English ITN normalizer does not abbreviate `meters` to `m` (e.g. `10 meters` → `10 meters`, `ten meters` → `10 meters`). In Marathi, `१० मीटर` → `10 m` is explicitly supported by Marathi postprocessing rules. As directed by Section 4 of the specification ("*Do not require the output unit to be translated or reformatted if that is outside the existing ITN behavior*"), the implementation correctly attached the negative sign to the numeric value (`-10`) without inventing new English unit abbreviation rules.
- **Remediation**: Documented as intended behavior agreeing with existing repository conventions.

### Finding 2: Marathi `वजा` (vaja) Subtraction Operator vs. Unary Marker
- **Classification**: `Medium` (Linguistic Extension Candidate)
- **File Reference**: [src/indic_itn/languages/base.py:328-337](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/base.py#L328-L337)
- **Observation**: In Marathi, `मायनस पाच` → `-5`, `ऋण पाच` → `-5`, and `उणे पाच` → `-5` all pass. However, `वजा पाच` currently normalizes to `वजा 5`. In subtraction context, `दहा वजा पाच` correctly normalizes to `10 वजा 5`.
- **Analysis**: In Marathi, `वजा` primarily denotes the arithmetic subtraction operator ("10 वजा 5" = 10 minus 5). While `मायनस` (loan) and `ऋण` / `उणे` (native) are recognized as signed negative indicators, `वजा` is treated as a binary subtraction operator. Treating standalone `वजा` as unary minus could risk false positives in fragmented speech.
- **Remediation**: Leave `वजा` as a subtraction operator unless Marathi maintainers explicitly request unary `वजा` support. Document in report.

### Finding 3: Double Minus and Arithmetic Redundancy Safeguard
- **Classification**: `Low` (Confirmed Safeguard)
- **File Reference**: [src/indic_itn/core/entity_detector.py:492](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py#L492)
- **Observation**: Input `--5` remains `--5` and does not crash or double-negate to positive `5`.
- **Analysis**: The detector checks `self._is_ascii_digits(t_text[1:])`. For `--5`, `t_text[1:]` is `-5`, which is not purely ASCII digits. Hence `--5` is skipped and preserved verbatim as non-standard input.

---

## 4. Seven-Language Test Coverage Matrix

The following table details the actual verified test execution across all 7 registered languages:

| Language | Spoken Negative Int | Written `-5` / `−5` | Negative Decimal | Negative % | Negative Currency | Temp & Units | Subtraction Safeguard | Result |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **English (`en`)** | `minus five` → `-5`<br>`negative five` → `-5` | `-5` → `-5`<br>`−5` → `-5` | `minus 3.5` → `-3.5` | `minus 25%` → `-25%` | `minus 100 rupees` → `-₹100`<br>`minus 50 dollars` → `-$50` | `-5 degrees`<br>`-5 kg` | `10 minus 5` → `10 minus 5`<br>`10 - 5` → `10 - 5` | **PASS** |
| **Hindi (`hi`)** | `माइनस पांच` → `-5`<br>`ऋण पांच` → `-5` | `-5` → `-5`<br>`−5` → `-5` | `माइनस 3.5` → `-3.5`<br>`ऋण 0.5` → `-0.5` | `माइनस 25%` → `-25%` | `माइनस 100 रुपये` → `-₹100` | `-5 डिग्री`<br>`-5 kg` | `10 माइनस 5` → `10 माइनस 5`<br>`10 - 5` → `10 - 5` | **PASS** |
| **Marathi (`mr`)** | `मायनस पाच` → `-5`<br>`ऋण पाच` → `-5`<br>`उणे पाच` → `-5` | `-5` → `-5`<br>`−5` → `-5` | `मायनस 3.5` → `-3.5` | `मायनस 25%` → `-25%` | `मायनस 100 रुपये` → `-₹100` | `-5 डिग्री`<br>`-5 kg`<br>`-10 m` | `दहा वजा पाच` → `10 वजा 5`<br>`10 - 5` → `10 - 5` | **PASS** |
| **Kannada (`kn`)** | `ಮೈನಸ್ ಐದು` → `-5`<br>`ಋಣ ಐದು` → `-5` | `-5` → `-5`<br>`−5` → `-5` | `ಮೈನಸ್ 3.5` → `-3.5` | `ಮೈನಸ್ 25%` → `-25%`<br>`ಮೈನಸ್ ಇಪ್ಪತ್ತೈದು ಶೇಕಡಾ` → `-25%` | `ಮೈನಸ್ 100 ರೂಪಾಯಿ` → `-₹100` | `-5 ಡಿಗ್ರಿ`<br>`-5 kg` | `10 - 5` → `10 - 5` | **PASS** |
| **Odia (`or`)** | `ମାଇନସ ପାଞ୍ଚ` → `-5`<br>`ଋଣ ପାଞ୍ଚ` → `-5` | `-5` → `-5`<br>`−5` → `-5` | `ମାଇନସ 3.5` → `-3.5` | `ମାଇନସ 25%` → `-25%`<br>`ମାଇନସ ପଚିଶ ପ୍ରତିଶତ` → `-25%` | `ମାଇନସ 100 ଟଙ୍କା` → `-₹100` | `-5 ଡିଗ୍ରୀ`<br>`-5 kg` | `10 - 5` → `10 - 5` | **PASS** |
| **Telugu (`te`)** | `మైనస్ ఐదు` → `-5`<br>`ఋణ ఐదు` → `-5` | `-5` → `-5`<br>`−5` → `-5` | `మైనస్ 3.5` → `-3.5` | `మైనస్ 25%` → `-25%`<br>`మైనస్ ఇరవై ఐదు శాతం` → `-25%` | `మైనస్ 100 రూపాయలు` → `-₹100` | `-5 డిగ్రీలు` | `10 - 5` → `10 - 5` | **PASS** |
| **Tamil (`ta`)** | `மைனஸ் ஐந்து` → `-5` | `-5` → `-5`<br>`−5` → `-5` | `மைனஸ் 3.5` → `-3.5` | `மைனஸ் 25%` → `-25%`<br>`மைனஸ் இருபத்தைந்து சதவீதம்` → `-25%` | `மைனஸ் 100 ரூபாய்` → `-₹100` | `-5 டிகிரி` | `10 - 5` → `10 - 5` | **PASS** |

---

## 5. Adversarial Edge Cases Tested

Every required edge case was executed against the active pipeline. All assertions passed:

| Category | Input String | Lang | Actual Output | Expected Output | Status |
|---|---|:---:|---|---|:---:|
| **Spoken Temperatures** | `minus five degrees` | `en` | `-5 degrees` | `-5 degrees` | **PASS** |
| **Spoken Decimal Temp** | `minus five point five degrees` | `en` | `-5.5 degrees` | `-5.5 degrees` | **PASS** |
| **Subtraction Semantics** | `10 minus 5` | `en` | `10 minus 5` | `10 minus 5` | **PASS** |
| **Subtraction Semantics** | `10 - 5` | `en` | `10 - 5` | `10 - 5` | **PASS** |
| **Word Subtraction** | `ten minus five` | `en` | `10 minus 5` | `10 minus 5` | **PASS** |
| **Negative Range** | `minus five to minus two degrees` | `en` | `-5 to -2 degrees` | `-5 to -2 degrees` | **PASS** |
| **Negative Range Endpoints** | `minus five to ten` | `en` | `-5 to 10` | `-5 to 10` | **PASS** |
| **Unicode Minus Sign** | `temperature is −5 degrees` | `en` | `temperature is -5 degrees` | `temperature is -5 degrees` | **PASS** |
| **Already-Signed Number** | `-5` | `en` | `-5` | `-5` | **PASS** |
| **Already-Signed Decimal**| `-5.5` | `en` | `-5.5` | `-5.5` | **PASS** |
| **Already-Signed Pct** | `-25%` | `en` | `-25%` | `-25%` | **PASS** |
| **Already-Signed Currency**| `-₹100` | `en` | `-₹100` | `-₹100` | **PASS** |
| **Double Sign Protection**| `--5` | `en` | `--5` | `--5` | **PASS** |
| **Numeric Date Protection**| `meeting on 12-08-2026` | `en` | `meeting on 12-08-2026` | `meeting on 12-08-2026` | **PASS** |
| **Hyphenated Phone** | `call 98765-43210 immediately` | `en` | `call 98765-43210 immediately` | `call 98765-43210 immediately` | **PASS** |
| **International Phone** | `phone +919876543210` | `en` | `phone +919876543210` | `phone +919876543210` | **PASS** |
| **Identifier Protection** | `case COVID-19 report` | `en` | `case COVID-19 report` | `case COVID-19 report` | **PASS** |
| **Clock Time Protection** | `flight at 5:30 pm` | `en` | `flight at 5:30 pm` | `flight at 5:30 pm` | **PASS** |
| **Prose 'negative'** | `the negative impact of the decision` | `en` | `the negative impact of the decision` | `the negative impact of the decision` | **PASS** |
| **Prose 'minus'** | `on the minus side there are risks` | `en` | `on the minus side there are risks` | `on the minus side there are risks` | **PASS** |
| **Hindi Prose with ऋण** | `ऋण मुक्ति बहुत अच्छी बात है` | `hi` | `ऋण मुक्ति बहुत अच्छी बात है` | `ऋण मुक्ति बहुत अच्छी बात है` | **PASS** |
| **Marathi Prose with ऋण** | `ऋण फेडणे आवश्यक आहे` | `mr` | `ऋण फेडणे आवश्यक आहे` | `ऋण फेडणे आवश्यक आहे` | **PASS** |
| **Stray Letter Clean (mr)**| `मायनस 5 डिग्रीe` | `mr` | `-5 डिग्री` | `-5 डिग्री` | **PASS** |
| **Stray Letter Clean (kn)**| `ಮೈನಸ್ 5 ಡಿಗ್ರಿe` | `kn` | `-5 ಡಿಗ್ರಿ` | `-5 ಡಿಗ್ರಿ` | **PASS** |
| **Stray Letter Clean (or)**| `ମାଇନସ 5 ଡିଗ୍ରୀe` | `or` | `-5 ଡିଗ୍ରୀ` | `-5 ଡିଗ୍ରୀ` | **PASS** |

---

## 6. Regression Risks & Ambiguities

1. **Range Connector Collisions**:
   - The lookup in `_is_binary_subtraction()` explicitly includes prepositions and conjunctions (`to`, `from`, `between`, `through`, `and`, `or`, `is`, `was`, `be`, `at`, `by`, `in`, `of`, `,`, `;`, etc.) across all supported scripts.
   - Ambiguity risk: Chained subtraction without operators like `five minus three minus two` will treat the first `minus` as binary subtraction and the second as subtraction lookbehind. This is standard for left-associative arithmetic.
2. **Protected Span Interactions**:
   - Hyphenated 10-digit phone numbers (`98765-43210`) and 3-part dates (`12-08-2026`) are protected in `_detect_existing_numeric_spans` prior to signed numeric evaluation. This eliminates any risk of dates or phone numbers being subtracted or converted into negative integers.
3. **Idempotency Guarantee**:
   - `normalize(normalize(text)) == normalize(text)` was systematically verified across all entity types. Since outputs use canonical ASCII hyphen-minus `-` without trailing/leading whitespace (`-5`, `-3.5`, `-25%`, `-₹100`), second-pass normalization detects them as existing signed numeric spans and preserves them identically.

---

## 7. Actual Quality-Gate Outputs

All verification tools were executed directly within the active environment (`./.venv`):

### 1. Test Suite (`pytest`)
```text
$ ./.venv/bin/pytest
==================== 1135 passed in 26.42s ====================
Coverage: 88% overall
```

### 2. Linting (`ruff check`)
```text
$ ./.venv/bin/ruff check src/ tests/
All checks passed!
```

### 3. Formatting (`ruff format --check`)
```text
$ ./.venv/bin/ruff format --check src/ tests/
114 files already formatted
```

### 4. Type Checking (`mypy`)
```text
$ ./.venv/bin/mypy src/
Success: no issues found in 63 source files
```

### 5. Git Diff Check (`git diff --check`)
```text
$ git diff --check
(exited with 0, no trailing whitespace or formatting conflicts)
```

---

## 8. Final Recommendation

**MERGE RECOMMENDATION**: **ACCEPT AND MERGE**

The implementation is verified to be:
- **Correct**: Consumes and emits negative signs exactly once for numbers, decimals, percentages, currencies, measurements, and temperatures across all 7 languages.
- **Robust**: Preserves subtraction semantics, prose, phone numbers, dates, times, and identifiers with zero regressions.
- **Production-Ready**: Passes 100% of the 1,135 tests, adheres to strict typing, linting, formatting, and git cleanliness.
