"""Tests for assignment 02. Run with: learning/check.sh 02."""

from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from stats import MetricStats, compute_stats

TODAY = date(2026, 3, 10)
START = TODAY - timedelta(days=9)  # a 10-day range


def ago(n: int) -> date:
    """Return the date n days before TODAY."""
    return TODAY - timedelta(days=n)


class TestMetricStatsModel:
    def test_has_all_fields(self) -> None:
        expected = {
            "current_streak",
            "longest_streak",
            "days_done",
            "days_in_range",
            "completion_rate",
            "total",
            "average",
            "start",
            "end",
        }
        assert set(MetricStats.model_fields) == expected

    def test_validates_types(self) -> None:
        with pytest.raises(ValidationError):
            MetricStats(
                current_streak="not a number",
                longest_streak=0,
                days_done=0,
                days_in_range=1,
                completion_rate=0,
                total=0,
                average=0,
                start=TODAY,
                end=TODAY,
            )


class TestComputeStats:
    def test_empty(self) -> None:
        stats = compute_stats({}, None, START, TODAY, TODAY)
        assert stats.days_in_range == 10
        assert stats.days_done == 0
        assert stats.completion_rate == 0
        assert stats.total == 0
        assert stats.average == 0
        assert stats.current_streak == 0

    def test_range_includes_both_ends(self) -> None:
        stats = compute_stats({START: 1, TODAY: 1}, None, START, TODAY, TODAY)
        assert stats.days_in_range == 10
        assert stats.days_done == 2

    def test_single_day_range(self) -> None:
        stats = compute_stats({TODAY: 1}, None, TODAY, TODAY, TODAY)
        assert stats.days_in_range == 1
        assert stats.completion_rate == 1

    def test_totals_ignore_days_outside_range(self) -> None:
        values = {ago(0): 10.0, ago(1): 4.0, ago(30): 9.0}
        stats = compute_stats(values, 8, START, TODAY, TODAY)
        assert stats.total == 14
        assert stats.average == 7
        assert stats.days_done == 1
        assert stats.completion_rate == pytest.approx(0.1)

    def test_streaks_use_all_history(self) -> None:
        # A 5-day streak entirely before the range still counts as the longest.
        values = {ago(n): 1.0 for n in range(20, 25)}
        values[ago(0)] = 1.0
        stats = compute_stats(values, None, START, TODAY, TODAY)
        assert stats.longest_streak == 5
        assert stats.current_streak == 1

    def test_goal_decides_done_days(self) -> None:
        values = {ago(0): 8.0, ago(1): 7.0, ago(2): 9.0}
        stats = compute_stats(values, 8, START, TODAY, TODAY)
        assert stats.days_done == 2
        assert stats.current_streak == 1

    def test_returns_range(self) -> None:
        stats = compute_stats({}, None, START, TODAY, TODAY)
        assert (stats.start, stats.end) == (START, TODAY)
