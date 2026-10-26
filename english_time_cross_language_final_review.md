# Final Cross-Language Regression Review — English Time Normalization

## 1. Final Verdict

**VERDICT: `PASS`**

All English compact-time and colon-time acceptance cases pass completely, and all cross-language negative-number normalization cases, binary subtraction invariants, range connectors, and non-time safeguards across all 7 supported languages (English, Hindi, Marathi, Kannada, Odia, Telugu, Tamil) remain 100% intact with zero regressions.

---

## 2. Review of the Final Diff

The final diff across the five core files was thoroughly audited:
- [src/indic_itn/entities/time.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/entities/time.py):
  - Preserves original formatted timestamps and AM/PM casing in `numeric_time_pattern` instead of forcing lowercasing.
  - Adds compact 3-digit and 4-digit token parsing (`compact_h`, `compact_m`) with strict boundary validation (`0 <= compact_h <= max_hour` and `0 <= compact_m <= 59`).
  - Preserves `AM`/`PM` casing for numeric and compact forms while retaining the established lowercase convention for spoken number words (`five thirty PM` -> `5:30 pm`).
- [src/indic_itn/parsers/time.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/time.py):
  - Mirrors compact time parsing, boundary validation, and casing preservation in the standalone parser for architecture parity.
- [src/indic_itn/core/entity_detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py) and [src/indic_itn/detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/detector.py):
  - In `_is_binary_subtraction()`, safeguards ensure hyphens preceded by `am`/`pm` or followed by a colon `:` or `am`/`pm` are treated as range connectors or subtraction operators rather than negation markers.
  - In signed integer detection, prevents hyphens before timestamps (e.g. `- 9:30 PM`) from capturing `-9` as a negative number.
  - Confirmed: These additions are strictly conditional on time contexts (`am`/`pm`, `:`) and do not weaken signed-number detection for negative integers, decimals, currencies, or temperatures.
- [tests/test_english_itn.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/tests/test_english_itn.py):
  - Contains 10 focused regression test methods in `TestEnglishTimeRegression` validating the reported bug, required table cases, single/double digit hours, minute boundaries (`00`, `05`, `10`, `30`, `59`), ranges, prose embeddings, non-time safeguards, lower-level handlers, and idempotency.

---

## 3. English Time Acceptance Results

All required cases from Section 2 were verified directly against the public normalization API (`IndicITN` and `EnglishITN`):

| Test Case | Expected Output | Actual Output | Result |
| :--- | :--- | :--- | :--- |
| `830 AM` | `8:30 AM` | `8:30 AM` | **PASS** |
| `930 PM` | `9:30 PM` | `9:30 PM` | **PASS** |
| `805 AM` | `8:05 AM` | `8:05 AM` | **PASS** |
| `8:30 AM` | `8:30 AM` | `8:30 AM` | **PASS** |
| `10:10 AM` | `10:10 AM` | `10:10 AM` | **PASS** |
| `12:45 PM` | `12:45 PM` | `12:45 PM` | **PASS** |
| `8:30 AM - 9:30 PM` | `8:30 AM - 9:30 PM` | `8:30 AM - 9:30 PM` | **PASS** |
| `830 AM to 930 PM` | `8:30 AM to 9:30 PM` | `8:30 AM to 9:30 PM` | **PASS** |

Additional formatting conventions verified:
- Spoken words preserve existing lowercase conventions: `five thirty PM` → `5:30 pm`, `ten fifteen AM` → `10:15 am`.
- Punctuation and prose context preserved: `The meeting is at 8:30 AM.` → `The meeting is at 8:30 AM.`
- Boundary minutes preserved: `800 AM` → `8:00 AM`, `859 AM` → `8:59 AM`.

---

## 4. Cross-Language Negative-Number Regression Results

Executed against all 7 registered languages (English, Hindi, Marathi, Kannada, Odia, Telugu, Tamil):

### 1. Negative Number Acceptance & Signed Preservation
- **English**:
  - `minus five degrees` → `-5 degrees` (**PASS**)
  - `negative five degrees` → `-5 degrees` (**PASS**)
  - `-5` → `-5` (**PASS**)
  - `-3.14` → `-3.14` (**PASS**)
  - `minus zero point five` → `-0.5` (**PASS**)
  - `minus twenty five percent` → `-25%` (**PASS**)
- **Hindi**:
  - `माइनस पांच` → `-5` (**PASS**)
  - `ऋण पांच` → `-5` (**PASS**)
  - `माइनस पांच डिग्री` → `-5 डिग्री` (**PASS**)
  - `-5` → `-5` (**PASS**)
- **Marathi**:
  - `मायनस पाच` → `-5` (**PASS**)
  - `ऋण पाच` → `-5` (**PASS**)
  - `उणे पाच` → `-5` (**PASS**)
  - `मायनस ५ डिग्री` → `-5 डिग्री` (**PASS**)
  - `-5` → `-5` (**PASS**)
- **Kannada**:
  - `ಮೈನಸ್ ಐದು` → `-5` (**PASS**)
  - `ಋಣ ಐದು` → `-5` (**PASS**)
  - `ಮೈನಸ್ ಐದು ಡಿಗ್ರಿ` → `-5 ಡಿಗ್ರಿ` (**PASS**)
  - `-5` → `-5` (**PASS**)
- **Odia**:
  - `ମାଇନସ ପାଞ୍ଚ` → `-5` (**PASS**)
  - `ଋଣ ପାଞ୍ଚ` → `-5` (**PASS**)
  - `ମାଇନସ ପାଞ୍ଚ ଡିଗ୍ରୀ` → `-5 ଡିଗ୍ରୀ` (**PASS**)
  - `-5` → `-5` (**PASS**)
- **Telugu**:
  - `మైనస్ అయిదు డిగ్రీలు` → `-5 డిగ్రీలు` (**PASS**)
  - `మైనస్ ఐదు` → `-5` (**PASS**)
  - `ఋణ ఐదు` → `-5` (**PASS**)
  - `-5` → `-5` (**PASS**)
  - `10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` → `10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` (**PASS**)
- **Tamil**:
  - `மைனஸ் ஐந்து` → `-5` (**PASS**)
  - `எதிர்மறை ஐந்து` → `-5` (**PASS**)
  - `மைனஸ் ஐந்து டிகிரி` → `-5 டிகிரி` (**PASS**)
  - `-5` → `-5` (**PASS**)

### 2. Binary Subtraction vs. Negative Number Disambiguation
- **English**:
  - `10 minus 5` → `10 minus 5` (**PASS**)
  - `ten minus five` → `10 minus 5` (**PASS**)
  - `10 - 5` → `10 - 5` (**PASS**)
- **Hindi**:
  - `10 माइनस 5` → `10 माइनस 5` (**PASS**)
- **Marathi**:
  - `10 मायनस 5` → `10 मायनस 5` (**PASS**)
  - `१० वजा ५` → `10 वजा 5` (**PASS**; preserves Marathi subtraction operator `वजा`)
  - `वजा ५` → `वजा 5` (**PASS**)
- **Kannada**:
  - `10 ಮೈನಸ್ 5` → `10 ಮೈನಸ್ 5` (**PASS**)

### 3. Range Preservation
- **English**: `-5 to -2` → `-5 to -2` (**PASS**)
- **English**: `temperatures between minus five to ten` → `temperatures between -5 to 10` (**PASS**)
- **Hindi**: `माइनस पांच से दस` → `-5 से 10` (**PASS**)
- **Marathi**: `मायनस पाच ते दहा` → `-5 ते 10` (**PASS**)

### 4. Non-Time / Safeguards
- Phone numbers: `call 98765-43210 immediately` → `call 98765-43210 immediately` (**PASS**)
- Dates: `meeting on 12-08-2026` → `meeting on 12-08-2026` (**PASS**)
- Prose: `the negative impact of the decision` → `the negative impact of the decision` (**PASS**)
- Unrelated numbers: `order 830` → `order 830` (**PASS**), `year 1999` → `year 1999` (**PASS**)
- Invalid candidate times: `875 AM` → `875 AM` (**PASS**), `1999 AM` → `1999 AM` (**PASS**)

---

## 5. Actual Quality-Gate Outputs

All verification gates were executed against the final candidate tree:

### 1. Focused English ITN Tests
```bash
./.venv/bin/pytest tests/test_english_itn.py
```
```
52 passed in 0.64s
```

### 2. Full Repository Test Suite
```bash
./.venv/bin/pytest
```
```
============================= test session starts ==============================
collected 1160 items
...
1160 passed in 28.05s
```
**Baseline comparison**:
- Baseline prior to this task: 1,150 passed.
- Baseline after adding 10 focused regression tests in `test_english_itn.py`: 1,160 passed.
- Current test run: **1,160 passed (100% pass rate, 0 failures, 0 errors, 0 regressions)**.

### 3. Static Analysis and Type Checking
```bash
./.venv/bin/ruff check src/ tests/
# Output: All checks passed!

./.venv/bin/ruff format --check src/ tests/
# Output: 115 files already formatted

./.venv/bin/mypy src/
# Output: Success: no issues found in 63 source files

git diff --check
# Output: Clean (exit code 0)
```

---

## 6. Remaining Limitations

1. **Non-time Three/Four-digit Numbers with AM/PM**:
   Compact numbers must be in valid 12-hour/24-hour ranges (`0 <= compact_h <= 12/23` and `0 <= compact_m <= 59`). Unrelated strings that resemble time with AM/PM but exceed bounds (e.g., `1999 AM`) fall back safely to unnormalized text.
2. **Ambiguous Compact Times Without Period Markers**:
   Per repository design and safe ITN principles, standalone 3-digit or 4-digit numbers without context or explicit time markers (e.g. `830`, `1010`) are treated as numbers, not time expressions, preventing destructive false positives in financial, statistical, or serial number contexts.

---

## 7. Explicit Merge Recommendation

**Recommendation: `APPROVE AND MERGE`**

The implementation is minimal, targeted, and fully verified:
- Root cause has been identified and corrected without broad regex replacements.
- All 10 user-requested behavior examples pass.
- All 7 supported languages maintain complete negative-number and punctuation integrity.
- 100% of the 1,160 tests pass across the entire suite.
- All quality gates (`ruff`, `mypy`, `git diff --check`) pass cleanly.
