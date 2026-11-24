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
cur.execute("SELECT first_name, last_name FROM students ORDER BY student_id LIMIT 3;")
rows = cur.fetchall()
print(rows)

for first, last in rows:
    print(first, last)

cur.close()
conn.close()