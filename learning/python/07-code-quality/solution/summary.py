"""Weekly summaries of a metric's daily values.

Weeks start on Monday. Each function takes values keyed by day, the same
shape ``compute_stats`` uses.
"""

from collections import defaultdict
from collections.abc import Mapping
from datetime import date, timedelta


def week_start(day: date) -> date:
    """Return the Monday of the week containing ``day``.

    Args:
        day: Any date.

    Returns:
        The Monday on or before ``day``.
    """
    return day - timedelta(days=day.weekday())


def weekly_totals(values: Mapping[date, float]) -> dict[date, float]:
    """Add up values per week.

    Args:
        values: Daily values keyed by day.

    Returns:
        The total of each week, keyed by the week's Monday.
    """
    totals: defaultdict[date, float] = defaultdict(float)
    for day, value in values.items():
        totals[week_start(day)] += value
    return dict(totals)


def best_week(values: Mapping[date, float]) -> date | None:
    """Find the week with the highest total.

    Args:
        values: Daily values keyed by day.

    Returns:
        The Monday of the best week, or ``None`` if there are no values.
        If several weeks tie, the earliest one wins.
    """
    totals = weekly_totals(values)
    if not totals:
        return None
    return max(sorted(totals), key=lambda monday: totals[monday])


def format_week(start: date, total: float, unit: str = "") -> str:
    """Describe a week's total, e.g. ``"Mar 09 - Mar 15: 12 km"``.

    Args:
        start: The week's Monday.
        total: The week's total.
        unit: Optional unit to show after the total.

    Returns:
        A one-line description.
    """
    end = start + timedelta(days=6)
    text = f"{start:%b %d} - {end:%b %d}: {total:g}"
    return f"{text} {unit}" if unit else text
