from db import execute_change

changed = execute_change(
    "UPDATE students SET email = %s WHERE matric_no = %s;",
    ("ngozi.new@example.com", "CSC/2024/030"),
)
print("Rows updated:", changed)

nothing = execute_change(
    "UPDATE students SET email = %s WHERE matric_no = %s;",
    ("x@example.com", "CSC/2024/999"),
)
print("Rows updated:", nothing)