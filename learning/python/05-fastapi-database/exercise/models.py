"""Tables and request bodies for metrics. This file is complete."""

from enum import StrEnum

from sqlmodel import Field, SQLModel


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
