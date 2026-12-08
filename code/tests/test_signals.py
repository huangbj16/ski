# Run on a laptop:  python3 -m unittest discover tests
import sys, os, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import config
import signals

PROFILE = config.FIVE_BUZZERS
MOTORS = list(PROFILE["motors"])


def run(x=0.0, y=0.0, click=False, a=False, b=False, connected=True, fall=False):
    inputs = signals.make_inputs(x, y, click, a, b, connected, fall)
    return signals.decide(PROFILE["signals"], MOTORS, config.STRENGTHS, inputs)


class TestDefaultSettings(unittest.TestCase):
    def test_settings_have_no_typos(self):
        self.assertEqual(signals.check_profiles(config.PROFILES, config.STRENGTHS, config.PROFILE_BUTTON), [])

    def test_fall_is_emergency(self):
        strengths, names = run(fall=True)
        self.assertEqual(names, ["FALL"])
        self.assertTrue(all(s == 100 for s in strengths.values()))

    def test_eleven_buzzer_left_reaches_down_the_arm(self):
        profile = config.ELEVEN_BUZZERS
        def strongest(x):
            inputs = signals.make_inputs(x=x)
            strengths, _ = signals.decide(profile["signals"], list(profile["motors"]), config.STRENGTHS, inputs)
            return [m for m, s in strengths.items() if s > 0]
        self.assertEqual(strongest(-0.3), ["left_arm_1"])
        self.assertEqual(strongest(-0.6), ["left_arm_2"])
        self.assertEqual(strongest(-0.9), ["left_arm_3"])

    def test_idle_keeps_pace(self):
        strengths, names = run()
        self.assertEqual(names, ["KEEP PACE"])
        self.assertEqual(strengths["left_arm"], config.STRENGTHS["medium"])
        self.assertEqual(sum(strengths.values()), config.STRENGTHS["medium"])

    def test_connection_lost_is_emergency(self):
        strengths, names = run(connected=False)
        self.assertEqual(names, ["EMERGENCY"])
        self.assertTrue(all(s == 100 for s in strengths.values()))

    def test_push_up_is_emergency(self):
        strengths, names = run(y=0.9)
        self.assertEqual(names, ["EMERGENCY"])

    def test_emergency_beats_everything(self):
        strengths, names = run(y=1.0, a=True, click=True)
        self.assertEqual(names, ["EMERGENCY"])

    def test_stop(self):
        strengths, names = run(a=True)
        self.assertEqual(strengths["right_arm"], 100)
        self.assertIn("STOP", names)

    def test_slow_down_and_speed_up(self):
        self.assertEqual(run(y=-0.8)[0]["left_arm"], config.STRENGTHS["strong"])
        self.assertEqual(run(click=True)[0]["left_arm"], config.STRENGTHS["weak"])

    def test_turns_scale_with_distance(self):
        self.assertEqual(run(x=-0.4)[0]["chest_left"], config.STRENGTHS["weak"])
        self.assertEqual(run(x=-0.9)[0]["chest_left"], config.STRENGTHS["strong"])
        self.assertEqual(run(x=0.9)[0]["chest_right"], config.STRENGTHS["strong"])
        self.assertEqual(run(x=0.1)[0]["chest_right"], 0)


class TestCustomSettings(unittest.TestCase):
    def test_order_decides_who_wins(self):
        rules = [
            {"name": "A", "when": "always", "buzz": ["m"], "strength": "weak"},
            {"name": "B", "when": "always", "buzz": ["m"], "strength": "strong"},
        ]
        strengths, names = signals.decide(rules, ["m"], config.STRENGTHS, signals.make_inputs())
        self.assertEqual((strengths["m"], names), (config.STRENGTHS["weak"], ["A"]))

    def test_typos_are_reported(self):
        rules = [
            {"name": "X", "when": "sideways", "buzz": ["nose"], "strength": "loud"},
            {"name": "Y", "when": "up"},
        ]
        problems = signals.check_signals(rules, MOTORS, config.STRENGTHS)
        self.assertEqual(len(problems), 4)

    def test_profile_button_cannot_be_a_signal(self):
        profile = {"name": "P", "motors": {"m": {"x": 0, "y": 0}},
                   "signals": [{"name": "X", "when": "button_b", "buzz": ["m"], "strength": "weak"}]}
        problems = signals.check_profiles([profile], config.STRENGTHS, "button_b")
        self.assertEqual(len(problems), 1)

    def test_empty_profiles(self):
        self.assertEqual(len(signals.check_profiles([], config.STRENGTHS, "button_b")), 1)

    def test_deadzone(self):
        self.assertEqual(signals.to_amount(5, 127, 0.1), 0.0)
        self.assertEqual(signals.to_amount(-200, 127, 0.1), -1.0)


if __name__ == "__main__":
    unittest.main()
