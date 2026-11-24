from db import insert_many
from parse_demo import parse_file

SQL = (
    "INSERT INTO bulk_test (code, label, amount) VALUES %s "
    "ON CONFLICT (code) DO NOTHING RETURNING id;"
)

if __name__ == "__main__":
    rows, bad_lines = parse_file("sample_data.txt")
    inserted = insert_many(SQL, rows)

    print(f"Valid rows:         {len(rows)}")
    print(f"Bad lines:          {len(bad_lines)}")
    for number, text, reason in bad_lines:
        print(f"   line {number}: {reason} -> {text!r}")
    print(f"Inserted:           {len(inserted)}")
    print(f"Duplicates skipped: {len(rows) - len(inserted)}")