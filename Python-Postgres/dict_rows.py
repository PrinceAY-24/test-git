from db import fetch_all_dicts

students = fetch_all_dicts(
    "SELECT first_name, last_name, email FROM students ORDER BY student_id LIMIT 3;"
)
print(students)
print(students[0]["first_name"])

for s in students:
    print(s["first_name"], s["last_name"], "-", s["email"])