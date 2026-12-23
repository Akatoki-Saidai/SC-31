import time
import math
import threading
from datetime import datetime
from pathlib import Path

import lgpio
import pandas as pd
from smbus2 import SMBus


# ==========================================
# CONFIG
# ==========================================

I2C_BUS = 1
I2C_ADDRESS = 0x0E

MAG_SENSITIVITY = 0.042
DECLINATION_DEG = -6.5

PWM_VALUES = [20, 40, 60, 80, 100]

TEST_DURATION = 15.0
SAMPLE_INTERVAL = 0.01
REST_DURATION = 2.0

PWM_FREQUENCY = 1000

# エンコーダの4逓倍カウント数 / 車輪1回転
# 実際のギア比・エンコーダ仕様から設定する
ENCODER_CPR_A = 20
ENCODER_CPR_B = 20

# Motor GPIO
MOTOR_A_IN1 = 17
MOTOR_A_IN2 = 27

MOTOR_B_IN1 = 4
MOTOR_B_IN2 = 18

# Encoder GPIO
ENCODER_A1 = 10
ENCODER_A2 = 22

ENCODER_B1 = 23
ENCODER_B2 = 24

OUTPUT_FILE = Path(
    f"magnetic_test_{datetime.now():%Y%m%d_%H%M%S}.csv"
)


# ==========================================
# BM1422AGMV
# ==========================================

class BM1422:

    def __init__(self, bus):
        self.bus = bus

        device_id = self.bus.read_byte_data(
            I2C_ADDRESS, 0x0F
        )

        if device_id != 0x41:
            raise RuntimeError(
                f"BM1422AGMV not detected: {device_id:#04x}"
            )

        self.bus.write_byte_data(
            I2C_ADDRESS, 0x1B, 0xC8
        )

        self.bus.write_byte_data(
            I2C_ADDRESS, 0x5C, 0x00
        )

        self.bus.write_byte_data(
            I2C_ADDRESS, 0x5D, 0x00
        )

        self.bus.write_byte_data(
            I2C_ADDRESS, 0x1C, 0x0C
        )

        self.bus.write_byte_data(
            I2C_ADDRESS, 0x1D, 0x40
        )

        time.sleep(0.1)

    def read(self):

        data = self.bus.read_i2c_block_data(
            I2C_ADDRESS, 0x10, 6
        )

        values = [
            int.from_bytes(
                bytes(data[i:i + 2]),
                "little",
                signed=True
            )
            for i in range(0, 6, 2)
        ]

        return [
            v * MAG_SENSITIVITY
            for v in values
        ]


# ==========================================
# ENCODER
# ==========================================

class Encoder:

    TRANSITIONS = {
        (0, 1): 1,
        (1, 3): 1,
        (3, 2): 1,
        (2, 0): 1,

        (1, 0): -1,
        (3, 1): -1,
        (2, 3): -1,
        (0, 2): -1,
    }

    def __init__(self, chip, pin_a, pin_b, cpr):

        self.chip = chip
        self.pin_a = pin_a
        self.pin_b = pin_b
        self.cpr = cpr

        self.count = 0
        self.lock = threading.Lock()

        lgpio.gpio_claim_alert(
            chip, pin_a, lgpio.BOTH_EDGES
        )

        lgpio.gpio_claim_alert(
            chip, pin_b, lgpio.BOTH_EDGES
        )

        self.state = self._read_state()

        self.callback_a = lgpio.callback(
            chip, pin_a, lgpio.BOTH_EDGES,
            self._callback
        )

        self.callback_b = lgpio.callback(
            chip, pin_b, lgpio.BOTH_EDGES,
            self._callback
        )

    def _read_state(self):

        a = lgpio.gpio_read(
            self.chip, self.pin_a
        )

        b = lgpio.gpio_read(
            self.chip, self.pin_b
        )

        return (a << 1) | b

    def _callback(self, chip, gpio, level, tick):

        if level not in (0, 1):
            return

        with self.lock:

            new_state = self._read_state()

            self.count += self.TRANSITIONS.get(
                (self.state, new_state), 0
            )

            self.state = new_state

    def get_count(self):

        with self.lock:
            return self.count

    def close(self):

        self.callback_a.cancel()
        self.callback_b.cancel()


# ==========================================
# MOTOR CONTROL
# ==========================================

class MotorController:

    def __init__(self, chip):

        self.chip = chip

        self.pins = [
            MOTOR_A_IN1,
            MOTOR_A_IN2,
            MOTOR_B_IN1,
            MOTOR_B_IN2,
        ]

        for pin in self.pins:
            lgpio.gpio_claim_output(
                chip, pin, 0
            )

    def _set_motor(self, in1, in2, speed):

        speed = max(-100, min(100, speed))

        # PWM停止
        lgpio.tx_pwm(
            self.chip, in1, PWM_FREQUENCY, 0
        )

        lgpio.tx_pwm(
            self.chip, in2, PWM_FREQUENCY, 0
        )

        if speed > 0:

            lgpio.tx_pwm(
                self.chip,
                in1,
                PWM_FREQUENCY,
                speed
            )

        elif speed < 0:

            lgpio.tx_pwm(
                self.chip,
                in2,
                PWM_FREQUENCY,
                abs(speed)
            )

    def control(self, status, pwm):

        if status == "forward":
            a, b = pwm, pwm

        elif status == "backward":
            a, b = -pwm, -pwm

        elif status == "turn_right":
            a, b = pwm, -pwm

        elif status == "turn_left":
            a, b = -pwm, pwm

        else:
            a, b = 0, 0

        self._set_motor(
            MOTOR_A_IN1,
            MOTOR_A_IN2,
            a
        )

        self._set_motor(
            MOTOR_B_IN1,
            MOTOR_B_IN2,
            b
        )

    def stop(self):

        self.control("stop", 0)


# ==========================================
# MAGNETIC CALCULATION
# ==========================================

def calculate_magnitude(x, y, z):

    return math.sqrt(
        x*x + y*y + z*z
    )


def calculate_heading(x, y):

    heading = math.degrees(
        math.atan2(-y, x)
    )

    return (
        heading + DECLINATION_DEG
    ) % 360


# ==========================================
# MEASUREMENT
# ==========================================

def measure(
    sensor,
    motor,
    encoder_a,
    encoder_b,
    status,
    pwm,
    duration,
    writer
):

    print(
        f"START: {status}, PWM={pwm}%"
    )

    motor.control(status, pwm)

    start = time.monotonic()
    previous_time = start

    previous_a = encoder_a.get_count()
    previous_b = encoder_b.get_count()

    try:

        while True:

            loop_start = time.monotonic()
            elapsed = loop_start - start

            if elapsed >= duration:
                break

            timestamp = datetime.now().isoformat(
                timespec="microseconds"
            )

            count_a = encoder_a.get_count()
            count_b = encoder_b.get_count()

            dt = loop_start - previous_time

            delta_a = count_a - previous_a
            delta_b = count_b - previous_b

            if dt > 0:

                cps_a = delta_a / dt
                cps_b = delta_b / dt

            else:
                cps_a = 0.0
                cps_b = 0.0

            rps_a = (
                cps_a / ENCODER_CPR_A
                if ENCODER_CPR_A
                else float("nan")
            )

            rps_b = (
                cps_b / ENCODER_CPR_B
                if ENCODER_CPR_B
                else float("nan")
            )

            previous_a = count_a
            previous_b = count_b
            previous_time = loop_start

            try:

                x, y, z = sensor.read()

                magnitude = calculate_magnitude(
                    x, y, z
                )

                heading = calculate_heading(
                    x, y
                )

                error = ""

            except OSError as e:

                x = y = z = float("nan")
                magnitude = float("nan")
                heading = float("nan")

                error = str(e)

            writer.append({

                "datetime": timestamp,
                "elapsed_s": elapsed,

                "status": status,
                "pwm": pwm,

                "x": x,
                "y": y,
                "z": z,

                "magnitude": magnitude,
                "heading_deg": heading,

                "encoder_count_a": count_a,
                "encoder_count_b": count_b,

                "encoder_cps_a": cps_a,
                "encoder_cps_b": cps_b,

                "rps_a": rps_a,
                "rps_b": rps_b,

                "error": error,
            })

            remaining = (
                SAMPLE_INTERVAL
                - (time.monotonic() - loop_start)
            )

            if remaining > 0:
                time.sleep(remaining)

    finally:
        motor.stop()

    print(
        f"END: {status}, PWM={pwm}%"
    )


# ==========================================
# MAIN
# ==========================================

def main():

    records = []

    chip = None
    motor = None
    encoder_a = None
    encoder_b = None

    try:

        with SMBus(I2C_BUS) as bus:

            sensor = BM1422(bus)

            chip = lgpio.gpiochip_open(0)

            motor = MotorController(chip)

            encoder_a = Encoder(
                chip,
                ENCODER_A1,
                ENCODER_A2,
                ENCODER_CPR_A
            )

            encoder_b = Encoder(
                chip,
                ENCODER_B1,
                ENCODER_B2,
                ENCODER_CPR_B
            )

            # Baseline
            measure(
                sensor, motor,
                encoder_a, encoder_b,
                "stop", 0,
                TEST_DURATION,
                records
            )

            statuses = [
                "forward",
                "backward",
                "turn_right",
                "turn_left",
            ]

            for status in statuses:

                for pwm in PWM_VALUES:

                    measure(
                        sensor, motor,
                        encoder_a, encoder_b,
                        status, pwm,
                        TEST_DURATION,
                        records
                    )

                    time.sleep(REST_DURATION)

            # Final baseline
            measure(
                sensor, motor,
                encoder_a, encoder_b,
                "stop", 0,
                TEST_DURATION,
                records
            )

    except KeyboardInterrupt:

        print("Interrupted by user")

    finally:

        if motor is not None:
            motor.stop()

        if encoder_a is not None:
            encoder_a.close()

        if encoder_b is not None:
            encoder_b.close()

        if chip is not None:
            lgpio.gpiochip_close(chip)

        if records:

            df = pd.DataFrame(records)

            df.to_csv(
                OUTPUT_FILE,
                index=False,
                encoding="utf-8-sig"
            )

            print(
                f"CSV saved: {OUTPUT_FILE}"
            )

            print(
                f"Samples: {len(df)}"
            )


if __name__ == "__main__":
    main()