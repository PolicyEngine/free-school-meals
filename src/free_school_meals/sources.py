"""Single registry of every non-PolicyEngine number used in the analysis.

Policy: statutory facts that PolicyEngine UK models (benefit receipt, the
imputed free-school-meal value, ages, enrolment) come from the PolicyEngine
microsimulation at run time and are never written here. Everything else —
empirical assumptions (take-up), the policy boundaries the model does not
encode (the UIFSM year boundary, England scope), and official statistics used
as anchors or context — lives in this module with a value, a description, and
a source URL, and is emitted verbatim into the results JSON so the dashboard
renders no hardcoded numbers.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

# ── Reform definition ────────────────────────────────────────────────────────
# Universal free school meals for all primary-school pupils. Universal Infant
# FSM already covers Reception-Year 2, so the marginal (Exchequer-relevant)
# population is the junior years (Years 3-6, age >= UIFSM_MAX_AGE). The age
# line tracks the UIFSM year boundary, which PolicyEngine does not encode.
UIFSM_MAX_AGE = 7  # Reception-Year 2 (universal) end; junior years begin at age 7
PRIMARY_ENROLMENT_VALUE = "PRIMARY"  # current_education enum level for primary school
REFORM_SCOPE_COUNTRY = "ENGLAND"  # country enum level; FSM policy is devolved

# Reproducible per-person take-up draw.
RANDOM_SEED = 0

# Sensitivity grid for the take-up rate (the headline uses TAKE_UP_RATE).
TAKE_UP_SENSITIVITY = [0.80, 0.85, 0.89, 0.95, 1.00]


@dataclass(frozen=True)
class Source:
    value: Any
    description: str
    url: str


# ── Empirical assumption: take-up ────────────────────────────────────────────

TAKE_UP_RATE = Source(
    value=0.89,
    description=(
        "Share of eligible pupils who actually take a universal primary free "
        "school meal. London's Mayor-funded universal primary FSM averaged "
        "89.1% meal take-up across 2023/24; the IFS universal-primary pilot "
        "projected ~90%; DfE's general assumed FSM take-up is 89%."
    ),
    url="https://urbanhealth.org.uk/wp-content/uploads/2024/11/IoUH-Free-School-Meals-Report.pdf",
)

# ── Policy boundaries PolicyEngine UK does not encode ────────────────────────

UNIVERSAL_INFANT_FSM = Source(
    value=UIFSM_MAX_AGE,
    description=(
        "Universal Infant Free School Meals: all pupils in Reception, Year 1 "
        "and Year 2 receive a free lunch regardless of income (since 2014). "
        "The universal-primary reform's marginal cost is therefore the junior "
        "years only (Years 3-6, modelled as age >= 7)."
    ),
    url="https://www.gov.uk/government/publications/universal-infant-free-school-meals-uifsm-2026-to-2027/universal-infant-free-school-meal-uifsm-temporary-funding-adjustment-in-2026-to-2027",
)

UC_EXPANSION_2026 = Source(
    value=None,
    description=(
        "From September 2026 the £7,400 net-earnings test was abolished: every "
        "child in a Universal Credit household is eligible for free school "
        "meals. The 2027 baseline therefore treats all UC-household pupils as "
        "already covered."
    ),
    url="https://www.gov.uk/government/publications/free-school-meals-expansion-grant-2026-to-2027/free-school-meals-expansion-grant-methodology",
)

PASSPORT_BENEFITS = Source(
    value=None,
    description=(
        "Full current-law FSM passport list (HoC Library, 'Free school meals "
        "in England', Oct 2025): Universal Credit (any household from Sept "
        "2026), Income Support, income-based JSA, income-related ESA, the "
        "guarantee element of Pension Credit, Child Tax Credit (income "
        "<= £16,190 and not on Working Tax Credit), plus asylum (Part VI) and "
        "own-right routes (not separately modelled). By 2027 the legacy routes "
        "are ~0 in the data — migrated to Universal Credit."
    ),
    url="https://commonslibrary.parliament.uk/free-school-meals-in-england/",
)

# ── Official statistics used as context and validation anchors ───────────────

OFFICIAL_STATS = {
    "ifs_universal_primary": {
        "annual_cost_england_bn": 1.0,
        "annual_cost_with_barnett_bn": 0.95,
        "upfront_capital_bn": 0.27,
        "meal_value_per_pupil_year": 460,
        "covers": "Years 3-6 (Reception-Year 2 already on UIFSM)",
        "description": (
            "IFS costing of universal free school meals for all primary pupils "
            "in England: around £1bn a year (£950m including Barnett funding "
            "for the devolved nations) plus up to ~£270m one-off capital, "
            "valuing a meal at ~£460/pupil/year, measured over a pre-Sept-2026 "
            "baseline."
        ),
        "source": "https://ifs.org.uk/articles/universal-free-school-meals-are-back-table",
        "policy_menu_source": "https://ifs.org.uk/sites/default/files/2023-03/The-policy-menu-for-school-lunches-options-and-trade-offs-in-expanding-free-school-meals-in-England.pdf",
    },
    "dfe_pupils": {
        "state_primary_pupils_england": 4_500_000,
        "period_label": "January 2024",
        "description": (
            "Number of pupils in state-funded primary schools in England, used "
            "to validate the modelled primary-school population."
        ),
        "source": "https://explore-education-statistics.service.gov.uk/find-statistics/school-pupils-and-their-characteristics/2024-25",
    },
    "dfe_fsm_eligible": {
        "eligible_pupils": 2_200_000,
        "share_of_pupils": 0.257,
        "period_label": "January 2025",
        "description": (
            "Pupils eligible for benefit-based free school meals in England, all "
            "ages — 25.7% of pupils (January 2025), the pre-expansion means-tested "
            "caseload."
        ),
        "source": "https://explore-education-statistics.service.gov.uk/find-statistics/school-pupils-and-their-characteristics/2024-25",
    },
    "dfe_fsm_expansion": {
        "additional_children": 500_000,
        "total_claiming_2026_27": 4_020_000,
        "children_lifted_from_poverty": 100_000,
        "spending_review_funding_bn": 1.0,
        "spending_review_period": "2026 to 2029",
        "description": (
            "DfE estimate of the September 2026 Universal Credit FSM expansion: "
            "over 500,000 additional children, over £1bn across the 2026-2029 "
            "spending review, lifting ~100,000 children out of poverty."
        ),
        "source": "https://explore-education-statistics.service.gov.uk/find-statistics/estimate-of-additional-children-claiming-free-school-meals-following-expansion-of-eligibility/2025",
    },
    "statutory_meal_rate": {
        "rate_per_meal_2024_25": 2.58,
        "rate_per_meal_2025_26": 2.61,
        "school_days_assumption": 190,
        "annual_per_pupil_2025_26": round(2.61 * 190),
        "description": (
            "Government per-meal funding rate paid to schools (£2.58 in "
            "2024/25, £2.61 in 2025/26), shown for comparison with the "
            "dataset's imputed per-pupil free-school-meal value. The annual "
            "equivalent assumes ~190 school days."
        ),
        "source": "https://www.theschoolfoodpeople.co.uk/news/study-finds-free-school-meals-could-cost-schools-over-ps310m-year",
    },
}


def as_json() -> dict:
    """Everything above, serialised for the results JSON."""
    return {
        "reform_definition": {
            "uifsm_max_age": UIFSM_MAX_AGE,
            "primary_enrolment_value": PRIMARY_ENROLMENT_VALUE,
            "scope_country": REFORM_SCOPE_COUNTRY,
            "random_seed": RANDOM_SEED,
        },
        "assumptions": {
            "take_up_rate": asdict(TAKE_UP_RATE),
            "take_up_sensitivity": TAKE_UP_SENSITIVITY,
        },
        "policy_unmodelled": {
            "universal_infant_fsm": asdict(UNIVERSAL_INFANT_FSM),
            "uc_expansion_2026": asdict(UC_EXPANSION_2026),
            "passport_benefits": asdict(PASSPORT_BENEFITS),
        },
        "official_stats": OFFICIAL_STATS,
    }
