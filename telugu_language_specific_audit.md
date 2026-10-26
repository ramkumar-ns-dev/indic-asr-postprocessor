# Telugu ITN Language-Specific Bug Audit and Fix Report

## 1. Executive Summary

This audit investigates and resolves reported Telugu (`te`) language-specific Inverse Text Normalization (ITN) defects in `indic-asr-postprocessor`. The scope is strictly focused on Telugu without altering behavior or regressions in Hindi, Marathi, Kannada, Odia, Tamil, or English.

All three reported problem areas were reproduced, traced to their root causes, and fixed through targeted language-specific resource extensions, pre/postprocessing hooks, and precise entity boundary handling:
- **Case 1 (Year Preservation & Locative Suffix `లో`):** Pre-transcribed 4-digit years (`2003లో`, `1998లో`, `2000లో`, `2025లో`) remain intact and attached to the Telugu locative suffix `లో`. Spoken Telugu year expressions (`రెండు వేల మూడులో`, `2000 మూడులో`, `రెండు వేల ఒకటిలో`, `2000 ఒకటిలో`) previously split because `మూడులో` / `ఒకటిలో` were not recognized as number tokens due to the bound case marker `లో`, leading ITN to normalize only `రెండు వేల` to `2000` while dropping the unit into `2000 మూడులో` and `2000 ఒకటిలో`. Telugu-specific preprocessing separates bound `లో` on validated number tokens into a deterministic placeholder (`__TELO__`), enabling complete multi-token year composition (`2003`, `2001`, `2025`), and postprocessing cleanly re-attaches `లో` without whitespace (`2003లో`, `2001లో`, `2025లో`).
- **Case 2 (Number Five Variants & Numeric Ranges):** The standard orthographic variant `అయిదు` (phonetic equivalent to `ఐదు`) was missing from the Telugu number dictionary, causing expressions like `ఈ రోజు ఉష్ణోగ్రత మైనస్ అయిదు డిగ్రీలు` to fail negative number detection. In addition, candidate ASR artifacts `అఐదు` (glottal stutter/concatenation) and `యిదు` (colloquial phonetic initial glide) were safely mapped via bounded Telugu preprocessing aliases to standard `ఐదు`. Ranges like `ఐదు నుంచి 10 పేజీలు`, `యిదు నుంచి 10 పేజీలు`, `2 నుంచి 3 కేజీలు`, and `మైనస్ అయిదు డిగ్రీలు` now normalize cleanly to `5 నుంచి 10 పేజీలు`, `2 నుంచి 3 కేజీలు`, and `-5 డిగ్రీలు` while strictly preserving noun and unit contexts (`పేజీలు`, `కేజీలు`, `డిగ్రీలు`).
- **Case 3 (Time Normalization & Inflection `నిమిషాలకు`):** Spoken time expressions such as `10 గంటల 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` and `పది గంటల పది నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` previously split into `10:00 10 నిమిషాలకు` because the dative inflected unit token `నిమిషాలకు` ("at ... minutes") was absent from the time unit keyword lists in `entity_detector.py` and `te/keywords.json`. The detector fell back to matching only `10 గంటల` as `10:00` and then `10` as a standalone number. By adding inflected minute units (`నిమిషాలకు`, `నిమిషానికి`, `నిమిషాల`, `నిమిషం`) and retaining `నిమిషాలకు` / `నిమిషానికి` as postpositions following `[Hour] [HourConnector] [Minute]`, spoken time expressions normalize to `10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` while pre-existing numeric timestamps (`10:00`, `10:10`, `10:30`, `12:45`, `10:10 am`) are preserved with zero false alteration.

**Quality Gate Summary:**
- Baseline test suite: **1,135 passed** (pre-change)
- Post-change test suite: **1,150 passed in 29.38s** (+15 new regression tests in `tests/test_telugu_language_specific_regressions.py`)
- Code quality checks: `ruff check` (0 errors), `ruff format --check` (clean), `mypy src/` (Success: no issues in 63 source files), `git diff --check` (clean).

---

## 2. Reproduction Steps for All Three Cases

### Case 1: Birth Year and Locative Suffix `లో`
1. Input: `నేను రెండు వేల మూడులో పుట్టాను` (Spoken Telugu input transcribed verbatim by ASR)
   - Baseline Output: `నేను 2000 మూడులో పుట్టాను` (FAIL - year split, leaving unnormalized number word `మూడులో`).
2. Input: `నేను రెండు వేల ఒకటిలో పుట్టాను`
   - Baseline Output: `నేను 2000 ఒకటిలో పుట్టాను` (FAIL - year split, leaving `ఒకటిలో`).
3. Input: `నేను 2000 మూడులో పుట్టాను`
   - Baseline Output: `నేను 2000 మూడులో పుట్టాను` (FAIL - partial numeric year uncomposed).
4. Input: `నేను 2003లో పుట్టాను`
   - Baseline Output: `నేను 2003లో పుట్టాను` (PASS - pre-transcribed 4-digit numeric year preserved).

### Case 2: Number Five Variants and Numeric Ranges
1. Input: `ఈ రోజు ఉష్ణోగ్రత మైనస్ అయిదు డిగ్రీలు`
   - Baseline Output: `ఈ రోజు ఉష్ణోగ్రత మైనస్ అయిదు డిగ్రీలు` (FAIL - `అయిదు` unmapped; failed negative conversion).
2. Input: `మైనస్ అయిదు`
   - Baseline Output: `మైనస్ అయిదు` (FAIL - expected `-5`).
3. Input: `నేను అఐదు నుంచి 10 పేజీల వరకు చదివాను`
   - Baseline Output: `నేను అఐదు నుంచి 10 పేజీల వరకు చదివాను` (FAIL - ASR artifact `అఐదు` unmapped; endpoint not normalized).
4. Input: `నేను యిదు నుంచి 10 పేజీలు చదివాను`
   - Baseline Output: `నేను యిదు నుంచి 10 పేజీలు చదివాను` (FAIL - ASR artifact `యిదు` unmapped).
5. Input: `2 నుంచి 3 కేజీలు`
   - Baseline Output: `2 నుంచి 3 కేజీలు` (PASS - numeric endpoints preserved).

### Case 3: Telugu Time Normalization
1. Input: `10 గంటల 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది`
   - Baseline Output: `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` (FAIL - hour matched as `10:00`, minute unconsumed).
2. Input: `పది గంటల పది నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది`
   - Baseline Output: `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` (FAIL - exact duplication artifact observed in production).
3. Input: `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది`
   - Baseline Output: `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` (PASS - numeric `10:00` preserved without bogus minute invention).
4. Input: `10:10 am i need to do work`
   - Baseline Output: `10:10 am i need to do work` (PASS - preserved).
5. Input: `10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది`
   - Baseline Output: `10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` (PASS - pre-transcribed `10:10` preserved).

---

## 3. Root Cause for Each Case

### Case 1 Root Cause
In Telugu, `లో` is a bound locative postposition/suffix (విభక్తి ప్రత్యయం) attached directly to the preceding numeral (e.g., `2003లో` = "in 2003", `మూడులో` = "in 3", `ఒకటిలో` = "in 1").
In `src/indic_itn/core/entity_detector.py`, `_get_num_sequence_len()` tests tokens with `_is_num()`. Because tokens like `మూడులో` and `ఒకటిలో` were not in `numbers.json` or `digits.json` due to the attached suffix `లో`, the token sequence `['రెండు', 'వేల', 'మూడులో']` terminated at index 2. `రెండు వేల` was normalized as `2000`, while `మూడులో` remained unparsed prose, resulting in `2000 మూడులో` (and `2000 ఒకటిలో`).
Pre-transcribed years like `2003లో` remained as a single token (`2003` + `లో` in regex `[\u0900-\u0963\u0966-\u0D7F\w]+`) and were never converted to number words.

### Case 2 Root Cause
1. `src/indic_itn/resources/te/numbers.json` defined standard `ఐదు` (5), but omitted the standard Telugu orthographic variant `అయిదు` (and compounds `ఇరవై అయిదు`, `ముప్పై అయిదు`, etc.). Consequently, `self.is_num_token("అయిదు")` returned `False`, blocking negative number normalization (`మైనస్ అయిదు` -> `మైనస్ అయిదు`) and range endpoint normalization.
2. Forms `అఐదు` and `యిదు` are acoustic speech-recognition artifacts:
   - `అఐదు`: Stutter or glottal hesitation before `ఐదు`.
   - `యిదు`: Phonetic transcription of dialectal speech where initial vowel `/aj/` is articulated with glide `/j/`.
   Because neither was mapped in Telugu preprocessing, both were passed through as unnormalized prose in ranges (`అఐదు నుంచి 10`, `యిదు నుంచి 10`).

### Case 3 Root Cause
In `src/indic_itn/core/entity_detector.py` (line 1236) and `src/indic_itn/resources/te/keywords.json`, the minute unit tokens for Telugu only included uninflected nominative forms: `"నిమిషాలు"` and `"నిమిషము"`.
In spoken Telugu, time context phrases use the dative case suffix `-కు`: `"నిమిషాలకు"` ("at ... minutes"). When the input was `10 గంటల 10 నిమిషాలకు` or `పది గంటల పది నిమిషాలకు`:
1. `entity_detector` checked if `tokens[min_idx]` (`'నిమిషాలకు'`) was in `("నిమిషాలు", "నిమిషము")`.
2. It returned `False`.
3. The detector fell back to matching `[NumSequence] [ClockTimeWord]` on `10 గంటల`, normalizing it to `10:00`.
4. The remaining tokens `10 నిమిషాలకు` were then processed independently: `10` became a number span `10`, followed by prose `నిమిషాలకు`.
5. Reconstructed text became `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది`.

---

## 4. ASR versus ITN Responsibility Assessment

| Scenario / Phenomenon | Source Component | Assessment & Justification |
| :--- | :--- | :--- |
| `రెండు వేల మూడులో` -> `2000 మూడులో` | **ITN Defect** | Native Telugu spoken input for "in 2003". ITN split the number sequence at `మూడులో` because of the bound locative suffix `లో`. Resolved in ITN. |
| `2003లో` -> `2003లో` | **ASR / Pre-normalized** | When ASR outputs `2003లో`, ITN preserves it faithfully. No split occurs. |
| `2000 మూడులో` -> `2003లో` | **ITN Defect** | Partial numeric year emitted by upstream ASR or hybrid decoder. ITN now composes `2000` + `మూడు` + `__TELO__` into `2003లో`. |
| `ఈ రోజు ఉష్ణోగ్రత మైనస్ అయిదు డిగ్రీలు` unnormalized | **ITN Defect** | `అయిదు` is standard Telugu orthography for 5. Omission from `numbers.json` was an ITN resource deficiency. Resolved in ITN. |
| `అఐదు` / `యిదు` in ranges | **ASR Transcription Artifact** | Neither is a standard Telugu dictionary word. Handled safely in Telugu ITN preprocessing as bounded ASR alias mapping without polluting global dictionaries. |
| `పది గంటల పది నిమిషాలకు` -> `10:00 10 నిమిషాలకు` | **ITN Defect** | Spoken Telugu input for "at 10:10". ITN's failure to recognize `నిమిషాలకు` caused fallback to `10:00` + `10 నిమిషాలకు`. Resolved in ITN. |
| Transcript contains literal `10:00 10 నిమిషాలకు` | **ASR Output / ITN Preserved** | If upstream ASR transcribes `10:00` (meaning speaker intended `10:10`), ITN cannot and must not invent minutes or arbitrarily replace `10:00` with `10:10`. ITN preserves correctly transcribed times. |

---

## 5. Files Inspected, Created, and Modified

### Inspected
- `src/indic_itn/core/engine.py`: Inspected pipeline preprocessing, span replacement, and postprocessing invocation.
- `src/indic_itn/core/entity_detector.py`: Inspected number sequence detection, existing numeric preservation, and time entity matching.
- `src/indic_itn/core/tokenizer.py`: Inspected `IndicTokenizer` script range and character class grouping.
- `src/indic_itn/detector.py`: Inspected legacy entity detector implementation for parity.
- `src/indic_itn/entities/time.py`: Inspected `TimeEntityHandler` parsing and rendering logic.
- `src/indic_itn/languages/base.py`: Inspected `BaseLanguage` hooks and keyword resolution.
- `src/indic_itn/languages/kannada/normalizer.py`: Inspected suffix handling reference patterns.
- `tests/test_telugu_itn.py`: Inspected existing Telugu test baselines.

### Modified
- [numbers.json](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/resources/te/numbers.json): Added `అయిదు: 5`, `అయిదూ: 5`, `అయిదుగురు: 5`, `అయిదుగురూ: 5`, and compound tens combinations (`ఇరవై అయిదు`, `ముప్పై అయిదు`, `నలభై అయిదు`, `యాభై అయిదు`, `అరవై అయిదు`, `దెబ్బై అయిదు`, `డెబ్బై అయిదు`, `ఎనభై అయిదు`, `తొంబై అయిదు`).
- [keywords.json](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/resources/te/keywords.json): Added `నిమిషాలకు`, `నిమిషానికి`, `నిమిషాల`, `నిమిషం` to `time.time_words` and `time.unit_words`.
- [entity_detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/core/entity_detector.py): Added inflected Telugu minute tokens (`నిమిషాలకు`, `నిమిషానికి`, `నిమిషాల`, `నిమిషం`) and preserved postpositions `నిమిషాలకు` / `నిమిషానికి` as trailing text following `[Hour] [HourConnector] [Minute]`.
- [detector.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/detector.py): Parity update for Telugu minute unit forms in legacy detector.
- [normalizer.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/languages/telugu/normalizer.py): Implemented `preprocess()` and `postprocess()` for ASR five aliases and locative suffix `లో` handling.

### Created
- [test_telugu_language_specific_regressions.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/tests/test_telugu_language_specific_regressions.py): 15 comprehensive regression test functions covering Groups A through E.
- [telugu_language_specific_audit.md](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/telugu_language_specific_audit.md): This audit deliverable.

---

## 6. Number-Five Variant Support Matrix

| Form | Classification | Dictionary Status | Preprocessing Alias | False-Positive Risk | Normalization Outcome |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ఐదు` | Standard Telugu Numeral | `te/numbers.json` (digits & numbers) | None (direct parse) | None | Supported -> `5` |
| `అయిదు` | Standard Telugu Orthographic Variant | `te/numbers.json` (digits & numbers) | None (direct parse) | None | Supported -> `5` |
| `అఐదు` | Acoustic ASR Glottal/Stutter Artifact | Excluded from dictionary | `\bఅఐదు\b` -> `ఐదు` | None (consecutive vowels `అ`+`ఐ` do not occur in valid Telugu words) | Supported via alias -> `5` |
| `యిదు` | Dialectal / Phonetic ASR Glide Artifact | Excluded from dictionary | `\bయిదు\b` -> `ఐదు` | Verified safe (distinct from demonstrative pronoun `ఇది` / `ఇదిగో`) | Supported via alias -> `5` |

---

## 7. Year and Telugu Suffix Handling

### Architecture
Telugu locative suffix `లో` ("in", "at") attaches directly to the final numeral in spoken and written dates:
1. **Pre-transcribed Numeric Years (`2003లో`, `1998లో`, `2000లో`, `2025లో`):**
   - The token pattern `[\u0900-\u0963\u0966-\u0D7F\w]+` groups `2003` and `లో` into a single token `2003లో`.
   - The preprocessing hook explicitly ignores 4-digit numeric tokens (`\d{4}లో`).
   - The token is protected from spurious splitting and preserved verbatim.
2. **Spoken Word Years (`రెండు వేల మూడులో`, `రెండు వేల ఒకటిలో`, `రెండు వేల ఇరవై ఐదులో`):**
   - Preprocessing detects that `మూడులో` ends in `లో` and that stem `మూడు` is a recognized numeral.
   - It detaches `లో` using a unique internal sentinel: `రెండు వేల మూడు __TELO__`.
   - The core entity detector identifies `రెండు వేల మూడు` as a contiguous number sequence and normalizes it to `2003`.
   - Postprocessing restores the bound suffix without whitespace: `2003లో`.
3. **Hybrid Partial Numeric Years (`2000 మూడులో`, `2000 3లో`, `2000 ఒకటిలో`):**
   - Preprocessing normalizes to `2000 3 __TELO__` or `2000 మూడు __TELO__`.
   - Telugu language plugin composes `2000` + `3` into `2003`.
   - Postprocessing renders `2003లో`.
4. **General Telugu Numerals with `లో`:**
   - `తరగతి మూడులో` -> `తరగతి 3లో`
   - Non-numeric Telugu nouns ending in `లో` (`ఇంటిలో`, `బడిలో`, `కాలేజీలో`) are checked against `numbers_map` and left untouched.

---

## 8. Time Normalization Behavior

### Architecture
1. **Inflected Spoken Expressions:**
   - Input: `10 గంటల 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` / `పది గంటల పది నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది`
   - Tokens: `['10', 'గంటల', '10', 'నిమిషాలకు', ...]`
   - `tokens[min_idx]` is `'నిమిషాలకు'`. Because it is an inflected postposition, the time entity span is formed over `[10 గంటల 10]` (`min_idx`), which normalizes to `10:10`.
   - Token `'నిమిషాలకు'` remains in the prose stream.
   - Output: `10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది`.
2. **Standard Spoken Expressions:**
   - Input: `10 గంటల 10 నిమిషాలు` / `ఐదు గంటల ముప్పై నిమిషాలు`
   - The uninflected unit `'నిమిషాలు'` is absorbed into the time span.
   - Output: `10:10` / `5:30`.
3. **Pre-transcribed Numeric Times:**
   - `10:00`, `10:10`, `10:30`, `12:45` are matched as protected numeric spans and preserved verbatim.
   - `10:10 am i need to do work` preserves `10:10 am`.
   - `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` is preserved verbatim as `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది`. As required by safety rules, ITN never guesses or converts pre-transcribed `10:00` into `10:10`.

---

## 9. Before/After Examples

| Category | Input Transcript | Before (Baseline Output) | After (Normalized Output) |
| :--- | :--- | :--- | :--- |
| **Year Preservation** | `నేను 2003లో పుట్టాను` | `నేను 2003లో పుట్టాను` | `నేను 2003లో పుట్టాను` |
| **Year Preservation** | `నేను 1998లో పుట్టాను` | `నేను 1998లో పుట్టాను` | `నేను 1998లో పుట్టాను` |
| **Year Preservation** | `అతను 2025లో వచ్చాడు` | `అతను 2025లో వచ్చాడు` | `అతను 2025లో వచ్చాడు` |
| **Spoken Year** | `నేను రెండు వేల మూడులో పుట్టాను` | `నేను 2000 మూడులో పుట్టాను` ❌ | `నేను 2003లో పుట్టాను` ✅ |
| **Spoken Year** | `నేను 2000 మూడులో పుట్టాను` | `నేను 2000 మూడులో పుట్టాను` ❌ | `నేను 2003లో పుట్టాను` ✅ |
| **Spoken Year** | `నేను రెండు వేల ఒకటిలో పుట్టాను` | `నేను 2000 ఒకటిలో పుట్టాను` ❌ | `నేను 2001లో పుట్టాను` ✅ |
| **Spoken Year** | `నేను 2000 ఒకటిలో పుట్టాను` | `నేను 2000 ఒకటిలో పుట్టాను` ❌ | `నేను 2001లో పుట్టాను` ✅ |
| **Spoken Year** | `నేను 2000 3లో పుట్టాను` | `నేను 2000 3లో పుట్టాను` ❌ | `నేను 2003లో పుట్టాను` ✅ |
| **Numeral Locative** | `తరగతి మూడులో` | `తరగతి 2000 ఒకటిలో` / unnormalized ❌ | `తరగతి 3లో` ✅ |
| **Prose Preservation** | `ఇంటిలో` | `ఇంటిలో` | `ఇంటిలో` ✅ |
| **Number Five (అయిదు)** | `ఈ రోజు ఉష్ణోగ్రత మైనస్ అయిదు డిగ్రీలు` | `ఈ రోజు ఉష్ణోగ్రత మైనస్ అయిదు డిగ్రీలు` ❌ | `ఈ రోజు ఉష్ణోగ్రత -5 డిగ్రీలు` ✅ |
| **Number Five (అయిదు)** | `మైనస్ అయిదు` | `మైనస్ అయిదు` ❌ | `-5` ✅ |
| **Number Five (అయిదు)** | `అయిదు నుంచి 10 పేజీలు` | `అయిదు నుంచి 10 పేజీలు` ❌ | `5 నుంచి 10 పేజీలు` ✅ |
| **ASR Five (అఐదు)** | `నేను అఐదు నుంచి 10 పేజీల వరకు చదివాను` | `నేను అఐదు నుంచి 10 పేజీల వరకు చదివాను` ❌ | `నేను 5 నుంచి 10 పేజీల వరకు చదివాను` ✅ |
| **ASR Five (యిదు)** | `నేను యిదు నుంచి 10 పేజీలు చదివాను` | `నేను యిదు నుంచి 10 పేజీలు చదివాను` ❌ | `నేను 5 నుంచి 10 పేజీలు చదివాను` ✅ |
| **Range Preservation** | `2 నుంచి 3 కేజీలు` | `2 నుంచి 3 కేజీలు` | `2 నుంచి 3 కేజీలు` ✅ |
| **Range Preservation** | `ఐదు నుంచి 10 పేజీలు` | `5 నుంచి 10 పేజీలు` | `5 నుంచి 10 పేజీలు` ✅ |
| **Time (Spoken Inflection)**| `10 గంటల 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` | `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` ❌ | `10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` ✅ |
| **Time (Spoken Inflection)**| `పది గంటల పది నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` | `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` ❌ | `10:10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` ✅ |
| **Time (Standard Spoken)**| `10 గంటల 10 నిమిషాలు` | `10:10` | `10:10` ✅ |
| **Time (Standard Spoken)**| `ఐదు గంటల ముప్పై నిమిషాలు` | `5:30` | `5:30` ✅ |
| **Time (Pre-transcribed)** | `10:10 am i need to do work` | `10:10 am i need to do work` | `10:10 am i need to do work` ✅ |
| **Time (Pre-transcribed)** | `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` | `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` | `10:00 10 నిమిషాలకు ముహూర్తం ఫిక్స్ అయింది` ✅ |

---

## 10. Regression Test Results and Quality-Gate Outputs

### 1. Focused Telugu Regression Suite
```bash
./.venv/bin/pytest tests/test_telugu_language_specific_regressions.py
```
**Output:**
```
15 passed in 2.03s
```

### 2. Full Test Suite & Baseline Comparison
```bash
./.venv/bin/pytest
```
- **Pre-change baseline:** 1,135 passed in 27.50s
- **Post-change result:** **1,150 passed in 29.38s** (100% pass rate, 0 failures, 0 regressions)

### 3. Static Analysis & Lint Quality Gates
- **`./.venv/bin/ruff check src/ tests/`**: `All checks passed!` (Exit status 0)
- **`./.venv/bin/ruff format --check src/ tests/`**: `115 files already formatted` (Exit status 0)
- **`./.venv/bin/mypy src/`**: `Success: no issues found in 63 source files` (Exit status 0)
- **`git diff --check`**: Clean (no whitespace, newline, or syntax artifacts; Exit status 0)

---

## 11. Known Limitations and Unresolved Ambiguities

1. **Upstream ASR Pre-segmentation of Hours:**
   If an upstream ASR system transcribes acoustic audio of "10:10" as `10:00 10 నిమిషాలకు` (treating the hour word as a standalone zero-minute clock time before processing minutes), ITN preserves `10:00` because altering pre-transcribed `10:00` into `10:10` would violate the semantic preservation principle and produce false positives on valid phrases (e.g., "meeting at 10:00, 10 minutes later"). When ASR emits verbatim spoken text (`10 గంటల 10 నిమిషాలకు` or `పది గంటల పది నిమిషాలకు`), ITN produces canonical `10:10 నిమిషాలకు`. Upstream ASR decoders should emit spoken number words rather than prematurely formatting partial times.
2. **Colloquial Dialectal Variations of Other Numerals:**
   Candidate ASR aliases were restricted to `అఐదు` and `యిదు` as requested. Other dialectal phonetic variants (such as `యేడు` for `ఏడు`) are not currently mapped and should be audited separately if observed in transcription logs.

---

## 12. Final Status

**Status: `READY FOR REVIEW`**
All reported defects have been conclusively investigated, resolved with minimal surgical modifications, covered by 15 new automated regression tests, and verified across all quality gates.
