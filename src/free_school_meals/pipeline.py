"""Universal primary free school meals pipeline.

Models making **every primary-school pupil in England eligible for free school
meals**, costed against **true 2027 law** (in which all Universal-Credit
households are already eligible, the £7,400 earnings test having been abolished
in September 2026).

Universal Infant FSM already covers Reception-Year 2, so the marginal
(Exchequer-relevant) population is the junior years (Years 3-6). The pipeline
reports the baseline coverage under current law and the reform's additional
cost, with the take-up rate applied to baseline and reform alike.

Builds the dashboard JSON from the PolicyEngine (`policyengine.py`) bundle.
Wrapped as :func:`run` so it can be invoked from the package CLI
(:mod:`free_school_meals.cli`) or imported directly.

Every modelled quantity — benefit receipt, the imputed free-school-meal value,
ages, primary-school enrolment, region — is read from the PolicyEngine
microsimulation. Every other number comes from :mod:`free_school_meals.sources`,
which is emitted verbatim into the results JSON so the dashboard renders no
hardcoded numbers.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
from pathlib import Path

import numpy as np
from microdf import MicroSeries

from . import sources
from .formulas import covered_under_current_law, meals_served
from .sources import (
    PRIMARY_ENROLMENT_VALUE,
    RANDOM_SEED,
    REFORM_SCOPE_COUNTRY,
    TAKE_UP_RATE,
    TAKE_UP_SENSITIVITY,
    UIFSM_MAX_AGE,
)

REPO_ROOT = Path(__file__).resolve().parents[2]

PASSPORT_VARIABLES = [
    "universal_credit",
    "income_support",
    "jsa_income",
    "esa_income",
    "pension_credit",
    "child_tax_credit",
    "working_tax_credit",
]


def _region_label(level: str) -> str:
    """ITL1 region enum to display label (EAST_OF_ENGLAND -> East of England)."""
    return level.replace("_", " ").title().replace(" Of ", " of ")


def _take_up_mask(rate: float, weights) -> MicroSeries:
    """A reproducible per-person Bernoulli take-up mask as a MicroSeries.

    Follows PolicyEngine UK's ``would_claim_*`` convention: a fresh
    deterministic generator draws one uniform per person and compares it to
    the rate (strictly less-than). Carrying the population weights keeps every
    downstream aggregate population-weighted.
    """
    rng = np.random.default_rng(RANDOM_SEED)
    draws = rng.random(len(weights))
    return MicroSeries(draws < rate, weights=weights)


def run(args: argparse.Namespace) -> None:
    """Run the pipeline end-to-end and write the dashboard JSON."""
    YEAR = args.year

    # ── Step 1: PolicyEngine baseline ───────────────────────────────────────
    print("Step 1: Loading PolicyEngine baseline from the policyengine.py bundle ...")
    from policyengine.tax_benefit_models.uk import managed_microsimulation

    baseline = managed_microsimulation()

    # ── Step 2: Person-level baseline arrays (native MicroSeries) ────────────
    # `baseline.calculate` returns weighted MicroSeries; all sums/means below
    # are therefore population-weighted natively — no manual weight handling.
    print("Step 2: Calculating baseline person-level variables...")
    fsm = baseline.calculate("free_school_meals", YEAR)
    age = baseline.calculate("age", YEAR)
    current_education = baseline.calculate("current_education", YEAR)
    country = baseline.calculate("country", YEAR, map_to="person")
    region = baseline.calculate("region", YEAR, map_to="person")
    family_type = baseline.calculate("family_type", YEAR, map_to="person")
    income_decile = baseline.calculate("household_income_decile", YEAR, map_to="person")
    equiv_income = baseline.calculate("equiv_hbai_household_net_income", YEAR, map_to="person")
    passport = {
        name: baseline.calculate(name, YEAR, map_to="person") for name in PASSPORT_VARIABLES
    }
    weights = fsm.weights

    receives_fsm = fsm > 0
    in_primary = current_education == PRIMARY_ENROLMENT_VALUE
    in_scope = country == REFORM_SCOPE_COUNTRY
    junior = age >= UIFSM_MAX_AGE
    junior_primary = in_primary & junior & in_scope

    # ── Step 3: Per-child value, read from PolicyEngine's imputed data ───────
    print("Step 3: Imputed free-school-meal value per child...")
    value_per_child = float(fsm[receives_fsm].mean())
    if value_per_child <= 0:
        raise RuntimeError("Imputed free_school_meals value is non-positive; check the dataset.")
    print(f"    imputed value £{value_per_child:,.0f}/child/yr")

    # ── Step 4: Current-law (2027) coverage ─────────────────────────────────
    print("Step 4: Coverage under true 2027 law (FSM receipt or any passport benefit)...")
    covered = covered_under_current_law(receives_fsm=receives_fsm, **passport)

    n_primary_all = float((in_primary & in_scope).sum())
    n_junior_primary = float(junior_primary.sum())
    n_covered_junior = float((junior_primary & covered).sum())
    if n_junior_primary <= 0:
        raise RuntimeError("No weighted junior primary pupils in scope; cannot cost the reform.")

    # ── Step 5: Reform — universal primary FSM, marginal over 2027 law ───────
    print("Step 5: Reform marginal (take-up applied to baseline AND reform)...")
    newly_eligible = junior_primary & ~covered
    also_eligible = covered & ~receives_fsm  # eligible via a passport route, not yet a recipient
    takes_up = _take_up_mask(TAKE_UP_RATE.value, weights)

    meals_2027 = meals_served(
        in_population=junior_primary,
        receives_fsm=receives_fsm,
        also_eligible=also_eligible,
        takes_up=takes_up,
    )
    meals_reform = meals_served(
        in_population=junior_primary,
        receives_fsm=receives_fsm,
        also_eligible=~receives_fsm,  # under the reform every non-recipient junior is eligible
        takes_up=takes_up,
    )
    additional_meals = meals_reform & ~meals_2027

    n_newly_eligible = float(newly_eligible.sum())
    n_baseline_meals = float(meals_2027.sum())
    n_reform_meals = float(meals_reform.sum())
    n_additional = float(additional_meals.sum())
    additional_cost = n_additional * value_per_child
    print(
        f"    newly eligible {n_newly_eligible / 1e6:.3f}m; additional meals "
        f"{n_additional / 1e6:.3f}m; additional cost £{additional_cost / 1e9:.3f}bn"
    )

    # ── Step 6: Take-up sensitivity ─────────────────────────────────────────
    print("Step 6: Take-up sensitivity...")
    sensitivity = []
    for rate in TAKE_UP_SENSITIVITY:
        claiming = newly_eligible & _take_up_mask(rate, weights)
        n_claiming = float(claiming.sum())
        sensitivity.append(
            {
                "take_up_rate": rate,
                "claiming": n_claiming,
                "additional_cost_bn": n_claiming * value_per_child / 1e9,
            }
        )

    # ── Step 7: Breakdowns of the additional cost ───────────────────────────
    print("Step 7: Breakdowns by region, household type, income quintile/quartile...")

    def breakdown_row(label, level_mask):
        claiming = newly_eligible & level_mask & takes_up
        return {
            "group": str(label),
            "newly_eligible": float((newly_eligible & level_mask).sum()),
            "additional_cost_bn": float(claiming.sum()) * value_per_child / 1e9,
        }

    by_region = sorted(
        (
            breakdown_row(_region_label(level), region == level)
            for level in set(region[junior_primary])
        ),
        key=lambda row: row["additional_cost_bn"],
        reverse=True,
    )
    by_household_type = sorted(
        (
            breakdown_row(level.replace("_", " ").capitalize(), family_type == level)
            for level in set(family_type[junior_primary])
        ),
        key=lambda row: row["additional_cost_bn"],
        reverse=True,
    )
    # Income groups: households ranked by PolicyEngine's published equivalised
    # HBAI net income. Quintiles fold the published deciles exactly; quartiles
    # use their own person-weighted quantile boundaries on the same concept.
    by_income_quintile = [
        breakdown_row(q, (income_decile >= 2 * q - 1) & (income_decile <= 2 * q))
        for q in range(1, 6)
    ]
    quartile_bounds = np.asarray(equiv_income.quantile([0.25, 0.5, 0.75]))
    quartile_index = np.searchsorted(quartile_bounds, equiv_income.values, side="right") + 1
    by_income_quartile = [
        breakdown_row(q, MicroSeries(quartile_index == q, weights=weights)) for q in range(1, 5)
    ]

    # ── Step 7b: Poverty impact ─────────────────────────────────────────────
    # Free school meals are income-in-kind that PolicyEngine adds to HBAI
    # household net income, so giving the newly-claiming children their meal
    # value can lift households over the absolute (BHC) poverty line. A fresh
    # simulation gets the boosted free_school_meals via set_input (which must
    # precede any calculate so dependents compute against the new value), then
    # poverty is compared person-weighted. Masks from the baseline index the
    # reformed series positionally (.values): person order is identical.
    print("Step 7b: Poverty impact (boost free_school_meals for newly-claiming children)...")
    boost = np.where(np.asarray(additional_meals.values, dtype=bool), value_per_child, 0.0)
    reformed = managed_microsimulation()
    reformed.set_input("free_school_meals", YEAR, np.asarray(fsm.values, dtype=float) + boost)

    base_pov = baseline.calculate("in_poverty_bhc", YEAR, map_to="person")
    ref_pov = reformed.calculate("in_poverty_bhc", YEAR, map_to="person")
    is_child = (age < 18).values

    def _poverty_block(base, ref):
        return {
            "baseline_rate": float(base.mean()),
            "reform_rate": float(ref.mean()),
            "rate_change_pp": (float(ref.mean()) - float(base.mean())) * 100,
            "headcount_lifted": float(base.sum() - ref.sum()),
        }

    poverty = {
        "all_people": _poverty_block(base_pov, ref_pov),
        "children": _poverty_block(base_pov[is_child], ref_pov[is_child]),
    }
    print(
        f"    poverty {poverty['all_people']['rate_change_pp']:.3f}pp; "
        f"{poverty['all_people']['headcount_lifted'] / 1e3:.0f}k lifted; "
        f"children {poverty['children']['rate_change_pp']:.3f}pp"
    )

    # ── Step 8: Write dashboard JSON ────────────────────────────────────────
    print("Step 8: Writing results JSON...")
    methods = {
        "baseline": (
            "Under true 2027 law a primary pupil is covered for free school "
            "meals if PolicyEngine's imputed free_school_meals is positive, or "
            "the household receives any passport benefit (Universal Credit — "
            "any household from September 2026 — Income Support, income-based "
            "JSA, income-related ESA, Pension Credit guarantee, or Child Tax "
            "Credit without Working Tax Credit). All read from the PolicyEngine "
            "microsimulation and summed with survey weights."
        ),
        "reform": (
            "The reform makes every primary-school pupil eligible. Universal "
            "Infant FSM already covers Reception-Year 2, so the marginal "
            "population is the junior years (age >= 7). Newly-eligible pupils "
            "are junior primary pupils not already covered under 2027 law."
        ),
        "take_up": (
            "Each eligible pupil takes a meal with probability equal to the "
            "take-up rate, drawn per person with a fixed seed (PolicyEngine "
            "UK's would_claim convention). Meals served are computed for the "
            "baseline and the reform with the SAME draw; the additional cost "
            "is the difference, so take-up applies to both sides and "
            "already-eligible pupils cancel."
        ),
        "value": (
            "Each additional meal is valued at the dataset's imputed "
            "free_school_meals value, the survey-weighted mean over current "
            "recipients — read from PolicyEngine, not hard-coded. For "
            "comparison the IFS values a meal at ~£460/pupil/year."
        ),
        "scope": (
            "Restricted to England via PolicyEngine's country variable; free "
            "school meals policy is devolved."
        ),
    }

    output = {
        "year": YEAR,
        "fiscal_year_label": f"{YEAR}-{(YEAR + 1) % 100:02d}",
        # The policyengine[uk] bundle exact-pins policyengine-uk, so the bundle
        # version alone identifies the whole simulation stack.
        "package_versions": {"policyengine": importlib.metadata.version("policyengine")},
        "methods": methods,
        **sources.as_json(),
        "value_per_child": value_per_child,
        "baseline": {
            "scope": REFORM_SCOPE_COUNTRY.title(),
            "n_primary_all_ages": n_primary_all,
            "n_primary_juniors": n_junior_primary,
            "n_covered_juniors": n_covered_junior,
            "n_uncovered_juniors": n_junior_primary - n_covered_junior,
            "n_meals_served": n_baseline_meals,
            "coverage_components": {
                "receives_fsm": float((junior_primary & receives_fsm).sum()),
                "universal_credit": float(
                    (junior_primary & ~receives_fsm & (passport["universal_credit"] > 0)).sum()
                ),
                "other_passport": float(
                    (
                        junior_primary
                        & ~receives_fsm
                        & (passport["universal_credit"] == 0)
                        & covered
                    ).sum()
                ),
            },
        },
        "reform": {
            "population_label": "All primary-school pupils (England)",
            "n_newly_eligible": n_newly_eligible,
            "take_up_rate": TAKE_UP_RATE.value,
            "n_additional_meals": n_additional,
            "n_meals_served": n_reform_meals,
            "additional_cost_bn": additional_cost / 1e9,
            "avg_value_per_child": value_per_child,
            "sensitivity": sensitivity,
            "poverty": poverty,
            "breakdowns": {
                "region": by_region,
                "household_type": by_household_type,
                "income_quintile": by_income_quintile,
                "income_quartile": by_income_quartile,
            },
        },
    }

    for destination in [
        REPO_ROOT / "data" / "free_school_meals_results.json",
        REPO_ROOT / "dashboard" / "public" / "data" / "free_school_meals_results.json",
    ]:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(output, indent=2, default=str))
        print(f"    wrote {destination}")

    print("Done.")
