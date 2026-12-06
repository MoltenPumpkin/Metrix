"""Tests for assignment 01. Run with: learning/check.sh 01."""

from datetime import date, timedelta

from streaks import current_streak, is_done, longest_streak

TODAY = date(2026, 3, 10)


def days_ago(*offsets: int) -> set[date]:
    """Return the dates that are each offset number of days before TODAY."""
    return {TODAY - timedelta(days=n) for n in offsets}


class TestIsDone:
    def test_without_goal_positive_value_is_done(self) -> None:
        assert is_done(1, None) is True
        assert is_done(0.5, None) is True

    def test_without_goal_zero_is_not_done(self) -> None:
        assert is_done(0, None) is False

    def test_with_goal_reaching_it_is_done(self) -> None:
        assert is_done(8, 8) is True
        assert is_done(9, 8) is True

    def test_with_goal_below_it_is_not_done(self) -> None:
        assert is_done(7.9, 8) is False

    def test_goal_of_zero_is_a_real_goal(self) -> None:
        # 0 is not None: a goal of 0 means any value (even 0) counts.
        assert is_done(0, 0) is True


class TestLongestStreak:
    def test_no_days(self) -> None:
        assert longest_streak([]) == 0

    def test_single_day(self) -> None:
        assert longest_streak(days_ago(5)) == 1

    def test_finds_longest_run_in_any_order(self) -> None:
        assert longest_streak([*days_ago(8, 1, 2, 3, 5, 6, 7)]) == 4

    def test_crosses_month_boundary(self) -> None:
        days = [date(2026, 2, 27), date(2026, 2, 28), date(2026, 3, 1)]
        assert longest_streak(days) == 3

    def test_accepts_any_iterable(self) -> None:
        assert longest_streak(d for d in days_ago(0, 1)) == 2


class TestCurrentStreak:
    def test_includes_today(self) -> None:
        assert current_streak(days_ago(0, 1, 2), TODAY) == 3

    def test_today_not_logged_yet_keeps_streak(self) -> None:
        assert current_streak(days_ago(1, 2), TODAY) == 2

    def test_missed_yesterday_breaks_streak(self) -> None:
        assert current_streak(days_ago(2, 3), TODAY) == 0

    def test_gap_stops_counting(self) -> None:
        assert current_streak(days_ago(0, 1, 3, 4, 5), TODAY) == 2

    def test_no_days(self) -> None:
        assert current_streak(set(), TODAY) == 0
