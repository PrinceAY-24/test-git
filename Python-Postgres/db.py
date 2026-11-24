import os
import psycopg2
from psycopg2.extras import RealDictCursor, execute_values
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    password = os.getenv("DB_PASSWORD")
    if password is None:
        raise RuntimeError("DB_PASSWORD is missing. Put it in your .env file.")

    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "grade_tracker"),
        user=os.getenv("DB_USER", "postgres"),
        password=password,
        connect_timeout=5,
    )
    return conn


def fetch_all(sql, params=None):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        cur.close()
        return rows
    finally:
        conn.close()


def fetch_one(sql, params=None):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        row = cur.fetchone()
        cur.close()
        return row
    finally:
        conn.close()


def fetch_all_dicts(sql, params=None):
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(sql, params)
        rows = cur.fetchall()
        cur.close()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def fetch_one_dict(sql, params=None):
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(sql, params)
        row = cur.fetchone()
        cur.close()
        if row is None:
            return None
        return dict(row)
    finally:
        conn.close()


def execute_change(sql, params=None):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        count = cur.rowcount
        conn.commit()
        cur.close()
        return count
    except psycopg2.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_returning(sql, params=None):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        row = cur.fetchone()
        conn.commit()
        cur.close()
        return row
    except psycopg2.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def insert_many(sql, rows, page_size=1000):
    if not rows:
        return []

    conn = get_connection()
    try:
        cur = conn.cursor()
        returned = execute_values(cur, sql, rows, page_size=page_size, fetch=True)
        conn.commit()
        cur.close()
        return returned
    except psycopg2.Error:
        conn.rollback()
        raise
    finally:
        conn.close()