import httpx

BASE = "http://127.0.0.1:8000"

# response = httpx.get(f"{BASE}/about")
# print(response.status_code)
# print(response.headers["content-type"])
# print(response.json())
# print(response.json()["supported_sensors"][0])


for path in ["/health", "/about"]:
    response = httpx.get(BASE + path)
    print(path, response.status_code, response.headers["content-type"])
    print(response.json())