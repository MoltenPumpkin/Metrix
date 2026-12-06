"""Database tables: a Metric is something you track, an Entry is its value on one day."""

from datetime import date
from enum import StrEnum

from sqlmodel import Field, SQLModel, UniqueConstraint


class MetricKind(StrEnum):
    """How a metric's value is entered."""

    boolean = "boolean"
    number = "number"


class Metric(SQLModel, table=True):
    """Something tracked every day, such as "Meditate"."""

    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str = ""
    kind: MetricKind = MetricKind.boolean
    unit: str = ""
    goal: float | None = None


class Entry(SQLModel, table=True):
    """The value of one metric on one day. One entry per metric per day."""

    __table_args__ = (UniqueConstraint("metric_id", "day"),)

    id: int | None = Field(default=None, primary_key=True)
    metric_id: int = Field(foreign_key="metric.id")
    day: date
    value: float = 1
    note: str = ""
