"""
toio コアキューブを BLE スキャンで見つけるスクリプト

依存ライブラリ:
    pip install bleak
"""

import asyncio
from bleak import BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData

# toio コアキューブのサービス UUID
TOIO_SERVICE_UUID = "10b20100-5b3b-4571-9508-cf3efcd7bbae"


def is_toio(adv: AdvertisementData) -> bool:
    """アドバタイズデータに toio のサービス UUID が含まれているか確認する。"""
    uuids = [u.lower() for u in adv.service_uuids]
    return TOIO_SERVICE_UUID in uuids


def on_device_found(device: BLEDevice, adv: AdvertisementData) -> None:
    """デバイス発見時のコールバック。toio のみ表示する。"""
    if is_toio(adv):
        print(f"[toio 発見]")
        print(f"  名前    : {device.name or '(不明)'}")
        print(f"  アドレス: {device.address}")
        print(f"  RSSI    : {adv.rssi} dBm")
        print()


async def scan(duration: float = 10.0) -> list[BLEDevice]:
    """
    BLE をスキャンして toio を探す。

    Args:
        duration: スキャン時間（秒）

    Returns:
        見つかった toio デバイスのリスト
    """
    print(f"スキャン開始（{duration} 秒間）...")
    print("-" * 40)

    found: dict[str, BLEDevice] = {}

    def callback(device: BLEDevice, adv: AdvertisementData) -> None:
        if is_toio(adv) and device.address not in found:
            found[device.address] = device
            on_device_found(device, adv)

    async with BleakScanner(
        detection_callback=callback,
        service_uuids=[TOIO_SERVICE_UUID],
    ):
        await asyncio.sleep(duration)

    print("-" * 40)
    print(f"スキャン完了。toio が {len(found)} 台見つかりました。")
    return list(found.values())


if __name__ == "__main__":
    asyncio.run(scan(duration=10.0))
