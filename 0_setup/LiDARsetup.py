# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pyserial>=3.5",
# ]
# ///

import sys
import time
import serial

# Raspberry Pi のUARTデバイス（USB-UART変換器なら "/dev/ttyUSB0" 等に変更）
PORT = "/dev/serial0"
BAUDRATE = 115200

# コマンド定義（[Benewake TFmini-S User Manual](https://benewake.com "Benewake TFmini-S User Manual") 準拠）
CMD_SET_I2C = bytes([0x5A, 0x05, 0x0A, 0x01, 0x6A])  # 通信モードを I2C (0x01) に設定
CMD_SAVE    = bytes([0x5A, 0x04, 0x11, 0x6F])        # 設定を不揮発メモリに保存


def main() -> None:
    port = sys.argv[1] if len(sys.argv) > 1 else PORT

    try:
        with serial.Serial(port, BAUDRATE, timeout=1.0) as ser:
            print(f"Connected to {port} at {BAUDRATE} bps")
            ser.reset_input_buffer()

            # 1. I2Cモード切り替えコマンド送信
            print(f"Sending I2C mode command: {CMD_SET_I2C.hex(' ').upper()}")
            ser.write(CMD_SET_I2C)
            time.sleep(0.2)
            resp1 = ser.read(ser.in_waiting or 16)
            print(f"Response: {resp1.hex(' ').upper()}")

            # 2. 設定保存コマンド送信（必須：これがないと電源OFFでUARTに戻ります）
            print(f"Sending Save command:     {CMD_SAVE.hex(' ').upper()}")
            ser.write(CMD_SAVE)
            time.sleep(0.5)
            resp2 = ser.read(ser.in_waiting or 16)
            print(f"Response: {resp2.hex(' ').upper()}")

            print("\n完了しました。TFmini-Sの電源を入れ直し、I2C配線（SDA/SCL）へ繋ぎ替えてください。")
            print("デフォルトのI2Cアドレスは 0x10 です（i2cdetect -y 1 で確認可能）。")

    except serial.SerialException as e:
        print(f"シリアルポートエラー: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
