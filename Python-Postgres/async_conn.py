import os

import asyncpg
from dotenv import load_dotenv

load_dotenv()


async def connect():
    password = os.getenv("DB_PASSWORD")
    if password is None:
        raise RuntimeError("DB_PASSWORD is missing. Put it in your .env file.")

    return await asyncpg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "grade_tracker"),
        user=os.getenv("DB_USER", "postgres"),
        password=password,
        timeout=5,
    )