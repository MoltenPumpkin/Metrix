# 06 · Entries and stats

| | |
|---|---|
| **Track** | Python |
| **You'll build** | The rest of `server/app/routes.py`: logging days, listing them, and the stats endpoint. After this, your server does everything the real one does. |
| **Time** | 1–1.5 hours |
| **Prerequisites** | [02 · Stats summary](../02-stats-summary/), [03 · Database models](../03-database-models/), [05 · FastAPI with a database](../05-fastapi-database/) |

## What you'll learn

- Designing URLs for **nested resources**: `/metrics/{id}/entries/{day}`
- Using `PUT` for "create or replace" (it's **idempotent**: sending it twice has the same effect as once)
- Typed path parameters: FastAPI turns `"2026-03-10"` into a `date`
- **Query parameters with defaults** for date ranges
- Reusing pure logic (your `compute_stats` from assignment 02) inside an endpoint
- Keeping data consistent: deleting a metric must delete its entries

## Background

### The entry endpoints

An entry belongs to a metric, and there's at most one per day, so the day itself identifies it. No separate entry id is needed in the URL:

| Request | Meaning |
|---|---|
| `GET /api/metrics/1/entries?start=2026-03-01&end=2026-03-31` | Metric 1's entries in March |
| `PUT /api/metrics/1/entries/2026-03-10` with `{"value": 6, "note": ""}` | Set March 10th to 6 (create or replace) |
| `DELETE /api/metrics/1/entries/2026-03-10` | Clear March 10th |
| `GET /api/metrics/1/stats` | Streaks and totals, by default for the last 365 days |

`PUT` fits "set this day to this value": whether or not the day already had a value, the result is the same. `POST` would suggest "add another one".

### Date parameters

FastAPI parses dates for you. A badly formatted date gets a `422` automatically:

```python
@app.get("/api/days/{day}")
def show(day: date, start: date | None = None) -> str: ...
```

## Your task

Provided and complete: `models.py` (now with `Entry`, `EntryWrite` and `EntryRead`), `stats.py` (your work from assignments 01–02), `db.py`, and the metric endpoints in `main.py`.

In `exercise/main.py`:

1. **`resolve_range(start, end)`**: fill in missing ends. `end` defaults to `date.today()`, `start` to 364 days before `end` (so 365 days in total). Raise a **400** with detail `"start must not be after end"` if `start > end`.
2. **`find_entry(session, metric_id, day)`**: return the entry or `None`.
3. **Fix `delete_metric`** so it deletes the metric's entries first.
4. The endpoints below. Each returns **404** if the metric doesn't exist.

| Endpoint | Behaviour |
|---|---|
| `GET /api/metrics/{metric_id}/entries` | Entries between `start` and `end` (optional query parameters, both inclusive), oldest first, as `EntryRead`. |
| `PUT /api/metrics/{metric_id}/entries/{day}` | Create or replace the day's entry from an `EntryWrite` body. Return it as `EntryRead`. |
| `DELETE /api/metrics/{metric_id}/entries/{day}` | Delete the day's entry. Return **204**, even if there was no entry. |
| `GET /api/metrics/{metric_id}/stats` | `compute_stats` over **all** the metric's entries, for the range, with `today=date.today()`. |

## Check your work

```bash
learning/check.sh 06
```

Then compare your `main.py` with `server/app/routes.py`. Apart from the file layout, they should do the same things.

## Hints

<details>
<summary>Hint 1: comparing columns in a query</summary>

`select(Entry).where(Entry.metric_id == metric_id, col(Entry.day) >= start, col(Entry.day) <= end).order_by(col(Entry.day))`
</details>

<details>
<summary>Hint 2: turning a table row into EntryRead</summary>

`EntryRead.model_validate(entry, from_attributes=True)` reads the attributes of any object, including a table row.
</details>

<details>
<summary>Hint 3: deleting many rows at once</summary>

```python
from sqlmodel import delete
session.exec(delete(Entry).where(col(Entry.metric_id) == metric_id))
```
</details>

## Stretch goals

- Add `GET /api/metrics/{metric_id}/entries/{day}` returning one entry, or 404.
- Reject `PUT` for a day in the future with a **400**.

## How this maps to Metrix

Your `main.py` is now equivalent to `server/app/main.py` plus `routes.py`. The real server splits the code into modules (`routes`, `models`, `schemas`, `stats`, `db`) to keep each file focused; assignment 07 polishes code to its standard.
