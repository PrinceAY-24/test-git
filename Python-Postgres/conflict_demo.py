from db import execute_change, insert_many

SQL = (
    "INSERT INTO bulk_test (code, label, amount) VALUES %s "
    "ON CONFLICT (code) DO NOTHING RETURNING id;"
)

execute_change("TRUNCATE bulk_test RESTART IDENTITY;")

first = [(f"K-{i}", f"Item {i}", i) for i in range(5)]
second = [(f"K-{i}", f"Item {i}", i) for i in range(2, 10)]

done = insert_many(SQL, first)
print("First batch inserted:", len(done))

done = insert_many(SQL, second)
print("Second batch inserted:", len(done), "| skipped:", len(second) - len(done))