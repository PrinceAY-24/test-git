from fastapi import APIRouter

from app.config import APP_TITLE, APP_VERSION
from app.enums import SensorType
from app import store

router = APIRouter(tags=["system"])


@router.get("/")
def read_root():
    return {"message": "Hello from the Device Telemetry API"}


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/health/ready")
def ready():
    store.ping()
    return {"status": "ready", "database": "ok"}


@router.get("/about")
def about():
    return {
        "name": APP_TITLE,
        "version": APP_VERSION,
        "supported_sensors": [s.value for s in SensorType],
        "accepts_json": True,
    }