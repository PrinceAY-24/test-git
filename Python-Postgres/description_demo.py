from db import get_connection

conn = get_connection()
cur = conn.cursor()
cur.execute("SELECT first_name, last_name, email FROM students ORDER BY student_id LIMIT 2;")

columns = [col[0] for col in cur.description]
print(columns)

rows = cur.fetchall()
print(rows)

students = [dict(zip(columns, row)) for row in rows]
print(students[0]["first_name"])      # Ada

cur.close()
conn.close()