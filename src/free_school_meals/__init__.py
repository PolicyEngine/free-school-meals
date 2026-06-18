"""Universal primary free school meals analysis.

Models making every primary-school pupil in England eligible for free school
meals, costed against true 2027 law (in which all Universal-Credit households
are already eligible), using the PolicyEngine (`policyengine.py`) UK
microsimulation.
"""

from .formulas import covered_under_current_law, meals_served

__all__ = [
    "covered_under_current_law",
    "meals_served",
    "run",
]


def __getattr__(name: str):
    # `run` pulls in the PolicyEngine stack, which only the [simulation]
    # extra installs; import it lazily so the eligibility-logic tests run
    # without it.
    if name == "run":
        from .pipeline import run

        return run
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
