from fastapi import FastAPI

app = FastAPI(
    title="Device Telemetry API",
    description="Receives, stores and serves sensor status metrics.",
    version="0.1.0",
)

SUPPORTED_SENSORS = ["temperature", "humidity", "vibration", "pressure"]


@app.get("/")
def read_root():
    return {"message": "Hello from the Device Telemetry API"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/about")
def about():
    return {
        "name": "Device Telemetry API",
        "version": "0.1.0",
        "supported_sensors": SUPPORTED_SENSORS,
        "accepts_json": True,
    }