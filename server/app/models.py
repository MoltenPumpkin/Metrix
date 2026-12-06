"""Database tables.

A *Metric* is anything tracked per day. Its daily values live in *Entry* rows
(one per metric per day). A metric is either:

* ``manual``   - the user logs values themselves (habits, mood, water...).
* ``activity`` - values are derived from synced *Activity* rows (Strava,
  Garmin, ...) using the filter in ``activity_filter``.
"""

from datetime import date, datetime, timezone
from enum import Enum
from typing import Any

from sqlalchemy import JSON, Column, UniqueConstraint
from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class MetricKind(str, Enum):
    boolean = "boolean"  # did it / didn't (value 1 or 0)
    count = "count"  # e.g. glasses of water, pages read
    number = "number"  # any measurement, e.g. weight, km run
    duration = "duration"  # minutes


class MetricSource(str, Enum):
    manual = "manual"
    activity = "activity"


class Aggregation(str, Enum):
    """How multiple activities on the same day combine into one value."""

    count = "count"  # number of activities
    sum_distance_km = "sum_distance_km"
    sum_duration_min = "sum_duration_min"
    sum_elevation_m = "sum_elevation_m"


class MetricBase(SQLModel):
    name: str
    description: str = ""
    kind: MetricKind = MetricKind.boolean
    unit: str = ""
    # Daily target. A day counts as "done" when value >= goal (or > 0 if no goal).
    goal: float | None = None
    color: str = "#338ced"
    icon: str = "mdi-check-circle"
    source: MetricSource = MetricSource.manual
    # For activity metrics, e.g. {"provider": "strava", "types": ["Run", "TrailRun"],
    # "aggregation": "sum_distance_km"}
    activity_filter: dict[str, Any] | None = Field(default=None, sa_column=Column(JSON))
    archived: bool = False


class Metric(MetricBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=utcnow)


class Entry(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("metric_id", "day"),)

    id: int | None = Field(default=None, primary_key=True)
    metric_id: int = Field(foreign_key="metric.id", index=True)
    day: date = Field(index=True)
    value: float = 1
    note: str = ""
    updated_at: datetime = Field(default_factory=utcnow)


class Activity(SQLModel, table=True):
    """A workout imported from an external provider."""

    __table_args__ = (UniqueConstraint("provider", "external_id"),)

    id: int | None = Field(default=None, primary_key=True)
    provider: str = Field(index=True)
    external_id: str
    day: date = Field(index=True)  # local date the activity started
    type: str  # provider sport type, e.g. "Run"
    name: str = ""
    distance_m: float = 0
    moving_time_s: float = 0
    elevation_m: float = 0


class Integration(SQLModel, table=True):
    """OAuth credentials for a connected provider."""

    provider: str = Field(primary_key=True)
    access_token: str
    refresh_token: str
    expires_at: int  # unix seconds
    athlete_name: str = ""
    last_synced_at: datetime | None = None
