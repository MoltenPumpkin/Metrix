"""Behaviour tests for assignment 07. Run with: learning/check.sh 07."""

from datetime import date

from summary import best_week, format_week, weekly_totals

MON = date(2026, 3, 9)
values = {
    date(2026, 3, 9): 3.0,  # Monday
    date(2026, 3, 15): 2.0,  # Sunday, same week
    date(2026, 3, 16): 10.0,  # next Monday
}


def test_weekly_totals() -> None:
    assert weekly_totals(values) == {MON: 5.0, date(2026, 3, 16): 10.0}


def test_weekly_totals_does_not_remember_previous_calls() -> None:
    weekly_totals(values)
    assert weekly_totals({MON: 1.0}) == {MON: 1.0}


def test_best_week() -> None:
    assert best_week(values) == date(2026, 3, 16)
    assert best_week({}) is None


def test_best_week_tie_goes_to_earliest() -> None:
    assert best_week({date(2026, 3, 16): 1.0, MON: 1.0}) == MON


def test_format_week() -> None:
    assert format_week(MON, 12, "km") == "Mar 09 - Mar 15: 12 km"
    assert format_week(MON, 2.5) == "Mar 09 - Mar 15: 2.5"
