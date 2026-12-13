# Run on a laptop:  python3 -m unittest discover tests
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import config
import signals


class TestSignalsHelpers(unittest.TestCase):
    def test_order_decides_who_wins(self):
        rules = [
            {"name": "A", "when": "always", "buzz": ["m"], "strength": "weak"},
            {"name": "B", "when": "always", "buzz": ["m"], "strength": "strong"},
        ]
        strengths, names = signals.decide(
            rules,
            ["m"],
            config.STRENGTHS,
            signals.make_inputs(0, 0, False, False, False, True),
        )
        self.assertEqual((strengths["m"], names), (config.STRENGTHS["weak"], ["A"]))

    def test_typos_are_reported(self):
        rules = [
            {"name": "X", "when": "sideways", "buzz": ["nose"], "strength": "loud"},
            {"name": "Y", "when": "up"},
        ]
        problems = signals.check_settings(rules, list(config.MOTORS), config.STRENGTHS)
        self.assertEqual(len(problems), 4)

    def test_deadzone(self):
        self.assertEqual(signals.to_amount(5, 127, 0.1), 0.0)
        self.assertEqual(signals.to_amount(-200, 127, 0.1), -1.0)


if __name__ == "__main__":
    unittest.main()
