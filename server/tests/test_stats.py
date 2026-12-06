"""Tests for the pure calculations in :mod:`app.stats`."""

from datetime import date, timedelta

from app.stats import compute_stats, current_streak, is_done, longest_streak

TODAY = date(2026, 3, 10)


def days_ago(*offsets: int) -> set[date]:
    """Return the dates that are each offset number of days before ``TODAY``."""
    return {TODAY - timedelta(days=n) for n in offsets}


def test_is_done_without_goal() -> None:
    """Without a goal any positive value counts."""
    assert is_done(1, None)
    assert not is_done(0, None)


def test_is_done_with_goal() -> None:
    """With a goal the value must reach it."""
    assert is_done(8, 8)
    assert not is_done(7.9, 8)


def test_longest_streak() -> None:
    """The longest run is found regardless of input order."""
    assert longest_streak(days_ago(8, 1, 2, 3, 5, 6, 7)) == 4
    assert longest_streak([]) == 0


def test_current_streak_counts_today() -> None:
    """A streak that includes today counts today."""
    assert current_streak(days_ago(0, 1, 2), TODAY) == 3


def test_current_streak_survives_until_today_is_over() -> None:
    """If today isn't logged yet, the streak continues from yesterday."""
    assert current_streak(days_ago(1, 2), TODAY) == 2


def test_current_streak_broken() -> None:
    """A missed day before yesterday breaks the streak."""
    assert current_streak(days_ago(2, 3), TODAY) == 0


def test_compute_stats_range_and_goal() -> None:
    """Totals cover only the range; done days respect the goal."""
    values = {TODAY: 10.0, TODAY - timedelta(days=1): 4.0, TODAY - timedelta(days=30): 9.0}
    stats = compute_stats(values, goal=8, start=TODAY - timedelta(days=9), end=TODAY, today=TODAY)
    assert stats.days_in_range == 10
    assert stats.days_done == 1
    assert stats.total == 14
    assert stats.average == 7
    assert stats.current_streak == 1
