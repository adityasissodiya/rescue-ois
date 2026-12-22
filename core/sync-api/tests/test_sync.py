import os
from collections.abc import Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


@pytest.fixture
def core() -> Iterator[TestClient]:
    """The API with its database. Skips unless a migrated core Postgres is expected.

    Entering the client keeps one event loop for the whole test. The database pool
    belongs to the loop it was made in, so without this the second request fails.
    """
    if os.environ.get("RESCUE_OIS_INTEGRATION_TESTS") != "1":
        pytest.skip("set RESCUE_OIS_INTEGRATION_TESTS=1 to run DB-backed sync-api tests")
    with TestClient(app) as entered:
        yield entered


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "sync-api"}


def test_empty_journal_batch_ack() -> None:
    response = client.post("/sync/journal-batch", json={"events": []})
    assert response.status_code == 200
    assert response.json() == {"accepted": 0, "duplicates": 0, "last_acked_seq": 0}


# --- request validation (no database required) -----------------------------


def test_journal_batch_accepts_optional_command_epoch() -> None:
    """command_epoch is backward-compatible: present or absent, the contract holds.

    An empty batch short-circuits before any DB access, so this exercises
    parsing of the new field without a database.
    """
    response = client.post("/sync/journal-batch", json={"events": [], "command_epoch": 7})
    assert response.status_code == 200
    assert response.json() == {"accepted": 0, "duplicates": 0, "last_acked_seq": 0}


def test_promote_rejects_incomplete_request() -> None:
    response = client.post(
        "/sync/command-epoch/promote", json={"incident_id": str(uuid4())}
    )
    assert response.status_code == 422


def test_promote_rejects_malformed_incident_id() -> None:
    response = client.post(
        "/sync/command-epoch/promote",
        json={"incident_id": "not-a-uuid", "started_by": "op", "node_id": "edge-cmd"},
    )
    assert response.status_code == 422


def test_journal_events_rejects_negative_after_seq() -> None:
    response = client.get(
        "/sync/journal-events", params={"incident_id": str(uuid4()), "after_seq": -1}
    )
    assert response.status_code == 422


def test_journal_events_rejects_oversized_limit() -> None:
    """The page limit is capped so one request cannot pull an unbounded journal."""
    response = client.get(
        "/sync/journal-events", params={"incident_id": str(uuid4()), "limit": 100000}
    )
    assert response.status_code == 422


# --- behaviour (requires a migrated core Postgres) -------------------------


@pytest.mark.integration
def test_promote_is_monotonic_and_serialized(core: TestClient) -> None:
    """Consecutive promotions strictly increase, and the epoch is readable back.

    Concurrent requests are not covered here: this asserts the monotonic
    contract the promotion protocol depends on.
    """
    incident_id = str(uuid4())
    core.post(
        "/sync/journal-batch",
        json={
            "events": [
                {
                    "incident_id": incident_id,
                    "event_seq": 1,
                    "event_type": "seed",
                    "payload": {},
                    "device_id": "pytest",
                    "user_id": "pytest",
                    "client_event_id": str(uuid4()),
                    "created_at": "2026-01-01T00:00:00+00:00",
                }
            ]
        },
    )

    first = core.post(
        "/sync/command-epoch/promote",
        json={"incident_id": incident_id, "started_by": "pytest", "node_id": "edge-cmd"},
    )
    assert first.status_code == 200, first.text
    second = core.post(
        "/sync/command-epoch/promote",
        json={"incident_id": incident_id, "started_by": "pytest", "node_id": "edge-resp-1"},
    )
    assert second.status_code == 200, second.text
    assert second.json()["epoch_id"] > first.json()["epoch_id"]

    current = core.get("/sync/command-epoch", params={"incident_id": incident_id})
    assert current.status_code == 200
    assert current.json()["epoch_id"] == second.json()["epoch_id"]


@pytest.mark.integration
def test_promote_unknown_incident_is_404(core: TestClient) -> None:
    response = core.post(
        "/sync/command-epoch/promote",
        json={"incident_id": str(uuid4()), "started_by": "pytest", "node_id": "ghost"},
    )
    assert response.status_code == 404
    assert response.json()["detail"]["reason"] == "unknown_incident"


@pytest.mark.integration
def test_stale_epoch_batch_is_rejected_before_any_write(core: TestClient) -> None:
    """A demoted command's buffered batch must be refused, not silently taken."""
    incident_id = str(uuid4())

    def batch(epoch: int | None) -> dict:
        body: dict = {
            "events": [
                {
                    "incident_id": incident_id,
                    "event_seq": 1,
                    "event_type": "observation",
                    "payload": {},
                    "device_id": "pytest",
                    "user_id": "pytest",
                    "client_event_id": str(uuid4()),
                    "created_at": "2026-01-01T00:00:00+00:00",
                }
            ]
        }
        if epoch is not None:
            body["command_epoch"] = epoch
        return body

    assert core.post("/sync/journal-batch", json=batch(None)).status_code == 200
    core.post(
        "/sync/command-epoch/promote",
        json={"incident_id": incident_id, "started_by": "pytest", "node_id": "edge-cmd"},
    )
    core.post(
        "/sync/command-epoch/promote",
        json={"incident_id": incident_id, "started_by": "pytest", "node_id": "edge-resp-1"},
    )

    stale = core.post("/sync/journal-batch", json=batch(1))
    assert stale.status_code == 409
    assert stale.json()["detail"]["reason"] == "stale_epoch"

    future = core.post("/sync/journal-batch", json=batch(999))
    assert future.status_code == 409
    assert future.json()["detail"]["reason"] == "future_epoch"


@pytest.mark.integration
def test_journal_events_pages_in_sequence_order(core: TestClient) -> None:
    incident_id = str(uuid4())
    events = [
        {
            "incident_id": incident_id,
            "event_seq": seq,
            "event_type": "observation",
            "payload": {"i": seq},
            "device_id": "pytest",
            "user_id": "pytest",
            "client_event_id": str(uuid4()),
            "created_at": "2026-01-01T00:00:00+00:00",
        }
        for seq in range(1, 6)
    ]
    assert core.post("/sync/journal-batch", json={"events": events}).status_code == 200
    # The command edge sends a batch again when the answer got lost.
    again = core.post("/sync/journal-batch", json={"events": events}).json()
    assert (again["accepted"], again["duplicates"]) == (0, 5)

    first = core.get(
        "/sync/journal-events", params={"incident_id": incident_id, "after_seq": 0, "limit": 2}
    )
    assert first.status_code == 200, first.text
    body = first.json()
    assert [e["event_seq"] for e in body["events"]] == [1, 2]
    assert body["has_more"] is True
    assert body["next_after_seq"] == 2

    rest = core.get(
        "/sync/journal-events",
        params={"incident_id": incident_id, "after_seq": body["next_after_seq"], "limit": 500},
    )
    assert [e["event_seq"] for e in rest.json()["events"]] == [3, 4, 5]
    assert rest.json()["has_more"] is False
