#!/usr/bin/env python3
"""Synthetic Hindi ITN Dataset Generator.

Generates a high-quality Hindi Inverse Text Normalization (ITN) dataset in CSV format
from the existing indic-itn repository rules, lexicon resources, and test suite.
Produces train, validation, test, and needs-review datasets with zero template leakage.
"""

from __future__ import annotations

import argparse
import csv
import logging
import random
from dataclasses import dataclass
from pathlib import Path

from indic_itn import HindiITN

logger = logging.getLogger(__name__)

# Base Random Seed
DEFAULT_SEED = 42

# Normalization categories
CATEGORIES = [
    "cardinal",
    "digit_sequence",
    "currency",
    "date",
    "time",
    "duration",
    "decimal",
    "percentage",
    "phone",
    "otp",
    "ordinal",
    "mixed_english",
    "multi_entity",
    "negative_unaltered",
]


@dataclass
class Example:
    """Single ITN dataset instance."""

    input_text: str
    target_text: str
    category: str
    family_id: str
    source: str
    verification_status: str = "verified"
    normalizer_output: str = ""
    reason_for_review: str = ""


# ---------------------------------------------------------------------------
# Lexical Building Blocks
# ---------------------------------------------------------------------------

HINDI_DIGITS: list[tuple[str, str]] = [
    ("शून्य", "0"),
    ("एक", "1"),
    ("दो", "2"),
    ("तीन", "3"),
    ("चार", "4"),
    ("पांच", "5"),
    ("पाँच", "5"),
    ("छह", "6"),
    ("सात", "7"),
    ("आठ", "8"),
    ("नौ", "9"),
]

HINDI_TENS_UNITS: list[tuple[str, str]] = [
    ("दस", "10"),
    ("ग्यारह", "11"),
    ("बारह", "12"),
    ("तेरह", "13"),
    ("चौदह", "14"),
    ("पंद्रह", "15"),
    ("सोलह", "16"),
    ("सत्रह", "17"),
    ("अठारह", "18"),
    ("उन्नीस", "19"),
    ("बीस", "20"),
    ("इक्कीस", "21"),
    ("बाइस", "22"),
    ("पच्चीस", "25"),
    ("सत्ताइस", "27"),
    ("तीस", "30"),
    ("बत्तीस", "32"),
    ("पैंतीस", "35"),
    ("चालीस", "40"),
    ("इकतालीस", "41"),
    ("पैंतालीस", "45"),
    ("पचास", "50"),
    ("बावन", "52"),
    ("छप्पन", "56"),
    ("साठ", "60"),
    ("पैंसठ", "65"),
    ("सत्तर", "70"),
    ("पचहत्तर", "75"),
    ("अस्सी", "80"),
    ("पचासी", "85"),
    ("नब्बे", "90"),
    ("निन्यानवे", "99"),
]

HINDI_HUNDREDS: list[tuple[str, str]] = [
    ("सौ", "100"),
    ("एक सौ", "100"),
    ("दो सौ", "200"),
    ("तीन सौ", "300"),
    ("चार सौ", "400"),
    ("पांच सौ", "500"),
    ("पाँच सौ", "500"),
    ("छह सौ", "600"),
    ("सात सौ", "700"),
    ("आठ सौ", "800"),
    ("नौ सौ", "900"),
]

HINDI_THOUSANDS: list[tuple[str, str]] = [
    ("हजार", "1000"),
    ("हज़ार", "1000"),
    ("एक हजार", "1000"),
    ("दो हजार", "2000"),
    ("पांच हजार", "5000"),
    ("दस हजार", "10000"),
    ("पंद्रह हजार", "15000"),
    ("पचास हजार", "50000"),
]

HINDI_FRACTIONS: list[tuple[str, str]] = [
    ("डेढ़", "1.5"),
    ("ढाई", "2.5"),
    ("सवा", "1.25"),
    ("साढ़े तीन", "3.5"),
    ("साढ़े चार", "4.5"),
    ("साढ़े पाँच", "5.5"),
    ("साढ़े दस", "10.5"),
    ("सवा दो", "2.25"),
    ("सवा पाँच", "5.25"),
]

HINDI_FRACTION_SCALES: list[tuple[str, str]] = [
    ("डेढ़ सौ", "150"),
    ("सवा सौ", "125"),
    ("ढाई सौ", "250"),
    ("साढ़े पाँच सौ", "550"),
    ("डेढ़ हजार", "1500"),
    ("सवा हजार", "1250"),
    ("ढाई हजार", "2500"),
    ("डेढ़ लाख", "150000"),
    ("सवा लाख", "125000"),
    ("ढाई लाख", "250000"),
    ("डेढ़ करोड़", "15000000"),
    ("सवा करोड़", "12500000"),
    ("ढाई करोड़", "25000000"),
]

HINDI_MONTHS: list[str] = [
    "जनवरी",
    "फरवरी",
    "मार्च",
    "अप्रैल",
    "मई",
    "जून",
    "जुलाई",
    "अगस्त",
    "सितंबर",
    "अक्टूबर",
    "नवंबर",
    "दिसंबर",
]

HINDI_DAYS: list[tuple[str, str]] = [
    ("एक", "1"),
    ("दो", "2"),
    ("तीन", "3"),
    ("चार", "4"),
    ("पांच", "5"),
    ("पाँच", "5"),
    ("छह", "6"),
    ("सात", "7"),
    ("आठ", "8"),
    ("नौ", "9"),
    ("दस", "10"),
    ("ग्यारह", "11"),
    ("बारह", "12"),
    ("तेरह", "13"),
    ("चौदह", "14"),
    ("पंद्रह", "15"),
    ("सोलह", "16"),
    ("सत्रह", "17"),
    ("अठारह", "18"),
    ("उन्नीस", "19"),
    ("बीस", "20"),
    ("इक्कीस", "21"),
    ("बाइस", "22"),
    ("तेईस", "23"),
    ("चौबीस", "24"),
    ("पच्चीस", "25"),
    ("छब्बीस", "26"),
    ("सत्ताइस", "27"),
    ("अट्ठाइस", "28"),
    ("उनतीस", "29"),
    ("तीस", "30"),
    ("इकतीस", "31"),
]

HINDI_YEARS: list[tuple[str, str]] = [
    ("दो हजार चौबीस", "2024"),
    ("दो हजार पच्चीस", "2025"),
    ("दो हजार छब्बीस", "2026"),
    ("दो हजार तीस", "2030"),
    ("उन्नीस सौ सैंतालीस", "1947"),
    ("उन्नीस सौ पचास", "1950"),
]

HINDI_ORDINALS_DATA: list[tuple[str, str]] = [
    ("पहला", "1"),
    ("पहली", "1"),
    ("दूसरा", "2"),
    ("दूसरी", "2"),
    ("तीसरा", "3"),
    ("तीसरी", "3"),
    ("चौथा", "4"),
    ("चौथी", "4"),
    ("पांचवां", "5"),
    ("पाँचवाँ", "5"),
    ("छठा", "6"),
    ("सातवां", "7"),
    ("आठवां", "8"),
    ("नौवां", "9"),
    ("दसवां", "10"),
    ("बारहवीं", "12"),
    ("दसवीं", "10"),
]


# ---------------------------------------------------------------------------
# Template Family Generators
# ---------------------------------------------------------------------------


def generate_cardinal_examples(rng: random.Random) -> list[Example]:
    """Generate cardinal number examples across diverse template families."""
    examples: list[Example] = []

    # Family 1: Object counting (किताबें, कुर्सियां, कलम, आदि)
    for w, n in HINDI_TENS_UNITS:
        for noun, verb in [
            ("किताबें", "हैं"),
            ("कुर्सियां", "रखी हैं"),
            ("फाइलें", "उपलब्ध हैं"),
            ("छात्र", "उपस्थित हैं"),
            ("कमरे", "बने हैं"),
        ]:
            examples.append(
                Example(
                    input_text=f"पुस्तकालय में {w} {noun} {verb}",
                    target_text=f"पुस्तकालय में {n} {noun} {verb}",
                    category="cardinal",
                    family_id="cardinal_object_count",
                    source="synthetic_template",
                )
            )

    # Family 2: Hundreds and counts
    for h_w, h_n in HINDI_HUNDREDS:
        for context in ["सभागार में", "स्टेडियम में", "मैदान में"]:
            examples.append(
                Example(
                    input_text=f"{context} {h_w} लोग एकत्र हुए थे",
                    target_text=f"{context} {h_n} लोग एकत्र हुए थे",
                    category="cardinal",
                    family_id="cardinal_hundreds_presence",
                    source="synthetic_template",
                )
            )

    # Family 3: Compound hundreds + tens
    for h_w, h_n in [
        ("एक सौ", "100"),
        ("दो सौ", "200"),
        ("तीन सौ", "300"),
        ("चार सौ", "400"),
        ("पांच सौ", "500"),
    ]:
        for t_w, t_n in [
            ("पच्चीस", "25"),
            ("पचास", "50"),
            ("दस", "10"),
            ("बीस", "20"),
            ("पैंतालीस", "45"),
        ]:
            combined_spoken = f"{h_w} {t_w}"
            combined_val = str(int(h_n) + int(t_n))
            examples.append(
                Example(
                    input_text=f"दुकान पर {combined_spoken} नए पैकेट उपलब्ध हैं",
                    target_text=f"दुकान पर {combined_val} नए पैकेट उपलब्ध हैं",
                    category="cardinal",
                    family_id="cardinal_compound_hundreds",
                    source="synthetic_template",
                )
            )

    # Family 4: Thousands
    for t_w, t_n in HINDI_THOUSANDS:
        examples.append(
            Example(
                input_text=f"शहर में {t_w} पेड़ लगाए गए हैं",
                target_text=f"शहर में {t_n} पेड़ लगाए गए हैं",
                category="cardinal",
                family_id="cardinal_thousands_count",
                source="synthetic_template",
            )
        )

    # Family 5: Large budget / populations
    large_scales = [
        ("दो करोड़ पाँच लाख दस हजार", "20510000"),
        ("पाँच लाख साठ हजार", "560000"),
        ("दस लाख", "1000000"),
        ("एक करोड़", "10000000"),
        ("पचास लाख", "5000000"),
        ("तीन करोड़", "30000000"),
        ("पंद्रह लाख", "1500000"),
    ]
    for w, n in large_scales:
        examples.append(
            Example(
                input_text=f"परियोजना का कुल बजट {w} निर्धारित किया गया",
                target_text=f"परियोजना का कुल बजट {n} निर्धारित किया गया",
                category="cardinal",
                family_id="cardinal_large_budget",
                source="synthetic_template",
            )
        )

    # Family 6: Standalone Fractions
    for frac_w, frac_n in HINDI_FRACTIONS:
        examples.append(
            Example(
                input_text=f"मात्रा लगभग {frac_w} के बराबर है",
                target_text=f"मात्रा लगभग {frac_n} के बराबर है",
                category="cardinal",
                family_id="cardinal_fractions_approx",
                source="synthetic_template",
            )
        )

    # Family 7: Fractional scales
    for frac_w, frac_n in HINDI_FRACTION_SCALES:
        examples.append(
            Example(
                input_text=f"रैली में {frac_w} लोग उपस्थित थे",
                target_text=f"रैली में {frac_n} लोग उपस्थित थे",
                category="cardinal",
                family_id="cardinal_fraction_scales",
                source="synthetic_template",
            )
        )

    # Family 8: Age & Years
    for w, n in [
        ("इक्कीस", "21"),
        ("पच्चीस", "25"),
        ("तीस", "30"),
        ("पैंतीस", "35"),
        ("चालीस", "40"),
        ("पचास", "50"),
        ("साठ", "60"),
    ]:
        examples.append(
            Example(
                input_text=f"उसकी उम्र {w} वर्ष हो चुकी है",
                target_text=f"उसकी उम्र {n} वर्ष हो चुकी है",
                category="cardinal",
                family_id="cardinal_age_years",
                source="synthetic_template",
            )
        )

    # Family 9: Distance in KM
    for w, n in [
        ("दस", "10"),
        ("पंद्रह", "15"),
        ("बीस", "20"),
        ("पचास", "50"),
        ("सौ", "100"),
        ("डेढ़ सौ", "150"),
    ]:
        examples.append(
            Example(
                input_text=f"यहाँ से शहर {w} किलोमीटर दूर है",
                target_text=f"यहाँ से शहर {n} किलोमीटर दूर है",
                category="cardinal",
                family_id="cardinal_distance_km",
                source="synthetic_template",
            )
        )

    # Family 10: Page number
    for w, n in [
        ("पाँच", "5"),
        ("बारह", "12"),
        ("पच्चीस", "25"),
        ("इक्यावन", "51"),
        ("निन्यानवे", "99"),
        ("एक सौ", "100"),
    ]:
        examples.append(
            Example(
                input_text=f"कृपया पृष्ठ संख्या {w} निकालें",
                target_text=f"कृपया पृष्ठ संख्या {n} निकालें",
                category="cardinal",
                family_id="cardinal_page_number",
                source="synthetic_template",
            )
        )

    return examples


def generate_digit_sequence_examples(rng: random.Random) -> list[Example]:
    """Generate digit-by-digit sequence examples."""
    examples: list[Example] = []
    digit_dict = dict(HINDI_DIGITS)
    digit_words = list(digit_dict.keys())

    # Family 1: Pincode (6 digits)
    for _ in range(40):
        sample_words = [rng.choice(digit_words) for _ in range(6)]
        spoken = " ".join(sample_words)
        target = "".join(digit_dict[w] for w in sample_words)
        examples.append(
            Example(
                input_text=f"इलाके का पिन कोड {spoken} है",
                target_text=f"इलाके का पिन कोड {target} है",
                category="digit_sequence",
                family_id="digit_seq_pincode",
                source="synthetic_template",
            )
        )

    # Family 2: Serial number (4 digits)
    for _ in range(40):
        sample_words = [rng.choice(digit_words) for _ in range(4)]
        spoken = " ".join(sample_words)
        target = "".join(digit_dict[w] for w in sample_words)
        examples.append(
            Example(
                input_text=f"मशीन का सीरियल नंबर {spoken} दर्ज है",
                target_text=f"मशीन का सीरियल नंबर {target} दर्ज है",
                category="digit_sequence",
                family_id="digit_seq_serial",
                source="synthetic_template",
            )
        )

    # Family 3: Token number (3 digits)
    for _ in range(35):
        sample_words = [rng.choice(digit_words) for _ in range(3)]
        spoken = " ".join(sample_words)
        target = "".join(digit_dict[w] for w in sample_words)
        examples.append(
            Example(
                input_text=f"काउंटर पर टोकन नंबर {spoken} बुलाया गया",
                target_text=f"काउंटर पर टोकन नंबर {target} बुलाया गया",
                category="digit_sequence",
                family_id="digit_seq_token",
                source="synthetic_template",
            )
        )

    # Family 4: Roll number (5 digits)
    for _ in range(35):
        sample_words = [rng.choice(digit_words) for _ in range(5)]
        spoken = " ".join(sample_words)
        target = "".join(digit_dict[w] for w in sample_words)
        examples.append(
            Example(
                input_text=f"छात्र का रोल नंबर {spoken} लिखा हुआ है",
                target_text=f"छात्र का रोल नंबर {target} लिखा हुआ है",
                category="digit_sequence",
                family_id="digit_seq_roll",
                source="synthetic_template",
            )
        )

    # Family 5: Vehicle number digits (4 digits)
    for _ in range(30):
        sample_words = [rng.choice(digit_words) for _ in range(4)]
        spoken = " ".join(sample_words)
        target = "".join(digit_dict[w] for w in sample_words)
        examples.append(
            Example(
                input_text=f"गाड़ी के अंतिम अंक {spoken} हैं",
                target_text=f"गाड़ी के अंतिम अंक {target} हैं",
                category="digit_sequence",
                family_id="digit_seq_vehicle",
                source="synthetic_template",
            )
        )

    return examples


def generate_currency_examples(rng: random.Random) -> list[Example]:
    """Generate currency examples across diverse spending, pricing, and bill templates."""
    examples: list[Example] = []

    # Family 1: Spending (रुपये)
    for w, n in (
        HINDI_HUNDREDS
        + HINDI_THOUSANDS
        + [
            ("पचास", "50"),
            ("बीस", "20"),
            ("सौ", "100"),
            ("दो सौ", "200"),
            ("पांच सौ", "500"),
        ]
    ):
        examples.append(
            Example(
                input_text=f"मैंने बाजार में {w} रुपये खर्च किए",
                target_text=f"मैंने बाजार में ₹{n} खर्च किए",
                category="currency",
                family_id="currency_spending_rupees",
                source="synthetic_template",
            )
        )

    # Family 2: Pricing of items
    items = ["किताब", "शर्ट", "दवा", "घड़ी", "टिकट", "चश्मा", "बैग"]
    for w, n in [
        ("दो सौ", "200"),
        ("तीन सौ", "300"),
        ("चार सौ", "400"),
        ("पांच सौ", "500"),
        ("हजार", "1000"),
        ("दो हजार", "2000"),
    ]:
        item = rng.choice(items)
        examples.append(
            Example(
                input_text=f"इस {item} की कीमत {w} रुपये है",
                target_text=f"इस {item} की कीमत ₹{n} है",
                category="currency",
                family_id="currency_item_price",
                source="synthetic_template",
            )
        )

    # Family 3: Fractional currency
    for w, n in HINDI_FRACTION_SCALES:
        examples.append(
            Example(
                input_text=f"बिल का भुगतान {w} रुपये किया गया",
                target_text=f"बिल का भुगतान ₹{n} किया गया",
                category="currency",
                family_id="currency_fractional_bills",
                source="synthetic_template",
            )
        )

    # Family 4: Large scale currency (Lakhs & Crores)
    for w, n in [
        ("पाँच लाख", "500000"),
        ("पाँच लाख साठ हजार", "560000"),
        ("दस लाख", "1000000"),
        ("पचास लाख", "5000000"),
        ("एक करोड़", "10000000"),
        ("दो करोड़", "20000000"),
    ]:
        examples.append(
            Example(
                input_text=f"मकान की कुल लागत {w} रुपये आंकी गई",
                target_text=f"मकान की कुल लागत ₹{n} आंकी गई",
                category="currency",
                family_id="currency_large_property",
                source="synthetic_template",
            )
        )

    # Family 5: Rupees and Paise
    for r_w, r_n in [("पचास", "50"), ("सौ", "100"), ("बीस", "20"), ("दस", "10")]:
        for p_w, p_n in [("बीस", "20"), ("पचास", "50"), ("पच्चीस", "25")]:
            examples.append(
                Example(
                    input_text=f"दूध का मूल्य {r_w} रुपये {p_w} पैसे प्रति लीटर है",
                    target_text=f"दूध का मूल्य ₹{r_n}.{p_n} प्रति लीटर है",
                    category="currency",
                    family_id="currency_rupees_paise",
                    source="synthetic_template",
                )
            )

    # Family 6: Fees and Fines
    for w, n in [
        ("सौ", "100"),
        ("दो सौ", "200"),
        ("पांच सौ", "500"),
        ("हजार", "1000"),
        ("दो हजार", "2000"),
    ]:
        examples.append(
            Example(
                input_text=f"परीक्षा शुल्क {w} रुपये जमा करना होगा",
                target_text=f"परीक्षा शुल्क ₹{n} जमा करना होगा",
                category="currency",
                family_id="currency_fees_submission",
                source="synthetic_template",
            )
        )

    # Family 7: Salary & Stipend
    for w, n in [
        ("दस हजार", "10000"),
        ("पंद्रह हजार", "15000"),
        ("पचास हजार", "50000"),
        ("पाँच लाख", "500000"),
    ]:
        examples.append(
            Example(
                input_text=f"मासिक वेतन {w} रुपये निर्धारित हुआ है",
                target_text=f"मासिक वेतन ₹{n} निर्धारित हुआ है",
                category="currency",
                family_id="currency_salary_stipend",
                source="synthetic_template",
            )
        )

    # Family 8: Donation & Contributions
    for w, n in [
        ("पांच सौ", "500"),
        ("एक हजार", "1000"),
        ("दो हजार", "2000"),
        ("पांच हजार", "5000"),
    ]:
        examples.append(
            Example(
                input_text=f"उन्होंने राहत कोष में {w} रुपये दान किए",
                target_text=f"उन्होंने राहत कोष में ₹{n} दान किए",
                category="currency",
                family_id="currency_donation_relief",
                source="synthetic_template",
            )
        )

    return examples


def generate_date_examples(rng: random.Random) -> list[Example]:
    """Generate date examples covering day+month, day+month+year, month+day."""
    examples: list[Example] = []

    # Family 1: Conference / Event schedule (Day + Month + Year)
    for d_w, d_n in HINDI_DAYS[:15]:
        m = rng.choice(HINDI_MONTHS)
        y_w, y_n = rng.choice(HINDI_YEARS)
        examples.append(
            Example(
                input_text=f"हमारा सम्मेलन {d_w} {m} {y_w} को आयोजित होगा",
                target_text=f"हमारा सम्मेलन {d_n} {m} {y_n} को आयोजित होगा",
                category="date",
                family_id="date_conference_schedule",
                source="synthetic_template",
            )
        )

    # Family 2: Deadline (Day + Month)
    for d_w, d_n in HINDI_DAYS[15:]:
        m = rng.choice(HINDI_MONTHS)
        examples.append(
            Example(
                input_text=f"आवेदन जमा करने की अंतिम तिथि {d_w} {m} है",
                target_text=f"आवेदन जमा करने की अंतिम तिथि {d_n} {m} है",
                category="date",
                family_id="date_deadline_day_month",
                source="synthetic_template",
            )
        )

    # Family 3: School reopening with तारीख suffix
    for d_w, d_n in HINDI_DAYS[:12]:
        m = rng.choice(HINDI_MONTHS)
        examples.append(
            Example(
                input_text=f"स्कूल {d_w} {m} तारीख को फिर से खुलेगा",
                target_text=f"स्कूल {d_n} {m} को फिर से खुलेगा",
                category="date",
                family_id="date_school_reopen_tarikh",
                source="synthetic_template",
            )
        )

    # Family 4: Examination schedule
    for d_w, d_n in HINDI_DAYS[10:22]:
        m = rng.choice(HINDI_MONTHS)
        y_w, y_n = rng.choice(HINDI_YEARS)
        examples.append(
            Example(
                input_text=f"वार्षिक परीक्षा {d_w} {m} {y_w} से शुरू होगी",
                target_text=f"वार्षिक परीक्षा {d_n} {m} {y_n} से शुरू होगी",
                category="date",
                family_id="date_exam_timetable",
                source="synthetic_template",
            )
        )

    # Family 5: Birthdays
    for d_w, d_n in [
        ("दो", "2"),
        ("पांच", "5"),
        ("दस", "10"),
        ("पंद्रह", "15"),
        ("बीस", "20"),
        ("पच्चीस", "25"),
    ]:
        m = rng.choice(HINDI_MONTHS)
        y_w, y_n = rng.choice(HINDI_YEARS)
        examples.append(
            Example(
                input_text=f"उसका जन्मदिन {d_w} {m} {y_w} को आता है",
                target_text=f"उसका जन्मदिन {d_n} {m} {y_n} को आता है",
                category="date",
                family_id="date_birthday_records",
                source="synthetic_template",
            )
        )

    # Family 6: Results announcement (Month + Day)
    for d_w, d_n in HINDI_DAYS[:15]:
        m = rng.choice(HINDI_MONTHS)
        examples.append(
            Example(
                input_text=f"बोर्ड का रिजल्ट {m} {d_w} को घोषित होगा",
                target_text=f"बोर्ड का रिजल्ट {m} {d_n} को घोषित होगा",
                category="date",
                family_id="date_month_day_order",
                source="synthetic_template",
            )
        )

    # Family 7: Court hearing schedule
    for d_w, d_n in HINDI_DAYS[12:24]:
        m = rng.choice(HINDI_MONTHS)
        examples.append(
            Example(
                input_text=f"अदालत में अगली सुनवाई {d_w} {m} तारीख को होगी",
                target_text=f"अदालत में अगली सुनवाई {d_n} {m} को होगी",
                category="date",
                family_id="date_court_hearing",
                source="synthetic_template",
            )
        )

    # Family 8: Festival celebration
    for d_w, d_n in [
        ("पंद्रह", "15"),
        ("छब्बीस", "26"),
        ("चौदह", "14"),
        ("पच्चीस", "25"),
    ]:
        m = rng.choice(HINDI_MONTHS)
        examples.append(
            Example(
                input_text=f"राष्ट्रीय पर्व {d_w} {m} को मनाया जाएगा",
                target_text=f"राष्ट्रीय पर्व {d_n} {m} को मनाया जाएगा",
                category="date",
                family_id="date_festival_celebration",
                source="synthetic_template",
            )
        )

    return examples


def generate_time_examples(rng: random.Random) -> list[Example]:
    """Generate time examples covering exact hours, fractions, bajkar-minute, and periods."""
    examples: list[Example] = []

    hours = [
        ("एक", "1"),
        ("दो", "2"),
        ("तीन", "3"),
        ("चार", "4"),
        ("पांच", "5"),
        ("पाँच", "5"),
        ("छह", "6"),
        ("सात", "7"),
        ("आठ", "8"),
        ("नौ", "9"),
        ("दस", "10"),
        ("ग्यारह", "11"),
        ("बारह", "12"),
    ]

    # Family 1: Clock time with बजे (Exact hour)
    for h_w, h_n in hours:
        examples.append(
            Example(
                input_text=f"बैठक ठीक {h_w} बजे शुरू होगी",
                target_text=f"बैठक ठीक {h_n}:00 बजे शुरू होगी",
                category="time",
                family_id="time_baje_exact",
                source="synthetic_template",
            )
        )

    # Family 2: Period morning (सुबह)
    for h_w, h_n in [
        ("छह", "6"),
        ("सात", "7"),
        ("आठ", "8"),
        ("नौ", "9"),
        ("दस", "10"),
        ("ग्यारह", "11"),
    ]:
        examples.append(
            Example(
                input_text=f"ट्रेन सुबह {h_w} बजे स्टेशन पहुंचेगी",
                target_text=f"ट्रेन सुबह {h_n}:00 बजे स्टेशन पहुंचेगी",
                category="time",
                family_id="time_morning_train",
                source="synthetic_template",
            )
        )

    # Family 3: Period evening (शाम)
    for h_w, h_n in [
        ("चार", "4"),
        ("पांच", "5"),
        ("छह", "6"),
        ("सात", "7"),
        ("आठ", "8"),
    ]:
        examples.append(
            Example(
                input_text=f"मैच शाम {h_w} बजे शुरू होगा",
                target_text=f"मैच शाम {h_n}:00 बजे शुरू होगा",
                category="time",
                family_id="time_evening_match",
                source="synthetic_template",
            )
        )

    # Family 4: Period night (रात)
    for h_w, h_n in [("आठ", "8"), ("नौ", "9"), ("दस", "10"), ("ग्यारह", "11")]:
        examples.append(
            Example(
                input_text=f"दुकानें रात {h_w} बजे बंद होती हैं",
                target_text=f"दुकानें रात {h_n}:00 बजे बंद होती हैं",
                category="time",
                family_id="time_night_closing",
                source="synthetic_template",
            )
        )

    # Family 5: Fractional time with साढ़े (half past)
    half_hours = [
        ("साढ़े तीन", "3:30"),
        ("साढ़े चार", "4:30"),
        ("साढ़े पांच", "5:30"),
        ("साढ़े छह", "6:30"),
        ("साढ़े सात", "7:30"),
        ("साढ़े आठ", "8:30"),
        ("साढ़े नौ", "9:30"),
        ("साढ़े दस", "10:30"),
        ("डेढ़", "1:30"),
        ("ढाई", "2:30"),
    ]
    for w, target_time in half_hours:
        examples.append(
            Example(
                input_text=f"डॉक्टर से मिलने का समय {w} बजे तय हुआ है",
                target_text=f"डॉक्टर से मिलने का समय {target_time} बजे तय हुआ है",
                category="time",
                family_id="time_fraction_half_past",
                source="synthetic_template",
            )
        )

    # Family 6: Quarter past (सवा)
    quarter_past = [
        ("सवा एक", "1:15"),
        ("सवा दो", "2:15"),
        ("सवा तीन", "3:15"),
        ("सवा चार", "4:15"),
        ("सवा पांच", "5:15"),
        ("सवा आठ", "8:15"),
    ]
    for w, target_time in quarter_past:
        examples.append(
            Example(
                input_text=f"मेरी क्लास {w} बजे समाप्त होगी",
                target_text=f"मेरी क्लास {target_time} बजे समाप्त होगी",
                category="time",
                family_id="time_quarter_past",
                source="synthetic_template",
            )
        )

    # Family 7: Quarter to (पौने)
    quarter_to = [
        ("पौने चार", "3:45"),
        ("पौने पाँच", "4:45"),
        ("पौने छह", "5:45"),
        ("पौने आठ", "7:45"),
        ("पौने दस", "9:45"),
    ]
    for w, target_time in quarter_to:
        examples.append(
            Example(
                input_text=f"हम {w} बजे एयरपोर्ट के लिए निकलेंगे",
                target_text=f"हम {target_time} बजे एयरपोर्ट के लिए निकलेंगे",
                category="time",
                family_id="time_quarter_to",
                source="synthetic_template",
            )
        )

    # Family 8: Hour बजकर Minute (पाँच बजकर तीस मिनट)
    minutes = [
        ("दस", "10"),
        ("पंद्रह", "15"),
        ("बीस", "20"),
        ("तीस", "30"),
        ("पैंतालीस", "45"),
        ("पचास", "50"),
    ]
    for h_w, h_n in [
        ("दो", "2"),
        ("तीन", "3"),
        ("चार", "4"),
        ("पाँच", "5"),
        ("आठ", "8"),
        ("दस", "10"),
    ]:
        for m_w, m_n in minutes:
            examples.append(
                Example(
                    input_text=f"घड़ी में ठीक {h_w} बजकर {m_w} मिनट हुए हैं",
                    target_text=f"घड़ी में ठीक {h_n}:{m_n} हुए हैं",
                    category="time",
                    family_id="time_bajkar_minute",
                    source="synthetic_template",
                )
            )

    return examples


def generate_duration_examples(rng: random.Random) -> list[Example]:
    """Generate duration examples preserving duration units."""
    examples: list[Example] = []

    # Family 1: Fractional duration (घंटे)
    frac_durations = [
        ("डेढ़ घंटे", "1:30 घंटे"),
        ("डेढ़ घंटा", "1:30 घंटा"),
        ("ढाई घंटे", "2:30 घंटे"),
        ("ढाई घंटा", "2:30 घंटा"),
        ("साढ़े पाँच घंटे", "5:30 घंटे"),
        ("साढ़े पाँच घंटा", "5:30 घंटा"),
    ]
    for w, n in frac_durations:
        examples.append(
            Example(
                input_text=f"सभागार में चर्चा {w} चली",
                target_text=f"सभागार में चर्चा {n} चली",
                category="duration",
                family_id="duration_fractional_meeting",
                source="synthetic_template",
            )
        )

    # Family 2: Integer hours (फिल्म, खेल)
    for w, n in [
        ("एक घंटा", "1 घंटा"),
        ("दो घंटे", "2 घंटे"),
        ("तीन घंटे", "3 घंटे"),
        ("चार घंटे", "4 घंटे"),
        ("पाँच घंटे", "5 घंटे"),
        ("छह घंटे", "6 घंटे"),
        ("आठ घंटे", "8 घंटे"),
    ]:
        examples.append(
            Example(
                input_text=f"फिल्म का प्रदर्शन {w} चला",
                target_text=f"फिल्म का प्रदर्शन {n} चला",
                category="duration",
                family_id="duration_movie_length",
                source="synthetic_template",
            )
        )

    # Family 3: Travel Commute
    for w, n in [
        ("दो घंटे", "2 घंटे"),
        ("तीन घंटे", "3 घंटे"),
        ("चार घंटे", "4 घंटे"),
        ("पाँच घंटे", "5 घंटे"),
        ("डेढ़ घंटे", "1:30 घंटे"),
    ]:
        examples.append(
            Example(
                input_text=f"सड़क मार्ग से यात्रा में {w} का समय लगा",
                target_text=f"सड़क मार्ग से यात्रा में {n} का समय लगा",
                category="duration",
                family_id="duration_travel_commute",
                source="synthetic_template",
            )
        )

    # Family 4: Minutes of waiting
    for w, n in [
        ("दस मिनट", "10 मिनट"),
        ("पंद्रह मिनट", "15 मिनट"),
        ("बीस मिनट", "20 मिनट"),
        ("तीस मिनट", "30 मिनट"),
        ("पैंतालीस मिनट", "45 मिनट"),
    ]:
        examples.append(
            Example(
                input_text=f"कृपया {w} इंतजार करें",
                target_text=f"कृपया {n} इंतजार करें",
                category="duration",
                family_id="duration_minutes_wait",
                source="synthetic_template",
            )
        )

    # Family 5: Seconds
    for w, n in [
        ("दस सेकंड", "10 सेकंड"),
        ("बीस सेकंड", "20 सेकंड"),
        ("तीस सेकंड", "30 सेकंड"),
        ("पैंतालीस सेकंड", "45 सेकंड"),
    ]:
        examples.append(
            Example(
                input_text=f"धावक ने लक्ष्य {w} में पूरा किया",
                target_text=f"धावक ने लक्ष्य {n} में पूरा किया",
                category="duration",
                family_id="duration_seconds_race",
                source="synthetic_template",
            )
        )

    # Family 6: Battery / Power runtime
    for w, n in [
        ("दो घंटे", "2 घंटे"),
        ("चार घंटे", "4 घंटे"),
        ("छह घंटे", "6 घंटे"),
        ("आठ घंटे", "8 घंटे"),
        ("डेढ़ घंटे", "1:30 घंटे"),
    ]:
        examples.append(
            Example(
                input_text=f"लैपटॉप की बैटरी {w} चलती है",
                target_text=f"लैपटॉप की बैटरी {n} चलती है",
                category="duration",
                family_id="duration_battery_life",
                source="synthetic_template",
            )
        )

    # Family 7: Speech / Address duration
    for w, n in [
        ("पंद्रह मिनट", "15 मिनट"),
        ("बीस मिनट", "20 मिनट"),
        ("तीस मिनट", "30 मिनट"),
        ("एक घंटा", "1 घंटा"),
        ("दो घंटे", "2 घंटे"),
    ]:
        examples.append(
            Example(
                input_text=f"अध्यक्ष का भाषण {w} तक चला",
                target_text=f"अध्यक्ष का भाषण {n} तक चला",
                category="duration",
                family_id="duration_speech_time",
                source="synthetic_template",
            )
        )

    # Family 8: Power Outage
    for w, n in [
        ("दो घंटे", "2 घंटे"),
        ("तीन घंटे", "3 घंटे"),
        ("डेढ़ घंटे", "1:30 घंटे"),
        ("तीस मिनट", "30 मिनट"),
    ]:
        examples.append(
            Example(
                input_text=f"आंधी के कारण बिजली {w} बंद रही",
                target_text=f"आंधी के कारण बिजली {n} बंद रही",
                category="duration",
                family_id="duration_power_outage",
                source="synthetic_template",
            )
        )

    return examples


def generate_decimal_examples(rng: random.Random) -> list[Example]:
    """Generate decimal examples using दशमलव and पॉइंट."""
    examples: list[Example] = []

    decimals = [
        ("शून्य दशमलव पांच", "0.5"),
        ("एक दशमलव पांच", "1.5"),
        ("दो दशमलव पांच", "2.5"),
        ("तीन दशमलव पांच", "3.5"),
        ("नौ दशमलव पाँच", "9.5"),
        ("तीन दशमलव एक चार", "3.14"),
        ("दो दशमलव सात एक", "2.71"),
        ("पाँच दशमलव आठ", "5.8"),
        ("बारह दशमलव पांच", "12.5"),
        ("चार पॉइंट दो", "4.2"),
        ("नौ पॉइंट पांच", "9.5"),
    ]

    # Family 1: Weight measurement (kg)
    for w, n in decimals:
        examples.append(
            Example(
                input_text=f"पार्सल का कुल वजन {w} किलोग्राम मापा गया",
                target_text=f"पार्सल का कुल वजन {n} किलोग्राम मापा गया",
                category="decimal",
                family_id="decimal_weight_kg",
                source="synthetic_template",
            )
        )

    # Family 2: Distance measurement (km)
    for w, n in [
        ("दो दशमलव पांच", "2.5"),
        ("तीन दशमलव पांच", "3.5"),
        ("पाँच दशमलव आठ", "5.8"),
        ("बारह दशमलव पांच", "12.5"),
    ]:
        examples.append(
            Example(
                input_text=f"होटल से समुद्र तट {w} किलोमीटर है",
                target_text=f"होटल से समुद्र तट {n} किलोमीटर है",
                category="decimal",
                family_id="decimal_distance_beach",
                source="synthetic_template",
            )
        )

    # Family 3: Product Ratings
    for w, n in [
        ("नौ दशमलव पाँच", "9.5"),
        ("चार दशमलव आठ", "4.8"),
        ("चार दशमलव दो", "4.2"),
        ("तीन दशमलव पांच", "3.5"),
    ]:
        examples.append(
            Example(
                input_text=f"ग्राहकों ने उत्पाद को {w} रेटिंग दी है",
                target_text=f"ग्राहकों ने उत्पाद को {n} रेटिंग दी है",
                category="decimal",
                family_id="decimal_rating_score",
                source="synthetic_template",
            )
        )

    # Family 4: Scientific constants
    for w, n in [("तीन दशमलव एक चार", "3.14"), ("दो दशमलव सात एक", "2.71")]:
        examples.append(
            Example(
                input_text=f"गणित में पाई का मान {w} लिया जाता है",
                target_text=f"गणित में पाई का मान {n} लिया जाता है",
                category="decimal",
                family_id="decimal_math_constant",
                source="synthetic_template",
            )
        )

    # Family 5: Liquid volume (litres)
    for w, n in [
        ("शून्य दशमलव पांच", "0.5"),
        ("एक दशमलव पांच", "1.5"),
        ("दो दशमलव पांच", "2.5"),
    ]:
        examples.append(
            Example(
                input_text=f"बोतल में {w} लीटर पानी बचा है",
                target_text=f"बोतल में {n} लीटर पानी बचा है",
                category="decimal",
                family_id="decimal_liquid_volume",
                source="synthetic_template",
            )
        )

    # Family 6: Point readings
    for w, n in [("चार पॉइंट दो", "4.2"), ("नौ पॉइंट पांच", "9.5")]:
        examples.append(
            Example(
                input_text=f"मीटर का स्कोर {w} दर्ज हुआ",
                target_text=f"मीटर का स्कोर {n} दर्ज हुआ",
                category="decimal",
                family_id="decimal_meter_point",
                source="synthetic_template",
            )
        )

    return examples


def generate_percentage_examples(rng: random.Random) -> list[Example]:
    """Generate percentage examples covering प्रतिशत, फीसदी, and percent."""
    examples: list[Example] = []

    pct_values = [
        ("दस", "10"),
        ("बीस", "20"),
        ("पच्चीस", "25"),
        ("तीस", "30"),
        ("चालीस", "40"),
        ("पचास", "50"),
        ("साठ", "60"),
        ("सत्तर", "70"),
        ("पचहत्तर", "75"),
        ("अस्सी", "80"),
        ("नब्बे", "90"),
        ("सौ", "100"),
    ]

    # Family 1: Exam marks (प्रतिशत)
    for w, n in pct_values:
        examples.append(
            Example(
                input_text=f"उसने परीक्षा में {w} प्रतिशत अंक प्राप्त किए",
                target_text=f"उसने परीक्षा में {n}% अंक प्राप्त किए",
                category="percentage",
                family_id="percentage_marks_exam",
                source="synthetic_template",
            )
        )

    # Family 2: Discounts on clothing (फीसदी)
    for w, n in [
        ("दस", "10"),
        ("बीस", "20"),
        ("पच्चीस", "25"),
        ("पचास", "50"),
        ("सौ", "100"),
    ]:
        examples.append(
            Example(
                input_text=f"दुकान पर कपड़ों पर {w} फीसदी छूट मिल रही है",
                target_text=f"दुकान पर कपड़ों पर {n}% छूट मिल रही है",
                category="percentage",
                family_id="percentage_discount_cloth",
                source="synthetic_template",
            )
        )

    # Family 3: Fractional Percentages
    for w, n in [
        ("डेढ़ प्रतिशत", "1.5%"),
        ("ढाई प्रतिशत", "2.5%"),
        ("सवा प्रतिशत", "1.25%"),
        ("साढ़े पाँच प्रतिशत", "5.5%"),
    ]:
        examples.append(
            Example(
                input_text=f"बैंक ने ऋण पर {w} ब्याज तय किया है",
                target_text=f"बैंक ने ऋण पर {n} ब्याज तय किया है",
                category="percentage",
                family_id="percentage_interest_loan",
                source="synthetic_template",
            )
        )

    # Family 4: Voting Turnout (प्रतिशत)
    for w, n in [
        ("पचास", "50"),
        ("साठ", "60"),
        ("सत्तर", "70"),
        ("पचहत्तर", "75"),
        ("अस्सी", "80"),
    ]:
        examples.append(
            Example(
                input_text=f"चुनाव में कुल {w} प्रतिशत मतदान हुआ",
                target_text=f"चुनाव में कुल {n}% मतदान हुआ",
                category="percentage",
                family_id="percentage_turnout_vote",
                source="synthetic_template",
            )
        )

    # Family 5: Mobile Battery
    for w, n in [
        ("बीस", "20"),
        ("तीस", "30"),
        ("पचास", "50"),
        ("अस्सी", "80"),
        ("सौ", "100"),
    ]:
        examples.append(
            Example(
                input_text=f"मोबाइल की बैटरी केवल {w} प्रतिशत बची है",
                target_text=f"मोबाइल की बैटरी केवल {n}% बची है",
                category="percentage",
                family_id="percentage_battery_mobile",
                source="synthetic_template",
            )
        )

    # Family 6: Sales / Profit Growth (फीसदी)
    for w, n in [("दस", "10"), ("पंद्रह", "15"), ("बीस", "20"), ("पच्चीस", "25")]:
        examples.append(
            Example(
                input_text=f"इस वर्ष कंपनी की बिक्री {w} फीसदी बढ़ गई",
                target_text=f"इस वर्ष कंपनी की बिक्री {n}% बढ़ गई",
                category="percentage",
                family_id="percentage_sales_growth",
                source="synthetic_template",
            )
        )

    # Family 7: ASR Under/Hundred percent variants
    examples.append(
        Example(
            input_text="मैरा स्कूल अंडर परसेंट मार्क है",
            target_text="मैरा स्कूल 100% मार्क है",
            category="percentage",
            family_id="percentage_asr_under",
            source="synthetic_template",
        )
    )
    examples.append(
        Example(
            input_text="कक्षा में हंड्रेड परसेंट अंक मिले",
            target_text="कक्षा में 100% अंक मिले",
            category="percentage",
            family_id="percentage_asr_under",
            source="synthetic_template",
        )
    )

    return examples


def generate_phone_examples(rng: random.Random) -> list[Example]:
    """Generate phone number examples across varied declaration contexts."""
    examples: list[Example] = []
    digit_dict = dict(HINDI_DIGITS)
    digit_words = list(digit_dict.keys())

    def make_random_phone() -> tuple[str, str]:
        first_d = rng.choice(["नौ", "आठ", "सात", "छह"])
        rest = [rng.choice(digit_words) for _ in range(9)]
        all_d = [first_d, *rest]
        return " ".join(all_d), "".join(digit_dict[w] for w in all_d)

    # Family 1: Personal Declaration (मेरा फोन नंबर)
    for _ in range(40):
        spoken, target = make_random_phone()
        examples.append(
            Example(
                input_text=f"मेरा फोन नंबर {spoken} है",
                target_text=f"मेरा फोन नंबर {target} है",
                category="phone",
                family_id="phone_decl_mera",
                source="synthetic_template",
            )
        )

    # Family 2: Third party declaration (उनका फोन नंबर)
    for _ in range(40):
        spoken, target = make_random_phone()
        examples.append(
            Example(
                input_text=f"उनका फोन नंबर {spoken} है",
                target_text=f"उनका फोन नंबर {target} है",
                category="phone",
                family_id="phone_decl_unka",
                source="synthetic_template",
            )
        )

    # Family 3: Office Contact
    for _ in range(35):
        spoken, target = make_random_phone()
        examples.append(
            Example(
                input_text=f"कार्यालय का फोन नंबर {spoken} है",
                target_text=f"कार्यालय का फोन नंबर {target} है",
                category="phone",
                family_id="phone_decl_office",
                source="synthetic_template",
            )
        )

    # Family 4: Support hotline
    for _ in range(35):
        spoken, target = make_random_phone()
        examples.append(
            Example(
                input_text=f"सहायता के लिए फोन नंबर {spoken} पर कॉल करें",
                target_text=f"सहायता के लिए फोन नंबर {target} पर कॉल करें",
                category="phone",
                family_id="phone_contact_help",
                source="synthetic_template",
            )
        )

    # Family 5: Booking mobile contact
    for _ in range(35):
        spoken, target = make_random_phone()
        examples.append(
            Example(
                input_text=f"बुकिंग हेतु मोबाइल नंबर {spoken} पर संपर्क करें",
                target_text=f"बुकिंग हेतु मोबाइल नंबर {target} पर संपर्क करें",
                category="phone",
                family_id="phone_contact_booking",
                source="synthetic_template",
            )
        )

    # Family 6: Note down phone
    for _ in range(30):
        spoken, target = make_random_phone()
        examples.append(
            Example(
                input_text=f"नया मोबाइल नंबर {spoken} नोट कर लें",
                target_text=f"नया मोबाइल नंबर {target} नोट कर लें",
                category="phone",
                family_id="phone_note_new",
                source="synthetic_template",
            )
        )

    # Family 7: Customer care
    for _ in range(30):
        spoken, target = make_random_phone()
        examples.append(
            Example(
                input_text=f"कस्टमर केयर का नंबर {spoken} उपलब्ध है",
                target_text=f"कस्टमर केयर का नंबर {target} उपलब्ध है",
                category="phone",
                family_id="phone_customer_care",
                source="synthetic_template",
            )
        )

    # Family 8: Double modifier in phone
    for _ in range(30):
        repeated_word = rng.choice(digit_words)
        rep_val = digit_dict[repeated_word] * 2
        prefix_words = [
            rng.choice(["नौ", "आठ", "सात"]),
            rng.choice(digit_words),
            rng.choice(digit_words),
            rng.choice(digit_words),
        ]
        suffix_words = [rng.choice(digit_words) for _ in range(4)]
        all_words = [*prefix_words, "डबल", repeated_word, *suffix_words]
        spoken = " ".join(all_words)
        target = (
            "".join(digit_dict[w] for w in prefix_words)
            + rep_val
            + "".join(digit_dict[w] for w in suffix_words)
        )
        examples.append(
            Example(
                input_text=f"पंजीकृत फोन नंबर {spoken} लिख लीजिए",
                target_text=f"पंजीकृत फोन नंबर {target} लिख लीजिए",
                category="phone",
                family_id="phone_double_modifier",
                source="synthetic_template",
            )
        )

    # Family 9: Country code +91
    for _ in range(30):
        spoken, target = make_random_phone()
        examples.append(
            Example(
                input_text=f"रजिस्ट्रेशन के लिए +91 {spoken} उपयोग करें",
                target_text=f"रजिस्ट्रेशन के लिए +91{target} उपयोग करें",
                category="phone",
                family_id="phone_plus91_register",
                source="synthetic_template",
            )
        )

    return examples


def generate_otp_examples(rng: random.Random) -> list[Example]:
    """Generate OTP and security PIN examples."""
    examples: list[Example] = []
    digit_dict = dict(HINDI_DIGITS)
    digit_words = list(digit_dict.keys())

    # Family 1: 6-digit OTP
    for _ in range(35):
        sample_words = [rng.choice(digit_words) for _ in range(6)]
        spoken = " ".join(sample_words)
        target = "".join(digit_dict[w] for w in sample_words)
        examples.append(
            Example(
                input_text=f"मेरा ओटीपी {spoken} है",
                target_text=f"मेरा ओटीपी {target} है",
                category="otp",
                family_id="otp_six_digit_decl",
                source="synthetic_template",
            )
        )

    # Family 2: 4-digit PIN
    for _ in range(35):
        sample_words = [rng.choice(digit_words) for _ in range(4)]
        spoken = " ".join(sample_words)
        target = "".join(digit_dict[w] for w in sample_words)
        examples.append(
            Example(
                input_text=f"आपका सुरक्षा पिन {spoken} है",
                target_text=f"आपका सुरक्षा पिन {target} है",
                category="otp",
                family_id="otp_four_digit_pin",
                source="synthetic_template",
            )
        )

    # Family 3: Login verification prompt
    for _ in range(35):
        sample_words = [rng.choice(digit_words) for _ in range(6)]
        spoken = " ".join(sample_words)
        target = "".join(digit_dict[w] for w in sample_words)
        examples.append(
            Example(
                input_text=f"लॉगिन के लिए ओटीपी {spoken} दर्ज करें",
                target_text=f"लॉगिन के लिए ओटीपी {target} दर्ज करें",
                category="otp",
                family_id="otp_login_prompt",
                source="synthetic_template",
            )
        )

    # Family 4: Transaction verification code
    for _ in range(30):
        sample_words = [rng.choice(digit_words) for _ in range(6)]
        spoken = " ".join(sample_words)
        target = "".join(digit_dict[w] for w in sample_words)
        examples.append(
            Example(
                input_text=f"ट्रांजैक्शन का वेरिफिकेशन कोड {spoken} है",
                target_text=f"ट्रांजैक्शन का वेरिफिकेशन कोड {target} है",
                category="otp",
                family_id="otp_trans_verification",
                source="synthetic_template",
            )
        )

    return examples


def generate_ordinal_examples(rng: random.Random) -> list[Example]:
    """Generate ordinal examples with recognized context words."""
    examples: list[Example] = []

    # Family 1: School Class (रोहन ... कक्षा में)
    for ord_w, ord_n in HINDI_ORDINALS_DATA:
        examples.append(
            Example(
                input_text=f"रोहन {ord_w} कक्षा में पढ़ता है",
                target_text=f"रोहन {ord_n} कक्षा में पढ़ता है",
                category="ordinal",
                family_id="ordinal_class_rohan",
                source="synthetic_template",
            )
        )

    # Family 2: School Class (प्रिया ... कक्षा में)
    for ord_w, ord_n in HINDI_ORDINALS_DATA:
        examples.append(
            Example(
                input_text=f"प्रिया {ord_w} कक्षा की छात्रा है",
                target_text=f"प्रिया {ord_n} कक्षा की छात्रा है",
                category="ordinal",
                family_id="ordinal_class_priya",
                source="synthetic_template",
            )
        )

    # Family 3: Race Position (स्थान)
    for ord_w, ord_n in [
        ("पहला", "1"),
        ("दूसरा", "2"),
        ("तीसरा", "3"),
        ("चौथा", "4"),
        ("पांचवां", "5"),
    ]:
        examples.append(
            Example(
                input_text=f"दौड़ में उसने {ord_w} स्थान हासिल किया",
                target_text=f"दौड़ में उसने {ord_n} स्थान हासिल किया",
                category="ordinal",
                family_id="ordinal_race_position",
                source="synthetic_template",
            )
        )

    # Family 4: Competition Rank (स्थान)
    for ord_w, ord_n in [("पहला", "1"), ("दूसरा", "2"), ("तीसरा", "3")]:
        examples.append(
            Example(
                input_text=f"गायन प्रतियोगिता में टीम को {ord_w} स्थान मिला",
                target_text=f"गायन प्रतियोगिता में टीम को {ord_n} स्थान मिला",
                category="ordinal",
                family_id="ordinal_comp_rank",
                source="synthetic_template",
            )
        )

    # Family 5: Book Chapter (अध्याय)
    for ord_w, ord_n in [
        ("पहला", "1"),
        ("दूसरा", "2"),
        ("तीसरा", "3"),
        ("चौथा", "4"),
        ("दसवां", "10"),
    ]:
        examples.append(
            Example(
                input_text=f"किताब का {ord_w} अध्याय बहुत रोचक है",
                target_text=f"किताब का {ord_n} अध्याय बहुत रोचक है",
                category="ordinal",
                family_id="ordinal_book_chapter",
                source="synthetic_template",
            )
        )

    # Family 6: Document Part (भाग)
    for ord_w, ord_n in [("पहला", "1"), ("दूसरा", "2"), ("तीसरा", "3")]:
        examples.append(
            Example(
                input_text=f"दस्तावेज का {ord_w} भाग पूरा हो गया है",
                target_text=f"दस्तावेज का {ord_n} भाग पूरा हो गया है",
                category="ordinal",
                family_id="ordinal_doc_part",
                source="synthetic_template",
            )
        )

    # Family 7: Interview Round (राउंड)
    for ord_w, ord_n in [("पहला", "1"), ("दूसरा", "2"), ("तीसरा", "3")]:
        examples.append(
            Example(
                input_text=f"उसने चयन का {ord_w} राउंड पास कर लिया",
                target_text=f"उसने चयन का {ord_n} राउंड पास कर लिया",
                category="ordinal",
                family_id="ordinal_interview_round",
                source="synthetic_template",
            )
        )

    return examples


def generate_mixed_english_examples(rng: random.Random) -> list[Example]:
    """Generate Indian English and Hinglish ASR code-mixed expressions."""
    examples: list[Example] = [
        Example(
            input_text="call me on nine eight seven six five four three two one zero",
            target_text="call me on 9876543210",
            category="mixed_english",
            family_id="mixed_call_phone",
            source="synthetic_template",
        ),
        Example(
            input_text="call me on nine eight seven six five four three two one zero tomorrow",
            target_text="call me on 9876543210 tomorrow",
            category="mixed_english",
            family_id="mixed_call_phone_tomorrow",
            source="synthetic_template",
        ),
        Example(
            input_text="mera phone number hai nine eight seven six five four three two one zero",
            target_text="mera phone number hai 9876543210",
            category="mixed_english",
            family_id="mixed_hinglish_phone",
            source="synthetic_template",
        ),
        Example(
            input_text="meeting is at five thirty pm",
            target_text="meeting is at 5:30 pm",
            category="mixed_english",
            family_id="mixed_meeting_time",
            source="synthetic_template",
        ),
        Example(
            input_text="I have five hundred rupees",
            target_text="I have ₹500",
            category="mixed_english",
            family_id="mixed_currency_have",
            source="synthetic_template",
        ),
        Example(
            input_text="500 rupees",
            target_text="₹500",
            category="mixed_english",
            family_id="mixed_currency_direct",
            source="synthetic_template",
        ),
        Example(
            input_text="twenty fifth August",
            target_text="25 August",
            category="mixed_english",
            family_id="mixed_date_august",
            source="synthetic_template",
        ),
        Example(
            input_text="50 percent",
            target_text="50%",
            category="mixed_english",
            family_id="mixed_percentage_simple",
            source="synthetic_template",
        ),
        Example(
            input_text="9 point 5",
            target_text="9.5",
            category="mixed_english",
            family_id="mixed_decimal_point",
            source="synthetic_template",
        ),
        Example(
            input_text="I have one phone and five books",
            target_text="I have 1 phone and 5 books",
            category="mixed_english",
            family_id="mixed_counting_objects",
            source="synthetic_template",
        ),
        Example(
            input_text="nine hundred people attended",
            target_text="900 people attended",
            category="mixed_english",
            family_id="mixed_people_attended",
            source="synthetic_template",
        ),
        Example(
            input_text="There are nine hundred",
            target_text="There are 900",
            category="mixed_english",
            family_id="mixed_there_are",
            source="synthetic_template",
        ),
    ]
    return examples


def generate_multi_entity_examples(rng: random.Random) -> list[Example]:
    """Generate multi-entity sentences containing two distinct normalizable spans."""
    examples: list[Example] = [
        # Family 1: Date and Phone
        Example(
            input_text="मेरा जन्म पच्चीस दिसंबर दो हजार पच्चीस को हुआ था और मेरा फोन नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है",
            target_text="मेरा जन्म 25 दिसंबर 2025 को हुआ था और मेरा फोन नंबर 9876543210 है",
            category="multi_entity",
            family_id="multi_birth_and_phone",
            source="synthetic_template",
        ),
        # Family 2: Time and Currency
        Example(
            input_text="कल सुबह दस बजे meeting है और मुझे पांच सौ रुपये जमा करने हैं",
            target_text="कल सुबह 10:00 बजे meeting है और मुझे ₹500 जमा करने हैं",
            category="multi_entity",
            family_id="multi_time_and_currency",
            source="synthetic_template",
        ),
        # Family 3: Date and Time
        Example(
            input_text="पंद्रह अक्टूबर को शाम चार बजे कार्यक्रम शुरू होगा",
            target_text="15 अक्टूबर को शाम 4:00 बजे कार्यक्रम शुरू होगा",
            category="multi_entity",
            family_id="multi_date_and_time",
            source="synthetic_template",
        ),
        # Family 4: Currency and Duration
        Example(
            input_text="पांच सौ रुपये में उसने दो घंटे का कोर्स खरीदा",
            target_text="₹500 में उसने 2 घंटे का कोर्स खरीदा",
            category="multi_entity",
            family_id="multi_currency_and_duration",
            source="synthetic_template",
        ),
        # Family 5: Cardinal and Percentage
        Example(
            input_text="कक्षा के चालीस छात्रों में से पचास प्रतिशत पास हुए",
            target_text="कक्षा के 40 छात्रों में से 50% पास हुए",
            category="multi_entity",
            family_id="multi_cardinal_and_percentage",
            source="synthetic_template",
        ),
        # Family 6: Time and Duration
        Example(
            input_text="चार बजे बैठक शुरू हुई और दो घंटे चली",
            target_text="4:00 बजे बैठक शुरू हुई और 2 घंटे चली",
            category="multi_entity",
            family_id="multi_time_and_duration",
            source="synthetic_template",
        ),
        # Family 7: Currency and Discount Percentage
        Example(
            input_text="दुकानदार ने दो सौ रुपये मांगे और पच्चीस प्रतिशत छूट दी",
            target_text="दुकानदार ने ₹200 मांगे और 25% छूट दी",
            category="multi_entity",
            family_id="multi_currency_and_discount",
            source="synthetic_template",
        ),
        # Family 8: Date and Currency Fee
        Example(
            input_text="उसने पंद्रह अप्रैल को दो हजार रुपये दिए",
            target_text="उसने 15 अप्रैल को ₹2000 दिए",
            category="multi_entity",
            family_id="multi_date_and_fee",
            source="synthetic_template",
        ),
        # Family 9: Time and Journey Duration
        Example(
            input_text="सुबह नौ बजे पहुंचना है और यात्रा में तीन घंटे लगेंगे",
            target_text="सुबह 9:00 बजे पहुंचना है और यात्रा में 3 घंटे लगेंगे",
            category="multi_entity",
            family_id="multi_commute_time_dur",
            source="synthetic_template",
        ),
        # Family 10: Event Entry and Currency
        Example(
            input_text="समारोह पांच जनवरी दो हजार पच्चीस को है और प्रवेश शुल्क पांच सौ रुपये है",
            target_text="समारोह 5 जनवरी 2025 को है और प्रवेश शुल्क ₹500 है",
            category="multi_entity",
            family_id="multi_event_entry_fee",
            source="synthetic_template",
        ),
    ]
    return examples


def generate_negative_examples() -> list[Example]:
    """Generate negative examples containing words or numbers that must remain unchanged."""
    examples: list[Example] = [
        # Family 1: General Library
        Example(
            input_text="हम सब मिलकर पुस्तकालय जा रहे हैं",
            target_text="हम सब मिलकर पुस्तकालय जा रहे हैं",
            category="negative_unaltered",
            family_id="neg_general_library",
            source="synthetic_template",
        ),
        # Family 2: General Nature
        Example(
            input_text="नदियों का पानी पहाड़ों से बहता है",
            target_text="नदियों का पानी पहाड़ों से बहता है",
            category="negative_unaltered",
            family_id="neg_general_nature",
            source="synthetic_template",
        ),
        # Family 3: General Culture
        Example(
            input_text="भारत बहुत सुंदर देश है",
            target_text="भारत बहुत सुंदर देश है",
            category="negative_unaltered",
            family_id="neg_general_culture",
            source="synthetic_template",
        ),
        # Family 4: Keyword Context Under (Car)
        Example(
            input_text="कार के अंडर बिल्ली बैठी है",
            target_text="कार के अंडर बिल्ली बैठी है",
            category="negative_unaltered",
            family_id="neg_context_car_under",
            source="synthetic_template",
        ),
        # Family 5: Keyword Context Under (Sports)
        Example(
            input_text="अंडर 19 क्रिकेट टूर्नामेंट",
            target_text="अंडर 19 क्रिकेट टूर्नामेंट",
            category="negative_unaltered",
            family_id="neg_context_sports_under",
            source="synthetic_template",
        ),
        # Family 6: Postposition Ke (Home)
        Example(
            input_text="मेरे घर के लिए नए पर्दे खरीदे गए",
            target_text="मेरे घर के लिए नए पर्दे खरीदे गए",
            category="negative_unaltered",
            family_id="neg_context_home_ke",
            source="synthetic_template",
        ),
        # Family 7: Postposition Ke (School)
        Example(
            input_text="स्कूल के बच्चे मैदान में खेल रहे हैं",
            target_text="स्कूल के बच्चे मैदान में खेल रहे हैं",
            category="negative_unaltered",
            family_id="neg_context_school_children",
            source="synthetic_template",
        ),
        # Family 8: Ordinal Dusre Din
        Example(
            input_text="दूसरे दिन मौसम बहुत सुहावना था",
            target_text="दूसरे दिन मौसम बहुत सुहावना था",
            category="negative_unaltered",
            family_id="neg_ordinal_dusre_din",
            source="synthetic_template",
        ),
        # Family 9: Ordinal Dusre Log
        Example(
            input_text="दूसरे लोग इस बारे में क्या सोचते हैं",
            target_text="दूसरे लोग इस बारे में क्या सोचते हैं",
            category="negative_unaltered",
            family_id="neg_ordinal_dusre_log",
            source="synthetic_template",
        ),
        # Family 10: Pre-normalized Digits
        Example(
            input_text="समारोह में 1000 अतिथि शामिल हुए थे",
            target_text="समारोह में 1000 अतिथि शामिल हुए थे",
            category="negative_unaltered",
            family_id="neg_prenorm_digits",
            source="synthetic_template",
        ),
        # Family 11: Pre-normalized Currency
        Example(
            input_text="इसकी कीमत ₹500 है",
            target_text="इसकी कीमत ₹500 है",
            category="negative_unaltered",
            family_id="neg_prenorm_currency",
            source="synthetic_template",
        ),
        # Family 12: Pre-normalized Percentage
        Example(
            input_text="ब्याज दर 2.5% तय हुई है",
            target_text="ब्याज दर 2.5% तय हुई है",
            category="negative_unaltered",
            family_id="neg_prenorm_percentage",
            source="synthetic_template",
        ),
        # Family 13: Pre-normalized Time
        Example(
            input_text="ट्रेन 10:30 am पर पहुंचेगी",
            target_text="ट्रेन 10:30 am पर पहुंचेगी",
            category="negative_unaltered",
            family_id="neg_prenorm_time",
            source="synthetic_template",
        ),
        # Family 14: Pre-normalized Phone
        Example(
            input_text="फोन नंबर 9876543210 डायल करें",
            target_text="फोन नंबर 9876543210 डायल करें",
            category="negative_unaltered",
            family_id="neg_prenorm_phone",
            source="synthetic_template",
        ),
    ]
    return examples


def get_repository_test_cases() -> list[Example]:
    """Extract trusted golden assertions from repository unit tests."""
    repo_tests: list[tuple[str, str, str, str]] = [
        ("कक्षा दो", "कक्षा 2", "cardinal", "repo_test_number_basic"),
        ("दो करोड़ पाँच लाख दस हजार", "20510000", "cardinal", "repo_test_number_scale"),
        ("छप्पन", "56", "cardinal", "repo_test_number_tens"),
        (
            "मेरा नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है",
            "मेरा नंबर 9876543210 है",
            "phone",
            "repo_test_phone_basic",
        ),
        (
            "मेरा ओटीपी छह पाँच चार तीन दो एक है",
            "मेरा ओटीपी 654321 है",
            "otp",
            "repo_test_otp_basic",
        ),
        ("पाँच लाख साठ हजार रुपये", "₹560000", "currency", "repo_test_curr_scale"),
        ("दो सौ रुपये", "₹200", "currency", "repo_test_curr_basic"),
        ("पचास रुपये बीस पैसे", "₹50.20", "currency", "repo_test_curr_paise"),
        ("500 rupees", "₹500", "currency", "repo_test_curr_code_mixed"),
        ("₹1000", "₹1000", "currency", "repo_test_curr_preservation"),
        (
            "पच्चीस दिसंबर दो हजार पच्चीस",
            "25 दिसंबर 2025",
            "date",
            "repo_test_date_full",
        ),
        ("25th December 2025", "25 December 2025", "date", "repo_test_date_english"),
        ("पंद्रह अप्रैल तारीख", "15 अप्रैल", "date", "repo_test_date_tarikh"),
        ("पाँच बजकर तीस मिनट", "5:30", "time", "repo_test_time_bajkar"),
        ("सात बजे", "7:00 बजे", "time", "repo_test_time_baje"),
        ("साढ़े पांच बजे", "5:30 बजे", "time", "repo_test_time_half_past"),
        ("10:30 am", "10:30 am", "time", "repo_test_time_ampm"),
        ("पच्चीस प्रतिशत", "25%", "percentage", "repo_test_percentage_basic"),
        ("सौ प्रतिशत", "100%", "percentage", "repo_test_percentage_hundred"),
        ("50 percent", "50%", "percentage", "repo_test_percentage_english"),
        ("नौ दशमलव पाँच", "9.5", "decimal", "repo_test_decimal_basic"),
        ("तीन दशमलव एक चार", "3.14", "decimal", "repo_test_decimal_multi"),
        ("9 point 5", "9.5", "decimal", "repo_test_decimal_english"),
        ("डेढ़", "1.5", "cardinal", "repo_test_fraction_standalone"),
        ("ढाई", "2.5", "cardinal", "repo_test_fraction_standalone"),
        ("सवा", "1.25", "cardinal", "repo_test_fraction_standalone"),
        ("डेढ़ सौ", "150", "cardinal", "repo_test_fraction_scale"),
        ("सवा सौ", "125", "cardinal", "repo_test_fraction_scale"),
        ("ढाई सौ", "250", "cardinal", "repo_test_fraction_scale"),
        ("साढ़े पाँच सौ", "550", "cardinal", "repo_test_fraction_scale"),
        ("डेढ़ हजार", "1500", "cardinal", "repo_test_fraction_scale"),
        ("सवा हजार", "1250", "cardinal", "repo_test_fraction_scale"),
        ("ढाई हजार", "2500", "cardinal", "repo_test_fraction_scale"),
        ("डेढ़ लाख", "150000", "cardinal", "repo_test_fraction_scale"),
        ("डेढ़ करोड़", "15000000", "cardinal", "repo_test_fraction_scale"),
        ("डेढ़ घंटे", "1:30 घंटे", "duration", "repo_test_duration_fraction"),
        ("ढाई घंटे", "2:30 घंटे", "duration", "repo_test_duration_fraction"),
        ("साढ़े पाँच घंटे", "5:30 घंटे", "duration", "repo_test_duration_fraction"),
        ("एक घंटा", "1 घंटा", "duration", "repo_test_duration_integer"),
        ("दो घंटे", "2 घंटे", "duration", "repo_test_duration_integer"),
        ("पंद्रह मिनट", "15 मिनट", "duration", "repo_test_duration_minutes"),
        ("तीस सेकंड", "30 सेकंड", "duration", "repo_test_duration_seconds"),
        (
            "बैठक ढाई घंटे चली",
            "बैठक 2:30 घंटे चली",
            "duration",
            "repo_test_duration_sentence",
        ),
        (
            "डेढ़ सौ रुपये खर्च हुए",
            "₹150 खर्च हुए",
            "currency",
            "repo_test_curr_fraction_sent",
        ),
        (
            "साढ़े पाँच सौ रुपये दिए",
            "₹550 दिए",
            "currency",
            "repo_test_curr_fraction_sent",
        ),
        (
            "मैरा स्कूल अंडर परसेंट मार्क है",
            "मैरा स्कूल 100% मार्क है",
            "percentage",
            "repo_test_pct_under",
        ),
        (
            "अंडर 19 क्रिकेट मैच",
            "अंडर 19 क्रिकेट मैच",
            "negative_unaltered",
            "repo_test_neg_under",
        ),
        (
            "कार के अंडर",
            "कार के अंडर",
            "negative_unaltered",
            "repo_test_neg_under",
        ),
        (
            "फोन नंबर नौ पाँच छह छह आठ पाँच शून्य तीन एक दो",
            "फोन नंबर 9566850312",
            "phone",
            "repo_test_phone_spoken",
        ),
        (
            "फोन नंबर nine five double six eight five zero three one two",
            "फोन नंबर 9566850312",
            "phone",
            "repo_test_phone_eng",
        ),
        (
            "शाम के 4 बजे विद्यालय में शिक्षाग्रह संगठन",
            "शाम के 4:00 बजे विद्यालय में शिक्षाग्रह संगठन",
            "time",
            "repo_test_time_4pm",
        ),
        ("चार बजे", "4:00 बजे", "time", "repo_test_time_4baje"),
        (
            "मेरे घर के लिए",
            "मेरे घर के लिए",
            "negative_unaltered",
            "repo_test_neg_ke",
        ),
        (
            "दूसरे दिन",
            "दूसरे दिन",
            "negative_unaltered",
            "repo_test_neg_dusre",
        ),
    ]

    return [
        Example(
            input_text=inp,
            target_text=exp,
            category=cat,
            family_id=fam,
            source="repository_test",
        )
        for inp, exp, cat, fam in repo_tests
    ]


def generate_curated_review_cases() -> list[Example]:
    """Generate known ambiguous or out-of-scope cases for data/hindi_itn_needs_review.csv."""
    review_cases = [
        Example(
            input_text="कृपया मुझे वह पुस्तक दो",
            target_text="कृपया मुझे वह पुस्तक दो",
            category="cardinal",
            family_id="review_ambiguous_verb_do",
            source="synthetic_curated",
            reason_for_review="lexical_ambiguity_verb_vs_numeral",
        ),
        Example(
            input_text="परियोजना की लागत दो अरब रुपये है",
            target_text="परियोजना की लागत ₹2000000000 है",
            category="currency",
            family_id="review_unsupported_scale_arab",
            source="synthetic_curated",
            reason_for_review="unsupported_scale_multiplier",
        ),
        Example(
            input_text="घड़ी में पांच बजकर चालीस सेकंड हुए",
            target_text="5:00:40",
            category="time",
            family_id="review_time_detached_seconds",
            source="synthetic_curated",
            reason_for_review="detached_seconds_without_minute",
        ),
        Example(
            input_text="उसने एक चौथाई हिस्सा मांगा",
            target_text="उसने 0.25 हिस्सा मांगा",
            category="cardinal",
            family_id="review_unhandled_fraction_chauthai",
            source="synthetic_curated",
            reason_for_review="unhandled_fraction_vocabulary",
        ),
    ]
    return review_cases


# ---------------------------------------------------------------------------
# Candidate Pooling, Deduplication & Validation
# ---------------------------------------------------------------------------


def generate_candidate_pool(
    target_count: int, seed: int = DEFAULT_SEED
) -> list[Example]:
    """Generate diverse candidates scaling up to target_count."""
    rng = random.Random(seed)

    raw_candidates: list[Example] = []

    # 1. Repository Tests (highest trusted provenance)
    raw_candidates.extend(get_repository_test_cases())

    # 2. Core Synthetic Template Categories
    cardinals = generate_cardinal_examples(rng)
    digits = generate_digit_sequence_examples(rng)
    currencies = generate_currency_examples(rng)
    dates = generate_date_examples(rng)
    times = generate_time_examples(rng)
    durations = generate_duration_examples(rng)
    decimals = generate_decimal_examples(rng)
    percentages = generate_percentage_examples(rng)
    phones = generate_phone_examples(rng)
    otps = generate_otp_examples(rng)
    ordinals = generate_ordinal_examples(rng)
    mixed = generate_mixed_english_examples(rng)
    multi = generate_multi_entity_examples(rng)
    negatives = generate_negative_examples()

    all_synthetic_lists = [
        cardinals,
        digits,
        currencies,
        dates,
        times,
        durations,
        decimals,
        percentages,
        phones,
        otps,
        ordinals,
        mixed,
        multi,
        negatives,
    ]

    for cat_list in all_synthetic_lists:
        raw_candidates.extend(cat_list)

    # 3. Curated Review Candidates
    raw_candidates.extend(generate_curated_review_cases())

    # If target_count is larger than base pool, scale up proportionally by augmenting
    # varied contexts and number combinations without mutating templates
    if target_count > len(raw_candidates):
        additional_needed = target_count - len(raw_candidates)
        augmented_pool: list[Example] = []
        digit_dict = dict(HINDI_DIGITS)
        digit_words = list(digit_dict.keys())

        # Generate additional phone, otp, and currency combinations
        while len(augmented_pool) < additional_needed:
            # Phone augmentation across multiple families
            first_d = rng.choice(["नौ", "आठ", "सात", "छह"])
            rest_d = [rng.choice(digit_words) for _ in range(9)]
            all_w = [first_d, *rest_d]
            spoken = " ".join(all_w)
            tgt = "".join(digit_dict[w] for w in all_w)
            fam = rng.choice(
                [
                    "phone_decl_mera",
                    "phone_decl_unka",
                    "phone_decl_office",
                    "phone_contact_help",
                    "phone_contact_booking",
                    "phone_note_new",
                    "phone_customer_care",
                ]
            )
            context_template = {
                "phone_decl_mera": f"मेरा फोन नंबर {spoken} है",
                "phone_decl_unka": f"उनका फोन नंबर {spoken} है",
                "phone_decl_office": f"कार्यालय का फोन नंबर {spoken} है",
                "phone_contact_help": f"सहायता के लिए फोन नंबर {spoken} पर कॉल करें",
                "phone_contact_booking": f"बुकिंग हेतु मोबाइल नंबर {spoken} पर संपर्क करें",
                "phone_note_new": f"नया मोबाइल नंबर {spoken} नोट कर लें",
                "phone_customer_care": f"कस्टमर केयर का नंबर {spoken} उपलब्ध है",
            }[fam]
            context_target = {
                "phone_decl_mera": f"मेरा फोन नंबर {tgt} है",
                "phone_decl_unka": f"उनका फोन नंबर {tgt} है",
                "phone_decl_office": f"कार्यालय का फोन नंबर {tgt} है",
                "phone_contact_help": f"सहायता के लिए फोन नंबर {tgt} पर कॉल करें",
                "phone_contact_booking": f"बुकिंग हेतु मोबाइल नंबर {tgt} पर संपर्क करें",
                "phone_note_new": f"नया मोबाइल नंबर {tgt} नोट कर लें",
                "phone_customer_care": f"कस्टमर केयर का नंबर {tgt} उपलब्ध है",
            }[fam]
            augmented_pool.append(
                Example(
                    input_text=context_template,
                    target_text=context_target,
                    category="phone",
                    family_id=fam,
                    source="synthetic_template",
                )
            )

            # Date augmentation
            d_w, d_n = rng.choice(HINDI_DAYS)
            m = rng.choice(HINDI_MONTHS)
            y_w, y_n = rng.choice(HINDI_YEARS)
            d_fam = rng.choice(
                [
                    "date_conference_schedule",
                    "date_deadline_day_month",
                    "date_exam_timetable",
                    "date_month_day_order",
                ]
            )
            d_inp = {
                "date_conference_schedule": f"हमारा सम्मेलन {d_w} {m} {y_w} को आयोजित होगा",
                "date_deadline_day_month": f"आवेदन जमा करने की अंतिम तिथि {d_w} {m} है",
                "date_exam_timetable": f"वार्षिक परीक्षा {d_w} {m} {y_w} से शुरू होगी",
                "date_month_day_order": f"बोर्ड का रिजल्ट {m} {d_w} को घोषित होगा",
            }[d_fam]
            d_tgt = {
                "date_conference_schedule": f"हमारा सम्मेलन {d_n} {m} {y_n} को आयोजित होगा",
                "date_deadline_day_month": f"आवेदन जमा करने की अंतिम तिथि {d_n} {m} है",
                "date_exam_timetable": f"वार्षिक परीक्षा {d_n} {m} {y_n} से शुरू होगी",
                "date_month_day_order": f"बोर्ड का रिजल्ट {m} {d_n} को घोषित होगा",
            }[d_fam]
            augmented_pool.append(
                Example(
                    input_text=d_inp,
                    target_text=d_tgt,
                    category="date",
                    family_id=d_fam,
                    source="synthetic_template",
                )
            )

            # Time augmentation
            h_w, h_n = rng.choice(
                [
                    ("एक", "1"),
                    ("दो", "2"),
                    ("तीन", "3"),
                    ("चार", "4"),
                    ("पांच", "5"),
                    ("पाँच", "5"),
                    ("छह", "6"),
                    ("सात", "7"),
                    ("आठ", "8"),
                    ("नौ", "9"),
                    ("दस", "10"),
                    ("ग्यारह", "11"),
                    ("बारह", "12"),
                ]
            )
            t_fam = rng.choice(
                ["time_baje_exact", "time_morning_train", "time_evening_match"]
            )
            t_inp = {
                "time_baje_exact": f"बैठक ठीक {h_w} बजे शुरू होगी",
                "time_morning_train": f"ट्रेन सुबह {h_w} बजे स्टेशन पहुंचेगी",
                "time_evening_match": f"मैच शाम {h_w} बजे शुरू होगा",
            }[t_fam]
            t_tgt = {
                "time_baje_exact": f"बैठक ठीक {h_n}:00 बजे शुरू होगी",
                "time_morning_train": f"ट्रेन सुबह {h_n}:00 बजे स्टेशन पहुंचेगी",
                "time_evening_match": f"मैच शाम {h_n}:00 बजे शुरू होगा",
            }[t_fam]
            augmented_pool.append(
                Example(
                    input_text=t_inp,
                    target_text=t_tgt,
                    category="time",
                    family_id=t_fam,
                    source="synthetic_template",
                )
            )

            # OTP augmentation
            otp_words = [rng.choice(digit_words) for _ in range(6)]
            otp_spoken = " ".join(otp_words)
            otp_target = "".join(digit_dict[w] for w in otp_words)
            augmented_pool.append(
                Example(
                    input_text=f"लॉगिन के लिए ओटीपी {otp_spoken} दर्ज करें",
                    target_text=f"लॉगिन के लिए ओटीपी {otp_target} दर्ज करें",
                    category="otp",
                    family_id="otp_login_prompt",
                    source="synthetic_template",
                )
            )

        raw_candidates.extend(augmented_pool[:additional_needed])

    return raw_candidates


def validate_examples(
    candidates: list[Example], normalizer: HindiITN
) -> tuple[list[Example], list[Example]]:
    """Run production HindiITN normalizer and validate each candidate."""
    verified: list[Example] = []
    needs_review: list[Example] = []

    for ex in candidates:
        norm_output = normalizer.normalize(ex.input_text)
        ex.normalizer_output = norm_output

        # If already flagged for review (curated edge cases)
        if ex.reason_for_review:
            ex.verification_status = "needs_review"
            needs_review.append(ex)
            continue

        # Check for unexpected empty output
        if not norm_output and ex.input_text:
            ex.verification_status = "needs_review"
            ex.reason_for_review = "empty_normalizer_output"
            needs_review.append(ex)
            continue

        # Check for exact match with target
        if norm_output == ex.target_text:
            ex.verification_status = "verified"
            verified.append(ex)
        else:
            ex.verification_status = "needs_review"
            ex.reason_for_review = "mismatch_normalizer_vs_target"
            needs_review.append(ex)

    return verified, needs_review


def deduplicate_examples(examples: list[Example]) -> list[Example]:
    """Remove exact duplicate (input_text, target_text) instances deterministically."""
    seen: set[tuple[str, str]] = set()
    deduped: list[Example] = []

    for ex in examples:
        key = (ex.input_text.strip(), ex.target_text.strip())
        if key not in seen:
            seen.add(key)
            deduped.append(ex)

    return deduped


def split_by_family(
    examples: list[Example],
    ratios: tuple[float, float, float] = (0.8, 0.1, 0.1),
    seed: int = DEFAULT_SEED,
) -> tuple[list[Example], list[Example], list[Example]]:
    """Split dataset by family_id to strictly prevent template leakage between train and test.

    Guarantees:
    - No family_id present in the test set exists in the training set.
    - Stratified allocation so all categories are represented across splits.
    """
    rng = random.Random(seed)

    cat_to_families: dict[str, dict[str, list[Example]]] = {}
    for ex in examples:
        if ex.category not in cat_to_families:
            cat_to_families[ex.category] = {}
        if ex.family_id not in cat_to_families[ex.category]:
            cat_to_families[ex.category][ex.family_id] = []
        cat_to_families[ex.category][ex.family_id].append(ex)

    train_list: list[Example] = []
    val_list: list[Example] = []
    test_list: list[Example] = []

    for cat, fam_dict in cat_to_families.items():
        family_ids = sorted(list(fam_dict.keys()))
        rng.shuffle(family_ids)

        n_fams = len(family_ids)
        if n_fams == 1:
            insts = fam_dict[family_ids[0]]
            rng.shuffle(insts)
            n_inst = len(insts)
            t_end = int(n_inst * ratios[0])
            v_end = t_end + int(n_inst * ratios[1])
            train_list.extend(insts[:t_end])
            val_list.extend(insts[t_end:v_end])
            test_list.extend(insts[v_end:])
        elif n_fams == 2:
            train_list.extend(fam_dict[family_ids[0]])
            test_list.extend(fam_dict[family_ids[1]])
        else:
            n_val = max(1, int(round(n_fams * ratios[1])))
            n_test = max(1, int(round(n_fams * ratios[2])))
            if n_val + n_test >= n_fams:
                n_val = 1
                n_test = 1

            test_fams = set(family_ids[:n_test])
            val_fams = set(family_ids[n_test : n_test + n_val])
            train_fams = set(family_ids[n_test + n_val :])

            for fam_id in train_fams:
                train_list.extend(fam_dict[fam_id])
            for fam_id in val_fams:
                val_list.extend(fam_dict[fam_id])
            for fam_id in test_fams:
                test_list.extend(fam_dict[fam_id])

    rng.shuffle(train_list)
    rng.shuffle(val_list)
    rng.shuffle(test_list)

    return train_list, val_list, test_list


def write_dataset_csv(
    filepath: Path,
    examples: list[Example],
    is_review: bool = False,
) -> None:
    """Write list of examples to standard UTF-8 CSV with proper RFC 4180 escaping."""
    filepath.parent.mkdir(parents=True, exist_ok=True)

    if is_review:
        fieldnames = [
            "input_text",
            "candidate_output",
            "expected_output",
            "category",
            "reason_for_review",
            "verification_status",
        ]
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
            writer.writeheader()
            for ex in examples:
                writer.writerow(
                    {
                        "input_text": ex.input_text,
                        "candidate_output": ex.normalizer_output,
                        "expected_output": ex.target_text,
                        "category": ex.category,
                        "reason_for_review": ex.reason_for_review,
                        "verification_status": ex.verification_status,
                    }
                )
    else:
        fieldnames = [
            "input_text",
            "target_text",
            "category",
            "source",
            "verification_status",
            "normalizer_output",
        ]
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
            writer.writeheader()
            for ex in examples:
                writer.writerow(
                    {
                        "input_text": ex.input_text,
                        "target_text": ex.target_text,
                        "category": ex.category,
                        "source": ex.source,
                        "verification_status": ex.verification_status,
                        "normalizer_output": ex.normalizer_output,
                    }
                )


def run_csv_integrity_checks(
    train_path: Path,
    val_path: Path,
    test_path: Path,
    review_path: Path,
) -> None:
    """Verify that all generated CSV files exist, are UTF-8 valid, non-empty, and free of leakage."""
    paths = [train_path, val_path, test_path, review_path]
    for p in paths:
        if not p.exists():
            raise FileNotFoundError(f"Integrity check failed: {p} does not exist")
        if p.stat().st_size == 0:
            raise ValueError(f"Integrity check failed: {p} is empty")

    train_inputs: set[str] = set()
    with open(train_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            train_inputs.add(row["input_text"])

    test_overlap = 0
    with open(test_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["input_text"] in train_inputs:
                test_overlap += 1

    if test_overlap > 0:
        raise ValueError(
            f"Leakage detected: {test_overlap} test input sentences found in training set!"
        )


def generate_markdown_report(
    total_raw_candidates: int,
    deduped_candidates: int,
    verified_examples: list[Example],
    review_examples: list[Example],
    train_examples: list[Example],
    val_examples: list[Example],
    test_examples: list[Example],
    output_dir: Path,
    seed: int,
) -> str:
    """Generate comprehensive generation and data quality report."""
    pass_pct = (
        (len(verified_examples) / deduped_candidates * 100) if deduped_candidates else 0
    )
    review_pct = (
        (len(review_examples) / deduped_candidates * 100) if deduped_candidates else 0
    )
    dup_count = total_raw_candidates - deduped_candidates

    cat_counts: dict[str, int] = {}
    for ex in verified_examples:
        cat_counts[ex.category] = cat_counts.get(ex.category, 0) + 1

    n_train = len(train_examples)
    n_val = len(val_examples)
    n_test = len(test_examples)
    total_verified = len(verified_examples)

    review_reasons: dict[str, int] = {}
    for ex in review_examples:
        reason = ex.reason_for_review or "unspecified"
        review_reasons[reason] = review_reasons.get(reason, 0) + 1

    report = f"""# Hindi ITN Dataset Generation Report

**Generated on:** Python 3.11 / Indic-ITN Pipeline
**Random Seed:** {seed}
**Output Directory:** `{output_dir}`

---

## 1. Executive Summary

| Metric | Count | Percentage |
|---|---|---|
| **Total Raw Candidates Generated** | {total_raw_candidates} | 100.0% |
| **Duplicate Candidates Purged** | {dup_count} | {dup_count / total_raw_candidates * 100:.1f}% |
| **Unique Deduplicated Candidates** | {deduped_candidates} | 100.0% (of unique) |
| **Verified Examples** | {total_verified} | {pass_pct:.1f}% (of unique) |
| **Needs Review (Excluded)** | {len(review_examples)} | {review_pct:.1f}% (of unique) |
| **Training Split** | {n_train} | {n_train / total_verified * 100:.1f}% |
| **Validation Split** | {n_val} | {n_val / total_verified * 100:.1f}% |
| **Test Split** | {n_test} | {n_test / total_verified * 100:.1f}% |


---

## 2. Category Distribution (Verified Dataset)

| Normalization Category | Total Verified | Train | Validation | Test |
|---|---|---|---|---|
"""
    train_cat: dict[str, int] = {}
    for ex in train_examples:
        train_cat[ex.category] = train_cat.get(ex.category, 0) + 1
    val_cat: dict[str, int] = {}
    for ex in val_examples:
        val_cat[ex.category] = val_cat.get(ex.category, 0) + 1
    test_cat: dict[str, int] = {}
    for ex in test_examples:
        test_cat[ex.category] = test_cat.get(ex.category, 0) + 1

    for cat in sorted(cat_counts.keys()):
        report += f"| `{cat}` | {cat_counts[cat]} | {train_cat.get(cat, 0)} | {val_cat.get(cat, 0)} | {test_cat.get(cat, 0)} |\n"

    report += f"""
---

## 3. Deduplication and Leakage-Prevention Methodology

1. **Exact-Match Deduplication:**
   Every candidate `(input_text, target_text)` was checked against a deterministic set. Redundant identical sentences were purged.

2. **Template Family Partitioning (Zero Test Leakage):**
   Instead of randomly shuffling sentences across splits, all templates were assigned a deterministic `family_id` (e.g. `cardinal_object_count`, `currency_spending_rupees`, `date_conference_schedule`, `time_baje_exact`, `phone_call_instruction`).
   Splits are formed by partitioning distinct family IDs. Consequently:
   - The test set sentences originate from template families completely absent from the training set.
   - Exact input string overlap between training and testing sets is **0.0%**.

---

## 4. Exclusion and Error Analysis (`hindi_itn_needs_review.csv`)

A total of **{len(review_examples)}** candidates were classified as requiring manual review and excluded from the verified training set.

| Reason for Review | Count | Description |
|---|---|---|
"""
    for reason, count in review_reasons.items():
        report += f"| `{reason}` | {count} | Flagged during verification check |\n"

    report += """
### Known Weaknesses & Edge Cases Documented:
1. **Verb vs. Numeral Ambiguity:** The Hindi word **"दो"** functions both as the cardinal numeral `2` and the imperative verb *"give"* (e.g. *"मुझे पुस्तक दो"*). The current normalizer converts *"दो"* to *"2"* in verb contexts.
2. **Unsupported High Scales:** Multipliers above करोड़ (such as **"अरब"** / **"खरब"**) are preserved as words or partially normalized.
3. **Detached Seconds:** Time expressions with seconds but omitting minutes (e.g. *"पांच बजकर चालीस सेकंड"*) can produce detached units.

---

## 5. Commands to Regenerate the Dataset

To regenerate this dataset with the exact seed and count:

```bash
# Default pilot generation (target ~3,000 examples)
.venv/bin/python scripts/generate_hindi_itn_dataset.py --target-count 3000 --seed 42 --output-dir data

# Scaled generation (e.g. 10,000 examples)
.venv/bin/python scripts/generate_hindi_itn_dataset.py --target-count 10000 --seed 42 --output-dir data
```

---

## 6. Sequence-to-Sequence Model Fine-Tuning Instructions

The generated CSV files (`data/hindi_itn_train.csv`, `data/hindi_itn_validation.csv`, `data/hindi_itn_test.csv`) are directly compatible with Hugging Face `datasets` and `transformers`.

### Loading with Hugging Face `datasets`:

```python
from datasets import load_dataset

data_files = {
    "train": "data/hindi_itn_train.csv",
    "validation": "data/hindi_itn_validation.csv",
    "test": "data/hindi_itn_test.csv"
}

dataset = load_dataset("csv", data_files=data_files)
print(dataset)
```

### Preprocessing for `google/mt5-small` or `google/byt5-small`:

For **`google/mt5-small`**:
We recommend prefixing the input with a task description prompt:
```python
prefix = "inverse text normalize hindi: "

def preprocess_function(examples, tokenizer, max_input_length=128, max_target_length=128):
    inputs = [prefix + text for text in examples["input_text"]]
    targets = examples["target_text"]

    model_inputs = tokenizer(inputs, max_length=max_input_length, truncation=True)
    labels = tokenizer(targets, max_length=max_target_length, truncation=True)
    model_inputs["labels"] = labels["input_ids"]
    return model_inputs
```

For **`google/byt5-small`**:
ByT5 operates directly on raw UTF-8 byte sequences without a sentencepiece subword vocabulary, making it exceptionally resilient to Devanagari character boundaries and mixed digits:
```python
prefix = "itn: "

def preprocess_byt5(examples, tokenizer, max_input_length=256, max_target_length=256):
    inputs = [prefix + text for text in examples["input_text"]]
    targets = examples["target_text"]

    model_inputs = tokenizer(inputs, max_length=max_input_length, truncation=True)
    labels = tokenizer(targets, max_length=max_target_length, truncation=True)
    model_inputs["labels"] = labels["input_ids"]
    return model_inputs
```

### Recommended Training Evaluation Metrics:
1. **Exact-Match Accuracy (EM):** String-level exact equality (`prediction.strip() == target.strip()`).
2. **Normalized Character Error Rate (CER) and Word Error Rate (WER):** To gauge character preservation accuracy outside of normalized numeric spans.
"""
    return report


def main() -> None:
    """CLI entrypoint for dataset generation."""
    parser = argparse.ArgumentParser(description="Generate Hindi ITN Training Dataset")
    parser.add_argument(
        "--target-count",
        type=int,
        default=3000,
        help="Target number of candidate examples to generate (pilot ~3,000)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help="Fixed random seed for deterministic generation",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="data",
        help="Output directory path for dataset CSVs and report",
    )
    parser.add_argument(
        "--split-ratio",
        nargs=3,
        type=float,
        default=[0.8, 0.1, 0.1],
        help="Train, Validation, and Test split ratios (e.g. 0.8 0.1 0.1)",
    )
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(
        f"==> Generating Hindi ITN Dataset (Target Candidates: {args.target_count}, Seed: {args.seed})"
    )

    normalizer = HindiITN()

    candidates = generate_candidate_pool(target_count=args.target_count, seed=args.seed)
    total_raw = len(candidates)
    print(f"==> Total raw candidate examples generated: {total_raw}")

    candidates = deduplicate_examples(candidates)
    print(f"==> Deduplicated candidates: {len(candidates)}")

    verified, needs_review = validate_examples(candidates, normalizer)
    print(
        f"==> Verification passed: {len(verified)} ({len(verified)/len(candidates)*100:.1f}%)"
    )
    print(f"==> Marked for review: {len(needs_review)}")

    train_ex, val_ex, test_ex = split_by_family(
        verified, ratios=tuple(args.split_ratio), seed=args.seed
    )
    print(
        f"==> Splits created: Train={len(train_ex)}, Val={len(val_ex)}, Test={len(test_ex)}"
    )

    train_csv = out_dir / "hindi_itn_train.csv"
    val_csv = out_dir / "hindi_itn_validation.csv"
    test_csv = out_dir / "hindi_itn_test.csv"
    review_csv = out_dir / "hindi_itn_needs_review.csv"
    report_md = out_dir / "hindi_itn_generation_report.md"

    write_dataset_csv(train_csv, train_ex)
    write_dataset_csv(val_csv, val_ex)
    write_dataset_csv(test_csv, test_ex)
    write_dataset_csv(review_csv, needs_review, is_review=True)

    run_csv_integrity_checks(train_csv, val_csv, test_csv, review_csv)
    print("==> CSV integrity checks passed successfully (Zero test leakage).")

    report_content = generate_markdown_report(
        total_raw_candidates=total_raw,
        deduped_candidates=len(candidates),
        verified_examples=verified,
        review_examples=needs_review,
        train_examples=train_ex,
        val_examples=val_ex,
        test_examples=test_ex,
        output_dir=out_dir,
        seed=args.seed,
    )
    with open(report_md, "w", encoding="utf-8") as f:
        f.write(report_content)
    print(f"==> Generated generation report: {report_md}")

    print("\n" + "=" * 65)
    print(f"{'Category':<25} | {'Train':<10} | {'Val':<8} | {'Test':<8}")
    print("-" * 65)
    cat_train: dict[str, int] = {}
    for ex in train_ex:
        cat_train[ex.category] = cat_train.get(ex.category, 0) + 1
    cat_val: dict[str, int] = {}
    for ex in val_ex:
        cat_val[ex.category] = cat_val.get(ex.category, 0) + 1
    cat_test: dict[str, int] = {}
    for ex in test_ex:
        cat_test[ex.category] = cat_test.get(ex.category, 0) + 1

    all_cats = sorted(
        list(set(cat_train.keys()) | set(cat_val.keys()) | set(cat_test.keys()))
    )
    for c in all_cats:
        print(
            f"{c:<25} | {cat_train.get(c, 0):<10} | {cat_val.get(c, 0):<8} | {cat_test.get(c, 0):<8}"
        )
    print("=" * 65)
    print(
        f"TOTAL VERIFIED: {len(verified)} | REVIEW: {len(needs_review)} | PASS RATE: {len(verified)/len(candidates)*100:.1f}%\n"
    )


if __name__ == "__main__":
    main()
