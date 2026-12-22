"""Outbox helpers used by the responder push flow."""

from __future__ import annotations

import json
from uuid import UUID

import asyncpg

# Event type a crew submits when its record is finished. The hospital's reader
# uses the same value (edge/ops-api/src/routes/records.py).
RECORD_FINISHED = "record_finished"


async def fetch_unforwarded(
    conn: asyncpg.Connection, limit: int = 100, *, hold_until_finished: bool = False
) -> list[dict]:
    """Return the oldest unsent entries.

    With hold_until_finished, entries of a record that has no RECORD_FINISHED
    entry yet are left out. The query does this, not the caller, so held entries
    cannot fill the batch and block a finished record. Entries added after the
    finish are not held. An entry that closes a record sorts after entries with
    the same time, so it never arrives before them.
    """
    rows = await conn.fetch(
        """
        SELECT o.id, o.incident_id, o.client_event_id, o.device_id, o.user_id,
               o.event_type, o.payload, o.created_at
        FROM outbox.device_outbox o
        WHERE o.forwarded_at IS NULL
          AND (NOT $2::boolean OR EXISTS (
              SELECT 1 FROM outbox.device_outbox f
              WHERE f.incident_id = o.incident_id AND f.event_type = $3
          ))
        ORDER BY o.created_at, (o.event_type = $3), o.id
        LIMIT $1
        """,
        limit,
        hold_until_finished,
        RECORD_FINISHED,
    )
    return [
        {
            "id": str(r["id"]),
            "incident_id": str(r["incident_id"]),
            "client_event_id": str(r["client_event_id"]),
            "device_id": r["device_id"],
            "user_id": r["user_id"],
            "event_type": r["event_type"],
            "payload": r["payload"] if isinstance(r["payload"], dict) else json.loads(r["payload"]),
            "created_at": r["created_at"].isoformat(),
        }
        for r in rows
    ]


async def mark_forwarded(conn: asyncpg.Connection, ids: list[str], ack_seq: int) -> None:
    if not ids:
        return
    await conn.execute(
        """
        UPDATE outbox.device_outbox
        SET forwarded_at = now(), ack_seq = $2
        WHERE id = ANY($1::uuid[])
        """,
        [UUID(x) for x in ids],
        ack_seq,
    )
