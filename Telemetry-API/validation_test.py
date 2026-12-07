import sys

import httpx

BASE = "http://127.0.0.1:8000"

GOOD = {"name": "Boiler sensor", "location": "Plant A", "sensor_type": "temperature"}
PUMP = {
    "name": "Pump 1",
    "location": "Plant A",
    "sensor_type": "vibration",
    "serial_number": "TS-0042",
}

# label, method, path, JSON body, expected status
CASES = [
    ("valid device", "POST", "/devices", GOOD, 201),
    ("duplicate name", "POST", "/devices", GOOD, 409),
    ("name too short", "POST", "/devices", {**GOOD, "name": "ab"}, 422),
    ("name only spaces", "POST", "/devices", {**GOOD, "name": "     "}, 422),
    ("name too long", "POST", "/devices", {**GOOD, "name": "x" * 51}, 422),
    ("missing location", "POST", "/devices", {"name": "No place", "sensor_type": "humidity"}, 422),
    ("unknown sensor type", "POST", "/devices", {**GOOD, "name": "Gps one", "sensor_type": "gps"}, 422),
    ("unknown field (typo)", "POST", "/devices", {**GOOD, "name": "Typo one", "statuss": "online"}, 422),
    ("name has wrong type", "POST", "/devices", {**GOOD, "name": 123}, 422),
    ("bad serial pattern", "POST", "/devices", {**GOOD, "name": "Serial one", "serial_number": "ts-42"}, 422),
    ("device with serial", "POST", "/devices", PUMP, 201),
    ("patch with empty body", "PATCH", "/devices/{pump_id}", {}, 422),
    ("patch name to null", "PATCH", "/devices/{pump_id}", {"name": None}, 422),
    ("patch serial to null (clears it)", "PATCH", "/devices/{pump_id}", {"serial_number": None}, 200),
    ("patch rename into existing name", "PATCH", "/devices/{pump_id}", {"name": "Boiler sensor"}, 409),
    ("patch bad status", "PATCH", "/devices/{pump_id}", {"status": "broken"}, 422),
    ("valid reading", "POST", "/devices/1/readings", {"value": 41.5}, 201),
    ("reading as numeric string", "POST", "/devices/1/readings", {"value": "41.5"}, 201),
    ("reading not a number", "POST", "/devices/1/readings", {"value": "hot"}, 422),
    ("reading outside plausible range", "POST", "/devices/1/readings", {"value": 5000}, 422),
    ("timestamp without a time zone", "POST", "/devices/1/readings",
     {"value": 40, "recorded_at": "2026-12-04T10:15:00"}, 422),
    ("timestamp in the future", "POST", "/devices/1/readings",
     {"value": 40, "recorded_at": "2099-01-01T00:00:00Z"}, 422),
    ("timestamp in the past", "POST", "/devices/1/readings",
     {"value": 40, "unit": "C", "recorded_at": "2026-01-01T00:00:00Z"}, 201),
    ("valid batch", "POST", "/devices/1/readings/batch",
     {"readings": [{"value": 40}, {"value": 41}, {"value": 42}]}, 201),
    ("empty batch", "POST", "/devices/1/readings/batch", {"readings": []}, 422),
    ("batch with a bad item", "POST", "/devices/1/readings/batch",
     {"readings": [{"value": 40}, {"value": "hot"}]}, 422),
    ("batch with an implausible item", "POST", "/devices/1/readings/batch",
     {"readings": [{"value": 40}, {"value": 9999}]}, 422),
]

results = []


def describe(response):
    if response.status_code != 422:
        return ""
    error = response.json()["error"]
    details = error.get("details")
    if details:
        first = details[0]
        return f"{first['field']}: {first['message']}"
    return error["message"]


state = {}

with httpx.Client(base_url=BASE) as client:
    for label, method, path, body, expected in CASES:
        path = path.format(**state)
        response = client.request(method, path, json=body)
        if label == "device with serial" and response.status_code == 201:
            state["pump_id"] = response.json()["id"]
        ok = response.status_code == expected
        results.append(ok)
        print("PASS" if ok else "FAIL", "-", label, f"(got {response.status_code}, expected {expected})")
        note = describe(response)
        if note:
            print("      ->", note)
        if not ok:
            print("      body:", response.text[:200])

    # response = client.get("/devices/1/readings")
    # count = response.json()["count"]
    # ok = count == 6
    # results.append(ok)
    # print("PASS" if ok else "FAIL", "-", f"rejected batches saved nothing (readings stored: {count}, expected 6)")

passed = sum(results)
print(f"\n{passed} of {len(results)} checks passed")
sys.exit(0 if passed == len(results) else 1)