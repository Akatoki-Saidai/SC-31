import RPi.GPIO as GPIO
import time

SERVO_PIN = 12  # BCM番号（ハードウェアPWM対応ピン例）
FREQUENCY = 50  # 50Hz (周期20ms)

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(SERVO_PIN, GPIO.OUT)

pwm = GPIO.PWM(SERVO_PIN, FREQUENCY)
pwm.start(0)


def set_angle(angle):
  # -90度〜+90度を 0.5ms〜2.4ms（20ms周期で 2.5%〜12%）に変換する目安
  pulse_ms = 1.45 + (angle / 90.0) * 0.95
  duty = (pulse_ms / 20.0) * 100.0
  pwm.ChangeDutyCycle(duty)


try:
  print("サーボ動作開始（Ctrl+Cで停止）")
  while True:
    set_angle(-90)
    time.sleep(1)
    set_angle(0)
    time.sleep(1)
    set_angle(90)
    time.sleep(1)
except KeyboardInterrupt:
  print("\n停止します")
finally:
  pwm.stop()
  GPIO.cleanup()
