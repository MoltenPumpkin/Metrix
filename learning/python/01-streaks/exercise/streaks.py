"""Streak calculations for daily habits.

A *done day* is a day whose value reaches the metric's goal. These functions
answer "how many days in a row?" questions about done days.
"""

from collections.abc import Iterable
from datetime import date, timedelta

ONE_DAY = timedelta(days=1)


def is_done(value: float, goal: float | None) -> bool:
    """Return whether a day's value counts as done.

    Args:
        value: The day's logged value.
        goal: The daily goal, or ``None`` if there is none.

    Returns:
        ``value >= goal`` when there is a goal, otherwise ``value > 0``.
    """
    # TODO: implement
    raise NotImplementedError


def longest_streak(done_days: Iterable[date]) -> int:
    """Return the length of the longest run of consecutive days.

    Args:
        done_days: Days that count as done, in any order.

    Returns:
        The most consecutive days, or 0 if there are none.
    """
    # TODO: implement
    raise NotImplementedError


def current_streak(done_days: set[date], today: date) -> int:
    """Return the number of consecutive done days ending today.

    If today isn't done yet, counting starts from yesterday, because the user
    still has time to log today.

    Args:
        done_days: Days that count as done.
        today: The date to count back from.

    Returns:
        The current streak length in days.
    """
    # TODO: implement
    raise NotImplementedError
