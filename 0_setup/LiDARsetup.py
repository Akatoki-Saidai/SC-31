import serial
import time

PORT = "/dev/serial0"
BAUDRATE = 115200

CMD_VERSION = bytes.fromhex("5A 04 01 5F")

with serial.Serial(PORT, BAUDRATE, timeout=0.1) as ser:

    ser.reset_input_buffer()

    print("ファームウェア取得コマンド送信")

    ser.write(CMD_VERSION)
    ser.flush()

    print("送信:", CMD_VERSION.hex(" "))

    buffer = bytearray()
    deadline = time.monotonic() + 5

    found = False
    received_bytes = 0

    while time.monotonic() < deadline:

        data = ser.read(ser.in_waiting or 1)

        if not data:
            continue

        received_bytes += len(data)
        buffer.extend(data)

        while len(buffer) >= 7:

            # 応答ヘッダーを検索
            pos = buffer.find(b"\x5A\x07\x01")

            if pos == -1:
                buffer = buffer[-2:]
                break

            del buffer[:pos]

            if len(buffer) < 7:
                break

            frame = bytes(buffer[:7])

            # チェックサム確認
            if sum(frame[:6]) & 0xFF == frame[6]:

                print("\n応答フレーム検出")
                print("HEX:", frame.hex(" "))

                print(
                    "Firmware Version:",
                    f"{frame[3]}.{frame[4]}.{frame[5]}"
                )

                found = True
                break

            del buffer[0]

        if found:
            break

    print("\n--- 結果 ---")
    print("総受信バイト数:", received_bytes)

    if found:
        print("UART双方向通信成功")
    else:
        print("ファームウェア応答なし")
        print("UART送信経路またはTFmini-S側を確認")