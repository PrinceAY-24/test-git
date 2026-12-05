from pydantic import BaseModel

from app.enums import DeviceStatus, SensorType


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