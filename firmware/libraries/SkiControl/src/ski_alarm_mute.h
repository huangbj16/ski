// Lets the guide silence the link-lost siren once they have noticed it (double-click the front M5 button).
// The mute survives brief reconnects (fringe-range flapping) and clears itself only after the link has
// stayed up for kAlarmRearmMs, so the alarm is back once guide and skier have regrouped.
#pragma once
#include <stdint.h>

#include "ski_config.h"

namespace ski_ctl {

class AlarmMute {
 public:
  // Call every loop pass. Returns true on the pass where the double-click mutes the alarm.
  bool update(uint32_t now_ms, bool connected, bool front_pressed_edge) {
    if (connected) {
      clicked_ = false;
      if (!up_) {
        up_ = true;
        up_since_ms_ = now_ms;
      }
      if (muted_ && now_ms - up_since_ms_ >= ski_cfg::kAlarmRearmMs) muted_ = false;
      return false;
    }
    up_ = false;
    if (!front_pressed_edge || muted_) return false;
    if (clicked_ && now_ms - click_ms_ <= ski_cfg::kAlarmMuteDoubleClickMs) {
      clicked_ = false;
      muted_ = true;
      return true;
    }
    clicked_ = true;
    click_ms_ = now_ms;
    return false;
  }

  bool muted() const { return muted_; }

 private:
  bool muted_ = false;
  bool up_ = false;
  bool clicked_ = false;
  uint32_t up_since_ms_ = 0;
  uint32_t click_ms_ = 0;
};

}  // namespace ski_ctl
