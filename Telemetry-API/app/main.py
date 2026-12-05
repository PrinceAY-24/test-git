from fastapi import FastAPI

from app.config import APP_DESCRIPTION, APP_TITLE, APP_VERSION
from app.routers import devices, readings, sensor_types, system

tags_metadata = [
    {"name": "system", "description": "Health check and information about the API."},
    {"name": "devices", "description": "Register and manage devices."},
    {"name": "readings", "description": "Send and query a device's sensor readings."},
    {"name": "sensor types", "description": "The supported kinds of sensor."},
]

app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    openapi_tags=tags_metadata,
)

app.include_router(system.router)
app.include_router(devices.router, prefix="/api/v1")
app.include_router(readings.router, prefix="/api/v1")
app.include_router(sensor_types.router, prefix="/api/v1")