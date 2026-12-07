import sys

import psycopg2

from app.database import connection_settings


def main(path="schema.sql"):
    with open(path, "r", encoding="utf-8") as f:
        script = f.read()

    conn = psycopg2.connect(**connection_settings())
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(script)
    finally:
        conn.close()
    print(f"Applied {path}.")


if __name__ == "__main__":
    main(*sys.argv[1:])