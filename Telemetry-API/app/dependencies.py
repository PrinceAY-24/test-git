from typing import Annotated

from fastapi import Depends, Path, Query

from app import store
from app.errors import DeviceNotFound
from app.schemas import ErrorResponse

DeviceId = Annotated[int, Path(gt=0, description="The device's numeric id")]

NOT_FOUND = {404: {"model": ErrorResponse, "description": "Device not found"}}
CONFLICT = {409: {"model": ErrorResponse, "description": "A unique value is already in use"}}


def get_device_or_404(device_id: DeviceId):
    device = store.get_device(device_id)
    if device is None:
        raise DeviceNotFound(device_id)
    return device


ExistingDevice = Annotated[dict, Depends(get_device_or_404)]


def pagination(
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return {"limit": limit, "offset": offset}

Pagination = Annotated[dict, Depends(pagination)]