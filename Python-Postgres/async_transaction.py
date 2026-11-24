import asyncio

import asyncpg

from async_conn import connect


async def enroll_new_student(conn, course_id):
    async with conn.transaction():
        student_id = await conn.fetchval(
            "INSERT INTO students (matric_no, first_name, last_name) "
            "VALUES ($1, $2, $3) RETURNING student_id;",
            "CSC/2024/050",
            "Tobi",
            "Alade",
        )
        await conn.execute(
            "INSERT INTO enrollments (student_id, course_id) VALUES ($1, $2);",
            student_id,
            course_id,
        )
        return student_id


async def main():
    conn = await connect()
    try:
        for course_id in (99, 4):
            try:
                new_id = await enroll_new_student(conn, course_id)
                print(f"course {course_id}: saved student {new_id}")
            except asyncpg.ForeignKeyViolationError as e:
                print(f"course {course_id}: failed, nothing saved ({e.constraint_name})")

        count = await conn.fetchval(
            "SELECT COUNT(*) FROM students WHERE matric_no = $1;", "CSC/2024/050"
        )
        print("Students with that matric:", count)
    finally:
        await conn.close()


asyncio.run(main())