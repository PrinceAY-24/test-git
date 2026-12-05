from datetime import datetime, timezone
from enum import Enum
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query, Response
from pydantic import BaseModel

app = FastAPI(
    title="Device Telemetry API",
    description="Receives, stores and serves sensor status metrics.",
    version="0.3.0",
)


class SensorType(str, Enum):
    temperature = "temperature"
    humidity = "humidity"
    vibration = "vibration"
    pressure = "pressure"


class DeviceStatus(str, Enum):
    online = "online"
    offline = "offline"
    maintenance = "maintenance"


class SortField(str, Enum):
    id = "id"
    name = "name"
    location = "location"
    status = "status"


class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"


class DeviceCreate(BaseModel):
    name: str
    location: str
    sensor_type: SensorType
    status: DeviceStatus = DeviceStatus.offline


class DevicePatch(BaseModel):
    name: str | None = None
    location: str | None = None
    sensor_type: SensorType | None = None
    status: DeviceStatus | None = None


class ReadingCreate(BaseModel):
    value: float


# In-memory storage. It is wiped on every reload (Lesson 7 adds PostgreSQL).
devices = {}
readings = {}
next_device_id = 1
next_reading_id = 1

DeviceId = Annotated[int, Path(gt=0, description="The device's numeric id")]


def get_device_or_404(device_id):
    device = devices.get(device_id)
    if device is None:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    return device


@app.get("/")
def read_root():
    return {"message": "Hello from the Device Telemetry API"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/about")
def about():
    return {
        "name": "Device Telemetry API",
        "version": "0.3.0",
        "supported_sensors": [s.value for s in SensorType],
        "accepts_json": True,
    }


@app.get("/devices")
def list_devices(
    status: DeviceStatus | None = None,
    sensor_type: SensorType | None = None,
    location: Annotated[str | None, Query(min_length=1, max_length=50)] = None,
    search: Annotated[
        str | None,
        Query(min_length=2, max_length=50, description="Text to look for in the device name"),
    ] = None,
    sort_by: SortField = SortField.id,
    order: SortOrder = SortOrder.asc,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    items = list(devices.values())

    if status is not None:
        items = [d for d in items if d["status"] == status.value]
    if sensor_type is not None:
        items = [d for d in items if d["sensor_type"] == sensor_type.value]
    if location is not None:
        items = [d for d in items if d["location"].lower() == location.lower()]
    if search is not None:
        needle = search.lower()
        items = [d for d in items if needle in d["name"].lower()]

    items.sort(key=lambda d: d[sort_by.value], reverse=(order == SortOrder.desc))

    total = len(items)
    page = items[offset:offset + limit]
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "count": len(page),
        "items": page,
    }


# Fixed paths must be declared BEFORE "/devices/{device_id}".
@app.get("/devices/summary")
def devices_summary():
    by_status = {}
    for device in devices.values():
        by_status[device["status"]] = by_status.get(device["status"], 0) + 1
    return {"total": len(devices), "by_status": by_status}


@app.get("/devices/{device_id}")
def get_device(device_id: DeviceId):
    return get_device_or_404(device_id)


@app.get("/sensor-types/{sensor_type}/devices")
def devices_by_sensor_type(sensor_type: SensorType):
    items = [d for d in devices.values() if d["sensor_type"] == sensor_type.value]
    return {"sensor_type": sensor_type, "count": len(items), "items": items}


@app.post("/devices", status_code=201)
def create_device(device: DeviceCreate, response: Response):
    global next_device_id

    data = device.model_dump(mode="json")
    if any(d["name"] == data["name"] for d in devices.values()):
        raise HTTPException(
            status_code=409,
            detail=f"A device named '{data['name']}' already exists",
        )

    new_device = {"id": next_device_id, **data}
    devices[next_device_id] = new_device
    response.headers["Location"] = f"/devices/{next_device_id}"
    next_device_id += 1
    return new_device


@app.put("/devices/{device_id}")
def replace_device(device_id: DeviceId, device: DeviceCreate):
    get_device_or_404(device_id)
    replacement = {"id": device_id, **device.model_dump(mode="json")}
    devices[device_id] = replacement
    return replacement


@app.patch("/devices/{device_id}")
def update_device(device_id: DeviceId, changes: DevicePatch):
    device = get_device_or_404(device_id)
    updates = changes.model_dump(mode="json", exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    device.update(updates)
    return device


@app.delete("/devices/{device_id}", status_code=204)
def delete_device(device_id: DeviceId):
    get_device_or_404(device_id)
    del devices[device_id]
    readings.pop(device_id, None)
    return Response(status_code=204)


@app.post("/devices/{device_id}/heartbeat")
def heartbeat(device_id: DeviceId):
    device = get_device_or_404(device_id)
    device["status"] = DeviceStatus.online.value
    return device


@app.post("/devices/{device_id}/readings", status_code=201)
def add_reading(device_id: DeviceId, reading: ReadingCreate):
    global next_reading_id

    get_device_or_404(device_id)
    new_reading = {
        "id": next_reading_id,
        "device_id": device_id,
        "value": reading.value,
        "recorded_at": datetime.now(timezone.utc),
    }
    readings.setdefault(device_id, []).append(new_reading)
    next_reading_id += 1
    return new_reading


@app.get("/devices/{device_id}/readings")
def list_readings(
    device_id: DeviceId,
    min_value: float | None = None,
    max_value: float | None = None,
    newest_first: bool = True,
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
):
    get_device_or_404(device_id)

    items = list(readings.get(device_id, []))
    if min_value is not None:
        items = [r for r in items if r["value"] >= min_value]
    if max_value is not None:
        items = [r for r in items if r["value"] <= max_value]
    if newest_first:
        items.reverse()

    page = items[:limit]
    return {"device_id": device_id, "count": len(page), "items": page}