// Frame format shared by the guide unit (M5StickS3) and the skier unit (VibraForge control unit).
// Keep this file identical in both firmwares and bump kProtocolVersion on any breaking layout change.
//
// Preserves Bingjian's StateFrame (t04-t06), CommandFrame (Plan 1), and StatusFrame (16 B),
// and adds MotorFrame (kMsgMotors) for the merged multi-mode guide/skier firmware.
#pragma once

#include <stddef.h>
#include <stdint.h>
#include <string.h>

namespace ski {

constexpr uint8_t kMagic = 0xA7;
constexpr uint8_t kProtocolVersion = 1;

// Fixed Wi-Fi channel, the same on both units. 1, 6 and 11 do not overlap each other;
// 11 is generally quieter than default channel 1 around ski-resort Wi-Fi APs.
constexpr uint8_t kChannel = 11;

constexpr uint32_t kStatePeriodMs = 20;      // guide -> skier while motors active, 50 Hz
constexpr uint32_t kIdleStatePeriodMs = 50;  // guide -> skier when all motors off, 20 Hz (7x margin vs 350 ms timeout)
constexpr uint32_t kStatusPeriodMs = 50;     // skier -> guide, ~16.7-20 Hz (~6-7x drop margin vs 350 ms timeout)
constexpr uint32_t kLinkTimeoutMs = 350;   // either side declares the link lost after this silence
constexpr uint32_t kPairFallbackMs = 5000; // if paired MAC isn't heard within 5 s of boot, open discovery for spare swaps

constexpr uint8_t kNumMotorSlots = 5;

enum MsgType : uint8_t {
  kMsgState = 0x01,    // bench tests t04-t06
  kMsgStatus = 0x02,   // all firmwares (skier -> guide)
  kMsgCommand = 0x03,  // Plan 1 firmware
  kMsgMotors = 0x04,   // merged multi-mode firmware (guide -> skier)
};

enum Direction : int8_t {
  kDirLeft = -1,
  kDirNone = 0,
  kDirRight = 1,
};

enum Speed : uint8_t {
  kSpeedNone = 0,
  kSpeedUp = 1,    // blue button: left arm, faster
  kSpeedDown = 2,  // red button: left arm, slower
};

// StateFrame flags (t04-t06)
constexpr uint8_t kStateStop = 0x01;
constexpr uint8_t kStateBackupStop = 0x02;
constexpr uint8_t kStateInputFault = 0x04;

// CommandFrame flags (Plan 1)
constexpr uint8_t kCmdLatched = 0x01;
constexpr uint8_t kCmdBackupStop = 0x02;
constexpr uint8_t kCmdInputFault = 0x04;

// MotorFrame flags (merged firmware)
constexpr uint8_t kMotorFlagSleeping = 0x01;      // guide is in opt-in sleep (suppress disconnect alarm)
constexpr uint8_t kMotorFlagLatched = 0x02;       // latched E-Stop is active on guide
constexpr uint8_t kMotorFlagInputFault = 0x04;    // stick or Dual Button hardware fault on guide
constexpr uint8_t kMotorFlagLatchEnabled = 0x08;  // Step 3 = LATCH 5S mode (skier latches on link loss too)
constexpr uint8_t kMotorFlagDemo = 0x10;          // guide is running the learning walkthrough (skier BOOT = next / exit)

// StatusFrame flags (skier -> guide)
constexpr uint8_t kStatusLinkLost = 0x01;       // skier watchdog fired since its previous status
constexpr uint8_t kStatusLatched = 0x02;        // skier emergency latch is set
constexpr uint8_t kStatusSleeping = 0x04;       // skier is currently in opt-in sleep mode
constexpr uint8_t kStatusSkierSleepReq = 0x08;  // skier BOOT long-press requested Sleep
constexpr uint8_t kStatusSkierWakeReq = 0x10;   // skier BOOT long-press requested Wake
constexpr uint8_t kStatusAlarmSilenced = 0x20;  // skier pressed BOOT to silence 5 s alarm (latch stays set)
constexpr uint8_t kStatusDemoToggle = 0x40;     // skier: extra-long BOOT hold starts the demo; long hold during it exits
constexpr uint8_t kStatusDemoNext = 0x80;       // skier: BOOT short press during the demo = next cue

struct __attribute__((packed)) Header {
  uint8_t magic;
  uint8_t version;
  uint8_t type;   // MsgType
  uint8_t flags;
};

// Bench tests t04-t06.
struct __attribute__((packed)) StateFrame {
  Header hdr;
  uint16_t seq;
  int8_t direction;
  uint8_t level;
  uint32_t guide_ms;
};

// Plan 1 command frame (kept for compatibility).
struct __attribute__((packed)) CommandFrame {
  Header hdr;
  uint16_t seq;
  int8_t direction;
  uint8_t speed;
  uint8_t emergency_count;
  uint8_t slow_stop_count;
  uint8_t reset_count;
  uint8_t reserved;
  uint32_t guide_ms;
};

// Merged multi-mode firmware: guide -> skier at 50 Hz AND immediately on duty/state change.
// Carries quantized VibraForge duty (0..15) for each motor slot plus monotonic event counters
// so skier-side sleep/wake/alarm/all-clear cues are never duplicated or cut short by packet loss.
struct __attribute__((packed)) MotorFrame {
  Header hdr;
  uint16_t seq;                    // +1 per frame, wraps
  uint8_t duty[kNumMotorSlots];    // [0]=chest_L, [1]=chest_R, [2]=left_arm, [3]=left_arm_2, [4]=right_arm
  uint8_t freq;                    // VibraForge freq index 0..7 (default 2 = 170 Hz)
  uint8_t sleep_seq;               // +1 when guide enters sleep -> skier plays sleep cue once
  uint8_t wake_seq;                // +1 when guide wakes -> skier exits sleep immediately
  uint8_t alarm_seq;               // +1 on latched E-Stop trigger -> skier starts/restarts 5 s alarm
  uint8_t reset_seq;               // +1 on latched E-Stop reset -> skier plays chest all-clear double-tap
  uint32_t guide_ms;               // guide millis() echoed back for RTT
};

struct __attribute__((packed)) StatusFrame {
  Header hdr;
  uint16_t last_seq;       // seq of the newest valid guide frame
  uint16_t rx_count;       // valid guide frames received since boot, wraps
  uint32_t echo_guide_ms;  // guide_ms of that newest frame
  uint32_t uptime_ms;      // skier millis(); a decrease means the skier unit rebooted
};

static_assert(sizeof(StateFrame) == 12, "StateFrame layout changed");
static_assert(sizeof(StatusFrame) == 16, "StatusFrame layout changed");
static_assert(sizeof(CommandFrame) == 16, "CommandFrame layout changed");
static_assert(sizeof(MotorFrame) == 20, "MotorFrame layout changed");

inline Header makeHeader(MsgType type, uint8_t flags = 0) {
  return Header{kMagic, kProtocolVersion, type, flags};
}

// Wrap-safe signed elapsed time in ms. Returns a negative value (instead of underflowing to
// ~4.29e9 ms) when `then` was stamped slightly ahead of `now` (e.g. from the Core 0 RX callback).
inline int32_t elapsedMs(uint32_t now, uint32_t then) {
  return static_cast<int32_t>(now - then);
}

// Copies `data` into `out` if it is a well-formed frame of `type`. Rejects anything else on the
// channel: other ESP-NOW users, other protocol versions, truncated frames.
template <typename Frame>
inline bool parseFrame(const uint8_t* data, size_t len, MsgType type, Frame& out) {
  if (len != sizeof(Frame)) return false;
  const Header* h = reinterpret_cast<const Header*>(data);
  if (h->magic != kMagic || h->version != kProtocolVersion || h->type != type) return false;
  memcpy(&out, data, sizeof(Frame));
  return true;
}

}  // namespace ski
