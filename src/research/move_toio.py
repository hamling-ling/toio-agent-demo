"""
toio コアキューブを 3 秒間前進させるスクリプト

toio BLE プロトコル仕様 (v2.5.0):
    Motor characteristic UUID: 10B20102-5B3B-4571-9508-CF3EFCD7BBAE

    時間指定付きモーター制御 (0x02) — 8バイト:
        Byte 0: 0x02  制御の種類
        Byte 1: 0x01  左モーター ID
        Byte 2: 0x01  左モーター方向 (0x01=前進, 0x02=後退)
        Byte 3: speed 左モーター速度指示値 (0〜255)
        Byte 4: 0x02  右モーター ID
        Byte 5: 0x01  右モーター方向
        Byte 6: speed 右モーター速度指示値
        Byte 7: time  制御時間 (x10ms単位, 0=無制限, 1〜255 → 10〜2550ms)

    3秒 = 3000ms → 300 → 0xFF(255) が最大なので 255 x 10ms = 2550ms
    ※ 3000ms は1コマンドで指定できないため、0(無制限)で前進して Python 側で停止する
"""

import asyncio
from bleak import BleakClient, BleakScanner

TOIO_SERVICE_UUID = "10b20100-5b3b-4571-9508-cf3efcd7bbae"
MOTOR_CHAR_UUID   = "10b20102-5b3b-4571-9508-cf3efcd7bbae"

SPEED = 80  # 0〜255


async def find_toio(timeout: float = 10.0):
    print(f"toio をスキャン中...（最大 {timeout} 秒）")
    return await BleakScanner.find_device_by_filter(
        lambda d, adv: TOIO_SERVICE_UUID in [u.lower() for u in adv.service_uuids],
        timeout=timeout,
    )


async def move_forward(duration_sec: float = 3.0) -> None:
    device = await find_toio()
    if device is None:
        print("toio が見つかりませんでした。")
        return

    print(f"接続中: {device.name or '(不明)'} [{device.address}]")

    async with BleakClient(device) as client:
        await asyncio.sleep(0.5)  # サービス準備待ち

        # 時間指定付きモーター制御 (0x02)
        # 制御時間は x10ms 単位、最大 255 (=2550ms)
        # 3秒は範囲外なので duration=0(無制限) で前進し、Python 側で停止する
        cmd_go = bytearray([
            0x02,        # 時間指定付きモーター制御
            0x01, 0x01, SPEED,   # 左モーター: ID=1, 前進, 速度
            0x02, 0x01, SPEED,   # 右モーター: ID=2, 前進, 速度
            0x00,        # 制御時間 = 0 (無制限)
        ])
        print(f"前進コマンド送信: {cmd_go.hex(' ')}")
        await client.write_gatt_char(MOTOR_CHAR_UUID, cmd_go, response=False)

        print(f"{duration_sec} 秒間前進します...")
        await asyncio.sleep(duration_sec)

        # 速度 0 で停止
        cmd_stop = bytearray([
            0x02,
            0x01, 0x01, 0x00,    # 左: 速度0
            0x02, 0x01, 0x00,    # 右: 速度0
            0x00,
        ])
        print(f"停止コマンド送信: {cmd_stop.hex(' ')}")
        await client.write_gatt_char(MOTOR_CHAR_UUID, cmd_stop, response=False)

        await asyncio.sleep(0.3)

    print("完了しました。")


if __name__ == "__main__":
    asyncio.run(move_forward(duration_sec=3.0))
