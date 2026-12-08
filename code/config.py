# =====================================================================
#  SKI GUIDE - SETTINGS
#
#  This is the only file you should need to edit.
#  Change the values below, save, copy to the StickS3, and restart it.
#
#  Rules for editing:
#    - Keep the quotes around names, e.g. "left_arm"
#    - Keep the commas at the end of each line inside { } and [ ]
#    - Lines starting with # are notes and are ignored
# =====================================================================


# ---------------------------------------------------------------------
#  1. VIBRATION STRENGTHS (shared by every profile)
#     Give each strength level a name and a number.
#     0 = off, 100 = as strong as the motor can go.
# ---------------------------------------------------------------------
STRENGTHS = {
    "off": 0,
    "weak": 30,
    "medium": 60,
    "strong": 100,
}


# ---------------------------------------------------------------------
#  2. PROFILES
#     A profile is one complete setup: which motors there are, and what
#     each joystick movement makes them do. You can have as many as you
#     like and switch between them with the side button (see section 3).
#
#     Each profile has:
#
#     "name"     Shown at the top of the screen.
#
#     "motors"   One line per motor (buzzer). The name on the left is what
#                you use in "signals". x and y say where it's drawn on the
#                screen (135 wide, 240 tall, (0, 0) is the top-left corner).
#                The picture shows the wearer from BEHIND, so their left
#                is on the left.
#
#     "signals"  Each signal means: WHEN something happens, BUZZ some
#                motors at a STRENGTH.
#
#        "name"      Text shown on the screen while the signal is active.
#        "when"      What triggers it. One of:
#                      "connection_lost"  the controller lost contact
#                      "fall_detected"    the fall detector went off (section 4)
#                      "up", "down", "left", "right"   joystick pushed that way
#                      "joystick_click"   joystick pressed in
#                      "button_a"         big button on the front of the StickS3
#                      "button_b"         side button (only if it isn't the PROFILE_BUTTON)
#                      "always"           all the time (useful as a default)
#        "how_far"   (optional, joystick directions only)
#                    How far the joystick must be pushed, from 0.0 (centre)
#                    to 1.0 (all the way). (0.3, 0.7) means "between 30% and 70%".
#                    If you leave it out, it means (0.5, 1.0): "at least halfway".
#        "buzz"      A list of motor names from "motors", or "all".
#        "strength"  A strength name from section 1.
#
#        ORDER MATTERS: if two signals want the same motor at the same time,
#        the one HIGHER UP in the list wins. Put the most important ones first.
# ---------------------------------------------------------------------

FIVE_BUZZERS = {
    "name": "5 buzzers",

    "motors": {
        "chest_left":   {"x": 40,  "y": 95},
        "chest_middle": {"x": 67,  "y": 95},
        "chest_right":  {"x": 94,  "y": 95},
        "left_arm":     {"x": 14,  "y": 150},
        "right_arm":    {"x": 120, "y": 150},
    },

    "signals": [
        # --- Emergency: every motor on, full strength ---
        {"name": "EMERGENCY", "when": "connection_lost",                        "buzz": "all", "strength": "strong"},
        {"name": "FALL",      "when": "fall_detected",                          "buzz": "all", "strength": "strong"},
        {"name": "EMERGENCY", "when": "up",              "how_far": (0.8, 1.0), "buzz": "all", "strength": "strong"},

        # --- Normal stop: right arm ---
        {"name": "STOP",      "when": "button_a",       "buzz": ["right_arm"], "strength": "strong"},

        # --- Speed: left arm ---
        {"name": "SLOW DOWN", "when": "down",           "buzz": ["left_arm"],  "strength": "strong"},
        {"name": "SPEED UP",  "when": "joystick_click", "buzz": ["left_arm"],  "strength": "weak"},
        {"name": "KEEP PACE", "when": "always",         "buzz": ["left_arm"],  "strength": "medium"},

        # --- Direction: across the chest. Push further for a sharper turn. ---
        {"name": "SHARP LEFT",  "when": "left",  "how_far": (0.7, 1.0), "buzz": ["chest_left"],  "strength": "strong"},
        {"name": "LEFT",        "when": "left",  "how_far": (0.2, 0.7), "buzz": ["chest_left"],  "strength": "weak"},
        {"name": "SHARP RIGHT", "when": "right", "how_far": (0.7, 1.0), "buzz": ["chest_right"], "strength": "strong"},
        {"name": "RIGHT",       "when": "right", "how_far": (0.2, 0.7), "buzz": ["chest_right"], "strength": "weak"},
    ],
}


ELEVEN_BUZZERS = {
    "name": "11 buzzers",

    "motors": {
        "stop_left":    {"x": 44,  "y": 74},
        "stop_right":   {"x": 90,  "y": 74},
        "chest_left":   {"x": 44,  "y": 112},
        "chest_middle": {"x": 67,  "y": 112},
        "chest_right":  {"x": 90,  "y": 112},
        "left_arm_1":   {"x": 23,  "y": 92},
        "left_arm_2":   {"x": 17,  "y": 116},
        "left_arm_3":   {"x": 11,  "y": 140},
        "right_arm_1":  {"x": 111, "y": 92},
        "right_arm_2":  {"x": 117, "y": 116},
        "right_arm_3":  {"x": 123, "y": 140},
    },

    "signals": [
        # --- Emergency: every motor on, full strength ---
        {"name": "EMERGENCY", "when": "connection_lost",                        "buzz": "all", "strength": "strong"},
        {"name": "FALL",      "when": "fall_detected",                          "buzz": "all", "strength": "strong"},
        {"name": "EMERGENCY", "when": "up",              "how_far": (0.8, 1.0), "buzz": "all", "strength": "strong"},

        # --- Normal stop: the two stop motors ---
        {"name": "STOP",      "when": "button_a", "buzz": ["stop_left", "stop_right"], "strength": "strong"},

        # --- Speed: across the chest ---
        {"name": "SLOW DOWN", "when": "down",           "buzz": ["chest_left", "chest_middle", "chest_right"], "strength": "strong"},
        {"name": "SPEED UP",  "when": "joystick_click", "buzz": ["chest_left", "chest_middle", "chest_right"], "strength": "weak"},

        # --- Direction: further left/right reaches further down that arm ---
        {"name": "LEFT 3",  "when": "left",  "how_far": (0.8, 1.0), "buzz": ["left_arm_3"],  "strength": "strong"},
        {"name": "LEFT 2",  "when": "left",  "how_far": (0.5, 0.8), "buzz": ["left_arm_2"],  "strength": "strong"},
        {"name": "LEFT 1",  "when": "left",  "how_far": (0.2, 0.5), "buzz": ["left_arm_1"],  "strength": "strong"},
        {"name": "RIGHT 3", "when": "right", "how_far": (0.8, 1.0), "buzz": ["right_arm_3"], "strength": "strong"},
        {"name": "RIGHT 2", "when": "right", "how_far": (0.5, 0.8), "buzz": ["right_arm_2"], "strength": "strong"},
        {"name": "RIGHT 1", "when": "right", "how_far": (0.2, 0.5), "buzz": ["right_arm_1"], "strength": "strong"},
    ],
}


# ---------------------------------------------------------------------
#  3. SWITCHING PROFILES
#     The profiles the side button cycles through, in order.
#     The first one is used when the StickS3 starts.
#     To turn a profile off, delete it from this list (you can keep it above).
# ---------------------------------------------------------------------
PROFILES = [
    FIVE_BUZZERS,
    ELEVEN_BUZZERS,
]

# Press this button to move to the next profile.
# "button_b" is the button on the side of the StickS3.
PROFILE_BUTTON = "button_b"


# ---------------------------------------------------------------------
#  4. FALL DETECTION
#     Uses the motion sensor inside the StickS3. When it decides there
#     was a fall, "fall_detected" signals turn on for FALL_ALARM_SECONDS.
#     See docs/fall-detection.md for how each method works and where it comes from.
#
#     FALL_DETECTOR picks the method. One of:
#       "off"                no fall detection
#       "impact"             one hard jolt
#       "freefall_impact"    a weightless moment, then a hard jolt
#                            (careful: a ski jump looks exactly like this)
#       "impact_then_still"  a hard jolt, then the stick lies still
#       "spin_impact"        a very fast rotation, then a hard jolt
#       "vertical_drop"      a sudden drop in height (steady skiing downhill
#                            doesn't count; a jump does)
# ---------------------------------------------------------------------
FALL_DETECTOR = "impact_then_still"

FALL_ALARM_SECONDS = 5

# A "hard jolt": total acceleration above this many g (1 g = gravity at rest).
FALL_IMPACT_G = 3.0

# "Weightless": total acceleration below this many g, for at least this long.
FALL_FREEFALL_G = 0.4
FALL_FREEFALL_MS = 60

# "Very fast rotation": spinning faster than this many degrees per second.
FALL_SPIN_DPS = 300

# The weightless moment or fast rotation must come at most this long before the jolt.
FALL_LEAD_UP_MS = 1000

# "Lies still": acceleration stays within this many g of resting (1 g),
# for this long, starting within FALL_STILL_WITHIN_MS of the jolt.
FALL_STILL_TOLERANCE_G = 0.15
FALL_STILL_MS = 1500
FALL_STILL_WITHIN_MS = 4000

# "Sudden drop": suddenly moving downwards faster than this many metres per second.
# Old movement is forgotten over about FALL_DROP_FORGET_MS, and which way is up
# is learned from gravity over about FALL_UP_SMOOTHING_MS.
FALL_DROP_SPEED = 1.3
FALL_DROP_FORGET_MS = 1000
FALL_UP_SMOOTHING_MS = 2000


# ---------------------------------------------------------------------
#  5. TESTING WITHOUT A WEARER
#     There is no wireless link yet. Hold this button to pretend the
#     connection dropped, or set it to None to turn this off.
#     Unplugging the joystick also counts as a lost connection.
#     (Don't use the same button as PROFILE_BUTTON.)
# ---------------------------------------------------------------------
FAKE_DISCONNECT_BUTTON = None


# =====================================================================
#  HARDWARE SETTINGS
#  You probably don't need to change anything below this line.
# =====================================================================

# Joystick Hat wiring on the StickS3 top connector.
JOYSTICK_I2C_ADDRESS = 0x38
JOYSTICK_SDA_PIN = 8
JOYSTICK_SCL_PIN = 0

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
MOTOR_RADIUS = 10

# How many times per second to check the joystick, motion sensor and motors.
# Fall detection needs this fairly high to catch short jolts.
UPDATES_PER_SECOND = 50
