import os

import asyncpg
from dotenv import load_dotenv

load_dotenv()

_pool = None


async def init_pool():
    global _pool
    password = os.getenv("DB_PASSWORD")
    if password is None:
        raise RuntimeError("DB_PASSWORD is missing. Put it in your .env file.")

    _pool = await asyncpg.create_pool(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "grade_tracker"),
        user=os.getenv("DB_USER", "postgres"),
        password=password,
        min_size=1,
        max_size=5,
    )
    return _pool


async def close_pool():
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


def get_pool():
    if _pool is None:
        raise RuntimeError("Call 'await adb.init_pool()' first.")
    return _pool


async def fetch_all(sql, *args):
    rows = await get_pool().fetch(sql, *args)
    return [dict(row) for row in rows]


async def fetch_one(sql, *args):
    row = await get_pool().fetchrow(sql, *args)
    if row is None:
        return None
    return dict(row)


async def fetch_val(sql, *args):
    return await get_pool().fetchval(sql, *args)


async def execute_change(sql, *args):
    status = await get_pool().execute(sql, *args)
    last = status.split()[-1]
    return int(last) if last.isdigit() else 0