import serial
import time

PORT = "/dev/serial0"
BAUDRATE = 115200

with serial.Serial(PORT, BAUDRATE, timeout=1) as ser:

    print(f"PORT: {ser.port}")
    print(f"Baudrate: {ser.baudrate}")
    print("UART受信開始")

    for i in range(10):
        data = ser.read(100)

        print(f"\n[{i+1}]")
        print(f"受信バイト数: {len(data)}")
        print(f"HEX: {data.hex(' ')}")

        time.sleep(0.2)