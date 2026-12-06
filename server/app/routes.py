"""HTTP endpoints, mounted under ``/api`` by :mod:`app.main`.

Metrics:
    ``GET    /metrics``                    list metrics
    ``POST   /metrics``                    create a metric
    ``GET    /metrics/{id}``               get one metric
    ``PATCH  /metrics/{id}``               change some fields of a metric
    ``DELETE /metrics/{id}``               delete a metric and its entries

Entries (one per metric per day):
    ``GET    /metrics/{id}/entries``       entries in a date range
    ``PUT    /metrics/{id}/entries/{day}`` create or replace a day's entry
    ``DELETE /metrics/{id}/entries/{day}`` remove a day's entry

Stats:
    ``GET    /metrics/{id}/stats``         streaks and totals for a date range

Date ranges use the ``start`` and ``end`` query parameters (``YYYY-MM-DD``,
inclusive) and default to the last 365 days.
"""

from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlmodel import Session, col, delete, select

from .db import get_session
from .models import Entry, Metric
from .schemas import EntryRead, EntryWrite, MetricCreate, MetricStats, MetricUpdate
from .stats import compute_stats

router = APIRouter(prefix="/metrics", tags=["metrics"])

SessionDep = Annotated[Session, Depends(get_session)]
"""Shorthand for "inject a database session" in endpoint signatures."""

StartQuery = Annotated[date | None, Query(description="First day (inclusive)")]
EndQuery = Annotated[date | None, Query(description="Last day (inclusive). Defaults to today.")]


def get_metric_or_404(session: Session, metric_id: int) -> Metric:
    """Load a metric by id.

    Raises:
        HTTPException: 404 if no metric has that id.
    """
    metric = session.get(Metric, metric_id)
    if metric is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Metric not found")
    return metric


def resolve_range(start: date | None, end: date | None) -> tuple[date, date]:
    """Fill in a default date range: the 365 days ending today.

    Raises:
        HTTPException: 400 if ``start`` is after ``end``.
    """
    end = end or date.today()
    start = start or end - timedelta(days=364)
    if start > end:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "start must not be after end")
    return start, end


def find_entry(session: Session, metric_id: int, day: date) -> Entry | None:
    """Return the entry of a metric on a day, if there is one."""
    query = select(Entry).where(Entry.metric_id == metric_id, Entry.day == day)
    return session.exec(query).first()


# --- Metrics -----------------------------------------------------------------


@router.get("")
def list_metrics(session: SessionDep) -> list[Metric]:
    """List all metrics, oldest first."""
    return list(session.exec(select(Metric).order_by(col(Metric.id))))


@router.post("", status_code=status.HTTP_201_CREATED)
def create_metric(body: MetricCreate, session: SessionDep) -> Metric:
    """Create a metric."""
    metric = Metric.model_validate(body)
    session.add(metric)
    session.commit()
    session.refresh(metric)
    return metric


@router.get("/{metric_id}")
def get_metric(metric_id: int, session: SessionDep) -> Metric:
    """Get one metric."""
    return get_metric_or_404(session, metric_id)


@router.patch("/{metric_id}")
def update_metric(metric_id: int, body: MetricUpdate, session: SessionDep) -> Metric:
    """Change the fields present in the request body."""
    metric = get_metric_or_404(session, metric_id)
    metric.sqlmodel_update(body.model_dump(exclude_unset=True))
    session.add(metric)
    session.commit()
    session.refresh(metric)
    return metric


@router.delete("/{metric_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_metric(metric_id: int, session: SessionDep) -> Response:
    """Delete a metric and all of its entries."""
    metric = get_metric_or_404(session, metric_id)
    session.exec(delete(Entry).where(col(Entry.metric_id) == metric_id))
    session.delete(metric)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Entries -----------------------------------------------------------------


@router.get("/{metric_id}/entries")
def list_entries(
    metric_id: int, session: SessionDep, start: StartQuery = None, end: EndQuery = None
) -> list[EntryRead]:
    """List a metric's entries in a date range, oldest first."""
    get_metric_or_404(session, metric_id)
    start, end = resolve_range(start, end)
    query = (
        select(Entry)
        .where(Entry.metric_id == metric_id, col(Entry.day) >= start, col(Entry.day) <= end)
        .order_by(col(Entry.day))
    )
    return [EntryRead.model_validate(entry, from_attributes=True) for entry in session.exec(query)]


@router.put("/{metric_id}/entries/{day}")
def put_entry(metric_id: int, day: date, body: EntryWrite, session: SessionDep) -> EntryRead:
    """Create the entry for a day, or replace it if one exists."""
    get_metric_or_404(session, metric_id)
    entry = find_entry(session, metric_id, day) or Entry(metric_id=metric_id, day=day)
    entry.value = body.value
    entry.note = body.note
    session.add(entry)
    session.commit()
    session.refresh(entry)
    return EntryRead.model_validate(entry, from_attributes=True)


@router.delete("/{metric_id}/entries/{day}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(metric_id: int, day: date, session: SessionDep) -> Response:
    """Remove the entry for a day. Does nothing if there is none."""
    get_metric_or_404(session, metric_id)
    entry = find_entry(session, metric_id, day)
    if entry is not None:
        session.delete(entry)
        session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Stats -------------------------------------------------------------------


@router.get("/{metric_id}/stats")
def get_stats(
    metric_id: int, session: SessionDep, start: StartQuery = None, end: EndQuery = None
) -> MetricStats:
    """Streaks (over all history) and totals (over the range) for a metric."""
    metric = get_metric_or_404(session, metric_id)
    start, end = resolve_range(start, end)
    entries = session.exec(select(Entry).where(Entry.metric_id == metric_id))
    values = {entry.day: entry.value for entry in entries}
    return compute_stats(values, metric.goal, start, end, today=date.today())
