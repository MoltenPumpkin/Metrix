"""Request and response bodies that are not database tables."""

from datetime import date

from sqlmodel import SQLModel

from .models import MetricBase, MetricKind


class MetricCreate(MetricBase):
    """Body of ``POST /api/metrics``. Same fields as the table, minus ``id``."""


class MetricUpdate(SQLModel):
    """Body of ``PATCH /api/metrics/{id}``.

    Every field is optional; only the fields present in the request change.
    """

    name: str | None = None
    description: str | None = None
    kind: MetricKind | None = None
    unit: str | None = None
    goal: float | None = None
    color: str | None = None
    icon: str | None = None


class EntryWrite(SQLModel):
    """Body of ``PUT /api/metrics/{id}/entries/{day}``."""

    value: float = 1
    note: str = ""


class EntryRead(SQLModel):
    """An entry as returned by the API."""

    day: date
    value: float
    note: str


class MetricStats(SQLModel):
    """Summary of a metric over a date range (``start`` to ``end`` inclusive).

    Streaks are calculated over the metric's whole history; every other
    field covers only the range.
    """

    current_streak: int
    """Consecutive done days ending today, or yesterday if today isn't done yet."""
    longest_streak: int
    """Most consecutive done days ever."""
    days_done: int
    """Done days in the range."""
    days_in_range: int
    completion_rate: float
    """``days_done / days_in_range``, between 0 and 1."""
    total: float
    """Sum of all values in the range."""
    average: float
    """Average value over days that have an entry, in the range."""
    start: date
    end: date
