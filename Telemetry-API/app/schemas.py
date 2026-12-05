from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.config import MAX_READINGS_PER_BATCH
from app.enums import DeviceStatus, SensorType

# ----- Reusable constrained types: one definition, many uses -----
DeviceName = Annotated[str, Field(min_length=3, max_length=50, examples=["Boiler sensor"])]
Location = Annotated[str, Field(min_length=1, max_length=50, examples=["Plant A"])]
SerialNumber = Annotated[
    str,
    Field(
        pattern=r"^[A-Z]{2}-\d{4}$",
        examples=["TS-0042"],
        description="Two capital letters, a hyphen, then four digits",
    ),
]
Unit = Literal["C", "F", "%", "mm/s", "kPa"]


# ----- Devices: input -----
class DeviceCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "name": "Boiler sensor",
                    "location": "Plant A",
                    "sensor_type": "temperature",
                    "serial_number": "TS-0042",
                }
            ]
        },
    )

    name: DeviceName
    location: Location
    sensor_type: SensorType
    status: DeviceStatus = DeviceStatus.offline
    serial_number: SerialNumber | None = None


class DevicePatch(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: DeviceName | None = None
    location: Location | None = None
    sensor_type: SensorType | None = None
    status: DeviceStatus | None = None
    serial_number: SerialNumber | None = None

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set:
            raise ValueError("Provide at least one field to change")

        for field_name in ("name", "location", "sensor_type", "status"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(
                    f"'{field_name}' cannot be null; leave it out to keep the current value"
                )
        return self


# ----- Devices: output -----
class DeviceRead(BaseModel):
    id: int
    name: str
    location: str
    sensor_type: SensorType
    status: DeviceStatus
    serial_number: str | None = None


class DeviceList(BaseModel):
    total: int
    limit: int
    offset: int
    count: int
    items: list[DeviceRead]


class DeviceSummary(BaseModel):
    total: int
    by_status: dict[str, int]


class SensorTypeDevices(BaseModel):
    sensor_type: SensorType
    count: int
    items: list[DeviceRead]


# ----- Readings: input -----
class ReadingCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={
            "examples": [{"value": 41.5, "unit": "C", "recorded_at": "2026-12-04T10:15:00Z"}]
        },
    )

    value: Annotated[float, Field(allow_inf_nan=False, description="The measured value")]
    unit: Unit | None = None
    recorded_at: AwareDatetime | None = Field(
        default=None,
        description="When the device took the measurement (needs a time zone). "
        "Defaults to the time the server received it.",
    )

    @field_validator("recorded_at")
    @classmethod
    def not_in_the_future(cls, value):
        if value is not None and value > datetime.now(timezone.utc) + timedelta(minutes=5):
            raise ValueError("recorded_at cannot be in the future")
        return value


class ReadingBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    readings: Annotated[
        list[ReadingCreate],
        Field(min_length=1, max_length=MAX_READINGS_PER_BATCH),
    ]


# ----- Readings: output -----
class ReadingRead(BaseModel):
    id: int
    device_id: int
    value: float
    unit: str | None = None
    recorded_at: datetime
    received_at: datetime


class ReadingList(BaseModel):
    device_id: int
    count: int
    items: list[ReadingRead]


class ReadingStats(BaseModel):
    count: int
    min: float | None
    max: float | None
    average: float | None


class BatchResult(BaseModel):
    device_id: int
    accepted: int


# ----- Errors (the one shape every error uses) -----
class ErrorDetail(BaseModel):
    field: str | None = None
    message: str
    type: str | None = None


class ErrorBody(BaseModel):
    code: str
    message: str
    status: int
    request_id: str | None = None
    details: list[ErrorDetail] | None = None


class ErrorResponse(BaseModel):
    error: ErrorBody