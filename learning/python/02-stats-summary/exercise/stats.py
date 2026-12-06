"""Summary statistics for one metric."""

from collections.abc import Mapping
from datetime import date

from pydantic import BaseModel

from streaks import current_streak, is_done, longest_streak  # noqa: F401  (you'll use these)


class MetricStats(BaseModel):
    """Summary of a metric over a date range (``start`` to ``end`` inclusive).

    Streaks cover the metric's whole history; every other field covers only
    the range.
    """

    # TODO: declare the fields listed in the README, e.g.
    # current_streak: int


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
    # TODO: implement
    raise NotImplementedError
