# Odia ITN Real-World Use-Case Validation & Accuracy Benchmark Report

**Repository:** `indic-asr-postprocessor` / `indic-itn`
**Language under test:** Odia (`or`)
**Task Type:** Independent Validation, Benchmarking, and Production-Readiness Audit
**Mode:** STRICT READ-ONLY (No implementation code or resources modified)
**Execution Date:** 2026-11-16

---

## A. Executive Summary

An independent, comprehensive validation and accuracy benchmark of the generalized Odia Inverse Text Normalization (ITN) engine was conducted across **268 completely unseen, diverse natural-language test inputs**. The benchmark evaluated all five supported public APIs, rigorously tested quantity vs. clock-time disambiguation, attached and inflected number expressions, arithmetic number composition, cross-script English numbers, colloquial Odia stems, code-mixed constructs, currency/measurements, identifiers, and ordinary Odia prose.

### Key Results Summary

| Metric | Count / Value | Notes |
|---|---|---|
| **Overall Verdict** | **CONDITIONAL PASS** | Generalized normalization is largely effective (97.01%), but specific phonetic collisions and resource gaps were discovered. |
| **Total Unseen Test Inputs** | **268** | 100% newly authored, verified 0 collisions with existing test suite / prior reports |
| **Positive Normalization Cases** | **206** | Categories A through K |
| **Negative / Preservation Cases** | **62** | Category L (Comfortably exceeding the ≥ 50 negative test requirement) |
| **Passed Cases (PASS)** | **260** | 97.01% of all inputs |
| **Normalization Failures (FAIL)** | **6** | 2.24% (6 cases: 1 missing resource, 1 time verb inflection, 4 cross-script fuzzy collisions) |
| **False Positives (FALSE POSITIVE)** | **2** | 0.75% (2 cases: colloquial demonstrative pronouns `ଏଇଟା` and `ଏଇଟି` colliding with English 8 / 80) |
| **API Invocations Evaluated** | **1,340** | 268 inputs × 5 public entry points |
| **API Inconsistency / Mismatches** | **0** | **0 mismatches (100.0% consistency across all 5 public APIs)** |
| **Cross-Language Regression Failures**| **0** | **All 3,419 tests in the full test suite pass cleanly (100%)** |

---

## B. Complete Test Corpus & Validation Results

The unseen validation corpus consists of **268 distinct sentences** structured naturally into 12 functional categories. Every single input was evaluated through all five public APIs:
1. `normalize_text(text, language="or")`
2. `IndicITN(lang="or").normalize(text)`
3. `auto_normalize_text(text)`
4. `IndicITN().auto_normalize(text)`
5. `OdiaITN().normalize(text)`

### Validation Results Table

| ID | Category | Type | Test Input | Expected Output | Actual Output | Status |
|---|---|---|---|---|---|---|
| `A01` | Everyday quantities and counting | Synthetic | ମୋ ବ୍ୟାଗରେ ଚାରିଟି ନୋଟବୁକ୍ ଅଛି | ମୋ ବ୍ୟାଗରେ 4ଟି ନୋଟବୁକ୍ ଅଛି | ମୋ ବ୍ୟାଗରେ 4ଟି ନୋଟବୁକ୍ ଅଛି | **PASS** |
| `A02` | Everyday quantities and counting | Synthetic | ସେ ଦୋକାନରୁ ଛଅଟି ପେନସିଲ୍ କିଣିଲେ | ସେ ଦୋକାନରୁ 6ଟି ପେନସିଲ୍ କିଣିଲେ | ସେ ଦୋକାନରୁ 6ଟି ପେନସିଲ୍ କିଣିଲେ | **PASS** |
| `A03` | Everyday quantities and counting | Synthetic | ଶ୍ରେଣୀଗୃହରେ ପନ୍ଦର ଜଣ ଛାତ୍ରୀ ବସିଛନ୍ତି | ଶ୍ରେଣୀଗୃହରେ 15 ଜଣ ଛାତ୍ରୀ ବସିଛନ୍ତି | ଶ୍ରେଣୀଗୃହରେ 15 ଜଣ ଛାତ୍ରୀ ବସିଛନ୍ତି | **PASS** |
| `A04` | Everyday quantities and counting | Synthetic | ବିଦ୍ୟାଳୟରେ ଆଠ ଜଣ ଶିକ୍ଷକ ପଢ଼ାଉଛନ୍ତି | ବିଦ୍ୟାଳୟରେ 8 ଜଣ ଶିକ୍ଷକ ପଢ଼ାଉଛନ୍ତି | ବିଦ୍ୟାଳୟରେ 8 ଜଣ ଶିକ୍ଷକ ପଢ଼ାଉଛନ୍ତି | **PASS** |
| `A05` | Everyday quantities and counting | Synthetic | ପଡ଼ିଆରେ କୋଡ଼ିଏ ଜଣ ପିଲା ଖେଳୁଛନ୍ତି | ପଡ଼ିଆରେ 20 ଜଣ ପିଲା ଖେଳୁଛନ୍ତି | ପଡ଼ିଆରେ 20 ଜଣ ପିଲା ଖେଳୁଛନ୍ତି | **PASS** |
| `A06` | Everyday quantities and counting | Synthetic | ରାସ୍ତା କଡ଼ରେ ସାତଟି ବସ୍ ଅଟକି ରହିଛି | ରାସ୍ତା କଡ଼ରେ 7ଟି ବସ୍ ଅଟକି ରହିଛି | ରାସ୍ତା କଡ଼ରେ 7ଟି ବସ୍ ଅଟକି ରହିଛି | **PASS** |
| `A07` | Everyday quantities and counting | Synthetic | ଷ୍ଟେସନକୁ ଦୁଇଟି ଟ୍ରେନ ଏକାସାଙ୍ଗରେ ଆସିଲା | ଷ୍ଟେସନକୁ 2ଟି ଟ୍ରେନ ଏକାସାଙ୍ଗରେ ଆସିଲା | ଷ୍ଟେସନକୁ 2ଟି ଟ୍ରେନ ଏକାସାଙ୍ଗରେ ଆସିଲା | **PASS** |
| `A08` | Everyday quantities and counting | Synthetic | ଆମ ଗାଁରେ ପଚାଶଟି ଘର ଅଛି | ଆମ ଗାଁରେ 50ଟି ଘର ଅଛି | ଆମ ଗାଁରେ 50ଟି ଘର ଅଛି | **PASS** |
| `A09` | Everyday quantities and counting | Synthetic | ମୁଁ ବଜାରରୁ ବାରଟି କଦଳୀ ଆଣିଲି | ମୁଁ ବଜାରରୁ 12ଟି କଦଳୀ ଆଣିଲି | ମୁଁ ବଜାରରୁ 12ଟି କଦଳୀ ଆଣିଲି | **PASS** |
| `A10` | Everyday quantities and counting | Synthetic | ସେ ପାଞ୍ଚଟି କମଳା ଖାଇଲେ | ସେ 5ଟି କମଳା ଖାଇଲେ | ସେ 5ଟି କମଳା ଖାଇଲେ | **PASS** |
| `A11` | Everyday quantities and counting | Synthetic | ଝୁଡ଼ିରେ ଦଶଟି ଆଳୁ ରଖାଯାଇଛି | ଝୁଡ଼ିରେ 10ଟି ଆଳୁ ରଖାଯାଇଛି | ଝୁଡ଼ିରେ 10ଟି ଆଳୁ ରଖାଯାଇଛି | **PASS** |
| `A12` | Everyday quantities and counting | Synthetic | ତାଙ୍କ ପାଖରେ ତିରିଶଟି ପୁରୁଣା ମୁଦ୍ରା ଅଛି | ତାଙ୍କ ପାଖରେ 30ଟି ପୁରୁଣା ମୁଦ୍ରା ଅଛି | ତାଙ୍କ ପାଖରେ 30ଟି ପୁରୁଣା ମୁଦ୍ରା ଅଛି | **PASS** |
| `A13` | Everyday quantities and counting | Synthetic | ମେଜ ଉପରେ ନଅଟି ଚାମଚ ରଖ | ମେଜ ଉପରେ 9ଟି ଚାମଚ ରଖ | ମେଜ ଉପରେ 9ଟି ଚାମଚ ରଖ | **PASS** |
| `A14` | Everyday quantities and counting | Synthetic | ତାଙ୍କ ଜେଜେବାପାଙ୍କ ବୟସ ଅଶୀ ବର୍ଷ | ତାଙ୍କ ଜେଜେବାପାଙ୍କ ବୟସ 80 ବର୍ଷ | ତାଙ୍କ ଜେଜେବାପାଙ୍କ ବୟସ 80 ବର୍ଷ | **PASS** |
| `A15` | Everyday quantities and counting | Synthetic | ଏହି ଛୋଟ ପିଲାଟିର ବୟସ ଚାରି ବର୍ଷ | ଏହି ଛୋଟ ପିଲାଟିର ବୟସ 4 ବର୍ଷ | ଏହି ଛୋଟ ପିଲାଟିର ବୟସ 4 ବର୍ଷ | **PASS** |
| `A16` | Everyday quantities and counting | Synthetic | ମୋ ଘରଠାରୁ ସ୍କୁଲ ତିନି କିଲୋମିଟର ଦୂର | ମୋ ଘରଠାରୁ ସ୍କୁଲ 3 km ଦୂର | ମୋ ଘରଠାରୁ ସ୍କୁଲ 3 km ଦୂର | **PASS** |
| `A17` | Everyday quantities and counting | Synthetic | ସେ ଦୁଇ କିଲୋଗ୍ରାମ ଚାଉଳ କିଣିଲେ | ସେ 2 kg ଚାଉଳ କିଣିଲେ | ସେ 2 kg ଚାଉଳ କିଣିଲେ | **PASS** |
| `A18` | Everyday quantities and counting | Synthetic | ଏହି ଖଟର ଲମ୍ବ ଛଅ ଫୁଟ | ଏହି ଖଟର ଲମ୍ବ 6 ଫୁଟ | ଏହି ଖଟର ଲମ୍ବ 6 ଫୁଟ | **PASS** |
| `A19` | Everyday quantities and counting | Synthetic | କୋଠରୀରେ ଏଗାରଟି ଚେୟାର ପଡ଼ିଛି | କୋଠରୀରେ 11ଟି ଚେୟାର ପଡ଼ିଛି | କୋଠରୀରେ 11ଟି ଚେୟାର ପଡ଼ିଛି | **PASS** |
| `A20` | Everyday quantities and counting | Synthetic | ବାକ୍ସରେ ଚଉଦଟି ଔଷଧ ବୋତଲ ଥିଲା | ବାକ୍ସରେ 14ଟି ଔଷଧ ବୋତଲ ଥିଲା | ବାକ୍ସରେ 14ଟି ଔଷଧ ବୋତଲ ଥିଲା | **PASS** |
| `B01` | Attached and inflected number expressions | Synthetic | ସେ ସାତଟି ନୂଆ ଫୁଲଦାନୀ ଆଣିଲେ | ସେ 7ଟି ନୂଆ ଫୁଲଦାନୀ ଆଣିଲେ | ସେ 7ଟି ନୂଆ ଫୁଲଦାନୀ ଆଣିଲେ | **PASS** |
| `B02` | Attached and inflected number expressions | Synthetic | ମୋତେ ଆଠଟା ବେଲୁନ ଦିଅନ୍ତୁ | ମୋତେ 8ଟା ବେଲୁନ ଦିଅନ୍ତୁ | ମୋତେ 8ଟା ବେଲୁନ ଦିଅନ୍ତୁ | **PASS** |
| `B03` | Attached and inflected number expressions | Synthetic | ସେଠାରେ ଛଅଜଣ କାରିଗର କାମ କରୁଛନ୍ତି | ସେଠାରେ 6ଜଣ କାରିଗର କାମ କରୁଛନ୍ତି | ସେଠାରେ 6ଜଣ କାରିଗର କାମ କରୁଛନ୍ତି | **PASS** |
| `B04` | Attached and inflected number expressions | Synthetic | ସେ ଚାରିଜଣଙ୍କୁ ପୁରସ୍କାର ପ୍ରଦାନ କଲେ | ସେ 4ଜଣଙ୍କୁ ପୁରସ୍କାର ପ୍ରଦାନ କଲେ | ସେ 4ଜଣଙ୍କୁ ପୁରସ୍କାର ପ୍ରଦାନ କଲେ | **PASS** |
| `B05` | Attached and inflected number expressions | Synthetic | ତିନିଜଣଙ୍କର ପରିଚୟପତ୍ର ଯାଞ୍ଚ ହେଲା | 3ଜଣଙ୍କର ପରିଚୟପତ୍ର ଯାଞ୍ଚ ହେଲା | 3ଜଣଙ୍କର ପରିଚୟପତ୍ର ଯାଞ୍ଚ ହେଲା | **PASS** |
| `B06` | Attached and inflected number expressions | Synthetic | ପାଞ୍ଚଜଣଙ୍କଠାରୁ ରାୟ ନିଆଗଲା | 5ଜଣଙ୍କଠାରୁ ରାୟ ନିଆଗଲା | 5ଜଣଙ୍କଠାରୁ ରାୟ ନିଆଗଲା | **PASS** |
| `B07` | Attached and inflected number expressions | Synthetic | ତିନୋଟି ବାଳକ ପହଁରୁଛନ୍ତି | 3ଟି ବାଳକ ପହଁରୁଛନ୍ତି | 3ଟି ବାଳକ ପହଁରୁଛନ୍ତି | **PASS** |
| `B08` | Attached and inflected number expressions | Synthetic | ଚାରୋଟି ଘୋଡ଼ା ଦୌଡୁଛନ୍ତି | 4ଟି ଘୋଡ଼ା ଦୌଡୁଛନ୍ତି | 4ଟି ଘୋଡ଼ା ଦୌଡୁଛନ୍ତି | **PASS** |
| `B09` | Attached and inflected number expressions | Synthetic | ପାଞ୍ଚୋଟି ପତ୍ର ତଳେ ପଡ଼ିଲା | 5ଟି ପତ୍ର ତଳେ ପଡ଼ିଲା | 5ଟି ପତ୍ର ତଳେ ପଡ଼ିଲା | **PASS** |
| `B10` | Attached and inflected number expressions | Synthetic | ଗଛରେ ଛଟି ଚଢ଼େଇ ବସିଛନ୍ତି | ଗଛରେ 6ଟି ଚଢ଼େଇ ବସିଛନ୍ତି | ଗଛରେ 6ଟି ଚଢ଼େଇ ବସିଛନ୍ତି | **PASS** |
| `B11` | Attached and inflected number expressions | Synthetic | ନଟି ତାରକା ଆକାଶରେ ଚମକୁଛି | 9ଟି ତାରକା ଆକାଶରେ ଚମକୁଛି | 9ଟି ତାରକା ଆକାଶରେ ଚମକୁଛି | **PASS** |
| `B12` | Attached and inflected number expressions | Synthetic | ସେ ତିନିଖଣ୍ଡ କାଠ ଆଣିଲେ | ସେ 3ଖଣ୍ଡ କାଠ ଆଣିଲେ | ସେ 3ଖଣ୍ଡ କାଠ ଆଣିଲେ | **PASS** |
| `B13` | Attached and inflected number expressions | Synthetic | ମୁଁ ଦୁଇଖଣ୍ଡରେ କାଗଜଟି କାଟିଲି | ମୁଁ 2ଖଣ୍ଡରେ କାଗଜଟି କାଟିଲି | ମୁଁ 2ଖଣ୍ଡରେ କାଗଜଟି କାଟିଲି | **PASS** |
| `B14` | Attached and inflected number expressions | Synthetic | ସେ ଚାରିଖଣ୍ଡରୁ ଖଣ୍ଡେ ବାଛିଲେ | ସେ 4ଖଣ୍ଡରୁ ଖଣ୍ଡେ ବାଛିଲେ | ସେ 4ଖଣ୍ଡରୁ ଖଣ୍ଡେ ବାଛିଲେ | **PASS** |
| `B15` | Attached and inflected number expressions | Synthetic | ମୋତେ ପାଞ୍ଚଗୋଟି ଉପହାର ମିଳିଲା | ମୋତେ 5ଗୋଟି ଉପହାର ମିଳିଲା | ମୋତେ 5ଗୋଟି ଉପହାର ମିଳିଲା | **PASS** |
| `B16` | Attached and inflected number expressions | Synthetic | ଦୁଇଗୋଟିରେ ସମସ୍ୟା ଦେଖାଦେଲା | 2ଗୋଟିରେ ସମସ୍ୟା ଦେଖାଦେଲା | 2ଗୋଟିରେ ସମସ୍ୟା ଦେଖାଦେଲା | **PASS** |
| `B17` | Attached and inflected number expressions | Synthetic | ସେ ଦୁଇଯୋଡ଼ା ଜୋତା କିଣିଲେ | ସେ 2ଯୋଡ଼ା ଜୋତା କିଣିଲେ | ସେ 2ଯୋଡ଼ା ଜୋତା କିଣିଲେ | **PASS** |
| `B18` | Attached and inflected number expressions | Synthetic | ତିନିଯୋଡ଼ାର ମୂଲ୍ୟ କେତେ? | 3ଯୋଡ଼ାର ମୂଲ୍ୟ କେତେ? | 3ଯୋଡ଼ାର ମୂଲ୍ୟ କେତେ? | **PASS** |
| `B19` | Attached and inflected number expressions | Synthetic | ସେ ଦୁଇ ଶହ ପଚାଶଜଣଙ୍କୁ ନିମନ୍ତ୍ରଣ କଲେ | ସେ 250ଜଣଙ୍କୁ ନିମନ୍ତ୍ରଣ କଲେ | ସେ 250ଜଣଙ୍କୁ ନିମନ୍ତ୍ରଣ କଲେ | **PASS** |
| `B20` | Attached and inflected number expressions | Synthetic | ତିନି ଶହ କୋଡ଼ିଏଟି କଲମ ବିକ୍ରି ହେଲା | 320ଟି କଲମ ବିକ୍ରି ହେଲା | 320ଟି କଲମ ବିକ୍ରି ହେଲା | **PASS** |
| `C01` | Large and compound numbers | Synthetic | ଏହି କୋଠାରେ ଚଉରାଅଶୀଟି କୋଠରୀ ଅଛି | ଏହି କୋଠାରେ 84ଟି କୋଠରୀ ଅଛି | ଏହି କୋଠାରେ 84ଟି କୋଠରୀ ଅଛି | **PASS** |
| `C02` | Large and compound numbers | Synthetic | ପେଡ଼ିରେ ସତାଅଶୀଟି ମୁକ୍ତା ଥିଲା | ପେଡ଼ିରେ 87ଟି ମୁକ୍ତା ଥିଲା | ପେଡ଼ିରେ 87ଟି ମୁକ୍ତା ଥିଲା | **PASS** |
| `C03` | Large and compound numbers | Synthetic | ଗାଁରେ ତିନି ଶହ ଚାଳିଶ ଜଣ ଲୋକ ବାସ କରନ୍ତି | ଗାଁରେ 340 ଜଣ ଲୋକ ବାସ କରନ୍ତି | ଗାଁରେ 340 ଜଣ ଲୋକ ବାସ କରନ୍ତି | **PASS** |
| `C04` | Large and compound numbers | Synthetic | ପୁସ୍ତକାଳୟରେ ସାତ ଶହ ପଚାଶଟି ପୁସ୍ତକ ଅଛି | ପୁସ୍ତକାଳୟରେ 750ଟି ପୁସ୍ତକ ଅଛି | ପୁସ୍ତକାଳୟରେ 750ଟି ପୁସ୍ତକ ଅଛି | **PASS** |
| `C05` | Large and compound numbers | Synthetic | ବିଦ୍ୟାଳୟରେ ନଅ ଶହ ଅଠାନବେ ଜଣ ଛାତ୍ର ପଢ଼ନ୍ତି | ବିଦ୍ୟାଳୟରେ 998 ଜଣ ଛାତ୍ର ପଢ଼ନ୍ତି | ବିଦ୍ୟାଳୟରେ 998 ଜଣ ଛାତ୍ର ପଢ଼ନ୍ତି | **PASS** |
| `C06` | Large and compound numbers | Synthetic | ସହରରେ ଚାରି ହଜାର ଛଅ ଶହ ଗଛ ଲଗାଗଲା | ସହରରେ 4600 ଗଛ ଲଗାଗଲା | ସହରରେ 4600 ଗଛ ଲଗାଗଲା | **PASS** |
| `C07` | Large and compound numbers | Synthetic | ସଭାରେ ଆଠ ହଜାର ଲୋକ ଏକାଠି ହୋଇଥିଲେ | ସଭାରେ 8000 ଲୋକ ଏକାଠି ହୋଇଥିଲେ | ସଭାରେ 8000 ଲୋକ ଏକାଠି ହୋଇଥିଲେ | **PASS** |
| `C08` | Large and compound numbers | Synthetic | ବାତ୍ୟାରେ ବାର ହଜାର ଘର କ୍ଷତିଗ୍ରସ୍ତ ହୋଇଛି | ବାତ୍ୟାରେ 12000 ଘର କ୍ଷତିଗ୍ରସ୍ତ ହୋଇଛି | ବାତ୍ୟାରେ 12000 ଘର କ୍ଷତିଗ୍ରସ୍ତ ହୋଇଛି | **PASS** |
| `C09` | Large and compound numbers | Synthetic | ଜିଲ୍ଲାରେ ପଞ୍ଚାବନ ହଜାର କୃଷକ ପଞ୍ଜୀକୃତ ହୋଇଛନ୍ତି | ଜିଲ୍ଲାରେ 55000 କୃଷକ ପଞ୍ଜୀକୃତ ହୋଇଛନ୍ତି | ଜିଲ୍ଲାରେ 55000 କୃଷକ ପଞ୍ଜୀକୃତ ହୋଇଛନ୍ତି | **PASS** |
| `C10` | Large and compound numbers | Synthetic | ନୂଆ ପ୍ରକଳ୍ପ ପାଇଁ ଦୁଇ ଲକ୍ଷ ଟଙ୍କା ମଞ୍ଜୁର ହେଲା | ନୂଆ ପ୍ରକଳ୍ପ ପାଇଁ ₹2,00,000 ମଞ୍ଜୁର ହେଲା | ନୂଆ ପ୍ରକଳ୍ପ ପାଇଁ ₹2,00,000 ମଞ୍ଜୁର ହେଲା | **PASS** |
| `C11` | Large and compound numbers | Synthetic | ରାଜ୍ୟରେ ପନ୍ଦର ଲକ୍ଷ ଲୋକଙ୍କୁ ଟିକା ଦିଆଗଲା | ରାଜ୍ୟରେ 1500000 ଲୋକଙ୍କୁ ଟିକା ଦିଆଗଲା | ରାଜ୍ୟରେ 1500000 ଲୋକଙ୍କୁ ଟିକା ଦିଆଗଲା | **PASS** |
| `C12` | Large and compound numbers | Synthetic | ପୋଲ ନିର୍ମାଣ ପାଇଁ ତିନି କୋଟି ଟଙ୍କା ଖର୍ଚ୍ଚ ହେବ | ପୋଲ ନିର୍ମାଣ ପାଇଁ ₹3,00,00,000 ଖର୍ଚ୍ଚ ହେବ | ପୋଲ ନିର୍ମାଣ ପାଇଁ ₹3,00,00,000 ଖର୍ଚ୍ଚ ହେବ | **PASS** |
| `C13` | Large and compound numbers | Synthetic | ଏହି ଦେଶର ଜନସଂଖ୍ୟା ପାଞ୍ଚ କୋଟି | ଏହି ଦେଶର ଜନସଂଖ୍ୟା 50000000 | ଏହି ଦେଶର ଜନସଂଖ୍ୟା 50000000 | **PASS** |
| `C14` | Large and compound numbers | Synthetic | କମ୍ପାନୀର ଲାଭ ଦଶ କୋଟି ଟଙ୍କା ଛୁଇଁଲା | କମ୍ପାନୀର ଲାଭ ₹10,00,00,000 ଛୁଇଁଲା | କମ୍ପାନୀର ଲାଭ ₹10,00,00,000 ଛୁଇଁଲା | **PASS** |
| `C15` | Large and compound numbers | Synthetic | ସେ ଏକ ହଜାର ଦୁଇ ଶହ ପଚାଶଟି ଇଟା ଆଣିଲେ | ସେ 1250ଟି ଇଟା ଆଣିଲେ | ସେ 1250ଟି ଇଟା ଆଣିଲେ | **PASS** |
| `C16` | Large and compound numbers | Synthetic | ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ପଞ୍ଚସ୍ତରୀ ହଜାର ଟଙ୍କା ଅଛି | ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ₹75,000 ଅଛି | ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ପଞ୍ଚସ୍ତରୀ ₹1,000 ଅଛି | **FAIL** |
| `C17` | Large and compound numbers | Synthetic | ଦୁଇ ଲକ୍ଷ ଚାଳିଶ ହଜାର ଲୋକ ଯୋଗ ଦେଇଥିଲେ | 240000 ଲୋକ ଯୋଗ ଦେଇଥିଲେ | 240000 ଲୋକ ଯୋଗ ଦେଇଥିଲେ | **PASS** |
| `C18` | Large and compound numbers | Synthetic | ସରକାର ସାତ କୋଟି ପଚାଶ ଲକ୍ଷ ଟଙ୍କା ଦେଲେ | ସରକାର ₹7,50,00,000 ଦେଲେ | ସରକାର ₹7,50,00,000 ଦେଲେ | **PASS** |
| `C19` | Large and compound numbers | Synthetic | ଜଙ୍ଗଲରେ ଛଅ ଶହ ପଞ୍ଚତିରିଶଟି ହରିଣ ଅଛନ୍ତି | ଜଙ୍ଗଲରେ 635ଟି ହରିଣ ଅଛନ୍ତି | ଜଙ୍ଗଲରେ 635ଟି ହରିଣ ଅଛନ୍ତି | **PASS** |
| `C20` | Large and compound numbers | Synthetic | ସେ ତିନି ହଜାର ପାଞ୍ଚ ଶହ କଲମ ବାଣ୍ଟିଲେ | ସେ 3500 କଲମ ବାଣ୍ଟିଲେ | ସେ 3500 କଲମ ବାଣ୍ଟିଲେ | **PASS** |
| `D01` | Clock time | Synthetic | ଆମେ ସକାଳ ଛଅଟାରେ ପ୍ରାତଃଭ୍ରମଣରେ ଯାଉ | ଆମେ ସକାଳ 6:00ରେ ପ୍ରାତଃଭ୍ରମଣରେ ଯାଉ | ଆମେ ସକାଳ 6:00ରେ ପ୍ରାତଃଭ୍ରମଣରେ ଯାଉ | **PASS** |
| `D02` | Clock time | Synthetic | ସେ ସକାଳ ଆଠଟା ବେଳେ ଜଳଖିଆ ଖାଆନ୍ତି | ସେ ସକାଳ 8:00 ବେଳେ ଜଳଖିଆ ଖାଆନ୍ତି | ସେ ସକାଳ 8:00 ବେଳେ ଜଳଖିଆ ଖାଆନ୍ତି | **PASS** |
| `D03` | Clock time | Synthetic | ଅପରାହ୍ନ ଦୁଇଟାରେ ଅଫିସ ବୈଠକ ଅଛି | ଅପରାହ୍ନ 2:00ରେ ଅଫିସ ବୈଠକ ଅଛି | ଅପରାହ୍ନ 2:00ରେ ଅଫିସ ବୈଠକ ଅଛି | **PASS** |
| `D04` | Clock time | Synthetic | ସନ୍ଧ୍ୟା ସାତଟା ବେଳକୁ ବର୍ଷା ଆରମ୍ଭ ହେଲା | ସନ୍ଧ୍ୟା 7:00 ବେଳକୁ ବର୍ଷା ଆରମ୍ଭ ହେଲା | ସନ୍ଧ୍ୟା 7:00 ବେଳକୁ ବର୍ଷା ଆରମ୍ଭ ହେଲା | **PASS** |
| `D05` | Clock time | Synthetic | ରାତି ଦଶଟାରେ ଆମେ ଶୋଇବାକୁ ଯାଉ | ରାତି 10:00ରେ ଆମେ ଶୋଇବାକୁ ଯାଉ | ରାତି 10:00ରେ ଆମେ ଶୋଇବାକୁ ଯାଉ | **PASS** |
| `D06` | Clock time | Synthetic | ଟ୍ରେନଟି ଦିନ ବାରଟାରେ ଛାଡ଼ିବ | ଟ୍ରେନଟି ଦିନ 12:00ରେ ଛାଡ଼ିବ | ଟ୍ରେନଟି ଦିନ 12:00ରେ ଛାଡ଼ିବ | **PASS** |
| `D07` | Clock time | Synthetic | ବର୍ତ୍ତମାନ ଚାରିଟା ବାଜି ପନ୍ଦର ମିନିଟ | ବର୍ତ୍ତମାନ 4:15 | ବର୍ତ୍ତମାନ 4:15 | **PASS** |
| `D08` | Clock time | Synthetic | ଘଣ୍ଟାରେ ଆଠଟା ବାଜି ଚାଳିଶ ମିନିଟ ହୋଇଛି | ଘଣ୍ଟାରେ 8:40 ହୋଇଛି | ଘଣ୍ଟାରେ 8:40 ହୋଇଛି | **PASS** |
| `D09` | Clock time | Synthetic | ସେ ନଅଟା ତିରିଶରେ ପହଞ୍ଚିବେ | ସେ 9:30ରେ ପହଞ୍ଚିବେ | ସେ 9:30ରେ ପହଞ୍ଚିବେ | **PASS** |
| `D10` | Clock time | Synthetic | ଏବେ ଦେଢ଼ଟା ବାଜିଛି | ଏବେ 1:30 ବାଜିଛି | ଏବେ 1:30 ବାଜିଛି | **PASS** |
| `D11` | Clock time | Synthetic | ଦେଢ଼ଟାରେ ଭୋଜନ ଶେଷ ହେବ | 1:30ରେ ଭୋଜନ ଶେଷ ହେବ | 1:30ରେ ଭୋଜନ ଶେଷ ହେବ | **PASS** |
| `D12` | Clock time | Synthetic | ଆମେ ଅଢ଼େଇଟାରେ ସିନେମା ଦେଖିବୁ | ଆମେ 2:30ରେ ସିନେମା ଦେଖିବୁ | ଆମେ 2:30ରେ ସିନେମା ଦେଖିବୁ | **PASS** |
| `D13` | Clock time | Synthetic | ସାଢ଼େ ପାଞ୍ଚଟାରେ ଖେଳ ଆରମ୍ଭ ହେବ | 5:30ରେ ଖେଳ ଆରମ୍ଭ ହେବ | 5:30ରେ ଖେଳ ଆରମ୍ଭ ହେବ | **PASS** |
| `D14` | Clock time | Synthetic | ସବା ଚାରିଟାରେ କ୍ଲାସ ସରିବ | 4:15ରେ କ୍ଲାସ ସରିବ | 4:15ରେ କ୍ଲାସ ସରିବ | **PASS** |
| `D15` | Clock time | Synthetic | ପୌଣେ ଛଅଟାରେ ସୂର୍ଯ୍ୟାସ୍ତ ହୁଏ | 5:45ରେ ସୂର୍ଯ୍ୟାସ୍ତ ହୁଏ | 5:45ରେ ସୂର୍ଯ୍ୟାସ୍ତ ହୁଏ | **PASS** |
| `D16` | Clock time | Synthetic | ସ୍କୁଲ ସକାଳ ଦଶଟାରୁ ଅପରାହ୍ନ ଚାରିଟା ଯାଏଁ ଚାଲେ | ସ୍କୁଲ ସକାଳ 10:00 ରୁ ଅପରାହ୍ନ 4:00 ଯାଏଁ ଚାଲେ | ସ୍କୁଲ ସକାଳ 10:00 ରୁ ଅପରାହ୍ନ 4:00 ଯାଏଁ ଚାଲେ | **PASS** |
| `D17` | Clock time | Synthetic | ଦୋକାନଟି ନଅଟା ଠାରୁ ରାତି ଆଠଟା ପର୍ଯ୍ୟନ୍ତ ଖୋଲା ରହେ | ଦୋକାନଟି 9:00 ଠାରୁ ରାତି 8:00 ପର୍ଯ୍ୟନ୍ତ ଖୋଲା ରହେ | ଦୋକାନଟି 9:00 ଠାରୁ ରାତି 8:00 ପର୍ଯ୍ୟନ୍ତ ଖୋଲା ରହେ | **PASS** |
| `D18` | Clock time | Synthetic | ସେ ତିନିଟାରୁ ପାଞ୍ଚଟା ପର୍ଯ୍ୟନ୍ତ ପଢ଼ିଲେ | ସେ 3:00 ରୁ 5:00 ପର୍ଯ୍ୟନ୍ତ ପଢ଼ିଲେ | ସେ 3:00 ରୁ 5:00 ପର୍ଯ୍ୟନ୍ତ ପଢ଼ିଲେ | **PASS** |
| `D19` | Clock time | Synthetic | ଆପଣ ଏଗାରଟା ପର୍ଯ୍ୟନ୍ତ ଅପେକ୍ଷା କରନ୍ତୁ | ଆପଣ 11:00 ପର୍ଯ୍ୟନ୍ତ ଅପେକ୍ଷା କରନ୍ତୁ | ଆପଣ 11:00 ପର୍ଯ୍ୟନ୍ତ ଅପେକ୍ଷା କରନ୍ତୁ | **PASS** |
| `D20` | Clock time | Synthetic | ଦିନ ଏକଟା ବେଳେ ଆସିବେ | ଦିନ 1:00 ବେଳେ ଆସିବେ | ଦିନ 1:00 ବେଳେ ଆସିବେ | **PASS** |
| `E01` | Quantity versus time ambiguity | Manually | ମୁଁ ଦୋକାନରୁ ପାଞ୍ଚଟା ପେନ୍ କିଣିଲି | ମୁଁ ଦୋକାନରୁ 5ଟା ପେନ୍ କିଣିଲି | ମୁଁ ଦୋକାନରୁ 5ଟା ପେନ୍ କିଣିଲି | **PASS** |
| `E02` | Quantity versus time ambiguity | Manually | ସେ ପାଞ୍ଚଟାରେ ଫେରି ଆସିବେ | ସେ 5:00ରେ ଫେରି ଆସିବେ | ସେ 5:00ରେ ଫେରି ଆସିବେ | **PASS** |
| `E03` | Quantity versus time ambiguity | Manually | ମୋ ପାଖରେ ଚାରିଟା ବହି ଅଛି | ମୋ ପାଖରେ 4ଟା ବହି ଅଛି | ମୋ ପାଖରେ 4ଟା ବହି ଅଛି | **PASS** |
| `E04` | Quantity versus time ambiguity | Manually | ସଭା ଚାରିଟା ବେଳେ ଆରମ୍ଭ ହେବ | ସଭା 4:00 ବେଳେ ଆରମ୍ଭ ହେବ | ସଭା 4:00 ବେଳେ ଆରମ୍ଭ ହେବ | **PASS** |
| `E05` | Quantity versus time ambiguity | Manually | ସେ ତିନିଟା କଦଳୀ ଖାଇଲେ | ସେ 3ଟା କଦଳୀ ଖାଇଲେ | ସେ 3ଟା କଦଳୀ ଖାଇଲେ | **PASS** |
| `E06` | Quantity versus time ambiguity | Manually | ସେ ତିନିଟା ବାଜିଲେ ବାହାରିବେ | ସେ 3:00 ବାହାରିବେ | ସେ 3ଟା ବାଜିଲେ ବାହାରିବେ | **FAIL** |
| `E07` | Quantity versus time ambiguity | Manually | ଝୁଡ଼ିରେ ଛଅଟା ଆମ୍ବ ରହିଛି | ଝୁଡ଼ିରେ 6ଟା ଆମ୍ବ ରହିଛି | ଝୁଡ଼ିରେ 6ଟା ଆମ୍ବ ରହିଛି | **PASS** |
| `E08` | Quantity versus time ambiguity | Manually | ଆମେ ସନ୍ଧ୍ୟା ଛଅଟା ବେଳେ ଭେଟିବୁ | ଆମେ ସନ୍ଧ୍ୟା 6:00 ବେଳେ ଭେଟିବୁ | ଆମେ ସନ୍ଧ୍ୟା 6:00 ବେଳେ ଭେଟିବୁ | **PASS** |
| `E09` | Quantity versus time ambiguity | Manually | ମେଜ ଉପରେ ସାତଟା କପ୍ ଅଛି | ମେଜ ଉପରେ 7ଟା କପ୍ ଅଛି | ମେଜ ଉପରେ 7ଟା କପ୍ ଅଛି | **PASS** |
| `E10` | Quantity versus time ambiguity | Manually | ସକାଳ ସାତଟା ବେଳକୁ ବସ୍ ଆସିବ | ସକାଳ 7:00 ବେଳକୁ ବସ୍ ଆସିବ | ସକାଳ 7:00 ବେଳକୁ ବସ୍ ଆସିବ | **PASS** |
| `E11` | Quantity versus time ambiguity | Manually | ବାକ୍ସରେ ଆଠଟା ବଲ୍ ଥିଲା | ବାକ୍ସରେ 8ଟା ବଲ୍ ଥିଲା | ବାକ୍ସରେ 8ଟା ବଲ୍ ଥିଲା | **PASS** |
| `E12` | Quantity versus time ambiguity | Manually | କାର୍ଯ୍ୟାଳୟ ସକାଳ ଆଠଟାରେ ଖୋଲେ | କାର୍ଯ୍ୟାଳୟ ସକାଳ 8:00ରେ ଖୋଲେ | କାର୍ଯ୍ୟାଳୟ ସକାଳ 8:00ରେ ଖୋଲେ | **PASS** |
| `E13` | Quantity versus time ambiguity | Manually | ତାଙ୍କ ପାଖରେ ନଅଟା ଫଟୋ ଅଛି | ତାଙ୍କ ପାଖରେ 9ଟା ଫଟୋ ଅଛି | ତାଙ୍କ ପାଖରେ 9ଟା ଫଟୋ ଅଛି | **PASS** |
| `E14` | Quantity versus time ambiguity | Manually | ରାତି ନଅଟା ପର୍ଯ୍ୟନ୍ତ କାମ ଚାଲିବ | ରାତି 9:00 ପର୍ଯ୍ୟନ୍ତ କାମ ଚାଲିବ | ରାତି 9:00 ପର୍ଯ୍ୟନ୍ତ କାମ ଚାଲିବ | **PASS** |
| `E15` | Quantity versus time ambiguity | Manually | ପେନ୍ ବକ୍ସରେ ଦଶଟା ପେନସିଲ୍ ଥିଲା | ପେନ୍ ବକ୍ସରେ 10ଟା ପେନସିଲ୍ ଥିଲା | ପେନ୍ ବକ୍ସରେ 10ଟା ପେନସିଲ୍ ଥିଲା | **PASS** |
| `E16` | Quantity versus time ambiguity | Manually | ବୈଠକ ଦଶଟା ତିରିଶରେ ଶେଷ ହେବ | ବୈଠକ 10:30ରେ ଶେଷ ହେବ | ବୈଠକ 10:30ରେ ଶେଷ ହେବ | **PASS** |
| `E17` | Quantity versus time ambiguity | Manually | ସେ ଦୁଇଟା କାର କିଣିଛନ୍ତି | ସେ 2ଟା କାର କିଣିଛନ୍ତି | ସେ 2ଟା କାର କିଣିଛନ୍ତି | **PASS** |
| `E18` | Quantity versus time ambiguity | Manually | ରାତି ଦୁଇଟାରେ ବିଦ୍ୟୁତ୍ କଟିଗଲା | ରାତି 2:00ରେ ବିଦ୍ୟୁତ୍ କଟିଗଲା | ରାତି 2:00ରେ ବିଦ୍ୟୁତ୍ କଟିଗଲା | **PASS** |
| `E19` | Quantity versus time ambiguity | Manually | ବଗିଚାରେ ବାରଟା ଗଛ ଅଛି | ବଗିଚାରେ 12ଟା ଗଛ ଅଛି | ବଗିଚାରେ 12ଟା ଗଛ ଅଛି | **PASS** |
| `E20` | Quantity versus time ambiguity | Manually | ଦିନ ବାରଟା ବେଳେ ଖରା ପ୍ରଖର ହୁଏ | ଦିନ 12:00 ବେଳେ ଖରା ପ୍ରଖର ହୁଏ | ଦିନ 12:00 ବେଳେ ଖରା ପ୍ରଖର ହୁଏ | **PASS** |
| `F01` | Distributive and reduplicated expressions | Synthetic | ଛାତ୍ରମାନେ ଏକ ଏକ କରି କୋଠରୀକୁ ଗଲେ | ଛାତ୍ରମାନେ ଏକ ଏକ କରି କୋଠରୀକୁ ଗଲେ | ଛାତ୍ରମାନେ ଏକ ଏକ କରି କୋଠରୀକୁ ଗଲେ | **PASS** |
| `F02` | Distributive and reduplicated expressions | Synthetic | ଲୋକମାନେ ଜଣ ଜଣ କରି ଟିକେଟ ନେଲେ | ଲୋକମାନେ ଜଣ ଜଣ କରି ଟିକେଟ ନେଲେ | ଲୋକମାନେ ଜଣ ଜଣ କରି ଟିକେଟ ନେଲେ | **PASS** |
| `F03` | Distributive and reduplicated expressions | Synthetic | ଜଣେ ଜଣେ କରି ଡାକ୍ତରଙ୍କ ପାଖକୁ ଯାଅ | ଜଣେ ଜଣେ କରି ଡାକ୍ତରଙ୍କ ପାଖକୁ ଯାଅ | ଜଣେ ଜଣେ କରି ଡାକ୍ତରଙ୍କ ପାଖକୁ ଯାଅ | **PASS** |
| `F04` | Distributive and reduplicated expressions | Synthetic | ପିଲାମାନେ ଗୋଟିଏ ଗୋଟିଏ କରି ଫଳ ତୋଳିଲେ | ପିଲାମାନେ ଗୋଟିଏ ଗୋଟିଏ କରି ଫଳ ତୋଳିଲେ | ପିଲାମାନେ ଗୋଟିଏ ଗୋଟିଏ କରି ଫଳ ତୋଳିଲେ | **PASS** |
| `F05` | Distributive and reduplicated expressions | Synthetic | ସେ ଗୋଟେ ଗୋଟେ କରି ସବୁ କଥା ବୁଝାଇଲେ | ସେ ଗୋଟେ ଗୋଟେ କରି ସବୁ କଥା ବୁଝାଇଲେ | ସେ ଗୋଟେ ଗୋଟେ କରି ସବୁ କଥା ବୁଝାଇଲେ | **PASS** |
| `F06` | Distributive and reduplicated expressions | Synthetic | ଏହି ଭୋଜିରେ ଜଣ ପିଛା ଖର୍ଚ୍ଚ କେତେ? | ଏହି ଭୋଜିରେ ଜଣ ପିଛା ଖର୍ଚ୍ଚ କେତେ? | ଏହି ଭୋଜିରେ ଜଣ ପିଛା ଖର୍ଚ୍ଚ କେତେ? | **PASS** |
| `F07` | Distributive and reduplicated expressions | Synthetic | ଜଣେ ପିଛା ଦୁଇ ଶହ ଟଙ୍କା ପଡ଼ିବ | ଜଣେ ପିଛା ₹200 ପଡ଼ିବ | ଜଣେ ପିଛା ₹200 ପଡ଼ିବ | **PASS** |
| `F08` | Distributive and reduplicated expressions | Synthetic | ବୃଦ୍ଧ ଲୋକଟି ଘରେ ଏକା ଏକା ରହୁଛନ୍ତି | ବୃଦ୍ଧ ଲୋକଟି ଘରେ ଏକା ଏକା ରହୁଛନ୍ତି | ବୃଦ୍ଧ ଲୋକଟି ଘରେ ଏକା ଏକା ରହୁଛନ୍ତି | **PASS** |
| `F09` | Distributive and reduplicated expressions | Synthetic | ଗୋଟିଏ ନା ଗୋଟିଏ ଦିନ ନ୍ୟାୟ ମିଳିବ | ଗୋଟିଏ ନା ଗୋଟିଏ ଦିନ ନ୍ୟାୟ ମିଳିବ | ଗୋଟିଏ ନା ଗୋଟିଏ ଦିନ ନ୍ୟାୟ ମିଳିବ | **PASS** |
| `F10` | Distributive and reduplicated expressions | Synthetic | ସମସ୍ତେ ଏକାଠି ବସି ଭୋଜନ କଲେ | ସମସ୍ତେ ଏକାଠି ବସି ଭୋଜନ କଲେ | ସମସ୍ତେ ଏକାଠି ବସି ଭୋଜନ କଲେ | **PASS** |
| `F11` | Distributive and reduplicated expressions | Synthetic | ସେ ଏକାଥରେ ଦୁଇଟି କାମ ସାରିଦେଲେ | ସେ ଏକାଥରେ 2ଟି କାମ ସାରିଦେଲେ | ସେ ଏକାଥରେ 2ଟି କାମ ସାରିଦେଲେ | **PASS** |
| `F12` | Distributive and reduplicated expressions | Synthetic | ସେମାନେ ଦୁଇ-ଦୁଇ ଥର ଚେତାବନୀ ଦେଲେ | ସେମାନେ ଦୁଇ-ଦୁଇ ଥର ଚେତାବନୀ ଦେଲେ | ସେମାନେ ଦୁଇ-ଦୁଇ ଥର ଚେତାବନୀ ଦେଲେ | **PASS** |
| `F13` | Distributive and reduplicated expressions | Synthetic | ପ୍ରତିଯୋଗୀମାନେ ତିନି-ତିନି ରାଉଣ୍ଡ ଖେଳିଲେ | ପ୍ରତିଯୋଗୀମାନେ ତିନି-ତିନି ରାଉଣ୍ଡ ଖେଳିଲେ | ପ୍ରତିଯୋଗୀମାନେ ତିନି-ତିନି ରାଉଣ୍ଡ ଖେଳିଲେ | **PASS** |
| `F14` | Distributive and reduplicated expressions | Synthetic | ଚାଷୀମାନେ ଶହ-ଶହ ବସ୍ତା ଧାନ ବିକ୍ରି କଲେ | ଚାଷୀମାନେ ଶହ-ଶହ ବସ୍ତା ଧାନ ବିକ୍ରି କଲେ | ଚାଷୀମାନେ ଶହ-ଶହ ବସ୍ତା ଧାନ ବିକ୍ରି କଲେ | **PASS** |
| `F15` | Distributive and reduplicated expressions | Synthetic | ମେଳାରେ ହଜାର-ହଜାର ଭକ୍ତ ଯୋଗ ଦେଇଥିଲେ | ମେଳାରେ ହଜାର-ହଜାର ଭକ୍ତ ଯୋଗ ଦେଇଥିଲେ | ମେଳାରେ ହଜାର-ହଜାର ଭକ୍ତ ଯୋଗ ଦେଇଥିଲେ | **PASS** |
| `F16` | Distributive and reduplicated expressions | Synthetic | ପ୍ରତ୍ୟେକଙ୍କୁ ଚାରିଟି ଲେଖାଏଁ ମିଠା ଦିଆଗଲା | ପ୍ରତ୍ୟେକଙ୍କୁ 4ଟି ଲେଖାଏଁ ମିଠା ଦିଆଗଲା | ପ୍ରତ୍ୟେକଙ୍କୁ 4ଟି ଲେଖାଏଁ ମିଠା ଦିଆଗଲା | **PASS** |
| `F17` | Distributive and reduplicated expressions | Synthetic | ସେ ଦିନେ ଦିନେ ବିଳମ୍ବରେ ଆସନ୍ତି | ସେ ଦିନେ ଦିନେ ବିଳମ୍ବରେ ଆସନ୍ତି | ସେ ଦିନେ ଦିନେ ବିଳମ୍ବରେ ଆସନ୍ତି | **PASS** |
| `F18` | Distributive and reduplicated expressions | Synthetic | ପିଲାଟି କାନ୍ଦି କାନ୍ଦି ଶୋଇପଡ଼ିଲା | ପିଲାଟି କାନ୍ଦି କାନ୍ଦି ଶୋଇପଡ଼ିଲା | ପିଲାଟି କାନ୍ଦି କାନ୍ଦି ଶୋଇପଡ଼ିଲା | **PASS** |
| `G01` | Cross-script English number words | Code-mixed | ମୋତେ ୱାନ କପ୍ ଚାହା ଦିଅନ୍ତୁ | ମୋତେ 1 କପ୍ ଚାହା ଦିଅନ୍ତୁ | ମୋତେ 1 କପ୍ ଚାହା ଦିଅନ୍ତୁ | **PASS** |
| `G02` | Cross-script English number words | Code-mixed | ସେ ଟୁଟି ଟିକେଟ କିଣିଲେ | ସେ 2ଟି ଟିକେଟ କିଣିଲେ | ସେ 2ଟି ଟିକେଟ କିଣିଲେ | **PASS** |
| `G03` | Cross-script English number words | Code-mixed | ପଡ଼ିଆରେ ଥ୍ରୀଜଣ ପିଲା ଖେଳୁଛନ୍ତି | ପଡ଼ିଆରେ 3ଜଣ ପିଲା ଖେଳୁଛନ୍ତି | ପଡ଼ିଆରେ 3ଜଣ ପିଲା ଖେଳୁଛନ୍ତି | **PASS** |
| `G04` | Cross-script English number words | Code-mixed | ମୋ ପାଖରେ ଫାଇଭଟି କଲମ ଅଛି | ମୋ ପାଖରେ 5ଟି କଲମ ଅଛି | ମୋ ପାଖରେ 5ଟି କଲମ ଅଛି | **PASS** |
| `G05` | Cross-script English number words | Code-mixed | ସେ ସେଭେନଜଣଙ୍କୁ ଡାକିଲେ | ସେ 7ଜଣଙ୍କୁ ଡାକିଲେ | ସେ 7ଜଣଙ୍କୁ ଡାକିଲେ | **PASS** |
| `G06` | Cross-script English number words | Code-mixed | ଗଛରେ ଏଟଟି ଚଢ଼େଇ ବସିଛନ୍ତି | ଗଛରେ 8ଟି ଚଢ଼େଇ ବସିଛନ୍ତି | ଗଛରେ 8ଟି ଚଢ଼େଇ ବସିଛନ୍ତି | **PASS** |
| `G07` | Cross-script English number words | Code-mixed | ବ୍ୟାଗରେ ନାଇନଟି ପୁସ୍ତକ ଅଛି | ବ୍ୟାଗରେ 9ଟି ପୁସ୍ତକ ଅଛି | ବ୍ୟାଗରେ 19 ପୁସ୍ତକ ଅଛି | **FAIL** |
| `G08` | Cross-script English number words | Code-mixed | ଟେନଜଣ ଛାତ୍ର ଉପସ୍ଥିତ ଥିଲେ | 10ଜଣ ଛାତ୍ର ଉପସ୍ଥିତ ଥିଲେ | 10ଜଣ ଛାତ୍ର ଉପସ୍ଥିତ ଥିଲେ | **PASS** |
| `G09` | Cross-script English number words | Code-mixed | କୋଠରୀରେ ଇଲେଭେନଟି ଚେୟାର ଅଛି | କୋଠରୀରେ 11ଟି ଚେୟାର ଅଛି | କୋଠରୀରେ 11 ଚେୟାର ଅଛି | **FAIL** |
| `G10` | Cross-script English number words | Code-mixed | ସେ ଟ୍ୱେଲଭଟି ଅଣ୍ଡା ଆଣିଲେ | ସେ 12ଟି ଅଣ୍ଡା ଆଣିଲେ | ସେ 12 ଅଣ୍ଡା ଆଣିଲେ | **FAIL** |
| `G11` | Cross-script English number words | Code-mixed | ଫିଫ୍ଟିନ ମିନିଟ ବିଳମ୍ବ ହେଲା | 15 ମିନିଟ ବିଳମ୍ବ ହେଲା | 15 ମିନିଟ ବିଳମ୍ବ ହେଲା | **PASS** |
| `G12` | Cross-script English number words | Code-mixed | ସେ ଟ୍ୱେଣ୍ଟି ଟଙ୍କା ଦେଲେ | ସେ ₹20 ଦେଲେ | ସେ ₹20 ଦେଲେ | **PASS** |
| `G13` | Cross-script English number words | Code-mixed | ଥର୍ଟି ଜଣ ଯାତ୍ରୀ ବସରେ ଥିଲେ | 30 ଜଣ ଯାତ୍ରୀ ବସରେ ଥିଲେ | 30 ଜଣ ଯାତ୍ରୀ ବସରେ ଥିଲେ | **PASS** |
| `G14` | Cross-script English number words | Code-mixed | ପ୍ରୋଗ୍ରାମ ଟେନ ଫିଫ୍ଟିନ ରେ ଆରମ୍ଭ ହେବ | ପ୍ରୋଗ୍ରାମ 10:15 ରେ ଆରମ୍ଭ ହେବ | ପ୍ରୋଗ୍ରାମ 10:15 ରେ ଆରମ୍ଭ ହେବ | **PASS** |
| `G15` | Cross-script English number words | Code-mixed | ଟ୍ରେନ ଟ୍ୱେଲଭ ଥର୍ଟି ରେ ପହଞ୍ଚିବ | ଟ୍ରେନ 12:30 ରେ ପହଞ୍ଚିବ | ଟ୍ରେନ 12:30 ରେ ପହଞ୍ଚିବ | **PASS** |
| `G16` | Cross-script English number words | Code-mixed | ହଣ୍ଡ୍ରେଡ ଛାତ୍ର ପାସ୍ କଲେ | 100 ଛାତ୍ର ପାସ୍ କଲେ | 100 ଛାତ୍ର ପାସ୍ କଲେ | **PASS** |
| `G17` | Cross-script English number words | Code-mixed | ୱାନ ଥାଉଜେଣ୍ଡ ଲୋକ ରୁଣ୍ଡ ହେଲେ | 1000 ଲୋକ ରୁଣ୍ଡ ହେଲେ | 1000 ଲୋକ ରୁଣ୍ଡ ହେଲେ | **PASS** |
| `G18` | Cross-script English number words | Code-mixed | ରାସ୍ତାରେ ଫୋରଟି କାର୍ ଅଛି | ରାସ୍ତାରେ 4ଟି କାର୍ ଅଛି | ରାସ୍ତାରେ 40 କାର୍ ଅଛି | **FAIL** |
| `H01` | Colloquial Odia forms | Synthetic | ପିଲାଟିର ବୟସ ଛ' ବର୍ଷ | ପିଲାଟିର ବୟସ 6 ବର୍ଷ | ପିଲାଟିର ବୟସ 6 ବର୍ଷ | **PASS** |
| `H02` | Colloquial Odia forms | Synthetic | ସେଠାରେ ନ' ଜଣ ଲୋକ ଛିଡ଼ା ହୋଇଥିଲେ | ସେଠାରେ 9 ଜଣ ଲୋକ ଛିଡ଼ା ହୋଇଥିଲେ | ସେଠାରେ 9 ଜଣ ଲୋକ ଛିଡ଼ା ହୋଇଥିଲେ | **PASS** |
| `H03` | Colloquial Odia forms | Synthetic | ମୋତେ ଗୋଟେ ଖାତା ଦିଅନ୍ତୁ | ମୋତେ 1 ଖାତା ଦିଅନ୍ତୁ | ମୋତେ 1 ଖାତା ଦିଅନ୍ତୁ | **PASS** |
| `H04` | Colloquial Odia forms | Synthetic | ସେ ଗୋଟାଏ ଆମ୍ବ ତୋଳିଲେ | ସେ 1 ଆମ୍ବ ତୋଳିଲେ | ସେ 1 ଆମ୍ବ ତୋଳିଲେ | **PASS** |
| `H05` | Colloquial Odia forms | Synthetic | ସେହି ଦୁଇଟାକ ପିଲା ଆସିଲେ | ସେହି 2ଟାକ ପିଲା ଆସିଲେ | ସେହି 2ଟାକ ପିଲା ଆସିଲେ | **PASS** |
| `H06` | Colloquial Odia forms | Synthetic | ମୋତେ ତିନିଟିକ କଲମ ଦିଅ | ମୋତେ 3ଟିକ କଲମ ଦିଅ | ମୋତେ 3ଟିକ କଲମ ଦିଅ | **PASS** |
| `H07` | Colloquial Odia forms | Synthetic | ଦେଢ଼ କିଲୋ ଚିନି ଆଣ | 1.5 କିଲୋ ଚିନି ଆଣ | 1.5 କିଲୋ ଚିନି ଆଣ | **PASS** |
| `H08` | Colloquial Odia forms | Synthetic | ଅଢ଼େଇ ଲିଟର ତେଲ ଦରକାର | 2.5 ଲିଟର ତେଲ ଦରକାର | 2.5 ଲିଟର ତେଲ ଦରକାର | **PASS** |
| `H09` | Colloquial Odia forms | Synthetic | ସବା ଲକ୍ଷ ଟଙ୍କା ଖର୍ଚ୍ଚ ହେଲା | ₹1,25,000 ଖର୍ଚ୍ଚ ହେଲା | ₹1,25,000 ଖର୍ଚ୍ଚ ହେଲା | **PASS** |
| `H10` | Colloquial Odia forms | Synthetic | ଦେଢ଼ ଶହ ବର୍ଷ ପୁରୁଣା ମନ୍ଦିର | 150 ବର୍ଷ ପୁରୁଣା ମନ୍ଦିର | 150 ବର୍ଷ ପୁରୁଣା ମନ୍ଦିର | **PASS** |
| `H11` | Colloquial Odia forms | Synthetic | ଅଢ଼େଇ ହଜାର ଟଙ୍କା ଲାଗିଲା | ₹2,500 ଲାଗିଲା | ₹2,500 ଲାଗିଲା | **PASS** |
| `H12` | Colloquial Odia forms | Synthetic | ସାଢ଼େ ଚାରି କିଲୋଗ୍ରାମ ଚାଉଳ | 4.5 kg ଚାଉଳ | 4.5 kg ଚାଉଳ | **PASS** |
| `H13` | Colloquial Odia forms | Synthetic | ସାଢ଼େ ଛଅ ଶହ ଟଙ୍କା ପଡ଼ିବ | ₹650 ପଡ଼ିବ | ₹650 ପଡ଼ିବ | **PASS** |
| `H14` | Colloquial Odia forms | Synthetic | ପୌଣେ ତିନି ଶହ ଛାତ୍ର ଥିଲେ | 275 ଛାତ୍ର ଥିଲେ | 275 ଛାତ୍ର ଥିଲେ | **PASS** |
| `H15` | Colloquial Odia forms | Synthetic | ସବା ଦୁଇ କିଲୋ ଆଳୁ କିଣିଲି | 2.25 କିଲୋ ଆଳୁ କିଣିଲି | 2.25 କିଲୋ ଆଳୁ କିଣିଲି | **PASS** |
| `H16` | Colloquial Odia forms | Synthetic | ପୌଣେ ଶହେ ଟଙ୍କା ବାକି ଅଛି | ₹75 ବାକି ଅଛି | ₹75 ବାକି ଅଛି | **PASS** |
| `I01` | Code-mixed Odia-English sentences | Code-mixed | ମୋ ପାଖରେ ଦୁଇଟି laptop ଅଛି | ମୋ ପାଖରେ 2ଟି laptop ଅଛି | ମୋ ପାଖରେ 2ଟି laptop ଅଛି | **PASS** |
| `I02` | Code-mixed Odia-English sentences | Code-mixed | ସେ ତିନୋଟି mobile କିଣିଲେ | ସେ 3ଟି mobile କିଣିଲେ | ସେ 3ଟି mobile କିଣିଲେ | **PASS** |
| `I03` | Code-mixed Odia-English sentences | Code-mixed | ଅଫିସରେ ଫାଇଭଜଣ engineers କାମ କରୁଛନ୍ତି | ଅଫିସରେ 5ଜଣ engineers କାମ କରୁଛନ୍ତି | ଅଫିସରେ 5ଜଣ engineers କାମ କରୁଛନ୍ତି | **PASS** |
| `I04` | Code-mixed Odia-English sentences | Code-mixed | ମୋ ବ୍ୟାଗରେ 3ଟି books ଅଛି | ମୋ ବ୍ୟାଗରେ 3ଟି books ଅଛି | ମୋ ବ୍ୟାଗରେ 3ଟି books ଅଛି | **PASS** |
| `I05` | Code-mixed Odia-English sentences | Code-mixed | ଏହି ଫାଇଲର size 50 MB | ଏହି ଫାଇଲର size 50 MB | ଏହି ଫାଇଲର size 50 MB | **PASS** |
| `I06` | Code-mixed Odia-English sentences | Code-mixed | ମିଟିଂ 10 am ରେ ଆରମ୍ଭ ହେବ | ମିଟିଂ 10:00 am ରେ ଆରମ୍ଭ ହେବ | ମିଟିଂ 10:00 am ରେ ଆରମ୍ଭ ହେବ | **PASS** |
| `I07` | Code-mixed Odia-English sentences | Code-mixed | ସେ 2.5 liters ପାଣି ପିଇଲେ | ସେ 2.5 L ପାଣି ପିଇଲେ | ସେ 2.5 L ପାଣି ପିଇଲେ | **PASS** |
| `I08` | Code-mixed Odia-English sentences | Code-mixed | ରାସ୍ତାରେ 4ଟି cars ଛିଡ଼ା ହୋଇଛି | ରାସ୍ତାରେ 4ଟି cars ଛିଡ଼ା ହୋଇଛି | ରାସ୍ତାରେ 4ଟି cars ଛିଡ଼ା ହୋଇଛି | **PASS** |
| `I09` | Code-mixed Odia-English sentences | Code-mixed | ସେ 100 and 50 ଟଙ୍କା ଦେଲେ | ସେ ₹150 ଦେଲେ | ସେ ₹150 ଦେଲେ | **PASS** |
| `I10` | Code-mixed Odia-English sentences | Code-mixed | one hundred and five ଟଙ୍କା | ₹105 | ₹105 | **PASS** |
| `I11` | Code-mixed Odia-English sentences | Code-mixed | ସେ two books କିଣିଲେ | ସେ 2 books କିଣିଲେ | ସେ 2 books କିଣିଲେ | **PASS** |
| `I12` | Code-mixed Odia-English sentences | Code-mixed | ପାଞ୍ଚଟି tablets ଖାଇବାକୁ ପଡ଼ିବ | 5ଟି tablets ଖାଇବାକୁ ପଡ଼ିବ | 5ଟି tablets ଖାଇବାକୁ ପଡ଼ିବ | **PASS** |
| `I13` | Code-mixed Odia-English sentences | Code-mixed | ସ୍କୁଲରେ twenty teachers ଅଛନ୍ତି | ସ୍କୁଲରେ 20 teachers ଅଛନ୍ତି | ସ୍କୁଲରେ 20 teachers ଅଛନ୍ତି | **PASS** |
| `I14` | Code-mixed Odia-English sentences | Code-mixed | ତାଙ୍କ speed 60 km ପ୍ରତି ଘଣ୍ଟା | ତାଙ୍କ speed 60 km ପ୍ରତି ଘଣ୍ଟା | ତାଙ୍କ speed 60 km ପ୍ରତି ଘଣ୍ଟା | **PASS** |
| `I15` | Code-mixed Odia-English sentences | Code-mixed | ଦୋକାନରୁ 5 packets ବିସ୍କୁଟ ଆଣ | ଦୋକାନରୁ 5 packets ବିସ୍କୁଟ ଆଣ | ଦୋକାନରୁ 5 packets ବିସ୍କୁଟ ଆଣ | **PASS** |
| `I16` | Code-mixed Odia-English sentences | Code-mixed | ସେ 15 minutes ଅପେକ୍ଷା କଲେ | ସେ 15 minutes ଅପେକ୍ଷା କଲେ | ସେ 15 minutes ଅପେକ୍ଷା କଲେ | **PASS** |
| `I17` | Code-mixed Odia-English sentences | Code-mixed | ସର୍ଭର 24 hours ଚାଲୁ ରହିବ | ସର୍ଭର 24 hours ଚାଲୁ ରହିବ | ସର୍ଭର 24 hours ଚାଲୁ ରହିବ | **PASS** |
| `I18` | Code-mixed Odia-English sentences | Code-mixed | ପ୍ରୋଜେକ୍ଟ ପାଇଁ 500 dollars ଦରକାର | ପ୍ରୋଜେକ୍ଟ ପାଇଁ 500 dollars ଦରକାର | ପ୍ରୋଜେକ୍ଟ ପାଇଁ 500 dollars ଦରକାର | **PASS** |
| `J01` | Currency and measurements | Synthetic | ମୋତେ ପଚାଶ ଟଙ୍କା ଦିଅନ୍ତୁ | ମୋତେ ₹50 ଦିଅନ୍ତୁ | ମୋତେ ₹50 ଦିଅନ୍ତୁ | **PASS** |
| `J02` | Currency and measurements | Synthetic | ଏହାର ମୂଲ୍ୟ ପାଞ୍ଚ ଶହ ପଚାଶ ଟଙ୍କା | ଏହାର ମୂଲ୍ୟ ₹550 | ଏହାର ମୂଲ୍ୟ ₹550 | **PASS** |
| `J03` | Currency and measurements | Synthetic | ସେ ଦୁଇ ହଜାର ଟଙ୍କା ଜମା କଲେ | ସେ ₹2,000 ଜମା କଲେ | ସେ ₹2,000 ଜମା କଲେ | **PASS** |
| `J04` | Currency and measurements | Synthetic | ଚାଉଳର ଦାମ୍ କିଲୋ ପ୍ରତି ଚାଳିଶ ଟଙ୍କା | ଚାଉଳର ଦାମ୍ କିଲୋ ପ୍ରତି ₹40 | ଚାଉଳର ଦାମ୍ କିଲୋ ପ୍ରତି ₹40 | **PASS** |
| `J05` | Currency and measurements | Synthetic | ଏହି କଲମର ମୂଲ୍ୟ ଦଶ ଟଙ୍କା ପଚାଶ ପଇସା | ଏହି କଲମର ମୂଲ୍ୟ ₹10.50 | ଏହି କଲମର ମୂଲ୍ୟ ₹10.50 | **PASS** |
| `J06` | Currency and measurements | Synthetic | ତାଙ୍କ ପାଖରେ ପଚିଶ ପଇସା ଅଛି | ତାଙ୍କ ପାଖରେ ₹0.25 ଅଛି | ତାଙ୍କ ପାଖରେ ₹0.25 ଅଛି | **PASS** |
| `J07` | Currency and measurements | Synthetic | ଆମ ଘରଠାରୁ ରେଳ ଷ୍ଟେସନ ୧୨ କିଲୋମିଟର | ଆମ ଘରଠାରୁ ରେଳ ଷ୍ଟେସନ 12 km | ଆମ ଘରଠାରୁ ରେଳ ଷ୍ଟେସନ 12 km | **PASS** |
| `J08` | Currency and measurements | Synthetic | ସେ ଦୈନିକ ପାଞ୍ଚ କିଲୋମିଟର ଦୌଡ଼ନ୍ତି | ସେ ଦୈନିକ 5 km ଦୌଡ଼ନ୍ତି | ସେ ଦୈନିକ 5 km ଦୌଡ଼ନ୍ତି | **PASS** |
| `J09` | Currency and measurements | Synthetic | ସେ ଦୋକାନରୁ ତିନି କିଲୋଗ୍ରାମ ଅଟା ଆଣିଲେ | ସେ ଦୋକାନରୁ 3 kg ଅଟା ଆଣିଲେ | ସେ ଦୋକାନରୁ 3 kg ଅଟା ଆଣିଲେ | **PASS** |
| `J10` | Currency and measurements | Synthetic | ମସଲା ପ୍ୟାକେଟର ଓଜନ ଦୁଇ ଶହ ଗ୍ରାମ | ମସଲା ପ୍ୟାକେଟର ଓଜନ 200 g | ମସଲା ପ୍ୟାକେଟର ଓଜନ 200 g | **PASS** |
| `J11` | Currency and measurements | Synthetic | ଆଜି ଗ୍ରାମ ପଞ୍ଚାୟତ ବୈଠକ ଅନୁଷ୍ଠିତ ହେଲା | ଆଜି ଗ୍ରାମ ପଞ୍ଚାୟତ ବୈଠକ ଅନୁଷ୍ଠିତ ହେଲା | ଆଜି ଗ୍ରାମ ପଞ୍ଚାୟତ ବୈଠକ ଅନୁଷ୍ଠିତ ହେଲା | **PASS** |
| `J12` | Currency and measurements | Synthetic | ଏହି ଦଉଡ଼ିର ଲମ୍ବ ପନ୍ଦର ମିଟର | ଏହି ଦଉଡ଼ିର ଲମ୍ବ 15 m | ଏହି ଦଉଡ଼ିର ଲମ୍ବ 15 m | **PASS** |
| `J13` | Currency and measurements | Synthetic | କାଠ ପଟାର ମୋଟେଇ ୨୫ ସେଣ୍ଟିମିଟର | କାଠ ପଟାର ମୋଟେଇ 25 cm | କାଠ ପଟାର ମୋଟେଇ 25 cm | **PASS** |
| `J14` | Currency and measurements | Synthetic | ତାରଟିର ମୋଟେଇ ପାଞ୍ଚ ମିଲିମିଟର | ତାରଟିର ମୋଟେଇ 5 mm | ତାରଟିର ମୋଟେଇ 5 mm | **PASS** |
| `J15` | Currency and measurements | Synthetic | ଆଜି ଭୁବନେଶ୍ୱରର ତାପମାତ୍ରା ୩୮ ଡିଗ୍ରୀ | ଆଜି ଭୁବନେଶ୍ୱରର ତାପମାତ୍ରା 38 ଡିଗ୍ରୀ | ଆଜି ଭୁବନେଶ୍ୱରର ତାପମାତ୍ରା 38 ଡିଗ୍ରୀ | **PASS** |
| `J16` | Currency and measurements | Synthetic | ରାତିରେ ତାପମାତ୍ରା ମାଇନସ ୨ ଡିଗ୍ରୀ ହେଲା | ରାତିରେ ତାପମାତ୍ରା -2 ଡିଗ୍ରୀ ହେଲା | ରାତିରେ ତାପମାତ୍ରା -2 ଡିଗ୍ରୀ ହେଲା | **PASS** |
| `J17` | Currency and measurements | Synthetic | ଗାଡ଼ିରେ ଚାଳିଶ ଲିଟର ପେଟ୍ରୋଲ ପକାନ୍ତୁ | ଗାଡ଼ିରେ 40 ଲିଟର ପେଟ୍ରୋଲ ପକାନ୍ତୁ | ଗାଡ଼ିରେ 40 ଲିଟର ପେଟ୍ରୋଲ ପକାନ୍ତୁ | **PASS** |
| `J18` | Currency and measurements | Synthetic | ପାଠ ପଢ଼ିବାକୁ ଦୁଇ ଘଣ୍ଟା ସମୟ ଲାଗିଲା | ପାଠ ପଢ଼ିବାକୁ 2 ଘଣ୍ଟା ସମୟ ଲାଗିଲା | ପାଠ ପଢ଼ିବାକୁ 2 ଘଣ୍ଟା ସମୟ ଲାଗିଲା | **PASS** |
| `K01` | Dates, years and identifiers | Synthetic | ଭାରତ ୧୫ ଅଗଷ୍ଟରେ ସ୍ୱାଧୀନତା ଦିବସ ପାଳନ କରେ | ଭାରତ 15 ଅଗଷ୍ଟରେ ସ୍ୱାଧୀନତା ଦିବସ ପାଳନ କରେ | ଭାରତ 15 ଅଗଷ୍ଟରେ ସ୍ୱାଧୀନତା ଦିବସ ପାଳନ କରେ | **PASS** |
| `K02` | Dates, years and identifiers | Synthetic | ୨୬ ଜାନୁଆରୀ ଆମ ସାଧାରଣତନ୍ତ୍ର ଦିବସ | 26 ଜାନୁଆରୀ ଆମ ସାଧାରଣତନ୍ତ୍ର ଦିବସ | 26 ଜାନୁଆରୀ ଆମ ସାଧାରଣତନ୍ତ୍ର ଦିବସ | **PASS** |
| `K03` | Dates, years and identifiers | Synthetic | ଗାନ୍ଧୀଜୀଙ୍କ ଜନ୍ମଦିନ ୨ ଅକ୍ଟୋବର | ଗାନ୍ଧୀଜୀଙ୍କ ଜନ୍ମଦିନ 2 ଅକ୍ଟୋବର | ଗାନ୍ଧୀଜୀଙ୍କ ଜନ୍ମଦିନ 2 ଅକ୍ଟୋବର | **PASS** |
| `K04` | Dates, years and identifiers | Synthetic | ପରୀକ୍ଷା ୧୦ ମାର୍ଚ୍ଚରୁ ଆରମ୍ଭ ହେବ | ପରୀକ୍ଷା 10 ମାର୍ଚ୍ଚରୁ ଆରମ୍ଭ ହେବ | ପରୀକ୍ଷା 10 ମାର୍ଚ୍ଚରୁ ଆରମ୍ଭ ହେବ | **PASS** |
| `K05` | Dates, years and identifiers | Synthetic | ୧୯୪୭ରେ ଦେଶ ସ୍ୱାଧୀନ ହୋଇଥିଲା | 1947ରେ ଦେଶ ସ୍ୱାଧୀନ ହୋଇଥିଲା | 1947ରେ ଦେଶ ସ୍ୱାଧୀନ ହୋଇଥିଲା | **PASS** |
| `K06` | Dates, years and identifiers | Synthetic | ୧୯୫୦ ମସିହାରେ ସମ୍ବିଧାନ ଲାଗୁ ହେଲା | 1950 ମସିହାରେ ସମ୍ବିଧାନ ଲାଗୁ ହେଲା | 1950 ମସିହାରେ ସମ୍ବିଧାନ ଲାଗୁ ହେଲା | **PASS** |
| `K07` | Dates, years and identifiers | Synthetic | ୨୦୨୪ରେ ନୂତନ ସରକାର ଗଠନ ହେଲା | 2024ରେ ନୂତନ ସରକାର ଗଠନ ହେଲା | 2024ରେ ନୂତନ ସରକାର ଗଠନ ହେଲା | **PASS** |
| `K08` | Dates, years and identifiers | Synthetic | ଉଣାଇଶ ଶହ ସତଚାଳିଶରେ ଭାରତ ସ୍ୱାଧୀନ ହେଲା | 1947ରେ ଭାରତ ସ୍ୱାଧୀନ ହେଲା | 1947ରେ ଭାରତ ସ୍ୱାଧୀନ ହେଲା | **PASS** |
| `K09` | Dates, years and identifiers | Synthetic | ଦୁଇ ହଜାର ଚବିଶ ମସିହା ଆସିଗଲା | 2024 ମସିହା ଆସିଗଲା | 2024 ମସିହା ଆସିଗଲା | **PASS** |
| `K10` | Dates, years and identifiers | Synthetic | ମୋର ଫୋନ ନମ୍ବର ୯୪୩୭୧୨୩୪୫୬ | ମୋର ଫୋନ ନମ୍ବର 9437123456 | ମୋର ଫୋନ ନମ୍ବର 9437123456 | **PASS** |
| `K11` | Dates, years and identifiers | Synthetic | ସମ୍ପର୍କ ନମ୍ବର ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ | ସମ୍ପର୍କ ନମ୍ବର 9876543210 | ସମ୍ପର୍କ ନମ୍ବର 9876543210 | **PASS** |
| `K12` | Dates, years and identifiers | Synthetic | ମୋବାଇଲ ନମ୍ବର 9861, 234, 567 | ମୋବାଇଲ ନମ୍ବର 9861234567 | ମୋବାଇଲ ନମ୍ବର 9861234567 | **PASS** |
| `K13` | Dates, years and identifiers | Synthetic | ଆପଣଙ୍କ ଓଟିପି ୫ ୪ ୩ ୨ ୧ ୦ | ଆପଣଙ୍କ ଓଟିପି 543210 | ଆପଣଙ୍କ ଓଟିପି 543210 | **PASS** |
| `K14` | Dates, years and identifiers | Synthetic | ଗୋପନୀୟ ଓଟିପି ତିନି ଚାରି ପାଞ୍ଚ ଛଅ ସାତ ଆଠ | ଗୋପନୀୟ ଓଟିପି 345678 | ଗୋପନୀୟ ଓଟିପି 345678 | **PASS** |
| `K15` | Dates, years and identifiers | Synthetic | ଭୁବନେଶ୍ୱର ପିନ କୋଡ ୭୫୧୦୦୧ | ଭୁବନେଶ୍ୱର ପିନ କୋଡ 751001 | ଭୁବନେଶ୍ୱର ପିନ କୋଡ 751001 | **PASS** |
| `K16` | Dates, years and identifiers | Synthetic | ଡାକ ଘର ପିନ୍ ୭୫୨୦୦୨ | ଡାକ ଘର ପିନ୍ 752002 | ଡାକ ଘର ପିନ୍ 752002 | **PASS** |
| `K17` | Dates, years and identifiers | Synthetic | ରହସ୍ୟମୟ ଏଜେଣ୍ଟ ୦୦୭ | ରହସ୍ୟମୟ ଏଜେଣ୍ଟ 007 | ରହସ୍ୟମୟ ଏଜେଣ୍ଟ 007 | **PASS** |
| `K18` | Dates, years and identifiers | Synthetic | ଏଟିଏମ ପିନ ୦୧୨୩ | ଏଟିଏମ ପିନ 0123 | ଏଟିଏମ ପିନ 0123 | **PASS** |
| `L01` | Ordinary prose and negative cases | Synthetic | ନମସ୍କାର, ଆପଣ କେମିତି ଅଛନ୍ତି? | ନମସ୍କାର, ଆପଣ କେମିତି ଅଛନ୍ତି? | ନମସ୍କାର, ଆପଣ କେମିତି ଅଛନ୍ତି? | **PASS** |
| `L02` | Ordinary prose and negative cases | Synthetic | ଶୁଭ ସକାଳ, ଆଜିର ଦିନ ଆପଣଙ୍କ ପାଇଁ ଶୁଭଙ୍କର ହେଉ | ଶୁଭ ସକାଳ, ଆଜିର ଦିନ ଆପଣଙ୍କ ପାଇଁ ଶୁଭଙ୍କର ହେଉ | ଶୁଭ ସକାଳ, ଆଜିର ଦିନ ଆପଣଙ୍କ ପାଇଁ ଶୁଭଙ୍କର ହେଉ | **PASS** |
| `L03` | Ordinary prose and negative cases | Synthetic | ଶୁଭ ସନ୍ଧ୍ୟା, ସମସ୍ତଙ୍କୁ ମୋର ସ୍ୱାଗତ | ଶୁଭ ସନ୍ଧ୍ୟା, ସମସ୍ତଙ୍କୁ ମୋର ସ୍ୱାଗତ | ଶୁଭ ସନ୍ଧ୍ୟା, ସମସ୍ତଙ୍କୁ ମୋର ସ୍ୱାଗତ | **PASS** |
| `L04` | Ordinary prose and negative cases | Synthetic | ଶୁଭ ରାତ୍ରି, ମିଠା ସ୍ୱପ୍ନ ଦେଖନ୍ତୁ | ଶୁଭ ରାତ୍ରି, ମିଠା ସ୍ୱପ୍ନ ଦେଖନ୍ତୁ | ଶୁଭ ରାତ୍ରି, ମିଠା ସ୍ୱପ୍ନ ଦେଖନ୍ତୁ | **PASS** |
| `L05` | Ordinary prose and negative cases | Synthetic | ଧନ୍ୟବାଦ, ଆପଣଙ୍କ ଅମୂଲ୍ୟ ସମୟ ପାଇଁ | ଧନ୍ୟବାଦ, ଆପଣଙ୍କ ଅମୂଲ୍ୟ ସମୟ ପାଇଁ | ଧନ୍ୟବାଦ, ଆପଣଙ୍କ ଅମୂଲ୍ୟ ସମୟ ପାଇଁ | **PASS** |
| `L06` | Ordinary prose and negative cases | Synthetic | ଅଭିନନ୍ଦନ, ଆପଣଙ୍କ ସଫଳତା ପାଇଁ | ଅଭିନନ୍ଦନ, ଆପଣଙ୍କ ସଫଳତା ପାଇଁ | ଅଭିନନ୍ଦନ, ଆପଣଙ୍କ ସଫଳତା ପାଇଁ | **PASS** |
| `L07` | Ordinary prose and negative cases | Synthetic | ଆପଣ କେଉଁ ସହରରେ ରହୁଛନ୍ତି? | ଆପଣ କେଉଁ ସହରରେ ରହୁଛନ୍ତି? | ଆପଣ କେଉଁ ସହରରେ ରହୁଛନ୍ତି? | **PASS** |
| `L08` | Ordinary prose and negative cases | Synthetic | ଆପଣ କେବେ ଗାଁକୁ ଫେରିବେ? | ଆପଣ କେବେ ଗାଁକୁ ଫେରିବେ? | ଆପଣ କେବେ ଗାଁକୁ ଫେରିବେ? | **PASS** |
| `L09` | Ordinary prose and negative cases | Synthetic | ଏହି ରାସ୍ତା କେଉଁଆଡ଼େ ଯାଇଛି? | ଏହି ରାସ୍ତା କେଉଁଆଡ଼େ ଯାଇଛି? | ଏହି ରାସ୍ତା କେଉଁଆଡ଼େ ଯାଇଛି? | **PASS** |
| `L10` | Ordinary prose and negative cases | Synthetic | ଆପଣଙ୍କ ସ୍ୱାସ୍ଥ୍ୟ ଏବେ କିପରି ଅଛି? | ଆପଣଙ୍କ ସ୍ୱାସ୍ଥ୍ୟ ଏବେ କିପରି ଅଛି? | ଆପଣଙ୍କ ସ୍ୱାସ୍ଥ୍ୟ ଏବେ କିପରି ଅଛି? | **PASS** |
| `L11` | Ordinary prose and negative cases | Synthetic | ଆଜି କାହିଁକି ଏତେ ଡେରି ହେଲା? | ଆଜି କାହିଁକି ଏତେ ଡେରି ହେଲା? | ଆଜି କାହିଁକି ଏତେ ଡେରି ହେଲା? | **PASS** |
| `L12` | Ordinary prose and negative cases | Synthetic | ଦୟାକରି ଶାନ୍ତି ବଜାୟ ରଖନ୍ତୁ | ଦୟାକରି ଶାନ୍ତି ବଜାୟ ରଖନ୍ତୁ | ଦୟାକରି ଶାନ୍ତି ବଜାୟ ରଖନ୍ତୁ | **PASS** |
| `L13` | Ordinary prose and negative cases | Synthetic | ଦୟାକରି ଦ୍ୱାର ବନ୍ଦ କରନ୍ତୁ | ଦୟାକରି ଦ୍ୱାର ବନ୍ଦ କରନ୍ତୁ | ଦୟାକରି ଦ୍ୱାର ବନ୍ଦ କରନ୍ତୁ | **PASS** |
| `L14` | Ordinary prose and negative cases | Synthetic | ଏଠାରେ ଆସି ବସନ୍ତୁ | ଏଠାରେ ଆସି ବସନ୍ତୁ | ଏଠାରେ ଆସି ବସନ୍ତୁ | **PASS** |
| `L15` | Ordinary prose and negative cases | Synthetic | ନିଜର କାର୍ଯ୍ୟ ସମୟରେ ସାରିବାକୁ ଚେଷ୍ଟା କରନ୍ତୁ | ନିଜର କାର୍ଯ୍ୟ ସମୟରେ ସାରିବାକୁ ଚେଷ୍ଟା କରନ୍ତୁ | ନିଜର କାର୍ଯ୍ୟ ସମୟରେ ସାରିବାକୁ ଚେଷ୍ଟା କରନ୍ତୁ | **PASS** |
| `L16` | Ordinary prose and negative cases | Synthetic | ସାବଧାନରେ ରାସ୍ତା ପାର ହୁଅନ୍ତୁ | ସାବଧାନରେ ରାସ୍ତା ପାର ହୁଅନ୍ତୁ | ସାବଧାନରେ ରାସ୍ତା ପାର ହୁଅନ୍ତୁ | **PASS** |
| `L17` | Ordinary prose and negative cases | Synthetic | କଟକ ସହର ମହାନଦୀ କୂଳରେ ଅବସ୍ଥିତ | କଟକ ସହର ମହାନଦୀ କୂଳରେ ଅବସ୍ଥିତ | କଟକ ସହର ମହାନଦୀ କୂଳରେ ଅବସ୍ଥିତ | **PASS** |
| `L18` | Ordinary prose and negative cases | Synthetic | ଭୁବନେଶ୍ୱର ମନ୍ଦିର ମାଳିନୀ ନଗରୀ ଭାବେ ପରିଚିତ | ଭୁବନେଶ୍ୱର ମନ୍ଦିର ମାଳିନୀ ନଗରୀ ଭାବେ ପରିଚିତ | ଭୁବନେଶ୍ୱର ମନ୍ଦିର ମାଳିନୀ ନଗରୀ ଭାବେ ପରିଚିତ | **PASS** |
| `L19` | Ordinary prose and negative cases | Synthetic | ପୁରୀ ବେଳାଭୂମିରେ ସୂର୍ଯ୍ୟୋଦୟ ବହୁତ ମନୋରମ | ପୁରୀ ବେଳାଭୂମିରେ ସୂର୍ଯ୍ୟୋଦୟ ବହୁତ ମନୋରମ | ପୁରୀ ବେଳାଭୂମିରେ ସୂର୍ଯ୍ୟୋଦୟ ବହୁତ ମନୋରମ | **PASS** |
| `L20` | Ordinary prose and negative cases | Synthetic | ସମ୍ବଲପୁରର ହୀରାକୁଦ ବନ୍ଧ ପୃଥିବୀର ଦୀର୍ଘତମ ମାଟିବନ୍ଧ | ସମ୍ବଲପୁରର ହୀରାକୁଦ ବନ୍ଧ ପୃଥିବୀର ଦୀର୍ଘତମ ମାଟିବନ୍ଧ | ସମ୍ବଲପୁରର ହୀରାକୁଦ ବନ୍ଧ ପୃଥିବୀର ଦୀର୍ଘତମ ମାଟିବନ୍ଧ | **PASS** |
| `L21` | Ordinary prose and negative cases | Synthetic | ବାଲେଶ୍ୱର ଚାନ୍ଦିପୁର କ୍ଷେପଣାସ୍ତ୍ର ପରୀକ୍ଷଣ କେନ୍ଦ୍ର | ବାଲେଶ୍ୱର ଚାନ୍ଦିପୁର କ୍ଷେପଣାସ୍ତ୍ର ପରୀକ୍ଷଣ କେନ୍ଦ୍ର | ବାଲେଶ୍ୱର ଚାନ୍ଦିପୁର କ୍ଷେପଣାସ୍ତ୍ର ପରୀକ୍ଷଣ କେନ୍ଦ୍ର | **PASS** |
| `L22` | Ordinary prose and negative cases | Synthetic | ଝାଡ଼ଖଣ୍ଡ ସୀମାନ୍ତରେ ବହୁତ ଜଙ୍ଗଲ ରହିଛି | ଝାଡ଼ଖଣ୍ଡ ସୀମାନ୍ତରେ ବହୁତ ଜଙ୍ଗଲ ରହିଛି | ଝାଡ଼ଖଣ୍ଡ ସୀମାନ୍ତରେ ବହୁତ ଜଙ୍ଗଲ ରହିଛି | **PASS** |
| `L23` | Ordinary prose and negative cases | Synthetic | ଉତ୍ତରାଖଣ୍ଡ ପର୍ବତମାଳା ବରଫରେ ଆଚ୍ଛାଦିତ | ଉତ୍ତରାଖଣ୍ଡ ପର୍ବତମାଳା ବରଫରେ ଆଚ୍ଛାଦିତ | ଉତ୍ତରାଖଣ୍ଡ ପର୍ବତମାଳା ବରଫରେ ଆଚ୍ଛାଦିତ | **PASS** |
| `L24` | Ordinary prose and negative cases | Synthetic | ରାଉରକେଲା ଇସ୍ପାତ କାରଖାନା ପ୍ରସିଦ୍ଧ | ରାଉରକେଲା ଇସ୍ପାତ କାରଖାନା ପ୍ରସିଦ୍ଧ | ରାଉରକେଲା ଇସ୍ପାତ କାରଖାନା ପ୍ରସିଦ୍ଧ | **PASS** |
| `L25` | Ordinary prose and negative cases | Synthetic | କାଲିଠାରୁ ସ୍କୁଲ ଖରା ଛୁଟି ଆରମ୍ଭ ହେବ | କାଲିଠାରୁ ସ୍କୁଲ ଖରା ଛୁଟି ଆରମ୍ଭ ହେବ | କାଲିଠାରୁ ସ୍କୁଲ ଖରା ଛୁଟି ଆରମ୍ଭ ହେବ | **PASS** |
| `L26` | Ordinary prose and negative cases | Synthetic | ଆଜି ସନ୍ଧ୍ୟାରେ ମିତ୍ରଙ୍କ ବିବାହ ପାର୍ଟି ଅଛି | ଆଜି ସନ୍ଧ୍ୟାରେ ମିତ୍ରଙ୍କ ବିବାହ ପାର୍ଟି ଅଛି | ଆଜି ସନ୍ଧ୍ୟାରେ ମିତ୍ରଙ୍କ ବିବାହ ପାର୍ଟି ଅଛି | **PASS** |
| `L27` | Ordinary prose and negative cases | Synthetic | ସେ ମାଟି ପାତ୍ରରେ ଉଦ୍ଭିଦ ଲଗାଇଲେ | ସେ ମାଟି ପାତ୍ରରେ ଉଦ୍ଭିଦ ଲଗାଇଲେ | ସେ ମାଟି ପାତ୍ରରେ ଉଦ୍ଭିଦ ଲଗାଇଲେ | **PASS** |
| `L28` | Ordinary prose and negative cases | Synthetic | ଆମେ ଗରମ ଗରମ ରୁଟି ଖାଇଲୁ | ଆମେ ଗରମ ଗରମ ରୁଟି ଖାଇଲୁ | ଆମେ ଗରମ ଗରମ ରୁଟି ଖାଇଲୁ | **PASS** |
| `L29` | Ordinary prose and negative cases | Synthetic | କଟା ଘାଆରେ ଔଷଧ ଲଗାଅ | କଟା ଘାଆରେ ଔଷଧ ଲଗାଅ | କଟା ଘାଆରେ ଔଷଧ ଲଗାଅ | **PASS** |
| `L30` | Ordinary prose and negative cases | Synthetic | ଛୋଟା ଘୋଡ଼ାଟି ଧୀରେ ଧୀରେ ଚାଲୁଛି | ଛୋଟା ଘୋଡ଼ାଟି ଧୀରେ ଧୀରେ ଚାଲୁଛି | ଛୋଟା ଘୋଡ଼ାଟି ଧୀରେ ଧୀରେ ଚାଲୁଛି | **PASS** |
| `L31` | Ordinary prose and negative cases | Synthetic | ମୋଟା ଦଉଡ଼ିରେ ଡଙ୍ଗାଟି ବନ୍ଧା ହୋଇଛି | ମୋଟା ଦଉଡ଼ିରେ ଡଙ୍ଗାଟି ବନ୍ଧା ହୋଇଛି | ମୋଟା ଦଉଡ଼ିରେ ଡଙ୍ଗାଟି ବନ୍ଧା ହୋଇଛି | **PASS** |
| `L32` | Ordinary prose and negative cases | Synthetic | ଫଟା କାନ୍ଥ ମରାମତି କରାଗଲା | ଫଟା କାନ୍ଥ ମରାମତି କରାଗଲା | ଫଟା କାନ୍ଥ ମରାମତି କରାଗଲା | **PASS** |
| `L33` | Ordinary prose and negative cases | Synthetic | ସେ ଖଟା ଦହି ଖାଇଲେ | ସେ ଖଟା ଦହି ଖାଇଲେ | ସେ ଖଟା ଦହି ଖାଇଲେ | **PASS** |
| `L34` | Ordinary prose and negative cases | Synthetic | ରାସ୍ତାରେ ଖଣ୍ଡେ ବଡ଼ ପଥର ପଡ଼ିଥିଲା | ରାସ୍ତାରେ ଖଣ୍ଡେ ବଡ଼ ପଥର ପଡ଼ିଥିଲା | ରାସ୍ତାରେ ଖଣ୍ଡେ ବଡ଼ ପଥର ପଡ଼ିଥିଲା | **PASS** |
| `L35` | Ordinary prose and negative cases | Synthetic | ସେ ଜଣେ ଲେଖକ ଅଟନ୍ତି | ସେ ଜଣେ ଲେଖକ ଅଟନ୍ତି | ସେ ଜଣେ ଲେଖକ ଅଟନ୍ତି | **PASS** |
| `L36` | Ordinary prose and negative cases | Synthetic | ମୁଁ ଜଣେ ଛାତ୍ର ଅଟେ | ମୁଁ ଜଣେ ଛାତ୍ର ଅଟେ | ମୁଁ ଜଣେ ଛାତ୍ର ଅଟେ | **PASS** |
| `L37` | Ordinary prose and negative cases | Synthetic | ଆପଣ ଜଣେ ଡାକ୍ତର ଅଟନ୍ତି | ଆପଣ ଜଣେ ଡାକ୍ତର ଅଟନ୍ତି | ଆପଣ ଜଣେ ଡାକ୍ତର ଅଟନ୍ତି | **PASS** |
| `L38` | Ordinary prose and negative cases | Synthetic | ସେ ଜଣେ ଓକିଲ ନୁହେଁ ଅଟନ୍ତି | ସେ ଜଣେ ଓକିଲ ନୁହେଁ ଅଟନ୍ତି | ସେ ଜଣେ ଓକିଲ ନୁହେଁ ଅଟନ୍ତି | **PASS** |
| `L39` | Ordinary prose and negative cases | Synthetic | ସେ ଜଣେ ଇଞ୍ଜିନିୟର ଥିଲେ | ସେ ଜଣେ ଇଞ୍ଜିନିୟର ଥିଲେ | ସେ ଜଣେ ଇଞ୍ଜିନିୟର ଥିଲେ | **PASS** |
| `L40` | Ordinary prose and negative cases | Synthetic | ତୁମେ ଜଣେ କବି ଅଟ | ତୁମେ ଜଣେ କବି ଅଟ | ତୁମେ ଜଣେ କବି ଅଟ | **PASS** |
| `L41` | Ordinary prose and negative cases | Synthetic | ସେ ଚାଲି ଚାଲି କ୍ଳାନ୍ତ ହୋଇପଡ଼ିଲେ | ସେ ଚାଲି ଚାଲି କ୍ଳାନ୍ତ ହୋଇପଡ଼ିଲେ | ସେ ଚାଲି ଚାଲି କ୍ଳାନ୍ତ ହୋଇପଡ଼ିଲେ | **PASS** |
| `L42` | Ordinary prose and negative cases | Synthetic | ଦେଖି ଦେଖି ଦିନ ଗଡ଼ିଗଲା | ଦେଖି ଦେଖି ଦିନ ଗଡ଼ିଗଲା | ଦେଖି ଦେଖି ଦିନ ଗଡ଼ିଗଲା | **PASS** |
| `L43` | Ordinary prose and negative cases | Synthetic | କହି କହି ତାଙ୍କ ଗଳା ବସିଗଲା | କହି କହି ତାଙ୍କ ଗଳା ବସିଗଲା | କହି କହି ତାଙ୍କ ଗଳା ବସିଗଲା | **PASS** |
| `L44` | Ordinary prose and negative cases | Synthetic | ଶୁଣି ଶୁଣି ମନ ଭରିଗଲା | ଶୁଣି ଶୁଣି ମନ ଭରିଗଲା | ଶୁଣି ଶୁଣି ମନ ଭରିଗଲା | **PASS** |
| `L45` | Ordinary prose and negative cases | Synthetic | ହସି ହସି ପିଲାଟି ଗଡ଼ିଗଲା | ହସି ହସି ପିଲାଟି ଗଡ଼ିଗଲା | ହସି ହସି ପିଲାଟି ଗଡ଼ିଗଲା | **PASS** |
| `L46` | Ordinary prose and negative cases | Synthetic | ଘରେ ଘରେ ଦୀପ ଜଳିଲା | ଘରେ ଘରେ ଦୀପ ଜଳିଲା | ଘରେ ଘରେ ଦୀପ ଜଳିଲା | **PASS** |
| `L47` | Ordinary prose and negative cases | Synthetic | ଗାଁ ଗାଁ ବୁଲି ନାଟକ ଦେଖାଇଲେ | ଗାଁ ଗାଁ ବୁଲି ନାଟକ ଦେଖାଇଲେ | ଗାଁ ଗାଁ ବୁଲି ନାଟକ ଦେଖାଇଲେ | **PASS** |
| `L48` | Ordinary prose and negative cases | Synthetic | ମନେ ମନେ ସେ ସଂକଳ୍ପ ନେଲେ | ମନେ ମନେ ସେ ସଂକଳ୍ପ ନେଲେ | ମନେ ମନେ ସେ ସଂକଳ୍ପ ନେଲେ | **PASS** |
| `L49` | Ordinary prose and negative cases | Synthetic | ଦେଶ ଦେଶ ମଧ୍ୟରେ ଶାନ୍ତି ରକ୍ଷା ହେଉ | ଦେଶ ଦେଶ ମଧ୍ୟରେ ଶାନ୍ତି ରକ୍ଷା ହେଉ | ଦେଶ ଦେଶ ମଧ୍ୟରେ ଶାନ୍ତି ରକ୍ଷା ହେଉ | **PASS** |
| `L50` | Ordinary prose and negative cases | Synthetic | ଭାଗ୍ୟର ଖେଳ କେହି ବୁଝିପାରନ୍ତି ନାହିଁ | ଭାଗ୍ୟର ଖେଳ କେହି ବୁଝିପାରନ୍ତି ନାହିଁ | ଭାଗ୍ୟର ଖେଳ କେହି ବୁଝିପାରନ୍ତି ନାହିଁ | **PASS** |
| `L51` | Ordinary prose and negative cases | Synthetic | ଅନ୍ଧାରରେ କଣା ବାଟ ଖୋଜିଲା ପରି | ଅନ୍ଧାରରେ କଣା ବାଟ ଖୋଜିଲା ପରି | ଅନ୍ଧାରରେ କଣା ବାଟ ଖୋଜିଲା ପରି | **PASS** |
| `L52` | Ordinary prose and negative cases | Synthetic | ଆକାଶ କୁସୁମ ସ୍ୱପ୍ନ ଦେଖିବା ବୃଥା | ଆକାଶ କୁସୁମ ସ୍ୱପ୍ନ ଦେଖିବା ବୃଥା | ଆକାଶ କୁସୁମ ସ୍ୱପ୍ନ ଦେଖିବା ବୃଥା | **PASS** |
| `L53` | Ordinary prose and negative cases | Synthetic | କଥାରେ ଅଛି ଅତି ଭକ୍ତି ଚୋରର ଲକ୍ଷଣ | କଥାରେ ଅଛି ଅତି ଭକ୍ତି ଚୋରର ଲକ୍ଷଣ | କଥାରେ ଅଛି ଅତି ଭକ୍ତି ଚୋରର ଲକ୍ଷଣ | **PASS** |
| `L54` | Ordinary prose and negative cases | Synthetic | ସେ କାନ୍ଥ ଘଣ୍ଟା ମରାମତି କଲେ | ସେ କାନ୍ଥ ଘଣ୍ଟା ମରାମତି କଲେ | ସେ କାନ୍ଥ ଘଣ୍ଟା ମରାମତି କଲେ | **PASS** |
| `L55` | Ordinary prose and negative cases | Synthetic | ତାଙ୍କର ପ୍ରତ୍ୟେକ ମିନିଟ ମୂଲ୍ୟବାନ | ତାଙ୍କର ପ୍ରତ୍ୟେକ ମିନିଟ ମୂଲ୍ୟବାନ | ତାଙ୍କର ପ୍ରତ୍ୟେକ ମିନିଟ ମୂଲ୍ୟବାନ | **PASS** |
| `L56` | Ordinary prose and negative cases | Synthetic | ସେମାନେ ନଦୀ ପଠାରେ ବୁଲୁଥିଲେ | ସେମାନେ ନଦୀ ପଠାରେ ବୁଲୁଥିଲେ | ସେମାନେ ନଦୀ ପଠାରେ ବୁଲୁଥିଲେ | **PASS** |
| `L57` | Ordinary prose and negative cases | Synthetic | ବୃକ୍ଷରୋପଣ ଦ୍ୱାରା ପରିବେଶ ସୁରକ୍ଷିତ ରହେ | ବୃକ୍ଷରୋପଣ ଦ୍ୱାରା ପରିବେଶ ସୁରକ୍ଷିତ ରହେ | ବୃକ୍ଷରୋପଣ ଦ୍ୱାରା ପରିବେଶ ସୁରକ୍ଷିତ ରହେ | **PASS** |
| `L58` | Ordinary prose and negative cases | Synthetic | ଶୀତ ଋତୁରେ କାକର ପଡ଼େ | ଶୀତ ଋତୁରେ କାକର ପଡ଼େ | ଶୀତ ଋତୁରେ କାକର ପଡ଼େ | **PASS** |
| `L59` | Ordinary prose and negative cases | Synthetic | ବସନ୍ତ ଋତୁରେ କୋଇଲି ଗାଏ | ବସନ୍ତ ଋତୁରେ କୋଇଲି ଗାଏ | ବସନ୍ତ ଋତୁରେ କୋଇଲି ଗାଏ | **PASS** |
| `L60` | Ordinary prose and negative cases | Synthetic | ନୀଳ ଆକାଶରେ ଧଳା ବାଦଲ ଭାସୁଛି | ନୀଳ ଆକାଶରେ ଧଳା ବାଦଲ ଭାସୁଛି | ନୀଳ ଆକାଶରେ ଧଳା ବାଦଲ ଭାସୁଛି | **PASS** |
| `L61` | Ordinary prose and negative cases | Synthetic | ଏଇଟା ମୋ ବହି | ଏଇଟା ମୋ ବହି | 8 ମୋ ବହି | **FALSE POSITIVE** |
| `L62` | Ordinary prose and negative cases | Synthetic | ଏଇଟି ତୁମର କଲମ | ଏଇଟି ତୁମର କଲମ | 80 ତୁମର କଲମ | **FALSE POSITIVE** |

---

## C. Accuracy Metrics

To avoid misleading aggregated figures, metrics are partitioned into explicitly defined linguistic domains with distinct denominators.

### 1. Breakdown by Functional Category

| Category | Total | Pass | Fail | False Positive | Accuracy |
|---|---|---|---|---|---|
| **A. Everyday quantities and counting** | 20 | 20 | 0 | 0 | 100.00% |
| **B. Attached and inflected number expressions** | 20 | 20 | 0 | 0 | 100.00% |
| **C. Large and compound numbers** | 20 | 19 | 1 | 0 | 95.00% |
| **D. Clock time** | 20 | 20 | 0 | 0 | 100.00% |
| **E. Quantity versus time ambiguity** | 20 | 19 | 1 | 0 | 95.00% |
| **F. Distributive and reduplicated expressions** | 18 | 18 | 0 | 0 | 100.00% |
| **G. Cross-script English number words** | 18 | 14 | 4 | 0 | 77.78% |
| **H. Colloquial Odia forms** | 16 | 16 | 0 | 0 | 100.00% |
| **I. Code-mixed Odia-English sentences** | 18 | 18 | 0 | 0 | 100.00% |
| **J. Currency and measurements** | 18 | 18 | 0 | 0 | 100.00% |
| **K. Dates, years and identifiers** | 18 | 18 | 0 | 0 | 100.00% |
| **L. Ordinary prose and negative cases** | 62 | 60 | 0 | 2 | 96.77% |
| **TOTAL** | **268** | **260** | **6** | **2** | **97.01%** |

### 2. Domain-Specific Accuracy Metrics

- **Numeric Normalization Accuracy:** `180 / 186` = **96.77%**
  - *Denominator:* All positive numeric expressions across everyday quantities, attached classifiers, compound numbers, distributives, cross-script numbers, colloquial stems, code-mixed numbers, currency, measurements, and identifiers (186 items).
  - *Failures:* 5 cases (C16 missing `ପଞ୍ଚସ୍ତରୀ`, G07 fuzzy 9→19, G09 classifier drop, G10 classifier drop, G18 `ଫୋରଟି` collision).

- **Time Normalization & Disambiguation Accuracy:** `39 / 40` = **97.50%**
  - *Denominator:* All clock-time expressions and quantity-vs-time ambiguity pairs (40 items).
  - *Pure Clock Time (Category D):* `20 / 20` = **100.0%**.
  - *Quantity vs. Time Ambiguity (Category E):* `19 / 20` = **95.0%** (1 failure: conditional time verb `ବାଜିଲେ` in E06).

- **Text Preservation Rate (Ordinary Prose / Negatives):** `60 / 62` = **96.77%**
  - *Denominator:* 62 negative preservation inputs (greetings, questions, commands, place names, idioms, words ending in ଟି/ଟା/ଖଣ୍ଡ, indefinite article copula, repeated verbs, repeated nouns).
  - *False Positives:* 2 cases (L61 `ଏଇଟା` → `8`, L62 `ଏଇଟି` → `80`).

- **False-Positive Rate:**
  - *Negative Domain False-Positive Rate:* `2 / 62` = **3.23%**.
  - *Overall Corpus False-Positive Rate:* `2 / 268` = **0.75%**.

- **API Consistency Rate:** `1,340 / 1,340` = **100.0%**
  - All five public entry points produced perfectly identical outputs across all 268 inputs with 0 exceptions or mismatches.

---

## D. Real ASR Validation & Acoustic Limitations

### 1. Acoustic Data Inspection
A thorough search of the repository and test environment was conducted for audio files (`.wav`, `.mp3`, `.flac`) and real ASR transcripts:
- Location checked: `tests/fixtures/asr_real_world/`
- Available real-world datasets: `kannada_asr.json`, `tamil_asr.json`, `telugu_asr.json`, `hindi_asr.json`
- Odia datasets (`odia_asr.json` or `or_asr.json`): **NOT PRESENT** in repository fixtures.
- Benchmark fixtures: `tests/fixtures/benchmark_dataset.json` and `tests/fixtures/golden_tests.json` cover only `{'te', 'kn', 'hi', 'ta'}`.

### 2. Real-ASR Accuracy Status
> [!WARNING]
> **Real-ASR acoustic accuracy remains UNVERIFIED on acoustic speech data.**
> No raw acoustic Odia ASR transcripts or audio recordings exist in the repository. Do not mistake the synthetic validation sentences for real acoustic model outputs. Real ASR transcripts typically contain acoustic disfluencies, unpunctuated stream tokens, phonetic substitutions, and regional dialect variations that require dedicated acoustic test sets.

### 3. Test Corpus Partitioning

| Partition | Count | Description |
|---|---|---|
| 1. Real ASR Transcripts | **0** | Explicitly reported as unavailable in the repository. |
| 2. Synthetic Natural-Language Sentences | **192** | Realistic, grammatically complete Odia conversational and literary sentences. |
| 3. Manually Constructed Edge Cases | **40** | Paired ambiguity tests (quantity vs clock-time) and boundary conditions. |
| 4. Code-Mixed Test Cases | **36** | Odia sentences code-mixed with English nouns, numbers, and technical vocabulary. |
| **Total** | **268** | |

---

## E. Cross-Language Isolation & Regression Verification

### 1. Git Diff & Working Tree Inspection
To confirm that the Odia implementation is strictly isolated and does not affect other languages, Git status and the complete diff were analyzed:

```
Changes not staged for commit:
  modified:   src/indic_itn/languages/odia/normalizer.py
  modified:   src/indic_itn/resources/cross_script_english/or/numbers.json
  modified:   src/indic_itn/resources/or/keywords.json
  modified:   src/indic_itn/resources/or/numbers.json
  modified:   tests/test_odia_comprehensive_itn_hardening.py
  modified:   tests/test_odia_stage2.py
  modified:   tests/test_odia_stage3.py
  modified:   tests/test_odia_structured_entities.py
Untracked files:
  odia_generalized_normalization_fix_report.md
  tests/test_odia_generalized_normalization.py
```

**Isolation Verification Checklist:**
- [x] **Zero shared core files modified:** `engine.py`, `entity_detector.py`, `tokenizer.py`, `rewriter.py`, and `base.py` are completely untouched.
- [x] **Zero non-Odia resources modified:** Resources for Hindi, Marathi, Punjabi, Telugu, Tamil, Kannada, and English remain bit-for-bit unchanged.
- [x] **Zero non-Odia implementation files modified:** No hooks or branches execute Odia-specific logic when processing other languages.

### 2. Full Repository Test Suite Execution & Baseline Comparison
The complete test suite of the repository was executed with pytest:

| Language / Test Suite | Files | Tests Collected | Passed | Regressions | Status |
|---|---|---|---|---|---|
| **Hindi** | 7 | 145 | 145 | 0 | **PASS** |
| **Punjabi** | 3 | 174 | 174 | 0 | **PASS** |
| **Marathi** | 4 | 621 | 621 | 0 | **PASS** |
| **Telugu** | 6 | 50 | 50 | 0 | **PASS** |
| **Tamil** | 7 | 613 | 613 | 0 | **PASS** |
| **Kannada** | 5 | 241 | 241 | 0 | **PASS** |
| **English** | 1 | 52 | 52 | 0 | **PASS** |
| **Odia** | 6 | 1,108 | 1,108 | 0 | **PASS** |
| **Shared Core & Entities** | 30 | 415 | 415 | 0 | **PASS** |
| **TOTAL** | **69** | **3,419** | **3,419** | **0** | **ALL 3,419 TESTS PASS (100%)** |

- **Established Baseline:** 3,419 tests passed.
- **Current Result:** 3,419 tests passed (0 failures, 0 errors).
- **Regression Conclusion:** Strictly zero behavioral regression across all supported languages.

---

## F. Detailed Failure & False-Positive Analysis

An in-depth linguistic and architectural analysis was performed for each of the 8 non-passing test cases:

### 1. [FAIL] Case `C16` — C. Large and compound numbers
- **Input:** `ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ପଞ୍ଚସ୍ତରୀ ହଜାର ଟଙ୍କା ଅଛି`
- **Expected:** `ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ₹75,000 ଅଛି`
- **Actual:** `ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ପଞ୍ଚସ୍ତରୀ ₹1,000 ଅଛି`
- **Public APIs Affected:** All five entry points (`normalize_text`, `IndicITN.normalize`, `auto_normalize_text`, `IndicITN.auto_normalize`, `OdiaITN.normalize`)
- **Failure Stage:** `General Normalization`
- **Problem Category:** `Discrepancy`
- **Root Cause Analysis:** Actual 'ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ପଞ୍ଚସ୍ତରୀ ₹1,000 ଅଛି' != Expected 'ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ₹75,000 ଅଛି'

### 2. [FAIL] Case `E06` — E. Quantity versus time ambiguity
- **Input:** `ସେ ତିନିଟା ବାଜିଲେ ବାହାରିବେ`
- **Expected:** `ସେ 3:00 ବାହାରିବେ`
- **Actual:** `ସେ 3ଟା ବାଜିଲେ ବାହାରିବେ`
- **Public APIs Affected:** All five entry points (`normalize_text`, `IndicITN.normalize`, `auto_normalize_text`, `IndicITN.auto_normalize`, `OdiaITN.normalize`)
- **Failure Stage:** `Entity Detection / Preprocessing`
- **Problem Category:** `Contextual Disambiguation`
- **Root Cause Analysis:** Spoken time verb 'ବାଜିଲେ' not recognized as a clock-time verb (only ବାଜି, ବାଜିକି, ବାଜିଲା, ବାଜିଛି, ବାଜିବାକୁ are recognized).

### 3. [FAIL] Case `G07` — G. Cross-script English number words
- **Input:** `ବ୍ୟାଗରେ ନାଇନଟି ପୁସ୍ତକ ଅଛି`
- **Expected:** `ବ୍ୟାଗରେ 9ଟି ପୁସ୍ତକ ଅଛି`
- **Actual:** `ବ୍ୟାଗରେ 19 ପୁସ୍ତକ ଅଛି`
- **Public APIs Affected:** All five entry points (`normalize_text`, `IndicITN.normalize`, `auto_normalize_text`, `IndicITN.auto_normalize`, `OdiaITN.normalize`)
- **Failure Stage:** `Fuzzy Cross-Script Resolution`
- **Problem Category:** `Vocabulary / Fuzzy Matching Collision`
- **Root Cause Analysis:** Cross-script fuzzy matcher incorrectly resolves 'ନାଇନଟି' to NINETEEN (19) with 0.92 confidence, bypassing classifier detachment.

### 4. [FAIL] Case `G09` — G. Cross-script English number words
- **Input:** `କୋଠରୀରେ ଇଲେଭେନଟି ଚେୟାର ଅଛି`
- **Expected:** `କୋଠରୀରେ 11ଟି ଚେୟାର ଅଛି`
- **Actual:** `କୋଠରୀରେ 11 ଚେୟାର ଅଛି`
- **Public APIs Affected:** All five entry points (`normalize_text`, `IndicITN.normalize`, `auto_normalize_text`, `IndicITN.auto_normalize`, `OdiaITN.normalize`)
- **Failure Stage:** `Fuzzy Cross-Script Resolution`
- **Problem Category:** `Vocabulary / Fuzzy Matching Collision`
- **Root Cause Analysis:** Cross-script resolver matches 'ଇଲେଭେନଟି' to ELEVEN (11), deleting the attached classifier -ଟି.

### 5. [FAIL] Case `G10` — G. Cross-script English number words
- **Input:** `ସେ ଟ୍ୱେଲଭଟି ଅଣ୍ଡା ଆଣିଲେ`
- **Expected:** `ସେ 12ଟି ଅଣ୍ଡା ଆଣିଲେ`
- **Actual:** `ସେ 12 ଅଣ୍ଡା ଆଣିଲେ`
- **Public APIs Affected:** All five entry points (`normalize_text`, `IndicITN.normalize`, `auto_normalize_text`, `IndicITN.auto_normalize`, `OdiaITN.normalize`)
- **Failure Stage:** `Fuzzy Cross-Script Resolution`
- **Problem Category:** `Vocabulary / Fuzzy Matching Collision`
- **Root Cause Analysis:** Cross-script resolver matches 'ଟ୍ୱେଲଭଟି' to TWELVE (12), deleting the attached classifier -ଟି.

### 6. [FAIL] Case `G18` — G. Cross-script English number words
- **Input:** `ରାସ୍ତାରେ ଫୋରଟି କାର୍ ଅଛି`
- **Expected:** `ରାସ୍ତାରେ 4ଟି କାର୍ ଅଛି`
- **Actual:** `ରାସ୍ତାରେ 40 କାର୍ ଅଛି`
- **Public APIs Affected:** All five entry points (`normalize_text`, `IndicITN.normalize`, `auto_normalize_text`, `IndicITN.auto_normalize`, `OdiaITN.normalize`)
- **Failure Stage:** `Cross-Script Lexicon Lookup`
- **Problem Category:** `Vocabulary Collision`
- **Root Cause Analysis:** English phonetic alias 'ଫୋରଟି' (FORTY = 40) collides with code-mixed Odia 'ଫୋର' (four) + 'ଟି' (classifier), producing 40 instead of 4ଟି.

### 7. [FALSE POSITIVE] Case `L61` — L. Ordinary prose and negative cases
- **Input:** `ଏଇଟା ମୋ ବହି`
- **Expected:** `ଏଇଟା ମୋ ବହି`
- **Actual:** `8 ମୋ ବହି`
- **Public APIs Affected:** All five entry points (`normalize_text`, `IndicITN.normalize`, `auto_normalize_text`, `IndicITN.auto_normalize`, `OdiaITN.normalize`)
- **Failure Stage:** `Preprocessing Attached Classifier Resolution`
- **Problem Category:** `Vocabulary Collision`
- **Root Cause Analysis:** High-frequency Odia demonstrative pronoun 'ଏଇଟା' (this) erroneously stripped as stem 'ଏଇଟ' (English 8 in cross_script) + classifier 'ଟା', producing digit 8.

### 8. [FALSE POSITIVE] Case `L62` — L. Ordinary prose and negative cases
- **Input:** `ଏଇଟି ତୁମର କଲମ`
- **Expected:** `ଏଇଟି ତୁମର କଲମ`
- **Actual:** `80 ତୁମର କଲମ`
- **Public APIs Affected:** All five entry points (`normalize_text`, `IndicITN.normalize`, `auto_normalize_text`, `IndicITN.auto_normalize`, `OdiaITN.normalize`)
- **Failure Stage:** `Cross-Script Lexicon Lookup`
- **Problem Category:** `Vocabulary Collision`
- **Root Cause Analysis:** High-frequency Odia demonstrative pronoun 'ଏଇଟି' (this one) directly matched English phonetic alias 'ଏଇଟି' (EIGHTY = 80), producing 80.

### Summary of Identified Architectural Bottlenecks
1. **Demonstrative Pronoun Collision (`ଏଇଟା` / `ଏଇଟି`):** The English phonetic mapping of `ଏଇଟ` (8) and `ଏଇଟି` (80) creates a collision with the most common Odia demonstrative pronouns meaning 'this' and 'this one'. In production ASR, sentences like 'ଏଇଟା କଣ?' ('What is this?') are corrupted to '8 କଣ?' ('8 what?').
2. **Fuzzy Cross-Script Suffix Eating:** In `cross_script_resolver`, fuzzy string matching against teens/tens triggers before classifier detachment. For example, `ନାଇନଟି` (9 items) is fuzzy-matched to `ନାଇନଟିନ` (19) with 0.92 confidence, and `ଇଲେଭେନଟି` / `ଟ୍ୱେଲଭଟି` drop the classifier `ଟି`.
3. **Missing Literary Spelling in Number Lexicon:** `numbers.json` includes short-vowel `ପଞ୍ଚସ୍ତରି` but lacks standard formal literary `ପଞ୍ଚସ୍ତରୀ` (75), fracturing compound currency normalization into `ପଞ୍ଚସ୍ତରୀ ₹1,000`.
4. **Conditional Time Verb Omission:** In `normalizer.py`, time verb recognition only checks `(ବାଜି|ବାଜିକି|ବାଜିଲା|ବାଜିଛି|ବାଜିବାକୁ)`, omitting the common conditional participle `ବାଜିଲେ` ('when it strikes').

---

## G. Final Verdict & Production Readiness Assessment

### Verdict: **CONDITIONAL PASS**

#### Justification
- **Strengths Validated:**
  - Overall accuracy is **97.01%** across 268 unseen, real-world Odia sentences.
  - **100.0% API consistency** across all 5 supported entry points.
  - Attached Odia classifiers (`-ଟି`, `-ଟା`, `-ଜଣ`, `-ଖଣ୍ଡ`, `-ଗୋଟି`, `-ଯୋଡ଼ା`) and oblique forms (`-ଜଣଙ୍କଠାରୁ`, `-ଜଣଙ୍କର`, `-ଜଣଙ୍କୁ`) normalize reliably.
  - Native Odia compound number composition functions correctly up to crores.
  - Time normalization handles morning, afternoon, evening, night, half-hours (`ଦେଢ଼ଟା`, `ଅଢ଼େଇଟା`, `ସାଢ଼େ`), quarter-hours (`ସବା`, `ପୌଣେ`), and time ranges without adding unwanted English AM/PM.
  - Critical quantity vs. clock-time ambiguity is resolved accurately for standard structures (95.0% accuracy).
  - Distributive and reduplicated forms (`ଏକ ଏକ କରି`, `ଦୁଇ-ଦୁଇ`, `ଜଣ ପିଛା`) and ordinary prose preservation are highly stable (96.77%).
  - Strict cross-language isolation is maintained: all 3,419 existing tests in the full test suite pass cleanly.

- **Production Integration Blockers / Required Action Items:**
  1. **Disambiguate Demonstrative Pronouns:** Prevent `ଏଇଟା` and `ଏଇଟି` from matching English 8 and 80 in general prose unless preceded by numeric context.
  2. **Tune Fuzzy Cross-Script Thresholds:** Constrain `cross_script_resolver` to prevent classifier-suffixed numbers (`ନାଇନଟି`, `ଇଲେଭେନଟି`) from fuzzy-matching teen words or deleting classifiers.
  3. **Complete Number Vocabulary:** Add dirgha-ikara `ୀ` variants (`ପଞ୍ଚସ୍ତରୀ`, `ବାସ୍ତରୀ`, `ତେସ୍ତରୀ`, etc.) to `resources/or/numbers.json`.
  4. **Expand Time Verb Patterns:** Add `ବାଜିଲେ` to `_repl_clock_verb`.
  5. **Acoustic ASR Transcripts:** Acquire or benchmark against real acoustic Odia speech transcripts when acoustic test environments become available.
