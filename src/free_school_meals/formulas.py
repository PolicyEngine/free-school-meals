"""Free-school-meals eligibility arithmetic, shared by the pipeline and tests.

Weight-preserving: every input is a microdf ``MicroSeries`` (or a plain
boolean array in tests). Boolean ``|``, ``&`` and ``~`` propagate survey
weights, so masks built here stay population-weighted. Never coerce inputs
with ``np.asarray`` — that would strip MicroSeries weights, which the pipeline
relies on for native aggregation.
"""

from __future__ import annotations


def covered_under_current_law(
    *,
    receives_fsm,
    universal_credit,
    income_support,
    jsa_income,
    esa_income,
    pension_credit,
    child_tax_credit,
    working_tax_credit,
):
    """Whether a pupil is already covered for FSM under true 2027 law.

    Covered if they already receive free school meals in the data, OR the
    household receives any passport benefit. From September 2026 every
    Universal Credit household qualifies (the £7,400 earnings test was
    abolished). Child Tax Credit passports only when not also on Working Tax
    Credit. By 2027 the legacy routes are ~0 (migrated to Universal Credit),
    so the Universal Credit term dominates.
    """
    return (
        receives_fsm
        | (universal_credit > 0)
        | (income_support > 0)
        | (jsa_income > 0)
        | (esa_income > 0)
        | (pension_credit > 0)
        | ((child_tax_credit > 0) & (working_tax_credit == 0))
    )


def meals_served(*, in_population, receives_fsm, also_eligible, takes_up):
    """Pupils in ``in_population`` who actually get a meal.

    Existing recipients already take up (the imputed value reflects realised
    take-up); every other eligible pupil takes the meal where ``takes_up`` is
    true. The same per-person take-up draw is applied to the baseline and the
    reform, so the reform's additional meals are the difference between them.
    """
    return in_population & (receives_fsm | (also_eligible & takes_up))
