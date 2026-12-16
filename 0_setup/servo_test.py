import time
import pigpio

SERVO_PIN1 = 12
SERVO_PIN2 = 13
m1 = pigpio.pi()
m2 = pigpio.pi()

def set_angle(angle: float):
    # 0〜180度を 500〜2400us のパルス幅に変換
    angle = max(0.0, min(180.0, angle))
    pulsewidth = int(500 + (angle / 180.0) * (2400 - 500))
    m1.set_servo_pulsewidth(SERVO_PIN1, pulsewidth)
    m2.set_servo_pulsewidth(SERVO_PIN2, pulsewidth)


try:
    while True:
        for deg in [0, 90, 180, 90]:
            set_angle(deg)
            time.sleep(1.0)
finally:
    # 停止後に信号出力をオフ（ジッターや保持電流の抑制）
    m1.set_servo_pulsewidth(SERVO_PIN1, 0)
    m1.stop()
    m2.set_servo_pulsewidth(SERVO_PIN2, 0)
    m2.stop()
