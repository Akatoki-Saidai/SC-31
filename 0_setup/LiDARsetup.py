# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pyserial>=3.5",
# ]
# ///

import sys
import time
import serial

PORT = "/dev/serial0"
BAUDRATE = 115200

CMD_STOP_OUT = bytes([0x5A, 0x05, 0x07, 0x00, 0x66])  # データ出力一時停止
CMD_SET_I2C  = bytes([0x5A, 0x05, 0x0A, 0x01, 0x6A])  # 通信モードを I2C に設定
CMD_SAVE     = bytes([0x5A, 0x04, 0x11, 0x6F])        # 設定を不揮発メモリに保存


def send_cmd(ser: serial.Serial, name: str, cmd: bytes, wait: float = 0.2) -> None:
    ser.reset_input_buffer()
    print(f"[{name}] 送信: {cmd.hex(' ').upper()}")
    ser.write(cmd)
    ser.flush()
    time.sleep(wait)
    try:
        resp = ser.read(ser.in_waiting or 16)
        print(f"[{name}] 応答: {resp.hex(' ').upper() if resp else '(応答なし)'}")
    except serial.SerialException as e:
        print(f"[{name}] 読み取りスキップ: {e}")


def main() -> None:
    port = sys.argv[1] if len(sys.argv) > 1 else PORT
    with serial.Serial(port, BAUDRATE, timeout=0.5) as ser:
        print(f"Connected to {port}")
        # 1. まず連続出力(59 59...)を止める
        send_cmd(ser, "出力停止", CMD_STOP_OUT, 0.2)
        # 2. I2Cモードへ変更
        send_cmd(ser, "I2C設定 ", CMD_SET_I2C, 0.2)
        # 3. 設定保存（これがないと電源OFFでUARTに戻る）
        send_cmd(ser, "設定保存", CMD_SAVE, 0.5)

    print("\n処理完了。TFmini-Sの電源（5V）を一度抜き差しし、I2C配線（SDA/SCL）へ繋ぎ替えてください。")


if __name__ == "__main__":
    main()
