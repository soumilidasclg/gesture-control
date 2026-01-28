import asyncio
from bleak import BleakScanner

async def scan():
    print("Scanning for 5 seconds...")
    devices = await BleakScanner.discover(timeout=5.0)
    
    print(f"\nFound {len(devices)} devices:")
    for d in devices:
        print(f"  [{d.address}] {d.name} (RSSI: {d.rssi})")
        
    print("\nIf you don't see your MyoBand here:")
    print("1. Ensure it is charged and ON.")
    print("2. Ensure Bluetooth is ON on your computer.")
    print("3. Try unplugging/replugging the USB Bluetooth dongle if you have one.")

if __name__ == "__main__":
    asyncio.run(scan())
