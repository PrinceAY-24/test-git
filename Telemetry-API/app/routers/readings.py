from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app import store
from app.dependencies import ExistingDevice
from app.schemas import ReadingCreate

router = APIRouter(
    prefix="/devices/{device_id}/readings",
    tags=["readings"],
    responses={404: {"description": "Device not found"}},
)


@router.post("", status_code=201)
def add_reading(device: ExistingDevice, reading: ReadingCreate):
    return store.add_reading(device["id"], reading.value)


@router.get("")
def list_readings(
    device: ExistingDevice,
    min_value: float | None = None,
    max_value: float | None = None,
    newest_first: bool = True,
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
):
    items = store.readings_for(device["id"])

    if min_value is not None:
        items = [r for r in items if r["value"] >= min_value]
    if max_value is not None:
        items = [r for r in items if r["value"] <= max_value]
    if newest_first:
        items.reverse()

    page = items[:limit]
    return {"device_id": device["id"], "count": len(page), "items": page}


# Fixed paths first, in case a "/{reading_id}" route is added later.
@router.get("/latest")
def latest_reading(device: ExistingDevice):
    items = store.readings_for(device["id"])
    if not items:
        raise HTTPException(status_code=404, detail="No readings yet")
    return items[-1]


@router.get("/stats")
def reading_stats(device: ExistingDevice):
    values = [r["value"] for r in store.readings_for(device["id"])]
    if not values:
        return {"count": 0, "min": None, "max": None, "average": None}
    return {
        "count": len(values),
        "min": min(values),
        "max": max(values),
        "average": round(sum(values) / len(values), 2),
    }