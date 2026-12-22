"""Crew-facing API: save an entry on this node."""

import json
from uuid import uuid4

from fastapi import APIRouter, Request

from src.db import get_pool
from src.models import FieldEdit

router = APIRouter(prefix="/api", tags=["api"])


@router.post("/events")
async def post_event(edit: FieldEdit, request: Request) -> dict:
    """Persist a field edit into outbox.device_outbox. Idempotent on client_event_id."""
    settings = request.app.state.settings
    pool = await get_pool(settings.database_url)
    async with pool.acquire() as conn:
        result = await conn.execute(
            """
            INSERT INTO outbox.device_outbox
                (id, incident_id, client_event_id, device_id, user_id,
                 event_type, payload, created_at)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            ON CONFLICT (client_event_id) DO NOTHING
            """,
            uuid4(),
            edit.incident_id,
            edit.client_event_id,
            edit.device_id,
            edit.user_id,
            edit.event_type,
            json.dumps(edit.payload),
            edit.occurred_at,
        )
    inserted = result.endswith(" 1")
    return {
        "status": "accepted" if inserted else "duplicate",
        "client_event_id": str(edit.client_event_id),
    }
