CREATE TABLE sessions (
    session_id SERIAL PRIMARY KEY,
    car_model TEXT,
    track TEXT,
    player_name TEXT,
    max_rpm INTEGER,
    max_fuel REAL,
    sector_count INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE telemetry (
    telemetry_id SERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES sessions(session_id),
    packet_id INTEGER,
    recorded_at TIMESTAMP,
    speed_kmh REAL,
    rpm INTEGER,
    gear INTEGER,
    gas REAL,
    brake REAL,
    clutch REAL,
    steer_angle REAL,
    fuel REAL,
    tyre_temp_fl REAL,
    tyre_temp_fr REAL,
    tyre_temp_rl REAL,
    tyre_temp_rr REAL,
    brake_temp_fl REAL,
    brake_temp_fr REAL,
    brake_temp_rl REAL,
    brake_temp_rr REAL
);

CREATE TABLE laps (
    lap_id SERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES sessions(session_id),
    lap_number INTEGER,
    lap_time_ms INTEGER,
    is_valid_lap BOOLEAN,
    position INTEGER,
    is_in_pit BOOLEAN
);

CREATE INDEX idx_telemetry_session_id ON telemetry(session_id);
CREATE INDEX idx_telemetry_recorded_at ON telemetry(recorded_at);
CREATE INDEX idx_laps_session_id ON laps(session_id);
