from db import get_connection

conn = get_connection()
cur = conn.cursor()

cur.execute("INSERT INTO departments (name) VALUES (%s);", ("Rollback Demo",))
conn.rollback()

cur.execute("SELECT COUNT(*) FROM departments WHERE name = %s;", ("Rollback Demo",))
print(cur.fetchone())

cur.close()
conn.close()