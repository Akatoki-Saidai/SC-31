import RPi.GPIO as GPIO
import time

NSLEEP_PIN = 9   # 物理21番
AIN1_PIN = 17    # 物理11番 (PWM)
AIN2_PIN = 27    # 物理13番 (方向制御用: LOW固定で正転)
FREQUENCY = 1000

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

GPIO.setup(NSLEEP_PIN, GPIO.OUT)
GPIO.setup(AIN1_PIN, GPIO.OUT)
GPIO.setup(AIN2_PIN, GPIO.OUT)

# スリープ解除 & 方向設定
GPIO.output(NSLEEP_PIN, GPIO.HIGH)
GPIO.output(AIN2_PIN, GPIO.LOW)

pwm = GPIO.PWM(AIN1_PIN, FREQUENCY)
pwm.start(0)

try:
    print("駆動開始（Ctrl+Cで停止）")
    while True:
        pwm.ChangeDutyCycle(50)
        time.sleep(2)
        pwm.ChangeDutyCycle(100)
        time.sleep(2)

except KeyboardInterrupt:
    print("\n停止します")

finally:
    pwm.stop()
    GPIO.output(NSLEEP_PIN, GPIO.LOW)
    GPIO.cleanup()