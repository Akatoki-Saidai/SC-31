import RPi.GPIO as GPIO
import time

# 使用するGPIOピン番号（BCMモード）
PWM_PIN = 17
# PWM周波数（Hz）
FREQUENCY = 1000

# GPIOの初期設定
GPIO.setmode(GPIO.BCM)
GPIO.setup(PWM_PIN, GPIO.OUT)
GPIO.setup(9, GPIO.OUT)
GPIO.output(9, GPIO.HIGH)

# PWMインスタンスの生成
pwm = GPIO.PWM(PWM_PIN, FREQUENCY)

# デューティ比 0% でPWM出力開始
pwm.start(0)

try:
    print("PWM出力を開始します（Ctrl+Cで終了）")
    while True:
        pwm.ChangeDutyCycle(50)  # デューティ比を50%に設定
        time.sleep(2)  # 2秒間待機
        pwm.ChangeDutyCycle(100)  # デューティ比を100%に設定
        time.sleep(2)  # 2秒間待機

except KeyboardInterrupt:
    print("\n終了処理を実行中...")

finally:
    # PWMを停止し、GPIOの設定をリセット
    pwm.stop()
    GPIO.cleanup()