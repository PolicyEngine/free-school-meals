"""Command-line entry point for the free school meals pipeline.

Exposes a :func:`main` callable that ``[project.scripts]`` registers as
``free-school-meals-build`` and that ``__main__.py`` invokes for
``python -m free_school_meals``.

All assumptions come from :mod:`free_school_meals.sources`, where each value
carries a description and a source URL.
"""

from __future__ import annotations

import argparse

from .pipeline import run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="free-school-meals-build",
        description="Generate dashboard-ready universal primary free school meals results.",
    )
    parser.add_argument(
        "--year",
        type=int,
        required=True,
        help="Tax year to cost the reform in (e.g. 2027).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    run(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
