import serial
import time

PORT = "/dev/serial0"
BAUDRATE = 115200

CMD_I2C = bytes.fromhex("5A 05 0A 01 6A")

with serial.Serial(PORT, BAUDRATE, timeout=0.1) as ser:

    print("UART距離データ取得中...")

    deadline = time.monotonic() + 5
    buffer = bytearray()
    received = False

    while time.monotonic() < deadline:
        buffer.extend(ser.read(ser.in_waiting or 1))

        while len(buffer) >= 9:
            pos = buffer.find(b"\x59\x59")

            if pos == -1:
                buffer = buffer[-1:]
                break

            del buffer[:pos]

            if len(buffer) < 9:
                break

            frame = bytes(buffer[:9])
            del buffer[:9]

            if sum(frame[:8]) & 0xFF != frame[8]:
                continue

            distance = int.from_bytes(frame[2:4], "little")
            strength = int.from_bytes(frame[4:6], "little")

            print(f"距離: {distance} cm")
            print(f"信号強度: {strength}")

            received = True
            break

        if received:
            break

    if not received:
        raise RuntimeError("UARTデータ取得失敗")

    input("\nEnterでI2Cモードへ変更します...")

    ser.reset_input_buffer()

    ser.write(CMD_I2C)
    ser.flush()

    print("I2Cモード変更コマンド送信完了")

    time.sleep(0.5)

print("UART処理終了")