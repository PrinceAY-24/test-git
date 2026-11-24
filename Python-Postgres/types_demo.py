from db import fetch_one_dict

row = fetch_one_dict(
    "SELECT s.first_name, s.enrolled_on, s.email, c.course_code, e.score "
    "FROM enrollments e "
    "JOIN students s ON s.student_id = e.student_id "
    "JOIN courses c ON c.course_id = e.course_id "
    "WHERE s.matric_no = %s AND c.course_code = %s;",
    ("CSC/2024/001", "PHY101"),
)

for key, value in row.items():
    print(key, "->", repr(value), "->", type(value).__name__)