import logging

from fastapi import FastAPI

from app.config import APP_DESCRIPTION, APP_TITLE, APP_VERSION
from app.error_handlers import register_error_handlers
from app.middleware import add_request_id
from app.routers import devices, readings, sensor_types, system
from app.schemas import ErrorResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)

tags_metadata = [
    {"name": "system", "description": "Health check and information about the API."},
    {"name": "devices", "description": "Register and manage devices."},
    {"name": "readings", "description": "Send and query a device's sensor readings."},
    {"name": "sensor types", "description": "The supported kinds of sensor."},
]

# Documented on every route that takes input, so /docs shows our real error shape.
COMMON_ERRORS = {
    422: {"model": ErrorResponse, "description": "The request data is invalid"},
    500: {"model": ErrorResponse, "description": "Unexpected server error"},
}

app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    openapi_tags=tags_metadata,
)

app.middleware("http")(add_request_id)
register_error_handlers(app)

app.include_router(system.router)
app.include_router(devices.router, responses=COMMON_ERRORS)
app.include_router(readings.router, responses=COMMON_ERRORS)
app.include_router(sensor_types.router, responses=COMMON_ERRORS)