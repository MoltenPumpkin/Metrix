"""Helpers that read and write metrics and entries (reference solution)."""

from datetime import date

from sqlalchemy.engine import Engine
from sqlmodel import Session, SQLModel, create_engine, select

from models import Entry, Metric


def make_engine(url: str) -> Engine:
    """Create a database engine and all tables.

    Args:
        url: Database URL, e.g. ``"sqlite://"`` for an in-memory database.

    Returns:
        The engine.
    """
    engine = create_engine(url)
    SQLModel.metadata.create_all(engine)
    return engine


def add_metric(session: Session, metric: Metric) -> Metric:
    """Save a new metric.

    Returns:
        The saved metric, with its ``id`` filled in.
    """
    session.add(metric)
    session.commit()
    session.refresh(metric)
    return metric


def set_entry(session: Session, metric_id: int, day: date, value: float, note: str = "") -> Entry:
    """Save a day's value, replacing any existing entry for that day.

    Returns:
        The saved entry.
    """
    query = select(Entry).where(Entry.metric_id == metric_id, Entry.day == day)
    entry = session.exec(query).first()
    if entry is None:
        entry = Entry(metric_id=metric_id, day=day)
    entry.value = value
    entry.note = note
    session.add(entry)
    session.commit()
    session.refresh(entry)
    return entry


def values_by_day(session: Session, metric_id: int) -> dict[date, float]:
    """Return every value of a metric, keyed by day."""
    entries = session.exec(select(Entry).where(Entry.metric_id == metric_id))
    return {entry.day: entry.value for entry in entries}
