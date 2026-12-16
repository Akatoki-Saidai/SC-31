import RPi.GPIO as GPIO
import time

# 使用するGPIOピン番号（BCMモード）
PWM_PIN = 18
# PWM周波数（Hz）
FREQUENCY = 1000

# GPIOの初期設定
GPIO.setmode(GPIO.BCM)
GPIO.setup(PWM_PIN, GPIO.OUT)

# PWMインスタンスの生成
pwm = GPIO.PWM(PWM_PIN, FREQUENCY)

# デューティ比 0% でPWM出力開始
pwm.start(0)

try:
    print("PWM出力を開始します（Ctrl+Cで終了）")
    while True:
        # デューティ比を 0% から 100% まで徐々に上げる
        for duty in range(0, 101, 5):
            pwm.ChangeDutyCycle(duty)
            time.sleep(0.05)
        
        # デューティ比を 100% から 0% まで徐々に下げる
        for duty in range(100, -1, -5):
            pwm.ChangeDutyCycle(duty)
            time.sleep(0.05)

except KeyboardInterrupt:
    print("\n終了処理を実行中...")

finally:
    # PWMを停止し、GPIOの設定をリセット
    pwm.stop()
    GPIO.cleanup()