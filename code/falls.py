# Fall detection from the StickS3's motion sensor (accelerometer + gyroscope).
#
# Plain Python with no hardware, so it can be tested on a laptop.
# Each detector is fed one reading at a time:
#
#     detector.update(accel, gyro, now_ms)  ->  True on the reading where it decides "that was a fall"
#
#   accel   (x, y, z) in g, where 1 g is gravity. A stick lying still reads about 1 g in total.
#   gyro    (x, y, z) in degrees per second.
#   now_ms  a clock in milliseconds that only goes up.
#
# The settings (thresholds) come from config.py. docs/fall-detection.md explains
# where each method comes from and how to tune it.


GRAVITY = 9.81   # metres per second per second, in 1 g


def magnitude(vector):
    """Total size of an (x, y, z) reading, whichever way the stick is facing."""
    x, y, z = vector
    return (x * x + y * y + z * z) ** 0.5


def dot(a, b):
    """How much of reading a points along direction b."""
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def unit(vector):
    """Same direction, length 1."""
    size = magnitude(vector)
    return tuple(v / size for v in vector)


class NoDetector:
    """FALL_DETECTOR = "off": never reports a fall."""

    def __init__(self, settings):
        pass

    def update(self, accel, gyro, now_ms):
        return False


class ImpactDetector:
    """
    FALL_DETECTOR = "impact": one hard jolt.
    The simplest method in the literature (Bourke et al. 2007): a fall ends with
    the body hitting the ground, which shows up as a spike in total acceleration.
    """

    def __init__(self, settings):
        self.impact_g = settings.FALL_IMPACT_G

    def update(self, accel, gyro, now_ms):
        return magnitude(accel) > self.impact_g


class FreefallImpactDetector:
    """
    FALL_DETECTOR = "freefall_impact": a weightless moment, then a hard jolt.
    While falling, the sensor briefly reads close to 0 g; then it hits the ground.
    This is the pattern in Analog Devices' fall-detection application note (AN-1023).
    A ski jump produces the same pattern, so expect false alarms on jumps.
    """

    def __init__(self, settings):
        self.impact_g = settings.FALL_IMPACT_G
        self.freefall_g = settings.FALL_FREEFALL_G
        self.freefall_ms = settings.FALL_FREEFALL_MS
        self.lead_up_ms = settings.FALL_LEAD_UP_MS
        self.weightless_since = None     # when the current weightless moment started
        self.last_freefall_at = None     # when we last saw a long-enough weightless moment

    def update(self, accel, gyro, now_ms):
        total = magnitude(accel)

        if total < self.freefall_g:
            if self.weightless_since is None:
                self.weightless_since = now_ms
            if now_ms - self.weightless_since >= self.freefall_ms:
                self.last_freefall_at = now_ms
        else:
            self.weightless_since = None

        recent_freefall = (self.last_freefall_at is not None
                           and now_ms - self.last_freefall_at <= self.lead_up_ms)
        if total > self.impact_g and recent_freefall:
            self.last_freefall_at = None
            return True
        return False


class ImpactThenStillDetector:
    """
    FALL_DETECTOR = "impact_then_still": a hard jolt, then the stick lies still.
    Checking what happens after the impact (Kangas et al. 2008 check the body's
    posture) filters out jolts from normal activity, where movement carries on.
    The StickS3 is held in the hand, so we check for stillness instead of posture.
    """

    def __init__(self, settings):
        self.impact_g = settings.FALL_IMPACT_G
        self.still_tolerance_g = settings.FALL_STILL_TOLERANCE_G
        self.still_ms = settings.FALL_STILL_MS
        self.still_within_ms = settings.FALL_STILL_WITHIN_MS
        self.impact_at = None        # when the last jolt happened (None = not waiting)
        self.still_since = None      # when the stick became still after it

    def update(self, accel, gyro, now_ms):
        total = magnitude(accel)

        if total > self.impact_g:
            self.impact_at = now_ms
            self.still_since = None
            return False

        if self.impact_at is None:
            return False

        if abs(total - 1.0) <= self.still_tolerance_g:
            if self.still_since is None:
                self.still_since = now_ms
            if now_ms - self.still_since >= self.still_ms:
                self.impact_at = None
                return True
        else:
            self.still_since = None
            if now_ms - self.impact_at > self.still_within_ms:
                self.impact_at = None    # it kept moving: not a fall
        return False


class SpinImpactDetector:
    """
    FALL_DETECTOR = "spin_impact": a very fast rotation, then a hard jolt.
    Bourke & Lyons (2008) detect falls from fast trunk rotation measured by a
    gyroscope; Li et al. (2009) combine a gyroscope stage with a second check.
    Here the second check is an impact soon after the rotation.
    """

    def __init__(self, settings):
        self.impact_g = settings.FALL_IMPACT_G
        self.spin_dps = settings.FALL_SPIN_DPS
        self.lead_up_ms = settings.FALL_LEAD_UP_MS
        self.last_spin_at = None

    def update(self, accel, gyro, now_ms):
        if magnitude(gyro) > self.spin_dps:
            self.last_spin_at = now_ms

        recent_spin = (self.last_spin_at is not None
                       and now_ms - self.last_spin_at <= self.lead_up_ms)
        if magnitude(accel) > self.impact_g and recent_spin:
            self.last_spin_at = None
            return True
        return False


class VerticalDropDetector:
    """
    FALL_DETECTOR = "vertical_drop": a sudden drop in height.
    Tracks how fast the stick has recently started moving down, and reports a
    fall when that passes FALL_DROP_SPEED. Bourke et al. (2008) used the same
    idea (thresholding vertical speed, about -1.3 m/s) to spot falls before impact.

    The accelerometer can't feel steady movement, only changes in speed, so
    skiing steadily downhill or across the slope doesn't count. Getting suddenly
    faster downwards does. Like "freefall_impact", a jump will set it off.
    """

    def __init__(self, settings):
        self.drop_speed = settings.FALL_DROP_SPEED
        self.forget_ms = settings.FALL_DROP_FORGET_MS
        self.up_smoothing_ms = settings.FALL_UP_SMOOTHING_MS
        self.up = None              # which way is up, as seen by the stick (length 1)
        self.vertical_speed = 0.0   # recent change in up/down speed, m/s (negative = dropping)
        self.last_ms = None

    def update(self, accel, gyro, now_ms):
        if self.last_ms is None:
            self.up = unit(accel)
            self.last_ms = now_ms
            return False
        step_ms = now_ms - self.last_ms
        self.last_ms = now_ms
        if step_ms <= 0:
            return False
        step_s = step_ms / 1000

        # When the stick turns, "up" turns the other way from the stick's point
        # of view. The gyroscope says how fast it's turning (degrees per second).
        spin = tuple(g * 3.14159 / 180 for g in gyro)
        turn = cross(spin, self.up)
        self.up = tuple(u - t * step_s for u, t in zip(self.up, turn))

        # Gently correct "up" towards gravity, but only while the stick feels
        # about 1 g, so a fall or a shake can't confuse it.
        if abs(magnitude(accel) - 1.0) < 0.2:
            blend = min(1.0, step_ms / self.up_smoothing_ms)
            gravity_up = unit(accel)
            self.up = tuple(u + (g - u) * blend for u, g in zip(self.up, gravity_up))
        self.up = unit(self.up)

        # Up/down acceleration: 0 when still or moving steadily, -1 g when dropping freely.
        vertical_g = dot(accel, self.up) - 1.0
        self.vertical_speed += vertical_g * GRAVITY * step_ms / 1000

        # Slowly forget old movement, so small sensor errors don't add up over time.
        self.vertical_speed *= max(0.0, 1.0 - step_ms / self.forget_ms)

        if self.vertical_speed < -self.drop_speed:
            self.vertical_speed = 0.0
            return True
        return False


DETECTORS = {
    "off": NoDetector,
    "impact": ImpactDetector,
    "freefall_impact": FreefallImpactDetector,
    "impact_then_still": ImpactThenStillDetector,
    "spin_impact": SpinImpactDetector,
    "vertical_drop": VerticalDropDetector,
}


def make_detector(settings):
    """Build the detector named by settings.FALL_DETECTOR."""
    return DETECTORS[settings.FALL_DETECTOR](settings)


class FallAlarm:
    """Keeps "fall detected" switched on for a while after the detector goes off."""

    def __init__(self, settings):
        self.detector = make_detector(settings)
        self.alarm_ms = int(settings.FALL_ALARM_SECONDS * 1000)
        self.alarm_until = None

    def update(self, accel, gyro, now_ms):
        """Returns True while the fall alarm is on."""
        if self.detector.update(accel, gyro, now_ms):
            self.alarm_until = now_ms + self.alarm_ms
        return self.alarm_until is not None and now_ms < self.alarm_until


def check_settings(settings):
    """Look for typos in config.py's fall detection settings."""
    if settings.FALL_DETECTOR not in DETECTORS:
        return ['FALL_DETECTOR "{}" should be one of: {}'.format(
            settings.FALL_DETECTOR, ", ".join(DETECTORS))]
    return []
