from db import get_connection

conn = get_connection()
cur = conn.cursor()

cur.execute("INSERT INTO departments (name) VALUES ('Save Demo');")
print("Insert sent. Rows affected:", cur.rowcount)

conn.commit()

cur.close()
conn.close()
print("Closed WITHOUT saving.")