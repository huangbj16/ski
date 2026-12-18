// Pure C++17 Ski Guide Control Engine (no Arduino deps — tested natively with clang++).
//
// 5-Step Spoken Setup Mode (Side BtnB to enter/save, Joystick L/R = tabs, U/D or BtnA = pick):
//   Step 1 - Steering Style   (1..5): 1=RABBIT (HaptiX), 2=SWIPE (HaptiX), 3=2-ARM,
//                                     4=PHANTOM (Seiler 2020), 5=DYN-PAN (Eguchi 2022)
//   Step 2 - Stop / E-Stop    (1..2): 1=STICK CLK (2x=Check/Sleep, Front M5=E-Stop)
//                                     2=FRONT M5  (2x=Check/Sleep, Stick Click=E-Stop)
//   Step 3 - E-Stop Behavior  (1..2): 1=BOTH BK ON  (E-Stop button + Blue+Red squeeze, min 1 s buzz)
//                                     2=BOTH BK OFF (E-Stop on dedicated btn only; Blue+Red=Slow)
//                                     (3=LATCH 5S exists in code but is disabled, see kNumEstopModes)
//   Step 4 - Left-Arm Speed   (1..4): 1=1-MTR HI/LO (weak d10 Faster / strong d15 Slower)
//                                     2=2-MTR SWIPE (elbow<->wrist overlapping swipe)
//                                     3=1-MTR RAMP  (d0<->d15 fast intensity sweep)
//                                     4=1-MTR PULSE (parking-sensor accelerando Faster / ritardando Slower)
//   Step 5 - Fall Detection   (1..6): 1=OFF, 2=IMPACT, 3=FREEFALL, 4=IMP+STILL, 5=SPIN+IMP, 6=VERT DROP
#pragma once

#include <math.h>
#include <stdint.h>
#include <string.h>

#include "ski_config.h"

namespace ski_ctl {

constexpr uint8_t kNumSetupSteps = 5;
constexpr uint8_t kNumSteerModes = 5;
constexpr uint8_t kNumStopButtons = 2;
// LATCH 5S (mode 3) is DISABLED: we are not using it. Setup only offers modes 1-2, a saved or
// configured 3 falls back to 1, and the guide never sends the latched flags. The latch code below
// is kept but unreachable; raise this to 3 to bring it back (also re-check the skier unit).
constexpr uint8_t kNumEstopModes = 2;
constexpr uint8_t kNumSpeedModes = 4;
constexpr uint8_t kNumFallModes = 6;

inline const char* steerLabel(uint8_t m) {
  switch (m) {
    case 1: return "RABBIT";
    case 2: return "SWIPE";
    case 3: return "2-ARM";
    case 4: return "PHANTOM";
    case 5: return "DYN-PAN";
    default: return "RABBIT";
  }
}

inline const char* stopBtnLabel(uint8_t m) {
  return (m == 2) ? "FRONT M5" : "STICK CLK";
}

inline const char* estopModeLabel(uint8_t m) {
  switch (m) {
    case 1: return "BOTH BK: ON";
    case 2: return "BOTH BK: OFF";
    case 3: return "LATCH 5S";
    default: return "BOTH BK: ON";
  }
}

inline const char* speedModeLabel(uint8_t m) {
  switch (m) {
    case 1: return "1-MTR HI/LO";
    case 2: return "2-MTR SWIPE";
    case 3: return "1-MTR RAMP";
    case 4: return "1-MTR PULSE";
    default: return "1-MTR HI/LO";
  }
}

inline const char* fallModeLabel(uint8_t m) {
  switch (m) {
    case 1: return "OFF";
    case 2: return "IMPACT";
    case 3: return "FREEFALL";
    case 4: return "IMP+STILL";
    case 5: return "SPIN+IMP";
    case 6: return "VERT DROP";
    default: return "OFF";
  }
}

enum class SetupAction : uint8_t {
  kNone = 0,
  kStep,
  kChanged,
  kSaved,
  kTimeout,
};

enum class CheckResult : uint8_t {
  kNone = 0,
  kOk,
  kNoLink,
};

struct EngineConfig {
  uint8_t steer_mode = ski_cfg::kDefaultSteerMode;
  uint8_t stop_button = ski_cfg::kDefaultStopButton;
  uint8_t estop_mode = ski_cfg::kDefaultEstopMode;
  uint8_t speed_mode = ski_cfg::kDefaultSpeedMode;
  uint8_t fall_mode = ski_cfg::kDefaultFallMode;
  bool has_left_arm_2 = ski_cfg::kHasLeftArm2;

  bool idle_pulse_enabled = ski_cfg::kIdlePulseEnabled;
  uint8_t idle_pulse_duty = ski_cfg::kDutyWeak;
  uint32_t idle_pulse_on_ms = ski_cfg::kIdlePulseOnMs;
  uint32_t idle_pulse_period_ms = ski_cfg::kIdlePulsePeriodMs;

  uint32_t stop_pulse_on_ms = ski_cfg::kStopPulseOnMs;
  uint32_t stop_pulse_period_ms = ski_cfg::kStopPulsePeriodMs;
  uint32_t stop_hold_ms = ski_cfg::kStopHoldMs;
  uint32_t emergency_hold_ms = ski_cfg::kEmergencyHoldMs;
  uint32_t latched_alarm_ms = ski_cfg::kLatchedAlarmMs;
  uint32_t latched_reset_hold_ms = ski_cfg::kLatchedResetHoldMs;
  uint32_t all_clear_tap_ms = ski_cfg::kAllClearTapMs;
  uint32_t disconnect_buzz_ms = ski_cfg::kDisconnectBuzzMs;
  uint32_t joystick_fault_ms = ski_cfg::kJoystickFaultMs;
  uint32_t double_tap_ms = ski_cfg::kDoubleTapMs;
  uint32_t sweep_step_ms = ski_cfg::kSweepStepMs;
  uint32_t sleep_timeout_ms = ski_cfg::kSleepTimeoutMs;
  uint32_t sleep_prompt_ms = ski_cfg::kSleepPromptMs;
  uint32_t setup_timeout_ms = ski_cfg::kSetupTimeoutMs;

  uint32_t rabbit_tap_on_ms = ski_cfg::kRabbitTapOnMs;
  uint32_t rabbit_gap_ms = ski_cfg::kRabbitGapMs;
  uint32_t rabbit_pause_min_ms = ski_cfg::kRabbitPauseMinMs;
  uint32_t rabbit_pause_max_ms = ski_cfg::kRabbitPauseMaxMs;

  uint32_t swipe_lead_ms = ski_cfg::kSwipeLeadMs;
  uint32_t swipe_soa_ms = ski_cfg::kSwipeSoaMs;
  uint32_t swipe_land_ms = ski_cfg::kSwipeLandMs;
  uint32_t swipe_rest_min_ms = ski_cfg::kSwipeRestMinMs;
  uint32_t swipe_rest_max_ms = ski_cfg::kSwipeRestMaxMs;

  uint32_t dyn_pan_period_ms = ski_cfg::kDynPanPeriodMs;
  uint32_t dyn_pan_ramp_ms = ski_cfg::kDynPanRampMs;
  uint8_t steer_min_duty = ski_cfg::kSteerMinDuty;

  uint32_t speed_hilo_hold_ms = ski_cfg::kSpeedHiloHoldMs;
  uint32_t speed_ramp_step_ms = ski_cfg::kSpeedRampStepMs;
  uint32_t speed_ramp_rest_ms = ski_cfg::kSpeedRampRestMs;

  uint32_t speed_pulse_tap_ms = ski_cfg::kSpeedPulseTapMs;
  uint32_t speed_pulse_gaps_faster[4] = {
      ski_cfg::kSpeedPulseGapsFasterMs[0],
      ski_cfg::kSpeedPulseGapsFasterMs[1],
      ski_cfg::kSpeedPulseGapsFasterMs[2],
      ski_cfg::kSpeedPulseGapsFasterMs[3],
  };
  uint32_t speed_pulse_rest_ms = ski_cfg::kSpeedPulseRestMs;
};

struct StepInput {
  uint32_t now_ms = 0;
  float x = 0.0f;            // [-1, 1], right positive
  float y = 0.0f;            // [-1, 1], up positive
  bool click = false;        // Joystick center click
  bool btn_top = false;      // Back Top (Blue = Faster)
  bool btn_bottom = false;   // Back Bottom (Red = Slower)
  bool btn_a = false;        // Front M5 button
  bool connected = false;    // ESP-NOW link up
  bool joystick_ok = true;   // JoyStick Hat I2C OK
  bool buttons_ok = true;    // Dual Button cable plugged in
  bool remote_latched = false;  // Skier StatusFrame kStatusLatched
};

struct StepOutput {
  uint8_t duty[ski_cfg::kMotorCount] = {};  // 0..15 quantized VibraForge duty per motor
  const char* labels[3] = {nullptr, nullptr, nullptr};
  uint8_t label_count = 0;

  bool just_slept = false;
  bool just_woke = false;
  bool sleep_prompt_just_started = false;
  bool joystick_fault = false;
  bool joystick_fault_just_started = false;
  bool buttons_fault = false;
  bool disconnected_input_alert = false;
  bool estop_just_latched = false;
  bool reset_cleared = false;
  bool reset_refused = false;
  CheckResult check_result = CheckResult::kNone;

  void addLabel(const char* lbl) {
    if (lbl && label_count < 3) labels[label_count++] = lbl;
  }
  void prependLabel(const char* lbl) {
    if (!lbl) return;
    if (label_count >= 3) label_count = 2;
    for (int i = label_count; i > 0; --i) labels[i] = labels[i - 1];
    labels[0] = lbl;
    label_count++;
  }
  bool hasLabel(const char* lbl) const {
    for (uint8_t i = 0; i < label_count; ++i) {
      if (labels[i] && strcmp(labels[i], lbl) == 0) return true;
    }
    return false;
  }
};

class PlanEngine {
 public:
  explicit PlanEngine(const EngineConfig& cfg = EngineConfig()) : cfg_(cfg) {
    steer_mode_ = clampMode(cfg.steer_mode, kNumSteerModes);
    stop_button_ = clampMode(cfg.stop_button, kNumStopButtons);
    estop_mode_ = clampMode(cfg.estop_mode, kNumEstopModes);
    speed_mode_ = clampMode(cfg.speed_mode, kNumSpeedModes);
    fall_mode_ = clampMode(cfg.fall_mode, kNumFallModes);
  }

  // Active settings
  uint8_t steerMode() const { return steer_mode_; }
  uint8_t stopButton() const { return stop_button_; }
  uint8_t estopMode() const { return estop_mode_; }
  uint8_t speedMode() const { return speed_mode_; }
  uint8_t fallMode() const { return fall_mode_; }
  bool isLatchedEstopMode() const { return estop_mode_ == 3; }
  bool isLatched() const { return estop_latched_; }
  bool isLatchedAlarmActive() const { return estop_latched_ && latched_alarm_active_; }
  bool isSleeping() const { return sleeping_; }
  bool isInSetup() const { return setup_step_ > 0; }
  uint8_t setupStep() const { return setup_step_; }

  // Draft values while in Setup Mode
  uint8_t draftSteer() const { return draft_steer_; }
  uint8_t draftStop() const { return draft_stop_; }
  uint8_t draftEstop() const { return draft_estop_; }
  uint8_t draftSpeed() const { return draft_speed_; }
  uint8_t draftFall() const { return draft_fall_; }

  // Monotonic event counters for ESP-NOW MotorFrame
  uint8_t sleepSeq() const { return sleep_seq_; }
  uint8_t wakeSeq() const { return wake_seq_; }
  uint8_t alarmSeq() const { return alarm_seq_; }
  uint8_t resetSeq() const { return reset_seq_; }

  void enterSetup(uint32_t now_ms) {
    setup_step_ = 1;
    draft_steer_ = steer_mode_;
    draft_stop_ = stop_button_;
    draft_estop_ = estop_mode_;
    draft_speed_ = speed_mode_;
    draft_fall_ = fall_mode_;
    setup_until_ms_ = now_ms + cfg_.setup_timeout_ms;
    setup_btn_a_prev_ = true;  // require fresh press after entering
    setup_joy_prev_ = 0;

    clearActiveCues();
    estop_latched_ = false;
    latched_alarm_active_ = false;
    all_clear_active_ = false;
    sleeping_ = false;
    last_activity_ms_ = now_ms;
    have_activity_ms_ = true;
  }

  SetupAction stepSetup(uint32_t now_ms, float x, float y, bool btn_a, bool btn_b_short) {
    if (setup_step_ == 0) return SetupAction::kNone;

    const bool a_edge = btn_a && !setup_btn_a_prev_;
    setup_btn_a_prev_ = btn_a;

    // 0=none, 1=item+1 (down), -1=item-1 (up), 2=step+1 (right), -2=step-1 (left)
    int8_t joy_cmd = 0;
    if (fabsf(y) >= fabsf(x)) {
      if (y <= -0.55f) joy_cmd = 1;
      else if (y >= 0.55f) joy_cmd = -1;
    } else {
      if (x >= 0.55f) joy_cmd = 2;
      else if (x <= -0.55f) joy_cmd = -2;
    }
    const int8_t joy_edge = (joy_cmd != 0 && setup_joy_prev_ == 0) ? joy_cmd : 0;
    setup_joy_prev_ = joy_cmd;

    if (btn_b_short) {
      steer_mode_ = draft_steer_;
      stop_button_ = draft_stop_;
      estop_mode_ = draft_estop_;
      speed_mode_ = draft_speed_;
      fall_mode_ = draft_fall_;
      setup_step_ = 0;
      last_activity_ms_ = now_ms;
      have_activity_ms_ = true;
      stop_btn_prev_ = false;
      have_last_tap_ = false;
      stop_btn_suppress_ = false;
      clearActiveCues();
      estop_latched_ = false;
      latched_alarm_active_ = false;
      all_clear_active_ = false;
      return SetupAction::kSaved;
    }

    if (joy_edge == 2 || joy_edge == -2) {
      setup_until_ms_ = now_ms + cfg_.setup_timeout_ms;
      const int8_t delta = (joy_edge == 2) ? 1 : -1;
      setup_step_ = wrapMode(setup_step_, delta, kNumSetupSteps);
      return SetupAction::kStep;
    }

    const int8_t item_delta = a_edge ? 1 : ((joy_edge == 1 || joy_edge == -1) ? joy_edge : 0);
    if (item_delta != 0) {
      setup_until_ms_ = now_ms + cfg_.setup_timeout_ms;
      switch (setup_step_) {
        case 1: draft_steer_ = wrapMode(draft_steer_, item_delta, kNumSteerModes); break;
        case 2: draft_stop_ = wrapMode(draft_stop_, item_delta, kNumStopButtons); break;
        case 3: draft_estop_ = wrapMode(draft_estop_, item_delta, kNumEstopModes); break;
        case 4: draft_speed_ = wrapMode(draft_speed_, item_delta, kNumSpeedModes); break;
        default: draft_fall_ = wrapMode(draft_fall_, item_delta, kNumFallModes); break;
      }
      return SetupAction::kChanged;
    }

    if (ticksDiff(now_ms, setup_until_ms_) >= 0) {
      setup_step_ = 0;
      last_activity_ms_ = now_ms;
      have_activity_ms_ = true;
      return SetupAction::kTimeout;
    }

    return SetupAction::kNone;
  }

  // Guide-side sleep/wake exactly as a confirmed double-click / stick activity would do it
  // (bumps the counters the skier keys its sleep and wake cues on). Used by the demo walkthrough.
  void forceSleep(uint32_t now_ms) {
    if (sleeping_) return;
    clearActiveCues();
    sleep_prompt_active_ = false;
    sleeping_ = true;
    sleep_seq_++;
    last_activity_ms_ = now_ms;
    have_activity_ms_ = true;
  }
  // Treat "now" as fresh activity (cancels any pending idle-sleep prompt).
  void resetIdle(uint32_t now_ms) {
    sleep_prompt_active_ = false;
    last_activity_ms_ = now_ms;
    have_activity_ms_ = true;
  }
  void forceWake(uint32_t now_ms) {
    if (!sleeping_) return;
    sleeping_ = false;
    wake_seq_++;
    last_activity_ms_ = now_ms;
    have_activity_ms_ = true;
  }

  void triggerLowBatteryHaptic(uint32_t now_ms) {
    low_batt_active_ = true;
    low_batt_start_ms_ = now_ms;
  }

  // Silence the 5 s all-motors buzz when the skier presses BOOT on their control unit,
  // while keeping the E-Stop latch active until the guide holds Stop for 1 s to reset.
  // Returns true if an active alarm was silenced.
  bool silenceLatchedAlarm() {
    if (!estop_latched_ || !latched_alarm_active_) return false;
    latched_alarm_active_ = false;
    return true;
  }

  // Sync sleep state when skier long-presses BOOT on the VibraForge Control Unit.
  // Returns true if sleep state actually changed.
  bool setRemoteSleep(bool sleeping, uint32_t now_ms) {
    if (sleeping == sleeping_) return false;
    sleeping_ = sleeping;
    last_activity_ms_ = now_ms;
    have_activity_ms_ = true;
    sleep_prompt_active_ = false;
    if (sleeping_) {
      clearActiveCues();
      estop_latched_ = false;
      latched_alarm_active_ = false;
      all_clear_active_ = false;
    }
    return true;
  }

  StepOutput step(const StepInput& in) {
    StepOutput out;
    const uint32_t now = in.now_ms;

    if (!have_activity_ms_) {
      last_activity_ms_ = now;
      have_activity_ms_ = true;
    }

    float x = in.x;
    float y = in.y;
    bool click = in.click;
    bool btn_top = in.buttons_ok ? in.btn_top : false;
    bool btn_bottom = in.buttons_ok ? in.btn_bottom : false;
    const bool btn_a = in.btn_a;
    out.buttons_fault = !in.buttons_ok;

    // Debounce transient I2C joystick glitches separately from radio link status
    if (in.joystick_ok) {
      joy_bad_active_ = false;
      joystick_fault_ = false;
    } else {
      x = 0.0f;
      y = 0.0f;
      click = false;
      if (!joy_bad_active_) {
        joy_bad_active_ = true;
        joy_bad_since_ms_ = now;
      }
      if (ticksDiff(now, joy_bad_since_ms_) >= static_cast<int32_t>(cfg_.joystick_fault_ms)) {
        if (!joystick_fault_) out.joystick_fault_just_started = true;
        joystick_fault_ = true;
      }
    }
    out.joystick_fault = joystick_fault_;

    // Active Stop / Double-Click Check-Sleep button vs dedicated instant E-Stop button
    const bool stick_is_stop = (stop_button_ == 1);
    const bool stop_btn_raw = stick_is_stop ? click : btn_a;
    const bool dedicated_estop_btn = stick_is_stop ? btn_a : click;
    const bool dedicated_estop_rising = dedicated_estop_btn && !estop_btn_prev_;
    estop_btn_prev_ = dedicated_estop_btn;
    const bool both_back_now = btn_top && btn_bottom;
    const bool both_back_rising = both_back_now && !both_back_prev_;
    both_back_prev_ = both_back_now;

    const bool stop_rising = stop_btn_raw && !stop_btn_prev_;
    const bool stop_falling = !stop_btn_raw && stop_btn_prev_;
    stop_btn_prev_ = stop_btn_raw;

    bool check_sleep_trigger = false;
    if (!estop_latched_) {
      if (stop_rising) {
        stop_press_start_ms_ = now;
        have_stop_press_ = true;
        if (have_last_tap_ && ticksDiff(now, last_tap_ms_) <= static_cast<int32_t>(cfg_.double_tap_ms)) {
          check_sleep_trigger = true;
          have_last_tap_ = false;
          stop_btn_suppress_ = true;
        } else {
          stop_btn_suppress_ = false;
        }
      } else if (stop_falling) {
        if (!stop_btn_suppress_ && have_stop_press_) {
          const int32_t held_ms = ticksDiff(now, stop_press_start_ms_);
          if (held_ms < 300) {
            last_tap_ms_ = now;
            have_last_tap_ = true;
          } else {
            have_last_tap_ = false;
          }
        }
        have_stop_press_ = false;
        stop_btn_suppress_ = false;
      }
    } else {
      // While latched in LATCH 5S mode, holding the Stop button for 1 s resets the latch.
      if (stop_rising) {
        latch_reset_press_start_ms_ = now;
        latch_reset_holding_ = true;
        latch_reset_handled_ = false;
      } else if (!stop_btn_raw) {
        latch_reset_holding_ = false;
        latch_reset_handled_ = false;
      }
      have_last_tap_ = false;
      have_stop_press_ = false;
      stop_btn_suppress_ = true;
    }

    // Activity tracking & waking from sleep
    const bool cancel_prompt_activity = stick_is_stop
                                            ? hasActivity(x, y, false, btn_top, btn_bottom, btn_a)
                                            : hasActivity(x, y, click, btn_top, btn_bottom, false);
    const bool activity = hasActivity(x, y, click, btn_top, btn_bottom, btn_a);
    if (activity) {
      last_activity_ms_ = now;
      if (sleeping_) {
        sleeping_ = false;
        wake_seq_++;
        out.just_woke = true;
      }
    }
    if (cancel_prompt_activity) {
      sleep_prompt_active_ = false;
    }

    // Track radio link drops
    const bool latch_mode = isLatchedEstopMode();
    if (in.connected) {
      was_connected_ = true;
      disc_buzz_active_ = false;
      disc_alert_active_ = false;
    } else {
      if (was_connected_ && !sleeping_) {
        if (latch_mode) {
          if (!estop_latched_) {
            latchEmergency(now, false /*link loss: skier alarms on its own*/, out);
          }
        } else {
          disc_buzz_active_ = true;
          disc_until_ms_ = now + cfg_.disconnect_buzz_ms;
        }
        disc_alert_active_ = true;
        disc_alert_until_ms_ = now + cfg_.disconnect_buzz_ms;
      }
      was_connected_ = false;
      sweep_active_ = false;
      low_batt_active_ = false;
      sleep_prompt_active_ = false;
    }

    // In LATCH 5S mode, follow skier's latch (e.g. guide rebooted during outage) after grace window
    if (latch_mode && in.connected && !sleeping_ && in.remote_latched && !estop_latched_) {
      if (!have_last_reset_ || ticksDiff(now, last_reset_ms_) > 1000) {
        latchEmergency(now, false, out);
      }
    }

    // Expire opt-in sleep prompt cleanly (never auto-sleeps!)
    if (sleep_prompt_active_ && ticksDiff(now, sleep_prompt_until_ms_) >= 0) {
      sleep_prompt_active_ = false;
      last_activity_ms_ = now;
    }

    // Double-click Stop button -> confirm sleep (if prompted) or connection check sweep
    if (check_sleep_trigger) {
      stop_latched_active_ = false;
      stop_start_active_ = false;
      clearSpeedLatch();
      resetArmPattern();
      if (sleep_prompt_active_) {
        sleep_prompt_active_ = false;
        clearActiveCues();
        sleeping_ = true;
        sleep_seq_++;
        out.just_slept = true;
        out.addLabel("SLEEP");
        return out;
      } else if (in.connected) {
        out.check_result = CheckResult::kOk;
        sweep_active_ = true;
        sweep_start_ms_ = now;
      } else {
        out.check_result = CheckResult::kNoLink;
        sweep_active_ = false;
      }
    }

    // Check active timers
    if (emerg_active_ && ticksDiff(now, emerg_until_ms_) >= 0) emerg_active_ = false;
    if (disc_buzz_active_ && ticksDiff(now, disc_until_ms_) >= 0) disc_buzz_active_ = false;
    if (disc_alert_active_ && ticksDiff(now, disc_alert_until_ms_) >= 0) disc_alert_active_ = false;
    if (latched_alarm_active_ && ticksDiff(now, latched_alarm_until_ms_) >= 0) latched_alarm_active_ = false;
    if (all_clear_active_ && ticksDiff(now, all_clear_start_ms_) >= static_cast<int32_t>(3 * cfg_.all_clear_tap_ms)) {
      all_clear_active_ = false;
    }

    const uint8_t sweep_slots = cfg_.has_left_arm_2 ? 5 : 4;
    if (sweep_active_ &&
        (cfg_.sweep_step_ms == 0 ||
         ticksDiff(now, sweep_start_ms_) >= static_cast<int32_t>(sweep_slots * cfg_.sweep_step_ms))) {
      sweep_active_ = false;
    }

    // Suggest opt-in sleep after sleep_timeout_ms idle (never auto-sleeps!)
    if (!sleeping_ && !sleep_prompt_active_ && !estop_latched_ &&
        cfg_.sleep_timeout_ms > 0 && cfg_.sleep_prompt_ms > 0 &&
        !emerg_active_ && !disc_buzz_active_ && !sweep_active_ &&
        ticksDiff(now, last_activity_ms_) >= static_cast<int32_t>(cfg_.sleep_timeout_ms)) {
      sleep_prompt_active_ = true;
      sleep_prompt_until_ms_ = now + cfg_.sleep_prompt_ms;
      out.sleep_prompt_just_started = true;
    }

    if (sleeping_) {
      out.addLabel("SLEEP");
      return out;
    }

    // 1. Highest priority in non-latched mode: link lost (keep on-wire duty 0 so a one-way
    //    return hiccup never blasts a spurious d15 spike to the skier; the skier's own 350 ms
    //    watchdog handles skier-side link-loss buzzing on a real dropout).
    if (disc_buzz_active_) {
      out.addLabel("LINK LOST!");
      return out;
    }

    // 2. Latched E-Stop mode (Step 3 == 3: Bingjian Plan 1 latched safety behavior)
    if (latch_mode) {
      const bool button_trigger = dedicated_estop_rising || both_back_rising || out.joystick_fault_just_started;
      if (button_trigger) {
        latchEmergency(now, true /*count emergency -> restarts 5 s alarm*/, out);
      }

      // Check 1 s Stop-button hold to reset latch
      if (estop_latched_ && latch_reset_holding_ && !latch_reset_handled_ &&
          ticksDiff(now, latch_reset_press_start_ms_) >= static_cast<int32_t>(cfg_.latched_reset_hold_ms)) {
        latch_reset_handled_ = true;
        if (!in.connected || dedicated_estop_btn) {
          // STOP-7: refuse reset while link down or E-Stop button held
          out.reset_refused = true;
        } else {
          estop_latched_ = false;
          latched_alarm_active_ = false;
          reset_seq_++;
          last_reset_ms_ = now;
          have_last_reset_ = true;
          all_clear_active_ = true;
          all_clear_start_ms_ = now;
          out.reset_cleared = true;
        }
      }

      if (estop_latched_) {
        clearActiveCues();
        if (latched_alarm_active_) {
          setAllPresent(out.duty, ski_cfg::kDutyStrong);
          out.addLabel("E-STOP 5S");
        } else {
          out.addLabel("LATCHED");
        }
        if (!in.connected) out.addLabel("NO LINK");
        if (joystick_fault_) out.prependLabel("STICK FAULT");
        return out;
      }
    }

    if (!in.connected) {
      if (activity && out.check_result != CheckResult::kNoLink && !disc_alert_active_) {
        out.disconnected_input_alert = true;
        disc_alert_active_ = true;
        disc_alert_until_ms_ = now + cfg_.disconnect_buzz_ms;
      }
      out.addLabel("NO LINK");
      return out;
    }

    // 2b. E-Stop, no latch (Step 3 == 1: Both Back ON, or Step 3 == 2: Both Back OFF).
    //     Fires on press and buzzes until release, but for at least emergency_hold_ms (default 1 s).
    if (!latch_mode) {
      const bool back_estop_enabled = (estop_mode_ == 1);
      const bool emerg_trigger = dedicated_estop_btn || (back_estop_enabled && both_back_now);
      if ((emerg_trigger || out.joystick_fault_just_started) && cfg_.emergency_hold_ms > 0) {
        emerg_active_ = true;
        emerg_until_ms_ = now + cfg_.emergency_hold_ms;
        emerg_both_arms_ = (steer_mode_ == 3);
      }
      if (emerg_trigger || joystick_fault_ || emerg_active_) {
        const bool keep_min_buzz = emerg_active_;
        clearActiveCues();
        emerg_active_ = keep_min_buzz;  // clearActiveCues() would otherwise cancel the minimum buzz
        const bool both_arms =
            (emerg_trigger || joystick_fault_) ? (steer_mode_ == 3) : emerg_both_arms_;
        out.duty[ski_cfg::kRightArm] = ski_cfg::kDutyStrong;
        if (both_arms) {
          out.duty[ski_cfg::kLeftArm] = ski_cfg::kDutyStrong;
          if (cfg_.has_left_arm_2) out.duty[ski_cfg::kLeftArm2] = ski_cfg::kDutyStrong;
        }
        if (joystick_fault_) out.addLabel("STICK FAULT");
        out.addLabel("E-STOP");
        return out;
      }
    }

    // 3. Normal controls (Joystick = Steering ONLY; Back Top = Faster, Back Bot = Slower ALWAYS)
    bool non_emerg_stop = false;
    bool left_arm_claimed = false;
    const bool stop_btn_hold = stop_btn_raw && !stop_btn_suppress_;
    const bool joy_left_now = (x <= -kSteerDeadzone);
    const bool joy_left_rising = joy_left_now && !joy_left_prev_;
    joy_left_prev_ = joy_left_now;

    // 3a. Steering Style (1=RABBIT, 2=SWIPE, 3=2-ARM, 4=PHANTOM, 5=DYN-PAN)
    if (steer_mode_ == 3) {
      resetPattern();
      if (joy_left_now) {
        const uint8_t target = (speed_mode_ == 2 && cfg_.has_left_arm_2) ? ski_cfg::kLeftArm2 : ski_cfg::kLeftArm;
        out.duty[target] = ski_cfg::kDutyStrong;
        left_arm_claimed = true;
        out.addLabel("LEFT");
        if (joy_left_rising && !(btn_top || btn_bottom)) {
          clearSpeedLatch();
          resetArmPattern();
        }
      } else if (x >= kSteerDeadzone) {
        out.duty[ski_cfg::kRightArm] = ski_cfg::kDutyStrong;
        out.addLabel("RIGHT");
      }
    } else if (steer_mode_ == 1) {
      const char* lbl = applyRabbitHop(out.duty, x, y, now);
      if (lbl) out.addLabel(lbl);
    } else if (steer_mode_ == 2) {
      const char* lbl = applyMotionSwipe(out.duty, x, y, now);
      if (lbl) out.addLabel(lbl);
    } else if (steer_mode_ == 4) {
      const char* lbl = applyPhantomPan(out.duty, x, y);
      if (lbl) out.addLabel(lbl);
    } else {
      const char* lbl = applyDynamicPan(out.duty, x, y, now);
      if (lbl) out.addLabel(lbl);
    }

    // Chest double-tap all-clear (450 ms after LATCH 5S reset) overrides chest motors cleanly
    if (all_clear_active_) {
      const uint32_t t = now - all_clear_start_ms_;
      const uint8_t d = (t < cfg_.all_clear_tap_ms || t >= 2 * cfg_.all_clear_tap_ms)
                            ? ski_cfg::kDutyRabbitLow
                            : ski_cfg::kDutyOff;
      out.duty[ski_cfg::kChestLeft] = d;
      out.duty[ski_cfg::kChestRight] = d;
      out.prependLabel("ALL CLEAR");
    }

    // 3b. Unified Back Speed triggers + Chosen Stop button across all steering modes
    if (stop_rising && !stop_btn_suppress_ && cfg_.stop_hold_ms > 0) {
      stop_latched_active_ = true;
      stop_until_ms_ = now + cfg_.stop_hold_ms;
    }
    if (btn_top) {
      stop_latched_active_ = false;  // Faster cancels tap-latched Stop immediately
    }
    if (stop_latched_active_ && ticksDiff(now, stop_until_ms_) >= 0) {
      stop_latched_active_ = false;
    }

    if (speed_latch_active_ && ticksDiff(now, speed_latch_until_ms_) >= 0) {
      clearSpeedLatch();
    }

    // 0=none, 1=Faster (Blue), 2=Slower (Red; Red wins over Blue when Both Back E-Stop is OFF)
    const uint8_t held_speed_dir = (btn_bottom || btn_top) ? (btn_bottom ? 2 : 1) : 0;
    const bool speed_btn_rising = (held_speed_dir != 0 && held_speed_dir != speed_btn_prev_);
    speed_btn_prev_ = held_speed_dir;

    if (stop_btn_hold || stop_latched_active_) {
      resetArmPattern();
      clearSpeedLatch();
      non_emerg_stop = true;
    } else if (held_speed_dir != 0 || speed_latch_active_) {
      const bool held_speed = (held_speed_dir != 0);
      const uint8_t dir_tag = held_speed ? held_speed_dir : speed_latch_dir_;
      const bool faster = (dir_tag == 1);
      if (speed_btn_rising) resetArmPattern();

      // Clear any 2-ARM Turn Left on left arm so speed cue plays cleanly (right_arm stays active)
      out.duty[ski_cfg::kLeftArm] = 0;
      out.duty[ski_cfg::kLeftArm2] = 0;

      if (speed_mode_ == 2 || speed_mode_ == 3 || speed_mode_ == 4) {
        SeqTiming seq;
        if (speed_mode_ == 2) {
          seq = applyArmSpeedSwipe(out.duty, faster, now);
        } else if (speed_mode_ == 3) {
          seq = applyArmSpeedRamp(out.duty, faster, now);
        } else {
          seq = applyArmSpeedPulse(out.duty, faster, now);
        }

        if (speed_btn_rising) {
          // Faster plays 2 complete sequences on tap; Slower plays 1 complete sequence on tap
          speed_latch_active_ = true;
          speed_latch_dir_ = dir_tag;
          speed_latch_until_ms_ =
              arm_pattern_start_ms_ + (faster ? (seq.cycle_ms + seq.seq_len_ms) : seq.seq_len_ms);
        } else if (held_speed && !speed_latch_active_) {
          // Still holding past tap latch: finish current active phrase cleanly on release
          if (seq.in_active_phrase) {
            speed_latch_active_ = true;
            speed_latch_dir_ = dir_tag;
            speed_latch_until_ms_ = seq.seq_end_ms;
          }
        }
      } else {
        // Speed Mode 1: 1-MTR HI/LO (Faster = 2 weak d10 pulses on tap / solid held; Slower = solid d15)
        if (speed_btn_rising) {
          arm_pattern_active_ = true;
          arm_pattern_start_ms_ = now;
          arm_pattern_dir_ = dir_tag;
          if (cfg_.speed_hilo_hold_ms > 0) {
            speed_latch_active_ = true;
            speed_latch_dir_ = dir_tag;
            speed_latch_until_ms_ = now + (faster ? 520 : cfg_.speed_hilo_hold_ms);
          }
        }
        if (faster && arm_pattern_active_) {
          const int32_t el = ticksDiff(now, arm_pattern_start_ms_);
          out.duty[ski_cfg::kLeftArm] = (el >= 200 && el < 320) ? 0 : ski_cfg::kDutyWeak;
        } else {
          out.duty[ski_cfg::kLeftArm] = faster ? ski_cfg::kDutyWeak : ski_cfg::kDutyStrong;
        }
      }
      left_arm_claimed = true;
      out.addLabel(faster ? "FASTER" : "SLOWER");
    } else {
      resetArmPattern();
      clearSpeedLatch();
    }

    // Apply Non-Emergency Stop rapid strong pulse on ONE left-arm motor only (left_arm, addr 0)
    if (non_emerg_stop) {
      if (!stop_start_active_) {
        stop_start_active_ = true;
        stop_start_ms_ = now;
      }
      const uint32_t el = now - stop_start_ms_;
      out.duty[ski_cfg::kLeftArm] =
          pulseOn(el, cfg_.stop_pulse_on_ms, cfg_.stop_pulse_period_ms) ? ski_cfg::kDutyStrong : 0;
      out.duty[ski_cfg::kLeftArm2] = 0;
      left_arm_claimed = true;
      out.prependLabel("STOP");
    } else {
      stop_start_active_ = false;
    }

    // Any active input immediately cancels check sweep or low-battery haptic
    if (out.label_count > 0) {
      sweep_active_ = false;
      low_batt_active_ = false;
    } else if (sweep_active_) {
      low_batt_active_ = false;
      const uint32_t idx = (now - sweep_start_ms_) / cfg_.sweep_step_ms;
      const uint8_t slot = sweepSlotAt(idx);
      if (slot < ski_cfg::kMotorCount) {
        out.duty[slot] = ski_cfg::kDutyMedium;
        left_arm_claimed = true;
        out.addLabel("CHECK OK");
      }
    } else if (low_batt_active_) {
      // Left arm: strong (d15) -> medium (d13) -> weak (d10), repeated 3x
      const uint32_t pass_ms = 3 * ski_cfg::kLowBattStepMs;
      const uint32_t cycle_ms = pass_ms + ski_cfg::kLowBattGapMs;
      const uint32_t total_ms = (ski_cfg::kLowBattRepeats - 1) * cycle_ms + pass_ms;
      const int32_t el = ticksDiff(now, low_batt_start_ms_);
      if (el < 0 || static_cast<uint32_t>(el) >= total_ms) {
        low_batt_active_ = false;
      } else {
        const uint32_t in_cycle = static_cast<uint32_t>(el) % cycle_ms;
        out.duty[ski_cfg::kLeftArm2] = 0;
        if (in_cycle < pass_ms) {
          static constexpr uint8_t kLevels[3] = {
              ski_cfg::kDutyStrong, ski_cfg::kDutyMedium, ski_cfg::kDutyWeak};
          out.duty[ski_cfg::kLeftArm] = kLevels[in_cycle / ski_cfg::kLowBattStepMs];
        }
        left_arm_claimed = true;
        out.addLabel("LOW BATT");
      }
    }

    // Optional idle pulse on left_arm when nothing else is active
    if (!left_arm_claimed && cfg_.idle_pulse_enabled) {
      if (pulseOn(now, cfg_.idle_pulse_on_ms, cfg_.idle_pulse_period_ms)) {
        out.duty[ski_cfg::kLeftArm] = cfg_.idle_pulse_duty;
      }
      if (out.label_count == 0) out.addLabel("IDLE PULSE");
    }

    if (joystick_fault_) {
      out.prependLabel("STICK FAULT");
    } else if (out.buttons_fault && out.label_count == 0) {
      out.addLabel("BTN FAULT");
    } else if (out.label_count == 0) {
      out.addLabel("READY");
    }

    return out;
  }

 private:
  static constexpr float kHalfPi = 1.57079632679f;
  static constexpr float kPi = 3.14159265359f;
  static constexpr float kSteerDeadzone = 0.20f;
  static constexpr float kSharpThreshold = 0.65f;
  static constexpr float kPanCutoff = 0.08f;

  // Map a normalized power-law weight [kPanCutoff..1] into perceptible VibraForge duty [duty_min..15].
  static uint8_t phantomDuty(float weight, float duty_min, float duty_max = 15.0f) {
    if (weight < kPanCutoff) return 0;
    float frac = (weight - kPanCutoff) / (1.0f - kPanCutoff);
    if (frac > 1.0f) frac = 1.0f;
    const long d = lroundf(duty_min + (duty_max - duty_min) * frac);
    if (d <= 0) return 0;
    if (d >= 15) return 15;
    return static_cast<uint8_t>(d);
  }

  struct SeqTiming {
    bool in_active_phrase = false;
    uint32_t seq_end_ms = 0;
    uint32_t seq_len_ms = 0;
    uint32_t cycle_ms = 0;
  };

  static int32_t ticksDiff(uint32_t a, uint32_t b) {
    return static_cast<int32_t>(a - b);
  }

  static bool pulseOn(uint32_t elapsed_ms, uint32_t on_ms, uint32_t period_ms) {
    if (period_ms == 0) return true;
    return (elapsed_ms % period_ms) < on_ms;
  }

  static uint8_t clampMode(uint8_t val, uint8_t max_val) {
    return (val >= 1 && val <= max_val) ? val : 1;
  }

  static uint8_t wrapMode(uint8_t cur, int8_t delta, uint8_t max_val) {
    int v = static_cast<int>(cur) - 1 + delta;
    while (v < 0) v += max_val;
    return static_cast<uint8_t>((v % max_val) + 1);
  }

  static bool hasActivity(float x, float y, bool click, bool btn_top, bool btn_bottom, bool btn_a) {
    return fabsf(x) >= kSteerDeadzone || fabsf(y) >= kSteerDeadzone ||
           click || btn_top || btn_bottom || btn_a;
  }

  uint8_t sweepSlotAt(uint32_t idx) const {
    if (cfg_.has_left_arm_2) {
      return (idx < ski_cfg::kMotorCount) ? static_cast<uint8_t>(idx) : ski_cfg::kMotorCount;
    }
    static constexpr uint8_t kFourSlots[4] = {
        ski_cfg::kChestLeft, ski_cfg::kChestRight, ski_cfg::kLeftArm, ski_cfg::kRightArm};
    return (idx < 4) ? kFourSlots[idx] : ski_cfg::kMotorCount;
  }

  void setAllPresent(uint8_t duty[ski_cfg::kMotorCount], uint8_t val) const {
    for (uint8_t i = 0; i < ski_cfg::kMotorCount; ++i) {
      if (i == ski_cfg::kLeftArm2 && !cfg_.has_left_arm_2) continue;
      duty[i] = val;
    }
  }

  void latchEmergency(uint32_t now_ms, bool increment_alarm_seq, StepOutput& out) {
    estop_latched_ = true;
    latched_alarm_active_ = true;
    latched_alarm_until_ms_ = now_ms + cfg_.latched_alarm_ms;
    all_clear_active_ = false;
    if (increment_alarm_seq) alarm_seq_++;
    out.estop_just_latched = true;
  }

  void resetPattern() {
    pattern_active_ = false;
    pattern_dir_ = 0;
  }

  void resetArmPattern() {
    arm_pattern_active_ = false;
    arm_pattern_dir_ = 0;
  }

  void clearSpeedLatch() {
    speed_latch_active_ = false;
    speed_latch_dir_ = 0;
  }

  void clearActiveCues() {
    emerg_active_ = false;
    stop_start_active_ = false;
    stop_latched_active_ = false;
    sweep_active_ = false;
    low_batt_active_ = false;
    sleep_prompt_active_ = false;
    resetPattern();
    resetArmPattern();
    clearSpeedLatch();
    speed_btn_prev_ = 0;
    joy_left_prev_ = false;
  }

  uint32_t advancePattern(uint32_t now_ms, uint8_t dir_key, uint32_t cycle_ms) {
    if (!pattern_active_ || pattern_dir_ != dir_key) {
      pattern_active_ = true;
      pattern_start_ms_ = now_ms;
      pattern_dir_ = dir_key;
      return 0;
    }
    const int32_t el = ticksDiff(now_ms, pattern_start_ms_);
    if (el < 0 || static_cast<uint32_t>(el) >= cycle_ms) {
      pattern_start_ms_ = now_ms;
      return 0;
    }
    return static_cast<uint32_t>(el);
  }

  // HaptiX Cutaneous Rabbit (3 crisp 40 ms taps at d14-d15 hopping across chest)
  const char* applyRabbitHop(uint8_t duty[ski_cfg::kMotorCount], float x, float y, uint32_t now_ms) {
    float mag = sqrtf(x * x + y * y);
    if (mag > 1.0f) mag = 1.0f;
    if (mag < kSteerDeadzone) {
      resetPattern();
      return nullptr;
    }

    float r_norm = (mag - kSteerDeadzone) / (1.0f - kSteerDeadzone);
    if (r_norm > 1.0f) r_norm = 1.0f;
    const float urgency = (y < 0.0f) ? (0.35f * (1.0f - r_norm)) : (0.35f + 0.65f * r_norm);
    const uint8_t tap_duty = (urgency >= 0.50f) ? ski_cfg::kDutyStrong : ski_cfg::kDutyRabbitLow;

    const uint32_t step_ms = cfg_.rabbit_tap_on_ms + cfg_.rabbit_gap_ms;
    const uint32_t pause_ms = static_cast<uint32_t>(lroundf(
        static_cast<float>(cfg_.rabbit_pause_max_ms) -
        static_cast<float>(cfg_.rabbit_pause_max_ms - cfg_.rabbit_pause_min_ms) * urgency));

    const float theta = atan2f(x, fabsf(y));
    const float u = (theta + kHalfPi) / kPi;  // 0=left, 0.5=center, 1=right

    // Target encoding: 0=left, 1=right, 2=both
    uint8_t seq[3] = {0, 0, 0};
    uint8_t seq_len = 3;
    uint8_t dir_key = 0;
    const char* label = nullptr;

    if (fabsf(x) < kSteerDeadzone) {
      dir_key = 3;  // center
      seq[0] = 2;
      seq[1] = 2;
      seq_len = 2;
      label = (y < 0.0f) ? "BACK" : "STRAIGHT";
    } else if (x < 0.0f) {
      dir_key = 1;  // left
      if (u < 0.17f) {
        seq[0] = 0; seq[1] = 0; seq[2] = 0; label = "SHARP L";
      } else if (u < 0.34f) {
        seq[0] = 1; seq[1] = 0; seq[2] = 0; label = "LEFT";
      } else {
        seq[0] = 1; seq[1] = 1; seq[2] = 0; label = "GENTLE L";
      }
    } else {
      dir_key = 2;  // right
      if (u > 0.83f) {
        seq[0] = 1; seq[1] = 1; seq[2] = 1; label = "SHARP R";
      } else if (u > 0.66f) {
        seq[0] = 0; seq[1] = 1; seq[2] = 1; label = "RIGHT";
      } else {
        seq[0] = 0; seq[1] = 0; seq[2] = 1; label = "GENTLE R";
      }
    }

    const uint32_t cycle_ms = seq_len * step_ms + pause_ms;
    const uint32_t elapsed = advancePattern(now_ms, dir_key, cycle_ms);
    const uint32_t step_idx = elapsed / step_ms;
    const uint32_t step_offset = elapsed % step_ms;
    if (step_idx < seq_len && step_offset < cfg_.rabbit_tap_on_ms) {
      const uint8_t target = seq[step_idx];
      if (target == 2) {
        duty[ski_cfg::kChestLeft] = tap_duty;
        duty[ski_cfg::kChestRight] = tap_duty;
      } else if (target == 0) {
        duty[ski_cfg::kChestLeft] = tap_duty;
      } else {
        duty[ski_cfg::kChestRight] = tap_duty;
      }
    }
    return label;
  }

  // HaptiX Apparent Vibrotactile Motion Swipe (overlapping L->R / R->L at d14-d15)
  const char* applyMotionSwipe(uint8_t duty[ski_cfg::kMotorCount], float x, float y, uint32_t now_ms) {
    float mag = sqrtf(x * x + y * y);
    if (mag > 1.0f) mag = 1.0f;
    if (mag < kSteerDeadzone) {
      resetPattern();
      return nullptr;
    }

    float r_norm = (mag - kSteerDeadzone) / (1.0f - kSteerDeadzone);
    if (r_norm > 1.0f) r_norm = 1.0f;
    const float urgency = (y < 0.0f) ? (0.35f * (1.0f - r_norm)) : (0.35f + 0.65f * r_norm);
    const uint32_t rest_ms = static_cast<uint32_t>(lroundf(
        static_cast<float>(cfg_.swipe_rest_max_ms) -
        static_cast<float>(cfg_.swipe_rest_max_ms - cfg_.swipe_rest_min_ms) * urgency));

    if (fabsf(x) < kSteerDeadzone) {
      const uint32_t cycle_ms = cfg_.swipe_land_ms + rest_ms;
      const uint32_t elapsed = advancePattern(now_ms, 3, cycle_ms);
      if (elapsed < cfg_.swipe_land_ms) {
        duty[ski_cfg::kChestLeft] = ski_cfg::kDutyRabbitLow;
        duty[ski_cfg::kChestRight] = ski_cfg::kDutyRabbitLow;
      }
      return (y < 0.0f) ? "BACK" : "STRAIGHT";
    }

    const bool going_right = (x > 0.0f);
    const uint8_t dir_key = going_right ? 2 : 1;
    const uint8_t first_m = going_right ? ski_cfg::kChestLeft : ski_cfg::kChestRight;
    const uint8_t last_m = going_right ? ski_cfg::kChestRight : ski_cfg::kChestLeft;
    const uint32_t t2_end = cfg_.swipe_soa_ms + cfg_.swipe_land_ms;
    const uint32_t cycle_ms = t2_end + rest_ms;
    const uint32_t elapsed = advancePattern(now_ms, dir_key, cycle_ms);

    if (elapsed < cfg_.swipe_lead_ms) duty[first_m] = ski_cfg::kDutyRabbitLow;
    if (elapsed >= cfg_.swipe_soa_ms && elapsed < t2_end) duty[last_m] = ski_cfg::kDutyStrong;

    if (going_right) return (mag >= kSharpThreshold) ? "SHARP R" : "SWIPE R";
    return (mag >= kSharpThreshold) ? "SHARP L" : "SWIPE L";
  }

  // Static Phantom Tactile Sensation / Funneling (Seiler et al., EuroHaptics 2020):
  // Simultaneous chest_left + chest_right power-law balance mapped into perceptible [d10..d15].
  const char* applyPhantomPan(uint8_t duty[ski_cfg::kMotorCount], float x, float y) {
    resetPattern();
    float mag = sqrtf(x * x + y * y);
    if (mag > 1.0f) mag = 1.0f;
    if (mag < kSteerDeadzone) return nullptr;

    const float theta = atan2f(x, fabsf(y));
    const float u = (theta + kHalfPi) / kPi;  // 0=hard left, 0.5=center, 1=hard right
    const float duty_min = static_cast<float>(cfg_.steer_min_duty);

    const float w_l = sqrtf((1.0f - u) > 0.0f ? (1.0f - u) : 0.0f);
    const float w_r = sqrtf(u > 0.0f ? u : 0.0f);
    duty[ski_cfg::kChestLeft] = phantomDuty(w_l, duty_min);
    duty[ski_cfg::kChestRight] = phantomDuty(w_r, duty_min);

    if (fabsf(x) < kSteerDeadzone) return (y < 0.0f) ? "BACK" : "STRAIGHT";
    if (x < 0.0f) return (mag >= kSharpThreshold) ? "SHARP L" : "PAN L";
    return (mag >= kSharpThreshold) ? "SHARP R" : "PAN R";
  }

  // Dynamic Between-Tactor Display (Eguchi et al., EuroHaptics 2022):
  // Hard L/R extremes: solid d15 on single chest motor.
  // Between-tactor angles: 1 Hz trapezoidal perturbation with 100 ms power-law crossfade ramps,
  // dwelling longer on the target side proportional to inverse distance.
  const char* applyDynamicPan(uint8_t duty[ski_cfg::kMotorCount], float x, float y, uint32_t now_ms) {
    float mag = sqrtf(x * x + y * y);
    if (mag > 1.0f) mag = 1.0f;
    if (mag < kSteerDeadzone) {
      resetPattern();
      return nullptr;
    }

    const float theta = atan2f(x, fabsf(y));
    const float u = (theta + kHalfPi) / kPi;  // 0=hard left, 0.5=center, 1=hard right
    const float duty_min = static_cast<float>(cfg_.steer_min_duty);

    if (u <= kPanCutoff) {
      resetPattern();
      duty[ski_cfg::kChestLeft] = ski_cfg::kDutyStrong;
    } else if (u >= 1.0f - kPanCutoff) {
      resetPattern();
      duty[ski_cfg::kChestRight] = ski_cfg::kDutyStrong;
    } else {
      const uint32_t period_ms = (cfg_.dyn_pan_period_ms >= 200) ? cfg_.dyn_pan_period_ms : 200;
      uint32_t ramp_ms = cfg_.dyn_pan_ramp_ms;
      if (ramp_ms > period_ms / 4) ramp_ms = period_ms / 4;
      if (ramp_ms < 20) ramp_ms = 20;
      const uint32_t dwell_total = period_ms - 2 * ramp_ms;
      const uint32_t dwell_a = static_cast<uint32_t>(lroundf((1.0f - u) * static_cast<float>(dwell_total)));
      const uint32_t dwell_b = dwell_total - dwell_a;

      const uint32_t elapsed = advancePattern(now_ms, 4, period_ms);
      if (elapsed < dwell_a) {
        duty[ski_cfg::kChestLeft] = ski_cfg::kDutyStrong;
        duty[ski_cfg::kChestRight] = 0;
      } else if (elapsed < dwell_a + ramp_ms) {
        const float frac = static_cast<float>(elapsed - dwell_a) / static_cast<float>(ramp_ms);
        duty[ski_cfg::kChestLeft] = phantomDuty(sqrtf((1.0f - frac) > 0.0f ? (1.0f - frac) : 0.0f), duty_min);
        duty[ski_cfg::kChestRight] = phantomDuty(sqrtf(frac > 0.0f ? frac : 0.0f), duty_min);
      } else if (elapsed < dwell_a + ramp_ms + dwell_b) {
        duty[ski_cfg::kChestLeft] = 0;
        duty[ski_cfg::kChestRight] = ski_cfg::kDutyStrong;
      } else {
        const float frac =
            static_cast<float>(elapsed - (dwell_a + ramp_ms + dwell_b)) / static_cast<float>(ramp_ms);
        duty[ski_cfg::kChestLeft] = phantomDuty(sqrtf(frac > 0.0f ? frac : 0.0f), duty_min);
        duty[ski_cfg::kChestRight] = phantomDuty(sqrtf((1.0f - frac) > 0.0f ? (1.0f - frac) : 0.0f), duty_min);
      }
    }

    if (fabsf(x) < kSteerDeadzone) return (y < 0.0f) ? "BACK" : "STRAIGHT";
    if (x < 0.0f) return (mag >= kSharpThreshold) ? "SHARP L" : "DYN L";
    return (mag >= kSharpThreshold) ? "SHARP R" : "DYN R";
  }

  // Speed Mode 3: 1-motor left-arm fast intensity ramp (d0->d15 Faster, d15->d0 Slower)
  SeqTiming applyArmSpeedRamp(uint8_t duty[ski_cfg::kMotorCount], bool faster, uint32_t now_ms) {
    const uint8_t dir_key = faster ? 31 : 32;
    const uint32_t step_ms = (cfg_.speed_ramp_step_ms > 0) ? cfg_.speed_ramp_step_ms : 1;
    const uint32_t ramp_ms = 16 * step_ms;
    const uint32_t cycle_ms = ramp_ms + cfg_.speed_ramp_rest_ms;
    const uint32_t elapsed = advanceArmPattern(now_ms, dir_key, cycle_ms);

    duty[ski_cfg::kLeftArm2] = 0;
    if (elapsed < ramp_ms) {
      const uint8_t idx = static_cast<uint8_t>(elapsed / step_ms);
      duty[ski_cfg::kLeftArm] = faster ? idx : static_cast<uint8_t>(15 - idx);
    } else {
      duty[ski_cfg::kLeftArm] = 0;
    }
    return {elapsed < ramp_ms, arm_pattern_start_ms_ + ramp_ms, ramp_ms, cycle_ms};
  }

  // Speed Mode 2: 2-motor left-arm elbow<->wrist overlapping swipe (falls back to ramp if 4-motor)
  SeqTiming applyArmSpeedSwipe(uint8_t duty[ski_cfg::kMotorCount], bool faster, uint32_t now_ms) {
    if (!cfg_.has_left_arm_2) return applyArmSpeedRamp(duty, faster, now_ms);
    const uint8_t dir_key = faster ? 21 : 22;
    const uint32_t t2_end = cfg_.swipe_soa_ms + cfg_.swipe_land_ms;
    const uint32_t cycle_ms = t2_end + 140;
    const uint32_t elapsed = advanceArmPattern(now_ms, dir_key, cycle_ms);

    const uint8_t first_m = faster ? ski_cfg::kLeftArm : ski_cfg::kLeftArm2;
    const uint8_t last_m = faster ? ski_cfg::kLeftArm2 : ski_cfg::kLeftArm;
    const uint8_t first_d = faster ? ski_cfg::kDutySwipeSoft : ski_cfg::kDutyStrong;
    const uint8_t last_d = faster ? ski_cfg::kDutyStrong : ski_cfg::kDutySwipeSoft;

    if (elapsed < cfg_.swipe_lead_ms) duty[first_m] = first_d;
    if (elapsed >= cfg_.swipe_soa_ms && elapsed < t2_end) duty[last_m] = last_d;
    return {elapsed < t2_end, arm_pattern_start_ms_ + t2_end, t2_end, cycle_ms};
  }

  // Speed Mode 4: 1-motor left-arm parking-sensor pulse rate (Accelerando Faster / Ritardando Slower)
  //   Faster: 5 crisp 50 ms taps at d15 with shrinking OFF gaps {180, 125, 80, 45} ms (4 Hz -> 10.5 Hz)
  //   Slower: 5 crisp 50 ms taps at d15 with widening OFF gaps  {45, 80, 125, 180} ms (10.5 Hz -> 4 Hz)
  SeqTiming applyArmSpeedPulse(uint8_t duty[ski_cfg::kMotorCount], bool faster, uint32_t now_ms) {
    const uint8_t dir_key = faster ? 41 : 42;
    const uint32_t tap_ms = cfg_.speed_pulse_tap_ms;
    uint32_t phrase_ms = tap_ms * ski_cfg::kSpeedPulseNumTaps;
    for (int i = 0; i < 4; ++i) phrase_ms += cfg_.speed_pulse_gaps_faster[i];
    const uint32_t cycle_ms = phrase_ms + cfg_.speed_pulse_rest_ms;
    const uint32_t elapsed = advanceArmPattern(now_ms, dir_key, cycle_ms);

    duty[ski_cfg::kLeftArm2] = 0;
    bool on = false;
    if (elapsed < phrase_ms) {
      uint32_t cursor = 0;
      for (int i = 0; i < ski_cfg::kSpeedPulseNumTaps; ++i) {
        if (elapsed >= cursor && elapsed < cursor + tap_ms) {
          on = true;
          break;
        }
        cursor += tap_ms;
        if (i < 4) {
          const int gap_idx = faster ? i : (3 - i);
          cursor += cfg_.speed_pulse_gaps_faster[gap_idx];
        }
      }
    }
    duty[ski_cfg::kLeftArm] = on ? ski_cfg::kDutyStrong : 0;
    return {elapsed < phrase_ms, arm_pattern_start_ms_ + phrase_ms, phrase_ms, cycle_ms};
  }

  uint32_t advanceArmPattern(uint32_t now_ms, uint8_t dir_key, uint32_t cycle_ms) {
    if (!arm_pattern_active_ || arm_pattern_dir_ != dir_key) {
      arm_pattern_active_ = true;
      arm_pattern_start_ms_ = now_ms;
      arm_pattern_dir_ = dir_key;
      return 0;
    }
    const int32_t el = ticksDiff(now_ms, arm_pattern_start_ms_);
    if (el < 0 || static_cast<uint32_t>(el) >= cycle_ms) {
      arm_pattern_start_ms_ = now_ms;
      return 0;
    }
    return static_cast<uint32_t>(el);
  }

  EngineConfig cfg_;
  uint8_t steer_mode_ = 1;
  uint8_t stop_button_ = 1;
  uint8_t estop_mode_ = 1;
  uint8_t speed_mode_ = 1;
  uint8_t fall_mode_ = 1;

  // Setup Mode state
  uint8_t setup_step_ = 0;
  uint8_t draft_steer_ = 1;
  uint8_t draft_stop_ = 1;
  uint8_t draft_estop_ = 1;
  uint8_t draft_speed_ = 1;
  uint8_t draft_fall_ = 1;
  uint32_t setup_until_ms_ = 0;
  bool setup_btn_a_prev_ = false;
  int8_t setup_joy_prev_ = 0;

  // Runtime state
  bool sleeping_ = false;
  bool was_connected_ = false;
  bool emerg_active_ = false;
  uint32_t emerg_until_ms_ = 0;
  bool emerg_both_arms_ = false;

  // Latched E-Stop state (Step 3 == 3)
  bool estop_latched_ = false;
  bool latched_alarm_active_ = false;
  uint32_t latched_alarm_until_ms_ = 0;
  bool latch_reset_holding_ = false;
  bool latch_reset_handled_ = false;
  uint32_t latch_reset_press_start_ms_ = 0;
  bool have_last_reset_ = false;
  uint32_t last_reset_ms_ = 0;
  bool all_clear_active_ = false;
  uint32_t all_clear_start_ms_ = 0;
  bool estop_btn_prev_ = false;
  bool both_back_prev_ = false;

  // Event counters for ESP-NOW
  uint8_t sleep_seq_ = 0;
  uint8_t wake_seq_ = 0;
  uint8_t alarm_seq_ = 0;
  uint8_t reset_seq_ = 0;

  // Stop / double-tap / sleep prompt / sweep / low-batt timers
  bool stop_btn_prev_ = false;
  bool have_stop_press_ = false;
  uint32_t stop_press_start_ms_ = 0;
  bool have_last_tap_ = false;
  uint32_t last_tap_ms_ = 0;
  bool stop_btn_suppress_ = false;
  bool stop_start_active_ = false;
  uint32_t stop_start_ms_ = 0;
  bool stop_latched_active_ = false;
  uint32_t stop_until_ms_ = 0;

  bool pattern_active_ = false;
  uint32_t pattern_start_ms_ = 0;
  uint8_t pattern_dir_ = 0;

  bool arm_pattern_active_ = false;
  uint32_t arm_pattern_start_ms_ = 0;
  uint8_t arm_pattern_dir_ = 0;

  bool speed_latch_active_ = false;
  uint8_t speed_latch_dir_ = 0;
  uint32_t speed_latch_until_ms_ = 0;
  uint8_t speed_btn_prev_ = 0;
  bool joy_left_prev_ = false;

  bool disc_buzz_active_ = false;
  uint32_t disc_until_ms_ = 0;
  bool disc_alert_active_ = false;
  uint32_t disc_alert_until_ms_ = 0;

  bool joy_bad_active_ = false;
  uint32_t joy_bad_since_ms_ = 0;
  bool joystick_fault_ = false;

  bool have_activity_ms_ = false;
  uint32_t last_activity_ms_ = 0;
  bool sleep_prompt_active_ = false;
  uint32_t sleep_prompt_until_ms_ = 0;

  bool sweep_active_ = false;
  uint32_t sweep_start_ms_ = 0;
  bool low_batt_active_ = false;
  uint32_t low_batt_start_ms_ = 0;
};

}  // namespace ski_ctl
