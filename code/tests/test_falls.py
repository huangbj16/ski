# Run on a laptop:  python3 -m unittest discover tests
#
# Each test feeds a detector a made-up stream of motion readings, 20 ms apart
# (50 per second, like the device), and checks whether it reports a fall.
import math, sys, os, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import config
import falls

STEP_MS = 20
REST = (0.0, 0.0, 1.0)          # lying still: 1 g straight down
WEIGHTLESS = (0.0, 0.0, 0.1)
JOLT = (0.0, 0.0, 4.0)
SHAKING = (0.0, 0.0, 1.6)
NO_SPIN = (0.0, 0.0, 0.0)
FAST_SPIN = (0.0, 400.0, 0.0)


def ms(milliseconds):
    """How many readings cover this many milliseconds."""
    return milliseconds // STEP_MS


def detects_fall(detector_name, readings):
    """readings: a list of (accel, gyro). True if the detector ever reports a fall."""
    config.FALL_DETECTOR = detector_name
    detector = falls.make_detector(config)
    found = False
    for number, (accel, gyro) in enumerate(readings):
        if detector.update(accel, gyro, number * STEP_MS):
            found = True
    return found


def repeat(accel, count, gyro=NO_SPIN):
    return [(accel, gyro)] * count


class TestDetectors(unittest.TestCase):
    def setUp(self):
        self.original = config.FALL_DETECTOR

    def tearDown(self):
        config.FALL_DETECTOR = self.original

    def test_resting_is_never_a_fall(self):
        for name in falls.DETECTORS:
            self.assertFalse(detects_fall(name, repeat(REST, 200)), name)

    def test_off_ignores_everything(self):
        self.assertFalse(detects_fall("off", repeat(WEIGHTLESS, 10) + repeat(JOLT, 3) + repeat(REST, 200)))

    def test_impact(self):
        self.assertTrue(detects_fall("impact", repeat(REST, 10) + repeat(JOLT, 1)))
        self.assertFalse(detects_fall("impact", repeat(SHAKING, 100)))

    def test_freefall_impact_needs_both(self):
        fall = repeat(REST, 10) + repeat(WEIGHTLESS, ms(200)) + repeat(JOLT, 2) + repeat(REST, 10)
        self.assertTrue(detects_fall("freefall_impact", fall))
        jolt_only = repeat(REST, 10) + repeat(JOLT, 2) + repeat(REST, 10)
        self.assertFalse(detects_fall("freefall_impact", jolt_only))

    def test_freefall_impact_ignores_a_blip_of_weightlessness(self):
        blip = repeat(REST, 10) + repeat(WEIGHTLESS, 1) + repeat(JOLT, 2)
        self.assertFalse(detects_fall("freefall_impact", blip))

    def test_freefall_impact_ignores_an_old_freefall(self):
        late = repeat(WEIGHTLESS, ms(200)) + repeat(REST, ms(2000)) + repeat(JOLT, 2)
        self.assertFalse(detects_fall("freefall_impact", late))

    def test_impact_then_still(self):
        fall = repeat(REST, 10) + repeat(JOLT, 2) + repeat(SHAKING, ms(500)) + repeat(REST, ms(2000))
        self.assertTrue(detects_fall("impact_then_still", fall))

    def test_impact_then_keeps_moving_is_not_a_fall(self):
        bump = repeat(REST, 10) + repeat(JOLT, 2) + repeat(SHAKING, ms(6000)) + repeat(REST, ms(2000))
        self.assertFalse(detects_fall("impact_then_still", bump))

    def test_impact_then_still_waits_long_enough(self):
        too_short = repeat(JOLT, 2) + repeat(REST, ms(config.FALL_STILL_MS) - 5)
        self.assertFalse(detects_fall("impact_then_still", too_short))

    def test_vertical_drop(self):
        fall = repeat(REST, 50) + repeat(WEIGHTLESS, ms(300))
        self.assertTrue(detects_fall("vertical_drop", fall))

    def test_vertical_drop_ignores_a_short_dip(self):
        dip = repeat(REST, 50) + repeat(WEIGHTLESS, ms(60)) + repeat(REST, 100)
        self.assertFalse(detects_fall("vertical_drop", dip))

    def test_speeding_up_sideways_is_not_a_drop(self):
        pushed_sideways = (0.5, 0.0, 1.0)     # 0.5 g forwards, gravity still straight down
        self.assertFalse(detects_fall("vertical_drop", repeat(REST, 50) + repeat(pushed_sideways, ms(2000))))

    def test_tilted_stick_is_not_a_drop(self):
        tilted = (0.7071, 0.0, 0.7071)        # held at 45 degrees, still 1 g in total
        self.assertFalse(detects_fall("vertical_drop", repeat(REST, 50) + repeat(tilted, ms(3000))))

    def test_quick_wrist_turn_is_not_a_drop(self):
        # Turn the stick 90 degrees in 100 ms, with the gyroscope reporting the turn.
        readings = repeat(REST, 50)
        for step in range(1, 6):
            angle = math.radians(90 * step / 5)
            readings.append(((-math.sin(angle), 0.0, math.cos(angle)), (0.0, 900.0, 0.0)))
        readings += repeat((-1.0, 0.0, 0.0), ms(3000))
        self.assertFalse(detects_fall("vertical_drop", readings))

    def test_spin_impact(self):
        fall = repeat(REST, 10) + repeat(REST, 5, FAST_SPIN) + repeat(JOLT, 2)
        self.assertTrue(detects_fall("spin_impact", fall))
        self.assertFalse(detects_fall("spin_impact", repeat(REST, 10, FAST_SPIN)))
        self.assertFalse(detects_fall("spin_impact", repeat(JOLT, 2)))


class TestAlarm(unittest.TestCase):
    def test_alarm_stays_on_then_turns_off(self):
        original = config.FALL_DETECTOR
        config.FALL_DETECTOR = "impact"
        alarm = falls.FallAlarm(config)
        config.FALL_DETECTOR = original

        self.assertTrue(alarm.update(JOLT, NO_SPIN, 0))
        self.assertTrue(alarm.update(REST, NO_SPIN, config.FALL_ALARM_SECONDS * 1000 - 1))
        self.assertFalse(alarm.update(REST, NO_SPIN, config.FALL_ALARM_SECONDS * 1000 + 1))

    def test_unknown_detector_is_reported(self):
        class Settings:
            FALL_DETECTOR = "magic"
        self.assertEqual(len(falls.check_settings(Settings)), 1)


if __name__ == "__main__":
    unittest.main()
