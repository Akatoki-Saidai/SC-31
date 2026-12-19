from smbus2 import SMBus, i2c_msg
import time

I2C_BUS = 1
I2C_ADDR = 0x10

CMD_SAVE = bytes.fromhex("5A 04 11 6F")

with SMBus(I2C_BUS) as bus:

    # 設定保存コマンド送信
    write = i2c_msg.write(I2C_ADDR, CMD_SAVE)
    bus.i2c_rdwr(write)

    print("設定保存コマンド送信完了")

    # 不揮発メモリ書き込み待機
    time.sleep(2)

    # 応答確認
    read = i2c_msg.read(I2C_ADDR, 5)
    bus.i2c_rdwr(read)

    response = bytes(read)

    print("応答:", response.hex(" "))

    if response == bytes.fromhex("5A 05 11 00 70"):
        print("設定保存成功")
    elif response == bytes.fromhex("5A 05 11 01 71"):
        print("設定保存失敗")
    else:
        print("予期しない応答")