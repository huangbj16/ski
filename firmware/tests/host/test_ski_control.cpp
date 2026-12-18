// Native Mac/Linux C++17 unit tests for SkiControl + SkiLink protocol.
// Run via: make -C firmware test
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vector>

#include "ski_alarm_mute.h"
#include "ski_battery.h"
#include "ski_config.h"
#include "ski_demo.h"
#include "ski_falls.h"
#include "ski_plan_engine.h"
#include "ski_protocol.h"

using namespace ski_cfg;
using namespace ski_ctl;

static int g_passed = 0;
static int g_failed = 0;

#define CHECK(cond)                                                              \
  do {                                                                           \
    if (!(cond)) {                                                               \
      fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond);            \
      g_failed++;                                                                \
      return;                                                                    \
    }                                                                            \
  } while (0)

#define RUN_TEST(fn)                                                             \
  do {                                                                           \
    int before = g_failed;                                                       \
    fn();                                                                        \
    if (g_failed == before) {                                                    \
      g_passed++;                                                                \
      printf("  PASS %s\n", #fn);                                                \
    } else {                                                                     \
      printf("  FAIL %s\n", #fn);                                                \
    }                                                                            \
  } while (0)

static StepInput baseInput(uint32_t t, bool connected = true) {
  StepInput in;
  in.now_ms = t;
  in.connected = connected;
  return in;
}

static bool allOff(const StepOutput& out) {
  for (uint8_t i = 0; i < kMotorCount; ++i) {
    if (out.duty[i] != 0) return false;
  }
  return true;
}

static void test_protocol_frames() {
  ski::MotorFrame tx = {};
  tx.hdr = ski::makeHeader(ski::kMsgMotors, ski::kMotorFlagSleeping | ski::kMotorFlagLatchEnabled);
  tx.seq = 42;
  tx.duty[kChestLeft] = 14;
  tx.duty[kLeftArm] = 15;
  tx.freq = kVibraFreqIndex;
  tx.sleep_seq = 3;
  tx.wake_seq = 2;
  tx.alarm_seq = 1;
  tx.reset_seq = 4;
  tx.guide_ms = 123456;

  ski::MotorFrame rx = {};
  CHECK(ski::parseFrame(reinterpret_cast<const uint8_t*>(&tx), sizeof(tx), ski::kMsgMotors, rx));
  CHECK(rx.seq == 42);
  CHECK(rx.duty[kChestLeft] == 14);
  CHECK(rx.duty[kLeftArm] == 15);
  CHECK(rx.sleep_seq == 3 && rx.wake_seq == 2 && rx.alarm_seq == 1 && rx.reset_seq == 4);
  CHECK(rx.guide_ms == 123456);

  // Reject wrong type or truncated frame
  CHECK(!ski::parseFrame(reinterpret_cast<const uint8_t*>(&tx), sizeof(tx) - 1, ski::kMsgMotors, rx));
  CHECK(!ski::parseFrame(reinterpret_cast<const uint8_t*>(&tx), sizeof(tx), ski::kMsgCommand, rx));

  // Signed elapsedMs: RX timestamp 1 ms ahead of loop `now` must NOT wrap to ~4.29e9 ms
  const uint32_t loop_now = 1000;
  const uint32_t rx_ahead = 1001;
  CHECK(ski::elapsedMs(loop_now, rx_ahead) == -1);
  CHECK(ski::elapsedMs(loop_now, rx_ahead) <= static_cast<int32_t>(ski::kLinkTimeoutMs));
  CHECK(!(ski::elapsedMs(loop_now, rx_ahead) > static_cast<int32_t>(ski::kLinkTimeoutMs)));
  // Real timeout & uint32 rollover both behave correctly (kLinkTimeoutMs = 350 ms)
  CHECK(ski::kLinkTimeoutMs == 350);
  CHECK(ski::elapsedMs(0x00000010u, 0xFFFFFFF0u) == 32);
  CHECK(ski::elapsedMs(0xFFFFFFF0u, 0xFFFFFFF1u) == -1);
  CHECK(ski::elapsedMs(2000u, 1650u) <= static_cast<int32_t>(ski::kLinkTimeoutMs));
  CHECK(ski::elapsedMs(2000u, 1649u) > static_cast<int32_t>(ski::kLinkTimeoutMs));
}

static void test_default_idle_and_optional_pulse() {
  PlanEngine eng;
  auto out = eng.step(baseInput(0));
  CHECK(allOff(out));
  CHECK(out.hasLabel("READY"));

  EngineConfig cfg;
  cfg.idle_pulse_enabled = true;
  PlanEngine eng2(cfg);
  auto o1 = eng2.step(baseInput(50));
  CHECK(o1.duty[kLeftArm] == kDutyWeak);
  CHECK(o1.hasLabel("IDLE PULSE"));
  auto o2 = eng2.step(baseInput(500));
  CHECK(o2.duty[kLeftArm] == 0);
}

static void test_steer1_rabbit_hop() {
  EngineConfig cfg;
  cfg.steer_mode = 1;
  PlanEngine eng(cfg);

  // Sharp right -> R-R-R
  auto in = baseInput(0);
  in.x = 1.0f;
  auto o0 = eng.step(in);
  CHECK(o0.hasLabel("SHARP R"));
  CHECK(o0.duty[kChestRight] == kDutyStrong && o0.duty[kChestLeft] == 0);

  // Gap at t=50 ms
  in.now_ms = 50;
  auto o1 = eng.step(in);
  CHECK(o1.duty[kChestRight] == 0 && o1.duty[kChestLeft] == 0);

  // Medium right -> L-R-R (tap 0 = chest_left, tap 1 = chest_right)
  in = baseInput(500);
  in.x = 0.65f;
  in.y = 0.65f;
  auto m0 = eng.step(in);
  CHECK(m0.hasLabel("RIGHT"));
  CHECK(m0.duty[kChestLeft] >= kDutyRabbitLow && m0.duty[kChestRight] == 0);

  in.now_ms = 590;  // step 1 (80..120 ms)
  auto m1 = eng.step(in);
  CHECK(m1.duty[kChestRight] >= kDutyRabbitLow && m1.duty[kChestLeft] == 0);
}

static void test_steer2_motion_swipe() {
  EngineConfig cfg;
  cfg.steer_mode = 2;
  PlanEngine eng(cfg);

  auto in = baseInput(0);
  in.x = 0.9f;
  auto o0 = eng.step(in);  // 0 ms: lead on chest_left
  CHECK(o0.duty[kChestLeft] == kDutyRabbitLow && o0.duty[kChestRight] == 0);

  in.now_ms = 75;  // overlap (73..80 ms): BOTH on
  auto o1 = eng.step(in);
  CHECK(o1.duty[kChestLeft] == kDutyRabbitLow && o1.duty[kChestRight] == kDutyStrong);

  in.now_ms = 100;  // land on chest_right
  auto o2 = eng.step(in);
  CHECK(o2.duty[kChestLeft] == 0 && o2.duty[kChestRight] == kDutyStrong);
}

static void test_steer3_two_arm() {
  EngineConfig cfg;
  cfg.steer_mode = 3;
  cfg.speed_mode = 2;  // 2-MTR SWIPE -> left steer targets left_arm_2 (wrist)
  PlanEngine eng(cfg);

  auto in = baseInput(0);
  in.x = -0.9f;
  auto oL = eng.step(in);
  CHECK(oL.duty[kLeftArm2] == kDutyStrong && oL.duty[kLeftArm] == 0 && oL.hasLabel("LEFT"));

  in = baseInput(20);
  in.x = 0.9f;
  auto oR = eng.step(in);
  CHECK(oR.duty[kRightArm] == kDutyStrong && oR.hasLabel("RIGHT"));

  // Up/Down ignored in 2-ARM
  in = baseInput(40);
  in.y = 1.0f;
  auto oU = eng.step(in);
  CHECK(allOff(oU));

  // E-Stop hits BOTH arms in 2-ARM (a click buzzes for the 1 s minimum)
  in = baseInput(60);
  in.btn_a = true;
  auto oE = eng.step(in);
  CHECK(oE.duty[kLeftArm] == kDutyStrong && oE.duty[kLeftArm2] == kDutyStrong &&
        oE.duty[kRightArm] == kDutyStrong && oE.hasLabel("E-STOP"));
  auto oE_rel = eng.step(baseInput(80));
  CHECK(oE_rel.hasLabel("E-STOP") && oE_rel.duty[kRightArm] == kDutyStrong);
  auto oE_end = eng.step(baseInput(1060));
  CHECK(allOff(oE_end) && oE_end.hasLabel("READY"));
}

static void test_steer4_phantom_power_law_pan() {
  EngineConfig cfg;
  cfg.steer_mode = 4;
  PlanEngine eng(cfg);

  // Straight ahead (u=0.5): symmetric power-law d13 on both chest motors
  auto in = baseInput(100);
  in.y = 1.0f;
  auto c = eng.step(in);
  CHECK(c.hasLabel("STRAIGHT"));
  CHECK(c.duty[kChestLeft] == 13 && c.duty[kChestRight] == 13);

  // Moderate left (45 deg -> u=0.25): left stronger (d14) than right (d12 >= d10)
  in = baseInput(120);
  in.x = -0.5f;
  in.y = 0.5f;
  auto gl = eng.step(in);
  CHECK(gl.hasLabel("SHARP L"));
  CHECK(gl.duty[kChestLeft] > gl.duty[kChestRight]);
  CHECK(gl.duty[kChestLeft] == 14 && gl.duty[kChestRight] == 12);

  // Hard left (u=0.0): pure chest_left d15, chest_right OFF
  in = baseInput(140);
  in.x = -1.0f;
  in.y = 0.0f;
  auto hl = eng.step(in);
  CHECK(hl.duty[kChestLeft] == 15 && hl.duty[kChestRight] == 0);

  // Hard right (u=1.0): pure chest_right d15, chest_left OFF
  in = baseInput(160);
  in.x = 1.0f;
  in.y = 0.0f;
  auto hr = eng.step(in);
  CHECK(hr.hasLabel("SHARP R"));
  CHECK(hr.duty[kChestLeft] == 0 && hr.duty[kChestRight] == 15);
}

static void test_steer5_dynamic_between_tactor_pan() {
  EngineConfig cfg;
  cfg.steer_mode = 5;
  cfg.dyn_pan_period_ms = 1000;
  cfg.dyn_pan_ramp_ms = 100;
  PlanEngine eng(cfg);

  // Hard left (on-tactor): solid chest_left d15, chest_right OFF
  auto in = baseInput(100);
  in.x = -1.0f;
  auto hl = eng.step(in);
  CHECK(hl.hasLabel("SHARP L"));
  CHECK(hl.duty[kChestLeft] == 15 && hl.duty[kChestRight] == 0);

  // Straight ahead (u=0.5): 400 ms L dwell -> 100 ms ramp -> 400 ms R dwell -> 100 ms ramp
  uint32_t t0 = 1000;
  in = baseInput(t0); in.y = 1.0f;
  auto dl = eng.step(in);
  in.now_ms = t0 + 450;
  auto r1 = eng.step(in);
  in.now_ms = t0 + 600;
  auto dr = eng.step(in);
  in.now_ms = t0 + 950;
  auto r2 = eng.step(in);
  CHECK(dl.hasLabel("STRAIGHT"));
  CHECK(dl.duty[kChestLeft] == 15 && dl.duty[kChestRight] == 0);
  CHECK(r1.duty[kChestLeft] == 13 && r1.duty[kChestRight] == 13);
  CHECK(dr.duty[kChestLeft] == 0 && dr.duty[kChestRight] == 15);
  CHECK(r2.duty[kChestLeft] == 13 && r2.duty[kChestRight] == 13);

  // Moderate left (45 deg -> u=0.25): dwells 600 ms on L vs 200 ms on R
  PlanEngine eng_l(cfg);
  uint32_t t1 = 2000;
  in = baseInput(t1); in.x = -0.4f; in.y = 0.4f;
  CHECK(eng_l.step(in).duty[kChestLeft] == 15);
  in.now_ms = t1 + 550;  // still dwelling on left (dwell_a = 600 ms)
  auto at550 = eng_l.step(in);
  CHECK(at550.duty[kChestLeft] == 15 && at550.duty[kChestRight] == 0);
  in.now_ms = t1 + 750;  // dwelling on right (600..700 ramp, 700..900 right dwell)
  auto at750 = eng_l.step(in);
  CHECK(at750.duty[kChestLeft] == 0 && at750.duty[kChestRight] == 15);
}

static void test_speed4_parking_sensor_accelerando_ritardando() {
  EngineConfig cfg;
  cfg.steer_mode = 1;
  cfg.speed_mode = 4;  // 1-MTR PULSE
  PlanEngine eng(cfg);

  // Tap Faster (Blue = btn_top) at t=0, release at t=20 ms.
  // Verify exact 5 taps with strictly shrinking OFF gaps: 180, 125, 80, 45 ms!
  // Tap windows in phrase 1 (680 ms):
  //   Tap 0:   0..50   (OFF 50..230   -> 180 ms)
  //   Tap 1: 230..280  (OFF 280..405  -> 125 ms)
  //   Tap 2: 405..455  (OFF 455..535  ->  80 ms)
  //   Tap 3: 535..585  (OFF 585..630  ->  45 ms)
  //   Tap 4: 630..680  (REST 680..880 -> 200 ms)
  // Phrase 2 (since Faster tap plays 2x): 880..1560 ms, then silent at >=1560 ms!
  std::vector<uint32_t> tap_starts;
  std::vector<uint32_t> tap_ends;
  bool prev_on = false;
  for (uint32_t t = 0; t <= 1600; t += 5) {
    auto in = baseInput(t);
    in.btn_top = (t < 20);
    auto out = eng.step(in);
    CHECK(out.duty[kLeftArm2] == 0);
    bool on = (out.duty[kLeftArm] == kDutyStrong);
    if (on && !prev_on) tap_starts.push_back(t);
    if (!on && prev_on) tap_ends.push_back(t);
    prev_on = on;
  }
  // 2 complete phrases x 5 taps = 10 crisp taps!
  CHECK(tap_starts.size() == 10);
  CHECK(tap_ends.size() == 10);
  // Check phrase 1 gaps strictly shrink (accelerando!)
  uint32_t g0 = tap_starts[1] - tap_ends[0];
  uint32_t g1 = tap_starts[2] - tap_ends[1];
  uint32_t g2 = tap_starts[3] - tap_ends[2];
  uint32_t g3 = tap_starts[4] - tap_ends[3];
  CHECK(g0 == 180 && g1 == 125 && g2 == 80 && g3 == 45);
  CHECK(g0 > g1 && g1 > g2 && g2 > g3);
  // Rest between phrase 1 and phrase 2 is 200 ms
  CHECK(tap_starts[5] - tap_ends[4] == 200);

  // Now tap Slower (Red = btn_bottom) at t=2000, release at t=2020.
  // Should play 1 complete phrase of 5 taps with strictly widening OFF gaps: 45, 80, 125, 180 ms!
  tap_starts.clear();
  tap_ends.clear();
  prev_on = false;
  for (uint32_t t = 2000; t <= 2900; t += 5) {
    auto in = baseInput(t);
    in.btn_bottom = (t < 2020);
    auto out = eng.step(in);
    bool on = (out.duty[kLeftArm] == kDutyStrong);
    if (on && !prev_on) tap_starts.push_back(t);
    if (!on && prev_on) tap_ends.push_back(t);
    prev_on = on;
  }
  CHECK(tap_starts.size() == 5);
  CHECK(tap_ends.size() == 5);
  uint32_t s0 = tap_starts[1] - tap_ends[0];
  uint32_t s1 = tap_starts[2] - tap_ends[1];
  uint32_t s2 = tap_starts[3] - tap_ends[2];
  uint32_t s3 = tap_starts[4] - tap_ends[3];
  CHECK(s0 == 45 && s1 == 80 && s2 == 125 && s3 == 180);
  CHECK(s0 < s1 && s1 < s2 && s2 < s3);

  // Simultaneous steering on chest works while pulse speed plays on left_arm
  auto sim = baseInput(3000);
  sim.btn_top = true;
  sim.x = 1.0f;
  auto o_sim = eng.step(sim);
  CHECK(o_sim.duty[kLeftArm] == kDutyStrong);
  CHECK(o_sim.duty[kChestRight] == kDutyStrong);
  CHECK(o_sim.hasLabel("FASTER") && o_sim.hasLabel("SHARP R"));

  // Immediate interruption by Stop button
  auto stop_in = baseInput(3050);
  stop_in.click = true;
  auto o_stop = eng.step(stop_in);
  CHECK(o_stop.hasLabel("STOP") && !o_stop.hasLabel("FASTER"));
}

static void test_speed_modes_1_2_3_and_4motor_fallback() {
  // Mode 1: HI/LO
  EngineConfig c1;
  c1.speed_mode = 1;
  PlanEngine e1(c1);
  auto in = baseInput(0);
  in.btn_top = true;
  CHECK(e1.step(in).duty[kLeftArm] == kDutyWeak);
  in.now_ms = 250;
  in.btn_top = false;
  CHECK(e1.step(in).duty[kLeftArm] == 0);  // gap between 200..320 ms
  in.now_ms = 350;
  CHECK(e1.step(in).duty[kLeftArm] == kDutyWeak);  // second pulse
  in.now_ms = 600;
  CHECK(e1.step(in).duty[kLeftArm] == 0);

  // Mode 2: 2-MTR SWIPE (5-motor)
  EngineConfig c2;
  c2.speed_mode = 2;
  PlanEngine e2(c2);
  in = baseInput(0);
  in.btn_top = true;
  auto sw0 = e2.step(in);
  CHECK(sw0.duty[kLeftArm] == kDutySwipeSoft && sw0.duty[kLeftArm2] == 0);
  in.now_ms = 100;
  auto sw1 = e2.step(in);
  CHECK(sw1.duty[kLeftArm] == 0 && sw1.duty[kLeftArm2] == kDutyStrong);

  // Mode 2 with 4-motor wiring (has_left_arm_2 = false) falls back cleanly to 1-MTR RAMP
  EngineConfig c2_4m;
  c2_4m.speed_mode = 2;
  c2_4m.has_left_arm_2 = false;
  PlanEngine e2_4m(c2_4m);
  in = baseInput(0);
  in.btn_top = true;
  CHECK(e2_4m.step(in).duty[kLeftArm] == 0);  // ramp starts at d0
  in.now_ms = 450;
  auto r_hi = e2_4m.step(in);
  CHECK(r_hi.duty[kLeftArm] == 15 && r_hi.duty[kLeftArm2] == 0);

  // Mode 3: 1-MTR RAMP (Slower decrescendo d15 -> d0)
  EngineConfig c3;
  c3.speed_mode = 3;
  PlanEngine e3(c3);
  in = baseInput(0);
  in.btn_bottom = true;
  CHECK(e3.step(in).duty[kLeftArm] == 15);
  in.now_ms = 240;
  CHECK(e3.step(in).duty[kLeftArm] == 7);
}

static void test_alarm_mute() {
  AlarmMute m;
  CHECK(!m.update(0, true, true) && !m.update(100, true, true));  // no effect while connected
  CHECK(!m.update(1000, false, true) && !m.muted());               // one click is not enough
  CHECK(!m.update(2000, false, true) && !m.muted());               // too slow for a double-click
  CHECK(m.update(2400, false, true) && m.muted());                 // double-click mutes
  CHECK(!m.update(60000, false, false) && m.muted());              // stays muted while out of range
  m.update(61000, true, false);
  m.update(65000, false, false);                                   // link flaps back down
  CHECK(m.muted());
  m.update(70000, true, false);
  m.update(70000 + kAlarmRearmMs - 1, true, false);
  CHECK(m.muted());
  m.update(70000 + kAlarmRearmMs, true, false);
  CHECK(!m.muted());                                               // stable link re-arms
}

static void test_estop_modes_default_and_latch_disabled() {
  // Mode 1: BOTH BK ON -> E-Stop on a click buzzes 1 s; a longer hold buzzes until release
  EngineConfig c1;
  c1.estop_mode = 1;
  PlanEngine e1(c1);
  auto in = baseInput(0);
  in.btn_top = true;
  in.btn_bottom = true;
  auto o1 = e1.step(in);
  CHECK(o1.hasLabel("E-STOP") && o1.duty[kRightArm] == kDutyStrong);
  // Still buzzing just short of 1 s after a click, off at 1 s
  auto o1_rel = e1.step(baseInput(50));
  CHECK(o1_rel.hasLabel("E-STOP") && o1_rel.duty[kRightArm] == kDutyStrong);
  CHECK(e1.step(baseInput(999)).duty[kRightArm] == kDutyStrong);
  auto o1_end = e1.step(baseInput(1000));
  CHECK(allOff(o1_end) && o1_end.hasLabel("READY"));
  // Held past 1 s: stays on until release, then stops at once
  auto held = in;
  CHECK(e1.step(held).hasLabel("E-STOP"));
  held.now_ms = 1500;
  e1.step(held);
  held.now_ms = 2600;
  CHECK(e1.step(held).hasLabel("E-STOP"));
  CHECK(allOff(e1.step(baseInput(3600))));
  // Sustained joystick I2C fault (>= 300 ms) holds E-Stop while faulted, clears on recovery
  auto jf = baseInput(4000); jf.joystick_ok = false;
  CHECK(allOff(e1.step(jf)));  // debouncing
  jf.now_ms = 4350;
  auto jf_on = e1.step(jf);
  CHECK(jf_on.joystick_fault && jf_on.hasLabel("E-STOP") && jf_on.duty[kRightArm] == kDutyStrong);
  auto jf_ok = e1.step(baseInput(5400));
  CHECK(!jf_ok.joystick_fault && allOff(jf_ok));

  // Non-latched LINK LOST! keeps on-wire motor duty at 0 (no spurious 5 ms skier jolt on return hiccup)
  auto disc = e1.step(baseInput(6500, false));
  CHECK(disc.hasLabel("LINK LOST!") && allOff(disc));

  // Mode 2: 1S NO BK -> squeezing both back buttons slows down (Red wins)
  EngineConfig c2;
  c2.estop_mode = 2;
  PlanEngine e2(c2);
  auto o2 = e2.step(in);
  CHECK(o2.hasLabel("SLOWER") && !o2.hasLabel("E-STOP") && o2.duty[kLeftArm] == kDutyStrong);

  // LATCH 5S is disabled (kNumEstopModes == 2): a stale saved/configured 3 falls back to mode 1,
  // so a unit can never latch, lock out steering, or fire the 5 s alarm.
  CHECK(ski_ctl::kNumEstopModes == 2);
  EngineConfig c3;
  c3.estop_mode = 3;
  PlanEngine e3(c3);
  CHECK(e3.estopMode() == 1 && !e3.isLatchedEstopMode());
  in = baseInput(100);
  in.btn_a = true;
  auto l0 = e3.step(in);
  CHECK(!e3.isLatched() && !l0.estop_just_latched && e3.alarmSeq() == 0);
  CHECK(l0.hasLabel("E-STOP") || l0.duty[kRightArm] == kDutyStrong);
  auto l1 = e3.step(baseInput(1200));
  CHECK(allOff(l1) && l1.hasLabel("READY"));  // normal again after the 1 s minimum, no lockout
}

static void test_sleep_check_sweep_and_remote_sync() {
  EngineConfig cfg;
  cfg.sleep_timeout_ms = 5000;
  cfg.sleep_prompt_ms = 2000;
  PlanEngine eng(cfg);

  eng.step(baseInput(0));
  auto pr = eng.step(baseInput(5000));
  CHECK(pr.sleep_prompt_just_started);
  CHECK(!eng.isSleeping());

  // Double-click Stick Click inside 2 s window confirms opt-in sleep
  auto in = baseInput(5200); in.click = true; eng.step(in);
  in = baseInput(5250); in.click = false; eng.step(in);
  in = baseInput(5400); in.click = true;
  auto sl = eng.step(in);
  CHECK(sl.just_slept && eng.isSleeping() && eng.sleepSeq() == 1 && allOff(sl));

  // Any stick movement wakes cleanly & increments wake_seq
  in = baseInput(6000); in.x = 0.8f;
  auto wk = eng.step(in);
  CHECK(wk.just_woke && !eng.isSleeping() && eng.wakeSeq() == 1);

  // Remote skier sleep sync (BOOT button)
  CHECK(eng.setRemoteSleep(true, 6100));
  CHECK(eng.isSleeping());
  CHECK(!eng.setRemoteSleep(true, 6120));  // idempotent
  CHECK(eng.setRemoteSleep(false, 6200));
  CHECK(!eng.isSleeping());

  // Double-click outside prompt window runs 5-motor check sweep
  in = baseInput(7000); in.click = true; eng.step(in);
  in = baseInput(7050); in.click = false; eng.step(in);
  in = baseInput(7200); in.click = true;
  auto sw = eng.step(in);
  CHECK(sw.check_result == CheckResult::kOk);
  CHECK(sw.duty[kChestLeft] == kDutyMedium);
  in = baseInput(7200 + 180 * 4 + 10);
  auto sw4 = eng.step(in);
  CHECK(sw4.duty[kRightArm] == kDutyMedium);
}

static void test_setup_mode_5_steps_and_faults() {
  PlanEngine eng;
  eng.enterSetup(1000);
  CHECK(eng.isInSetup() && eng.setupStep() == 1);

  // Left from Step 1 wraps to Step 5 (Fall)
  CHECK(eng.stepSetup(1050, -0.8f, 0.0f, false, false) == SetupAction::kStep);
  CHECK(eng.setupStep() == 5);
  eng.stepSetup(1100, 0.0f, 0.0f, false, false);

  // Left again -> Step 4 (Speed); cycle 3 times to Mode 4 (1-MTR PULSE)
  CHECK(eng.stepSetup(1150, -0.8f, 0.0f, false, false) == SetupAction::kStep);
  CHECK(eng.setupStep() == 4);
  eng.stepSetup(1200, 0.0f, 0.0f, false, false);
  for (int i = 0; i < 3; ++i) {
    CHECK(eng.stepSetup(1250 + i * 100, 0.0f, -0.8f, false, false) == SetupAction::kChanged);
    eng.stepSetup(1300 + i * 100, 0.0f, 0.0f, false, false);
  }
  CHECK(eng.draftSpeed() == 4);

  // Left -> Step 3 (E-Stop mode); only 2 modes now (LATCH 5S disabled), so cycling twice wraps to 1
  CHECK(eng.stepSetup(1600, -0.8f, 0.0f, false, false) == SetupAction::kStep);
  CHECK(eng.setupStep() == 3);
  eng.stepSetup(1650, 0.0f, 0.0f, false, false);
  CHECK(eng.stepSetup(1700, 0.0f, -0.8f, false, false) == SetupAction::kChanged);
  CHECK(eng.draftEstop() == 2);
  eng.stepSetup(1750, 0.0f, 0.0f, false, false);
  CHECK(eng.stepSetup(1800, 0.0f, -0.8f, false, false) == SetupAction::kChanged);
  CHECK(eng.draftEstop() == 1);  // wrapped; 3 (LATCH) is never offered

  // Save with BtnB
  CHECK(eng.stepSetup(1900, 0.0f, 0.0f, false, true) == SetupAction::kSaved);
  CHECK(!eng.isInSetup());
  CHECK(eng.speedMode() == 4 && eng.estopMode() == 1);

  // Dual Button unplugged fault suppresses false Slower/E-Stop
  auto in = baseInput(2000);
  in.buttons_ok = false;
  in.btn_top = true;
  in.btn_bottom = true;
  auto bf = eng.step(in);
  CHECK(bf.buttons_fault && !eng.isLatched() && allOff(bf));
}

static void test_falls_and_battery_and_low_batt_haptic() {
  // Impact detector
  FallAlarm fa(kFallImpact);
  CHECK(!fa.update({0, 0, 1.0f}, {0, 0, 0}, 0));
  CHECK(fa.update({0, 0, 3.5f}, {0, 0, 0}, 100));
  CHECK(fa.update({0, 0, 1.0f}, {0, 0, 0}, 4900));
  CHECK(!fa.update({0, 0, 1.0f}, {0, 0, 0}, 5200));

  // Freefall + impact
  FallAlarm ff(kFallFreefallImpact);
  CHECK(!ff.update({0, 0, 0.2f}, {0, 0, 0}, 0));
  CHECK(!ff.update({0, 0, 0.2f}, {0, 0, 0}, 70));
  CHECK(ff.update({0, 0, 3.5f}, {0, 0, 0}, 200));

  // Spin + impact
  FallAlarm sp(kFallSpinImpact);
  CHECK(!sp.update({0, 0, 1.0f}, {350, 0, 0}, 0));
  CHECK(sp.update({0, 0, 3.5f}, {0, 0, 0}, 200));

  // Vertical drop
  FallAlarm vd(kFallVerticalDrop);
  CHECK(!vd.update({0, 0, 1.0f}, {0, 0, 0}, 0));
  bool dropped = false;
  for (uint32_t t = 20; t <= 400; t += 20) {
    if (vd.update({0, 0, 0.1f}, {0, 0, 0}, t)) dropped = true;
  }
  CHECK(dropped);

  // Battery monitor
  BatteryMonitor bm(20.0f, 10.0f, 60000, 20000, 30000);
  CHECK(!bm.update(0, 80, false));
  CHECK(!bm.update(5000, 15, true));   // plugged in -> silent
  BatteryMonitor bm2(20.0f, 10.0f, 60000, 20000, 0);
  CHECK(bm2.update(0, 18, false));
  CHECK(!bm2.update(30000, 18, false));
  CHECK(bm2.update(60000, 18, false));
  CHECK(bm2.update(80000, 8, false));  // critical repeats every 20 s

  // Low-battery 3x haptic on left_arm: d15 -> d13 -> d10
  PlanEngine eng;
  eng.step(baseInput(0));
  eng.triggerLowBatteryHaptic(100);
  CHECK(eng.step(baseInput(150)).duty[kLeftArm] == kDutyStrong);
  CHECK(eng.step(baseInput(300)).duty[kLeftArm] == kDutyMedium);
  CHECK(eng.step(baseInput(500)).duty[kLeftArm] == kDutyWeak);
  CHECK(eng.step(baseInput(700)).duty[kLeftArm] == 0);  // gap
  CHECK(eng.step(baseInput(850)).duty[kLeftArm] == kDutyStrong);  // repeat 2
}

static void test_uint32_wraparound() {
  EngineConfig cfg;
  cfg.speed_mode = 4;
  PlanEngine eng(cfg);
  uint32_t t0 = 0xFFFFFF00u;  // 256 ms before uint32 overflow!
  auto in = baseInput(t0);
  in.btn_bottom = true;
  CHECK(eng.step(in).duty[kLeftArm] == kDutyStrong);
  in.now_ms = t0 + 300u;  // wrapped past 0!
  in.btn_bottom = false;
  auto mid = eng.step(in);
  CHECK(mid.hasLabel("SLOWER"));
  in.now_ms = t0 + 800u;
  auto done = eng.step(in);
  CHECK(allOff(done) && done.hasLabel("READY"));
}

// The learning walkthrough: every segment must produce its cue under every Setup combination, and
// leave motors quiet before the next one starts so cues never blur together.
static void test_demo_walkthrough_all_settings() {
  for (uint8_t steer = 1; steer <= 5; ++steer) {
    for (uint8_t speed = 1; speed <= 4; ++speed) {
      for (uint8_t stopBtn = 1; stopBtn <= 2; ++stopBtn) {
        EngineConfig cfg;
        cfg.steer_mode = steer;
        cfg.speed_mode = speed;
        cfg.stop_button = stopBtn;
        cfg.estop_mode = 1;
        cfg.sleep_timeout_ms = 0;
        PlanEngine eng(cfg);
        DemoPlayer demo;
        uint32_t now = 1000;
        demo.begin(now);
        bool saw[kDemoSegmentCount] = {};
        bool checkOk = false;
        uint8_t eventsSeen = 0;
        uint8_t lastIdx = 0;
        uint8_t quietMs[kDemoSegmentCount] = {};
        (void)quietMs;
        uint32_t quietRun = 0;
        uint32_t segQuietAtEnd[kDemoSegmentCount] = {};
        for (uint32_t guard = 0; !demo.done() && guard < 200000; ++guard, now += 5) {
          const uint8_t idx = demo.index();
          if (idx != lastIdx) { quietRun = 0; lastIdx = idx; }
          DemoEvent ev;
          if (demo.takeEvent(ev)) {
            eventsSeen++;
            if (ev == DemoEvent::kLowBattery) eng.triggerLowBatteryHaptic(now);
            if (ev == DemoEvent::kSleep) eng.forceSleep(now);
            if (ev == DemoEvent::kWake) eng.forceWake(now);
          }
          StepOutput out = eng.step(demo.input(now, eng.stopButton()));
          bool any = false;
          for (uint8_t i = 0; i < kMotorCount; ++i) any = any || out.duty[i] != 0;
          if (demo.fallActive(now)) any = true;  // guide forces all strong
          if (any) saw[idx] = true;
          if (out.check_result == CheckResult::kOk) checkOk = true;
          quietRun = any ? 0 : quietRun + 5;
          segQuietAtEnd[idx] = quietRun;
          if (idx == 9) CHECK(demo.txPaused(now) == (demo.elapsed(now) < 2600));
          demo.tick(now);
        }
        CHECK(demo.done());
        CHECK(eventsSeen == 5);
        CHECK(checkOk);
        for (uint8_t i = 0; i < kDemoSegmentCount; ++i) {
          // Cue segments must produce motor output; link loss, sleep and wake are skier-side cues; the guide sends zeros.
          if (i < 9) {
            if (!saw[i]) fprintf(stderr, "seg %d steer %d speed %d stop %d\n", i, steer, speed, stopBtn);
            CHECK(saw[i]);
          }
          // Everything except sleep/wake (which are silent anyway) ends quiet for >= 800 ms.
          CHECK(segQuietAtEnd[i] >= 800);
        }
      }
    }
  }
}

static void test_demo_sleep_wake_counters() {
  EngineConfig cfg;
  PlanEngine eng(cfg);
  CHECK(eng.sleepSeq() == 0 && eng.wakeSeq() == 0);
  eng.forceSleep(100);
  CHECK(eng.isSleeping() && eng.sleepSeq() == 1);
  eng.forceSleep(110);
  CHECK(eng.sleepSeq() == 1);
  eng.forceWake(200);
  CHECK(!eng.isSleeping() && eng.wakeSeq() == 1);
  eng.forceWake(210);
  CHECK(eng.wakeSeq() == 1);
}

int main() {
  printf("Running SkiControl + SkiLink host unit tests...\n");
  RUN_TEST(test_protocol_frames);
  RUN_TEST(test_default_idle_and_optional_pulse);
  RUN_TEST(test_steer1_rabbit_hop);
  RUN_TEST(test_steer2_motion_swipe);
  RUN_TEST(test_steer3_two_arm);
  RUN_TEST(test_steer4_phantom_power_law_pan);
  RUN_TEST(test_steer5_dynamic_between_tactor_pan);
  RUN_TEST(test_speed4_parking_sensor_accelerando_ritardando);
  RUN_TEST(test_speed_modes_1_2_3_and_4motor_fallback);
  RUN_TEST(test_alarm_mute);
  RUN_TEST(test_estop_modes_default_and_latch_disabled);
  RUN_TEST(test_sleep_check_sweep_and_remote_sync);
  RUN_TEST(test_setup_mode_5_steps_and_faults);
  RUN_TEST(test_falls_and_battery_and_low_batt_haptic);
  RUN_TEST(test_uint32_wraparound);
  RUN_TEST(test_demo_walkthrough_all_settings);
  RUN_TEST(test_demo_sleep_wake_counters);
  printf("\n%d passed, %d failed\n", g_passed, g_failed);
  return g_failed ? 1 : 0;
}
