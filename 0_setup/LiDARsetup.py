# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pyserial>=3.5",
# ]
# ///

import time
import serial

PORT = "/dev/serial0"
BAUDRATE = 115200

CMD_SET_I2C = bytes([0x5A, 0x05, 0x0A, 0x01, 0x6A])  # I2Cモード設定
CMD_SAVE    = bytes([0x5A, 0x04, 0x11, 0x6F])        # 設定保存

with serial.Serial(PORT, BAUDRATE, timeout=0.5) as ser:
    # 1. I2C切替と保存を連続で確実に送り込む
    ser.write(CMD_SET_I2C)
    ser.flush()
    time.sleep(0.05)

    ser.write(CMD_SAVE)
    ser.flush()
    time.sleep(0.2)

    # 2. 保存後にUARTデータ(59 59...)が止まっているか確認
    ser.reset_input_buffer()
    time.sleep(0.2)
    rem = ser.read(ser.in_waiting or 16)
    if len(rem) == 0:
        print("成功！UART出力が停止しました。電源を入れ直してI2Cへ繋ぎ替えてください。")
    else:
        print(f"失敗（まだUARTデータが出ています）: {rem[:16].hex(' ').upper()}")
        print("→ GPIO14(8番ピン) と TFmini-Sの白線(RX) の接続を確認してください。")
