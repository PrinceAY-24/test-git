from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request, Response

from app import store
from app.dependencies import NOT_FOUND, ExistingDevice
from app.enums import DeviceStatus, SensorType, SortField, SortOrder
from app.schemas import DeviceCreate, DevicePatch

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("")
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
    items = store.all_devices()

    if status:
        wanted = [s.value for s in status]
        items = [d for d in items if d["status"] in wanted]
    if sensor_type is not None:
        items = [d for d in items if d["sensor_type"] == sensor_type.value]
    if location is not None:
        items = [d for d in items if d["location"].lower() == location.lower()]
    if search is not None:
        needle = search.lower()
        items = [d for d in items if needle in d["name"].lower()]
    if name_prefix is not None:
        prefix = name_prefix.lower()
        items = [d for d in items if d["name"].lower().startswith(prefix)]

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


# Fixed paths must come BEFORE "/{device_id}".
@router.get("/summary")
def devices_summary():
    by_status = {}
    for device in store.all_devices():
        by_status[device["status"]] = by_status.get(device["status"], 0) + 1
    return {"total": len(store.all_devices()), "by_status": by_status}


@router.get("/{device_id}", responses=NOT_FOUND)
def get_device(device: ExistingDevice):
    return device


@router.post("", status_code=201)
def create_device(device: DeviceCreate, request: Request, response: Response):
    data = device.model_dump(mode="json")
    if store.name_exists(data["name"]):
        raise HTTPException(
            status_code=409,
            detail=f"A device named '{data['name']}' already exists",
        )

    new_device = store.create_device(data)
    response.headers["Location"] = str(
        request.url_for("get_device", device_id=new_device["id"])
    )
    return new_device


@router.put("/{device_id}", responses=NOT_FOUND)
def replace_device(device: ExistingDevice, new_data: DeviceCreate):
    return store.replace_device(device["id"], new_data.model_dump(mode="json"))


@router.patch("/{device_id}", responses=NOT_FOUND)
def update_device(device: ExistingDevice, changes: DevicePatch):
    updates = changes.model_dump(mode="json", exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    return store.update_device(device["id"], updates)


@router.delete("/{device_id}", status_code=204, responses=NOT_FOUND)
def delete_device(device: ExistingDevice):
    store.delete_device(device["id"])
    return Response(status_code=204)


@router.post("/{device_id}/heartbeat", responses=NOT_FOUND)
def heartbeat(device: ExistingDevice):
    return store.update_device(device["id"], {"status": DeviceStatus.online.value})