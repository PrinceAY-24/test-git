import time
import psycopg2
from db import get_connection


def connect_with_retry(attempts=3, wait_seconds=2):
    for attempt in range(1, attempts + 1):
        try:
            return get_connection()
        except psycopg2.OperationalError as e:
            print(f"Attempt {attempt} of {attempts} failed: {e}")
            if attempt < attempts:
                time.sleep(wait_seconds)
    raise ConnectionError("Could not connect after several attempts.")


conn = connect_with_retry()
print("Connected!")
conn.close()