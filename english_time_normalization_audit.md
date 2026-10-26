# English ITN Time Normalization Bug Audit and Fix Report

## 1. Executive Summary

This audit investigates and resolves the defect where English Inverse Text Normalization (ITN) incorrectly normalized time expressions by removing the colon between hours and minutes (e.g., `830 AM to 930 PM` actual output vs. expected `8:30 AM to 9:30 PM`), and previously lowercased uppercase AM/PM markers in formatted timestamps (e.g., `8:30 AM` -> `8:30 am`).

All reported issues and edge cases were reproduced, traced to their precise pipeline stages, and resolved with surgical modifications to the time handlers, parsers, and entity boundary detector.

**Quality Gate Summary:**
- Baseline test suite: **1,150 passed** (pre-change)
- Focused English test suite: **52 passed in 0.81s** (+10 new test methods in [tests/test_english_itn.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/tests/test_english_itn.py))
- Full test suite: **1,160 passed in 28.07s** (100% pass rate, 0 failures, 0 regressions across all 7 supported languages)
- Code quality checks: `ruff check` (0 errors), `ruff format --check` (115 files cleanly formatted), `mypy src/` (Success: no issues in 63 source files), `git diff --check` (clean).
- Final Status: **`READY FOR REVIEW`**

---

## 2. Root Cause and Affected Pipeline Stages

Investigation revealed three interrelated root causes across two pipeline stages:

### 1. `TimeEntityHandler` and `TimeParser` Lack of Compact Time Support
- **Files**: [src/indic_itn/entities/time.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/time.py) (line 280) and [src/indic_itn/parsers/time.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/time.py) (line 315)
- **Mechanism**:
  When input contained compact times accompanied by an AM/PM period marker (e.g., `830 AM`), the entity detector correctly formed a `time` span. However, during parsing:
  - `num_tokens` contained a single digit token `['830']` and `normalized_period` was `'AM'`.
  - The fallback branch attempted:
    ```python
    hour_val = lang.parse_number_tokens(num_tokens)  # Evaluated to 830
    return render_time_safe(hour_val, 0)
    ```
  - `render_time_safe(830, 0)` validated that `0 <= hour <= 23`. Because `830 > 23`, it failed validation and returned the raw unnormalized string `830 AM`.
  - There was no parser logic to unpack single 3-digit (`HMM`) or 4-digit (`HHMM`) strings into hour and minute components.

### 2. Unconditional Lowercasing of Pre-formatted and Numeric Times
- **Files**: [src/indic_itn/entities/time.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/time.py) (lines 39-40, 137) and [src/indic_itn/parsers/time.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/time.py) (lines 55-56, 117)
- **Mechanism**:
  - `numeric_time_pattern` (`^\d{1,2}:\d{2}(?::\d{2})?\s*(?:am|pm|AM|PM)?$`) previously executed `return text.lower()` (or `return entity.text.strip().lower()`). This blindly forced uppercase `8:30 AM` to lowercase `8:30 am`.
  - In addition, the period normalization block unconditionally mapped recognized period markers to `"pm"` or `"am"` in lowercase, overriding original casing for compact and numeric formats.

### 3. Entity Detector Misclassifying Time Range Hyphens as Negative Numbers
- **Files**: [src/indic_itn/core/entity_detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py) (lines 173-181) and [src/indic_itn/detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/detector.py) (lines 166-174)
- **Mechanism**:
  - In time ranges written with a hyphen connector (e.g., `8:30 AM - 9:30 PM`), `IndicEntityDetector._is_binary_subtraction()` checked if `-` was a subtraction operator or a negation prefix.
  - Because `prev_tok` was `AM`, the detector failed to treat the hyphen as binary subtraction or a range connector, causing `- 9` to be parsed as a signed negative number (`-9`). This split the time token sequence and corrupted `9:30 PM`.

---

## 3. Files Changed

### 1. [src/indic_itn/entities/time.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/time.py)
- Modified `numeric_time_pattern` to preserve original timestamp and AM/PM casing instead of unconditionally lowercasing.
- Added compact 3-digit and 4-digit time token extraction (`compact_h`, `compact_m`) with 12/24-hour range validation (`0 <= compact_h <= max_hour` and `0 <= compact_m <= 59`).
- Differentiated spoken number words from numeric/compact expressions (`is_spoken_words = not any(c.isdigit() for c in text)`), preserving uppercase `AM`/`PM` for numeric inputs while maintaining established lowercase `am`/`pm` conventions for spoken inputs (`five thirty PM` -> `5:30 pm`).

### 2. [src/indic_itn/parsers/time.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/time.py)
- Mirrored all improvements from `TimeEntityHandler` for architecture parity:
  - Preserved casing in `numeric_time_pattern`.
  - Added compact 3/4-digit parsing with boundary validation.
  - Preserved `AM`/`PM` casing for numeric/compact times.

### 3. [src/indic_itn/core/entity_detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py)
- In `_is_binary_subtraction()`, added safeguards so that hyphens preceded by `am`/`pm` or followed by a colon `:` or `am`/`pm` are recognized as range connectors rather than negative number prefixes.

### 4. [src/indic_itn/detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/detector.py)
- Added identical time range connector safeguards to `_is_binary_subtraction()` in the legacy entity detector.

### 5. [tests/test_english_itn.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/tests/test_english_itn.py)
- Added test class `TestEnglishTimeRegression` containing 10 comprehensive test methods:
  1. `test_reported_bug_actual_vs_expected`: Verifies `830 AM to 930 PM` -> `8:30 AM to 9:30 PM` across public APIs.
  2. `test_required_behavior_table`: Tests all 10 required table test cases.
  3. `test_single_and_double_digit_hours`: Tests single-digit hours (`130 AM`, `745 PM`, `830 AM`, `930 PM`) and double-digit hours (`1010 AM`, `1115 AM`, `1245 PM`).
  4. `test_minute_values_boundaries`: Tests boundary minutes `00`, `05`, `10`, `30`, and `59` with leading zeroes.
  5. `test_am_pm_capitalization_and_formatting_conventions`: Tests uppercase `AM`/`PM`, lowercase `am`/`pm`, and spoken conventions.
  6. `test_time_ranges_and_connectors`: Tests ranges with `to`, `-`, `from ... to`, and `between ... and`.
  7. `test_times_embedded_in_prose`: Tests compact and colon times in sentences.
  8. `test_non_time_numeric_strings_safeguard`: Tests years (`year 1999`, `in 2024`), order IDs (`order 830`), quantities (`830 books`), phone numbers, postal codes, decimals (`10.10`), and invalid times (`875 AM`, `1999 AM`, `2500 PM`).
  9. `test_time_normalization_idempotency`: Tests that repeated passes produce identical results.
  10. `test_lower_level_time_handlers`: Directly tests `TimeEntityHandler` and `TimeParser` on spans and entities.

---

## 4. Before-and-After Examples

| Input Transcript | Before (Buggy Output) | After (Normalized Output) | Notes |
| :--- | :--- | :--- | :--- |
| `830 AM` | `830 AM` ❌ | `8:30 AM` ✅ | Compact 3-digit hour/minute formatted |
| `930 PM` | `930 PM` ❌ | `9:30 PM` ✅ | Compact 3-digit hour/minute formatted |
| `8:30 AM` | `8:30 am` ❌ | `8:30 AM` ✅ | Colon and uppercase AM preserved |
| `9:30 PM` | `9:30 pm` ❌ | `9:30 PM` ✅ | Colon and uppercase PM preserved |
| `10:10 AM` | `10:10 am` ❌ | `10:10 AM` ✅ | Colon and uppercase AM preserved |
| `12:45 PM` | `12:45 pm` ❌ | `12:45 PM` ✅ | Colon and uppercase PM preserved |
| `8:00 AM` | `8:00 am` ❌ | `8:00 AM` ✅ | Colon and uppercase AM preserved |
| `12:00 PM` | `12:00 pm` ❌ | `12:00 PM` ✅ | Colon and uppercase PM preserved |
| `830 AM to 930 PM` | `830 AM to 930 PM` ❌ | `8:30 AM to 9:30 PM` ✅ | Reported actual-vs-expected bug resolved |
| `The meeting is at 8:30 AM.` | `The meeting is at 8:30 am.` ❌ | `The meeting is at 8:30 AM.` ✅ | Colon, prose punctuation, and AM preserved |
| `8:30 AM - 9:30 PM` | `8:30 am -9 :30 pm` ❌ | `8:30 AM - 9:30 PM` ✅ | Range connector preserved without negative number split |
| `830 AM - 930 PM` | `830 AM -9 30 PM` ❌ | `8:30 AM - 9:30 PM` ✅ | Compact time range with hyphen |
| `805 AM` | `805 AM` ❌ | `8:05 AM` ✅ | Leading zero minute preserved |
| `859 AM` | `859 AM` ❌ | `8:59 AM` ✅ | Boundary minute 59 |
| `1010 AM` | `1010 AM` ❌ | `10:10 AM` ✅ | Double-digit compact hour |
| `five thirty PM` | `5:30 pm` | `5:30 pm` ✅ | Spoken words preserve lowercase convention |
| `order 830` | `order 830` | `order 830` ✅ | Unrelated 3-digit number unchanged |
| `year 1999` | `year 1999` | `year 1999` ✅ | Year unchanged |
| `in 2024` | `in 2024` | `in 2024` ✅ | Year unchanged |
| `830 books were sold` | `830 books were sold` | `830 books were sold` ✅ | Quantities unchanged |
| `value is 10.10` | `value is 10.10` | `value is 10.10` ✅ | Decimal unchanged |
| `875 AM` | `875 AM` | `875 AM` ✅ | Invalid minutes (> 59) safe fallback |
| `1999 AM` | `1999 AM` | `1999 AM` ✅ | Invalid 12-hr hour with AM (> 12) safe fallback |

---

## 5. Safeguards Against False Positives

1. **Explicit Time Evidence Requirement:**
   Compact numbers are only parsed as times if detected as part of a `time` entity candidate accompanied by an explicit time period marker (`AM`, `PM`, `am`, `pm`, etc.). Standalone 3-digit or 4-digit numbers (`830`, `1999`, `2024`) are not tagged as times and remain unchanged.
2. **Strict Hour and Minute Boundary Validation:**
   - Hours are validated against 12-hour maximums (`0 <= compact_h <= 12`) when accompanied by 12-hour period markers (`AM`/`PM`), or 24-hour maximums (`0 <= compact_h <= 23`) otherwise.
   - Minutes must strictly satisfy `0 <= compact_m <= 59`.
   - Any candidate failing these bounds (such as `875 AM` or `1999 AM`) safely falls back to its original raw string.
3. **Protection of Range Connectors and Arithmetic:**
   Hyphens in expressions like `8:30 AM - 9:30 PM` are explicitly guarded against being captured as unary minus operators by checking token context (`prev_lower in ("am", "pm")` or `idx + 2 < len(tokens) and tokens[idx + 2].text in (":", "am", "pm")`).
4. **Preservation of Spoken Formatting Conventions:**
   Spoken time phrases (`five thirty PM`, `ten fifteen AM`) preserve their established lowercase output convention (`5:30 pm`, `10:15 am`), avoiding regressions against existing test expectations.
5. **Strict Idempotency:**
   Normalizing already-normalized strings (e.g., `8:30 AM`, `8:30 AM to 9:30 PM`) produces identical output across any number of normalization passes.

---

## 6. Regression Test Results and Quality-Gate Outputs

### 1. Focused English ITN Tests
```bash
./.venv/bin/pytest tests/test_english_itn.py
```
**Output:**
```
============================= test session starts ==============================
collected 52 items

tests/test_english_itn.py ....................................................   [100%]
================================ tests coverage ================================
TOTAL                                            4425   1942    56%
52 passed in 0.81s
```

### 2. Full Test Suite & Baseline Comparison
```bash
./.venv/bin/pytest
```
- **Pre-change baseline:** 1,150 passed in 29.38s
- **Post-change result:** **1,160 passed in 28.07s** (+10 new regression tests, 0 failures, 0 regressions)

### 3. Static Analysis and Quality Gates
- **`./.venv/bin/ruff check src/ tests/`**:
  ```
  All checks passed!
  ```
- **`./.venv/bin/ruff format --check src/ tests/`**:
  ```
  115 files already formatted
  ```
- **`./.venv/bin/mypy src/`**:
  ```
  Success: no issues found in 63 source files
  ```
- **`git diff --check`**:
  Clean (no whitespace, trailing line, or formatting anomalies; exit code 0).

---

## 7. Final Status

**Status: `READY FOR REVIEW`**
The root causes have been pinpointed and resolved with surgical, targeted fixes in the English time parsing and entity detector pipeline. All required test cases, edge cases, safeguards, and quality gates pass with 100% compliance.
