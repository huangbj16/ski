import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from battery import BatteryMonitor


class BatteryMonitorTests(unittest.TestCase):
    def test_silent_when_healthy(self):
        m = BatteryMonitor()
        self.assertFalse(any(m.update(t * 5000, 80, False) for t in range(50)))

    def test_warns_once_then_repeats(self):
        m = BatteryMonitor(smoothing_ms=0)
        hits = [t for t in range(0, 130000, 5000) if m.update(t, 15, False)]
        self.assertEqual(hits, [0, 60000, 120000])

    def test_critical_repeats_faster(self):
        m = BatteryMonitor(smoothing_ms=0)
        hits = [t for t in range(0, 45000, 5000) if m.update(t, 5, False)]
        self.assertEqual(hits, [0, 20000, 40000])

    def test_plugged_in_is_silent(self):
        m = BatteryMonitor(smoothing_ms=0)
        self.assertFalse(m.update(0, 5, True))

    def test_smoothing_ignores_brief_sag(self):
        m = BatteryMonitor()
        m.update(0, 60, False)
        self.assertFalse(m.update(1000, 5, False))   # cold-load dip for 1 s

    def test_sustained_drop_warns(self):
        m = BatteryMonitor()
        m.update(0, 60, False)
        self.assertTrue(any(m.update(t, 5, False) for t in range(5000, 120000, 5000)))


if __name__ == "__main__":
    unittest.main()
