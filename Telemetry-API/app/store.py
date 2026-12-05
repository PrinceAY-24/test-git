from datetime import datetime, timezone
from app.errors import DuplicateName, DuplicateSerial

# In-memory storage, private to this module (the leading underscore says
# "don't touch this from outside"). Lesson 7 replaces what is inside these
# functions with PostgreSQL, and nothing else has to change.
_devices = {}
_readings = {}
_next_device_id = 1
_next_reading_id = 1


def reset():
    global _next_device_id, _next_reading_id
    _devices.clear()
    _readings.clear()
    _next_device_id = 1
    _next_reading_id = 1


def all_devices():
    return list(_devices.values())


def get_device(device_id):
    return _devices.get(device_id)


# def name_exists(name, exclude_id=None):
#     return any(
#         d["name"] == name and d["id"] != exclude_id for d in _devices.values()
#     )


def _taken(field, value, exclude_id, fold_case=False):
    """Is `value` already used in `field` by a DIFFERENT device?"""
    if value is None:
        return False
    wanted = value.lower() if fold_case else value
    for device in _devices.values():
        if device["id"] == exclude_id:
            continue
        stored = device.get(field)
        if stored is None:
            continue
        if (stored.lower() if fold_case else stored) == wanted:
            return True
    return False


def _check_unique(data, exclude_id=None):
    if _taken("name", data.get("name"), exclude_id, fold_case=True):
        raise DuplicateName(data["name"])
    if _taken("serial_number", data.get("serial_number"), exclude_id):
        raise DuplicateSerial(data["serial_number"])

def create_device(data):
    global _next_device_id
    _check_unique(data)
    device = {"id": _next_device_id, **data}
    _devices[_next_device_id] = device
    _next_device_id += 1
    return device


def replace_device(device_id, data):
    _check_unique(data, exclude_id=device_id)
    device = {"id": device_id, **data}
    _devices[device_id] = device
    return device


def update_device(device_id, changes):
    device = _devices[device_id]
    _check_unique({**device, **changes}, exclude_id=device_id)
    device.update(changes)
    return device


def delete_device(device_id):
    del _devices[device_id]
    _readings.pop(device_id, None)


def add_reading(device_id, value, unit=None, recorded_at=None):
    global _next_reading_id
    received_at = datetime.now(timezone.utc)
    reading = {
        "id": _next_reading_id,
        "device_id": device_id,
        "value": value,
        "unit": unit,
        "recorded_at": recorded_at or received_at,
        "received_at": received_at,
    }
    _readings.setdefault(device_id, []).append(reading)
    _next_reading_id += 1
    return reading


def add_readings(device_id, items):
    return [
        add_reading(device_id, i["value"], i["unit"], i["recorded_at"])
        for i in items
    ]


def readings_for(device_id):
    return list(_readings.get(device_id, []))


def count_readings():
    return sum(len(items) for items in _readings.values())