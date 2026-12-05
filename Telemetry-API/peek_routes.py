from app.main import app

for item in app.routes:
    print(type(item).__name__, getattr(item, "path", "(no path attribute)"))