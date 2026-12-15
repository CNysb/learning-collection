import asyncio
import time


async def work(name, s):
    print(f"{name} begin t={time.perf_counter():.2f}")
    await asyncio.sleep(s)
    print(f"{name} end   t={time.perf_counter():.2f}")


async def main():
    print("==A: 只调用, 不await")
    work("X", 0.2)

    print("== B: 顺序 await ==")
    await work("A", 0.5)
    await work("B", 0.5)

    print("== C: create task ==")
    t1 = asyncio.create_task(work("C", 0.5))
    t2 = asyncio.create_task(work("D", 0.5))
    await t1
    await t2

    print("== D: 协程里面写time.sleep == ")

    async def bad():
        time.sleep((0.5))
        print("bad done")

    await asyncio.gather(bad(), work("E", 0.1))


asyncio.run(main())
