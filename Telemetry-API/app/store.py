from psycopg2 import errors as pg_errors
from psycopg2 import sql
from psycopg2.extras import execute_values

from app.database import cursor
from app.errors import DeviceNotFound, DuplicateName, DuplicateSerial

# Fixed column lists that WE wrote (never user input), so they are safe to put in SQL text.
DEVICE_COLUMNS = "id, name, location, sensor_type, status, serial_number"
READING_COLUMNS = "id, device_id, value, unit, recorded_at, received_at"

# What a client may sort by -> the SQL to use. Anything not in this table is impossible.
SORT_EXPRESSIONS = {
    "id": "id",
    "name": "lower(name)",
    "location": "lower(location)",
    "status": "status",
}

UPDATABLE_COLUMNS = ("name", "location", "sensor_type", "status", "serial_number")


def _escape_like(text):
    """Make %, _ and \\ in a search word mean themselves, not 'wildcard'."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _raise_if_duplicate(error, data):
    """Turn a UniqueViolation into our own error, when we know which rule it was."""
    constraint = error.diag.constraint_name
    if constraint == "devices_name_lower_key":
        raise DuplicateName(data.get("name")) from error
    if constraint == "devices_serial_number_key":
        raise DuplicateSerial(data.get("serial_number")) from error


def ping():
    with cursor() as cur:
        cur.execute("SELECT 1;")


# ----- devices -----
def get_device(device_id):
    with cursor() as cur:
        cur.execute(f"SELECT {DEVICE_COLUMNS} FROM devices WHERE id = %s;", (device_id,))
        return cur.fetchone()


def all_devices():
    with cursor() as cur:
        cur.execute(f"SELECT {DEVICE_COLUMNS} FROM devices ORDER BY id;")
        return cur.fetchall()


def search_devices(
    *,
    statuses=None,
    sensor_type=None,
    location=None,
    search=None,
    name_prefix=None,
    sort_by="id",
    descending=False,
    limit=20,
    offset=0,
):
    conditions = []
    params = []

    if statuses:
        conditions.append("status = ANY(%s)")
        params.append(list(statuses))
    if sensor_type is not None:
        conditions.append("sensor_type = %s")
        params.append(sensor_type)
    if location is not None:
        conditions.append("lower(location) = lower(%s)")
        params.append(location)
    if search is not None:
        conditions.append("name ILIKE %s")
        params.append(f"%{_escape_like(search)}%")
    if name_prefix is not None:
        conditions.append("name ILIKE %s")
        params.append(f"{_escape_like(name_prefix)}%")

    where = "WHERE " + " AND ".join(conditions) if conditions else ""
    direction = "DESC" if descending else "ASC"
    order_by = SORT_EXPRESSIONS[sort_by]

    with cursor() as cur:
        cur.execute(f"SELECT COUNT(*) AS total FROM devices {where};", params)
        total = cur.fetchone()["total"]

        cur.execute(
            f"SELECT {DEVICE_COLUMNS} FROM devices {where} "
            f"ORDER BY {order_by} {direction}, id ASC LIMIT %s OFFSET %s;",
            params + [limit, offset],
        )
        items = cur.fetchall()

    return items, total


def devices_summary():
    with cursor() as cur:
        cur.execute("SELECT status, COUNT(*) AS n FROM devices GROUP BY status;")
        rows = cur.fetchall()
    return {
        "total": sum(row["n"] for row in rows),
        "by_status": {row["status"]: row["n"] for row in rows},
    }


def devices_by_sensor_type(sensor_type):
    with cursor() as cur:
        cur.execute(
            f"SELECT {DEVICE_COLUMNS} FROM devices WHERE sensor_type = %s ORDER BY id;",
            (sensor_type,),
        )
        return cur.fetchall()


def create_device(data):
    try:
        with cursor() as cur:
            cur.execute(
                "INSERT INTO devices (name, location, sensor_type, status, serial_number) "
                "VALUES (%(name)s, %(location)s, %(sensor_type)s, %(status)s, %(serial_number)s) "
                f"RETURNING {DEVICE_COLUMNS};",
                data,
            )
            return cur.fetchone()
    except pg_errors.UniqueViolation as error:
        _raise_if_duplicate(error, data)
        raise


def replace_device(device_id, data):
    try:
        with cursor() as cur:
            cur.execute(
                "UPDATE devices SET name = %(name)s, location = %(location)s, "
                "sensor_type = %(sensor_type)s, status = %(status)s, "
                "serial_number = %(serial_number)s, updated_at = now() "
                f"WHERE id = %(id)s RETURNING {DEVICE_COLUMNS};",
                {**data, "id": device_id},
            )
            row = cur.fetchone()
    except pg_errors.UniqueViolation as error:
        _raise_if_duplicate(error, data)
        raise

    if row is None:
        raise DeviceNotFound(device_id)
    return row


def update_device(device_id, changes):
    unknown = set(changes) - set(UPDATABLE_COLUMNS)
    if unknown:
        raise ValueError(f"Cannot update unknown columns: {sorted(unknown)}")

    if not changes:
        device = get_device(device_id)
        if device is None:
            raise DeviceNotFound(device_id)
        return device

    assignments = sql.SQL(", ").join(
        sql.SQL("{} = %s").format(sql.Identifier(column)) for column in changes
    )
    query = sql.SQL(
        "UPDATE devices SET {assignments}, updated_at = now() "
        "WHERE id = %s RETURNING {columns}"
    ).format(assignments=assignments, columns=sql.SQL(DEVICE_COLUMNS))
    params = list(changes.values()) + [device_id]

    try:
        with cursor() as cur:
            cur.execute(query, params)
            row = cur.fetchone()
    except pg_errors.UniqueViolation as error:
        _raise_if_duplicate(error, changes)
        raise

    if row is None:
        raise DeviceNotFound(device_id)
    return row


def delete_device(device_id):
    with cursor() as cur:
        cur.execute("DELETE FROM devices WHERE id = %s;", (device_id,))
        return cur.rowcount


# ----- readings -----
def add_reading(device_id, value, unit=None, recorded_at=None):
    try:
        with cursor() as cur:
            cur.execute(
                "INSERT INTO readings (device_id, value, unit, recorded_at) "
                f"VALUES (%s, %s, %s, COALESCE(%s, now())) RETURNING {READING_COLUMNS};",
                (device_id, value, unit, recorded_at),
            )
            return cur.fetchone()
    except pg_errors.ForeignKeyViolation as error:
        raise DeviceNotFound(device_id) from error


def add_readings(device_id, items):
    rows = [(device_id, i["value"], i["unit"], i["recorded_at"]) for i in items]
    try:
        with cursor() as cur:
            execute_values(
                cur,
                "INSERT INTO readings (device_id, value, unit, recorded_at) VALUES %s",
                rows,
                template="(%s, %s, %s, COALESCE(%s, now()))",
                page_size=500,
            )
    except pg_errors.ForeignKeyViolation as error:
        raise DeviceNotFound(device_id) from error
    return len(rows)


def list_readings(device_id, *, min_value=None, max_value=None, newest_first=True, limit=50):
    conditions = ["device_id = %s"]
    params = [device_id]

    if min_value is not None:
        conditions.append("value >= %s")
        params.append(min_value)
    if max_value is not None:
        conditions.append("value <= %s")
        params.append(max_value)

    direction = "DESC" if newest_first else "ASC"
    with cursor() as cur:
        cur.execute(
            f"SELECT {READING_COLUMNS} FROM readings WHERE {' AND '.join(conditions)} "
            f"ORDER BY recorded_at {direction}, id {direction} LIMIT %s;",
            params + [limit],
        )
        return cur.fetchall()


def latest_reading(device_id):
    with cursor() as cur:
        cur.execute(
            f"SELECT {READING_COLUMNS} FROM readings WHERE device_id = %s "
            "ORDER BY recorded_at DESC, id DESC LIMIT 1;",
            (device_id,),
        )
        return cur.fetchone()


def reading_stats(device_id):
    with cursor() as cur:
        cur.execute(
            "SELECT COUNT(*) AS count, MIN(value) AS min, MAX(value) AS max, "
            "AVG(value) AS average FROM readings WHERE device_id = %s;",
            (device_id,),
        )
        row = cur.fetchone()

    if row["count"] == 0:
        return {"count": 0, "min": None, "max": None, "average": None}
    return {
        "count": row["count"],
        "min": row["min"],
        "max": row["max"],
        "average": round(row["average"], 2),
    }


def count_readings():
    with cursor() as cur:
        cur.execute("SELECT COUNT(*) AS n FROM readings;")
        return cur.fetchone()["n"]