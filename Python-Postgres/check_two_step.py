from db import fetch_one

students = fetch_one(
    "SELECT COUNT(*) FROM students WHERE matric_no = %s;",
    ("CSC/2024/031",),
)
enrollments = fetch_one(
    "SELECT COUNT(*) FROM enrollments e "
    "JOIN students s ON s.student_id = e.student_id "
    "WHERE s.matric_no = %s;",
    ("CSC/2024/031",),
)
print("Students:", students[0], "| Enrollments:", enrollments[0])