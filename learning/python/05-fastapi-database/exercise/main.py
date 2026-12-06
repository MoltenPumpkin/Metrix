"""Metric endpoints backed by SQLite.

Run it from this assignment's folder with:
    ../../../server/.venv/bin/uvicorn main:app --reload --app-dir exercise
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response  # noqa: F401
from sqlmodel import Session, col, select  # noqa: F401

from db import create_tables, get_session
from models import Metric, MetricCreate, MetricUpdate  # noqa: F401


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
    # TODO: implement
    raise NotImplementedError


# TODO: GET /api/metrics


# TODO: POST /api/metrics


# TODO: GET /api/metrics/{metric_id}


# TODO: PATCH /api/metrics/{metric_id}


# TODO: DELETE /api/metrics/{metric_id}
