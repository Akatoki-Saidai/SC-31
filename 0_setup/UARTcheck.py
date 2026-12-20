import serial
import time

PORT = "/dev/serial0"

with serial.Serial(PORT, 115200, timeout=0.1) as ser:
    ser.reset_input_buffer()

    ser.write(bytes.fromhex("5A 04 01 5F"))
    ser.flush()

    deadline = time.monotonic() + 2
    buffer = bytearray()

    while time.monotonic() < deadline:
        buffer.extend(ser.read(ser.in_waiting or 1))

        for i in range(len(buffer) - 6):
            frame = buffer[i:i+7]

            if (
                frame[:3] == bytes.fromhex("5A 07 01")
                and sum(frame[:6]) & 0xFF == frame[6]
            ):
                print("UART双方向通信成功")
                print("Firmware:", list(frame[3:6]))
                raise SystemExit(0)

    print("コマンド応答なし")