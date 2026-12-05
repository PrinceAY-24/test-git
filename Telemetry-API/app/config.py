from app.enums import SensorType

APP_TITLE = "Device Telemetry API"
APP_DESCRIPTION = "Receives, stores and serves sensor status metrics."
APP_VERSION = "0.5.0"

# Plausible measuring range per sensor type, as (lowest, highest).
# These numbers are our own choice for this project, not a standard.
VALUE_LIMITS = {
    SensorType.temperature.value: (-90.0, 1500.0),   # degrees Celsius
    SensorType.humidity.value: (0.0, 100.0),         # percent relative humidity
    SensorType.vibration.value: (0.0, 1000.0),       # mm/s
    SensorType.pressure.value: (0.0, 10000.0),       # kPa
}

MAX_READINGS_PER_BATCH = 500




# Units each sensor type may report in. Our plausible ranges (VALUE_LIMITS)
# are in these units, so e.g. temperatures must arrive in degrees Celsius.
ALLOWED_UNITS = {
    SensorType.temperature.value: {"C"},
    SensorType.humidity.value: {"%"},
    SensorType.vibration.value: {"mm/s"},
    SensorType.pressure.value: {"kPa"},
}