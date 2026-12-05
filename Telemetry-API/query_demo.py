import httpx

BASE = "http://127.0.0.1:8000"


def show_devices(client, label, params):
    r = client.get("/devices", params=params)
    if r.status_code != 200:
        print(f"{label}: HTTP {r.status_code} -> {r.json()['detail'][0]['msg']}")
        return
    body = r.json()
    names = [d["name"] for d in body["items"]]
    print(f"{label}: total={body['total']} count={body['count']} {names}")


def show_readings(client, label, path, params=None):
    r = client.get(path, params=params)
    if r.status_code != 200:
        detail = r.json()["detail"]
        message = detail if isinstance(detail, str) else detail[0]["msg"]
        print(f"{label}: HTTP {r.status_code} -> {message}")
        return
    values = [item["value"] for item in r.json()["items"]]
    print(f"{label}: {values}")


with httpx.Client(base_url=BASE) as client:
    show_devices(client, "all", None)
    show_devices(client, "online", {"status": "online"})
    show_devices(client, "vibration at plant b", {"sensor_type": "vibration", "location": "plant b"})
    show_devices(client, "search pump", {"search": "pump"})
    show_devices(client, "name desc top 3", {"sort_by": "name", "order": "desc", "limit": 3})
    show_devices(client, "page 2 of size 2", {"limit": 2, "offset": 2})
    show_devices(client, "limit=0", {"limit": 0})
    show_devices(client, "limit=1000", {"limit": 1000})
    show_devices(client, "status=broken", {"status": "broken"})

    print()
    show_readings(client, "newest first", "/devices/1/readings")
    show_readings(client, "min_value=44", "/devices/1/readings", {"min_value": 44})
    show_readings(client, "oldest first, 2", "/devices/1/readings", {"newest_first": False, "limit": 2})
    show_readings(client, "device 2", "/devices/2/readings")
    show_readings(client, "device 99", "/devices/99/readings")
    show_readings(client, "newest_first=maybe", "/devices/1/readings", {"newest_first": "maybe"})