import asyncio
import time


async def fetch_report(name, seconds):
    print(f"{name}: started")
    await asyncio.sleep(seconds)
    print(f"{name}: finished after {seconds} s")
    return name


async def one_by_one():
    start = time.perf_counter()
    for name in ["A", "B", "C"]:
        await fetch_report(name, 2)
    print(f"One by one took {time.perf_counter() - start:.1f} s\n")


async def together():
    start = time.perf_counter()
    results = await asyncio.gather(
        fetch_report("A", 2),
        fetch_report("B", 2),
        fetch_report("C", 2),
    )
    print("Results:", results)
    print(f"Together took {time.perf_counter() - start:.1f} s")


async def main():
    await one_by_one()
    await together()


asyncio.run(main())