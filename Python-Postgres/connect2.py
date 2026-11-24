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
cur.execute("SELECT current_database();")
row = cur.fetchone()
print(row[0])

cur.close()
conn.close()