"""Database tables.

Metrix stores two things:

* :class:`Metric`: something you track every day, such as "Meditate" or
  "Glasses of water".
* :class:`Entry`: the value of one metric on one day. There is at most one
  entry per metric per day.
"""

from datetime import UTC, date, datetime
from enum import StrEnum

from sqlmodel import Field, SQLModel, UniqueConstraint


def utcnow() -> datetime:
    """Return the current time as a timezone-aware UTC datetime."""
    return datetime.now(UTC)


class MetricKind(StrEnum):
    """How a metric's daily value is entered and displayed."""

    boolean = "boolean"
    """A yes/no habit. A done day is stored as value ``1``."""

    number = "number"
    """Any quantity, such as pages read or kilometres run. See ``Metric.unit``."""


class MetricBase(SQLModel):
    """Fields shared by the metric table and the request body that creates one."""

    name: str = Field(min_length=1, max_length=100)
    description: str = ""
    kind: MetricKind = MetricKind.boolean
    unit: str = ""
    """Label shown after values, e.g. ``"km"``. Only used by number metrics."""
    goal: float | None = None
    """Daily target. A day is *done* when its value is at least the goal.
    With no goal, any value above zero counts as done."""
    color: str = "#338ced"
    """Hex colour used for the metric's charts."""
    icon: str = "mdi-check-circle"
    """Material Design Icons name, e.g. ``"mdi-run"``."""


class Metric(MetricBase, table=True):
    """A tracked metric (database table)."""

    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=utcnow)


class Entry(SQLModel, table=True):
    """The value of one metric on one day (database table)."""

    __table_args__ = (UniqueConstraint("metric_id", "day"),)

    id: int | None = Field(default=None, primary_key=True)
    metric_id: int = Field(foreign_key="metric.id", index=True)
    day: date = Field(index=True)
    value: float = 1
    note: str = ""
