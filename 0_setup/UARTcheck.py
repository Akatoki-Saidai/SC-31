import serial
import time

PORT = "/dev/serial0"

with serial.Serial(PORT, 115200, timeout=1) as ser:

    ser.reset_input_buffer()

    test_data = b"UART_TEST_12345"

    ser.write(test_data)
    ser.flush()

    time.sleep(0.1)

    received = ser.read(len(test_data))

    print("送信:", test_data)
    print("受信:", received)

    if received == test_data:
        print("UART TX/RX 正常")
    else:
        print("UART TX/RX 異常")