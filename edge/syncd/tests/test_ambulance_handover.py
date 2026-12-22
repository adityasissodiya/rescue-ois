"""A record on its way from an ambulance to a hospital: hold, release and read.

The integration tests drive the Docker stack. edge-resp-1 is the ambulance,
edge-cmd and core are the ambulance service's centre, and edge-hosp is the
hospital. They are opt-in (RESCUE_OIS_INTEGRATION_TESTS=1), rebuild the images,
and need either no running stack or one started with HOSPITAL=1.
"""

from __future__ import annotations

import os
import time
import uuid
from collections.abc import Callable
from datetime import UTC, datetime

import pytest

from src.config import Settings
from src.outbox import RECORD_FINISHED
from src.push import BATCH_SIZE

from .test_partition_and_boundary_visibility import (
    EDGE_DB,
    RESP_OPS,
    _core_schema_present,
    _count,
    _http_json,
    _psql,
    _require_integration,
    _run,
    _wait_for_http,
    _wait_for_psql,
)

HOSP_OPS = os.environ.get("HOSP_OPS", "http://127.0.0.1:18301")
AMBULANCE_DB = "edge-resp-1-postgres-1"
EDGE_DBS = ("edge-cmd-postgres-1", AMBULANCE_DB, "edge-hosp-postgres-1")
CORE_SYNC_API = "core-sync-api-1"


def test_entries_are_not_held_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    """The existing experiments rely on every entry being sent at once."""
    monkeypatch.delenv("HOLD_UNTIL_FINISHED", raising=False)
    assert Settings().hold_until_finished is False


def _start_stack(*, hold: bool) -> None:
    def dev_up() -> None:
        _run(
            ["./scripts/dev-up.sh"],
            env={
                **os.environ,
                "RESPONDERS": "1",
                "HOSPITAL": "1",
                "BUILD": "1",
                "HOLD_UNTIL_FINISHED": "true" if hold else "false",
            },
        )

    dev_up()
    _wait_for_psql("core-postgres-1", "rescue_ois")
    for container in EDGE_DBS:
        _wait_for_psql(container, EDGE_DB)
    if not _core_schema_present():
        _run(["./scripts/run-migrations.sh", "core"])
    migrated = {
        _psql(container, EDGE_DB, "SELECT to_regclass('hospital.records') IS NOT NULL") == "t"
        for container in EDGE_DBS
    }
    if migrated == {True, False}:
        pytest.fail("only some edge databases are migrated; run ./scripts/dev-down.sh first")
    if migrated == {False}:
        _run(["./scripts/run-migrations.sh", "edge"])
        dev_up()  # the command's syncd stops when it starts before its tables exist
    for url in (RESP_OPS, HOSP_OPS):
        _wait_for_http(f"{url}/health")


def _write(record: str, event_type: str, index: int = 0) -> None:
    """Let the crew add one entry on the ambulance."""
    status, _ = _http_json(
        "POST",
        f"{RESP_OPS}/api/events",
        {
            "client_event_id": str(uuid.uuid4()),
            "incident_id": record,
            "event_type": event_type,
            "payload": {"i": index},
            "device_id": "tab-handover-test",
            "user_id": "pytest",
            "occurred_at": datetime.now(UTC).isoformat(),
        },
    )
    assert status == 200


def _expect(record: str) -> None:
    status, _ = _http_json("PUT", f"{HOSP_OPS}/api/records/{record}")
    assert status == 200


def _open(record: str) -> dict:
    status, view = _http_json("GET", f"{HOSP_OPS}/api/records/{record}")
    assert status == 200
    return view


def _wait_for_view(record: str, ready: Callable[[dict], bool], timeout_s: float = 45.0) -> dict:
    deadline = time.monotonic() + timeout_s
    view = _open(record)
    while not ready(view):
        if time.monotonic() > deadline:
            raise AssertionError(f"the hospital's copy did not get there in time: {view}")
        time.sleep(0.25)
        view = _open(record)
    return view


def _unsent(record: str) -> int:
    """Count the record's entries that are still only on the ambulance."""
    return _count(
        AMBULANCE_DB,
        "SELECT count(*) FROM outbox.device_outbox "
        f"WHERE incident_id = '{record}' AND forwarded_at IS NULL",
    )


def _time(value: str) -> datetime:
    return datetime.fromisoformat(value)


@pytest.mark.integration
def test_held_record_reaches_the_hospital_only_when_finished() -> None:
    _require_integration()
    _start_stack(hold=True)
    unfinished, finished = str(uuid.uuid4()), str(uuid.uuid4())
    held = BATCH_SIZE + 10
    _expect(unfinished)
    _expect(finished)

    # The held entries are older and fill more than one batch. They must not
    # keep the finished record back.
    for i in range(held):
        _write(unfinished, "observation", i)
    for i in range(2):
        _write(finished, "observation", i)
    _write(finished, RECORD_FINISHED)

    view = _wait_for_view(finished, lambda v: v["status"] == "finished")
    types = [e["event_type"] for e in view["entries"]]
    assert types == ["observation", "observation", RECORD_FINISHED]
    assert all(_time(e["written_at"]) <= _time(e["received_at"]) for e in view["entries"])

    # Core answered about the other record and had nothing; it is all still on
    # the ambulance.
    view = _wait_for_view(unfinished, lambda v: v["last_contact_at"] is not None)
    assert (view["status"], view["entries"]) == ("nothing", [])
    assert _unsent(unfinished) == held

    _write(unfinished, RECORD_FINISHED)
    view = _wait_for_view(unfinished, lambda v: len(v["entries"]) == held + 1)
    assert view["status"] == "finished"
    assert view["entries"][-1]["event_type"] == RECORD_FINISHED
    assert [e["payload"]["i"] for e in view["entries"][:-1]] == list(range(held))

    # An entry added after the finish is not held.
    _write(unfinished, "correction")
    _wait_for_view(unfinished, lambda v: len(v["entries"]) == held + 2)


@pytest.mark.integration
def test_unfinished_record_stays_readable_while_core_is_down() -> None:
    _require_integration()
    _start_stack(hold=False)
    record = str(uuid.uuid4())
    _expect(record)
    for i in range(2):
        _write(record, "observation", i)
    before = _wait_for_view(record, lambda v: len(v["entries"]) == 2)
    assert before["status"] == "unfinished"

    _run(["docker", "stop", CORE_SYNC_API])
    try:
        _write(record, "observation", 2)
        _write(record, RECORD_FINISHED)
        early = _open(record)
        time.sleep(5.0)
        during = _open(record)
        assert during["status"] == "unfinished"
        assert during["entries"] == before["entries"]
        assert during["last_contact_at"] == early["last_contact_at"]
    finally:
        _run(["docker", "start", CORE_SYNC_API])

    after = _wait_for_view(record, lambda v: v["status"] == "finished")
    assert [e["payload"]["i"] for e in after["entries"]] == [0, 1, 2, 0]
    assert _time(after["last_contact_at"]) > _time(during["last_contact_at"])
    assert after["first_opened_at"] == before["first_opened_at"]
