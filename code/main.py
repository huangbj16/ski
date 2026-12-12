# Ski guide controller: read the joystick and motion sensor, decide which motors buzz, show it.
# To change behaviour, edit config.py - not this file.

import time

import config
import device
import falls
import screen
import signals


def is_held(button_name, controls):
    """Is the button called button_name (e.g. "button_b", or None for no button) held down?"""
    return controls.get(button_name, False)


def find_problems():
    problems = signals.check_profiles(config.PROFILES, config.STRENGTHS, config.PULSES, config.PROFILE_BUTTON)
    problems += falls.check_settings(config)
    return problems


class Guide:
    """
    Everything the controller does, one update at a time.
    The power tests (bench/) run this too, so they measure the real program.
    """

    def __init__(self):
        self.controller = device.Controller()
        self.clock = device.Clock()
        self.fall_alarm = falls.FallAlarm(config)
        self.battery = device.Battery()
        self.display = screen.Screen()

        self.use_profile(0)
        self.profile_button_was_held = False
        self.battery_checked_at = None

    def update(self):
        """Read the controls, decide which motors buzz, buzz them and show it.
        Returns the motor strengths, e.g. {"left_arm": 60, ...}."""
        controls = self.controller.read()
        accel, gyro = device.read_motion()
        now = self.clock.now()

        self.switch_profile_if_pressed(controls)

        connected = controls["joystick_ok"] and not is_held(config.FAKE_DISCONNECT_BUTTON, controls)
        fall_detected = self.fall_alarm.update(accel, gyro, now)

        inputs = signals.make_inputs(controls, connected, fall_detected)
        running = self.timers.running(self.profile["signals"], inputs, now)
        motor_strengths, active_names = signals.decide(
            running, list(self.profile["motors"]), config.STRENGTHS, config.PULSES)

        for name, strength in motor_strengths.items():
            device.set_motor(name, strength)
        self.display.update(motor_strengths, active_names, connected)

        self.show_battery(now)
        return motor_strengths

    def use_profile(self, number):
        self.profile_number = number
        self.profile = config.PROFILES[number]
        self.timers = signals.SignalTimers()   # start the new profile's signals fresh
        self.display.show_profile(self.profile)

    def switch_profile_if_pressed(self, controls):
        """Side button: move to the next profile (once per press, not while held)."""
        held = is_held(config.PROFILE_BUTTON, controls)
        if held and not self.profile_button_was_held:
            self.use_profile((self.profile_number + 1) % len(config.PROFILES))
        self.profile_button_was_held = held

    def show_battery(self, now):
        """The battery changes slowly, so only check it once a second."""
        if self.battery_checked_at is None or now - self.battery_checked_at >= 1000:
            percent, plugged_in = self.battery.read(now)
            self.display.show_battery(percent, plugged_in)
            self.battery_checked_at = now


def run():
    device.start()

    problems = find_problems()
    if problems:
        screen.show_problems(problems)
        return

    guide = Guide()
    pause_ms = 1000 // config.UPDATES_PER_SECOND
    while True:
        started = time.ticks_ms()
        guide.update()
        time_spent = time.ticks_diff(time.ticks_ms(), started)
        time.sleep_ms(max(0, pause_ms - time_spent))


# Runs when the stick starts. (Importing this file, as the power tests do, doesn't start it.)
if __name__ == "__main__":
    run()
