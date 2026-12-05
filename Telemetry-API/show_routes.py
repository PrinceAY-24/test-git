from app.main import app

schema = app.openapi()

for path, operations in schema["paths"].items():
    methods = ", ".join(method.upper() for method in operations)
    print(f"{methods:<24} {path}")