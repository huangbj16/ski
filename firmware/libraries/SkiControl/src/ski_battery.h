// Low-battery warning logic (pure C++17, port of code/battery.py).
#pragma once

#include <stdint.h>

namespace ski_ctl {

class BatteryMonitor {
 public:
  BatteryMonitor(float low_percent = 20.0f,
                 float critical_percent = 10.0f,
                 uint32_t repeat_ms = 60000,
                 uint32_t critical_repeat_ms = 20000,
                 uint32_t smoothing_ms = 30000)
      : low_percent_(low_percent),
        critical_percent_(critical_percent),
        repeat_ms_(repeat_ms),
        critical_repeat_ms_(critical_repeat_ms),
        smoothing_ms_(smoothing_ms) {}

  bool update(uint32_t now_ms, float level, bool plugged_in) {
    if (level < 0.0f) level = 0.0f;
    if (level > 100.0f) level = 100.0f;

    if (!have_percent_) {
      percent_ = level;
      have_percent_ = true;
    } else {
      const uint32_t dt = now_ms - last_read_ms_;
      float blend = (smoothing_ms_ == 0) ? 1.0f : static_cast<float>(dt) / static_cast<float>(smoothing_ms_);
      if (blend > 1.0f) blend = 1.0f;
      percent_ += (level - percent_) * blend;
    }
    last_read_ms_ = now_ms;

    if (plugged_in || percent_ > low_percent_) {
      have_warned_ = false;
      return false;
    }
    const uint32_t every = (percent_ <= critical_percent_) ? critical_repeat_ms_ : repeat_ms_;
    if (!have_warned_ || (now_ms - last_warn_ms_) >= every) {
      last_warn_ms_ = now_ms;
      have_warned_ = true;
      return true;
    }
    return false;
  }

  float percent() const { return percent_; }
  bool hasReading() const { return have_percent_; }

 private:
  float low_percent_;
  float critical_percent_;
  uint32_t repeat_ms_;
  uint32_t critical_repeat_ms_;
  uint32_t smoothing_ms_;

  bool have_percent_ = false;
  float percent_ = 100.0f;
  uint32_t last_read_ms_ = 0;
  bool have_warned_ = false;
  uint32_t last_warn_ms_ = 0;
};

}  // namespace ski_ctl
