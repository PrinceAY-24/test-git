from typing import Annotated

from fastapi import Depends, HTTPException, Path

from app import store

DeviceId = Annotated[int, Path(gt=0, description="The device's numeric id")]

NOT_FOUND = {404: {"description": "Device not found"}}


def get_device_or_404(device_id: DeviceId):
    device = store.get_device(device_id)
    if device is None:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    return device


ExistingDevice = Annotated[dict, Depends(get_device_or_404)]