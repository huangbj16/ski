# Low-battery warning logic (pure Python, testable on a laptop).
#
# The StickS3 screen is hidden during skiing, so a dying battery has to be heard.
# Battery percent jumps around with load, so it is smoothed before it is compared.


class BatteryMonitor:
    """update() returns True on the ticks when a low-battery chirp should play."""

    def __init__(self, low_percent=20, critical_percent=10, repeat_ms=60000,
                 critical_repeat_ms=20000, smoothing_ms=30000):
        self.low_percent = low_percent
        self.critical_percent = critical_percent
        self.repeat_ms = repeat_ms
        self.critical_repeat_ms = critical_repeat_ms
        self.smoothing_ms = smoothing_ms
        self.percent = None
        self._last_read_ms = None
        self._last_warn_ms = None

    def update(self, now_ms, level, plugged_in):
        level = max(0, min(100, level))
        if self.percent is None:
            self.percent = float(level)
        else:
            blend = 1.0 if self.smoothing_ms <= 0 else min(1.0, (now_ms - self._last_read_ms) / self.smoothing_ms)
            self.percent += (level - self.percent) * blend
        self._last_read_ms = now_ms

        if plugged_in or self.percent > self.low_percent:
            self._last_warn_ms = None
            return False
        every = self.critical_repeat_ms if self.percent <= self.critical_percent else self.repeat_ms
        if self._last_warn_ms is None or now_ms - self._last_warn_ms >= every:
            self._last_warn_ms = now_ms
            return True
        return False
