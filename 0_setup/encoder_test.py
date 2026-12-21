import RPi.GPIO as GPIO
import time
import threading

# ===== GPIO =====

NSLEEP = 9

AIN1 = 17
AIN2 = 27

BIN1 = 4
BIN2 = 18

ENC_A1 = 10
ENC_A2 = 22

ENC_B1 = 23
ENC_B2 = 24

# ===== 設定 =====

PWM_FREQ = 1000
DUTY = 50
RUN_TIME = 10

GEAR_RATIO = 250
ENCODER_CPR = 20

COUNTS_PER_REV = GEAR_RATIO * ENCODER_CPR

# ===== GPIO初期化 =====

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

motor_pins = [AIN1, AIN2, BIN1, BIN2]

for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT, initial=GPIO.LOW)

GPIO.setup(NSLEEP, GPIO.OUT, initial=GPIO.LOW)

encoder_pins = [ENC_A1, ENC_A2, ENC_B1, ENC_B2]

for pin in encoder_pins:
    GPIO.setup(pin, GPIO.IN)

# ===== エンコーダ =====

counts = [0, 0]
lock = threading.Lock()

def encoder_callback(channel):
    with lock:
        if channel in (ENC_A1, ENC_A2):
            counts[0] += 1

        elif channel in (ENC_B1, ENC_B2):
            counts[1] += 1

for pin in encoder_pins:
    try:
        GPIO.add_event_detect(
            pin,
            GPIO.BOTH,
            callback=encoder_callback
        )
        print(f"GPIO{pin}: 割り込み登録成功")

    except RuntimeError as e:
        print(f"GPIO{pin}: 割り込み登録失敗: {e}")

# ===== PWM初期化 =====

pwm_a = GPIO.PWM(AIN1, PWM_FREQ)
pwm_b = GPIO.PWM(BIN1, PWM_FREQ)

pwm_a.start(0)
pwm_b.start(0)

try:
    # DRV8411起動
    GPIO.output(NSLEEP, GPIO.HIGH)
    time.sleep(0.01)

    # 正転方向
    GPIO.output(AIN2, GPIO.LOW)
    GPIO.output(BIN2, GPIO.LOW)

    # モーター駆動
    pwm_a.ChangeDutyCycle(DUTY)
    pwm_b.ChangeDutyCycle(DUTY)

    print("Motor A/B started")
    print(f"DUTY: {DUTY}%")

    start_time = time.monotonic()
    last_time = start_time

    while time.monotonic() - start_time < RUN_TIME:

        time.sleep(1)

        now = time.monotonic()
        dt = now - last_time
        last_time = now

        with lock:
            count_a = counts[0]
            count_b = counts[1]

            counts[0] = 0
            counts[1] = 0

        rps_a = count_a / (COUNTS_PER_REV * dt)
        rps_b = count_b / (COUNTS_PER_REV * dt)

        print(
            f"Motor A: {rps_a:.4f} RPS | "
            f"Motor B: {rps_b:.4f} RPS | "
            f"Count A: {count_a} | "
            f"Count B: {count_b}"
        )

except KeyboardInterrupt:
    print("\nInterrupted")

finally:
    pwm_a.stop()
    pwm_b.stop()

    GPIO.output(AIN1, GPIO.LOW)
    GPIO.output(AIN2, GPIO.LOW)
    GPIO.output(BIN1, GPIO.LOW)
    GPIO.output(BIN2, GPIO.LOW)

    GPIO.output(NSLEEP, GPIO.LOW)

    GPIO.cleanup()

    print("Motor stopped")