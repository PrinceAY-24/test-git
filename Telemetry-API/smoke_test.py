import sys

import httpx

BASE = "http://127.0.0.1:8000"

DEVICE = {
    "name": "Boiler sensor",
    "location": "Plant A",
    "sensor_type": "temperature",
}

results = []


def check(label, condition):
    results.append(bool(condition))
    print("PASS" if condition else "FAIL", "-", label)


with httpx.Client(base_url=BASE) as client:
    r = client.get("/health")
    check("GET /health -> 200 ok", r.status_code == 200 and r.json() == {"status": "ok"})

    r = client.post("/devices", json=DEVICE)
    check("POST /devices -> 201 with id 1", r.status_code == 201 and r.json()["id"] == 1)
    check("POST sets a Location header", r.headers.get("location", "").endswith("/devices/1"))

    r = client.post("/devices", json=DEVICE)
    check("duplicate name -> 409", r.status_code == 409)

    r = client.get("/devices/1")
    check("GET /devices/1 -> 200", r.status_code == 200 and r.json()["name"] == "Boiler sensor")

    check("GET /devices/99 -> 404", client.get("/devices/99").status_code == 404)
    check("GET /devices/abc -> 422", client.get("/devices/abc").status_code == 422)

    r = client.get("/devices/summary")
    check("GET /devices/summary -> total 1", r.status_code == 200 and r.json()["total"] == 1)

    r = client.patch("/devices/1", json={"status": "maintenance"})
    check("PATCH status -> maintenance", r.status_code == 200 and r.json()["status"] == "maintenance")

    r = client.post("/devices/1/readings", json={"value": 41.5})
    check("POST reading -> 201", r.status_code == 201 and r.json()["value"] == 41.5)

    r = client.get("/devices/1/readings")
    check("GET readings -> count 1", r.status_code == 200 and r.json()["count"] == 1)

    r = client.get("/devices", params={"status": "maintenance"})
    check("filter status=maintenance -> total 1", r.status_code == 200 and r.json()["total"] == 1)

    check("limit=0 -> 422", client.get("/devices", params={"limit": 0}).status_code == 422)

    check("DELETE -> 204", client.delete("/devices/1").status_code == 204)
    check("GET after delete -> 404", client.get("/devices/1").status_code == 404)

passed = sum(results)
print(f"\n{passed} of {len(results)} checks passed")
sys.exit(0 if passed == len(results) else 1)