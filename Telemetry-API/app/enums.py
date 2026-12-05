from enum import Enum


class SensorType(str, Enum):
    temperature = "temperature"
    humidity = "humidity"
    vibration = "vibration"
    pressure = "pressure"


class DeviceStatus(str, Enum):
    online = "online"
    offline = "offline"
    maintenance = "maintenance"


class SortField(str, Enum):
    id = "id"
    name = "name"
    location = "location"
    status = "status"


class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"