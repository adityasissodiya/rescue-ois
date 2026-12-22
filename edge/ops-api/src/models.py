"""Pydantic models for ops-api."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel


class FieldEdit(BaseModel):
    client_event_id: UUID
    incident_id: UUID
    event_type: str
    payload: dict
    device_id: str
    user_id: str
    occurred_at: datetime


class BootstrapResponse(BaseModel):
    master_version: str
    incident_id: UUID | None
    last_event_seq: int | None


class RecordEntry(BaseModel):
    event_seq: int
    event_type: str
    payload: dict
    user_id: str
    written_at: datetime
    received_at: datetime | None


class RecordView(BaseModel):
    """A node's copy of one record; see routes/records.py."""

    incident_id: UUID
    status: Literal["nothing", "unfinished", "finished"]
    expected_since: datetime
    # Last time core answered about this record, not the last time the
    # ambulance reached core. Stays empty where nothing is copied from core.
    last_contact_at: datetime | None
    first_opened_at: datetime
    entries: list[RecordEntry]
