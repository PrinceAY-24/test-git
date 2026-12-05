import httpx

BASE = "http://127.0.0.1:8000"

with httpx.Client(base_url=BASE) as client:
    r = client.post(
        "/devices",
        json={"name": "Boiler sensor", "location": "Plant A", "sensor_type": "temperature"},
    )
    print("POST", r.status_code, r.headers.get("location"), r.json())
    device_id = r.json()["id"]

    r = client.get(f"/devices/{device_id}")
    print("GET one", r.status_code, r.json())

    # r = client.get("/devices")
    # print("GET list", r.status_code, r.json()["count"])

    # r = client.put(
    #     f"/devices/{device_id}",
    #     json={
    #         "name": "Boiler sensor 2",
    #         "location": "Plant B",
    #         "sensor_type": "temperature",
    #         "status": "online",
    #     },
    # )
    # print("PUT", r.status_code, r.json())

    r = client.patch(f"/devices/{device_id}", json={"status": "online"})
    print("PATCH", r.status_code, r.json())

    # r = client.delete(f"/devices/{device_id}")
    # print("DELETE", r.status_code, repr(r.text))

    # r = client.get(f"/devices/{device_id}")
    # print("GET after delete", r.status_code, r.json())