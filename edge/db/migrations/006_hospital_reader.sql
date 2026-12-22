-- 006_hospital_reader.sql
-- Hospital-side reader (EDGE_ROLE=hospital). The node keeps its own copy of the
-- records it expects in incident.journal; see edge/syncd/src/hospital.py.

-- When an entry reached this node. created_at is the time the crew's device
-- gave it. Rows from before this migration keep NULL: nobody recorded when
-- they arrived.
ALTER TABLE incident.journal ADD COLUMN received_at TIMESTAMPTZ;
ALTER TABLE incident.journal ALTER COLUMN received_at SET DEFAULT now();

COMMENT ON TABLE incident.journal IS 'Only populated on command-role and hospital-role nodes.';

CREATE SCHEMA hospital;

CREATE TABLE hospital.records (
    incident_id      UUID PRIMARY KEY,
    expected_since   TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_contact_at  TIMESTAMPTZ NULL,
    first_opened_at  TIMESTAMPTZ NULL
);

COMMENT ON TABLE hospital.records IS
  'Records this hospital expects or has opened. last_contact_at: last time core answered about the record. first_opened_at: first time staff opened it.';
