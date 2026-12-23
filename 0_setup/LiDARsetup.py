from smbus2 import SMBus, i2c_msg
import time

BUS = 1
ADDR = 0x10

CMD_SAVE = bytes.fromhex("5A 04 11 6F")

with SMBus(BUS) as bus:

    print("I2C設定保存開始")

    # 保存コマンド送信
    write = i2c_msg.write(ADDR, CMD_SAVE)
    bus.i2c_rdwr(write)

    print("保存コマンド送信完了")

    # 保存処理待機
    time.sleep(2)

    # 応答取得
    read = i2c_msg.read(ADDR, 5)
    bus.i2c_rdwr(read)

    response = bytes(read)

    print("応答:", response.hex(" "))

    if response == bytes.fromhex("5A 05 11 00 70"):
        print("不揮発メモリへの保存成功")

    elif response == bytes.fromhex("5A 05 11 01 71"):
        print("設定保存失敗")

    else:
        print("予期しない応答")