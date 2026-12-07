import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import database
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
    {"name": "system", "description": "Health checks and information about the API."},
    {"name": "devices", "description": "Register and manage devices."},
    {"name": "readings", "description": "Send and query a device's sensor readings."},
    {"name": "sensor types", "description": "The supported kinds of sensor."},
]

COMMON_ERRORS = {
    422: {"model": ErrorResponse, "description": "The request data is invalid"},
    500: {"model": ErrorResponse, "description": "Unexpected server error"},
    503: {"model": ErrorResponse, "description": "The database is unavailable or busy"},
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_pool()
    try:
        yield
    finally:
        database.close_pool()


app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    openapi_tags=tags_metadata,
    lifespan=lifespan,
)

app.middleware("http")(add_request_id)
register_error_handlers(app)

app.include_router(system.router)
app.include_router(devices.router, responses=COMMON_ERRORS)
app.include_router(readings.router, responses=COMMON_ERRORS)
app.include_router(sensor_types.router, responses=COMMON_ERRORS)