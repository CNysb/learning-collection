import asyncio


async def agen():
    try:
        for i in range(3):
            print(f"yield {i}")
            yield i
            await asyncio.sleep(0.1)
    finally:
        print("closed")


async def main():
    g = agen()
    print(f"first: {await g.__anext__()}")
    await g.aclose()

    try:
        await g.__anext__()

    except StopAsyncIteration:
        print("exhausted")

    print("----cancel anext----")

    g2 = agen()

    print(f"first: {await g2.__anext__()}")
    t = asyncio.create_task(g2.__anext__())

    await asyncio.sleep(0.01)
    t.cancel()

    try:
        await t

    except asyncio.CancelledError:
        print("cancelled")

    try:
        await g2.__anext__()
    except StopAsyncIteration:
        print("g2 exhausted after cancelled")


asyncio.run(main())
