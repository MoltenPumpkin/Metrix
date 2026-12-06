"""The complete Metrix API.

Run it from this assignment's folder with:
    ../../../server/.venv/bin/uvicorn main:app --reload --app-dir exercise
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import date, timedelta  # noqa: F401
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response
from sqlmodel import Session, col, delete, select  # noqa: F401

from db import create_tables, get_session
from models import Entry, EntryRead, EntryWrite, Metric, MetricCreate, MetricUpdate  # noqa: F401
from stats import MetricStats, compute_stats  # noqa: F401


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Create the tables when the server starts."""
    create_tables()
    yield


app = FastAPI(title="Metrix", lifespan=lifespan)

SessionDep = Annotated[Session, Depends(get_session)]
"""Use as a parameter type to receive a database session."""


def get_metric_or_404(session: Session, metric_id: int) -> Metric:
    """Load a metric by id.

    Raises:
        HTTPException: 404 if no metric has that id.
    """
    metric = session.get(Metric, metric_id)
    if metric is None:
        raise HTTPException(status_code=404, detail="Metric not found")
    return metric


def resolve_range(start: date | None, end: date | None) -> tuple[date, date]:
    """Fill in a default date range: the 365 days ending today.

    Raises:
        HTTPException: 400 if ``start`` is after ``end``.
    """
    # TODO: implement
    raise NotImplementedError


def find_entry(session: Session, metric_id: int, day: date) -> Entry | None:
    """Return the entry of a metric on a day, if there is one."""
    # TODO: implement
    raise NotImplementedError


# --- Metrics (from assignment 05) ----------------------------------------------


@app.get("/api/metrics")
def list_metrics(session: SessionDep) -> list[Metric]:
    """List all metrics, oldest first."""
    return list(session.exec(select(Metric).order_by(col(Metric.id))))


@app.post("/api/metrics", status_code=201)
def create_metric(body: MetricCreate, session: SessionDep) -> Metric:
    """Create a metric."""
    metric = Metric.model_validate(body)
    session.add(metric)
    session.commit()
    session.refresh(metric)
    return metric


@app.get("/api/metrics/{metric_id}")
def get_metric(metric_id: int, session: SessionDep) -> Metric:
    """Get one metric."""
    return get_metric_or_404(session, metric_id)


@app.patch("/api/metrics/{metric_id}")
def update_metric(metric_id: int, body: MetricUpdate, session: SessionDep) -> Metric:
    """Change only the fields present in the request body."""
    metric = get_metric_or_404(session, metric_id)
    metric.sqlmodel_update(body.model_dump(exclude_unset=True))
    session.add(metric)
    session.commit()
    session.refresh(metric)
    return metric


@app.delete("/api/metrics/{metric_id}", status_code=204)
def delete_metric(metric_id: int, session: SessionDep) -> Response:
    """Delete a metric and all of its entries."""
    metric = get_metric_or_404(session, metric_id)
    # TODO: delete the metric's entries too
    session.delete(metric)
    session.commit()
    return Response(status_code=204)


# --- Entries -------------------------------------------------------------------

# TODO: GET /api/metrics/{metric_id}/entries   (optional start and end query parameters)


# TODO: PUT /api/metrics/{metric_id}/entries/{day}


# TODO: DELETE /api/metrics/{metric_id}/entries/{day}


# --- Stats ---------------------------------------------------------------------

# TODO: GET /api/metrics/{metric_id}/stats
