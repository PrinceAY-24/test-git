from db import fetch_all, fetch_one

courses = fetch_all("SELECT course_code, title, credit_units FROM courses ORDER BY course_code;")

for code, title, units in courses:
    print(f"{code}: {title} ({units} units)")

student_row = fetch_one("SELECT COUNT(*) FROM students;")
print("Number of students:", student_row[0])