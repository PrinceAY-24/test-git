from fastapi import APIRouter

from app import store
from app.enums import SensorType
from app.schemas import SensorTypeDevices

router = APIRouter(prefix="/sensor-types", tags=["sensor types"])


@router.get("")
def list_sensor_types():
    return {"items": [s.value for s in SensorType]}


@router.get("/{sensor_type}/devices", response_model=SensorTypeDevices)
def devices_by_sensor_type(sensor_type: SensorType):
    items = [d for d in store.all_devices() if d["sensor_type"] == sensor_type.value]
    return {"sensor_type": sensor_type, "count": len(items), "items": items}