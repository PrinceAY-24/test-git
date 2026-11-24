import time
from db import execute_change, insert_many

execute_change("TRUNCATE bulk_test RESTART IDENTITY;")

rows = [(f"BIG-{i:06d}", f"Item {i}", i * 0.5) for i in range(20000)]

start = time.perf_counter()
returned = insert_many(
    "INSERT INTO bulk_test (code, label, amount) VALUES %s RETURNING id;",
    rows,
)
elapsed = time.perf_counter() - start

print(f"Inserted {len(returned)} rows in {elapsed:.2f} s")