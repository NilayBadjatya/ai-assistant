import asyncio
import time

def sync_task():
    print("Starting sync task")
    time.sleep(3)
    print("Sync task completed")

async def async_task():
    print("Starting async task")
    await asyncio.sleep(3)
    print("Async task completed")

async def ticker():
    for i in range(1, 4):
        print(f"Ticker: {i}")
        await asyncio.sleep(1)

async def main():
    print("--- Synchronous Task ---")
    ticker_task = asyncio.create_task(ticker())
    await asyncio.sleep(0)
    sync_task()
    await ticker_task

    print("\n--- Asynchronous Task ---")
    await asyncio.gather(ticker(), async_task())

asyncio.run(main())

""" A synchronous operation blocks the event loop, 
whereas an asynchronous operation can pause and allow other tasks to execute. """