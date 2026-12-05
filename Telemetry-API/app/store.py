from datetime import datetime, timezone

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


def name_exists(name):
    return any(d["name"] == name for d in _devices.values())


def create_device(data):
    global _next_device_id
    device = {"id": _next_device_id, **data}
    _devices[_next_device_id] = device
    _next_device_id += 1
    return device


def replace_device(device_id, data):
    device = {"id": device_id, **data}
    _devices[device_id] = device
    return device


def update_device(device_id, changes):
    device = _devices[device_id]
    device.update(changes)
    return device


def delete_device(device_id):
    del _devices[device_id]
    _readings.pop(device_id, None)


def add_reading(device_id, value):
    global _next_reading_id
    reading = {
        "id": _next_reading_id,
        "device_id": device_id,
        "value": value,
        "recorded_at": datetime.now(timezone.utc),
    }
    _readings.setdefault(device_id, []).append(reading)
    _next_reading_id += 1
    return reading


def readings_for(device_id):
    return list(_readings.get(device_id, []))