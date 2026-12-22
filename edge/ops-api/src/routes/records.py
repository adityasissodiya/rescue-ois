"""Hospital-facing API: announce a record, and read this node's copy of it.

The copy is the local incident.journal. On a hospital node, syncd fills it (see
edge/syncd/src/hospital.py).
"""

import json
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request

from src.db import get_pool
from src.models import RecordEntry, RecordView

router = APIRouter(prefix="/api/records", tags=["records"])

# Event type a crew submits when its record is finished. The hold on the
# ambulance uses the same value (edge/syncd/src/outbox.py).
RECORD_FINISHED = "record_finished"


def record_status(event_types: list[str]) -> Literal["nothing", "unfinished", "finished"]:
    """Describe this node's copy, which is all that a reader can know.

    "nothing" does not mean that the crew wrote nothing, and "finished" does not
    rule out a later correction.
    """
    if not event_types:
        return "nothing"
    return "finished" if RECORD_FINISHED in event_types else "unfinished"


def _require_journal(request: Request) -> None:
    """Refuse on a responder: its entries are in the outbox, so "nothing" would be wrong."""
    if request.app.state.settings.edge_role == "responder":
        raise HTTPException(status_code=409, detail="a responder node keeps no journal to read")


@router.put("/{incident_id}")
async def expect_record(incident_id: UUID, request: Request) -> dict:
    """Announce a record, so that a hospital node starts to copy it. Idempotent."""
    _require_journal(request)
    pool = await get_pool(request.app.state.settings.database_url)
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO hospital.records (incident_id) VALUES ($1) ON CONFLICT DO NOTHING",
            incident_id,
        )
    return {"status": "expected", "incident_id": str(incident_id)}


@router.get("/{incident_id}", response_model=RecordView)
async def open_record(incident_id: UUID, request: Request) -> RecordView:
    """Return this node's copy of a record and note the time of the first opening.

    The first opening counts even when nothing has arrived. A record that nobody
    announced is copied from then on.
    """
    _require_journal(request)
    pool = await get_pool(request.app.state.settings.database_url)
    async with pool.acquire() as conn, conn.transaction():
        # Read before the entries, so the last contact is never newer than what
        # is shown.
        record = await conn.fetchrow(
            """
            INSERT INTO hospital.records (incident_id, first_opened_at)
            VALUES ($1, now())
            ON CONFLICT (incident_id) DO UPDATE
                SET first_opened_at = COALESCE(hospital.records.first_opened_at, now())
            RETURNING expected_since, last_contact_at, first_opened_at
            """,
            incident_id,
        )
        rows = await conn.fetch(
            """
            SELECT event_seq, event_type, payload, user_id, created_at, received_at
            FROM incident.journal
            WHERE incident_id = $1
            ORDER BY event_seq
            """,
            incident_id,
        )
    return RecordView(
        incident_id=incident_id,
        status=record_status([r["event_type"] for r in rows]),
        expected_since=record["expected_since"],
        last_contact_at=record["last_contact_at"],
        first_opened_at=record["first_opened_at"],
        entries=[
            RecordEntry(
                event_seq=r["event_seq"],
                event_type=r["event_type"],
                payload=r["payload"]
                if isinstance(r["payload"], dict)
                else json.loads(r["payload"]),
                user_id=r["user_id"],
                written_at=r["created_at"],
                received_at=r["received_at"],
            )
            for r in rows
        ],
    )
