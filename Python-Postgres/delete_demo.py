from db import execute_change

removed = execute_change(
    "DELETE FROM departments WHERE name = %s;",
    ("Save Demo",),
)
print("Rows deleted:", removed)

again = execute_change(
    "DELETE FROM departments WHERE name = %s;",
    ("Save Demo",),
)
print("Rows deleted:", again)