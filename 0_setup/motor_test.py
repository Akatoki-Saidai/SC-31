import RPi.GPIO as GPIO
import pigpio
import time

# 使用するGPIOピン番号（BCMモード）
M1_PIN = 18
M2_PIN = 27
nSLEEP = 9
# PWM周波数（Hz）
FREQUENCY = 1000

# GPIOの初期設定
GPIO.setmode(GPIO.BCM)
GPIO.setup(M1_PIN, GPIO.OUT)
GPIO.setup(M2_PIN, GPIO.OUT)
GPIO.setup(nSLEEP, GPIO.OUT)
GPIO.output(nSLEEP, GPIO.HIGH)  # nSLEEPピンをHIGHに設定してモータードライバを有効化
# PWMインスタンスの生成
m1 = GPIO.PWM(M1_PIN, FREQUENCY)
m2 = GPIO.PWM(M2_PIN, FREQUENCY)

# デューティ比 0% でPWM出力開始
m1.start(0)
m2.start(0)

SERVO_PIN1 = 12
SERVO_PIN2 = 13
s1 = pigpio.pi()
s2 = pigpio.pi()

def set_angle(angle: float):
    # 0〜180度を 500〜2400us のパルス幅に変換
    angle = max(0.0, min(180.0, angle))
    pulsewidth = int(500 + (angle / 180.0) * (2400 - 500))
    s1.set_servo_pulsewidth(SERVO_PIN1, pulsewidth)
    s2.set_servo_pulsewidth(SERVO_PIN2, pulsewidth)

try:
    print("PWM出力を開始します（Ctrl+Cで終了）")
    while True:
        m1.ChangeDutyCycle(100)  # デューティ比を100%に設定
        m2.ChangeDutyCycle(100)  # デューティ比を100%に設定
        time.sleep(2)  # 2秒間待機
        for deg in [0, 90, 180, 90]:
            set_angle(deg)
            time.sleep(1.0)
except KeyboardInterrupt:
    print("\n終了処理を実行中...")

finally:
    # PWMを停止し、GPIOの設定をリセット
    m1.stop()
    m2.stop()
    # 停止後に信号出力をオフ（ジッターや保持電流の抑制）
    s1.set_servo_pulsewidth(SERVO_PIN1, 0)
    s1.stop()
    s2.set_servo_pulsewidth(SERVO_PIN2, 0)
    s2.stop()
    GPIO.cleanup()