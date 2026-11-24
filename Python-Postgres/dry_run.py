from db import get_connection

conn = get_connection()
cur = conn.cursor()

cur.execute(
    "UPDATE courses SET credit_units = credit_units + 1 WHERE course_code LIKE %s;",
    ("MTH%",),
)
print("This would change:", cur.rowcount, "row(s)")

conn.rollback()
cur.close()
conn.close()
print("Rolled back, so nothing was changed.")