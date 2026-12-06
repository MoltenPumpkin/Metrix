"""A first Metrix API that keeps metrics in memory.

Run it from this assignment's folder with:
    ../../../server/.venv/bin/uvicorn main:app --reload --app-dir exercise
"""

from enum import StrEnum

from fastapi import FastAPI, HTTPException  # noqa: F401  (you'll need HTTPException)
from pydantic import BaseModel


class MetricKind(StrEnum):
    """How a metric's value is entered."""

    boolean = "boolean"
    number = "number"


class MetricCreate(BaseModel):
    """What a client sends to create a metric."""

    name: str
    kind: MetricKind = MetricKind.boolean
    unit: str = ""
    goal: float | None = None


class Metric(MetricCreate):
    """A stored metric: the client's fields plus an id."""

    id: int


METRICS: dict[int, Metric] = {}
"""Every metric, keyed by id. Lost when the server restarts."""

_last_id = 0


def next_id() -> int:
    """Return a new, unused metric id."""
    global _last_id
    _last_id += 1
    return _last_id


def reset() -> None:
    """Forget every metric. The tests call this before each test."""
    global _last_id
    METRICS.clear()
    _last_id = 0


app = FastAPI(title="Metrix (in memory)")


# TODO: GET /api/health


# TODO: POST /api/metrics


# TODO: GET /api/metrics  (with an optional ?kind= filter)


# TODO: GET /api/metrics/{metric_id}
