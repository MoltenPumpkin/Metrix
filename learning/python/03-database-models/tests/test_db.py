"""Tests for assignment 03. Run with: learning/check.sh 03."""

from collections.abc import Iterator
from datetime import date

import pytest
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from db import add_metric, make_engine, set_entry, values_by_day
from models import Entry, Metric, MetricKind

DAY = date(2026, 3, 10)


@pytest.fixture
def session() -> Iterator[Session]:
    """A session on a fresh in-memory database."""
    with Session(make_engine("sqlite://")) as session:
        yield session


class TestModels:
    def test_metric_kind_values(self) -> None:
        assert {kind.value for kind in MetricKind} == {"boolean", "number"}

    def test_metric_defaults(self) -> None:
        metric = Metric(name="Meditate")
        assert metric.id is None
        assert metric.description == ""
        assert metric.kind == MetricKind.boolean
        assert metric.unit == ""
        assert metric.goal is None

    def test_metric_validates_kind(self) -> None:
        with pytest.raises(ValidationError):
            Metric.model_validate({"name": "x", "kind": "colour"})

    def test_entry_defaults(self) -> None:
        entry = Entry(metric_id=1, day=DAY)
        assert entry.value == 1
        assert entry.note == ""


class TestDatabase:
    def test_add_metric_assigns_id(self, session: Session) -> None:
        first = add_metric(session, Metric(name="Meditate"))
        second = add_metric(session, Metric(name="Water", kind=MetricKind.number, goal=8))
        assert first.id is not None
        assert second.id is not None
        assert first.id != second.id
        assert len(session.exec(select(Metric)).all()) == 2

    def test_set_entry_inserts(self, session: Session) -> None:
        metric = add_metric(session, Metric(name="Water"))
        assert metric.id is not None
        entry = set_entry(session, metric.id, DAY, 6, "morning")
        assert entry.id is not None
        assert (entry.value, entry.note) == (6, "morning")

    def test_set_entry_updates_existing_day(self, session: Session) -> None:
        metric = add_metric(session, Metric(name="Water"))
        assert metric.id is not None
        set_entry(session, metric.id, DAY, 6)
        set_entry(session, metric.id, DAY, 8)
        entries = session.exec(select(Entry)).all()
        assert len(entries) == 1
        assert entries[0].value == 8

    def test_unique_constraint(self, session: Session) -> None:
        metric = add_metric(session, Metric(name="Water"))
        session.add(Entry(metric_id=metric.id or 0, day=DAY))
        session.add(Entry(metric_id=metric.id or 0, day=DAY))
        with pytest.raises(IntegrityError):
            session.commit()

    def test_values_by_day_only_returns_that_metric(self, session: Session) -> None:
        water = add_metric(session, Metric(name="Water"))
        sleep = add_metric(session, Metric(name="Sleep"))
        assert water.id is not None and sleep.id is not None
        set_entry(session, water.id, DAY, 6)
        set_entry(session, water.id, date(2026, 3, 9), 8)
        set_entry(session, sleep.id, DAY, 7.5)
        assert values_by_day(session, water.id) == {DAY: 6, date(2026, 3, 9): 8}
        assert values_by_day(session, 999) == {}
