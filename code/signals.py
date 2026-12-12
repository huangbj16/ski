# Decides how strongly each motor should vibrate.
#
# Everything here is plain Python with no hardware, so it can be tested
# on a laptop. The flow is:
#
#   joystick + buttons      ->  make_inputs()            ->  "how much" each trigger is on (0.0 - 1.0)
#   inputs + signals        ->  SignalTimers.running()   ->  which signals are on, and for how long
#   running signals         ->  decide()                 ->  strength for every motor, plus signal names

DEFAULT_HOW_FAR = (0.5, 1.0)

TRIGGERS = (
    "connection_lost",
    "fall_detected",
    "up", "down", "left", "right",
    "joystick_click",
    "button_a",
    "button_b",
    "top_button", "bottom_button", "both_buttons", "any_button",
    "always",
)


def to_amount(reading, max_reading, deadzone):
    """Turn a raw joystick reading into a number from -1.0 to 1.0, ignoring tiny wobbles."""
    amount = max(-1.0, min(1.0, reading / max_reading))
    if abs(amount) < deadzone:
        return 0.0
    return amount


def make_inputs(controls, connected=True, fall_detected=False):
    """
    Describe the controller state as {trigger: how much, from 0.0 to 1.0}.

    controls is a dict like the one device.Controller.read() returns; anything
    missing counts as centred / not pressed:
      "x", "y"           joystick, -1.0 to 1.0 (right and up are positive)
      "joystick_click", "button_a", "button_b", "top_button", "bottom_button"   True when held
    """
    x = controls.get("x", 0.0)
    y = controls.get("y", 0.0)
    top = controls.get("top_button", False)
    bottom = controls.get("bottom_button", False)

    def on(flag):
        return 1.0 if flag else 0.0

    return {
        "connection_lost": on(not connected),
        "fall_detected": on(fall_detected),
        "up": max(0.0, y),
        "down": max(0.0, -y),
        "right": max(0.0, x),
        "left": max(0.0, -x),
        "joystick_click": on(controls.get("joystick_click", False)),
        "button_a": on(controls.get("button_a", False)),
        "button_b": on(controls.get("button_b", False)),
        # One button alone, or both together (pressing both isn't also "top").
        "top_button": on(top and not bottom),
        "bottom_button": on(bottom and not top),
        "both_buttons": on(top and bottom),
        "any_button": on(top or bottom),
        "always": 1.0,
    }


def is_triggered(signal, inputs):
    """Is the signal's "when" happening right now (and far enough, for the joystick)?"""
    low, high = signal.get("how_far", DEFAULT_HOW_FAR)
    return low <= inputs[signal["when"]] <= high


class SignalTimers:
    """
    Remembers when each signal started, for:
      "lasts"  buzz for a set number of seconds from when the trigger starts,
               then stop, even if the trigger is still happening
      "pulse"  buzz on and off instead of steadily
    Use a new SignalTimers for each profile.
    """

    def __init__(self):
        self.started_at = {}       # signal number -> time it started (ms)
        self.was_triggered = {}    # signal number -> was it triggered last update

    def running(self, signals, inputs, now_ms):
        """The signals that are on right now, top to bottom, as [(signal, ms it has been on), ...]."""
        result = []
        for number, signal in enumerate(signals):
            triggered = is_triggered(signal, inputs)
            if triggered and not self.was_triggered.get(number, False):
                self.started_at[number] = now_ms
            self.was_triggered[number] = triggered

            if "lasts" in signal:
                started = self.started_at.get(number)
                on = started is not None and now_ms - started < signal["lasts"] * 1000
            else:
                on = triggered

            if on:
                result.append((signal, now_ms - self.started_at[number]))
        return result


def motors_for(signal, all_motor_names):
    if signal["buzz"] == "all":
        return list(all_motor_names)
    return signal["buzz"]


def pulse_is_on(pulse, ms_on):
    """During a pulse, is the motor in its "on" part right now?"""
    on_ms = pulse["on_seconds"] * 1000
    off_ms = pulse["off_seconds"] * 1000
    return ms_on % (on_ms + off_ms) < on_ms


def decide(running_signals, motor_names, strengths, pulses):
    """
    Work out the strength (0-100) for every motor.

    running_signals comes from SignalTimers.running(), top to bottom.
    The first signal that asks for a motor gets it; later signals can't
    change that motor (even while a pulse is in its "off" part).

    Returns (motor_strengths, active_signal_names).
    """
    motor_strengths = {name: 0 for name in motor_names}
    already_set = set()
    active_names = []

    for signal, ms_on in running_signals:
        free_motors = [m for m in motors_for(signal, motor_names) if m not in already_set]
        if not free_motors:
            continue

        strength = strengths[signal["strength"]]
        if "pulse" in signal and not pulse_is_on(pulses[signal["pulse"]], ms_on):
            strength = 0

        for motor in free_motors:
            motor_strengths[motor] = strength
            already_set.add(motor)

        if signal["name"] not in active_names:
            active_names.append(signal["name"])

    return motor_strengths, active_names


def check_profiles(profiles, strengths, pulses, profile_button):
    """
    Look for typos in config.py's profiles. Returns a list of plain-English
    problems (empty if everything looks fine).
    """
    if not profiles:
        return ["PROFILES is empty: list at least one profile"]

    problems = []
    for number, profile in enumerate(profiles, start=1):
        missing = [key for key in ("name", "motors", "signals") if key not in profile]
        if missing:
            problems.append('Profile #{} is missing "{}"'.format(number, missing[0]))
            continue

        for problem in check_signals(profile["signals"], list(profile["motors"]), strengths, pulses):
            problems.append("{}: {}".format(profile["name"], problem))

        for signal in profile["signals"]:
            if signal.get("when") == profile_button:
                problems.append('{}: "{}" uses {}, which switches profiles'.format(
                    profile["name"], signal.get("name"), profile_button))
    return problems


def check_signals(signals, motor_names, strengths, pulses):
    """Look for typos in one profile's signals."""
    problems = []
    for number, signal in enumerate(signals, start=1):
        where = "Signal #{} ({})".format(number, signal.get("name", "no name"))

        missing = [key for key in ("name", "when", "buzz", "strength") if key not in signal]
        if missing:
            problems.append('{} is missing "{}"'.format(where, missing[0]))
            continue

        if signal["when"] not in TRIGGERS:
            problems.append('{}: unknown "when" value "{}"'.format(where, signal["when"]))

        if signal["strength"] not in strengths:
            problems.append('{}: unknown strength "{}"'.format(where, signal["strength"]))

        if signal["buzz"] != "all":
            for motor in signal["buzz"]:
                if motor not in motor_names:
                    problems.append('{}: unknown motor "{}"'.format(where, motor))

        low, high = signal.get("how_far", DEFAULT_HOW_FAR)
        if not 0.0 <= low <= high <= 1.0:
            problems.append('{}: "how_far" must be two numbers from 0.0 to 1.0, smallest first'.format(where))

        if "lasts" in signal and not (isinstance(signal["lasts"], (int, float)) and signal["lasts"] > 0):
            problems.append('{}: "lasts" must be a number of seconds above 0'.format(where))

        if "pulse" in signal and signal["pulse"] not in pulses:
            problems.append('{}: unknown pulse "{}"'.format(where, signal["pulse"]))

    return problems
