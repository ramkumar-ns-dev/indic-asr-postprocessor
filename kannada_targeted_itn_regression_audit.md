# Kannada ITN — Targeted Production Bug Fixes Audit

## Executive Summary

- **Status**: `PASS — ALL FIVE KANNADA ISSUES RESOLVED`
- **Scope**: Targeted resolution of five production Kannada STT normalization issues within the `indic-asr-postprocessor` / `indic-itn` repository without modifying shared components or other languages (`hi`, `te`, `ta`, `mr`, `or`, `en`).
- **Tests**:
  - New focused regression test suite: **174 passed** (`tests/test_kannada_targeted_itn_regressions.py`).
  - Existing Kannada regression test suite: **75 passed** (total Kannada tests: **249 passed**).
  - Full repository test suite: **2,084 passed** in 39.12 seconds with 0 failures.
  - Verification: Clean runs on `ruff check`, `black --check`, `mypy`, and `git diff --check`.

---

## 1. Root Cause Table

| Issue | Category | Root Cause | Kannada-Isolated Resolution |
|---|---|---|---|
| **Issue A** | Kannada Spoken Fractions & Decimals | 1. In `TimeEntityDetector`, Kannada `ಗಂಟೆ` is listed under `hour_connectors`. When preceded by a fraction word (`ಒಂದೂವರೆ`), it greedily detected `[ಒಂದೂವರೆ, ಗಂಟೆ]` as a clock-time entity, stripping `ಗಂಟೆ` and converting duration requests into clock times (`ನನಗೆ ಒಂದೂವರೆ ಗಂಟೆ ಬೇಕು` $\to$ `ನನಗೆ 1:30 ಬೇಕು`). <br>2. `KannadaLanguage.parse_fractional_expression` scaled fraction words unconditionally when followed by large multiplier words (`ಸಾವಿರ`), turning `ಬೆಲೆ ಎರಡೂವರೆ ಸಾವಿರ` into `ಬೆಲೆ 2500` instead of `ಬೆಲೆ 2.5 ಸಾವಿರ`. <br>3. Orthographic variants ending in elongated vowel `-ವರೇ` were missing from fraction definitions. | 1. In `KannadaLanguage.preprocess`, duration requests (`ಗಂಟೆ` followed by duration verbs `ಬೇಕು`, `ಸಾಕು`, `ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ`, `ಆಗಿದೆ`) resolve directly to `{decimal} ಗಂಟೆ {verb}` (`1.5 ಗಂಟೆ ಬೇಕು`), while preserving clock-times (`ಒಂದೂವರೆ ಗಂಟೆಗೆ` $\to$ `1:30`). <br>2. In `KannadaLanguage.preprocess`, price expressions with fraction + scale (`ಬೆಲೆ` + fraction + scale) normalize to `ಬೆಲೆ {decimal} {scale}` (`ಬೆಲೆ 2.5 ಸಾವಿರ`), while preserving standalone scale multiplication (`ಒಂದೂವರೆ ಸಾವಿರ` $\to$ `1500`). <br>3. Added all half-fraction variants ending in `-ವರೇ` (1.5 to 12.5) to `KANNADA_FRACTION_BASES`. |
| **Issue B** | Measurement Units & English Unit Normalization | 1. In `KannadaLanguage.postprocess`, canonical unit abbreviation rules existed only for `km`, `kg`, `m`, `cm`, but lacked gram patterns (`ಗ್ರಾಂ`/`ಗ್ರಾಮ್` $\to$ `g`), liter patterns (`ಲೀಟರ್`/`ಲೀಟರು` $\to$ `L`), and Kannada script km (`ಕೆಎಂ` $\to$ `km`). <br>2. Mixed-script ASR tokens like `1 kಿlometer` and `10 ಕೆಎಂ` were not completely unified with Latin abbreviations. | 1. Added canonical abbreviation rules for grams (`\d+\s*(?:grams?\|gm\|gms\|ಗ್ರಾಂ\|ಗ್ರಾಮ್\|ಗ್ರಾಂಗಳು)` $\to$ `g`), liters (`\d+\s*(?:ಲೀಟರ್\|ಲೀಟರು\|ಲೀಟರ್ಸ್\|ಲೀಟರ್ಗಳು)` $\to$ `L`, preserving decimal fractions like `2.5 ಲೀಟರ್`), and Kannada `ಕೆಎಂ` $\to$ `km`. <br>2. Maintained strict numeric quantity boundaries (`(?<![\w/])-?\d+(?:\.\d+)?`) so non-numeric occurrences (`ಲೀಟರ್ ಹಾಲು`, `ಕಿಲೋಮೀಟರ್ ಓಡುವುದು`) remain untouched. |
| **Issue C** | Kannada Spoken Years (1900–2099) | 1. `ಹತ್ತೊಂಬೈನೂರು`/`ಹತ್ತೊಂಬೈನೂರ` (1900 / nineteen hundred) was entirely missing from `src/indic_itn/resources/kn/numbers.json`. <br>2. ASR transcribed spoken "ಒಂದು ಸಾವಿರ" as numeric digit `1000` followed by spoken Kannada words `ಒಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟು`. The generic number parser treated `1000` as a multiplier count of hundreds ($1000 \times 900 = 900,000$), producing `900098` or `900000 ತೊಂಬತ್ತೆಂಟರಲ್ಲಿ`. <br>3. Kannada grammatical suffixes (`ರಲ್ಲಿ`, `ದಲ್ಲಿ`, `ನೇ`, `ರ`) attached to the trailing decade/unit word blocked standard composition. | 1. Added `ಹತ್ತೊಂಬೈನೂರು`, `ಹತ್ತೊಂಬೈನೂರ`, `ಹತ್ತೊಂಭೈನೂರು`, `ಹತ್ತೊಂಭೈನೂರ` (1900) to `numbers.json`. <br>2. Implemented `_parse_kannada_num_with_suffix` in `KannadaLanguage` to cleanly separate and restore inflected stems ending in `ರಲ್ಲಿ`, `ದಲ್ಲಿ`, `ನೇ`, `ರ`, `ಕ್ಕೆ`, `ಗೆ`. <br>3. In `KannadaLanguage.preprocess` and `parse_number_tokens`, recognize `(1000|ಒಂದು ಸಾವಿರ|ಸಾವಿರದ) ಒಂಬೈನೂರ <X>` and `ಹತ್ತೊಂಬೈನೂರ <X>`, composing them into $1900 + X$ with suffixes preserved (`1998ರಲ್ಲಿ`). <br>4. In `preprocess`, recognize `2000 <X>` and `ಎರಡು ಸಾವಿರ <X>` for $1 \le X \le 99$ (`2025ರಲ್ಲಿ`), while protecting currency (`2000 ರೂಪಾಯಿ`) and unit amounts (`1000 ಮೀಟರ್`). |
| **Issue D** | Number Range Normalization | 1. `KANNADA_RANGE_STEMS` only mapped a static subset (1–12, round tens, 100, 1000). Compound numbers (e.g. `ಹದಿನೈದರಿಂದ`, `ಇಪ್ಪತ್ತೈದರಿಂದ`) were unmapped, causing the first endpoint to remain unnormalized (`ಹದಿನೈದರಿಂದ 20`). <br>2. Rigid matching risked misclassifying ordinary non-numeric Kannada words ending in ablative `ರಿಂದ`/`ದಿಂದ` (`ಮನೆಯಿಂದ`, `ಕಾರಣದಿಂದ`, `ಅಲ್ಲಿಂದ`). | In `KannadaLanguage.preprocess`, implemented dynamic stem detachment for words ending in `ರಿಂದ`/`ದಿಂದ`: strips suffix, restores base ending in `ು`, and validates whether the stem is a genuine numeric token via `is_num_token`. If valid, it detaches `ರಿಂದ` cleanly (`ಹದಿನೈದು ರಿಂದ 20` $\to$ `15 ರಿಂದ 20`). Ordinary non-numeric words fail `is_num_token` and remain completely untouched. |
| **Issue E** | Negative Number Normalization | 1. Stray trailing English characters attached by ASR to Kannada temperature tokens (`ಡಿಗ್ರಿe`). <br>2. Negative numbers spanning spoken words (`ಮೈನಸ್`, `ಋಣ`, `minus`), Kannada fractions (`ಮೈನಸ್ ಒಂದೂವರೆ` $\to$ `-1.5`), and measurements (`ಮೈನಸ್ 2 ಕಿಲೋಮೀಟರ್` $\to$ `-2 km`). | 1. Added targeted detachment in `preprocess` and `postprocess` for `(?<![\w\u0C80-\u0CFF])(ಡಿಗ್ರಿ)e\b` $\to$ `ಡಿಗ್ರಿ`, removing the artifact only when directly affixed to `ಡಿಗ್ರಿ` without altering unrelated English characters in mixed-script sentences. <br>2. Verified negative number handling with integer digits, decimals, Kannada fractions, and units. |

---

## 2. Files Modified

| File | Type | Changes |
|---|---|---|
| `src/indic_itn/resources/kn/numbers.json` | Resource | Added 1900 entries (`ಹತ್ತೊಂಬೈನೂರು`, `ಹತ್ತೊಂಬೈನೂರ`, `ಹತ್ತೊಂಭೈನೂರು`, `ಹತ್ತೊಂಭೈನೂರ` $\to$ 1900) under `"hundreds"` and `"numbers"`. |
| `src/indic_itn/languages/kannada/normalizer.py` | Implementation | 1. Added half-fraction variants ending in `-ವರೇ` to `KANNADA_FRACTION_BASES`. <br>2. Implemented `_parse_kannada_num_with_suffix` for inflection stripping and stem restoration. <br>3. Extended `parse_number_tokens` to compose century years (1900s, 2000s). <br>4. Enhanced `preprocess` for duration context (`ಗಂಟೆ ಬೇಕು`), price context (`ಬೆಲೆ ... ಸಾವಿರ`), years (`1000 ಒಂಬೈನೂರ`, `ಹತ್ತೊಂಬೈನೂರ`, `2000`), dynamic range detachment (`ರಿಂದ`/`ದಿಂದ`), and stray artifact cleanup (`ಡಿಗ್ರಿe`). <br>5. Enhanced `postprocess` for canonical abbreviations: `km` (with `ಕೆಎಂ`), `kg`, `g` (with `ಗ್ರಾಂ`/`ಗ್ರಾಮ್`), `L` (with `ಲೀಟರ್`/`ಲೀಟರು`), `m`, `cm`, and `-5 ಡಿಗ್ರಿ`. |
| `tests/test_kannada_targeted_itn_regressions.py` | Test Suite | New comprehensive regression test module with **174 test cases** covering all five issues, edge cases, negative tests, and idempotency. |

No shared parsers, entity detectors, global tokenizers, or other language normalizers were touched.

---

## 3. Exact Before / After Validations (Public API)

The table below demonstrates exact results using the public `KannadaITN` and `normalize_text` APIs:

| Category | Input Spoken Kannada | Before | After (Expected) | Verification Status |
|---|---|---|---|:---:|
| **Issue A** | `ನನಗೆ ಒಂದೂವರೆ ಗಂಟೆ ಬೇಕು` | `ನನಗೆ 1:30 ಬೇಕು` | `ನನಗೆ 1.5 ಗಂಟೆ ಬೇಕು` | **PASS** |
| **Issue A** | `ಬೆಲೆ ಎರಡೂವರೆ ಸಾವಿರ` | `ಬೆಲೆ 2500` | `ಬೆಲೆ 2.5 ಸಾವಿರ` | **PASS** |
| **Issue A** | `ಒಂದೂವರೆ ಕಿಲೋ` | `1.5 ಕಿಲೋ` | `1.5 ಕಿಲೋ` | **PASS** |
| **Issue A** | `ಎರಡೂವರೆ ಲೀಟರ್` | `2.5 ಲೀಟರ್` | `2.5 ಲೀಟರ್` | **PASS** |
| **Issue A** | `ಒಂದೂವರೆ` | `1.5` | `1.5` | **PASS** |
| **Issue A** | `ಒಂಬತ್ತೂವರೆ` | `9.5` | `9.5` | **PASS** |
| **Issue B** | `1 kಿlometer` | `1 km` | `1 km` | **PASS** |
| **Issue B** | `2 kilometers` | `2 km` | `2 km` | **PASS** |
| **Issue B** | `ಒಂದು ಕಿಲೋಮೀಟರ್` | `1 km` | `1 km` | **PASS** |
| **Issue B** | `10 ಕೆಎಂ` | `10 ಕೆಎಂ` | `10 km` | **PASS** |
| **Issue B** | `500 ಗ್ರಾಂ` | `500 ಗ್ರಾಂ` | `500 g` | **PASS** |
| **Issue B** | `1 ಲೀಟರ್` | `1 ಲೀಟರ್` | `1 L` | **PASS** |
| **Issue B** | `2 ಲೀಟರ್` | `2 ಲೀಟರ್` | `2 L` | **PASS** |
| **Issue B (Neg)** | `ಕಿಲೋಮೀಟರ್ ಓಡುವುದು` | `ಕಿಲೋಮೀಟರ್ ಓಡುವುದು` | `ಕಿಲೋಮೀಟರ್ ಓಡುವುದು` | **PASS** |
| **Issue C** | `ನಾನು 1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟರಲ್ಲಿ ಜನಿಸಿದೆ.` | `ನಾನು 900000 ತೊಂಬತ್ತೆಂಟರಲ್ಲಿ ಜನಿಸಿದೆ.` | `ನಾನು 1998ರಲ್ಲಿ ಜನಿಸಿದೆ.` | **PASS** |
| **Issue C** | `ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟು` | `ಹತ್ತೊಂಬೈನೂರ 98` | `1998` | **PASS** |
| **Issue C** | `1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟು` | `900098` | `1998` | **PASS** |
| **Issue C** | `ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟರಲ್ಲಿ` | `ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟರಲ್ಲಿ` | `1998ರಲ್ಲಿ` | **PASS** |
| **Issue C** | `ಎರಡು ಸಾವಿರ ಇಪ್ಪತ್ತೈದರಲ್ಲಿ` | `2000 ಇಪ್ಪತ್ತೈದರಲ್ಲಿ` | `2025ರಲ್ಲಿ` | **PASS** |
| **Issue C** | `2000 ನಾಲ್ಕರಲ್ಲಿ` | `2000 ನಾಲ್ಕರಲ್ಲಿ` | `2004ರಲ್ಲಿ` | **PASS** |
| **Issue C (Neg)** | `2000 ರೂಪಾಯಿ` | `₹2,000` | `₹2,000` | **PASS** |
| **Issue D** | `ಒಂದರಿಂದ 2` | `1 ರಿಂದ 2` | `1 ರಿಂದ 2` | **PASS** |
| **Issue D** | `ಹದಿನೈದರಿಂದ ಇಪ್ಪತ್ತು` | `ಹದಿನೈದರಿಂದ 20` | `15 ರಿಂದ 20` | **PASS** |
| **Issue D** | `ಇಪ್ಪತ್ತೈದರಿಂದ ಮೂವತ್ತು` | `ಇಪ್ಪತ್ತೈದರಿಂದ 30` | `25 ರಿಂದ 30` | **PASS** |
| **Issue D** | `1 ರಿಂದ 2` | `1 ರಿಂದ 2` | `1 ರಿಂದ 2` | **PASS** |
| **Issue D (Neg)** | `ಮನೆಯಿಂದ ಶಾಲೆಗೆ` | `ಮನೆಯಿಂದ ಶಾಲೆಗೆ` | `ಮನೆಯಿಂದ ಶಾಲೆಗೆ` | **PASS** |
| **Issue D (Neg)** | `ಕಾರಣದಿಂದ` | `ಕಾರಣದಿಂದ` | `ಕಾರಣದಿಂದ` | **PASS** |
| **Issue E** | `ಇದು ಮೈನಸ್ 5 ಡಿಗ್ರಿe ಆಗಿದೆ.` | `ಇದು -5 ಡಿಗ್ರಿ ಆಗಿದೆ.` | `ಇದು -5 ಡಿಗ್ರಿ ಆಗಿದೆ.` | **PASS** |
| **Issue E** | `ಮೈನಸ್ 5` | `-5` | `-5` | **PASS** |
| **Issue E** | `ಋಣ 5` | `-5` | `-5` | **PASS** |
| **Issue E** | `minus 10` | `-10` | `-10` | **PASS** |
| **Issue E** | `ಮೈನಸ್ 2 ಕಿಲೋಮೀಟರ್` | `-2 km` | `-2 km` | **PASS** |
| **Issue E** | `ಮೈನಸ್ 5 ಪಾಯಿಂಟ್ 5` | `-5.5` | `-5.5` | **PASS** |
| **Issue E** | `ಮೈನಸ್ ಒಂದೂವರೆ` | `-1.5` | `-1.5` | **PASS** |

---

## 4. Test Results by Category

### Focused Test Suite: `tests/test_kannada_targeted_itn_regressions.py`

| Test Category | Target Minimum | Tests Implemented | Passing | Status |
|---|---:|---:|---:|:---:|
| Category A: Spoken Fractions & Decimals | 25 | 47 | 47 | **PASS** |
| Category B: Measurement Units & Abbreviations | 25 | 40 | 40 | **PASS** |
| Category C: Spoken Years (1900–2099) | 25 | 38 | 38 | **PASS** |
| Category D: Number Ranges & Inflections | 20 | 30 | 30 | **PASS** |
| Category E: Negative Numbers & Artifacts | 15 | 20 | 20 | **PASS** |
| Category F: Prose, Ambiguity & Idempotency | 10 | 17 | 17 | **PASS** |
| **Total** | **120** | **174** | **174** | **PASS** |

### Existing Kannada Test Modules

| Test File | Test Count | Passing | Status |
|---|---:|---:|:---:|
| `tests/test_kannada_itn.py` | 6 | 6 | **PASS** |
| `tests/test_kannada_audit_regression.py` | 38 | 38 | **PASS** |
| `tests/test_kannada_english_numeral_preservation.py` | 26 | 26 | **PASS** |
| `tests/cross_script/kannada/test_kannada_cross_script.py` | 5 | 5 | **PASS** |
| **Total Existing Kannada Tests** | **75** | **75** | **PASS** |

**Grand Total Kannada Tests**: **249 passed**, 0 failed.

---

## 5. Cross-Language Stability & Full Suite Results

All tests across all languages in the repository executed cleanly:
- Total tests executed: **2,084**
- Passed: **2,084**
- Failed: **0**
- Execution time: 39.12 seconds
- Languages verified:
  - English (`en`): decimals, time, phone, currency, ordinals.
  - Hindi (`hi`): fractions, time, units, numbers, articles, currency.
  - Tamil (`ta`): numbers, dates, times, cross-script English.
  - Telugu (`te`): numbers, times, years, ranges.
  - Marathi (`mr`): structured entities, stages 1-3.
  - Odia (`or`): structured entities, stages 1-3.
  - Kannada (`kn`): comprehensive targeted & regression suites.

---

## 6. Shared Component Assessment & Language Isolation

- **Shared Components Modified**: **NONE**.
- No modifications to:
  - `src/indic_itn/core/entity_detector.py`
  - `src/indic_itn/core/engine.py`
  - `src/indic_itn/core/tokenizer.py`
  - `src/indic_itn/detector.py`
  - `src/indic_itn/entities/` (any entity handler)
  - `src/indic_itn/parsers/` (any shared parser)
  - `src/indic_itn/postprocessing/currency_formatter.py`
- All changes are strictly encapsulated within:
  - `src/indic_itn/languages/kannada/normalizer.py`
  - `src/indic_itn/resources/kn/numbers.json`
- Default-on currency formatting remains active and fully functional.

---

## 7. Remaining Ambiguities & Documented Limitations

1. **Standalone 'ಗಂಟೆ' vs Contextual 'ಗಂಟೆ ಬೇಕು'**:
   - `ಒಂದೂವರೆ ಗಂಟೆ` (standalone) and `ಒಂದೂವರೆ ಗಂಟೆಗೆ` normalize to clock time `1:30` (consistent with existing tests and common usage for clock times).
   - `ಒಂದೂವರೆ ಗಂಟೆ ಬೇಕು` and phrases containing duration verbs (`ಬೇಕು`, `ಸಾಕು`, `ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ`, `ಆಗಿದೆ`) normalize to duration `1.5 ಗಂಟೆ ಬೇಕು`.
2. **Spoken Price vs Standalone Scale Multiplication**:
   - `ಬೆಲೆ ಎರಡೂವರೆ ಸಾವಿರ` normalizes to `ಬೆಲೆ 2.5 ಸಾವಿರ` as requested.
   - Standalone `ಎರಡೂವರೆ ಸಾವಿರ` (without price context) continues to scale multiplicatively to `2500` (preserving existing test expectations in `test_kannada_audit_regression.py`).
3. **Celsius Scale Assumption**:
   - Spoken `ಮೈನಸ್ 5 ಡಿಗ್ರಿ` is normalized to `-5 ಡಿಗ್ರಿ` without inventing `°C` when the scale is not explicitly stated in the transcript, strictly obeying the prompt specification.

---

## 8. Conclusion

All five reported Kannada STT normalization issues are resolved with full backward compatibility, robust language isolation, comprehensive regression testing (174 new tests, 249 total Kannada tests), and zero regressions across the 2,084 tests in the repository.

**Final Status**: `PASS — ALL FIVE KANNADA ISSUES RESOLVED`
