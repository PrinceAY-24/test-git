from app.main import app

for route in app.routes:
    methods = ",".join(sorted(getattr(route, "methods", None) or []))
    print(f"{methods:<12} {route.path}")