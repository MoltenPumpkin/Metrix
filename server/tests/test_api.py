"""End-to-end tests of the HTTP API against an in-memory database."""

from datetime import date, timedelta

from fastapi.testclient import TestClient


def create_metric(client: TestClient, **fields: object) -> dict[str, object]:
    """Create a metric through the API and return its JSON."""
    response = client.post("/api/metrics", json={"name": "Meditate", **fields})
    assert response.status_code == 201
    result: dict[str, object] = response.json()
    return result


def test_metric_crud(client: TestClient) -> None:
    """Metrics can be created, listed, updated and deleted."""
    metric = create_metric(client, kind="number", unit="glasses", goal=8)
    url = f"/api/metrics/{metric['id']}"

    assert [m["name"] for m in client.get("/api/metrics").json()] == ["Meditate"]
    assert client.patch(url, json={"name": "Water"}).json()["name"] == "Water"
    assert client.get(url).json()["goal"] == 8  # untouched fields are kept

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_rejects_empty_name(client: TestClient) -> None:
    """A metric needs a name."""
    assert client.post("/api/metrics", json={"name": ""}).status_code == 422


def test_entries_and_stats(client: TestClient) -> None:
    """Entries can be logged, replaced and cleared, and feed the stats."""
    metric = create_metric(client)
    url = f"/api/metrics/{metric['id']}"
    today = date.today()
    yesterday = today - timedelta(days=1)

    client.put(f"{url}/entries/{yesterday}", json={"value": 1})
    client.put(f"{url}/entries/{today}", json={"value": 1, "note": "first"})
    client.put(f"{url}/entries/{today}", json={"value": 1, "note": "edited"})

    entries = client.get(f"{url}/entries").json()
    assert entries == [
        {"day": yesterday.isoformat(), "value": 1, "note": ""},
        {"day": today.isoformat(), "value": 1, "note": "edited"},
    ]
    assert client.get(f"{url}/stats").json()["current_streak"] == 2

    client.delete(f"{url}/entries/{today}")
    assert len(client.get(f"{url}/entries").json()) == 1


def test_invalid_range(client: TestClient) -> None:
    """A range that ends before it starts is rejected."""
    metric = create_metric(client)
    response = client.get(f"/api/metrics/{metric['id']}/stats?start=2026-02-01&end=2026-01-01")
    assert response.status_code == 400
