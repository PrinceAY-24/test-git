import psycopg2
from psycopg2 import sql

from app.database import connection_settings


def main():
    settings = connection_settings()
    target = settings["dbname"]
    settings["dbname"] = "postgres"

    conn = psycopg2.connect(**settings)
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (target,))
            if cur.fetchone():
                print(f"Database '{target}' already exists.")
            else:
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(target)))
                print(f"Created database '{target}'.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()