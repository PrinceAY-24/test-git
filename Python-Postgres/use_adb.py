import asyncio

import adb


async def main():
    await adb.init_pool()
    try:
        courses = await adb.fetch_all(
            "SELECT course_code, title, credit_units FROM courses ORDER BY course_code;"
        )
        for c in courses:
            print(f"{c['course_code']}: {c['title']} ({c['credit_units']} units)")

        count = await adb.fetch_val("SELECT COUNT(*) FROM students;")
        print("Students:", count)

        student = await adb.fetch_one(
            "SELECT first_name, last_name FROM students WHERE matric_no = $1;",
            "CSC/2024/001",
        )
        print(student)

        nobody = await adb.fetch_one(
            "SELECT first_name FROM students WHERE matric_no = $1;", "NOPE"
        )
        print(nobody)
    finally:
        await adb.close_pool()


asyncio.run(main())