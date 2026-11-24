from db import fetch_all

rows = fetch_all(
    "SELECT student_id, matric_no, first_name, last_name, email, enrolled_on "
    "FROM students ORDER BY student_id LIMIT 2;"
)
print(rows)
print(rows[0][4])