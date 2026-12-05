import httpx

BASE = "http://127.0.0.1:8000"

DEVICES = [
    {"name": "Boiler sensor", "location": "Plant A", "sensor_type": "temperature", "status": "online"},
    {"name": "Cooling pump A", "location": "Plant A", "sensor_type": "vibration", "status": "online"},
    {"name": "Cooling pump B", "location": "Plant B", "sensor_type": "vibration", "status": "maintenance"},
    {"name": "Warehouse humidity 1", "location": "Warehouse", "sensor_type": "humidity", "status": "online"},
    {"name": "Warehouse humidity 2", "location": "Warehouse", "sensor_type": "humidity", "status": "offline"},
    {"name": "Pipe pressure gauge", "location": "Plant B", "sensor_type": "pressure", "status": "offline"},
]

with httpx.Client(base_url=BASE) as client:
    for device in DEVICES:
        r = client.post("/devices", json=device)
        print(r.status_code, device["name"])

    for value in [41.5, 42.0, 43.2, 47.9, 44.1, 45.0]:
        r = client.post("/devices/1/readings", json={"value": value})
        print(r.status_code, r.json()["id"], r.json()["value"])