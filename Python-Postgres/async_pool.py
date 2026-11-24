import asyncio
import os
import time

import asyncpg
from dotenv import load_dotenv

load_dotenv()


async def main():
    pool = await asyncpg.create_pool(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "grade_tracker"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        min_size=1,
        max_size=5,
    )
    try:
        start = time.perf_counter()
        for _ in range(3):
            await pool.execute("SELECT pg_sleep(1);")
        print(f"One after another: {time.perf_counter() - start:.1f} s")

        start = time.perf_counter()
        await asyncio.gather(*[pool.execute("SELECT pg_sleep(1);") for _ in range(3)])
        print(f"At the same time:  {time.perf_counter() - start:.1f} s")
    finally:
        await pool.close()


asyncio.run(main())