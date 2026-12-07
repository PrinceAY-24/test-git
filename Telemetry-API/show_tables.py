import psycopg2

from app.database import connection_settings

conn = psycopg2.connect(**connection_settings())
cur = conn.cursor()
cur.execute(
    "SELECT table_name FROM information_schema.tables "
    "WHERE table_schema = 'public' ORDER BY 1;"
)
print([row[0] for row in cur.fetchall()])
conn.close()