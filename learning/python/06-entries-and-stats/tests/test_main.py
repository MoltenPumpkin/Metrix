"""Tests for assignment 06. Run with: learning/check.sh 06."""

from datetime import date, timedelta

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from main import resolve_range

TODAY = date.today()
YESTERDAY = TODAY - timedelta(days=1)


@pytest.fixture
def metric_url(client: TestClient) -> str:
    """Create a yes/no metric and return its URL."""
    response = client.post("/api/metrics", json={"name": "Meditate"})
    return f"/api/metrics/{response.json()['id']}"


class TestResolveRange:
    def test_defaults_to_last_365_days(self) -> None:
        start, end = resolve_range(None, None)
        assert end == TODAY
        assert (end - start).days + 1 == 365

    def test_start_defaults_relative_to_end(self) -> None:
        end = date(2026, 12, 31)
        assert resolve_range(None, end) == (date(2026, 1, 1), end)

    def test_keeps_given_values(self) -> None:
        assert resolve_range(date(2026, 1, 1), date(2026, 1, 2)) == (
            date(2026, 1, 1),
            date(2026, 1, 2),
        )

    def test_rejects_backwards_range(self) -> None:
        with pytest.raises(HTTPException) as error:
            resolve_range(date(2026, 2, 1), date(2026, 1, 1))
        assert error.value.status_code == 400


class TestEntries:
    def test_put_creates_then_replaces(self, client: TestClient, metric_url: str) -> None:
        url = f"{metric_url}/entries/{TODAY}"
        first = client.put(url, json={"value": 1, "note": "first"})
        assert first.status_code == 200
        assert first.json() == {"day": TODAY.isoformat(), "value": 1, "note": "first"}
        client.put(url, json={"value": 1, "note": "edited"})
        assert client.get(f"{metric_url}/entries").json() == [
            {"day": TODAY.isoformat(), "value": 1, "note": "edited"}
        ]

    def test_put_uses_defaults(self, client: TestClient, metric_url: str) -> None:
        body = client.put(f"{metric_url}/entries/{TODAY}", json={}).json()
        assert (body["value"], body["note"]) == (1, "")

    def test_list_is_oldest_first(self, client: TestClient, metric_url: str) -> None:
        client.put(f"{metric_url}/entries/{TODAY}", json={})
        client.put(f"{metric_url}/entries/{YESTERDAY}", json={})
        days = [e["day"] for e in client.get(f"{metric_url}/entries").json()]
        assert days == [YESTERDAY.isoformat(), TODAY.isoformat()]

    def test_list_respects_range(self, client: TestClient, metric_url: str) -> None:
        for day in ["2026-01-01", "2026-01-15", "2026-02-01"]:
            client.put(f"{metric_url}/entries/{day}", json={})
        params = {"start": "2026-01-01", "end": "2026-01-31"}
        days = [e["day"] for e in client.get(f"{metric_url}/entries", params=params).json()]
        assert days == ["2026-01-01", "2026-01-15"]

    def test_list_excludes_other_metrics(self, client: TestClient, metric_url: str) -> None:
        other = client.post("/api/metrics", json={"name": "Other"}).json()["id"]
        client.put(f"/api/metrics/{other}/entries/{TODAY}", json={})
        assert client.get(f"{metric_url}/entries").json() == []

    def test_invalid_day_is_422(self, client: TestClient, metric_url: str) -> None:
        assert client.put(f"{metric_url}/entries/not-a-date", json={}).status_code == 422

    def test_delete_entry(self, client: TestClient, metric_url: str) -> None:
        client.put(f"{metric_url}/entries/{TODAY}", json={})
        assert client.delete(f"{metric_url}/entries/{TODAY}").status_code == 204
        assert client.get(f"{metric_url}/entries").json() == []
        # Deleting again is fine.
        assert client.delete(f"{metric_url}/entries/{TODAY}").status_code == 204

    def test_missing_metric_is_404(self, client: TestClient) -> None:
        assert client.get("/api/metrics/42/entries").status_code == 404
        assert client.put(f"/api/metrics/42/entries/{TODAY}", json={}).status_code == 404
        assert client.delete(f"/api/metrics/42/entries/{TODAY}").status_code == 404
        assert client.get("/api/metrics/42/stats").status_code == 404


class TestStats:
    def test_stats(self, client: TestClient, metric_url: str) -> None:
        client.put(f"{metric_url}/entries/{TODAY}", json={})
        client.put(f"{metric_url}/entries/{YESTERDAY}", json={})
        stats = client.get(f"{metric_url}/stats").json()
        assert stats["current_streak"] == 2
        assert stats["longest_streak"] == 2
        assert stats["days_done"] == 2
        assert stats["days_in_range"] == 365
        assert stats["end"] == TODAY.isoformat()

    def test_stats_use_goal(self, client: TestClient) -> None:
        url = "/api/metrics/" + str(
            client.post("/api/metrics", json={"name": "Water", "kind": "number", "goal": 8}).json()[
                "id"
            ]
        )
        client.put(f"{url}/entries/{TODAY}", json={"value": 6})
        client.put(f"{url}/entries/{YESTERDAY}", json={"value": 9})
        stats = client.get(f"{url}/stats").json()
        assert stats["days_done"] == 1
        assert stats["total"] == 15

    def test_stats_bad_range_is_400(self, client: TestClient, metric_url: str) -> None:
        params = {"start": "2026-02-01", "end": "2026-01-01"}
        assert client.get(f"{metric_url}/stats", params=params).status_code == 400


def test_deleting_metric_deletes_its_entries(client: TestClient, metric_url: str) -> None:
    client.put(f"{metric_url}/entries/{TODAY}", json={})
    client.delete(metric_url)
    # A new metric may reuse the id; it must start without entries.
    new_id = client.post("/api/metrics", json={"name": "New"}).json()["id"]
    assert client.get(f"/api/metrics/{new_id}/entries").json() == []
