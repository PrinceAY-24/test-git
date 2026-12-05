import httpx

BASE = "http://127.0.0.1:8000"

paths = [
    "/devices/1",
    "/devices/0",
    "/devices/abc",
    "/devices/99",
    "/devices/summary",
    "/sensor-types/vibration/devices",
    "/sensor-types/gps/devices",
]

with httpx.Client(base_url=BASE) as client:
    for path in paths:
        r = client.get(path)
        body = r.json()
        if r.status_code == 422:
            print(f"{path} -> 422 {body['detail'][0]['msg']}")
        else:
            print(f"{path} -> {r.status_code} {body}")