-- 001_init_schema.sql
-- Enable PostGIS and create the schema. (Scripts 002 and 004 made tables that only
-- removed services used; the other scripts keep their numbers.)

CREATE EXTENSION IF NOT EXISTS postgis;

CREATE SCHEMA IF NOT EXISTS master;
