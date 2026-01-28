import asyncio
from bleak import BleakScanner

async def main():
    print("Scanning for 5 seconds...")
    devices = await BleakScanner.discover(timeout=5.0)
    print(f"Found {len(devices)} devices:")
    for d in devices:
        print(f"  {d}") # Prints address and name
        # print(f"  Name: {d.name}, Address: {d.address}, UUIDs: {d.metadata.get('uuids', [])}")

if __name__ == "__main__":
    asyncio.run(main())
