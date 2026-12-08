# Ski guide controller: read the joystick and motion sensor, decide which motors buzz, show it.
# To change behaviour, edit config.py - not this file.

import time

import config
import device
import falls
import screen
import signals


def is_held(button_name, button_a, button_b):
    """Is the button called button_name ("button_a", "button_b" or None) held down?"""
    held = {"button_a": button_a, "button_b": button_b}
    return held.get(button_name, False)


def find_problems():
    problems = signals.check_profiles(config.PROFILES, config.STRENGTHS, config.PROFILE_BUTTON)
    problems += falls.check_settings(config)
    return problems


def run():
    device.start()

    problems = find_problems()
    if problems:
        screen.show_problems(problems)
        return

    controller = device.Controller()
    clock = device.Clock()
    fall_alarm = falls.FallAlarm(config)
    display = screen.Screen()

    profile_number = 0
    profile = config.PROFILES[profile_number]
    display.show_profile(profile)
    profile_button_was_held = False
    pause_ms = 1000 // config.UPDATES_PER_SECOND

    while True:
        loop_started = clock.now()

        x, y, click, button_a, button_b, joystick_ok = controller.read()
        accel, gyro = device.read_motion()

        # Side button: move to the next profile (once per press, not while held).
        profile_button_held = is_held(config.PROFILE_BUTTON, button_a, button_b)
        if profile_button_held and not profile_button_was_held:
            profile_number = (profile_number + 1) % len(config.PROFILES)
            profile = config.PROFILES[profile_number]
            display.show_profile(profile)
        profile_button_was_held = profile_button_held

        connected = joystick_ok and not is_held(config.FAKE_DISCONNECT_BUTTON, button_a, button_b)
        fall_detected = fall_alarm.update(accel, gyro, clock.now())

        inputs = signals.make_inputs(x, y, click, button_a, button_b, connected, fall_detected)
        motor_strengths, active_names = signals.decide(
            profile["signals"], list(profile["motors"]), config.STRENGTHS, inputs)

        for name, strength in motor_strengths.items():
            device.set_motor(name, strength)
        display.update(motor_strengths, active_names, connected)

        time_spent = clock.now() - loop_started
        time.sleep_ms(max(0, pause_ms - time_spent))


run()
