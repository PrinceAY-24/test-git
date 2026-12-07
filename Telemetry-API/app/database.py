import logging
import os
import threading
import time
from contextlib import contextmanager

import psycopg2
from dotenv import load_dotenv
from psycopg2 import pool
from psycopg2.extras import RealDictCursor

from app.errors import UnavailableError

load_dotenv()

logger = logging.getLogger("telemetry.database")

POOL_MIN = int(os.getenv("DB_POOL_MIN", "1"))
POOL_MAX = int(os.getenv("DB_POOL_MAX", "10"))
POOL_WAIT_SECONDS = float(os.getenv("DB_POOL_WAIT", "5"))
STARTUP_ATTEMPTS = 5
STARTUP_WAIT_SECONDS = 2

_pool = None
_slots = threading.BoundedSemaphore(POOL_MAX)


def connection_settings():
    password = os.getenv("DB_PASSWORD")
    if password is None:
        raise RuntimeError("DB_PASSWORD is missing. Put it in your .env file.")

    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "5432")),
        "dbname": os.getenv("DB_NAME", "telemetry"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": password,
        "connect_timeout": 5,
        "application_name": "telemetry-api",
        "options": "-c timezone=UTC -c statement_timeout=10000",
    }


def init_pool():
    global _pool
    settings = connection_settings()

    last_error = None
    for attempt in range(1, STARTUP_ATTEMPTS + 1):
        try:
            _pool = pool.ThreadedConnectionPool(POOL_MIN, POOL_MAX, **settings)
            logger.info(
                "Database pool ready (%s on %s, %d-%d connections)",
                settings["dbname"],
                settings["host"],
                POOL_MIN,
                POOL_MAX,
            )
            return
        except psycopg2.OperationalError as error:
            last_error = error
            logger.warning(
                "Database not ready (attempt %d of %d): %s",
                attempt,
                STARTUP_ATTEMPTS,
                str(error).strip(),
            )
            time.sleep(STARTUP_WAIT_SECONDS)

    raise RuntimeError(
        "Could not connect to the database. Check .env and that PostgreSQL is running."
    ) from last_error


def close_pool():
    global _pool
    if _pool is not None:
        _pool.closeall()
        _pool = None
        logger.info("Database pool closed")


def _rollback_quietly(conn):
    try:
        conn.rollback()
    except psycopg2.Error:
        pass


@contextmanager
def connection():
    """Borrow a connection. Commit on success, roll back on any error, always give it back."""
    if _pool is None:
        raise UnavailableError(
            "The database is not ready yet", headers={"Retry-After": "5"}
        )

    if not _slots.acquire(timeout=POOL_WAIT_SECONDS):
        logger.warning("No free database connection after %.1f s", POOL_WAIT_SECONDS)
        raise UnavailableError(
            "The server is busy. Please retry shortly.", headers={"Retry-After": "1"}
        )

    try:
        try:
            conn = _pool.getconn()
        except psycopg2.OperationalError as error:
            logger.error("Could not open a database connection: %s", str(error).strip())
            raise UnavailableError(
                "The database is not reachable", headers={"Retry-After": "5"}
            ) from error

        try:
            yield conn
            conn.commit()
        except (psycopg2.OperationalError, psycopg2.InterfaceError) as error:
            _rollback_quietly(conn)
            logger.error("Database connection problem: %s", str(error).strip())
            raise UnavailableError(
                "The database is temporarily unavailable", headers={"Retry-After": "5"}
            ) from error
        except Exception:
            _rollback_quietly(conn)
            raise
        finally:
            _pool.putconn(conn, close=bool(conn.closed))
    finally:
        _slots.release()


@contextmanager
def cursor():
    """A cursor whose rows come back as dictionaries (row["name"])."""
    with connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur