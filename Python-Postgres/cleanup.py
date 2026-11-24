from db import execute_change

matrics = ("CSC/2024/030", "CSC/2024/031", "CSC/2024/032")

enrollments = execute_change(
    "DELETE FROM enrollments WHERE student_id IN "
    "(SELECT student_id FROM students WHERE matric_no IN (%s, %s, %s));",
    matrics,
)
print("Enrollments deleted:", enrollments)

students = execute_change(
    "DELETE FROM students WHERE matric_no IN (%s, %s, %s);",
    matrics,
)
print("Students deleted:", students)