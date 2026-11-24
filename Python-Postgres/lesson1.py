import os
import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="grade_tracker",
    user="postgres",
    password=os.environ["PGPASSWORD"],
)

cur = conn.cursor()

cur.execute("SELECT course_code, title, credit_units FROM courses ORDER BY course_code;")
for code, title, units in cur.fetchall():
    print(f"{code}: {title} ({units} units)")

cur.close()
conn.close()