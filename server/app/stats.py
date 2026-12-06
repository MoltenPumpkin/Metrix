"""Pure functions for streaks / summary stats so they are easy to test."""

from datetime import date, timedelta

from .schemas import MetricStats


def is_done(value: float, goal: float | None) -> bool:
    return value >= goal if goal is not None else value > 0


def compute_stats(
    values: dict[date, float], goal: float | None, start: date, end: date, today: date
) -> MetricStats:
    done_days = {d for d, v in values.items() if is_done(v, goal)}
    in_range = {d: v for d, v in values.items() if start <= d <= end}

    # Longest streak over all history.
    longest = run = 0
    prev: date | None = None
    for d in sorted(done_days):
        run = run + 1 if prev is not None and d - prev == timedelta(days=1) else 1
        longest = max(longest, run)
        prev = d

    # Current streak: counts back from today. If today isn't logged yet the
    # streak is still "alive" from yesterday.
    cursor = today if today in done_days else today - timedelta(days=1)
    current = 0
    while cursor in done_days:
        current += 1
        cursor -= timedelta(days=1)

    days_in_range = (end - start).days + 1
    days_done = sum(1 for d in in_range if d in done_days)
    total = sum(in_range.values())
    return MetricStats(
        current_streak=current,
        longest_streak=longest,
        days_done=days_done,
        days_in_range=days_in_range,
        completion_rate=days_done / days_in_range if days_in_range else 0,
        total=total,
        average=total / len(in_range) if in_range else 0,
        start=start,
        end=end,
    )
