from typing import Annotated

from fastapi import APIRouter, Query

from app import store
from app.config import ALLOWED_UNITS, VALUE_LIMITS
from app.dependencies import NOT_FOUND, ExistingDevice
from app.errors import (
    ImplausibleValue,
    InvalidBatch,
    InvalidDataError,
    NoReadings,
    UnitMismatch,
)
from app.schemas import (
    BatchResult,
    ReadingBatch,
    ReadingCreate,
    ReadingList,
    ReadingRead,
    ReadingStats,
)

router = APIRouter(
    prefix="/devices/{device_id}/readings",
    tags=["readings"],
    responses=NOT_FOUND,
)


def check_reading(device, value, unit):
    """Level-2 rules: they depend on which device the reading belongs to."""
    sensor_type = device["sensor_type"]

    allowed_units = ALLOWED_UNITS[sensor_type]
    if unit is not None and unit not in allowed_units:
        raise UnitMismatch(
            f"A {sensor_type} sensor reports in {', '.join(sorted(allowed_units))}, "
            f"not '{unit}'"
        )

    low, high = VALUE_LIMITS[sensor_type]
    if not low <= value <= high:
        raise ImplausibleValue(
            f"A {sensor_type} value must be between {low} and {high}, got {value}"
        )


@router.get("", response_model=ReadingList)
def list_readings(
    device: ExistingDevice,
    min_value: float | None = None,
    max_value: float | None = None,
    newest_first: bool = True,
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
):
    items = store.list_readings(
        device["id"],
        min_value=min_value,
        max_value=max_value,
        newest_first=newest_first,
        limit=limit,
    )
    return {"device_id": device["id"], "count": len(items), "items": items}


@router.post("", status_code=201, response_model=ReadingRead)
def add_reading(device: ExistingDevice, reading: ReadingCreate):
    check_reading(device, reading.value, reading.unit)
    return store.add_reading(
        device["id"], reading.value, reading.unit, reading.recorded_at
    )


@router.post("/batch", status_code=201, response_model=BatchResult)
def add_readings_batch(device: ExistingDevice, batch: ReadingBatch):
    problems = []
    for index, item in enumerate(batch.readings):
        try:
            check_reading(device, item.value, item.unit)
        except InvalidDataError as error:
            problems.append(
                {
                    "field": f"body.readings.{index}",
                    "message": error.message,
                    "type": error.code,
                }
            )

    if problems:
        raise InvalidBatch(
            f"{len(problems)} of {len(batch.readings)} readings were rejected; "
            "nothing was saved",
            details=problems,
        )

    accepted = store.add_readings(
        device["id"], [item.model_dump() for item in batch.readings]
    )
    return {"device_id": device["id"], "accepted": accepted}


# Fixed paths first, in case a "/{reading_id}" route is added later.
@router.get("/latest", response_model=ReadingRead)
def latest_reading(device: ExistingDevice):
    reading = store.latest_reading(device["id"])
    if reading is None:
        raise NoReadings(device["id"])
    return reading


@router.get("/stats", response_model=ReadingStats)
def reading_stats(device: ExistingDevice):
    return store.reading_stats(device["id"])