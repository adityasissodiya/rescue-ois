-- 001_edge_schema.sql
-- Edge database schemas. incident holds the journal, outbox holds the entries
-- queued for forwarding.

CREATE EXTENSION IF NOT EXISTS postgis;

CREATE SCHEMA IF NOT EXISTS incident;
CREATE SCHEMA IF NOT EXISTS outbox;
