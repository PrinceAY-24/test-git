import json
from db import fetch_all_dicts

rows = fetch_all_dicts(
    "SELECT s.matric_no, s.first_name || ' ' || s.last_name AS student, "
    "c.course_code, c.credit_units, e.score "
    "FROM enrollments e "
    "JOIN students s ON s.student_id = e.student_id "
    "JOIN courses c ON c.course_id = e.course_id "
    "ORDER BY s.matric_no, c.course_code;"
)

transcripts = {}
for row in rows:
    matric = row["matric_no"]

    if matric not in transcripts:
        transcripts[matric] = {"student": row["student"], "courses": []}

    transcripts[matric]["courses"].append(
        {
            "course": row["course_code"],
            "units": row["credit_units"],
            "score": float(row["score"]) if row["score"] is not None else None,
        }
    )

print(json.dumps(transcripts["CSC/2024/001"], indent=2))