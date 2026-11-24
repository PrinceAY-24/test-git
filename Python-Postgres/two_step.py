import psycopg2
from db import get_connection

course_id = 4

conn = get_connection()
cur = conn.cursor()

try:
    cur.execute(
        "INSERT INTO students (matric_no, first_name, last_name) "
        "VALUES (%s, %s, %s) RETURNING student_id;",
        ("CSC/2024/031", "Amaka", "Nwosu"),
    )
    student_id = cur.fetchone()[0]

    cur.execute(
        "INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s);",
        (student_id, course_id),
    )

    conn.commit()
    print("Saved both steps.")

except psycopg2.Error as e:
    conn.rollback()
    print("Something failed, so NOTHING was saved.")
    print("Reason:", e)

finally:
    cur.close()
    conn.close()