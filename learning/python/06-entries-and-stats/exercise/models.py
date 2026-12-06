"""Tables and request/response bodies. This file is complete."""

from datetime import date
from enum import StrEnum

from sqlmodel import Field, SQLModel, UniqueConstraint


class MetricKind(StrEnum):
    """How a metric's value is entered."""

    boolean = "boolean"
    number = "number"


class MetricBase(SQLModel):
    """Fields shared by the table and the create body."""

    name: str
    description: str = ""
    kind: MetricKind = MetricKind.boolean
    unit: str = ""
    goal: float | None = None


class Metric(MetricBase, table=True):
    """The metric table. Also used for responses."""

    id: int | None = Field(default=None, primary_key=True)


class MetricCreate(MetricBase):
    """Body of ``POST /api/metrics``."""


class MetricUpdate(SQLModel):
    """Body of ``PATCH /api/metrics/{id}``. Every field is optional."""

    name: str | None = None
    description: str | None = None
    kind: MetricKind | None = None
    unit: str | None = None
    goal: float | None = None


class Entry(SQLModel, table=True):
    """The value of one metric on one day. One entry per metric per day."""

    __table_args__ = (UniqueConstraint("metric_id", "day"),)

    id: int | None = Field(default=None, primary_key=True)
    metric_id: int = Field(foreign_key="metric.id", index=True)
    day: date = Field(index=True)
    value: float = 1
    note: str = ""


class EntryWrite(SQLModel):
    """Body of ``PUT /api/metrics/{id}/entries/{day}``."""

    value: float = 1
    note: str = ""


class EntryRead(SQLModel):
    """An entry as returned by the API (no internal ids)."""

    day: date
    value: float
    note: str
