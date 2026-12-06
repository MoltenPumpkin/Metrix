from datetime import date

from sqlmodel import SQLModel

from .models import MetricBase


class MetricCreate(MetricBase):
    pass


class MetricUpdate(SQLModel):
    name: str | None = None
    description: str | None = None
    kind: str | None = None
    unit: str | None = None
    goal: float | None = None
    color: str | None = None
    icon: str | None = None
    activity_filter: dict | None = None
    archived: bool | None = None


class EntryUpsert(SQLModel):
    value: float = 1
    note: str = ""


class EntryRead(SQLModel):
    day: date
    value: float
    note: str = ""


class MetricStats(SQLModel):
    current_streak: int
    longest_streak: int
    days_done: int
    days_in_range: int
    completion_rate: float
    total: float
    average: float  # average value over days with an entry
    start: date
    end: date
