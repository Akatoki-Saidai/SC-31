import RPi.GPIO as GPIO
import time

# 使用するGPIOピン番号（BCMモード）
M1_PIN = 17
M2_PIN = 4
# PWM周波数（Hz）
FREQUENCY = 1000

# GPIOの初期設定
GPIO.setmode(GPIO.BCM)
GPIO.setup(M1_PIN, GPIO.OUT)
GPIO.setup(M2_PIN, GPIO.OUT)

# PWMインスタンスの生成
m1 = GPIO.PWM(M1_PIN, FREQUENCY)
m2 = GPIO.PWM(M2_PIN, FREQUENCY)

# デューティ比 0% でPWM出力開始
m1.start(0)
m2.start(0)

try:
    print("PWM出力を開始します（Ctrl+Cで終了）")
    while True:
        m1.ChangeDutyCycle(50)  # デューティ比を50%に設定
        time.sleep(2)  # 2秒間待機
        m1.ChangeDutyCycle(100)  # デューティ比を100%に設定
        time.sleep(2)  # 2秒間待機
        m2.ChangeDutyCycle(50)  # デューティ比を50%に設定
        time.sleep(2)  # 2秒間待機
        m2.ChangeDutyCycle(100)  # デューティ比を100%に設定
        time.sleep(2)  # 2秒間待機

except KeyboardInterrupt:
    print("\n終了処理を実行中...")

finally:
    # PWMを停止し、GPIOの設定をリセット
    m1.stop()
    m2.stop()
    GPIO.cleanup()