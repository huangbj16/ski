# Run on a laptop:  python3 -m unittest discover tests
import sys, os, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import config
import signals

STRONG = config.STRENGTHS["strong"]
WEAK = config.STRENGTHS["weak"]


class Rig:
    """Plays a profile the way main.py does: one update at a time, with a clock."""

    def __init__(self, profile):
        self.profile = profile
        self.timers = signals.SignalTimers()

    def at(self, now_ms, connected=True, fall=False, **controls):
        inputs = signals.make_inputs(controls, connected, fall)
        running = self.timers.running(self.profile["signals"], inputs, now_ms)
        return signals.decide(running, list(self.profile["motors"]), config.STRENGTHS, config.PULSES)


def once(profile, **controls):
    return Rig(profile).at(0, **controls)


def buzzing(strengths):
    return sorted(m for m, s in strengths.items() if s > 0)


class TestSettings(unittest.TestCase):
    def test_settings_have_no_typos(self):
        problems = signals.check_profiles(
            config.PROFILES, config.STRENGTHS, config.PULSES, config.PROFILE_BUTTON)
        self.assertEqual(problems, [])

    def test_every_plan_has_connection_and_fall_alarms_first(self):
        for plan in config.PROFILES:
            self.assertEqual(plan["signals"][:2], [config.CONNECTION_ALARM, config.FALL_ALARM], plan["name"])


class TestTiming(unittest.TestCase):
    def test_connection_alarm_buzzes_everything_for_two_seconds(self):
        rig = Rig(config.PLAN_1)
        strengths, names = rig.at(0, connected=False)
        self.assertEqual(names, ["NO CONNECTION"])
        self.assertTrue(all(s == STRONG for s in strengths.values()))
        self.assertEqual(rig.at(1900, connected=False)[1], ["NO CONNECTION"])
        self.assertEqual(rig.at(2100, connected=False)[1], [])   # still lost, but alarm is over

    def test_lasts_keeps_going_after_release(self):
        rig = Rig(config.PLAN_1)
        rig.at(0, y=1.0)                                  # push up: emergency stop
        strengths, names = rig.at(500)                    # let go
        self.assertIn("EMERGENCY STOP", names)
        self.assertEqual(strengths["right_arm"], STRONG)
        self.assertEqual(rig.at(1100)[0]["right_arm"], 0)

    def test_lasts_starts_again_on_a_new_press(self):
        rig = Rig(config.PLAN_1)
        rig.at(0, y=1.0)
        rig.at(1500)
        self.assertEqual(rig.at(2000, y=1.0)[0]["right_arm"], STRONG)

    def test_pulse_goes_on_and_off_and_keeps_the_motor(self):
        rig = Rig(config.PLAN_2)
        on = config.PULSES["fast"]["on_seconds"] * 1000
        self.assertEqual(rig.at(0, joystick_click=True)[0]["left_arm"], STRONG)
        strengths, names = rig.at(on + 10, joystick_click=True, y=0.9)   # "off" part, speed up pushed
        self.assertEqual(strengths["left_arm"], 0)                       # speed up doesn't sneak in
        self.assertIn("STOP", names)

    def test_signal_without_lasts_stops_on_release(self):
        rig = Rig(config.PLAN_1)
        self.assertEqual(rig.at(0, x=-0.9)[0]["chest_left"], STRONG)
        self.assertEqual(rig.at(20)[0]["chest_left"], 0)


class TestButtons(unittest.TestCase):
    def test_single_buttons_dont_count_when_both_are_pressed(self):
        inputs = signals.make_inputs({"top_button": True, "bottom_button": True})
        self.assertEqual((inputs["top_button"], inputs["bottom_button"], inputs["both_buttons"]), (0.0, 0.0, 1.0))
        self.assertEqual(inputs["any_button"], 1.0)

    def test_nothing_pressed(self):
        strengths, names = once(config.PLAN_3)
        self.assertEqual((buzzing(strengths), names), ([], []))


class TestPlans(unittest.TestCase):
    def test_plan_1(self):
        p = config.PLAN_1
        self.assertEqual(once(p, x=-0.4)[0]["chest_left"], WEAK)
        self.assertEqual(once(p, x=0.9)[0]["chest_right"], STRONG)
        self.assertEqual(once(p, top_button=True)[0]["left_arm"], WEAK)        # speed up
        self.assertEqual(once(p, bottom_button=True)[0]["left_arm"], STRONG)   # slow down
        self.assertEqual(once(p, y=-0.8)[1], ["STOP"])
        self.assertEqual(buzzing(once(p, y=0.8)[0]), ["right_arm"])           # emergency stop

    def test_plan_2(self):
        p = config.PLAN_2
        self.assertEqual(once(p, y=0.5)[0]["left_arm"], WEAK)                  # speed up
        self.assertEqual(once(p, y=-0.5)[0]["left_arm"], STRONG)               # slow down
        for button in ("top_button", "bottom_button"):
            self.assertEqual(once(p, **{button: True})[1], ["EMERGENCY STOP"])
        self.assertEqual(once(p, top_button=True, bottom_button=True)[1], ["EMERGENCY STOP"])
        self.assertEqual(once(p, joystick_click=True)[1], ["STOP"])

    def test_plan_3(self):
        p = config.PLAN_3
        self.assertEqual(once(p, top_button=True)[1], ["SPEED UP"])
        self.assertEqual(once(p, bottom_button=True)[1], ["SLOW DOWN"])
        self.assertEqual(buzzing(once(p, top_button=True, bottom_button=True)[0]), ["right_arm"])
        self.assertEqual(buzzing(once(p, y=0.6)[0]), ["chest_middle"])

    def test_plan_4(self):
        p = config.PLAN_4
        self.assertEqual(buzzing(once(p, top_button=True)[0]), ["left_arm"])
        self.assertEqual(buzzing(once(p, x=0.5)[0]), ["right_arm"])
        for controls in ({"top_button": True, "bottom_button": True}, {"y": 0.9}, {"y": -0.9}, {"joystick_click": True}):
            strengths, names = once(p, **controls)
            self.assertEqual((buzzing(strengths), names), (["left_arm", "right_arm"], ["EMERGENCY STOP"]), controls)

    def test_plan_5(self):
        p = config.PLAN_5
        self.assertEqual(once(p, y=-0.15)[1], ["SLOW DOWN"])                    # pulled back at all
        self.assertEqual(once(p, top_button=True)[1], ["SPEED UP"])
        self.assertEqual(once(p, bottom_button=True)[1], ["EMERGENCY STOP"])
        self.assertEqual(once(p, top_button=True, bottom_button=True)[1], ["EMERGENCY STOP"])


class TestCustomSettings(unittest.TestCase):
    def test_order_decides_who_wins(self):
        profile = {"motors": {"m": {}}, "signals": [
            {"name": "A", "when": "always", "buzz": ["m"], "strength": "weak"},
            {"name": "B", "when": "always", "buzz": ["m"], "strength": "strong"},
        ]}
        strengths, names = once(profile)
        self.assertEqual((strengths["m"], names), (WEAK, ["A"]))

    def test_typos_are_reported(self):
        rules = [
            {"name": "X", "when": "sideways", "buzz": ["nose"], "strength": "loud"},
            {"name": "Y", "when": "up"},
            {"name": "Z", "when": "up", "buzz": "all", "strength": "weak", "lasts": "long", "pulse": "wobbly"},
        ]
        problems = signals.check_signals(rules, ["m"], config.STRENGTHS, config.PULSES)
        self.assertEqual(len(problems), 6)

    def test_profile_button_cannot_be_a_signal(self):
        profile = {"name": "P", "motors": {"m": {"x": 0, "y": 0}},
                   "signals": [{"name": "X", "when": "button_b", "buzz": ["m"], "strength": "weak"}]}
        problems = signals.check_profiles([profile], config.STRENGTHS, config.PULSES, "button_b")
        self.assertEqual(len(problems), 1)

    def test_empty_profiles(self):
        self.assertEqual(len(signals.check_profiles([], config.STRENGTHS, config.PULSES, "button_b")), 1)

    def test_deadzone(self):
        self.assertEqual(signals.to_amount(5, 127, 0.1), 0.0)
        self.assertEqual(signals.to_amount(-200, 127, 0.1), -1.0)


if __name__ == "__main__":
    unittest.main()
