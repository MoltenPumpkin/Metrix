"""Database tables: a Metric is something you track, an Entry is its value on one day."""

from datetime import date  # noqa: F401  (you'll need this for Entry.day)
from enum import StrEnum  # noqa: F401

from sqlmodel import Field, SQLModel, UniqueConstraint  # noqa: F401


# TODO: MetricKind, a StrEnum with the values "boolean" and "number".


class Metric(SQLModel, table=True):
    """Something tracked every day, such as "Meditate"."""

    id: int | None = Field(default=None, primary_key=True)
    # TODO: the remaining fields (see the README)


class Entry(SQLModel, table=True):
    """The value of one metric on one day. One entry per metric per day."""

    # TODO: the unique constraint and the fields (see the README)
    id: int | None = Field(default=None, primary_key=True)
