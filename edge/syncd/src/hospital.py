"""Hospital-side copy of ambulance records (hospital role).

Once a second, asks core for the new entries of every record listed in
hospital.records and adds them to the local incident.journal. Staff read this
copy through ops-api (routes/records.py), so entries that arrived before an
outage stay readable during it.

hospital.records.last_contact_at is the last time core answered about a record.
It does not say when the ambulance last reached core, so a record can be out of
date although the last contact is recent.

The hospital must know a record's incident_id before it can ask for it, for
example from the pre-alert. A record is followed until its row is deleted.
"""

from __future__ import annotations

import asyncio
import logging
from uuid import UUID

import httpx

from src.bootstrap import PAGE_LIMIT, insert_page
from src.config import settings
from src.db import get_pool

logger = logging.getLogger("syncd.hospital")

POLL_INTERVAL_S = 1.0
_ITERATION_DEADLINE_S = 25.0
_TIMEOUT = httpx.Timeout(5.0, connect=2.0)


async def _pull_record(client: httpx.AsyncClient, incident_id: UUID) -> int:
    """Copy one record's new entries from core. Returns how many were added."""
    pool = await get_pool(settings.database_url)
    async with pool.acquire() as conn:
        after_seq = await conn.fetchval(
            "SELECT COALESCE(MAX(event_seq), 0) FROM incident.journal WHERE incident_id = $1",
            incident_id,
        )
    added = 0
    while True:
        response = await client.get(
            "/sync/journal-events",
            params={"incident_id": str(incident_id), "after_seq": after_seq, "limit": PAGE_LIMIT},
        )
        response.raise_for_status()
        page = response.json()
        async with pool.acquire() as conn, conn.transaction():
            added += await insert_page(conn, incident_id, page["events"])
            await conn.execute(
                "UPDATE hospital.records SET last_contact_at = now() WHERE incident_id = $1",
                incident_id,
            )
        if not page["has_more"]:
            return added
        after_seq = page["next_after_seq"]


async def _pull_once() -> None:
    pool = await get_pool(settings.database_url)
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT incident_id FROM hospital.records ORDER BY expected_since")
    async with httpx.AsyncClient(base_url=settings.core_base_url, timeout=_TIMEOUT) as client:
        for row in rows:
            try:
                added = await _pull_record(client, row["incident_id"])
            except httpx.RequestError:
                # Core cannot be reached, so asking for the other records would
                # only add one timeout for each of them.
                raise
            except Exception:
                logger.exception("hospital: could not copy record %s", row["incident_id"])
                continue
            if added:
                logger.info("hospital: record=%s new_entries=%d", row["incident_id"], added)


async def run() -> None:
    if settings.edge_role != "hospital":
        logger.info("hospital: not a hospital node, exiting")
        return
    while True:
        try:
            await asyncio.wait_for(_pull_once(), timeout=_ITERATION_DEADLINE_S)
        except TimeoutError:
            logger.warning("hospital: iteration deadline exceeded, retrying")
        except httpx.RequestError as e:
            logger.warning("hospital: core not reachable: %r", e)
        except Exception:
            logger.exception("hospital: unhandled error in _pull_once")
        await asyncio.sleep(POLL_INTERVAL_S)
