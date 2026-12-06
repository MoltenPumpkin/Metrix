"""Tests for assignment 05. Run with: learning/check.sh 05."""

from collections.abc import Iterator

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from db import engine, get_session
from main import get_metric_or_404


def create(client: TestClient, **fields: object) -> dict[str, object]:
    """Create a metric and return its JSON."""
    response = client.post("/api/metrics", json={"name": "Meditate", **fields})
    assert response.status_code == 201
    body: dict[str, object] = response.json()
    return body


def test_get_session_yields_and_closes() -> None:
    sessions: Iterator[Session] = get_session()
    session = next(sessions)
    assert isinstance(session, Session)
    assert session.bind is engine
    with pytest.raises(StopIteration):
        next(sessions)  # finishing the generator closes the session


def test_get_metric_or_404_raises() -> None:
    memory = create_engine("sqlite://")
    SQLModel.metadata.create_all(memory)
    with Session(memory) as session, pytest.raises(HTTPException) as error:
        get_metric_or_404(session, -1)
    assert error.value.status_code == 404


def test_create_and_get(client: TestClient) -> None:
    created = create(client, kind="number", unit="glasses", goal=8)
    assert created == {
        "id": 1,
        "name": "Meditate",
        "description": "",
        "kind": "number",
        "unit": "glasses",
        "goal": 8,
    }
    assert client.get("/api/metrics/1").json() == created


def test_create_ignores_client_id(client: TestClient) -> None:
    assert create(client, id=99)["id"] == 1


def test_list_in_id_order(client: TestClient) -> None:
    for name in ["A", "B", "C"]:
        create(client, name=name)
    assert [m["name"] for m in client.get("/api/metrics").json()] == ["A", "B", "C"]


def test_patch_changes_only_sent_fields(client: TestClient) -> None:
    create(client, kind="number", goal=8)
    response = client.patch("/api/metrics/1", json={"name": "Water"})
    assert response.status_code == 200
    assert response.json()["name"] == "Water"
    assert response.json()["goal"] == 8
    assert client.get("/api/metrics/1").json()["name"] == "Water"


def test_patch_can_clear_goal(client: TestClient) -> None:
    create(client, kind="number", goal=8)
    assert client.patch("/api/metrics/1", json={"goal": None}).json()["goal"] is None


def test_delete(client: TestClient) -> None:
    create(client)
    response = client.delete("/api/metrics/1")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/api/metrics").json() == []


@pytest.mark.parametrize(
    ("method", "body"), [("GET", None), ("PATCH", {"name": "x"}), ("DELETE", None)]
)
def test_missing_metric_is_404(client: TestClient, method: str, body: object) -> None:
    response = client.request(method, "/api/metrics/42", json=body)
    assert response.status_code == 404
    assert response.json() == {"detail": "Metric not found"}
