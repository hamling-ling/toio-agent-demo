"""
toio に接続して characteristic の一覧を表示するデバッグスクリプト
"""

import asyncio
from bleak import BleakClient, BleakScanner

TOIO_SERVICE_UUID = "10b20100-5b3b-4571-9508-cf3efcd7bbae"


async def main():
    print("toio をスキャン中...")
    device = await BleakScanner.find_device_by_filter(
        lambda d, adv: TOIO_SERVICE_UUID in [u.lower() for u in adv.service_uuids],
        timeout=10.0,
    )
    if device is None:
        print("toio が見つかりませんでした。")
        return

    print(f"接続中: {device.name} [{device.address}]")
    async with BleakClient(device) as client:
        print("\n=== Services & Characteristics ===")
        for service in client.services:
            print(f"\nService: {service.uuid}")
            for char in service.characteristics:
                props = ", ".join(char.properties)
                print(f"  Char: {char.uuid}  props=[{props}]  handle={char.handle}")


if __name__ == "__main__":
    asyncio.run(main())
