from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import get_session
from app.main import app
from app.stats import compute_stats


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    from app import models  # noqa: F401

    SQLModel.metadata.create_all(engine)

    def override():
        with Session(engine) as s:
            yield s

    app.dependency_overrides[get_session] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_streaks():
    today = date(2026, 3, 10)
    days = [today - timedelta(days=i) for i in (1, 2, 3, 5, 6, 7, 8)]
    s = compute_stats({d: 1 for d in days}, None, today - timedelta(days=9), today, today)
    assert s.current_streak == 3  # today not logged yet, streak alive from yesterday
    assert s.longest_streak == 4
    assert s.days_done == 7


def test_goal_threshold():
    today = date(2026, 3, 10)
    s = compute_stats({today: 5, today - timedelta(days=1): 10}, 8, today, today, today)
    assert s.current_streak == 1  # today below goal, streak alive from yesterday
    assert s.longest_streak == 1


def test_manual_metric_flow(client):
    m = client.post("/api/metrics", json={"name": "Meditate"}).json()
    today = date.today().isoformat()
    assert client.put(f"/api/metrics/{m['id']}/entries/{today}", json={"value": 1}).status_code == 200
    assert client.get(f"/api/metrics/{m['id']}/entries").json()[0]["day"] == today
    assert client.get(f"/api/metrics/{m['id']}/stats").json()["current_streak"] == 1
    client.delete(f"/api/metrics/{m['id']}/entries/{today}")
    assert client.get(f"/api/metrics/{m['id']}/entries").json() == []


def test_activity_metric(client):
    today = date.today()
    client.post(
        "/api/activities/import/garmin",
        json=[
            {"external_id": "1", "day": today.isoformat(), "type": "Run", "distance_m": 5000},
            {"external_id": "2", "day": today.isoformat(), "type": "Run", "distance_m": 3000},
            {"external_id": "3", "day": today.isoformat(), "type": "Ride", "distance_m": 20000},
        ],
    )
    m = client.post(
        "/api/metrics",
        json={
            "name": "Km run",
            "kind": "number",
            "source": "activity",
            "activity_filter": {"types": ["Run"], "aggregation": "sum_distance_km"},
        },
    ).json()
    entries = client.get(f"/api/metrics/{m['id']}/entries").json()
    assert entries == [{"day": today.isoformat(), "value": 8.0, "note": ""}]
    # synced metrics are read-only
    assert client.put(f"/api/metrics/{m['id']}/entries/{today}", json={}).status_code == 400
    assert client.get("/api/activities/types").json() == ["Ride", "Run"]
