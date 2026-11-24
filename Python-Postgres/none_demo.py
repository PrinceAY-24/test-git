from db import fetch_one_dict

sql = (
    "SELECT e.score FROM enrollments e "
    "JOIN students s ON s.student_id = e.student_id "
    "JOIN courses c ON c.course_id = e.course_id "
    "WHERE s.matric_no = %s AND c.course_code = %s;"
)

row = fetch_one_dict(sql, ("PHY/2024/006", "CSC101"))

if row is None:
    print("No such enrollment")
elif row["score"] is None:
    print("Not graded yet")
else:
    print("Score:", row["score"])

row = fetch_one_dict(sql, ("PHY/2024/006", "MTH101"))
if row is None:
    print("No such enrollment")