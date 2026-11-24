import asyncio

from async_conn import connect


def rows_changed(status):
    last = status.split()[-1]
    return int(last) if last.isdigit() else 0


async def main():
    conn = await connect()
    try:
        status = await conn.execute(
            "INSERT INTO departments (name) VALUES ($1);", "Async Demo"
        )
        print("Status:", status, "| rows:", rows_changed(status))

        status = await conn.execute(
            "UPDATE departments SET name = $1 WHERE name = $2;",
            "Async Demo 2",
            "Async Demo",
        )
        print("Status:", status, "| rows:", rows_changed(status))

        status = await conn.execute(
            "DELETE FROM departments WHERE name = $1;", "Async Demo 2"
        )
        print("Status:", status, "| rows:", rows_changed(status))

        status = await conn.execute(
            "DELETE FROM departments WHERE name = $1;", "Async Demo 2"
        )
        print("Status:", status, "| rows:", rows_changed(status))
    finally:
        await conn.close()


asyncio.run(main())