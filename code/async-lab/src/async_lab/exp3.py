import asyncio


async def main():
    print("== A: Event ==")
    ev = asyncio.Event()

    async def waiter():
        print("waiting")
        await ev.wait()
        print("woken")

    t = asyncio.create_task(waiter())

    await asyncio.sleep(0.1)
    print("before woken")
    ev.set()
    print("after set")
    # await t

    print("== B: lock ==")
    lock = asyncio.Lock()

    async def critical(name):
        async with lock:
            print(name, "enter")
            await asyncio.sleep(0.2)
            print(name, "exit")

    await asyncio.gather(critical("A"), critical("B"))

    print("== C: Semaphore(2) ==")

    sem = asyncio.Semaphore(2)

    async def limiter(i):
        async with sem:
            print("start", i)
            await asyncio.sleep(0.2)
            print("end", i)

    await asyncio.gather(*(limiter(i) for i in range(5)))

    print("== D: Queue(maxsize = 2) == ")
    q = asyncio.Queue(maxsize=2)

    async def producer():
        for i in range(5):
            await q.put(i)
            print("put", i)
        await q.put(None)

    async def consumer():
        while True:
            x = await q.get()
            if x is None:
                break
        await asyncio.sleep(0.5)
        print("get", x)

    await asyncio.gather(producer(), consumer())

    print("done")


asyncio.run(main())
