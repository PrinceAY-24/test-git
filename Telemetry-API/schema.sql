-- schema.sql: safe to run more than once (IF NOT EXISTS everywhere).

CREATE TABLE IF NOT EXISTS devices (
    id            SERIAL PRIMARY KEY,
    name          VARCHAR(50) NOT NULL,
    location      VARCHAR(50) NOT NULL,
    sensor_type   VARCHAR(20) NOT NULL,
    status        VARCHAR(20) NOT NULL DEFAULT 'offline',
    serial_number VARCHAR(7),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT devices_name_length CHECK (char_length(name) >= 3),
    CONSTRAINT devices_sensor_type_valid
        CHECK (sensor_type IN ('temperature', 'humidity', 'vibration', 'pressure')),
    CONSTRAINT devices_status_valid
        CHECK (status IN ('online', 'offline', 'maintenance')),
    CONSTRAINT devices_serial_format
        CHECK (serial_number ~ '^[A-Z]{2}-[0-9]{4}$'),
    CONSTRAINT devices_serial_number_key UNIQUE (serial_number)
);

-- Names are unique ignoring capitalization: "Pump 1" and "PUMP 1" clash.
CREATE UNIQUE INDEX IF NOT EXISTS devices_name_lower_key
    ON devices (lower(name));

CREATE TABLE IF NOT EXISTS readings (
    id          BIGSERIAL PRIMARY KEY,
    device_id   INTEGER NOT NULL REFERENCES devices (id) ON DELETE CASCADE,
    value       DOUBLE PRECISION NOT NULL,
    unit        VARCHAR(10),
    recorded_at TIMESTAMPTZ NOT NULL,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT readings_value_finite
        CHECK (value NOT IN ('NaN', 'Infinity', '-Infinity')),
    CONSTRAINT readings_unit_valid
        CHECK (unit IN ('C', 'F', '%', 'mm/s', 'kPa'))
);

-- Serves "latest reading" and "readings in a time window" for one device.
CREATE INDEX IF NOT EXISTS readings_device_time_idx
    ON readings (device_id, recorded_at DESC, id DESC);