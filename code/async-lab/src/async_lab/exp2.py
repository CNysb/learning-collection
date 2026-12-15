import asyncio


async def sleeper():
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        print("sleeper cancelled")
        raise


async def boom():
    await asyncio.sleep(0.5)
    raise ValueError("Boom")


async def keep():
    await asyncio.sleep(0.3)
    print("keep finished")


async def main():
    print("== A: wait for 超时==")
    try:
        await asyncio.wait_for(sleeper(), timeout=0.1)
    except TimeoutError:
        print("timeout")

    print("== B: task.cancelled == ")
    t = asyncio.create_task(sleeper())
    await asyncio.sleep(0.5)
    t.cancel()
    try:
        await t
    except asyncio.CancelledError:
        print("task cancelled")

    print("== C: gather 中任务报错== ")
    try:
        await asyncio.gather(boom(), keep())
    except ValueError:
        print("caught ValueError")
    await asyncio.sleep(0.4)

    print("== D: task group")
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(boom())
            tg.create_task(keep())
    except ValueError:
        print("tg caught")

    print("==== done=====")


asyncio.run(main())
