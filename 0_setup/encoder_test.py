import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setup(22, GPIO.IN)

try:
    GPIO.add_event_detect(
        22,
        GPIO.BOTH,
        callback=lambda ch: print("Edge detected")
    )

    print("割り込み登録成功")

    while True:
        time.sleep(1)

finally:
    GPIO.cleanup()