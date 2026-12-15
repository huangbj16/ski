# Ski Guide Control Engine (Joystick = Steering ONLY), with 5-Step Spoken Setup Mode:
#   Step 1 - Steering Style    (1..5): RABBIT (HaptiX), SWIPE (HaptiX), 2-ARM, PHANTOM (Seiler), DYN-PAN (Eguchi)
#   Step 2 - Stop / E-Stop Btn (1..2): STICK CLICK (2x=Check/Sleep, Front M5=E-Stop)
#                                      FRONT M5    (2x=Check/Sleep, Stick Click=E-Stop)
#   Step 3 - Both Back E-Stop  (1..2): ON (Blue+Red together also fire E-Stop), OFF (Slower wins)
#   Step 4 - Left-Arm Speed    (1..3): 1-MTR HI/LO, 2-MTR SWIPE (elbow<->wrist), 1-MTR RAMP (d0<->d15)
#   Step 5 - Fall Detection    (1..6): off, impact, freefall_impact, impact_then_still, spin_impact, vertical_drop
#
# Fixed in ALL steering modes (including 2-ARM):
#   - Back Top (Blue):  Faster (per Step 4 Speed Cue)
#   - Back Bot (Red):   Slower (per Step 4 Speed Cue)
#   - Chosen Stop btn:  Tap = 3 pulses (hold = continuous) on left_arm ONLY (d15); Double-click = Check / Sleep
#   - Other btn:        Instant Emergency Stop while held (no latch; right_arm in chest modes, BOTH arms in 2-ARM)
#   - All motors (2 s): BLE disconnect / stale hang / fall alarm
#
# Pure Python (no hardware imports) so every mode, button choice, setup menu, and timer is unit-tested.

import math

import vibraforge

try:
    from time import ticks_add as _ticks_add, ticks_diff as _ticks_diff
except ImportError:
    def _ticks_add(a, b):
        return a + b

    def _ticks_diff(a, b):
        return a - b

NUM_SETUP_STEPS = 5
NUM_STEER_MODES = 5
NUM_STOP_BUTTONS = 2
NUM_BACK_ESTOP_MODES = 2
NUM_SPEED_MODES = 3
NUM_FALL_MODES = 6

STEER_LABELS = {
    1: "RABBIT",
    2: "SWIPE",
    3: "2-ARM",
    4: "PHANTOM",
    5: "DYN-PAN",
}

STOP_BTN_LABELS = {
    1: "STICK CLK",
    2: "FRONT M5",
}

STOP_BTN_SUMMARIES = {
    1: ("Stop: StickClk", "2xClk: Chk/Slp", "E-Stop: FrontM5", "Blue=Fst Red=Slw"),
    2: ("Stop: FrontM5", "2xM5: Chk/Slp", "E-Stop: StickClk", "Blue=Fst Red=Slw"),
}

BACK_ESTOP_LABELS = {
    1: "ON",
    2: "OFF",
}

SPEED_MODE_LABELS = {
    1: "1-MTR HI/LO",
    2: "2-MTR SWIPE",
    3: "1-MTR RAMP",
}

FALL_MODE_NAMES = {
    1: "off",
    2: "impact",
    3: "freefall_impact",
    4: "impact_then_still",
    5: "spin_impact",
    6: "vertical_drop",
}

FALL_LABELS = {
    1: "OFF",
    2: "IMPACT",
    3: "FREEFALL",
    4: "IMP+STILL",
    5: "SPIN+IMP",
    6: "VERT DROP",
}


def fall_mode_from_name(name):
    for idx, val in FALL_MODE_NAMES.items():
        if val == name:
            return idx
    return 1


_HALF_PI = math.pi * 0.5
_STEER_DEADZONE = 0.20
_SHARP_THRESHOLD = 0.65
_PAN_CUTOFF = 0.08

# HaptiX spatio-temporal illusion defaults (tuned for 50 Hz loop + LRA-X crispness)
_RABBIT_TAP_ON_MS = 40
_RABBIT_GAP_MS = 40         # 40 ms ON + 40 ms gap = 80 ms SOA
_RABBIT_PAUSE_MIN_MS = 100
_RABBIT_PAUSE_MAX_MS = 220
_SWIPE_LEAD_MS = 80         # first actuator burst duration (D)
_SWIPE_SOA_MS = 73          # Israr & Poupyrev optimal SOA = 0.32 * D + 47.3 ms
_SWIPE_LAND_MS = 90         # target actuator landing burst duration
_SWIPE_REST_MIN_MS = 90
_SWIPE_REST_MAX_MS = 220
_DYN_PAN_PERIOD_MS = 1000   # Eguchi et al. (2022) 1 Hz trapezoidal dynamic perturbation cycle
_DYN_PAN_RAMP_MS = 100      # 100 ms crossfade ramp between adjacent chest motors
_SPEED_RAMP_STEP_MS = 30    # ms per duty level (0..15) -> 480 ms fast ramp
_SPEED_RAMP_REST_MS = 120   # brief silent gap between repeated ramps (600 ms cycle)
_SPEED_HILO_HOLD_MS = 400   # min buzz on a quick tap in 1-MTR HI/LO mode
_LOW_BATT_STEP_MS = 180     # left_arm strong -> medium -> weak step duration (ms)
_LOW_BATT_GAP_MS = 160      # silent gap between the 3 low-battery repeats (ms)
_LOW_BATT_REPEATS = 3       # repeat strong -> medium -> weak 3 times over


def _pulse_on(elapsed_ms, on_ms, period_ms):
    if period_ms <= 0:
        return True
    return (elapsed_ms % period_ms) < on_ms


def _duty_to_strength(duty_val):
    """Round a floating duty [0..15] to its exact VibraForge amplitude %."""
    idx = int(round(duty_val))
    if idx <= 0:
        return 0
    if idx >= 15:
        return vibraforge.AMPLITUDE_PCT[15]
    return vibraforge.AMPLITUDE_PCT[idx]


def _pan_strength(w_dir, target_duty, cutoff=_PAN_CUTOFF):
    """Scale target_duty by directional weight w_dir [cutoff..1] down to 0 (OFF) on the opposite side."""
    if w_dir < cutoff:
        return 0
    dir_frac = min(1.0, (w_dir - cutoff) / (1.0 - cutoff))
    return _duty_to_strength(target_duty * dir_frac)


def _phantom_duty_strength(weight, duty_min, duty_max=15.0, cutoff=_PAN_CUTOFF):
    """Map a normalized power-law weight [cutoff..1] into the perceptible VibraForge duty band [duty_min..duty_max]."""
    if weight < cutoff:
        return 0
    frac = min(1.0, (weight - cutoff) / (1.0 - cutoff))
    return _duty_to_strength(duty_min + (duty_max - duty_min) * frac)


class PlanEngine:
    """
    Stateful controller logic with independent Steering Style (1..5) and Button Layout (1..2),
    plus a conflict-free 5-step Setup Mode, momentary E-Stop, debounced joystick fault,
    connection check sweep, and opt-in sleep.
    """

    def __init__(
        self,
        motor_names,
        strengths,
        steer_mode=1,
        stop_button=1,
        both_back_estop=1,
        speed_mode=1,
        fall_mode=1,
        idle_pulse_enabled=False,
        idle_pulse_strength="weak",
        idle_pulse_on_ms=250,
        idle_pulse_period_ms=1500,
        stop_pulse_on_ms=200,
        stop_pulse_period_ms=400,
        stop_hold_ms=1050,
        emergency_hold_ms=0,
        disconnect_buzz_ms=2000,
        joystick_fault_ms=300,
        double_tap_ms=600,
        sweep_step_ms=180,
        sleep_timeout_ms=180000,
        sleep_prompt_ms=10000,
        setup_timeout_ms=20000,
        steer_min_strength=27,
        rabbit_tap_on_ms=_RABBIT_TAP_ON_MS,
        rabbit_gap_ms=_RABBIT_GAP_MS,
        rabbit_pause_min_ms=_RABBIT_PAUSE_MIN_MS,
        rabbit_pause_max_ms=_RABBIT_PAUSE_MAX_MS,
        swipe_lead_ms=_SWIPE_LEAD_MS,
        swipe_soa_ms=_SWIPE_SOA_MS,
        swipe_land_ms=_SWIPE_LAND_MS,
        swipe_rest_min_ms=_SWIPE_REST_MIN_MS,
        swipe_rest_max_ms=_SWIPE_REST_MAX_MS,
        dyn_pan_period_ms=_DYN_PAN_PERIOD_MS,
        dyn_pan_ramp_ms=_DYN_PAN_RAMP_MS,
        speed_ramp_step_ms=_SPEED_RAMP_STEP_MS,
        speed_ramp_rest_ms=_SPEED_RAMP_REST_MS,
        speed_hilo_hold_ms=_SPEED_HILO_HOLD_MS,
    ):
        self.motor_names = list(motor_names)
        self.strengths = dict(strengths)
        self.steer_mode = steer_mode if 1 <= steer_mode <= NUM_STEER_MODES else 1
        self.stop_button = stop_button if 1 <= stop_button <= NUM_STOP_BUTTONS else 1
        self.both_back_estop = both_back_estop if 1 <= both_back_estop <= NUM_BACK_ESTOP_MODES else 1
        self.speed_mode = speed_mode if 1 <= speed_mode <= NUM_SPEED_MODES else 1
        self.fall_mode = fall_mode if 1 <= fall_mode <= NUM_FALL_MODES else 1

        self.idle_pulse_enabled = idle_pulse_enabled
        self.idle_pulse_strength = idle_pulse_strength
        self.idle_pulse_on_ms = idle_pulse_on_ms
        self.idle_pulse_period_ms = idle_pulse_period_ms

        self.stop_pulse_on_ms = stop_pulse_on_ms
        self.stop_pulse_period_ms = stop_pulse_period_ms
        self.stop_hold_ms = stop_hold_ms
        self.emergency_hold_ms = emergency_hold_ms
        self.disconnect_buzz_ms = disconnect_buzz_ms
        self.joystick_fault_ms = joystick_fault_ms
        self.double_tap_ms = double_tap_ms
        self.sweep_step_ms = sweep_step_ms
        self.sleep_timeout_ms = sleep_timeout_ms
        self.sleep_prompt_ms = sleep_prompt_ms
        self.setup_timeout_ms = setup_timeout_ms
        self.steer_min_strength = steer_min_strength
        self.rabbit_tap_on_ms = rabbit_tap_on_ms
        self.rabbit_gap_ms = rabbit_gap_ms
        self.rabbit_pause_min_ms = rabbit_pause_min_ms
        self.rabbit_pause_max_ms = rabbit_pause_max_ms
        self.swipe_lead_ms = swipe_lead_ms
        self.swipe_soa_ms = swipe_soa_ms
        self.swipe_land_ms = swipe_land_ms
        self.swipe_rest_min_ms = swipe_rest_min_ms
        self.swipe_rest_max_ms = swipe_rest_max_ms
        self.dyn_pan_period_ms = dyn_pan_period_ms
        self.dyn_pan_ramp_ms = dyn_pan_ramp_ms
        self.speed_ramp_step_ms = speed_ramp_step_ms
        self.speed_ramp_rest_ms = speed_ramp_rest_ms
        self.speed_hilo_hold_ms = speed_hilo_hold_ms

        self._emerg_until_ms = None
        self._emerg_motors = ()
        self._stop_start_ms = None
        self._stop_until_ms = None
        self._steer_pulse_start_ms = None
        self._pattern_start_ms = None
        self._pattern_dir = None
        self._arm_pattern_start_ms = None
        self._arm_pattern_dir = None
        self._speed_latch_dir = None
        self._speed_latch_until_ms = None
        self._speed_btn_prev = None
        self._joy_left_prev = False
        self._was_connected = False
        self._disc_until_ms = None
        self._disc_alert_until_ms = None
        self.disconnected_input_alert = False
        self._joy_bad_since_ms = None
        self.joystick_fault = False
        self.joystick_fault_just_started = False

        self._last_activity_ms = None
        self._sleep_prompt_until_ms = None
        self.sleep_prompt_just_started = False
        self._stop_btn_prev = False
        self._stop_btn_press_start_ms = None
        self._stop_btn_last_tap_ms = None
        self._stop_btn_suppress = False
        self._sweep_start_ms = None
        self._low_batt_start_ms = None
        self.last_check_result = None  # "ok", "no_link", or None on the current tick
        self.sleeping = False

        # 5-Step Setup Mode state (0=skiing, 1=Steer, 2=Stop Btn, 3=Back E-Stop, 4=Speed Cue, 5=Fall)
        self.setup_step = 0
        self.setup_steer_draft = self.steer_mode
        self.setup_stop_draft = self.stop_button
        self.setup_back_estop_draft = self.both_back_estop
        self.setup_speed_draft = self.speed_mode
        self.setup_fall_draft = self.fall_mode
        self._setup_until_ms = None
        self._setup_btn_a_prev = False
        self._setup_joy_prev = None

    def enter_setup(self, now_ms):
        """Enter 5-step Setup Mode (Step 1: Steering Style). All motors stop until exited."""
        self.setup_step = 1
        self.setup_steer_draft = self.steer_mode
        self.setup_stop_draft = self.stop_button
        self.setup_back_estop_draft = self.both_back_estop
        self.setup_speed_draft = self.speed_mode
        self.setup_fall_draft = self.fall_mode
        self._setup_until_ms = _ticks_add(now_ms, self.setup_timeout_ms)
        self._setup_btn_a_prev = True   # require fresh press after entering
        self._setup_joy_prev = None
        self._emerg_until_ms = None
        self._emerg_motors = ()
        self._stop_start_ms = None
        self._stop_until_ms = None
        self._sweep_start_ms = None
        self._low_batt_start_ms = None
        self._sleep_prompt_until_ms = None
        self._reset_pattern()
        self._reset_arm_pattern()
        self._clear_speed_latch()
        self._speed_btn_prev = None
        self._joy_left_prev = False
        self.sleeping = False
        self._last_activity_ms = now_ms

    def step_setup(self, now_ms, x, y, btn_a, btn_b_short):
        """
        Advance Setup Mode by one tick.
        - Joystick Up/Down (or Front M5 press): move through choices in the current step.
        - Joystick Left/Right: move back / forward across Steps 1..5 (wraps around).
        - Side button B short press: Save & Exit immediately from any step.
        - 20 s inactivity auto-exits safely without saving draft changes.
        Returns (action, draft_steer, draft_stop, draft_back_estop, draft_speed, draft_fall).
        """
        if self.setup_step == 0:
            return None, self.steer_mode, self.stop_button, self.both_back_estop, self.speed_mode, self.fall_mode

        a_edge = btn_a and not self._setup_btn_a_prev
        self._setup_btn_a_prev = btn_a
        if abs(y) >= abs(x):
            joy_cmd = ("item", 1) if y <= -0.55 else (("item", -1) if y >= 0.55 else None)
        else:
            joy_cmd = ("step", 1) if x >= 0.55 else (("step", -1) if x <= -0.55 else None)
        joy_edge = joy_cmd if (joy_cmd is not None and self._setup_joy_prev is None) else None
        self._setup_joy_prev = joy_cmd

        if btn_b_short:
            self.steer_mode = self.setup_steer_draft
            self.stop_button = self.setup_stop_draft
            self.both_back_estop = self.setup_back_estop_draft
            self.speed_mode = self.setup_speed_draft
            self.fall_mode = self.setup_fall_draft
            self.setup_step = 0
            self._setup_until_ms = None
            self._last_activity_ms = now_ms
            self._stop_btn_prev = False
            self._stop_btn_last_tap_ms = None
            self._stop_btn_suppress = False
            self._reset_pattern()
            self._reset_arm_pattern()
            self._clear_speed_latch()
            self._speed_btn_prev = None
            self._joy_left_prev = False
            return "saved", self.steer_mode, self.stop_button, self.both_back_estop, self.speed_mode, self.fall_mode

        if joy_edge is not None and joy_edge[0] == "step":
            self._setup_until_ms = _ticks_add(now_ms, self.setup_timeout_ms)
            self.setup_step = ((self.setup_step - 1 + joy_edge[1]) % NUM_SETUP_STEPS) + 1
            return "step", self.setup_steer_draft, self.setup_stop_draft, self.setup_back_estop_draft, self.setup_speed_draft, self.setup_fall_draft

        item_delta = 1 if a_edge else (joy_edge[1] if (joy_edge is not None and joy_edge[0] == "item") else 0)
        if item_delta != 0:
            self._setup_until_ms = _ticks_add(now_ms, self.setup_timeout_ms)
            if self.setup_step == 1:
                self.setup_steer_draft = ((self.setup_steer_draft - 1 + item_delta) % NUM_STEER_MODES) + 1
            elif self.setup_step == 2:
                self.setup_stop_draft = ((self.setup_stop_draft - 1 + item_delta) % NUM_STOP_BUTTONS) + 1
            elif self.setup_step == 3:
                self.setup_back_estop_draft = ((self.setup_back_estop_draft - 1 + item_delta) % NUM_BACK_ESTOP_MODES) + 1
            elif self.setup_step == 4:
                self.setup_speed_draft = ((self.setup_speed_draft - 1 + item_delta) % NUM_SPEED_MODES) + 1
            else:
                self.setup_fall_draft = ((self.setup_fall_draft - 1 + item_delta) % NUM_FALL_MODES) + 1
            return "changed", self.setup_steer_draft, self.setup_stop_draft, self.setup_back_estop_draft, self.setup_speed_draft, self.setup_fall_draft

        if self._setup_until_ms is not None and _ticks_diff(now_ms, self._setup_until_ms) >= 0:
            self.setup_step = 0
            self._setup_until_ms = None
            self._last_activity_ms = now_ms
            return "timeout", self.steer_mode, self.stop_button, self.both_back_estop, self.speed_mode, self.fall_mode

        return None, self.setup_steer_draft, self.setup_stop_draft, self.setup_back_estop_draft, self.setup_speed_draft, self.setup_fall_draft

    def _set_if_present(self, out, name, value):
        """Set `name` and any numbered companion motors (e.g. right_arm + right_arm_2)."""
        prefix = name + "_"
        for key in out:
            if key == name or key.startswith(prefix):
                out[key] = value

    def _apply_pan_weights(self, out, u, target_duty, left_motor, right_motor, middle_motor=None):
        """
        Distribute pan position u in [0..1] (0=left, 0.5=center, 1=right) across 2 or 3 motors.
        Dominant side gets `target_duty` (both sides dead-center); the opposite side fades
        smoothly from `target_duty` all the way down to 0 (OFF) toward pure L/R.
        """
        if middle_motor and middle_motor in out:
            if u <= 0.5:
                t = u * 2.0
                w_l = min(1.0, 2.0 * (1.0 - t))
                w_m = min(1.0, 2.0 * t)
                self._set_if_present(out, left_motor, _pan_strength(w_l, target_duty))
                self._set_if_present(out, middle_motor, _pan_strength(w_m, target_duty))
            else:
                t = (u - 0.5) * 2.0
                w_m = min(1.0, 2.0 * (1.0 - t))
                w_r = min(1.0, 2.0 * t)
                self._set_if_present(out, middle_motor, _pan_strength(w_m, target_duty))
                self._set_if_present(out, right_motor, _pan_strength(w_r, target_duty))
        else:
            w_l = min(1.0, 2.0 * (1.0 - u))
            w_r = min(1.0, 2.0 * u)
            self._set_if_present(out, left_motor, _pan_strength(w_l, target_duty))
            self._set_if_present(out, right_motor, _pan_strength(w_r, target_duty))

    def _apply_2d_pan(self, out, x, y, left_motor="chest_left", right_motor="chest_right", middle_motor="chest_middle"):
        """
        2D top-arc pan (Left <-> Straight Up <-> Right, Down ignored):
        solid d10 (near center) -> d15 (outer edge), interpolated by outer-edge distance & direction.
        """
        self._steer_pulse_start_ms = None
        y_fwd = max(0.0, y)
        mag = min(1.0, math.sqrt(x * x + y_fwd * y_fwd))
        if mag < _STEER_DEADZONE:
            return None

        r_norm = min(1.0, (mag - _STEER_DEADZONE) / (1.0 - _STEER_DEADZONE))
        theta = math.atan2(x, y_fwd)  # [-pi/2 .. +pi/2]
        u = (theta + _HALF_PI) / math.pi  # 0=left, 0.5=straight, 1=right
        duty_min = float(vibraforge.strength_to_duty(self.steer_min_strength))
        duty_max = float(vibraforge.strength_to_duty(self.strengths["strong"]))
        target_duty = duty_min + (duty_max - duty_min) * r_norm
        self._apply_pan_weights(out, u, target_duty, left_motor, right_motor, middle_motor)

        if abs(x) < _STEER_DEADZONE and y_fwd >= _STEER_DEADZONE:
            return "STRAIGHT"
        if x < 0:
            return "SHARP L" if mag >= _SHARP_THRESHOLD else "LEFT"
        return "SHARP R" if mag >= _SHARP_THRESHOLD else "RIGHT"

    def _reset_pattern(self):
        self._pattern_start_ms = None
        self._pattern_dir = None

    def _reset_arm_pattern(self):
        self._arm_pattern_start_ms = None
        self._arm_pattern_dir = None

    def _clear_speed_latch(self):
        self._speed_latch_dir = None
        self._speed_latch_until_ms = None

    def trigger_low_battery_haptic(self, now_ms):
        """Start the skier low-battery cue on left_arm: strong -> medium -> weak, 3x over."""
        self._low_batt_start_ms = now_ms

    def set_remote_sleep(self, sleeping, now_ms):
        """
        Sync sleep state when the SKIER toggles Sleep/Wake from the VibraForge button.
        Returns True if the sleep state actually changed.
        """
        sleeping = bool(sleeping)
        if sleeping == self.sleeping:
            return False
        self.sleeping = sleeping
        self._last_activity_ms = now_ms
        self._sleep_prompt_until_ms = None
        if sleeping:
            self._emerg_until_ms = None
            self._emerg_motors = ()
            self._stop_start_ms = None
            self._stop_until_ms = None
            self._sweep_start_ms = None
            self._low_batt_start_ms = None
            self._steer_pulse_start_ms = None
            self._reset_pattern()
            self._reset_arm_pattern()
            self._clear_speed_latch()
        return True

    def _apply_arm_speed_ramp(self, out, faster, now_ms):
        """
        1-motor left-arm fast intensity ramp (independent timer so steering works simultaneously):
          - Faster (Blue / Back Top): d0 -> d15 rapid crescendo on left_arm (left_arm_2 = 0)
          - Slower (Red  / Back Bot): d15 -> d0 rapid decrescendo on left_arm (left_arm_2 = 0)
        Followed by a short silent gap so repeated sweeps keep an unmistakable direction.
        Returns the end timestamp of the active ramp (or None if currently in the rest gap).
        """
        dir_key = "RF" if faster else "RS"
        step_ms = max(1, self.speed_ramp_step_ms)
        ramp_ms = 16 * step_ms
        cycle_ms = ramp_ms + max(0, self.speed_ramp_rest_ms)
        if self._arm_pattern_start_ms is None or self._arm_pattern_dir != dir_key:
            self._arm_pattern_start_ms = now_ms
            self._arm_pattern_dir = dir_key
            elapsed = 0
        else:
            elapsed = _ticks_diff(now_ms, self._arm_pattern_start_ms)
            if elapsed < 0 or elapsed >= cycle_ms:
                self._arm_pattern_start_ms = now_ms
                elapsed = 0
        if "left_arm_2" in out:
            out["left_arm_2"] = 0
        if "left_arm" in out:
            if elapsed < ramp_ms:
                idx = elapsed // step_ms
                duty = idx if faster else (15 - idx)
                out["left_arm"] = _duty_to_strength(duty)
            else:
                out["left_arm"] = 0
        seq_end = _ticks_add(self._arm_pattern_start_ms, ramp_ms) if elapsed < ramp_ms else None
        return seq_end, ramp_ms, cycle_ms

    def _apply_arm_speed_swipe(self, out, faster, now_ms):
        """
        2-motor left-arm directional speed cue (independent timer so steering works simultaneously):
          - Faster (Blue / Back Top):  elbow (left_arm, addr 0) -> wrist (left_arm_2, addr 1),
                                       crescendo d11 (35%) -> d15 (100%)
          - Slower (Red  / Back Bot):  wrist (left_arm_2, addr 1) -> elbow (left_arm, addr 0),
                                       decrescendo d15 (100%) -> d11 (35%)
        Uses Israr & Poupyrev optimal overlapping swipe timing.
        Falls back cleanly to 1-motor ramp if left_arm_2 is not in `out`.
        Returns the end timestamp of the active swipe (or None if currently in the rest gap).
        """
        if "left_arm_2" not in out:
            return self._apply_arm_speed_ramp(out, faster=faster, now_ms=now_ms)
        dir_key = "F" if faster else "S"
        lead_ms = self.swipe_lead_ms
        soa_ms = self.swipe_soa_ms
        land_ms = self.swipe_land_ms
        t2_end = soa_ms + land_ms
        cycle_ms = t2_end + 140
        if self._arm_pattern_start_ms is None or self._arm_pattern_dir != dir_key:
            self._arm_pattern_start_ms = now_ms
            self._arm_pattern_dir = dir_key
            elapsed = 0
        else:
            elapsed = _ticks_diff(now_ms, self._arm_pattern_start_ms)
            if elapsed < 0 or elapsed >= cycle_ms:
                self._arm_pattern_start_ms = now_ms
                elapsed = 0
        first_m = "left_arm" if faster else "left_arm_2"
        last_m = "left_arm_2" if faster else "left_arm"
        s_soft = _duty_to_strength(11)   # 35% (clearly felt, ~3x softer than d15)
        s_strong = _duty_to_strength(15) # 100%
        first_s = s_soft if faster else s_strong
        last_s = s_strong if faster else s_soft
        if elapsed < lead_ms:
            out[first_m] = first_s
        if soa_ms <= elapsed < t2_end:
            out[last_m] = last_s
        seq_end = _ticks_add(self._arm_pattern_start_ms, t2_end) if elapsed < t2_end else None
        return seq_end, t2_end, cycle_ms

    def _advance_pattern(self, now_ms, direction_key, cycle_ms):
        """Advance a non-jumping phrase timer; resets immediately on direction change."""
        if self._pattern_start_ms is None or self._pattern_dir != direction_key:
            self._pattern_start_ms = now_ms
            self._pattern_dir = direction_key
            return 0
        elapsed = _ticks_diff(now_ms, self._pattern_start_ms)
        if elapsed < 0 or elapsed >= cycle_ms:
            self._pattern_start_ms = now_ms
            return 0
        return elapsed

    def _apply_rabbit_hop(self, out, x, y, now_ms):
        """
        HaptiX Cutaneous Rabbit (sensory saltation) directional steering:
          - 3 crisp 70 ms taps (135 ms SOA) at strong d14-d15 hop across chest motors.
          - Direction angle shifts the tap ratio across L/R (e.g. L-L-R -> L-R-R -> R-R-R)
            so the perceived hop location moves across the chest without faint amplitudes.
          - Forward/outer-edge urgency sets inter-burst pause (fast urgent vs calm slow cadence).
        """
        self._steer_pulse_start_ms = None
        mag = min(1.0, math.sqrt(x * x + y * y))
        if mag < _STEER_DEADZONE:
            self._reset_pattern()
            return None

        r_norm = min(1.0, (mag - _STEER_DEADZONE) / (1.0 - _STEER_DEADZONE))
        # Urgency in [0..1]: pulling back = calm slow cadence; pushing forward/out = brisk cadence
        if y < 0.0:
            urgency = 0.35 * (1.0 - r_norm)
        else:
            urgency = 0.35 + 0.65 * r_norm

        tap_duty = 15 if urgency >= 0.50 else 14
        tap_strength = _duty_to_strength(tap_duty)
        step_ms = self.rabbit_tap_on_ms + self.rabbit_gap_ms
        pause_ms = int(round(self.rabbit_pause_max_ms - (self.rabbit_pause_max_ms - self.rabbit_pause_min_ms) * urgency))
        burst_ms = 3 * step_ms
        cycle_ms = burst_ms + pause_ms

        theta = math.atan2(x, abs(y))
        u = (theta + _HALF_PI) / math.pi  # 0=left, 0.5=center, 1=right
        has_mid = "chest_middle" in out

        if abs(x) < _STEER_DEADZONE:
            dir_key = "C"
            seq = ("chest_middle", "chest_middle", "chest_middle") if has_mid else ("both", "both")
            label = "BACK" if y < 0.0 else "STRAIGHT"
            cycle_ms = len(seq) * step_ms + pause_ms
        elif x < 0.0:
            dir_key = "L"
            if has_mid:
                if u < 0.17:
                    seq, label = ("chest_left", "chest_left", "chest_left"), "SHARP L"
                elif u < 0.34:
                    seq, label = ("chest_middle", "chest_left", "chest_left"), "LEFT"
                else:
                    seq, label = ("chest_right", "chest_middle", "chest_left"), "GENTLE L"
            else:
                if u < 0.17:
                    seq, label = ("chest_left", "chest_left", "chest_left"), "SHARP L"
                elif u < 0.34:
                    seq, label = ("chest_right", "chest_left", "chest_left"), "LEFT"
                else:
                    seq, label = ("chest_right", "chest_right", "chest_left"), "GENTLE L"
        else:
            dir_key = "R"
            if has_mid:
                if u > 0.83:
                    seq, label = ("chest_right", "chest_right", "chest_right"), "SHARP R"
                elif u > 0.66:
                    seq, label = ("chest_middle", "chest_right", "chest_right"), "RIGHT"
                else:
                    seq, label = ("chest_left", "chest_middle", "chest_right"), "GENTLE R"
            else:
                if u > 0.83:
                    seq, label = ("chest_right", "chest_right", "chest_right"), "SHARP R"
                elif u > 0.66:
                    seq, label = ("chest_left", "chest_right", "chest_right"), "RIGHT"
                else:
                    seq, label = ("chest_left", "chest_left", "chest_right"), "GENTLE R"

        elapsed = self._advance_pattern(now_ms, dir_key, cycle_ms)
        step_idx = elapsed // step_ms
        step_offset = elapsed % step_ms
        if step_idx < len(seq) and step_offset < self.rabbit_tap_on_ms:
            target = seq[step_idx]
            if target == "both":
                self._set_if_present(out, "chest_left", tap_strength)
                self._set_if_present(out, "chest_right", tap_strength)
            else:
                self._set_if_present(out, target, tap_strength)
        return label

    def _apply_motion_swipe(self, out, x, y, now_ms):
        """
        HaptiX Apparent Vibrotactile Motion swipe (Israr & Poupyrev optimal SOA):
          - Turn Right: chest_left (0..80 ms, d14) -> overlapping chest_right (73..163 ms, d15)
            creates a crisp sweeping motion across the chest toward the turn direction.
          - Turn Left: exact mirror (chest_right -> chest_left).
          - Outer-edge / forward urgency controls swipe repeat tempo (calm -> rapid).
        """
        self._steer_pulse_start_ms = None
        mag = min(1.0, math.sqrt(x * x + y * y))
        if mag < _STEER_DEADZONE:
            self._reset_pattern()
            return None

        r_norm = min(1.0, (mag - _STEER_DEADZONE) / (1.0 - _STEER_DEADZONE))
        if y < 0.0:
            urgency = 0.35 * (1.0 - r_norm)
        else:
            urgency = 0.35 + 0.65 * r_norm

        rest_ms = int(round(self.swipe_rest_max_ms - (self.swipe_rest_max_ms - self.swipe_rest_min_ms) * urgency))
        s_lead = _duty_to_strength(14)
        s_land = _duty_to_strength(15)
        has_mid = "chest_middle" in out
        lead_ms = self.swipe_lead_ms
        soa_ms = self.swipe_soa_ms
        land_ms = self.swipe_land_ms

        if abs(x) < _STEER_DEADZONE:
            cycle_ms = land_ms + rest_ms
            elapsed = self._advance_pattern(now_ms, "C", cycle_ms)
            if elapsed < land_ms:
                if has_mid:
                    self._set_if_present(out, "chest_middle", s_lead)
                else:
                    self._set_if_present(out, "chest_left", s_lead)
                    self._set_if_present(out, "chest_right", s_lead)
            return "BACK" if y < 0.0 else "STRAIGHT"

        going_right = x > 0.0
        dir_key = "R" if going_right else "L"
        first_m = "chest_left" if going_right else "chest_right"
        last_m = "chest_right" if going_right else "chest_left"

        if has_mid:
            t3_end = 2 * soa_ms + land_ms
            cycle_ms = t3_end + rest_ms
            elapsed = self._advance_pattern(now_ms, dir_key, cycle_ms)
            if elapsed < lead_ms:
                self._set_if_present(out, first_m, _duty_to_strength(13))
            if soa_ms <= elapsed < soa_ms + lead_ms:
                self._set_if_present(out, "chest_middle", s_lead)
            if 2 * soa_ms <= elapsed < t3_end:
                self._set_if_present(out, last_m, s_land)
        else:
            t2_end = soa_ms + land_ms
            cycle_ms = t2_end + rest_ms
            elapsed = self._advance_pattern(now_ms, dir_key, cycle_ms)
            if elapsed < lead_ms:
                self._set_if_present(out, first_m, s_lead)
            if soa_ms <= elapsed < t2_end:
                self._set_if_present(out, last_m, s_land)

        if going_right:
            return "SHARP R" if mag >= _SHARP_THRESHOLD else "SWIPE R"
        return "SHARP L" if mag >= _SHARP_THRESHOLD else "SWIPE L"

    def _apply_phantom_pan(self, out, x, y):
        """
        Static Phantom Tactile Sensation / Funneling (Seiler et al., EuroHaptics 2020):
          - Simultaneous chest_left + chest_right vibration using constant-energy power-law
            weights (sqrt(1-u), sqrt(u)) mapped into the perceptible duty band [d10..d15]
            so perceived strength stays uniform across center without falling into dead d1-d8.
        """
        self._steer_pulse_start_ms = None
        self._reset_pattern()
        mag = min(1.0, math.sqrt(x * x + y * y))
        if mag < _STEER_DEADZONE:
            return None

        theta = math.atan2(x, abs(y))
        u = (theta + _HALF_PI) / math.pi  # 0=hard left, 0.5=center, 1=hard right
        duty_min = float(vibraforge.strength_to_duty(self.steer_min_strength))

        if "chest_middle" in out:
            if u <= 0.5:
                local_u = u * 2.0
                m_a, m_b = "chest_left", "chest_middle"
            else:
                local_u = (u - 0.5) * 2.0
                m_a, m_b = "chest_middle", "chest_right"
        else:
            local_u = u
            m_a, m_b = "chest_left", "chest_right"

        w_a = math.sqrt(max(0.0, 1.0 - local_u))
        w_b = math.sqrt(max(0.0, local_u))
        self._set_if_present(out, m_a, _phantom_duty_strength(w_a, duty_min))
        self._set_if_present(out, m_b, _phantom_duty_strength(w_b, duty_min))

        if abs(x) < _STEER_DEADZONE:
            return "BACK" if y < 0.0 else "STRAIGHT"
        if x < 0.0:
            return "SHARP L" if mag >= _SHARP_THRESHOLD else "PAN L"
        return "SHARP R" if mag >= _SHARP_THRESHOLD else "PAN R"

    def _apply_dynamic_pan(self, out, x, y, now_ms):
        """
        Dynamic Between-Tactor Display (Eguchi et al., EuroHaptics 2022):
          - On-tactor extremes (hard L / hard R): single chest motor solid at d15.
          - Between-tactor angles: 1 Hz trapezoidal perturbation with 100 ms power-law
            crossfade ramps between adjacent chest motors, dwelling longer on the target side
            proportional to inverse distance so localization stays clear in vibrating environments.
        """
        self._steer_pulse_start_ms = None
        mag = min(1.0, math.sqrt(x * x + y * y))
        if mag < _STEER_DEADZONE:
            self._reset_pattern()
            return None

        theta = math.atan2(x, abs(y))
        u = (theta + _HALF_PI) / math.pi  # 0=hard left, 0.5=center, 1=hard right
        duty_min = float(vibraforge.strength_to_duty(self.steer_min_strength))

        if "chest_middle" in out:
            if u <= 0.5:
                local_u = u * 2.0
                m_a, m_b = "chest_left", "chest_middle"
            else:
                local_u = (u - 0.5) * 2.0
                m_a, m_b = "chest_middle", "chest_right"
        else:
            local_u = u
            m_a, m_b = "chest_left", "chest_right"

        if local_u <= _PAN_CUTOFF:
            self._reset_pattern()
            self._set_if_present(out, m_a, _duty_to_strength(15))
        elif local_u >= 1.0 - _PAN_CUTOFF:
            self._reset_pattern()
            self._set_if_present(out, m_b, _duty_to_strength(15))
        else:
            period_ms = max(200, int(self.dyn_pan_period_ms))
            ramp_ms = max(20, min(int(self.dyn_pan_ramp_ms), period_ms // 4))
            dwell_total = period_ms - 2 * ramp_ms
            dwell_a = int(round((1.0 - local_u) * dwell_total))
            dwell_b = dwell_total - dwell_a

            elapsed = self._advance_pattern(now_ms, "DP_" + m_a, period_ms)
            if elapsed < dwell_a:
                s_a, s_b = _duty_to_strength(15), 0
            elif elapsed < dwell_a + ramp_ms:
                frac = float(elapsed - dwell_a) / float(ramp_ms)
                s_a = _phantom_duty_strength(math.sqrt(max(0.0, 1.0 - frac)), duty_min)
                s_b = _phantom_duty_strength(math.sqrt(max(0.0, frac)), duty_min)
            elif elapsed < dwell_a + ramp_ms + dwell_b:
                s_a, s_b = 0, _duty_to_strength(15)
            else:
                frac = float(elapsed - (dwell_a + ramp_ms + dwell_b)) / float(ramp_ms)
                s_a = _phantom_duty_strength(math.sqrt(max(0.0, frac)), duty_min)
                s_b = _phantom_duty_strength(math.sqrt(max(0.0, 1.0 - frac)), duty_min)

            self._set_if_present(out, m_a, s_a)
            self._set_if_present(out, m_b, s_b)

        if abs(x) < _STEER_DEADZONE:
            return "BACK" if y < 0.0 else "STRAIGHT"
        if x < 0.0:
            return "SHARP L" if mag >= _SHARP_THRESHOLD else "DYN L"
        return "SHARP R" if mag >= _SHARP_THRESHOLD else "DYN R"

    def _has_activity(self, x, y, click, btn_top, btn_bottom, btn_a):
        return (
            abs(x) >= _STEER_DEADZONE
            or abs(y) >= _STEER_DEADZONE
            or click
            or btn_top
            or btn_bottom
            or btn_a
        )

    def step(self, now_ms, x, y, click, btn_top, btn_bottom, connected, btn_a=False, joystick_ok=True):
        """
        Evaluate the active plan at timestamp `now_ms`.
        `connected` is the wireless BLE link state ONLY; `joystick_ok` is debounced separately.
        Returns (motor_strengths, active_names, just_slept, just_woke).
        """
        out = {name: 0 for name in self.motor_names}
        active_names = []
        just_slept = False
        just_woke = False
        self.last_check_result = None
        self.joystick_fault_just_started = False
        self.sleep_prompt_just_started = False
        self.disconnected_input_alert = False

        if self._last_activity_ms is None:
            self._last_activity_ms = now_ms

        # Debounce transient I2C joystick glitches separately from BLE link status
        if joystick_ok:
            self._joy_bad_since_ms = None
            self.joystick_fault = False
        else:
            x, y, click = 0.0, 0.0, False
            if self._joy_bad_since_ms is None:
                self._joy_bad_since_ms = now_ms
            if _ticks_diff(now_ms, self._joy_bad_since_ms) >= self.joystick_fault_ms:
                if not self.joystick_fault:
                    self.joystick_fault_just_started = True
                self.joystick_fault = True

        # Active Stop / Double-Click Check-Sleep button vs dedicated instant E-Stop button:
        #   - stop_button == 1 (STICK CLICK): Stick Click = Stop (2x = Check/Sleep), Front M5 = E-Stop
        #   - stop_button == 2 (FRONT M5):    Front M5    = Stop (2x = Check/Sleep), Stick Click = E-Stop
        stick_is_stop = (self.stop_button == 1)
        stop_btn_raw = click if stick_is_stop else btn_a
        dedicated_estop_btn = btn_a if stick_is_stop else click
        both_back_now = btn_top and btn_bottom

        stop_rising = stop_btn_raw and not self._stop_btn_prev
        stop_falling = (not stop_btn_raw) and self._stop_btn_prev
        self._stop_btn_prev = stop_btn_raw
        check_sleep_trigger = False

        if stop_rising:
            self._stop_btn_press_start_ms = now_ms
            if (
                self._stop_btn_last_tap_ms is not None
                and _ticks_diff(now_ms, self._stop_btn_last_tap_ms) <= self.double_tap_ms
            ):
                check_sleep_trigger = True
                self._stop_btn_last_tap_ms = None
                self._stop_btn_suppress = True
            else:
                self._stop_btn_suppress = False
        elif stop_falling:
            if not self._stop_btn_suppress and self._stop_btn_press_start_ms is not None:
                held_ms = _ticks_diff(now_ms, self._stop_btn_press_start_ms)
                if held_ms < 300:
                    self._stop_btn_last_tap_ms = now_ms
                else:
                    self._stop_btn_last_tap_ms = None
            self._stop_btn_press_start_ms = None
            self._stop_btn_suppress = False

        # Exclude the active double-click button from cancelling the 10 s sleep prompt on Tap #1
        if stick_is_stop:
            cancel_prompt_activity = self._has_activity(x, y, False, btn_top, btn_bottom, btn_a)
        else:
            cancel_prompt_activity = self._has_activity(x, y, click, btn_top, btn_bottom, False)
        activity = self._has_activity(x, y, click, btn_top, btn_bottom, btn_a)
        if activity:
            self._last_activity_ms = now_ms
            if self.sleeping:
                self.sleeping = False
                just_woke = True
        if cancel_prompt_activity:
            self._sleep_prompt_until_ms = None

        # Track BLE connection drops (only fire 2 s disconnect alert when awake)
        if connected:
            self._was_connected = True
            self._disc_until_ms = None
            self._disc_alert_until_ms = None
        else:
            if self._was_connected and not self.sleeping:
                self._disc_until_ms = _ticks_add(now_ms, self.disconnect_buzz_ms)
                self._disc_alert_until_ms = self._disc_until_ms
            self._was_connected = False
            self._sweep_start_ms = None
            self._low_batt_start_ms = None
            self._sleep_prompt_until_ms = None

        # Opt-in sleep prompt window: expires cleanly if ignored (never auto-sleeps mid-run!)
        if self._sleep_prompt_until_ms is not None and _ticks_diff(now_ms, self._sleep_prompt_until_ms) >= 0:
            self._sleep_prompt_until_ms = None
            self._last_activity_ms = now_ms

        prompt_active = self._sleep_prompt_until_ms is not None and _ticks_diff(now_ms, self._sleep_prompt_until_ms) < 0

        # Double-click on the chosen Stop button:
        #   - Inside 10 s sleep-prompt window -> confirm opt-in sleep for both sides
        #   - Otherwise -> connection check + 5-motor sweep
        if check_sleep_trigger:
            self._stop_until_ms = None
            self._stop_start_ms = None
            self._clear_speed_latch()
            self._reset_arm_pattern()
            if prompt_active:
                self._sleep_prompt_until_ms = None
                self._steer_pulse_start_ms = None
                self._sweep_start_ms = None
                self._low_batt_start_ms = None
                self._reset_pattern()
                self.sleeping = True
                just_slept = True
                return out, ["SLEEP"], just_slept, just_woke
            elif connected:
                self.last_check_result = "ok"
                self._sweep_start_ms = now_ms
            else:
                self.last_check_result = "no_link"
                self._sweep_start_ms = None

        # Suggest opt-in sleep after sleep_timeout_ms idle (never auto-sleeps!)
        emerg_running = self._emerg_until_ms is not None and _ticks_diff(now_ms, self._emerg_until_ms) < 0
        disc_running = self._disc_until_ms is not None and _ticks_diff(now_ms, self._disc_until_ms) < 0
        sweep_running = (
            self._sweep_start_ms is not None
            and self.sweep_step_ms > 0
            and _ticks_diff(now_ms, self._sweep_start_ms) < len(self.motor_names) * self.sweep_step_ms
        )
        if not sweep_running:
            self._sweep_start_ms = None
        if (
            not self.sleeping
            and self._sleep_prompt_until_ms is None
            and self.sleep_timeout_ms > 0
            and self.sleep_prompt_ms > 0
            and not emerg_running
            and not disc_running
            and not sweep_running
            and _ticks_diff(now_ms, self._last_activity_ms) >= self.sleep_timeout_ms
        ):
            self._sleep_prompt_until_ms = _ticks_add(now_ms, self.sleep_prompt_ms)
            self.sleep_prompt_just_started = True

        if self.sleeping:
            return out, ["SLEEP"], just_slept, just_woke

        # 1. Highest priority: BLE connection lost (all buzzers strong for 2 seconds)
        if disc_running:
            for m in self.motor_names:
                out[m] = self.strengths["strong"]
            return out, ["LINK LOST!"], just_slept, just_woke
        if not connected:
            if (
                activity
                and self.last_check_result != "no_link"
                and (
                    self._disc_alert_until_ms is None
                    or _ticks_diff(now_ms, self._disc_alert_until_ms) >= 0
                )
            ):
                self.disconnected_input_alert = True
                self._disc_alert_until_ms = _ticks_add(now_ms, self.disconnect_buzz_ms)
            return out, ["NO LINK"], just_slept, just_woke

        # 2. Emergency Stop triggers (dedicated button + optional Both Back triggers together; momentary by default)
        back_estop_enabled = (self.both_back_estop == 1)
        if self.steer_mode == 3:
            emerg_trigger = dedicated_estop_btn or (back_estop_enabled and both_back_now)
            emerg_targets = ("left_arm", "right_arm")
        else:
            emerg_trigger = dedicated_estop_btn or (back_estop_enabled and both_back_now)
            emerg_targets = ("right_arm",)

        if (emerg_trigger or self.joystick_fault_just_started) and self.emergency_hold_ms > 0:
            self._emerg_until_ms = _ticks_add(now_ms, self.emergency_hold_ms)
            self._emerg_motors = emerg_targets

        emerg_latched = self._emerg_until_ms is not None and _ticks_diff(now_ms, self._emerg_until_ms) < 0
        if not emerg_latched:
            self._emerg_until_ms = None

        if emerg_trigger or self.joystick_fault or emerg_latched:
            self._sweep_start_ms = None
            self._low_batt_start_ms = None
            self._stop_until_ms = None
            self._stop_start_ms = None
            self._reset_pattern()
            self._reset_arm_pattern()
            self._clear_speed_latch()
            active_emerg_motors = emerg_targets if (emerg_trigger or self.joystick_fault) else self._emerg_motors
            for m in active_emerg_motors:
                self._set_if_present(out, m, self.strengths["strong"])
            lbl = ["STICK FAULT", "E-STOP"] if self.joystick_fault else ["E-STOP"]
            return out, lbl, just_slept, just_woke

        # 3. Normal controls (Joystick = Steering ONLY; Back Top=Faster, Back Bot=Slower ALWAYS)
        s_weak = self.strengths["weak"]      # solid d10 (27%) -> Faster (1-MTR HI/LO)
        s_strong = self.strengths["strong"]  # solid d15 (100%) -> Slower (1-MTR HI/LO) / 2-ARM L/R / Stop pulse
        non_emerg_stop = False
        left_arm_claimed = False
        stop_btn_hold = stop_btn_raw and not self._stop_btn_suppress
        joy_left_now = (x <= -_STEER_DEADZONE)
        joy_left_rising = joy_left_now and not self._joy_left_prev
        self._joy_left_prev = joy_left_now

        # 3a. Steering Style (1=RABBIT, 2=SWIPE, 3=2-ARM, 4=PHANTOM, 5=DYN-PAN)
        if self.steer_mode == 3:
            # 2-ARM mode: Joystick Left/Right ONLY (Up/Down ignored so Up never mimics E-Stop).
            #   Left  -> solid d15 on left wrist (left_arm_2 when 2-MTR SWIPE, else left_arm)
            #   Right -> solid d15 on right_arm
            self._reset_pattern()
            if joy_left_now:
                left_target = "left_arm_2" if (self.speed_mode == 2 and "left_arm_2" in out) else "left_arm"
                if left_target in out:
                    out[left_target] = s_strong
                left_arm_claimed = True
                active_names.append("LEFT")
                # A fresh Turn Left flick interrupts any released Faster/Slower latch sharing the left arm
                if joy_left_rising and not (btn_top or btn_bottom):
                    self._clear_speed_latch()
                    self._reset_arm_pattern()
            elif x >= _STEER_DEADZONE:
                self._set_if_present(out, "right_arm", s_strong)
                active_names.append("RIGHT")
        elif self.steer_mode == 1:
            lbl = self._apply_rabbit_hop(out, x, y, now_ms)
            if lbl:
                active_names.append(lbl)
        elif self.steer_mode == 2:
            lbl = self._apply_motion_swipe(out, x, y, now_ms)
            if lbl:
                active_names.append(lbl)
        elif self.steer_mode == 4:
            lbl = self._apply_phantom_pan(out, x, y)
            if lbl:
                active_names.append(lbl)
        else:
            lbl = self._apply_dynamic_pan(out, x, y, now_ms)
            if lbl:
                active_names.append(lbl)

        # 3b. Fixed Back speed triggers + chosen Stop button (UNIFIED across all steering modes, including 2-ARM):
        #   - Chosen Stop button tap/hold -> 3 pulses on tap (stop_hold_ms=1050 ms), continuous while held,
        #     on left_arm ONLY (Faster, E-Stop, or double-click cancels it)
        #   - Back Bottom (Red) / Back Top (Blue) -> tap completes one full speed sequence cleanly without
        #     holding the button (holding repeats continuously; interrupted immediately by opposite speed,
        #     Stop, E-Stop, double-click, or a fresh Turn Left flick in 2-ARM).
        if stop_rising and not self._stop_btn_suppress and self.stop_hold_ms > 0:
            self._stop_until_ms = _ticks_add(now_ms, self.stop_hold_ms)
        if btn_top:
            self._stop_until_ms = None

        stop_latched = (
            self._stop_until_ms is not None
            and _ticks_diff(now_ms, self._stop_until_ms) < 0
        )
        if not stop_latched:
            self._stop_until_ms = None

        speed_latched = (
            self._speed_latch_until_ms is not None
            and self._speed_latch_dir is not None
            and _ticks_diff(now_ms, self._speed_latch_until_ms) < 0
        )
        if not speed_latched:
            self._clear_speed_latch()

        held_speed_dir = ("S" if btn_bottom else "F") if (btn_bottom or btn_top) else None
        speed_btn_rising = (held_speed_dir is not None and held_speed_dir != self._speed_btn_prev)
        self._speed_btn_prev = held_speed_dir

        if stop_btn_hold or stop_latched:
            self._reset_arm_pattern()
            self._clear_speed_latch()
            non_emerg_stop = True
        elif held_speed_dir is not None or speed_latched:
            held_speed = (held_speed_dir is not None)
            dir_tag = held_speed_dir if held_speed else self._speed_latch_dir
            faster = (dir_tag == "F")
            if speed_btn_rising:
                self._reset_arm_pattern()
            # Clear any 2-ARM Turn Left on left arm so speed cue plays cleanly (right_arm Turn Right stays active!)
            if "left_arm" in out:
                out["left_arm"] = 0
            if "left_arm_2" in out:
                out["left_arm_2"] = 0
            if self.speed_mode == 2 or self.speed_mode == 3:
                if self.speed_mode == 2:
                    seq_end, seq_len, cycle_ms = self._apply_arm_speed_swipe(out, faster=faster, now_ms=now_ms)
                else:
                    seq_end, seq_len, cycle_ms = self._apply_arm_speed_ramp(out, faster=faster, now_ms=now_ms)
                if speed_btn_rising:
                    # Faster plays 2 complete sequences on tap; Slower plays 1 complete sequence on tap
                    self._speed_latch_dir = dir_tag
                    self._speed_latch_until_ms = _ticks_add(
                        self._arm_pattern_start_ms, (cycle_ms + seq_len) if faster else seq_len
                    )
                elif held_speed and not speed_latched:
                    # Still holding past the initial tap latch: finish the current active sweep if mid-sweep
                    self._speed_latch_dir = dir_tag if seq_end is not None else None
                    self._speed_latch_until_ms = seq_end
            else:
                if speed_btn_rising:
                    self._arm_pattern_start_ms = now_ms
                    self._arm_pattern_dir = dir_tag
                    if self.speed_hilo_hold_ms > 0:
                        self._speed_latch_dir = dir_tag
                        # Faster: 2 crisp weak pulses (200 ON + 120 OFF + 200 ON = 520 ms); Slower: 1 solid buzz
                        self._speed_latch_until_ms = _ticks_add(now_ms, 520 if faster else self.speed_hilo_hold_ms)
                if "left_arm" in out:
                    if faster and self._arm_pattern_start_ms is not None:
                        hilo_elapsed = _ticks_diff(now_ms, self._arm_pattern_start_ms)
                        out["left_arm"] = 0 if (200 <= hilo_elapsed < 320) else s_weak
                    else:
                        out["left_arm"] = s_weak if faster else s_strong
            left_arm_claimed = True
            active_names.append("FASTER" if faster else "SLOWER")
        else:
            self._reset_arm_pattern()
            self._clear_speed_latch()

        # Apply Non-Emergency Stop rapid strong pulse on ONE left-arm motor only (left_arm, addr 0)
        if non_emerg_stop:
            if self._stop_start_ms is None:
                self._stop_start_ms = now_ms
            if _pulse_on(_ticks_diff(now_ms, self._stop_start_ms), self.stop_pulse_on_ms, self.stop_pulse_period_ms):
                if "left_arm" in out:
                    out["left_arm"] = s_strong
            else:
                if "left_arm" in out:
                    out["left_arm"] = 0
            if "left_arm_2" in out:
                out["left_arm_2"] = 0
            left_arm_claimed = True
            active_names.insert(0, "STOP")
        else:
            self._stop_start_ms = None

        # Any active steering/speed/stop input immediately cancels a check-in sweep or low-battery cue
        if active_names:
            self._sweep_start_ms = None
            self._low_batt_start_ms = None
        elif sweep_running and self.motor_names:
            self._low_batt_start_ms = None
            idx = _ticks_diff(now_ms, self._sweep_start_ms) // self.sweep_step_ms
            if 0 <= idx < len(self.motor_names):
                out[self.motor_names[idx]] = self.strengths["medium"]
                left_arm_claimed = True
                active_names.append("CHECK OK")
        elif self._low_batt_start_ms is not None:
            # Left arm: strong (d15) -> medium (d13) -> weak (d10), repeated 3x with brief gaps
            pass_ms = 3 * _LOW_BATT_STEP_MS
            cycle_ms = pass_ms + _LOW_BATT_GAP_MS
            total_ms = (_LOW_BATT_REPEATS - 1) * cycle_ms + pass_ms
            elapsed = _ticks_diff(now_ms, self._low_batt_start_ms)
            if elapsed < 0 or elapsed >= total_ms:
                self._low_batt_start_ms = None
            else:
                in_cycle = elapsed % cycle_ms
                if "left_arm_2" in out:
                    out["left_arm_2"] = 0
                if in_cycle < pass_ms and "left_arm" in out:
                    step_idx = in_cycle // _LOW_BATT_STEP_MS
                    levels = (self.strengths["strong"], self.strengths["medium"], self.strengths["weak"])
                    out["left_arm"] = levels[step_idx]
                left_arm_claimed = True
                active_names.append("LOW BATT")

        # Optional idle pulse on left_arm when nothing else is active
        if not left_arm_claimed and self.idle_pulse_enabled:
            if _pulse_on(now_ms, self.idle_pulse_on_ms, self.idle_pulse_period_ms):
                self._set_if_present(out, "left_arm", self.strengths[self.idle_pulse_strength])
            if not active_names:
                active_names.append("IDLE PULSE")

        if self.joystick_fault:
            active_names.insert(0, "STICK FAULT")
        elif not active_names:
            active_names.append("READY")

        return out, active_names, just_slept, just_woke
