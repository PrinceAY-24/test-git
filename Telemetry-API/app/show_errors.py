import json

import httpx

BASE = "http://127.0.0.1:8000"

REQUESTS = [
    ("missing device", "GET", "/devices/99", None),
    ("unknown route", "GET", "/no/such/route", None),
    ("wrong method", "POST", "/health", None),
    ("bad id", "GET", "/devices/abc", None),
    ("three bad fields", "POST", "/devices", {"name": "ab", "location": "", "sensor_type": "gps"}),
]

with httpx.Client(base_url=BASE) as client:
    for label, method, path, body in REQUESTS:
        response = client.request(method, path, json=body)
        print(f"=== {label}: {method} {path} -> {response.status_code}")
        wanted = ("x-request-id", "allow", "retry-after")
        print("headers:", {k: v for k, v in response.headers.items() if k in wanted})
        print(json.dumps(response.json(), indent=2))
        print()