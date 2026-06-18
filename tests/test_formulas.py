"""Eligibility-logic tests that run without the PolicyEngine simulation stack.

The formulas only use boolean ``|``, ``&``, ``~`` and comparison operators, so
microdf ``MicroSeries`` and plain numpy arrays behave identically here. Using
numpy arrays keeps the test dependency-light (no [simulation] extra needed).
"""

from __future__ import annotations

import numpy as np

from free_school_meals.formulas import covered_under_current_law, meals_served


def _zeros(n):
    return np.zeros(n)


def test_universal_credit_household_is_covered():
    n = 4
    covered = covered_under_current_law(
        receives_fsm=np.array([False, False, False, False]),
        universal_credit=np.array([0.0, 100.0, 0.0, 0.0]),
        income_support=_zeros(n),
        jsa_income=_zeros(n),
        esa_income=_zeros(n),
        pension_credit=_zeros(n),
        child_tax_credit=_zeros(n),
        working_tax_credit=_zeros(n),
    )
    assert list(covered) == [False, True, False, False]


def test_current_recipient_is_covered_even_without_a_passport_benefit():
    n = 2
    covered = covered_under_current_law(
        receives_fsm=np.array([True, False]),
        universal_credit=_zeros(n),
        income_support=_zeros(n),
        jsa_income=_zeros(n),
        esa_income=_zeros(n),
        pension_credit=_zeros(n),
        child_tax_credit=_zeros(n),
        working_tax_credit=_zeros(n),
    )
    assert list(covered) == [True, False]


def test_child_tax_credit_passports_only_without_working_tax_credit():
    n = 2
    covered = covered_under_current_law(
        receives_fsm=np.array([False, False]),
        universal_credit=_zeros(n),
        income_support=_zeros(n),
        jsa_income=_zeros(n),
        esa_income=_zeros(n),
        pension_credit=_zeros(n),
        child_tax_credit=np.array([500.0, 500.0]),
        working_tax_credit=np.array([0.0, 100.0]),
    )
    assert list(covered) == [True, False]


def test_additional_meals_are_only_the_non_covered_who_take_up():
    # One pupil per case: already-recipient, covered-non-recipient, newly-eligible
    # taking up, newly-eligible not taking up.
    in_pop = np.array([True, True, True, True])
    receives = np.array([True, False, False, False])
    covered = np.array([True, True, False, False])
    takes_up = np.array([True, True, True, False])

    also_eligible_baseline = covered & ~receives
    baseline = meals_served(
        in_population=in_pop,
        receives_fsm=receives,
        also_eligible=also_eligible_baseline,
        takes_up=takes_up,
    )
    reform = meals_served(
        in_population=in_pop,
        receives_fsm=receives,
        also_eligible=~receives,
        takes_up=takes_up,
    )
    additional = reform & ~baseline
    # Only the third pupil (newly eligible AND takes up) is additional.
    assert list(additional) == [False, False, True, False]
