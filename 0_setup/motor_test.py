import RPi.GPIO as GPIO
import time

NSLEEP_PIN = 9
AIN1_PIN = 12
AIN2_PIN = 4
FREQUENCY = 50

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
        pwm.ChangeDutyCycle(100)
        time.sleep(2)
        pwm.ChangeDutyCycle(50)
        time.sleep(2)

except KeyboardInterrupt:
    print("\n停止します")

finally:
    pwm.stop()
    GPIO.output(NSLEEP_PIN, GPIO.LOW)
    GPIO.cleanup()