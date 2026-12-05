class AppError(Exception):
    """Base class for every error this API raises on purpose.

    It says WHAT went wrong. It knows nothing about HTTP: the translation
    to status codes and JSON lives in error_handlers.py.
    """

    code = "app_error"

    def __init__(self, message, *, details=None, headers=None):
        super().__init__(message)
        self.message = message
        self.details = details
        self.headers = headers


# ----- Categories: the handlers map each one to a status code -----
class NotFoundError(AppError):
    code = "not_found"


class ConflictError(AppError):
    code = "conflict"


class InvalidDataError(AppError):
    code = "invalid_data"


class UnavailableError(AppError):
    code = "service_unavailable"


# ----- Specific errors -----
class DeviceNotFound(NotFoundError):
    code = "device_not_found"

    def __init__(self, device_id):
        super().__init__(f"Device {device_id} not found")
        self.device_id = device_id


class NoReadings(NotFoundError):
    code = "no_readings"

    def __init__(self, device_id):
        super().__init__(f"Device {device_id} has no readings yet")
        self.device_id = device_id


class DuplicateName(ConflictError):
    code = "duplicate_name"

    def __init__(self, name):
        super().__init__(f"A device named '{name}' already exists")
        self.name = name


class DuplicateSerial(ConflictError):
    code = "duplicate_serial"

    def __init__(self, serial_number):
        super().__init__(f"Serial number '{serial_number}' is already registered")
        self.serial_number = serial_number


class ImplausibleValue(InvalidDataError):
    code = "implausible_value"


class UnitMismatch(InvalidDataError):
    code = "unit_mismatch"


class InvalidBatch(InvalidDataError):
    code = "invalid_batch"