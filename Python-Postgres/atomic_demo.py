import psycopg2
from db import execute_change, fetch_one, insert_many

execute_change("TRUNCATE bulk_test RESTART IDENTITY;")

rows = [
    ("A-1", "Alpha", 1.0),
    ("A-2", "Beta", 2.0),
    ("A-3", None, 3.0),
    ("A-4", "Delta", 4.0),
]

try:
    insert_many(
        "INSERT INTO bulk_test (code, label, amount) VALUES %s RETURNING id;",
        rows,
    )
except psycopg2.Error as e:
    print("Batch failed:", type(e).__name__)

print("Rows in table:", fetch_one("SELECT COUNT(*) FROM bulk_test;")[0])