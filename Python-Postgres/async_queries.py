import asyncio

from async_conn import connect


async def main():
    conn = await connect()
    try:
        rows = await conn.fetch(
            "SELECT first_name, last_name FROM students ORDER BY student_id LIMIT 3;"
        )
        print(rows)
        print(rows[0]["first_name"], rows[0][1])
        print(dict(rows[0]))

        row = await conn.fetchrow(
            "SELECT first_name, email FROM students WHERE matric_no = $1;",
            "CSC/2024/001",
        )
        print(row["first_name"], row["email"])

        missing = await conn.fetchrow(
            "SELECT first_name FROM students WHERE matric_no = $1;",
            "NOPE",
        )
        print(missing)

        count = await conn.fetchval("SELECT COUNT(*) FROM students;")
        print(count)
    finally:
        await conn.close()


asyncio.run(main())