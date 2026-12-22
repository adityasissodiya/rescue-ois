"""Tests for the hospital-facing record API that need no database.

The database paths are covered end to end by
edge/syncd/tests/test_ambulance_handover.py.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from src.main import app
from src.routes.records import RECORD_FINISHED, record_status

client = TestClient(app)


def test_status_without_entries_is_nothing() -> None:
    assert record_status([]) == "nothing"


def test_status_without_the_finishing_entry_is_unfinished() -> None:
    assert record_status(["observation", "observation"]) == "unfinished"


def test_record_stays_finished_after_a_later_correction() -> None:
    assert record_status(["observation", RECORD_FINISHED]) == "finished"
    assert record_status(["observation", RECORD_FINISHED, "correction"]) == "finished"


def test_responder_refuses_to_read_or_announce_a_record() -> None:
    """Its entries are in the outbox, so "nothing" would be a wrong answer."""
    assert app.state.settings.edge_role == "responder"
    url = f"/api/records/{uuid4()}"
    assert client.get(url).status_code == 409
    assert client.put(url).status_code == 409
