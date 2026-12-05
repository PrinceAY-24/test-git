from fastapi import APIRouter

from app import store

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/overview")
def overview():
    devices = store.all_devices()
    by_sensor_type = {}
    for device in devices:
        kind = device["sensor_type"]
        by_sensor_type[kind] = by_sensor_type.get(kind, 0) + 1
    return {
        "devices": len(devices),
        "by_sensor_type": by_sensor_type,
        "readings": store.count_readings(),
    }