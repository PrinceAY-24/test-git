import time
from db import execute_change, fetch_one, get_connection, insert_many

ROWS = [(f"CODE-{i:05d}", f"Item {i}", i * 1.5) for i in range(200)]


def reset():
    execute_change("TRUNCATE bulk_test RESTART IDENTITY;")


def method_a():
    for code, label, amount in ROWS:
        execute_change(
            "INSERT INTO bulk_test (code, label, amount) VALUES (%s, %s, %s);",
            (code, label, amount),
        )


def method_b():
    conn = get_connection()
    try:
        cur = conn.cursor()
        for row in ROWS:
            cur.execute(
                "INSERT INTO bulk_test (code, label, amount) VALUES (%s, %s, %s);",
                row,
            )
        conn.commit()
    finally:
        conn.close()


def method_c():
    insert_many(
        "INSERT INTO bulk_test (code, label, amount) VALUES %s RETURNING id;",
        ROWS,
    )


tests = [
    ("A: one connection per row", method_a),
    ("B: one connection, loop  ", method_b),
    ("C: execute_values        ", method_c),
]

for name, method in tests:
    reset()
    start = time.perf_counter()
    method()
    elapsed = time.perf_counter() - start
    count = fetch_one("SELECT COUNT(*) FROM bulk_test;")[0]
    print(f"{name}: {elapsed:.2f} s, rows in table: {count}")