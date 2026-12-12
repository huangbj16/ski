# Talks to the StickS3 and the Joystick Hat.
# Everything that only works on the real device lives here.

import time

import M5
from M5 import BtnA, BtnB, Imu, Power
from hardware import I2C, Pin
from hat import JoystickHat

import config
from signals import to_amount


def start():
    M5.begin()
    # The hat connector's 5V power is off by default on the StickS3.
    Power.setExtOutput(True)
    # The power tests (bench/) switch charging off; make sure it is always back on.
    Power.setBatteryCharge(True)


def read_motion():
    """
    The StickS3's built-in motion sensor.
    Returns (accel, gyro): accel (x, y, z) in g, gyro (x, y, z) in degrees per second.
    """
    return Imu.getAccel(), Imu.getGyro()


class Battery:
    """
    The StickS3 works out its battery percent from the battery voltage, which
    jumps around with the power being used and while charging. So the percent
    shown is an average over the last BATTERY_SMOOTHING_SECONDS.
    "Plugged in" means USB power is present; the charger's own "charging"
    signal flickers on and off too much to show.
    """

    def __init__(self):
        self.percent = None
        self.last_read_ms = None

    def read(self, now_ms):
        """Returns (percent 0-100, plugged_in True/False). now_ms: from Clock.now()."""
        reading = max(0, min(100, Power.getBatteryLevel()))
        if self.percent is None:
            self.percent = reading
        else:
            seconds = (now_ms - self.last_read_ms) / 1000
            blend = min(1.0, seconds / config.BATTERY_SMOOTHING_SECONDS)
            self.percent += (reading - self.percent) * blend
        self.last_read_ms = now_ms
        plugged_in = Power.getVBUSVoltage() > 4000     # USB gives about 5000 mV
        return round(self.percent), plugged_in


class Clock:
    """Milliseconds since start. Unlike time.ticks_ms(), it never wraps back to 0."""

    def __init__(self):
        self.last_tick = time.ticks_ms()
        self.ms = 0

    def now(self):
        tick = time.ticks_ms()
        self.ms += time.ticks_diff(tick, self.last_tick)
        self.last_tick = tick
        return self.ms


class Controller:
    """The joystick hat, the two StickS3 buttons, and the Dual Button Unit."""

    def __init__(self):
        self.i2c = I2C(0, scl=Pin(config.JOYSTICK_SCL_PIN), sda=Pin(config.JOYSTICK_SDA_PIN), freq=100000)
        self.joystick = None
        # Dual Button Unit buttons connect the pin to ground when pressed (read 0).
        # With nothing plugged in, the pull-up keeps them reading "not pressed".
        self.top_button = Pin(config.DUAL_BUTTON_TOP_PIN, Pin.IN, Pin.PULL_UP)
        self.bottom_button = Pin(config.DUAL_BUTTON_BOTTOM_PIN, Pin.IN, Pin.PULL_UP)

    def read(self):
        """
        Returns a dict:
          "x", "y"            joystick, -1.0 to 1.0, right and up positive
          "joystick_click", "button_a", "button_b", "top_button", "bottom_button"   True when held
          "joystick_ok"       False if the joystick can't be read (it then reports centred)
        """
        M5.update()
        controls = {
            "x": 0.0, "y": 0.0, "joystick_click": False, "joystick_ok": False,
            "button_a": BtnA.isPressed(),
            "button_b": BtnB.isPressed(),
            "top_button": self.top_button.value() == 0,
            "bottom_button": self.bottom_button.value() == 0,
        }

        try:
            if self.joystick is None:
                self.joystick = JoystickHat(self.i2c, config.JOYSTICK_I2C_ADDRESS)
            raw_x = self.joystick.get_x()
            raw_y = self.joystick.get_y()
            click = self.joystick.get_button_status()
        except Exception:
            self.joystick = None  # try to reconnect next time
            return controls

        x = to_amount(raw_x, config.JOYSTICK_MAX_READING, config.JOYSTICK_DEADZONE)
        y = to_amount(raw_y, config.JOYSTICK_MAX_READING, config.JOYSTICK_DEADZONE)
        controls["x"] = -x if config.JOYSTICK_FLIP_X else x
        controls["y"] = -y if config.JOYSTICK_FLIP_Y else y
        controls["joystick_click"] = bool(click)
        controls["joystick_ok"] = True
        return controls


def set_motor(name, strength):
    """
    Placeholder for the real motors: set motor `name` to `strength` (0-100).
    For now the screen shows what each motor would be doing.
    When motors arrive, drive them from here (e.g. a PWM pin per motor).
    """
    pass
