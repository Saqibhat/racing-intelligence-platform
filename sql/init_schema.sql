-- Racing Intelligence Platform — Schema Initialization
--
-- This file runs AUTOMATICALLY the first time the timescaledb container
-- starts with an empty data volume (Postgres's official images execute
-- any .sql files placed in /docker-entrypoint-initdb.d/ once, in
-- alphabetical order, on first init only -- never on restarts with
-- existing data).

-- 1. Enable the TimescaleDB extension for this database.
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- 2. sessions table -- one row per ACC session (set once, never changes
--    during the session).
CREATE TABLE sessions (
    session_id   SERIAL PRIMARY KEY,
    car_model    TEXT,
    track        TEXT,
    player_name  TEXT,
    max_rpm      INTEGER,
    max_fuel     REAL,
    sector_count INTEGER,
    created_at   TIMESTAMP DEFAULT now()
);

-- 3. laps table -- one row per completed lap.
CREATE TABLE laps (
    lap_id       SERIAL PRIMARY KEY,
    session_id   INTEGER REFERENCES sessions(session_id),
    lap_number   INTEGER,
    lap_time_ms  INTEGER,
    is_valid_lap BOOLEAN,
    position     INTEGER,
    is_in_pit    BOOLEAN
);

CREATE INDEX idx_laps_session_id ON laps(session_id);

-- 4. telemetry table -- high-frequency data, will become a hypertable.
--    recorded_at uses TIMESTAMPTZ directly (unlike the original local
--    schema, which started as TIMESTAMP and was migrated later -- no
--    need to repeat that migration here since this is a fresh table).
--    Primary key is composite (telemetry_id, recorded_at) from the
--    start, since TimescaleDB requires the partitioning column to be
--    part of any unique constraint.
CREATE TABLE telemetry (
    telemetry_id  SERIAL,
    session_id    INTEGER REFERENCES sessions(session_id),
    packet_id     INTEGER,
    recorded_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    speed_kmh     REAL,
    rpm           INTEGER,
    gear          INTEGER,
    gas           REAL,
    brake         REAL,
    clutch        REAL,
    steer_angle   REAL,
    fuel          REAL,
    tyre_temp_fl  REAL,
    tyre_temp_fr  REAL,
    tyre_temp_rl  REAL,
    tyre_temp_rr  REAL,
    brake_temp_fl REAL,
    brake_temp_fr REAL,
    brake_temp_rl REAL,
    brake_temp_rr REAL,
    PRIMARY KEY (telemetry_id, recorded_at)
);

CREATE INDEX idx_telemetry_recorded_at ON telemetry(recorded_at);
CREATE INDEX idx_telemetry_session_id ON telemetry(session_id);

-- 5. Convert telemetry into a hypertable, partitioned by time on
--    recorded_at. No migrate_data flag needed here -- the table is
--    empty at this point, since this script runs before any data
--    is ever inserted.
SELECT create_hypertable('telemetry', 'recorded_at');