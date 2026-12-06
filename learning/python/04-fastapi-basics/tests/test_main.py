"""Tests for assignment 04. Run with: learning/check.sh 04."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client() -> Iterator[TestClient]:
    """An API client, starting with no metrics."""
    main.reset()
    yield TestClient(main.app)


def test_health(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_create_metric(client: TestClient) -> None:
    response = client.post("/api/metrics", json={"name": "Water", "kind": "number", "goal": 8})
    assert response.status_code == 201
    assert response.json() == {"id": 1, "name": "Water", "kind": "number", "unit": "", "goal": 8}


def test_create_uses_defaults(client: TestClient) -> None:
    body = client.post("/api/metrics", json={"name": "Meditate"}).json()
    assert body["kind"] == "boolean"
    assert body["goal"] is None


def test_create_rejects_invalid_body(client: TestClient) -> None:
    assert client.post("/api/metrics", json={}).status_code == 422
    assert client.post("/api/metrics", json={"name": "x", "kind": "colour"}).status_code == 422


def test_list_metrics_oldest_first(client: TestClient) -> None:
    for name in ["A", "B", "C"]:
        client.post("/api/metrics", json={"name": name})
    response = client.get("/api/metrics")
    assert response.status_code == 200
    assert [m["name"] for m in response.json()] == ["A", "B", "C"]
    assert [m["id"] for m in response.json()] == [1, 2, 3]


def test_list_metrics_empty(client: TestClient) -> None:
    assert client.get("/api/metrics").json() == []


def test_list_filters_by_kind(client: TestClient) -> None:
    client.post("/api/metrics", json={"name": "Meditate"})
    client.post("/api/metrics", json={"name": "Water", "kind": "number"})
    numbers = client.get("/api/metrics", params={"kind": "number"}).json()
    assert [m["name"] for m in numbers] == ["Water"]
    assert client.get("/api/metrics", params={"kind": "colour"}).status_code == 422


def test_get_metric(client: TestClient) -> None:
    client.post("/api/metrics", json={"name": "Meditate"})
    response = client.get("/api/metrics/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Meditate"


def test_get_missing_metric(client: TestClient) -> None:
    response = client.get("/api/metrics/42")
    assert response.status_code == 404
    assert response.json() == {"detail": "Metric not found"}
