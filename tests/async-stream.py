import asyncio

from stream_cruise import enable_streaming

enable_streaming(delay=0.03, background=True)


async def fetch_data():
    print("Connecting to server...")
    await asyncio.sleep(3)

    print("Downloading data...")
    await asyncio.sleep(3)

    print("Processing response...")
    await asyncio.sleep(3)

    print("Almost done...")
    await asyncio.sleep(3)

    return "SUCCESS: Data fetched!"


async def main():
    print("Starting task...\n")

    result = await fetch_data()

    print(f"\nResult: {result}")


asyncio.run(main())
