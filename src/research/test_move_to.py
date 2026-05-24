"""
toio.py を使って motor_control_target（相対移動）をテストするスクリプト
（修正版：正しいレスポンス受け取り方）
"""

import asyncio
import math
import sys

from toio.scanner import BLEScanner
from toio.cube import ToioCoreCube
from toio.cube.api.id_information import PositionId
from toio.cube.api.motor import (
    MovementType,
    Speed,
    TargetPosition,
    ResponseMotorControlTarget,
    Motor,                    # ← これを追加
    MotorResponseCode,
)


async def main():
    print("=== toio 相対移動テスト（前方向 5cm, 速度20） ===")
    print()

    # 1. toio をスキャン
    print("toio をスキャン中...")
    devices = await BLEScanner.scan(num=1, timeout=10.0)
    if not devices:
        print("toio が見つかりませんでした。")
        return

    device = devices[0]
    print(f"発見: {device.name} ({device.device.address})")
    print()

    # 2. 接続
    print("接続中...")
    cube = ToioCoreCube(device.interface)
    await cube.connect()
    await asyncio.sleep(0.4)
    print("接続完了")
    print()

    # 3. 現在の位置を取得
    print("現在の位置を取得中...")
    pos_info = await cube.api.id_information.read()

    if not isinstance(pos_info, PositionId):
        print("位置情報を取得できませんでした（マットに乗っていますか？）")
        await cube.disconnect()
        return

    current_x = pos_info.center.point.x
    current_y = pos_info.center.point.y
    current_angle = pos_info.center.angle

    print(f"現在位置: x={current_x}, y={current_y}, angle={current_angle}")

    # 4. 前方向に5cm移動した目標座標を計算
    distance = 50  # 5cm ≈ 50単位

    rad = math.radians(current_angle)
    target_x = current_x + int(distance * math.sin(rad))
    target_y = current_y - int(distance * math.cos(rad))

    print(f"目標位置（相対5cm前）: x={target_x}, y={target_y}")
    print()

    # 5. レスポンスを受け取るためのキュー
    response_queue: asyncio.Queue[ResponseMotorControlTarget] = asyncio.Queue()

    def motor_response_handler(payload: bytearray):
        # 正しいパース方法
        response = Motor.is_my_data(payload)
        if isinstance(response, ResponseMotorControlTarget):
            print(f"[レスポンス受信] {response.response_code.name}")
            try:
                response_queue.put_nowait(response)
            except asyncio.QueueFull:
                pass

    # 6. 通知ハンドラ登録
    try:
        await cube.api.motor.register_notification_handler(motor_response_handler)
        print("Motor 通知ハンドラを登録しました")
    except Exception as e:
        print(f"ハンドラ登録失敗: {e}")
        await cube.disconnect()
        return

    # 7. motor_control_target を実行
    print()
    print("motor_control_target を実行（速度20, 前方向5cm）...")

    target = TargetPosition.from_int(
        x=target_x,
        y=target_y,
        angle=current_angle,
        rotation_option=5,  # WithoutRotation
    )
    speed = Speed(max=20, speed_change_type=0)

    try:
        await cube.api.motor.motor_control_target(
            timeout=10,
            movement_type=MovementType.Curve,
            speed=speed,
            target=target,
        )
        print("コマンド送信完了。レスポンスを待っています...")
        print()

        # 8. レスポンスを待つ
        try:
            response: ResponseMotorControlTarget = await asyncio.wait_for(
                response_queue.get(), timeout=15
            )

            print("=== 結果 ===")
            print(f"response_code: {response.response_code.name}")

            if response.response_code == MotorResponseCode.SUCCESS:
                print("→ 移動成功！（前方向5cm）")
            elif response.response_code == MotorResponseCode.ERROR_TIMEOUT:
                print("→ タイムアウトしました")
            elif response.response_code == MotorResponseCode.ERROR_ID_MISSED:
                print("→ 位置情報を見失いました")
            else:
                print(f"→ その他の結果: {response.response_code}")

        except asyncio.TimeoutError:
            print("レスポンスがタイムアウトしました（15秒）")

    except Exception as e:
        print(f"エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # 9. 後片付け
        try:
            await cube.api.motor.unregister_notification_handler(motor_response_handler)
        except Exception:
            pass

        print()
        print("切断中...")
        await cube.disconnect()
        print("完了")


if __name__ == "__main__":
    asyncio.run(main())