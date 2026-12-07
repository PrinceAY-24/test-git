import os
import sys

import psycopg2

from app.database import connection_settings

if os.getenv("ALLOW_DB_RESET", "").lower() != "true":
    print("Refusing to reset: set ALLOW_DB_RESET=true in .env (development only).")
    sys.exit(1)

settings = connection_settings()
print(f"Emptying all tables in database '{settings['dbname']}'...")

conn = psycopg2.connect(**settings)
try:
    with conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE readings, devices RESTART IDENTITY;")
finally:
    conn.close()

print("Done. Ids start again from 1.")