# 02 · Stats summary

| | |
|---|---|
| **Track** | Python |
| **You'll build** | `compute_stats` and the `MetricStats` model from `server/app/stats.py` and `schemas.py` |
| **Time** | 45 minutes |
| **Prerequisites** | [01 · Streaks](../01-streaks/) |

## What you'll learn

- Describing data with a **Pydantic model**, and why that beats a plain `dict`
- Dict and set **comprehensions**
- Filtering by a date range
- Avoiding division by zero
- Writing functions that are easy to test, by passing "today" in instead of reading the clock

## Background

### Pydantic models

A Pydantic model is a class that declares its fields with type hints. Pydantic checks (and, where it's safe, converts) the values when you create one:

```python
from pydantic import BaseModel

class Point(BaseModel):
    x: int
    y: int

p = Point(x=1, y="2")   # "2" is converted to 2
p.y + 1                 # 3
p.model_dump()          # {'x': 1, 'y': 2}
Point(x=1)              # ValidationError: y is missing
```

Compared with returning `{"x": 1, "y": 2}`, a model gives you autocomplete, type checking, and an error as soon as something is wrong. FastAPI (assignment 04) uses these models to turn Python objects into JSON.

### Comprehensions

Comprehensions build a collection in one expression:

```python
squares = {n: n * n for n in range(4)}           # {0: 0, 1: 1, 2: 4, 3: 9}
evens = {n for n in range(10) if n % 2 == 0}     # {0, 2, 4, 6, 8}
```

### Passing "today" in

If a function calls `date.today()` itself, its result changes every day, and a test written today could fail tomorrow. Taking `today` as a parameter keeps the function **pure**: the same inputs always give the same output.

## Your task

Work in `exercise/stats.py`. `exercise/streaks.py` already contains the finished code from assignment 01.

1. Fill in **`MetricStats`** with these fields:

   | Field | Type | Meaning |
   |---|---|---|
   | `current_streak` | `int` | From `current_streak()` |
   | `longest_streak` | `int` | From `longest_streak()`, over **all** history |
   | `days_done` | `int` | Done days inside the range |
   | `days_in_range` | `int` | Number of days from `start` to `end`, both included |
   | `completion_rate` | `float` | `days_done / days_in_range` |
   | `total` | `float` | Sum of the values inside the range |
   | `average` | `float` | `total` divided by the number of days **that have a value** in the range; `0` if there are none |
   | `start` | `date` | |
   | `end` | `date` | |

2. Implement **`compute_stats(values, goal, start, end, today)`**:
   - `values` is a dict mapping each logged day to its value, e.g. `{date(2026, 3, 9): 1.0}`.
   - Streaks look at every value; all the other fields only look at days from `start` to `end`.

### Example

```python
values = {date(2026, 3, 10): 10.0, date(2026, 3, 9): 4.0, date(2026, 2, 8): 9.0}
compute_stats(values, goal=8, start=date(2026, 3, 1), end=date(2026, 3, 10), today=date(2026, 3, 10))
# MetricStats(current_streak=1, longest_streak=1, days_done=1, days_in_range=10,
#             completion_rate=0.1, total=14.0, average=7.0, start=..., end=...)
```

## Check your work

```bash
learning/check.sh 02
```

## Hints

<details>
<summary>Hint 1: two dictionaries</summary>

Build two things first: a set of every done day (for the streaks), and a dict of only the values inside the range (for everything else). `start <= day <= end` is valid Python.
</details>

<details>
<summary>Hint 2: counting days in a range</summary>

`(end - start).days` is the number of days *between* them. Is that inclusive of both ends?
</details>

## Stretch goals

- Add a `best_day: date | None` field holding the day with the highest value in the range.
- Make `MetricStats` reject a negative `days_done`, using `Field(ge=0)` from Pydantic.

## How this maps to Metrix

`MetricStats` is in `server/app/schemas.py` (it extends `SQLModel`, which is built on Pydantic). `compute_stats` is in `server/app/stats.py`. The stats endpoint in assignment 06 calls it.
