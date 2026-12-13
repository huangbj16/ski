# Run on a laptop:  python3 -m unittest discover tests
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import config
import vibraforge


def make_ad(ad_type, payload):
    return bytes((1 + len(payload), ad_type)) + payload


class TestVibraForgeProtocol(unittest.TestCase):
    def test_default_motors_config_valid(self):
        self.assertEqual(vibraforge.check_motors(config.MOTORS), [])

    def test_strength_to_duty_matches_amplitude_curve(self):
        self.assertEqual(vibraforge.strength_to_duty(0), 0)
        self.assertEqual(vibraforge.strength_to_duty(-10), 0)
        # 30% is closest to 27% (duty 10) vs 35% (duty 11)
        self.assertEqual(vibraforge.strength_to_duty(30), 10)
        # 60% is closest to 59% (duty 13)
        self.assertEqual(vibraforge.strength_to_duty(60), 13)
        # 100% -> duty 15
        self.assertEqual(vibraforge.strength_to_duty(100), 15)

    def test_encode_motor_matches_arduino_firmware(self):
        # Cross-check against VibraForge Python_Test.py create_command(addr, mode, duty, freq)
        # chain 0, addr 2, strong (duty=15, mode=1), freq=2 (170 Hz)
        frame = vibraforge.encode_motor(chain=0, addr=2, strength=100, freq=2)
        self.assertEqual(frame, bytes((0x01, 0x42, 0x80 | (15 << 3) | 2)))

        # chain 2, addr 0, stop (strength=0 -> duty=0, mode=0), freq=2
        stop = vibraforge.encode_motor(chain=2, addr=0, strength=0, freq=2)
        self.assertEqual(stop, bytes((2 << 2, 0x40, 0x80 | 2)))

    def test_encode_batch_fits_default_ble_mtu(self):
        strengths = {name: 60 for name in config.MOTORS}
        payload = vibraforge.encode_batch(strengths, config.MOTORS, config.VIBRAFORGE_FREQ)
        self.assertEqual(len(payload), 3 * len(config.MOTORS))
        self.assertLessEqual(len(payload), 20)  # fits default 23-byte ATT MTU

    def test_diff_motors(self):
        first = {"a": 0, "b": 60}
        self.assertEqual(vibraforge.diff_motors(first, None), first)
        self.assertEqual(vibraforge.diff_motors({"a": 0, "b": 60}, first), {})
        self.assertEqual(vibraforge.diff_motors({"a": 100, "b": 60}, first), {"a": 100})

    def test_adv_matches_qtpy_and_xiao_and_service_uuid(self):
        svc_le = vibraforge.uuid_to_le_bytes(config.VIBRAFORGE_SERVICE_UUID)
        names = config.VIBRAFORGE_NAMES

        # Matches QT Py by complete name
        adv_qtpy = make_ad(0x09, b"QT Py ESP32-S3")
        self.assertTrue(vibraforge.adv_matches(adv_qtpy, svc_le, names))

        # Matches Seeed XIAO by complete name
        adv_xiao = make_ad(0x09, b"XIAO ESP32-S3")
        self.assertTrue(vibraforge.adv_matches(adv_xiao, svc_le, names))

        # Matches either board by advertised 128-bit service UUID alone
        adv_uuid = make_ad(0x01, b"\x06") + make_ad(0x07, svc_le)
        self.assertTrue(vibraforge.adv_matches(adv_uuid, svc_le, names))

        # Rejects unrelated BLE devices
        adv_other = make_ad(0x09, b"Other Device") + make_ad(0x07, b"\x00" * 16)
        self.assertFalse(vibraforge.adv_matches(adv_other, svc_le, names))

    def test_check_motors_catches_bad_entries(self):
        bad = {
            "a": {"x": 0, "y": 0, "chain": 0, "addr": 0},
            "b": {"x": 0, "y": 0, "chain": 0, "addr": 0},
            "c": {"x": 0, "y": 0, "chain": 4, "addr": 16},
        }
        problems = vibraforge.check_motors(bad)
        self.assertEqual(len(problems), 3)


if __name__ == "__main__":
    unittest.main()
