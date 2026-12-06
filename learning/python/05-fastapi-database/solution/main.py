"""Metric endpoints backed by SQLite (reference solution).

Run it from this assignment's folder with:
    ../../../server/.venv/bin/uvicorn main:app --reload --app-dir solution
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response
from sqlmodel import Session, col, select

from db import create_tables, get_session
from models import Metric, MetricCreate, MetricUpdate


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
    """Delete a metric."""
    metric = get_metric_or_404(session, metric_id)
    session.delete(metric)
    session.commit()
    return Response(status_code=204)
