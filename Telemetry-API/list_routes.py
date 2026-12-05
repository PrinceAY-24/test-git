import httpx

schema = httpx.get("http://127.0.0.1:8000/openapi.json").json()

for path in sorted(schema["paths"]):
    methods = ", ".join(sorted(m.upper() for m in schema["paths"][path]))
    print(f"{methods:<24} {path}")