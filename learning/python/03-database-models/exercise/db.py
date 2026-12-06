"""Helpers that read and write metrics and entries."""

from datetime import date

from sqlalchemy.engine import Engine
from sqlmodel import Session, SQLModel, create_engine, select  # noqa: F401

from models import Entry, Metric


def make_engine(url: str) -> Engine:
    """Create a database engine and all tables.

    Args:
        url: Database URL, e.g. ``"sqlite://"`` for an in-memory database.

    Returns:
        The engine.
    """
    # TODO: implement
    raise NotImplementedError


def add_metric(session: Session, metric: Metric) -> Metric:
    """Save a new metric.

    Returns:
        The saved metric, with its ``id`` filled in.
    """
    # TODO: implement
    raise NotImplementedError


def set_entry(session: Session, metric_id: int, day: date, value: float, note: str = "") -> Entry:
    """Save a day's value, replacing any existing entry for that day.

    Returns:
        The saved entry.
    """
    # TODO: implement
    raise NotImplementedError


def values_by_day(session: Session, metric_id: int) -> dict[date, float]:
    """Return every value of a metric, keyed by day."""
    # TODO: implement
    raise NotImplementedError
