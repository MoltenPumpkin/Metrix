"""Streak and summary calculations.

These are plain functions with no database access, so they are easy to test
and reason about: pass in a ``{day: value}`` mapping and get numbers back.
"""

from collections.abc import Iterable, Mapping
from datetime import date, timedelta

from .schemas import MetricStats

ONE_DAY = timedelta(days=1)


def is_done(value: float, goal: float | None) -> bool:
    """Return whether a day's value counts as done.

    Args:
        value: The day's logged value.
        goal: The metric's daily goal, or ``None`` if it has none.

    Returns:
        ``value >= goal`` when there is a goal, otherwise ``value > 0``.

    Examples:
        >>> is_done(1, None)
        True
        >>> is_done(6, goal=8)
        False
    """
    return value >= goal if goal is not None else value > 0


def longest_streak(done_days: Iterable[date]) -> int:
    """Return the length of the longest run of consecutive days.

    Args:
        done_days: Days that count as done, in any order.

    Returns:
        The most consecutive days, or 0 if there are none.
    """
    best = run = 0
    previous: date | None = None
    for day in sorted(done_days):
        run = run + 1 if previous is not None and day - previous == ONE_DAY else 1
        best = max(best, run)
        previous = day
    return best


def current_streak(done_days: set[date], today: date) -> int:
    """Return the number of consecutive done days ending today.

    If today isn't done yet the streak isn't broken: counting starts from
    yesterday instead, because the user still has time to log today.

    Args:
        done_days: Days that count as done.
        today: The date to count back from.

    Returns:
        The current streak length in days.
    """
    day = today if today in done_days else today - ONE_DAY
    streak = 0
    while day in done_days:
        streak += 1
        day -= ONE_DAY
    return streak


def compute_stats(
    values: Mapping[date, float],
    goal: float | None,
    start: date,
    end: date,
    today: date,
) -> MetricStats:
    """Summarise a metric's values.

    Args:
        values: Every logged value of the metric, keyed by day.
        goal: The metric's daily goal, or ``None``.
        start: First day of the range for totals and completion (inclusive).
        end: Last day of the range (inclusive).
        today: Today's date, used for the current streak. Passed in, rather
            than read from the clock, so tests are repeatable.

    Returns:
        Streaks over all history plus totals over ``start``..``end``.
    """
    done_days = {day for day, value in values.items() if is_done(value, goal)}
    in_range = {day: value for day, value in values.items() if start <= day <= end}

    days_in_range = (end - start).days + 1
    days_done = sum(1 for day in in_range if day in done_days)
    total = sum(in_range.values())

    return MetricStats(
        current_streak=current_streak(done_days, today),
        longest_streak=longest_streak(done_days),
        days_done=days_done,
        days_in_range=days_in_range,
        completion_rate=days_done / days_in_range if days_in_range > 0 else 0,
        total=total,
        average=total / len(in_range) if in_range else 0,
        start=start,
        end=end,
    )
