"""A first Metrix API that keeps metrics in memory (reference solution).

Run it from this assignment's folder with:
    ../../../server/.venv/bin/uvicorn main:app --reload --app-dir solution
"""

from enum import StrEnum

from fastapi import FastAPI, HTTPException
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


@app.get("/api/health")
def health() -> dict[str, bool]:
    """Report that the server is running."""
    return {"ok": True}


@app.post("/api/metrics", status_code=201)
def create_metric(body: MetricCreate) -> Metric:
    """Create a metric."""
    metric = Metric(id=next_id(), **body.model_dump())
    METRICS[metric.id] = metric
    return metric


@app.get("/api/metrics")
def list_metrics(kind: MetricKind | None = None) -> list[Metric]:
    """List metrics, oldest first, optionally only those of one kind."""
    # Dicts keep insertion order, and ids only grow, so this is oldest first.
    return [m for m in METRICS.values() if kind is None or m.kind == kind]


@app.get("/api/metrics/{metric_id}")
def get_metric(metric_id: int) -> Metric:
    """Get one metric."""
    metric = METRICS.get(metric_id)
    if metric is None:
        raise HTTPException(status_code=404, detail="Metric not found")
    return metric
