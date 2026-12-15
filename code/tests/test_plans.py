# Run on a laptop:  python3 -m unittest discover tests
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import config
import plans
import vibraforge


TEST_MOTORS = ("chest_left", "chest_middle", "chest_right", "left_arm", "right_arm")


def make_engine(steer_mode=1, stop_button=1, both_back_estop=1, **kwargs):
    return plans.PlanEngine(
        motor_names=TEST_MOTORS,
        strengths=config.STRENGTHS,
        steer_mode=steer_mode,
        stop_button=stop_button,
        both_back_estop=both_back_estop,
        **kwargs,
    )


class TestSteeringButtonsAndSetup(unittest.TestCase):
    def test_default_idle_is_silent(self):
        eng = make_engine()
        out, names, slept, woke = eng.step(0, 0, 0, False, False, False, True)
        self.assertEqual(sum(out.values()), 0)
        self.assertEqual(names, ["READY"])
        self.assertFalse(slept or woke)

    def test_optional_idle_pulse_on_left_arm(self):
        eng = make_engine(idle_pulse_enabled=True, idle_pulse_on_ms=250, idle_pulse_period_ms=1500)
        out_on, _, _, _ = eng.step(100, 0, 0, False, False, False, True)
        out_off, _, _, _ = eng.step(400, 0, 0, False, False, False, True)
        self.assertEqual(out_on["left_arm"], config.STRENGTHS["weak"])
        self.assertEqual(out_off["left_arm"], 0)

    def test_steer1_haptix_cutaneous_rabbit_hop(self):
        eng = plans.PlanEngine(motor_names=list(config.MOTORS), strengths=config.STRENGTHS, steer_mode=1)
        t0 = 1000
        tap1, lbl1, _, _ = eng.step(t0, 0.707, 0.707, False, False, False, True)
        gap1 = eng.step(t0 + 50, 0.707, 0.707, False, False, False, True)[0]
        tap2 = eng.step(t0 + 90, 0.707, 0.707, False, False, False, True)[0]
        tap3 = eng.step(t0 + 170, 0.707, 0.707, False, False, False, True)[0]
        pause = eng.step(t0 + 260, 0.707, 0.707, False, False, False, True)[0]
        self.assertIn("RIGHT", lbl1)
        self.assertEqual((tap1["chest_left"], tap1["chest_right"]), (100, 0))
        self.assertEqual((gap1["chest_left"], gap1["chest_right"]), (0, 0))
        self.assertEqual((tap2["chest_left"], tap2["chest_right"]), (0, 100))
        self.assertEqual((tap3["chest_left"], tap3["chest_right"]), (0, 100))
        self.assertEqual((pause["chest_left"], pause["chest_right"]), (0, 0))
        eng_g = plans.PlanEngine(motor_names=list(config.MOTORS), strengths=config.STRENGTHS, steer_mode=1)
        g1 = eng_g.step(2000, 0.40, 0.90, False, False, False, True)[0]
        g2 = eng_g.step(2090, 0.40, 0.90, False, False, False, True)[0]
        g3 = eng_g.step(2170, 0.40, 0.90, False, False, False, True)[0]
        self.assertEqual((g1["chest_left"], g1["chest_right"]), (100, 0))
        self.assertEqual((g2["chest_left"], g2["chest_right"]), (100, 0))
        self.assertEqual((g3["chest_left"], g3["chest_right"]), (0, 100))
        rev1, lbl_l, _, _ = eng.step(t0 + 270, -1.0, 0.0, False, False, False, True)
        self.assertIn("SHARP L", lbl_l)
        self.assertEqual((rev1["chest_left"], rev1["chest_right"]), (100, 0))
        c1, lbl_c, _, _ = eng.step(t0 + 320, 0.0, 0.9, False, False, False, True)
        self.assertIn("STRAIGHT", lbl_c)
        self.assertEqual((c1["chest_left"], c1["chest_right"]), (100, 100))

    def test_steer2_haptix_apparent_motion_swipe(self):
        eng = plans.PlanEngine(motor_names=list(config.MOTORS), strengths=config.STRENGTHS, steer_mode=2)
        t0 = 1000
        lead, lbl, _, _ = eng.step(t0, 0.8, 0.2, False, False, False, True)
        ovlp = eng.step(t0 + 75, 0.8, 0.2, False, False, False, True)[0]
        land = eng.step(t0 + 110, 0.8, 0.2, False, False, False, True)[0]
        rest = eng.step(t0 + 180, 0.8, 0.2, False, False, False, True)[0]
        self.assertIn("SHARP R", lbl)
        self.assertEqual((lead["chest_left"], lead["chest_right"]), (77, 0))
        self.assertEqual((ovlp["chest_left"], ovlp["chest_right"]), (77, 100))
        self.assertEqual((land["chest_left"], land["chest_right"]), (0, 100))
        self.assertEqual((rest["chest_left"], rest["chest_right"]), (0, 0))
        rev, lbl_l, _, _ = eng.step(t0 + 190, -0.5, 0.2, False, False, False, True)
        self.assertIn("SWIPE L", lbl_l)
        self.assertEqual((rev["chest_left"], rev["chest_right"]), (0, 77))

    def test_steer3_two_arm_all_signals(self):
        # 2-ARM + 2-MTR SWIPE (2 left pucks: elbow=left_arm, wrist=left_arm_2):
        eng2 = plans.PlanEngine(
            motor_names=list(config.MOTORS), strengths=config.STRENGTHS,
            steer_mode=3, stop_button=1, both_back_estop=1, speed_mode=2,
        )
        # Up and Down are ignored (never mimic E-Stop!)
        self.assertEqual(sum(eng2.step(50, 0, 1.0, False, False, False, True)[0].values()), 0)
        self.assertEqual(sum(eng2.step(80, 0, -1.0, False, False, False, True)[0].values()), 0)
        # Left = left wrist (left_arm_2) solid d15; Right = right wrist (right_arm) solid d15
        out_l, lbl_l, _, _ = eng2.step(100, -1.0, 0, False, False, False, True)
        self.assertEqual((out_l["left_arm"], out_l["left_arm_2"], out_l["right_arm"]), (0, 100, 0))
        self.assertIn("LEFT", lbl_l)
        out_r, lbl_r, _, _ = eng2.step(200, 1.0, 0, False, False, False, True)
        self.assertEqual((out_r["left_arm"], out_r["left_arm_2"], out_r["right_arm"]), (0, 0, 100))
        self.assertIn("RIGHT", lbl_r)
        # Faster (Blue) = elbow->wrist crescendo swipe (d11->d15) even while turning right!
        out_rf = eng2.step(300, 1.0, 0, False, True, False, True)[0]
        self.assertEqual((out_rf["left_arm"], out_rf["left_arm_2"], out_rf["right_arm"]), (35, 0, 100))
        out_rf2 = eng2.step(375, 1.0, 0, False, True, False, True)[0]
        self.assertEqual((out_rf2["left_arm"], out_rf2["left_arm_2"], out_rf2["right_arm"]), (35, 100, 100))
        # Non-emergency Stop = 3 pulses on left_arm ONLY (left_arm_2=0), overrides Turn Left
        st1, n_st, _, _ = eng2.step(500, -1.0, 0, True, False, False, True)
        self.assertEqual((st1["left_arm"], st1["left_arm_2"]), (100, 0))
        self.assertIn("STOP", n_st)
        # Emergency Stop = BOTH arms (left_arm + left_arm_2 + right_arm) solid d15
        em, names, _, _ = eng2.step(700, 0, 0, False, True, True, True)
        self.assertEqual(names, ["E-STOP"])
        self.assertEqual((em["left_arm"], em["left_arm_2"], em["right_arm"]), (100, 100, 100))

        # 2-ARM + 1-MTR RAMP (1 left puck only -> Left uses left_arm solid d15, Faster/Slower ramp d0<->d15):
        eng1 = plans.PlanEngine(
            motor_names=list(config.MOTORS), strengths=config.STRENGTHS,
            steer_mode=3, stop_button=1, both_back_estop=1, speed_mode=3,
        )
        out_l1 = eng1.step(100, -1.0, 0, False, False, False, True)[0]
        self.assertEqual((out_l1["left_arm"], out_l1["left_arm_2"]), (100, 0))
        # Faster ramps d0 -> d15 while Turn Right stays solid d15 on right_arm
        r0 = eng1.step(200, 1.0, 0, False, True, False, True)[0]
        r10 = eng1.step(500, 1.0, 0, False, True, False, True)[0]   # +300 ms -> d10 (27%)
        r15 = eng1.step(650, 1.0, 0, False, True, False, True)[0]   # +450 ms -> d15 (100%)
        self.assertEqual((r0["left_arm"], r10["left_arm"], r15["left_arm"]), (0, 27, 100))
        self.assertEqual((r0["right_arm"], r10["right_arm"], r15["right_arm"]), (100, 100, 100))
        # Slower ramps d15 -> d0
        s0 = eng1.step(800, 0, 0, False, False, True, True)[0]      # +0 ms   -> d15 (100%)
        s6 = eng1.step(980, 0, 0, False, False, True, True)[0]      # +180 ms -> d9  (21%)
        s15 = eng1.step(1250, 0, 0, False, False, True, True)[0]    # +450 ms -> d0  (0%)
        self.assertEqual((s0["left_arm"], s6["left_arm"], s15["left_arm"]), (100, 21, 0))

    def test_steer4_phantom_power_law_pan(self):
        eng = plans.PlanEngine(motor_names=list(config.MOTORS), strengths=config.STRENGTHS, steer_mode=4)
        # Straight ahead (u=0.5): symmetric power-law d13 (59%) on both chest motors
        c, lbl_c, _, _ = eng.step(100, 0.0, 1.0, False, False, False, True)
        self.assertIn("STRAIGHT", lbl_c)
        self.assertEqual((c["chest_left"], c["chest_right"]), (59, 59))
        # Moderate left (45 deg -> u=0.25): left stronger (d14=77%) than right (d12=46%)
        gl, lbl_gl, _, _ = eng.step(120, -0.5, 0.5, False, False, False, True)
        self.assertIn("SHARP L", lbl_gl)
        self.assertGreater(gl["chest_left"], gl["chest_right"])
        self.assertGreaterEqual(gl["chest_right"], config.STRENGTHS["weak"])
        # Hard left (u=0.0): pure chest_left d15, chest_right OFF
        hl, _, _, _ = eng.step(140, -1.0, 0.0, False, False, False, True)
        self.assertEqual((hl["chest_left"], hl["chest_right"]), (100, 0))
        # Hard right (u=1.0): pure chest_right d15, chest_left OFF
        hr, lbl_hr, _, _ = eng.step(160, 1.0, 0.0, False, False, False, True)
        self.assertIn("SHARP R", lbl_hr)
        self.assertEqual((hr["chest_left"], hr["chest_right"]), (0, 100))

    def test_steer5_dynamic_between_tactor_pan(self):
        eng = plans.PlanEngine(
            motor_names=list(config.MOTORS), strengths=config.STRENGTHS,
            steer_mode=5, dyn_pan_period_ms=1000, dyn_pan_ramp_ms=100,
        )
        # Hard left (on-tactor): solid chest_left d15, chest_right OFF
        hl, lbl_hl, _, _ = eng.step(100, -1.0, 0.0, False, False, False, True)
        self.assertIn("SHARP L", lbl_hl)
        self.assertEqual((hl["chest_left"], hl["chest_right"]), (100, 0))
        # Straight ahead (u=0.5): 400 ms L dwell -> 100 ms L->R ramp -> 400 ms R dwell -> 100 ms R->L ramp
        t0 = 1000
        dl, lbl_c, _, _ = eng.step(t0, 0.0, 1.0, False, False, False, True)
        ramp1 = eng.step(t0 + 450, 0.0, 1.0, False, False, False, True)[0]
        dr = eng.step(t0 + 600, 0.0, 1.0, False, False, False, True)[0]
        ramp2 = eng.step(t0 + 950, 0.0, 1.0, False, False, False, True)[0]
        self.assertIn("STRAIGHT", lbl_c)
        self.assertEqual((dl["chest_left"], dl["chest_right"]), (100, 0))
        self.assertEqual((ramp1["chest_left"], ramp1["chest_right"]), (59, 59))
        self.assertEqual((dr["chest_left"], dr["chest_right"]), (0, 100))
        self.assertEqual((ramp2["chest_left"], ramp2["chest_right"]), (59, 59))
        # Moderate left (45 deg -> u=0.25): dwells 600 ms on L vs 200 ms on R
        eng_l = plans.PlanEngine(
            motor_names=list(config.MOTORS), strengths=config.STRENGTHS,
            steer_mode=5, dyn_pan_period_ms=1000, dyn_pan_ramp_ms=100,
        )
        t1 = 2000
        self.assertEqual(eng_l.step(t1, -0.4, 0.4, False, False, False, True)[0]["chest_left"], 100)
        # Still dwelling on left at +550 ms (dwell_a = 600 ms)
        at550 = eng_l.step(t1 + 550, -0.4, 0.4, False, False, False, True)[0]
        self.assertEqual((at550["chest_left"], at550["chest_right"]), (100, 0))
        # Dwelling on right at +750 ms (600..700 ramp, 700..900 right dwell)
        at750 = eng_l.step(t1 + 750, -0.4, 0.4, False, False, False, True)[0]
        self.assertEqual((at750["chest_left"], at750["chest_right"]), (0, 100))

    def test_stop1_stick_click_stop_and_front_m5_estop(self):
        eng = plans.PlanEngine(
            motor_names=list(config.MOTORS),
            strengths=config.STRENGTHS,
            steer_mode=1,
            stop_button=1,
            both_back_estop=1,
            sleep_timeout_ms=120000,
            sleep_prompt_ms=10000,
        )
        # Back Top (Blue) = 2x weak d10 Faster (0..200, gap 200..320, 320..520); Back Bot (Red) = solid d15 Slower
        f1, n1, _, _ = eng.step(100, 0, 0, False, True, False, True)
        f_gap = eng.step(350, 0, 0, False, True, False, True)[0]
        f2 = eng.step(450, 0, 0, False, True, False, True)[0]
        self.assertEqual((f1["left_arm"], f_gap["left_arm"], f2["left_arm"]), (27, 0, 27))
        self.assertIn("FASTER", n1)
        s1, n2, _, _ = eng.step(500, 0, 0, False, False, True, True)
        self.assertEqual(s1["left_arm"], 100)
        self.assertIn("SLOWER", n2)
        # Stick Click tap buzzes ONE left-arm motor (left_arm only, left_arm_2=0) exactly 3 times!
        st1, ns, _, _ = eng.step(1000, 0, 0, True, False, False, True)   # pulse 1 (0..200)
        gap1 = eng.step(1250, 0, 0, False, False, False, True)[0]        # gap 1 (released)
        st2 = eng.step(1450, 0, 0, False, False, False, True)[0]         # pulse 2 (400..600)
        st3 = eng.step(1850, 0, 0, False, False, False, True)[0]         # pulse 3 (800..1000)
        st_done = eng.step(2250, 0, 0, False, False, False, True)[0]     # NO 4th pulse after release
        self.assertEqual((st1["left_arm"], st1["left_arm_2"]), (100, 0))
        self.assertEqual((gap1["left_arm"], st2["left_arm"], st3["left_arm"], st_done["left_arm"]), (0, 100, 100, 0))
        self.assertEqual((st2["left_arm_2"], st3["left_arm_2"]), (0, 0))
        self.assertIn("STOP", ns)
        # Holding Stop button down continues pulsing past 3 pulses (4th pulse at +1250 ms)
        eng.step(3000, 0, 0, True, False, False, True)
        st4_held = eng.step(4250, 0, 0, True, False, False, True)[0]
        self.assertEqual((st4_held["left_arm"], st4_held["left_arm_2"]), (100, 0))
        eng.step(4300, 0, 0, False, False, False, True)
        # Front M5 = instant 1 s E-Stop on right_arm (also cancels any active 3 s Stop latch)
        eng.step(4500, 0, 0, True, False, False, True)
        eng.step(4600, 0, 0, False, False, False, True)
        em, nem, _, _ = eng.step(5000, 0, 0, False, False, False, True, btn_a=True)
        self.assertEqual(nem, ["E-STOP"])
        self.assertEqual(em["right_arm"], 100)
        self.assertEqual(eng.step(5850, 0, 0, False, False, False, True, btn_a=False)[0]["right_arm"], 100)
        after_em = eng.step(6050, 0, 0, False, False, False, True)[0]
        self.assertEqual((after_em["right_arm"], after_em["left_arm"]), (0, 0))
        # Double-click Stick Click cancels 3 s Stop latch & runs Check OK + 5-motor sweep
        eng.step(7000, 0, 0, True, False, False, True)
        eng.step(7100, 0, 0, False, False, False, True)
        chk, n_chk, _, _ = eng.step(7250, 0, 0, True, False, False, True)
        self.assertEqual(eng.last_check_result, "ok")
        self.assertEqual(n_chk, ["CHECK OK"])
        self.assertEqual(chk["chest_left"], config.STRENGTHS["medium"])
        eng.step(7400, 0, 0, False, False, False, True)
        # After 120 s idle, double-click Stick Click confirms opt-in sleep
        eng.step(128000, 0, 0, False, False, False, True)
        self.assertTrue(eng.sleep_prompt_just_started)
        eng.step(129000, 0, 0, True, False, False, True)
        eng.step(129100, 0, 0, False, False, False, True)
        out_sl, n_sl, slept, _ = eng.step(129250, 0, 0, True, False, False, True)
        self.assertTrue(slept)
        self.assertEqual(n_sl, ["SLEEP"])
        self.assertEqual(sum(out_sl.values()), 0)

    def test_stop2_front_m5_stop_and_stick_click_estop_plus_back_estop_toggle(self):
        # both_back_estop = 2 (OFF): Blue+Red together slows down instead of E-Stop!
        eng = plans.PlanEngine(
            motor_names=list(config.MOTORS),
            strengths=config.STRENGTHS,
            steer_mode=2,
            stop_button=2,
            both_back_estop=2,
        )
        # Front M5 hold = pulsing Stop; Faster (Blue) cancels latched Stop immediately!
        st_on, ns, _, _ = eng.step(100, 0, 0, False, False, False, True, btn_a=True)
        st_off = eng.step(350, 0, 0, False, False, False, True, btn_a=True)[0]
        self.assertEqual((st_on["left_arm"], st_off["left_arm"]), (100, 0))
        self.assertIn("STOP", ns)
        eng.step(500, 0, 0, False, False, False, True, btn_a=False)
        # Both Back triggers with both_back_estop=OFF -> Faster cancels Stop, Red/Slower wins!
        bk, n_bk, _, _ = eng.step(700, 0, 0, False, True, True, True)
        self.assertIn("SLOWER", n_bk)
        self.assertEqual(bk["left_arm"], 100)
        self.assertEqual(bk["right_arm"], 0)
        # Stick Click -> instant 1 s E-Stop on right_arm
        em, nem, _, _ = eng.step(1000, 0, 0, True, False, False, True)
        self.assertEqual(nem, ["E-STOP"])
        self.assertEqual(em["right_arm"], 100)
        eng.step(2200, 0, 0, False, False, False, True)
        # Double-tap Front M5 -> Check OK sweep
        eng.step(3000, 0, 0, False, False, False, True, btn_a=True)
        eng.step(3100, 0, 0, False, False, False, True, btn_a=False)
        chk, n_chk, _, _ = eng.step(3250, 0, 0, False, False, False, True, btn_a=True)
        self.assertEqual(eng.last_check_result, "ok")
        self.assertEqual(n_chk, ["CHECK OK"])
        self.assertEqual(chk["chest_left"], config.STRENGTHS["medium"])

        # With both_back_estop = 1 (ON): Blue+Red together ALSO fires 1 s E-Stop
        eng_on = plans.PlanEngine(
            motor_names=list(config.MOTORS), strengths=config.STRENGTHS,
            steer_mode=2, stop_button=2, both_back_estop=1,
        )
        em2, nem2, _, _ = eng_on.step(100, 0, 0, False, True, True, True)
        self.assertEqual(nem2, ["E-STOP"])
        self.assertEqual(em2["right_arm"], 100)

    def test_speed_mode2_two_motor_left_arm_elbow_wrist_swipe(self):
        eng = plans.PlanEngine(
            motor_names=list(config.MOTORS),
            strengths=config.STRENGTHS,
            steer_mode=1,
            stop_button=1,
            speed_mode=2,
        )
        # Faster (Back Top / Blue): elbow (left_arm) -> wrist (left_arm_2), crescendo d11 (35) -> d15 (100)
        t0 = 1000
        lead_f, lbl_f, _, _ = eng.step(t0, 0, 0, False, True, False, True)
        ovlp_f = eng.step(t0 + 75, 0, 0, False, True, False, True)[0]
        land_f = eng.step(t0 + 110, 0, 0, False, True, False, True)[0]
        rest_f = eng.step(t0 + 180, 0, 0, False, True, False, True)[0]
        self.assertIn("FASTER", lbl_f)
        self.assertEqual((lead_f["left_arm"], lead_f["left_arm_2"]), (35, 0))
        self.assertEqual((ovlp_f["left_arm"], ovlp_f["left_arm_2"]), (35, 100))
        self.assertEqual((land_f["left_arm"], land_f["left_arm_2"]), (0, 100))
        self.assertEqual((rest_f["left_arm"], rest_f["left_arm_2"]), (0, 0))

        # Slower (Back Bot / Red): wrist (left_arm_2) -> elbow (left_arm), decrescendo d15 (100) -> d11 (35)
        # Reversal resets arm timer immediately AND works simultaneously with chest steering!
        lead_s, lbl_s, _, _ = eng.step(t0 + 200, 0.8, 0.2, False, False, True, True)
        ovlp_s = eng.step(t0 + 275, 0.8, 0.2, False, False, True, True)[0]
        land_s = eng.step(t0 + 310, 0.8, 0.2, False, False, True, True)[0]
        self.assertIn("SLOWER", lbl_s)
        self.assertEqual((lead_s["left_arm"], lead_s["left_arm_2"]), (0, 100))
        self.assertEqual((ovlp_s["left_arm"], ovlp_s["left_arm_2"]), (35, 100))
        self.assertEqual((land_s["left_arm"], land_s["left_arm_2"]), (35, 0))
        # Chest steering was also active at the exact same time!
        self.assertGreater(lead_s["chest_right"] + lead_s["chest_left"], 0)

    def test_speed_mode3_single_motor_ramp_all_modes(self):
        eng = plans.PlanEngine(
            motor_names=list(config.MOTORS),
            strengths=config.STRENGTHS,
            steer_mode=1,
            stop_button=1,
            speed_mode=3,
            speed_ramp_step_ms=30,
            speed_ramp_rest_ms=120,
        )
        # Faster (Blue): d0 -> d15 over 480 ms + 120 ms rest on left_arm ONLY (left_arm_2=0)
        t0 = 1000
        f_start, lbl_f, _, _ = eng.step(t0, 0.8, 0.2, False, True, False, True)
        f_d9 = eng.step(t0 + 270, 0.8, 0.2, False, True, False, True)[0]
        f_d15 = eng.step(t0 + 450, 0.8, 0.2, False, True, False, True)[0]
        f_rest = eng.step(t0 + 500, 0.8, 0.2, False, True, False, True)[0]
        eng.step(t0 + 600, 0.8, 0.2, False, True, False, True)  # cycle 2 starts at t0 + 600
        f_wrap = eng.step(t0 + 600 + 450, 0.8, 0.2, False, True, False, True)[0]
        self.assertIn("FASTER", lbl_f)
        self.assertEqual((f_start["left_arm"], f_d9["left_arm"], f_d15["left_arm"], f_rest["left_arm"], f_wrap["left_arm"]),
                         (0, 21, 100, 0, 100))
        self.assertEqual((f_start["left_arm_2"], f_d15["left_arm_2"]), (0, 0))
        # Chest steering works simultaneously with the ramp!
        self.assertGreater(f_start["chest_right"] + f_start["chest_left"], 0)

        # Slower (Red): d15 -> d0 over 480 ms + 120 ms rest (switching direction resets immediately)
        t1 = 3000
        s_start, lbl_s, _, _ = eng.step(t1, 0, 0, False, False, True, True)
        s_d12 = eng.step(t1 + 90, 0, 0, False, False, True, True)[0]
        s_d9 = eng.step(t1 + 180, 0, 0, False, False, True, True)[0]
        s_d0 = eng.step(t1 + 450, 0, 0, False, False, True, True)[0]
        s_rest = eng.step(t1 + 520, 0, 0, False, False, True, True)[0]
        self.assertIn("SLOWER", lbl_s)
        self.assertEqual((s_start["left_arm"], s_d12["left_arm"], s_d9["left_arm"], s_d0["left_arm"], s_rest["left_arm"]),
                         (100, 46, 21, 0, 0))
        self.assertEqual((s_start["left_arm_2"], s_d12["left_arm_2"]), (0, 0))

    def test_speed_tap_completes_sequence_and_interrupts_cleanly(self):
        # 1. 1-MTR RAMP: quick tap of Blue (Faster) plays TWICE (0..480, gap, 600..1080) then stops!
        eng_r = plans.PlanEngine(
            motor_names=list(config.MOTORS), strengths=config.STRENGTHS,
            steer_mode=1, speed_mode=3, speed_ramp_step_ms=30, speed_ramp_rest_ms=120,
        )
        eng_r.step(1000, 0, 0, False, True, False, True)                        # tap Blue
        mid1, lbl_m, _, _ = eng_r.step(1300, 0, 0, False, False, False, True)   # ramp 1: +300 ms -> d10 (27%)
        peak1 = eng_r.step(1450, 0, 0, False, False, False, True)[0]            # ramp 1: +450 ms -> d15 (100%)
        gap12 = eng_r.step(1520, 0, 0, False, False, False, True)[0]            # gap between ramp 1 & 2 -> 0
        eng_r.step(1600, 0, 0, False, False, False, True)                       # ramp 2 starts at +600 ms
        peak2, lbl_p2, _, _ = eng_r.step(2050, 0, 0, False, False, False, True) # ramp 2: +1050 ms -> d15 (100%)
        done, lbl_d, _, _ = eng_r.step(2080, 0, 0, False, False, False, True)   # +1080 ms -> 2 ramps complete!
        self.assertEqual((mid1["left_arm"], peak1["left_arm"], gap12["left_arm"], peak2["left_arm"], done["left_arm"]),
                         (27, 100, 0, 100, 0))
        self.assertIn("FASTER", lbl_m)
        self.assertIn("FASTER", lbl_p2)
        self.assertEqual(lbl_d, ["READY"])

        # Tap Red (Slower) plays ONCE (0..480 ms) and stops cleanly — and can interrupt Faster mid-way!
        eng_r.step(3000, 0, 0, False, True, False, True)                        # tap Blue
        eng_r.step(3060, 0, 0, False, False, False, True)                       # release
        int_s, lbl_s, _, _ = eng_r.step(3150, 0, 0, False, False, True, True)   # interrupt with Red -> d15 immediately!
        s_mid = eng_r.step(3330, 0, 0, False, False, False, True)[0]            # released! +180 ms -> d9 (21%)
        s_done, lbl_sd, _, _ = eng_r.step(3630, 0, 0, False, False, False, True)  # +480 ms -> 1 ramp complete!
        self.assertEqual((int_s["left_arm"], s_mid["left_arm"], s_done["left_arm"]), (100, 21, 0))
        self.assertIn("SLOWER", lbl_s)
        self.assertEqual(lbl_sd, ["READY"])

        # 2. 2-MTR SWIPE: quick tap of Blue (Faster) plays 2 swipes (0..163, gap, 303..466); Red plays 1 swipe (0..163)!
        eng_s = plans.PlanEngine(
            motor_names=list(config.MOTORS), strengths=config.STRENGTHS,
            steer_mode=1, speed_mode=2,
        )
        s0 = eng_s.step(1000, 0, 0, False, True, False, True)[0]                # tap Blue
        s_ov1 = eng_s.step(1075, 0, 0, False, False, False, True)[0]            # swipe 1 overlap
        s_gap = eng_s.step(1200, 0, 0, False, False, False, True)[0]            # gap between swipe 1 & 2
        eng_s.step(1303, 0, 0, False, False, False, True)                       # swipe 2 starts at +303 ms
        s_ld2 = eng_s.step(1410, 0, 0, False, False, False, True)[0]            # swipe 2 wrist lands!
        s_dn = eng_s.step(1470, 0, 0, False, False, False, True)[0]             # past 466 ms -> done!
        self.assertEqual((s0["left_arm"], s0["left_arm_2"]), (35, 0))
        self.assertEqual((s_ov1["left_arm"], s_ov1["left_arm_2"]), (35, 100))
        self.assertEqual((s_gap["left_arm"], s_gap["left_arm_2"]), (0, 0))
        self.assertEqual((s_ld2["left_arm"], s_ld2["left_arm_2"]), (0, 100))
        self.assertEqual((s_dn["left_arm"], s_dn["left_arm_2"]), (0, 0))
        # Tap Red (Slower) plays 1 wrist->elbow swipe (0..163 ms) and stops!
        eng_s.step(2000, 0, 0, False, False, True, True)
        sl_ld = eng_s.step(2110, 0, 0, False, False, False, True)[0]
        sl_dn = eng_s.step(2170, 0, 0, False, False, False, True)[0]
        self.assertEqual((sl_ld["left_arm"], sl_ld["left_arm_2"]), (35, 0))
        self.assertEqual((sl_dn["left_arm"], sl_dn["left_arm_2"]), (0, 0))

        # 3. 2-ARM: fresh Turn Left flick interrupts a finishing Faster ramp immediately!
        eng_2a = plans.PlanEngine(
            motor_names=list(config.MOTORS), strengths=config.STRENGTHS,
            steer_mode=3, speed_mode=3,
        )
        eng_2a.step(1000, 0, 0, False, True, False, True)                       # tap Blue
        eng_2a.step(1050, 0, 0, False, False, False, True)                      # release (ramp running)
        turn_l, lbl_tl, _, _ = eng_2a.step(1120, -1.0, 0, False, False, False, True)  # flick Left!
        self.assertEqual(turn_l["left_arm"], 100)
        self.assertEqual(lbl_tl, ["LEFT"])

        # 4. 1-MTR HI/LO: tap Blue -> 2 weak pulses (0..200, off 200..320, 320..520); tap Red -> 1 strong buzz (0..400)
        eng_hl = plans.PlanEngine(
            motor_names=list(config.MOTORS), strengths=config.STRENGTHS,
            steer_mode=1, speed_mode=1, speed_hilo_hold_ms=400,
        )
        p1 = eng_hl.step(1000, 0, 0, False, True, False, True)[0]["left_arm"]
        pg = eng_hl.step(1250, 0, 0, False, False, False, True)[0]["left_arm"]
        p2 = eng_hl.step(1400, 0, 0, False, False, False, True)[0]["left_arm"]
        pd = eng_hl.step(1530, 0, 0, False, False, False, True)[0]["left_arm"]
        self.assertEqual((p1, pg, p2, pd), (27, 0, 27, 0))
        eng_hl.step(2000, 0, 0, False, False, True, True)
        self.assertEqual(eng_hl.step(2250, 0, 0, False, False, False, True)[0]["left_arm"], 100)
        self.assertEqual(eng_hl.step(2410, 0, 0, False, False, False, True)[0]["left_arm"], 0)
        # Holding Red past 400 ms stops immediately upon release
        eng_hl.step(3000, 0, 0, False, False, True, True)
        eng_hl.step(3500, 0, 0, False, False, True, True)
        self.assertEqual(eng_hl.step(3520, 0, 0, False, False, False, True)[0]["left_arm"], 0)

    def test_setup_mode_5step_dpad_save_and_timeout_revert(self):
        eng = make_engine(steer_mode=1, stop_button=1, both_back_estop=1, setup_timeout_ms=20000)
        eng.enter_setup(1000)
        self.assertEqual(eng.setup_step, 1)
        eng.step_setup(1020, 0.0, 0.0, False, False)
        # Step 1: Down -> SWIPE (2)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1050, 0.0, -0.8, False, False)
        self.assertEqual((act, ds), ("changed", 2))
        eng.step_setup(1080, 0.0, 0.0, False, False)
        # Right -> Step 2 (STOP BTN), Down -> FRONT M5 (2)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1100, 0.8, 0.0, False, False)
        self.assertEqual((act, eng.setup_step), ("step", 2))
        eng.step_setup(1120, 0.0, 0.0, False, False)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1150, 0.0, -0.8, False, False)
        self.assertEqual((act, dst), ("changed", 2))
        eng.step_setup(1180, 0.0, 0.0, False, False)
        # Right -> Step 3 (BACK E-STOP), Down -> OFF (2)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1200, 0.8, 0.0, False, False)
        self.assertEqual((act, eng.setup_step), ("step", 3))
        eng.step_setup(1220, 0.0, 0.0, False, False)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1250, 0.0, -0.8, False, False)
        self.assertEqual((act, dbk), ("changed", 2))
        eng.step_setup(1280, 0.0, 0.0, False, False)
        # Right -> Step 4 (SPEED CUE), Down -> 2-MTR SWIPE (2), Down -> 1-MTR RAMP (3)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1300, 0.8, 0.0, False, False)
        self.assertEqual((act, eng.setup_step), ("step", 4))
        eng.step_setup(1320, 0.0, 0.0, False, False)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1350, 0.0, -0.8, False, False)
        self.assertEqual((act, dspd), ("changed", 2))
        eng.step_setup(1360, 0.0, 0.0, False, False)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1370, 0.0, -0.8, False, False)
        self.assertEqual((act, dspd), ("changed", 3))
        eng.step_setup(1380, 0.0, 0.0, False, False)
        # Right -> Step 5 (FALL), Down -> IMPACT (2)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1400, 0.8, 0.0, False, False)
        self.assertEqual((act, eng.setup_step), ("step", 5))
        eng.step_setup(1420, 0.0, 0.0, False, False)
        act, ds, dst, dbk, dspd, df = eng.step_setup(1450, 0.0, -0.8, False, False)
        self.assertEqual((act, df), ("changed", 2))
        # Side B saves & exits immediately from any step
        act, ds, dst, dbk, dspd, df = eng.step_setup(1500, 0.0, 0.0, False, True)
        self.assertEqual((act, ds, dst, dbk, dspd, df), ("saved", 2, 2, 2, 3, 2))
        self.assertEqual(
            (eng.setup_step, eng.steer_mode, eng.stop_button, eng.both_back_estop, eng.speed_mode, eng.fall_mode),
            (0, 2, 2, 2, 3, 2),
        )

        # Re-enter Setup, flick Left once from Step 1 -> wraps straight to Step 5 (FALL), then 20 s timeout reverts
        eng.enter_setup(5000)
        eng.step_setup(5020, 0.0, 0.0, False, False)
        act, *_ = eng.step_setup(5050, -0.8, 0.0, False, False)
        self.assertEqual((act, eng.setup_step), ("step", 5))
        eng.step_setup(5080, 0.0, 0.0, False, False)
        eng.step_setup(5100, 0.0, -0.8, False, False)
        act, *_ = eng.step_setup(26000, 0.0, 0.0, False, False)
        self.assertEqual(act, "timeout")
        self.assertEqual((eng.setup_step, eng.fall_mode), (0, 2))

    def test_disconnect_buzzes_all_for_2s_only_after_connected(self):
        eng = make_engine(disconnect_buzz_ms=2000)
        out, names, _, _ = eng.step(0, 0, 0, False, False, False, connected=False)
        self.assertEqual(sum(out.values()), 0)
        self.assertEqual(names, ["NO LINK"])
        eng.step(1000, 0, 0, False, False, False, connected=True)
        out_drop, names, _, _ = eng.step(2000, 0, 0, False, False, False, connected=False)
        self.assertTrue(all(v == 100 for v in out_drop.values()))
        self.assertEqual(names, ["LINK LOST!"])
        self.assertTrue(all(v == 100 for v in eng.step(3500, 0, 0, False, False, False, False)[0].values()))
        self.assertEqual(sum(eng.step(4100, 0, 0, False, False, False, False)[0].values()), 0)
        # Pressing a button / moving stick while still disconnected replays guide alarm (2 s cooldown), motors stay 0
        out_in, names_in, _, _ = eng.step(5000, 0.8, 0, False, False, False, connected=False)
        self.assertEqual(sum(out_in.values()), 0)
        self.assertEqual(names_in, ["NO LINK"])
        self.assertTrue(eng.disconnected_input_alert)
        # Still within 2 s siren window -> does not retrigger/stutter on every tick
        eng.step(5500, 0.8, 0, False, False, False, connected=False)
        self.assertFalse(eng.disconnected_input_alert)
        # Once 2 s siren finishes, another press replays the alarm
        eng.step(7100, 0, 0, False, True, False, connected=False)
        self.assertTrue(eng.disconnected_input_alert)
        # Reconnecting clears the cooldown cleanly
        eng.step(7500, 0, 0, False, False, False, connected=True)
        self.assertFalse(eng.disconnected_input_alert)

    def test_low_battery_haptic_3x_and_remote_skier_sleep_sync(self):
        eng = plans.PlanEngine(motor_names=list(config.MOTORS), strengths=config.STRENGTHS, steer_mode=1)
        eng.step(0, 0, 0, False, False, False, True)
        eng.trigger_low_battery_haptic(1000)
        # Pass 1: strong (100) 0..180 -> medium (59) 180..360 -> weak (27) 360..540 -> gap 540..700
        p1_s, lbl, _, _ = eng.step(1050, 0, 0, False, False, False, True)
        p1_m = eng.step(1250, 0, 0, False, False, False, True)[0]
        p1_w = eng.step(1400, 0, 0, False, False, False, True)[0]
        gap1 = eng.step(1600, 0, 0, False, False, False, True)[0]
        # Pass 3: starts at 1000 + 2*700 = 2400, ends at 2940
        p3_s = eng.step(2450, 0, 0, False, False, False, True)[0]
        p3_w = eng.step(2850, 0, 0, False, False, False, True)[0]
        done, lbl_done, _, _ = eng.step(2950, 0, 0, False, False, False, True)
        self.assertEqual(lbl, ["LOW BATT"])
        self.assertEqual((p1_s["left_arm"], p1_m["left_arm"], p1_w["left_arm"], gap1["left_arm"]), (100, 59, 27, 0))
        self.assertEqual((p3_s["left_arm"], p3_w["left_arm"], done["left_arm"]), (100, 27, 0))
        self.assertEqual((p1_s["left_arm_2"], p3_s["left_arm_2"]), (0, 0))
        self.assertEqual(lbl_done, ["READY"])

        # Any active guide command cancels low-battery haptic immediately
        eng.trigger_low_battery_haptic(4000)
        eng.step(4050, 0.9, 0.1, False, False, False, True)  # steering cancels low-batt cue
        after_steer = eng.step(4100, 0, 0, False, False, False, True)[0]
        self.assertEqual(after_steer["left_arm"], 0)

        # Skier-initiated remote sleep / wake sync
        self.assertTrue(eng.set_remote_sleep(True, 5000))
        self.assertFalse(eng.set_remote_sleep(True, 5020))  # idempotent
        out_s, names_s, _, _ = eng.step(5100, 0, 0, False, False, False, True)
        self.assertEqual(names_s, ["SLEEP"])
        self.assertEqual(sum(out_s.values()), 0)
        self.assertTrue(eng.set_remote_sleep(False, 6000))
        _, names_w, _, _ = eng.step(6100, 0, 0, False, False, False, True)
        self.assertEqual(names_w, ["READY"])

    def test_opt_in_sleep_never_auto_sleeps_and_confirms_on_stop_btn_double_click(self):
        eng = make_engine(stop_button=2, sleep_timeout_ms=120000, sleep_prompt_ms=10000)
        eng.step(0, 0, 0, False, False, False, True)
        _, _, slept, _ = eng.step(120000, 0, 0, False, False, False, True)
        self.assertFalse(slept)
        self.assertTrue(eng.sleep_prompt_just_started)
        eng.step(131000, 0, 0, False, False, False, True)
        self.assertFalse(eng.sleeping)
        eng.step(251000, 0, 0, False, False, False, True)
        self.assertTrue(eng.sleep_prompt_just_started)
        eng.step(252000, 0, 0, False, False, False, True, btn_a=True)
        eng.step(252100, 0, 0, False, False, False, True, btn_a=False)
        out, names, slept, _ = eng.step(252250, 0, 0, False, False, False, True, btn_a=True)
        self.assertTrue(slept)
        self.assertTrue(eng.sleeping)
        self.assertEqual(names, ["SLEEP"])
        self.assertEqual(sum(out.values()), 0)
        out_disc, _, _, _ = eng.step(255000, 0, 0, False, False, False, False)
        self.assertEqual(sum(out_disc.values()), 0)
        _, _, _, woke = eng.step(260000, 0.4, 0, False, False, False, True)
        self.assertTrue(woke)
        self.assertFalse(eng.sleeping)

    def test_joystick_glitch_debounced_and_triggers_estop_after_300ms(self):
        eng = plans.PlanEngine(motor_names=list(config.MOTORS), strengths=config.STRENGTHS, joystick_fault_ms=300)
        eng.step(0, 0, 0, False, False, False, connected=True, joystick_ok=True)
        out, names, _, _ = eng.step(100, 0.9, 0.9, True, False, False, connected=True, joystick_ok=False)
        self.assertEqual(sum(out.values()), 0)
        self.assertNotIn("LINK LOST!", names)
        self.assertFalse(eng.joystick_fault)
        out_f, names_f, _, _ = eng.step(420, 0, 0, False, False, False, connected=True, joystick_ok=False)
        self.assertTrue(eng.joystick_fault)
        self.assertTrue(eng.joystick_fault_just_started)
        self.assertIn("STICK FAULT", names_f)
        self.assertIn("E-STOP", names_f)
        self.assertEqual(out_f["right_arm"], 100)
        self.assertEqual(vibraforge.SLEEP_COMMAND, b"\xff\xfe\x00")
        self.assertEqual(vibraforge.WAKE_COMMAND, b"\xff\xfd\x00")


if __name__ == "__main__":
    unittest.main()
