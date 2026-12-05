import sys

import httpx

BASE = "http://127.0.0.1:8000"

results = []


def check(label, condition, response=None):
    results.append(bool(condition))
    print("PASS" if condition else "FAIL", "-", label)
    if not condition and response is not None:
        print("      status:", response.status_code, "body:", response.text[:300])


def error_of(response):
    return response.json().get("error", {})


BOILER = {
    "name": "Boiler sensor",
    "location": "Plant A",
    "sensor_type": "temperature",
    "serial_number": "TS-0001",
}
PUMP = {
    "name": "Pump 1",
    "location": "Plant A",
    "sensor_type": "vibration",
    "serial_number": "VS-0002",
}

with httpx.Client(base_url=BASE) as client:
    # ----- setup -----
    r = client.post("/devices", json=BOILER)
    check("setup: create boiler (id 1)", r.status_code == 201 and r.json()["id"] == 1, r)
    r = client.post("/devices", json=PUMP)
    check("setup: create pump (id 2)", r.status_code == 201 and r.json()["id"] == 2, r)

    # ----- not found, routing errors -----
    r = client.get("/devices/99")
    e = error_of(r)
    check(
        "missing device -> 404 device_not_found",
        r.status_code == 404 and e.get("code") == "device_not_found" and e.get("status") == 404,
        r,
    )
    check("message names the id", "99" in e.get("message", ""), r)
    check(
        "request_id in the body equals the X-Request-ID header",
        bool(e.get("request_id")) and e.get("request_id") == r.headers.get("x-request-id"),
        r,
    )

    r = client.get("/no/such/route")
    check("unknown path -> 404 not_found", r.status_code == 404 and error_of(r).get("code") == "not_found", r)

    r = client.post("/health")
    check("wrong method -> 405 method_not_allowed", r.status_code == 405 and error_of(r).get("code") == "method_not_allowed", r)

    # ----- validation -----
    r = client.get("/devices/abc")
    e = error_of(r)
    check("bad id -> 422 validation_error", r.status_code == 422 and e.get("code") == "validation_error", r)
    check("details point at path.device_id", any(d["field"] == "path.device_id" for d in e.get("details", [])), r)

    r = client.post("/devices", json={"name": "ab", "location": "", "sensor_type": "gps"})
    fields = {d["field"] for d in error_of(r).get("details", [])}
    check("three bad fields reported at once", fields == {"body.name", "body.location", "body.sensor_type"}, r)

    r = client.post("/devices", content='{"name": ', headers={"Content-Type": "application/json"})
    check("broken JSON -> 422 validation_error", r.status_code == 422 and error_of(r).get("code") == "validation_error", r)

    # ----- conflicts -----
    r = client.post("/devices", json={**BOILER, "name": "boiler SENSOR", "serial_number": "TS-0099"})
    check("duplicate name, any capitalization -> 409 duplicate_name", r.status_code == 409 and error_of(r).get("code") == "duplicate_name", r)

    r = client.post("/devices", json={**BOILER, "name": "Another boiler"})
    check("duplicate serial -> 409 duplicate_serial", r.status_code == 409 and error_of(r).get("code") == "duplicate_serial", r)

    r = client.patch("/devices/2", json={"name": "BOILER sensor"})
    check("PATCH into an existing name -> 409", r.status_code == 409 and error_of(r).get("code") == "duplicate_name", r)

    r = client.patch("/devices/2", json={"status": "online"})
    check("PATCH that keeps its own name is fine -> 200", r.status_code == 200, r)

    # ----- readings -----
    r = client.post("/devices/1/readings", json={"value": 5000})
    check("implausible value -> 422 implausible_value", r.status_code == 422 and error_of(r).get("code") == "implausible_value", r)

    r = client.post("/devices/1/readings", json={"value": 40, "unit": "%"})
    check("wrong unit for the sensor -> 422 unit_mismatch", r.status_code == 422 and error_of(r).get("code") == "unit_mismatch", r)

    r = client.post("/devices/1/readings", json={"value": 40, "unit": "furlongs"})
    check("unknown unit -> 422 validation_error", r.status_code == 422 and error_of(r).get("code") == "validation_error", r)

    batch = {"readings": [{"value": 40}, {"value": 9999}, {"value": 41, "unit": "%"}, {"value": -500}]}
    r = client.post("/devices/1/readings/batch", json=batch)
    e = error_of(r)
    check(
        "batch with bad items -> 422 invalid_batch with 3 details",
        r.status_code == 422 and e.get("code") == "invalid_batch" and len(e.get("details", [])) == 3,
        r,
    )
    check(
        "batch details name the positions",
        [d["field"] for d in e.get("details", [])] == ["body.readings.1", "body.readings.2", "body.readings.3"],
        r,
    )

    r = client.get("/devices/1/readings")
    check("all of those rejected readings saved nothing", r.json()["count"] == 0, r)

    r = client.get("/devices/1/readings/latest")
    check("no readings yet -> 404 no_readings", r.status_code == 404 and error_of(r).get("code") == "no_readings", r)

    # ----- request ids -----
    r = client.get("/health", headers={"X-Request-ID": "my-trace-123"})
    check("a client-supplied request id is echoed back", r.headers.get("x-request-id") == "my-trace-123", r)

    r = client.get("/health", headers={"X-Request-ID": "bad id with spaces!"})
    check("an unsafe request id is replaced", r.headers.get("x-request-id") not in (None, "bad id with spaces!"), r)

passed = sum(results)
print(f"\n{passed} of {len(results)} checks passed")
sys.exit(0 if passed == len(results) else 1)