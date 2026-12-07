import psycopg2

from app.database import connection_settings

settings = connection_settings()
settings["application_name"] = "kill-script"

conn = psycopg2.connect(**settings)
cur = conn.cursor()
cur.execute(
    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
    "WHERE application_name = 'telemetry-api' AND pid <> pg_backend_pid();"
)
print("Connections terminated:", cur.rowcount)
conn.close()