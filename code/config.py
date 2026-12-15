# =====================================================================
#  SKI GUIDE - SETTINGS
#
#  Change the values below, save, copy to the StickS3, and restart it.
#  Short-press side button B: open 5-step spoken Setup Mode (Steer + Stop + Back E-Stop + Speed + Fall).
#  Hold side button B (> 1.5 s): simulate a lost connection.
# =====================================================================


# ---------------------------------------------------------------------
#  1. STEERING STYLE, STOP/E-STOP BUTTONS, SPEED CUE & SETUP MODE
# ---------------------------------------------------------------------
# Steering styles:   1=RABBIT (HaptiX), 2=SWIPE (HaptiX), 3=2-ARM, 4=PHANTOM (Seiler), 5=DYN-PAN (Eguchi)
DEFAULT_STEER_MODE = 1
# Stop button:       1=STICK CLICK (2x=Check/Sleep, Front M5=E-Stop)
#                    2=FRONT M5    (2x=Check/Sleep, Stick Click=E-Stop)
# Back Top (Blue) is ALWAYS Faster; Back Bottom (Red) is ALWAYS Slower.
DEFAULT_STOP_BUTTON = 1
# Both back buttons together ALSO fire E-Stop:  1=ON, 2=OFF
DEFAULT_BOTH_BACK_ESTOP = 1
# Left-arm Faster/Slower cue (works in ALL steering modes including 2-ARM):
#   1=1-MTR HI/LO (solid d10 Faster / solid d15 Slower on left_arm)
#   2=2-MTR SWIPE (elbow->wrist swipe Faster / wrist->elbow swipe Slower; left_arm=addr 0 elbow, left_arm_2=addr 1 wrist)
#   3=1-MTR RAMP  (fast d0->d15 crescendo Faster / fast d15->d0 decrescendo Slower on left_arm)
DEFAULT_SPEED_MODE = 1
# Set True before skiing to lock out Setup Mode on the mountain.
SETUP_LOCKED = False
SETUP_TIMEOUT_MS = 20000       # auto-exit Setup Mode without saving after 20 s idle

# Optional gentle pulse on left_arm when idle (no active command).
# Default is False (all motors silent when hands are off).
IDLE_PULSE_ENABLED = False
IDLE_PULSE_STRENGTH = "weak"
IDLE_PULSE_ON_MS = 250         # buzz duration per idle pulse
IDLE_PULSE_PERIOD_MS = 1500    # time between idle pulses

# Timing (milliseconds)
STOP_PULSE_ON_MS = 200         # non-emergency stop rapid pulse ON time (left_arm, strong)
STOP_PULSE_PERIOD_MS = 400     # non-emergency stop pulse period
STOP_HOLD_MS = 1050            # 3 pulses on tap (0-200, 400-600, 800-1000 ms); continues while held
EMERGENCY_HOLD_MS = 0          # 0 = no latching (E-Stop active only while held); >0 latches for N ms
DISCONNECT_BUZZ_MS = 2000      # all-motors buzz duration on disconnect (2 s)
JOYSTICK_FAULT_MS = 300        # debounce I2C joystick read errors before faulting
LONG_PRESS_MS = 1500           # hold side button B to test fake disconnect
DOUBLE_TAP_MS = 600            # max gap between two front M5 (BtnA) taps
SWEEP_STEP_MS = 180            # buzz duration per motor during double-tap check sweep
SLEEP_TIMEOUT_MS = 180000      # 3 minutes idle -> chime suggesting opt-in sleep
SLEEP_RESEND_MS = 1500          # while asleep, repeat the sleep command to the skier this often
SLEEP_PROMPT_MS = 10000        # 10 s window to double-tap front M5 (BtnA) to confirm sleep
STEER_MIN_STRENGTH = 27        # duty 10 floor (above imperceptible duty 1-8 band)

# HaptiX Rabbit (P2) & Apparent Motion Swipe (P3) timings (ms) — tweak here to tune feel!
RABBIT_TAP_ON_MS = 40          # crisp pulse duration (classic cutaneous rabbit: 10-50 ms)
RABBIT_GAP_MS = 40             # gap between taps (SOA = 80 ms; breaks down > 300 ms)
RABBIT_PAUSE_MIN_MS = 100      # inter-phrase pause at max urgency (forward/outer edge)
RABBIT_PAUSE_MAX_MS = 220      # inter-phrase pause at calm urgency (pulling back)

SWIPE_LEAD_MS = 80             # first motor burst duration (D)
SWIPE_SOA_MS = 73              # Israr & Poupyrev optimal SOA = 0.32 * D + 47.3 ms
SWIPE_LAND_MS = 90             # target motor landing burst duration
SWIPE_REST_MIN_MS = 90         # rest between swipes at max urgency
SWIPE_REST_MAX_MS = 220        # rest between swipes at calm urgency

# Dynamic Between-Tactor Perturbation (Mode 5, Eguchi et al. EuroHaptics 2022)
DYN_PAN_PERIOD_MS = 1000       # 1 Hz trapezoidal perturbation cycle (ms)
DYN_PAN_RAMP_MS = 100          # crossfade transition duration between chest motors (ms)

SPEED_RAMP_STEP_MS = 30        # ms per duty level (0..15) in 1-MTR RAMP (16*30 = 480 ms sweep)
SPEED_RAMP_REST_MS = 120       # off gap between repeated 1-MTR RAMP sweeps (600 ms cycle)
SPEED_HILO_HOLD_MS = 400       # min buzz on quick tap in 1-MTR HI/LO (hold continues until release)


# ---------------------------------------------------------------------
#  2. VIBRATION STRENGTHS (calibrated to perceptible duty 10-15 range)
#     0 = off, 100 = full strength (duty 15).
# ---------------------------------------------------------------------
STRENGTHS = {
    "off": 0,
    "weak": 27,     # duty 10 (solid Faster on left_arm — distinct from d15 Slower)
    "medium": 59,   # duty 13 (double-tap check sweep)
    "strong": 100,  # duty 15 (Slower, Stop pulse, E-Stop, Disconnect)
}


# ---------------------------------------------------------------------
#  3. MOTORS (BUZZERS)
#     x and y say where each motor is drawn on the StickS3 screen (135x240).
#     The picture shows the wearer from BEHIND, so their left is on the left.
#
#     chain (0-3): VibraForge Connector 1 -> 0, Connector 2 -> 1,
#                  Connector 3 (right-bottom) -> 2, Connector 4 -> 3.
#     addr  (0-15): position along that chain (0 = closest to control unit).
# ---------------------------------------------------------------------
MOTORS = {
    "chest_left":   {"x": 40,  "y": 95,  "chain": 0, "addr": 0},
#    "chest_middle": {"x": 67,  "y": 95,  "chain": 0, "addr": 1},
    "chest_right":  {"x": 94,  "y": 95,  "chain": 0, "addr": 1},
    "left_arm":     {"x": 14,  "y": 126, "chain": 1, "addr": 0},  # closer to elbow
    "left_arm_2":   {"x": 14,  "y": 150, "chain": 1, "addr": 1},  # closer to wrist
    "right_arm":    {"x": 120, "y": 150, "chain": 2, "addr": 0},
}


# =====================================================================
#  HARDWARE SETTINGS
#  You probably don't need to change anything below this line.
# =====================================================================

# Joystick Hat wiring on the StickS3 top connector.
JOYSTICK_I2C_ADDRESS = 0x38
JOYSTICK_SDA_PIN = 8
JOYSTICK_SCL_PIN = 0

# Mini Dual Button Unit (SKU U025) on StickS3 Grove Port A (HY2.0-4P).
# Yellow wire = GPIO 9 (Blue button), White wire = GPIO 10 (Red button).
# Set DUAL_BTN_SWAP = True if top and bottom buttons are reversed in the case.
DUAL_BTN_TOP_PIN = 9
DUAL_BTN_BOTTOM_PIN = 10
DUAL_BTN_SWAP = False

# Joystick readings go from about -128 to 127. Movements smaller than
# JOYSTICK_DEADZONE (0.0 - 1.0) are ignored so a resting stick reads as centred.
JOYSTICK_MAX_READING = 127
JOYSTICK_DEADZONE = 0.1

# Set to True if a direction comes out backwards.
JOYSTICK_FLIP_X = False
JOYSTICK_FLIP_Y = False

# Screen colours (0xRRGGBB). A motor's colour fades from MOTOR_OFF_COLOR
# to MOTOR_ON_COLOR as its strength goes from 0 to 100.
BACKGROUND_COLOR = 0x000000
BODY_OUTLINE_COLOR = 0x444444
TEXT_COLOR = 0xFFFFFF
MOTOR_OFF_COLOR = 0x202020
MOTOR_ON_COLOR = 0xFF2000
MOTOR_RADIUS = 11

# Loop rates & hardware watchdog
UPDATES_PER_SECOND = 50        # 20 ms tick keeps 40 ms Rabbit taps & 73 ms Swipe SOA crisp
SLEEP_POLL_MS = 80             # 12.5 Hz poll while sleeping (never misses a gloved tap)
WATCHDOG_ENABLED = False       # set True before skiing; False keeps mpremote steady while debugging
WATCHDOG_TIMEOUT_MS = 10000    # auto-reboot StickS3 if main loop hangs > 10 s

# Screen power saving: during skiing the case hides the screen, so it turns off
# automatically after SCREEN_TIMEOUT_MS and only wakes when side button B is pressed.
# Set SCREEN_ALWAYS_ON = True for bench testing if you want the screen left on.
SCREEN_ALWAYS_ON = False
SCREEN_TIMEOUT_MS = 10000      # keep screen on for 10 s after boot or BtnB press

# Built-in M5StickS3 1W speaker (primary guide feedback while skiing)
SPEAKER_ENABLED = True
SPEAKER_VOLUME = 255           # max gain (0-255) to cut through PETG case + ski hood

# VibraForge BLE wireless link (matches both QT Py ESP32-S3 and Seeed XIAO ESP32-S3).
# Set VIBRAFORGE_ENABLED = False to test the screen alone without a Control Unit.
VIBRAFORGE_ENABLED = True
VIBRAFORGE_NAMES = ("QT Py ESP32-S3", "XIAO ESP32-S3")
VIBRAFORGE_SERVICE_UUID = "f10016f6-542b-460a-ac8b-bbb0b2010599"
VIBRAFORGE_CHAR_UUID = "f22535de-5375-44bd-8ca9-d0ea9ff9e410"
VIBRAFORGE_FREQ = 2            # 0-7 -> 170 Hz resonant frequency for LRA-X
VIBRAFORGE_KEEPALIVE_MS = 500  # resend full motor state periodically


# ---------------------------------------------------------------------
#  FALL DETECTION (OPT-IN - off until tuned on snow)
#     Uses the StickS3's built-in motion sensor (BMI270) and detects the GUIDE's
#     fall, not the skier's. While awake and linked, a detected fall buzzes ALL
#     motors strong for FALL_ALARM_SECONDS and plays a guide-side alert.
#     Methods and thresholds: docs/fall-detection.md
#     FALL_DETECTOR: "off", "impact", "freefall_impact", "impact_then_still",
#                    "spin_impact", "vertical_drop"
#     (ski jumps look like free-fall + impact, so expect false alarms until tuned)
# ---------------------------------------------------------------------
FALL_DETECTOR = "off"
FALL_ALARM_SECONDS = 5
FALL_IMPACT_G = 3.0            # a "hard jolt": total acceleration above this many g
FALL_FREEFALL_G = 0.4          # "weightless": below this many g ...
FALL_FREEFALL_MS = 60          # ... for at least this long
FALL_SPIN_DPS = 300            # "very fast rotation" threshold (deg/s)
FALL_LEAD_UP_MS = 1000         # weightless/spin must come this soon before the jolt
FALL_STILL_TOLERANCE_G = 0.15  # "lies still": within this many g of 1 g ...
FALL_STILL_MS = 1500           # ... for this long ...
FALL_STILL_WITHIN_MS = 4000    # ... starting within this long after the jolt
FALL_DROP_SPEED = 1.3          # "sudden drop": downward m/s
FALL_DROP_FORGET_MS = 1000
FALL_UP_SMOOTHING_MS = 2000


# Low-battery audio warning (cold drains batteries; the screen is hidden while skiing).
# Chirps every BATTERY_WARN_REPEAT_MS below BATTERY_LOW_PERCENT, faster below critical.
# Only plays when nothing more important is happening, and never while USB is plugged in.
BATTERY_WARN_ENABLED = True
BATTERY_LOW_PERCENT = 20
BATTERY_CRITICAL_PERCENT = 10
BATTERY_WARN_REPEAT_MS = 60000
BATTERY_CRITICAL_REPEAT_MS = 20000
BATTERY_SMOOTHING_MS = 30000
BATTERY_CHECK_MS = 5000
