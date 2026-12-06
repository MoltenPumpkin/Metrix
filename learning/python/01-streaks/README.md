# 01 · Streaks

| | |
|---|---|
| **Track** | Python |
| **You'll build** | The streak logic behind `server/app/stats.py` |
| **Time** | 30–45 minutes |
| **Prerequisites** | Basic Python: functions, `if`, `for` loops |

## What you'll learn

- Working with dates using `datetime.date` and `datetime.timedelta`
- Type hints, including `X | None` and `Iterable`
- Sets for fast "is this in here?" checks
- Sorting, and walking through a sorted list while remembering the previous item

## Background

### Dates

`date` stores a calendar day without a time. `timedelta` is a length of time. Subtracting two dates gives a `timedelta`, and adding a `timedelta` to a date gives another date:

```python
from datetime import date, timedelta

today = date(2026, 3, 10)
yesterday = today - timedelta(days=1)    # date(2026, 3, 9)
today - yesterday == timedelta(days=1)   # True
date(2026, 3, 1) < date(2026, 3, 10)     # True: dates compare in calendar order
```

### Sets

A `set` is an unordered collection with no duplicates. Checking `x in my_set` is fast however big the set is, whereas `x in my_list` has to look at every item. You'll check "was this day done?" many times, so a set is the right container.

```python
done = {date(2026, 3, 9), date(2026, 3, 10)}
date(2026, 3, 9) in done  # True
```

### Type hints

Type hints document what a function accepts and returns. Python doesn't enforce them at runtime, but tools such as mypy (assignment 07) do.

```python
def is_done(value: float, goal: float | None) -> bool: ...
```

`float | None` means "a float, or `None`". `Iterable[date]` means "anything you can loop over that gives dates": a list, a set, a generator…

## Your task

Open `exercise/streaks.py` and implement the three functions. Each one currently raises `NotImplementedError`.

1. **`is_done(value, goal)`**: return whether a day counts as done.
   - With a goal: done when `value >= goal`.
   - Without a goal (`None`): done when `value > 0`.
2. **`longest_streak(done_days)`**: return the length of the longest run of consecutive days. The days can arrive in any order. Return `0` for no days.
3. **`current_streak(done_days, today)`**: count consecutive done days going back from `today`.
   - If `today` isn't done yet, the streak isn't broken, because the user can still log today. Start counting from yesterday instead.

### Examples

```python
is_done(1, None)       # True
is_done(6, goal=8)     # False

d = lambda n: date(2026, 3, 10) - timedelta(days=n)   # "n days ago"
longest_streak([d(8), d(1), d(2), d(3), d(5), d(6), d(7)])  # 4  (days 5–8)
current_streak({d(0), d(1), d(2)}, today=d(0))              # 3
current_streak({d(1), d(2)}, today=d(0))                    # 2  (today not logged yet)
current_streak({d(2), d(3)}, today=d(0))                    # 0  (yesterday was missed)
```

## Check your work

From the repository root:

```bash
learning/check.sh 01
```

All tests pass when you're done. The tests are in `tests/test_streaks.py`; reading them is a good way to see exactly what's expected.

## Hints

<details>
<summary>Hint 1: longest_streak</summary>

Sort the days first. Then walk through them, keeping the current run length and the best so far. When a day is exactly one day after the previous one, the run grows; otherwise it restarts at 1.
</details>

<details>
<summary>Hint 2: current_streak</summary>

Pick a starting day (`today`, or yesterday if today isn't in the set), then loop with `while day in done_days:`, adding one to the count and stepping `day` back one day each time.
</details>

## Stretch goals

- Add a doctest example to each docstring and run it with `python -m doctest exercise/streaks.py -v`.
- Write `days_since_last_done(done_days, today)`.

## How this maps to Metrix

These are the same functions as `is_done`, `longest_streak` and `current_streak` in `server/app/stats.py`. Compare your version with that file, or with `solution/streaks.py`.
