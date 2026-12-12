# Power tests: measure how much current the stick draws, using a USB meter.
# Start one with code/bench/power_test.sh (see code/bench/README.md).
#
# Battery charging is switched OFF while a test runs, so the meter shows only
# what the stick itself uses. It is switched back ON when the test ends,
# even if the test is stopped early or crashes.
#
# Three tests, each adds one thing on top of the one before:
#   "idle"   screen on with a countdown, nothing else running
#   "app"    the real guide program (main.Guide), exactly as it normally runs
#   "radio"  the real guide program, plus sending the motor strengths over
#            ESP-NOW after every update (UPDATES_PER_SECOND times a second)

import time

from M5 import Lcd, Power

import config
import device
import main
import screen

TESTS = ("idle", "app", "radio")
TEST_SECONDS = 180   # how long a test runs unless told otherwise

# ESP-NOW "broadcast" address: every receiver in range hears it. No receiver
# is needed for this test; sending costs the same whether anyone listens.
BROADCAST = b"\xff\xff\xff\xff\xff\xff"

COUNTDOWN_COLOR = 0xFFD000
DONE_COLOR = 0x00C000


def start_radio():
    import espnow
    import network
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    sender = espnow.ESPNow()
    sender.active(True)
    sender.add_peer(BROADCAST)
    return sender


def run(test_name, seconds=TEST_SECONDS):
    if test_name not in TESTS:
        print("Unknown test:", test_name, "- use one of", TESTS)
        return

    device.start()
    Power.setBatteryCharge(False)
    try:
        run_test(test_name, seconds)
    finally:
        Power.setBatteryCharge(True)
        Lcd.fillScreen(config.BACKGROUND_COLOR)
        screen.write_lines(["Done.", "Charging on."], (0, 0, screen.WIDTH, 50), DONE_COLOR)


def run_test(test_name, seconds):
    # No print() here: if the USB cable is swapped mid-test, nothing reads it
    # and printing can stall the stick. The screen shows what's happening.
    clock = device.Clock()
    pause_ms = 1000 // config.UPDATES_PER_SECOND

    Lcd.fillScreen(config.BACKGROUND_COLOR)
    guide = None if test_name == "idle" else main.Guide()
    sender = start_radio() if test_name == "radio" else None

    shown_seconds = None
    while clock.now() < seconds * 1000:
        started = clock.now()

        # The countdown replaces the profile name at the top of the screen.
        seconds_left = seconds - started // 1000
        if seconds_left != shown_seconds:
            text = test_name + " " + str(seconds_left) + "s"
            screen.write_lines([text], screen.PROFILE_AREA, COUNTDOWN_COLOR)
            shown_seconds = seconds_left

        if guide:
            motor_strengths = guide.update()
        if sender:
            # One byte per motor, 0-100, in the order the profile lists them.
            message = bytes(motor_strengths[name] for name in guide.profile["motors"])
            sender.send(BROADCAST, message, False)

        time_spent = clock.now() - started
        time.sleep_ms(max(0, pause_ms - time_spent))
