import asyncio

from async_conn import connect


async def main():
    conn = await connect()
    try:
        name = await conn.fetchval("SELECT current_database();")
        print("Connected to:", name)
    finally:
        await conn.close()


asyncio.run(main())