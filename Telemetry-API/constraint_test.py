import sys

import psycopg2
from psycopg2 import errors

from app.database import connection_settings

CASES = [
    (
        "sensor type not allowed",
        ["INSERT INTO devices (name, location, sensor_type) VALUES ('Thing one', 'Lab', 'gps')"],
        errors.CheckViolation,
    ),
    (
        "name too short",
        ["INSERT INTO devices (name, location, sensor_type) VALUES ('ab', 'Lab', 'humidity')"],
        errors.CheckViolation,
    ),
    (
        "unknown status",
        ["INSERT INTO devices (name, location, sensor_type, status) "
         "VALUES ('Thing two', 'Lab', 'humidity', 'broken')"],
        errors.CheckViolation,
    ),
    (
        "bad serial format",
        ["INSERT INTO devices (name, location, sensor_type, serial_number) "
         "VALUES ('Thing three', 'Lab', 'humidity', 'ts-42')"],
        errors.CheckViolation,
    ),
    (
        "location missing",
        ["INSERT INTO devices (name, sensor_type) VALUES ('Thing four', 'humidity')"],
        errors.NotNullViolation,
    ),
    (
        "duplicate name ignoring case",
        ["INSERT INTO devices (name, location, sensor_type) VALUES ('Dup test', 'Lab', 'humidity')",
         "INSERT INTO devices (name, location, sensor_type) VALUES ('DUP TEST', 'Lab', 'humidity')"],
        errors.UniqueViolation,
    ),
    (
        "duplicate serial number",
        ["INSERT INTO devices (name, location, sensor_type, serial_number) "
         "VALUES ('Serial one', 'Lab', 'humidity', 'AA-0001')",
         "INSERT INTO devices (name, location, sensor_type, serial_number) "
         "VALUES ('Serial two', 'Lab', 'humidity', 'AA-0001')"],
        errors.UniqueViolation,
    ),
    (
        "reading for a device that does not exist",
        ["INSERT INTO readings (device_id, value, recorded_at) VALUES (999999, 1.0, now())"],
        errors.ForeignKeyViolation,
    ),
    (
        "NaN reading",
        ["INSERT INTO devices (name, location, sensor_type) VALUES ('Nan test', 'Lab', 'humidity')",
         "INSERT INTO readings (device_id, value, recorded_at) "
         "SELECT id, 'NaN'::float8, now() FROM devices WHERE name = 'Nan test'"],
        errors.CheckViolation,
    ),
    (
        "unknown unit",
        ["INSERT INTO devices (name, location, sensor_type) VALUES ('Unit test', 'Lab', 'humidity')",
         "INSERT INTO readings (device_id, value, unit, recorded_at) "
         "SELECT id, 1.0, 'furlongs', now() FROM devices WHERE name = 'Unit test'"],
        errors.CheckViolation,
    ),
]

results = []
conn = psycopg2.connect(**connection_settings())
try:
    for label, statements, expected in CASES:
        outcome = "no error was raised"
        ok = False
        try:
            with conn.cursor() as cur:
                for statement in statements:
                    cur.execute(statement)
        except psycopg2.Error as error:
            outcome = type(error).__name__
            ok = isinstance(error, expected)
        finally:
            conn.rollback()

        results.append(ok)
        print("PASS" if ok else "FAIL", "-", label, f"(PostgreSQL said: {outcome})")
finally:
    conn.close()

passed = sum(results)
print(f"\n{passed} of {len(results)} checks passed")
sys.exit(0 if passed == len(results) else 1)