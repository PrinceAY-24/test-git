import os
import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="grade_tracker",
    user="postgres",
    password=os.environ["PGPASSWORD"],
)
print("Connected!")

conn.close()
print("Closed.")