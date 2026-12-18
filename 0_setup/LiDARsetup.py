# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pigpio>=1.78",
# ]
# ///

import sys
import time
import pigpio

RX_PIN = 2   # GPIO2 (物理3番ピン / SDA) <- TFmini-S 緑線 (TX)
TX_PIN = 3   # GPIO3 (物理5番ピン / SCL) -> TFmini-S 白線 (RX)
BAUDRATE = 115200

CMD_SET_I2C = bytes([0x5A, 0x05, 0x0A, 0x01, 0x6A])  # I2Cモードへ変更
CMD_SAVE    = bytes([0x5A, 0x04, 0x11, 0x6F])        # 設定を不揮発メモリに保存


def format_hex(data: bytes | bytearray | str) -> str:
    if isinstance(data, str):
        data = data.encode("latin-1")
    return bytes(data).hex(" ").upper()


def send_wave_uart(pi: pigpio.pi, gpio: int, data: bytes, baud: int) -> None:
    pi.wave_clear()
    pi.wave_add_serial(gpio, baud, data)
    wid = pi.wave_create()
    if wid >= 0:
        pi.wave_send_once(wid)
        while pi.wave_tx_busy():
            time.sleep(0.001)
        pi.wave_delete(wid)


def main() -> None:
    pi = pigpio.pi()
    if not pi.connected:
        print("エラー: pigpiod に接続できません。'sudo systemctl start pigpiod' を実行してください。", file=sys.stderr)
        sys.exit(1)

    try:
        pi.set_mode(TX_PIN, pigpio.OUTPUT)
        pi.write(TX_PIN, 1)
        pi.set_mode(RX_PIN, pigpio.INPUT)

        # すでに開いている場合のエラーを防ぐため一旦closeを試行
        try:
            pi.bb_serial_read_close(RX_PIN)
        except pigpio.error:
            pass

        pi.bb_serial_read_open(RX_PIN, BAUDRATE, 8)
        time.sleep(0.1)
        pi.bb_serial_read(RX_PIN)  # 受信バッファをクリア

        print(f"GPIO{TX_PIN}(TX) / GPIO{RX_PIN}(RX) で通信開始...")

        # 1. I2Cモード切り替えコマンド送信
        print(f"送信 (I2C設定): {CMD_SET_I2C.hex(' ').upper()}")
        send_wave_uart(pi, TX_PIN, CMD_SET_I2C, BAUDRATE)
        time.sleep(0.2)
        count1, resp1 = pi.bb_serial_read(RX_PIN)
        print(f"応答 ({count1} bytes): {format_hex(resp1)}")

        # 2. 設定保存コマンド送信
        print(f"送信 (設定保存): {CMD_SAVE.hex(' ').upper()}")
        send_wave_uart(pi, TX_PIN, CMD_SAVE, BAUDRATE)
        time.sleep(0.5)
        count2, resp2 = pi.bb_serial_read(RX_PIN)
        print(f"応答 ({count2} bytes): {format_hex(resp2)}")

        pi.bb_serial_read_close(RX_PIN)

    finally:
        pi.set_mode(2, pigpio.ALT0)
        pi.set_mode(3, pigpio.ALT0)
        pi.stop()

    print("\nGPIO2/3 を I2C モードに戻しました。")
    print("TFmini-S の電源（5V）を一度抜き差ししてから 'i2cdetect -y 1' を実行してください。")


if __name__ == "__main__":
    main()
