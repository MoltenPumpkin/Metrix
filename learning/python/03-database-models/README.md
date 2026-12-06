# 03 · Database models

| | |
|---|---|
| **Track** | Python |
| **You'll build** | The `Metric` and `Entry` tables from `server/app/models.py`, plus small helper functions to read and write them |
| **Time** | 1 hour |
| **Prerequisites** | [02 · Stats summary](../02-stats-summary/) (Pydantic models) |

## What you'll learn

- What a database table, row, primary key and foreign key are
- Declaring tables with **SQLModel** (Pydantic + SQLAlchemy in one class)
- Enums with `StrEnum`
- The session lifecycle: `add` → `commit` → `refresh`
- Querying with `select(...).where(...)`
- **Upserting**: update a row if it exists, otherwise insert it

## Background

### Tables and rows

A database **table** is like a spreadsheet: each **row** is one record and each **column** is one field. Metrix has two tables:

```
metric                                   entry
┌────┬──────────┬─────────┬──────┐      ┌────┬───────────┬────────────┬───────┐
│ id │ name     │ kind    │ goal │      │ id │ metric_id │ day        │ value │
├────┼──────────┼─────────┼──────┤      ├────┼───────────┼────────────┼───────┤
│  1 │ Meditate │ boolean │ NULL │ ◄─── │  1 │         1 │ 2026-03-09 │     1 │
│  2 │ Water    │ number  │    8 │ ◄─┐  │  2 │         1 │ 2026-03-10 │     1 │
└────┴──────────┴─────────┴──────┘   └─ │  3 │         2 │ 2026-03-10 │     6 │
                                        └────┴───────────┴────────────┴───────┘
```

- `id` is the **primary key**: a unique number the database assigns to each row.
- `entry.metric_id` is a **foreign key**: it points at a row in `metric`.
- A **unique constraint** on (`metric_id`, `day`) means there can only be one entry per metric per day.

### SQLModel

SQLModel lets one class be both a Pydantic model and a database table:

```python
from sqlmodel import Field, SQLModel

class Book(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)  # None until saved
    title: str
    pages: int = 0
```

### Sessions

You talk to the database through a **session**. Changes are only saved when you `commit`:

```python
from sqlmodel import Session, create_engine, select

engine = create_engine("sqlite://")       # "sqlite://" = in memory, gone when the program ends
SQLModel.metadata.create_all(engine)      # create the tables

with Session(engine) as session:
    book = Book(title="Dune")
    session.add(book)          # stage the new row
    session.commit()           # write it to the database
    session.refresh(book)      # reload it, so book.id is filled in

    query = select(Book).where(Book.pages > 100)
    long_books = session.exec(query).all()
    first = session.exec(select(Book).where(Book.title == "Dune")).first()  # or None
```

### Enums

A `StrEnum` is a fixed set of named string values. Pydantic will reject any other value:

```python
from enum import StrEnum

class Color(StrEnum):
    red = "red"
    green = "green"
```

## Your task

### 1. `exercise/models.py`

- **`MetricKind`**: a `StrEnum` with the values `"boolean"` and `"number"`.
- **`Metric`** table with:
  `id` (primary key), `name: str`, `description: str = ""`, `kind: MetricKind = MetricKind.boolean`, `unit: str = ""`, `goal: float | None = None`.
- **`Entry`** table with:
  `id` (primary key), `metric_id: int` (foreign key to `metric.id`), `day: date`, `value: float = 1`, `note: str = ""`,
  and a unique constraint on `metric_id` + `day`.

### 2. `exercise/db.py`

| Function | Does |
|---|---|
| `make_engine(url)` | Creates an engine and all the tables, and returns the engine. |
| `add_metric(session, metric)` | Saves a new metric and returns it with its `id` filled in. |
| `set_entry(session, metric_id, day, value, note="")` | Saves a day's value. If that metric already has an entry for that day, **updates** it instead of adding a second one. Returns the entry. |
| `values_by_day(session, metric_id)` | Returns `{day: value}` for every entry of that metric. This is exactly the input `compute_stats` from assignment 02 needs. |

## Check your work

```bash
learning/check.sh 03
```

The tests use an in-memory database, so nothing is left behind.

## Hints

<details>
<summary>Hint 1: foreign keys and unique constraints</summary>

```python
metric_id: int = Field(foreign_key="metric.id")
```

The table name is the class name in lower case. For the constraint, set a class attribute:

```python
__table_args__ = (UniqueConstraint("metric_id", "day"),)
```

`UniqueConstraint` can be imported from `sqlmodel`.
</details>

<details>
<summary>Hint 2: set_entry</summary>

First look for an existing entry with `select(Entry).where(Entry.metric_id == metric_id, Entry.day == day)`. If you get `None`, create a new `Entry`. Either way, set its value and note, then add, commit and refresh.
</details>

## Stretch goals

- Add `delete_metric(session, metric_id)` that also deletes the metric's entries.
- Open a real file database with `make_engine("sqlite:///practice.db")` and look inside it with the `sqlite3 practice.db` command (`.tables`, `SELECT * FROM entry;`).

## How this maps to Metrix

`server/app/models.py` has the same two tables, plus `color`, `icon` and `created_at` on `Metric`. `server/app/db.py` creates the engine. The helpers you wrote become parts of the endpoints in assignments 05 and 06.
