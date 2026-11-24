from db import execute_returning

new_student = execute_returning(
    "INSERT INTO students (matric_no, first_name, last_name, email) "
    "VALUES (%s, %s, %s, %s) RETURNING student_id;",
    ("CSC/2024/032", "Chika", "O'Brien", None)
)

print("New student id:", new_student[0])