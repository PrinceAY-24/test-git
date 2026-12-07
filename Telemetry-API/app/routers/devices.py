from typing import Annotated

from fastapi import APIRouter, Query, Request, Response

from app import store
from app.dependencies import CONFLICT, NOT_FOUND, ExistingDevice
from app.enums import DeviceStatus, SensorType, SortField, SortOrder
from app.schemas import (
    DeviceCreate,
    DeviceList,
    DevicePatch,
    DeviceRead,
    DeviceSummary,
)

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("", response_model=DeviceList)
def list_devices(
    status: Annotated[list[DeviceStatus] | None, Query()] = None,
    sensor_type: SensorType | None = None,
    location: Annotated[str | None, Query(min_length=1, max_length=50)] = None,
    search: Annotated[
        str | None,
        Query(min_length=2, max_length=50, description="Text to look for in the device name"),
    ] = None,
    name_prefix: Annotated[str | None, Query(min_length=1, max_length=50)] = None,
    sort_by: SortField = SortField.id,
    order: SortOrder = SortOrder.asc,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    items, total = store.search_devices(
        statuses=[s.value for s in status] if status else None,
        sensor_type=sensor_type.value if sensor_type is not None else None,
        location=location,
        search=search,
        name_prefix=name_prefix,
        sort_by=sort_by.value,
        descending=(order == SortOrder.desc),
        limit=limit,
        offset=offset,
    )
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "count": len(items),
        "items": items,
    }


# Fixed paths must come BEFORE "/{device_id}".
@router.get("/summary", response_model=DeviceSummary)
def devices_summary():
    return store.devices_summary()

@router.get("/{device_id}", response_model=DeviceRead, responses=NOT_FOUND)
def get_device(device: ExistingDevice):
    return device


@router.post("", status_code=201, response_model=DeviceRead, responses=CONFLICT)
def create_device(device: DeviceCreate, request: Request, response: Response):
    new_device = store.create_device(device.model_dump(mode="json"))
    response.headers["Location"] = str(
        request.url_for("get_device", device_id=new_device["id"])
    )
    return new_device


@router.put(
    "/{device_id}",
    response_model=DeviceRead,
    responses={**NOT_FOUND, **CONFLICT},
)
def replace_device(device: ExistingDevice, new_data: DeviceCreate):
    return store.replace_device(device["id"], new_data.model_dump(mode="json"))


@router.patch(
    "/{device_id}",
    response_model=DeviceRead,
    responses={**NOT_FOUND, **CONFLICT},
)
def update_device(device: ExistingDevice, changes: DevicePatch):
    return store.update_device(
        device["id"], changes.model_dump(mode="json", exclude_unset=True)
    )


@router.delete("/{device_id}", status_code=204, responses=NOT_FOUND)
def delete_device(device: ExistingDevice):
    store.delete_device(device["id"])
    return Response(status_code=204)


@router.post("/{device_id}/heartbeat", response_model=DeviceRead, responses=NOT_FOUND)
def heartbeat(device: ExistingDevice):
    return store.update_device(device["id"], {"status": DeviceStatus.online.value})