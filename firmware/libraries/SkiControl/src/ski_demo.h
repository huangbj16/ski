// Learning walkthrough: plays every signal the skier can receive, one after another, so the
// skier and guide can learn what each one feels like. Pure C++ (no Arduino), host-tested.
//
// The guide feeds scripted inputs into a normal PlanEngine, so the patterns are exactly what the
// current Setup choices produce on the slope. A few cues do not come from the engine and are
// flagged as events: low-battery haptic, fall warning, link loss (guide goes silent so the skier's
// own watchdog fires), and sleep / wake.
#pragma once

#include <stdint.h>

#include "ski_plan_engine.h"

namespace ski_ctl {

namespace demo_detail {
inline int32_t ticksDiff(uint32_t a, uint32_t b) { return static_cast<int32_t>(a - b); }
}  // namespace demo_detail

enum class DemoEvent : uint8_t { kNone, kLowBattery, kFall, kLinkLoss, kSleep, kWake };

struct DemoWindow {
  uint32_t from_ms = 0;
  uint32_t to_ms = 0;  // [from, to); equal = never
  bool on(uint32_t t) const { return t >= from_ms && t < to_ms; }
};

struct DemoSegment {
  const char* title;
  const char* note;  // what the skier should feel
  uint32_t dur_ms;   // includes quiet time at the end so the next cue starts clean
  float x;           // stick X while `stick` is on (-1 left, +1 right)
  DemoWindow stick;
  DemoWindow faster, slower, stop, stop2, estop;  // button presses (stop2 = second tap of a double-click)
  DemoEvent event;
  uint32_t event_len_ms;  // how long the event lasts (fall warning, link-loss silence)
};

constexpr DemoSegment kDemoSegments[] = {
    {"STEER LEFT", "chest-left, steering style", 5000, -1.0f, {0, 3000}, {}, {}, {}, {}, {}, DemoEvent::kNone, 0},
    {"STEER RIGHT", "chest-right, steering style", 5000, 1.0f, {0, 3000}, {}, {}, {}, {}, {}, DemoEvent::kNone, 0},
    {"FASTER", "left arm, speed style", 4500, 0.0f, {}, {0, 200}, {}, {}, {}, {}, DemoEvent::kNone, 0},
    {"SLOWER", "left arm, speed style", 4500, 0.0f, {}, {}, {0, 200}, {}, {}, {}, DemoEvent::kNone, 0},
    {"STOP", "left arm, fast strong pulses", 3500, 0.0f, {}, {}, {}, {0, 150}, {}, {}, DemoEvent::kNone, 0},
    {"E-STOP", "right arm, strong, while held", 4000, 0.0f, {}, {}, {}, {}, {}, {0, 1500}, DemoEvent::kNone, 0},
    {"CONNECTION CHECK", "each motor in turn, then left+right arm tap", 4500, 0.0f, {}, {}, {}, {0, 100}, {250, 350}, {}, DemoEvent::kNone, 0},
    {"LOW BATTERY", "left arm: strong, medium, weak x3", 4000, 0.0f, {}, {}, {}, {}, {}, {}, DemoEvent::kLowBattery, 0},
    {"FALL WARNING", "ALL motors strong for 5 s", 7500, 0.0f, {}, {}, {}, {}, {}, {}, DemoEvent::kFall, ski_cfg::kFallAlarmMs},
    {"LINK LOST", "ALL motors strong 2 s, then stops", 6000, 0.0f, {}, {}, {}, {}, {}, {}, DemoEvent::kLinkLoss, 2600},
    {"SLEEP", "left arm: strong, medium, weak", 4500, 0.0f, {}, {}, {}, {}, {}, {}, DemoEvent::kSleep, 0},
    {"WAKE", "left arm: weak, strong", 4000, 0.0f, {}, {}, {}, {}, {}, {}, DemoEvent::kWake, 0},
};
constexpr uint8_t kDemoSegmentCount = sizeof(kDemoSegments) / sizeof(kDemoSegments[0]);

class DemoPlayer {
 public:
  void begin(uint32_t now_ms) { startSegment(0, now_ms); }
  bool done() const { return idx_ >= kDemoSegmentCount; }
  uint8_t index() const { return idx_; }
  const DemoSegment& segment() const { return kDemoSegments[idx_ < kDemoSegmentCount ? idx_ : 0]; }

  // Advance to the next segment (also used by the "skip" button).
  void next(uint32_t now_ms) { startSegment(static_cast<uint8_t>(idx_ + 1), now_ms); }

  // Call every pass. Moves on when the segment time is up.
  void tick(uint32_t now_ms) {
    if (!done() && demo_detail::ticksDiff(now_ms, start_ms_) >= static_cast<int32_t>(segment().dur_ms)) next(now_ms);
  }

  uint32_t elapsed(uint32_t now_ms) const { return static_cast<uint32_t>(demo_detail::ticksDiff(now_ms, start_ms_)); }

  // True once per segment, at its start, for the event to fire (kNone segments never fire).
  bool takeEvent(DemoEvent& ev) {
    if (done() || event_taken_ || segment().event == DemoEvent::kNone) return false;
    event_taken_ = true;
    ev = segment().event;
    return true;
  }

  bool fallActive(uint32_t now_ms) const { return eventActive(DemoEvent::kFall, now_ms); }
  // While true the guide must send nothing, so the skier's own watchdog raises the alarm.
  bool txPaused(uint32_t now_ms) const { return eventActive(DemoEvent::kLinkLoss, now_ms); }

  // Scripted engine input. stop_button: 1 = stick click is Stop and front button is E-Stop; 2 = swapped.
  StepInput input(uint32_t now_ms, uint8_t stop_button) const {
    StepInput in;
    in.now_ms = now_ms;
    in.connected = true;
    if (done()) return in;
    const DemoSegment& s = segment();
    const uint32_t t = elapsed(now_ms);
    if (s.stick.on(t)) in.x = s.x;
    in.btn_top = s.faster.on(t);
    in.btn_bottom = s.slower.on(t);
    const bool stop = s.stop.on(t) || s.stop2.on(t);
    const bool estop = s.estop.on(t);
    in.click = (stop_button == 1) ? stop : estop;
    in.btn_a = (stop_button == 1) ? estop : stop;
    return in;
  }

 private:
  void startSegment(uint8_t i, uint32_t now_ms) {
    idx_ = i;
    start_ms_ = now_ms;
    event_taken_ = false;
  }
  bool eventActive(DemoEvent ev, uint32_t now_ms) const {
    if (done() || segment().event != ev) return false;
    return elapsed(now_ms) < segment().event_len_ms;
  }

  uint8_t idx_ = 0;
  uint32_t start_ms_ = 0;
  bool event_taken_ = false;
};

}  // namespace ski_ctl
