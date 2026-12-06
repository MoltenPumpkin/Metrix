"""Summary statistics for one metric (reference solution)."""

from collections.abc import Mapping
from datetime import date

from pydantic import BaseModel

from streaks import current_streak, is_done, longest_streak


class MetricStats(BaseModel):
    """Summary of a metric over a date range (``start`` to ``end`` inclusive).

    Streaks cover the metric's whole history; every other field covers only
    the range.
    """

    current_streak: int
    longest_streak: int
    days_done: int
    days_in_range: int
    completion_rate: float
    total: float
    average: float
    start: date
    end: date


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
        start: First day of the range (inclusive).
        end: Last day of the range (inclusive).
        today: Today's date, used for the current streak.

    Returns:
        Streaks over all history plus totals over ``start``..``end``.
    """
    done_days = {day for day, value in values.items() if is_done(value, goal)}
    in_range = {day: value for day, value in values.items() if start <= day <= end}

    days_in_range = (end - start).days + 1  # +1 because both ends count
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
