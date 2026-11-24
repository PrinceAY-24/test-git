import sys

from db import get_connection


def run_sql_file(path):
    with open(path, "r", encoding="utf-8") as f:
        script = f.read()

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(script)
        conn.commit()
        cur.close()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python run_sql.py <file.sql>")
        sys.exit(2)
    run_sql_file(sys.argv[1])
    print(f"Ran {sys.argv[1]} successfully.")