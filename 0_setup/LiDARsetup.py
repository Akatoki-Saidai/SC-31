import serial
import time

PORT = "/dev/serial0"
BAUDRATE = 115200

CMD_I2C = bytes.fromhex("5A 05 0A 01 6A")
CMD_SAVE = bytes.fromhex("5A 04 11 6F")

with serial.Serial(PORT, BAUDRATE, timeout=0.5) as ser:

    ser.reset_input_buffer()

    # I2Cモード変更
    ser.write(CMD_I2C)
    ser.flush()
    time.sleep(0.2)

    print("I2C変更コマンド送信完了")

    # 設定保存
    ser.write(CMD_SAVE)
    ser.flush()

    print("設定保存コマンド送信完了")

    time.sleep(2)

    response = ser.read_all()
    print("UART応答:", response.hex(" "))

    if bytes.fromhex("5A 05 11 00 70") in response:
        print("保存成功応答を確認")
    else:
        print("保存成功応答は確認できませんでした")