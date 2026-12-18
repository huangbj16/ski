// Merged Ski Guide Unit Firmware (M5StickS3 + JoyStick Hat + Dual Button + ESP-NOW)
//
// Combines:
//   - huangbj16/ski_guide: ESP-NOW radio (100 m range, ~3 ms RTT, instant reconnect, MAC pairing
//     with bench auto-learn), 200 Hz JoyStick Hat with int8 wrap-around fix (unwrap) & boot
//     centring, Dual Button open-wire unplug detection, strip-pushed display, and STATS/TRACE logs.
//   - make4all/ski: 5-Step Spoken Setup Mode on Side BtnB (embedded WAVs in Flash + NVS save),
//     HaptiX steering (RABBIT, SWIPE, 2-ARM), 4 left-arm speed modes (HI/LO, 2-MTR SWIPE,
//     1-MTR RAMP, and NEW 1-MTR PULSE parking-sensor accelerando/ritardando), configurable
//     Stop/E-Stop buttons + optional Bingjian LATCH 5S E-Stop, bidirectional opt-in Sleep,
//     IMU fall detection, smoothed low-battery warnings, and 10 s auto-screen-off.
//
// Build & flash: make -C firmware flash T=guide

#include <M5Unified.h>
#include <Preferences.h>
#include <dual_button.h>
#include <esp_task_wdt.h>
#include <guide_pins.h>
#include <joystick_hat.h>
#include <ski_alarm_mute.h>
#include <ski_battery.h>
#include <ski_config.h>
#include <ski_demo.h>
#include <ski_falls.h>
#include <ski_link.h>
#include <ski_plan_engine.h>
#include <stick_shaper.h>

#include "voice_clips.h"

using namespace ski_cfg;
using namespace ski_ctl;

// ---------------------------------------------------------------------
// Non-blocking Audio Cue Queue (tones + embedded Flash WAV clips)
// ---------------------------------------------------------------------
class SpeakerCue {
 public:
  void begin() {
    if (!kSpeakerEnabled) return;
    M5.Speaker.setVolume(kSpeakerVolume);
  }

  bool isBusy() const {
    return tone_head_ < tone_tail_ || wav_head_ < wav_tail_ || M5.Speaker.isPlaying();
  }

  void stop() {
    tone_head_ = tone_tail_ = 0;
    wav_head_ = wav_tail_ = 0;
    M5.Speaker.stop();
  }

  void playVoice(const char* clip1, const char* clip2 = nullptr) {
    if (!kSpeakerEnabled || !clip1) return;
    stop();
    M5.Speaker.setVolume(kSpeakerVolume);
    const voice::Clip* c1 = voice::find(clip1);
    const voice::Clip* c2 = clip2 ? voice::find(clip2) : nullptr;
    if (c1) {
      wav_queue_[wav_tail_++] = c1;
      if (c2) wav_queue_[wav_tail_++] = c2;
      startNextWav();
    } else {
      playConnectedChime(millis());
    }
  }

  void playConnectedChime(uint32_t now) {
    const ToneStep steps[] = {{2200, 90, 40}, {3100, 120, 0}};
    scheduleTones(now, steps, 2);
  }

  void playDisconnectAlarm(uint32_t now) {
    const ToneStep steps[] = {
        {3400, 200, 40}, {2600, 200, 40}, {3400, 200, 40}, {2600, 200, 40},
        {3400, 200, 40}, {2600, 200, 40}, {3400, 200, 40}, {2600, 200, 40},
    };
    scheduleTones(now, steps, 8, /*alarm=*/true);
  }

  void playDisconnectWarble(uint32_t now) {
    const ToneStep steps[] = {{3400, 80, 20}, {2600, 80, 0}};
    scheduleTones(now, steps, 2, /*alarm=*/true);
  }

  void playMuteAck(uint32_t now) {
    const ToneStep steps[] = {{1800, 70, 40}, {1200, 120, 0}};
    scheduleTones(now, steps, 2);  // also cuts off the siren that is playing
  }

  void playFallAlarm(uint32_t now) {
    const ToneStep steps[] = {
        {3000, 100, 30}, {2200, 100, 30}, {3000, 100, 30}, {2200, 100, 30},
        {3000, 100, 30}, {2200, 100, 30}, {3000, 100, 30}, {2200, 100, 30},
        {3000, 100, 30}, {2200, 100, 30}, {3000, 100, 30}, {2200, 100, 30},
    };
    scheduleTones(now, steps, 12, /*alarm=*/true);
  }

  void playLowBattery(uint32_t now) {
    const ToneStep steps[] = {{2400, 150, 80}, {1900, 150, 80}, {1500, 250, 40}};
    scheduleTones(now, steps, 3, /*alarm=*/true);  // the battery_low voice clip below inherits this volume
    const voice::Clip* c = voice::find("battery_low");
    if (c) {
      wav_head_ = 0;
      wav_tail_ = 1;
      wav_queue_[0] = c;
    }
  }

  void playSleepPromptChime(uint32_t now) {
    const ToneStep steps[] = {{2000, 70, 40}, {2600, 70, 40}, {2000, 80, 0}};
    scheduleTones(now, steps, 3);
  }

  void playSleepChime(uint32_t now) {
    const ToneStep steps[] = {{2600, 80, 40}, {1800, 110, 0}};
    scheduleTones(now, steps, 2);
  }

  void playWakeTick(uint32_t now) {
    const ToneStep steps[] = {{3000, 60, 0}};
    scheduleTones(now, steps, 1);
  }

  void playNoLinkBonk(uint32_t now) {
    const ToneStep steps[] = {{450, 140, 80}, {450, 180, 0}};
    scheduleTones(now, steps, 2);
  }

  void playLatchBeep(uint32_t now) {
    const ToneStep steps[] = {{2000, 80, 0}};
    scheduleTones(now, steps, 1);
  }

  void playResetBeep(uint32_t now) {
    const ToneStep steps[] = {{1200, 80, 0}};
    scheduleTones(now, steps, 1);
  }

  void playResetRefused(uint32_t now) {
    const ToneStep steps[] = {{300, 300, 0}};
    scheduleTones(now, steps, 1);
  }

  void playInputFaultBeep(uint32_t now) {
    const ToneStep steps[] = {{440, 100, 0}};
    scheduleTones(now, steps, 1);
  }

  void poll(uint32_t now) {
    if (!kSpeakerEnabled) return;
    if (tone_head_ < tone_tail_) {
      if (static_cast<int32_t>(now - tone_queue_[tone_head_].at_ms) >= 0) {
        const QueuedTone t = tone_queue_[tone_head_++];
        M5.Speaker.tone(t.freq, t.dur_ms);
      }
      return;
    }
    if (wav_head_ < wav_tail_ && !M5.Speaker.isPlaying()) {
      startNextWav();
    }
  }

 private:
  struct ToneStep {
    uint16_t freq;
    uint16_t dur_ms;
    uint16_t gap_ms;
  };
  struct QueuedTone {
    uint32_t at_ms;
    uint16_t freq;
    uint16_t dur_ms;
  };

  // Alarms and the low-battery cue play at kAlarmVolume (200); every other cue resets to the normal kSpeakerVolume.
  void scheduleTones(uint32_t now, const ToneStep* steps, size_t count, bool alarm = false) {
    if (!kSpeakerEnabled) return;
    stop();
    M5.Speaker.setVolume(alarm ? kAlarmVolume : kSpeakerVolume);
    uint32_t t = now;
    for (size_t i = 0; i < count && tone_tail_ < kMaxTones; ++i) {
      tone_queue_[tone_tail_++] = {t, steps[i].freq, steps[i].dur_ms};
      t += steps[i].dur_ms + steps[i].gap_ms;
    }
  }

  void startNextWav() {
    if (wav_head_ >= wav_tail_) return;
    const voice::Clip* c = wav_queue_[wav_head_++];
    if (c) M5.Speaker.playWav(c->data, c->len);
  }

  static constexpr size_t kMaxTones = 16;
  static constexpr size_t kMaxWavs = 4;
  QueuedTone tone_queue_[kMaxTones] = {};
  size_t tone_head_ = 0, tone_tail_ = 0;
  const voice::Clip* wav_queue_[kMaxWavs] = {};
  size_t wav_head_ = 0, wav_tail_ = 0;
};

// ---------------------------------------------------------------------
// Globals & Hardware Instances
// ---------------------------------------------------------------------
constexpr uint32_t kStickPeriodMs = 5;        // 200 Hz stick poll (STOP-4)
constexpr uint32_t kImuPeriodMs = 20;         // 50 Hz IMU poll for fall detection
constexpr uint32_t kWiringCheckMs = 500;      // Dual Button open-wire check interval
constexpr uint32_t kDrawMs = 80;              // Display sprite refresh (~12.5 Hz when screen is on)
constexpr uint32_t kStatsMs = 10000;          // Serial STATS interval
constexpr uint32_t kPairingHintMs = 5000;     // Serial PAIRING hint repeat while unpaired
constexpr int kDrawStrips = 4;                // Strip push keeps loop < 10 ms

ski::Link radio;
JoystickHat joy;
StickShaper shaper;
DualButton buttons;
Preferences prefs;
M5Canvas canvas(&M5.Display);
SpeakerCue speaker;

PlanEngine engine;
FallAlarm fallAlarm(kFallOff);
BatteryMonitor battMon(kBatteryLowPercent, kBatteryCriticalPercent, kBatteryWarnRepeatMs,
                       kBatteryCriticalRepeatMs, kBatterySmoothingMs);

// Input & radio state
bool joyOk = false;
int8_t rawJoyX = 0, rawJoyY = 0;
bool stickClick = false;
bool lineLow[2] = {}, lineOpen[2] = {};
uint32_t lastWiringCheckMs[2] = {};

uint16_t txSeq = 0;
uint8_t lastSentDuty[kMotorCount] = {};
uint8_t lastSentFlags = 0xFF;
uint8_t lastSentSleepSeq = 0, lastSentWakeSeq = 0, lastSentAlarmSeq = 0, lastSentResetSeq = 0;
uint32_t lastTxMs = 0;

bool haveStatus = false;
bool linkEstablished = false;
uint8_t rxStreak = 0;
uint32_t lastStatusMs = 0, rttMs = 0;
uint32_t radioStartMs = 0;
int8_t rssi = 0;
bool remoteLatched = false;

bool screenOn = true;
uint32_t screenOffAtMs = 0;
bool btnBDown = false;
bool btnBLongFired = false;
uint32_t btnBDownMs = 0;
bool wasConnected = false;
bool wasLinkLost = false;
bool wasFalling = false;
bool streamStick = false;

StepOutput latestOut;

// Learning walkthrough: started by holding the front M5 button at power-on, or by an extra-long
// hold of the skier's BOOT button. Ended by any guide control, the skier's BOOT long hold, or by
// finishing. See runDemo().
bool demoMode = false;
ski_ctl::DemoPlayer demo;
uint8_t demoPhase = 0;  // 0 = waiting (skier link + start delay), 1 = playing, 2 = finished
uint32_t demoStartAtMs = 0, demoFinishedMs = 0;
uint8_t demoLastIdx = 255;
bool demoWasPaused = false;
bool demoArmed = false;  // guide controls seen released, so a press now means "exit"
bool ignoreBReleaseUntilUp = false;
uint8_t prevStatusFlags = 0;
uint32_t lastGuideActivityMs = 0;

// ---------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------
// Requires 2 consecutive status frames within kLinkTimeoutMs to declare link up (prevents
// fringe-range 1-packet chatter from repeatedly tripping reconnect chimes and sirens).
bool linkUp(uint32_t now) {
  if (haveStatus && (ski::elapsedMs(now, lastStatusMs) <= static_cast<int32_t>(ski::kLinkTimeoutMs))) {
    return linkEstablished;
  }
  linkEstablished = false;
  rxStreak = 0;
  return false;
}

bool buttonsFault() {
  return lineOpen[DualButton::kRed] || lineOpen[DualButton::kBlue];
}

void setScreenAwake(bool awake) {
  screenOn = awake;
  if (awake) {
    M5.Display.wakeup();
    M5.Display.setBrightness(200);
  } else {
    M5.Display.setBrightness(0);
    M5.Display.sleep();
  }
}

void loadSettings(EngineConfig& cfg) {
  if (!prefs.begin("ski", true)) return;
  uint8_t v;
  v = prefs.getUChar("steer", cfg.steer_mode);
  if (v >= 1 && v <= kNumSteerModes) cfg.steer_mode = v;
  v = prefs.getUChar("stopbtn", cfg.stop_button);
  if (v >= 1 && v <= kNumStopButtons) cfg.stop_button = v;
  v = prefs.getUChar("estop", cfg.estop_mode);
  if (v >= 1 && v <= kNumEstopModes) cfg.estop_mode = v;
  v = prefs.getUChar("speed", cfg.speed_mode);
  if (v >= 1 && v <= kNumSpeedModes) cfg.speed_mode = v;
  v = prefs.getUChar("fall", cfg.fall_mode);
  if (v >= 1 && v <= kNumFallModes) cfg.fall_mode = v;
  prefs.end();
}

void saveSettings() {
  if (!prefs.begin("ski", false)) return;
  prefs.putUChar("steer", engine.steerMode());
  prefs.putUChar("stopbtn", engine.stopButton());
  prefs.putUChar("estop", engine.estopMode());
  prefs.putUChar("speed", engine.speedMode());
  prefs.putUChar("fall", engine.fallMode());
  prefs.end();
}

void speakSetupStep(uint8_t step, bool includeHeader) {
  char valName[24];
  const char* hdr = nullptr;
  switch (step) {
    case 1:
      hdr = "setup_steer";
      snprintf(valName, sizeof(valName), "steer_%u", engine.draftSteer());
      break;
    case 2:
      hdr = "setup_stop";
      snprintf(valName, sizeof(valName), "stop_%u", engine.draftStop());
      break;
    case 3:
      hdr = "setup_back_estop";
      snprintf(valName, sizeof(valName), "back_estop_%u", engine.draftEstop());
      break;
    case 4:
      hdr = "setup_speed";
      snprintf(valName, sizeof(valName), "speed_%u", engine.draftSpeed());
      break;
    default:
      hdr = "setup_fall";
      snprintf(valName, sizeof(valName), "fall_%u", engine.draftFall());
      break;
  }
  if (includeHeader) {
    speaker.playVoice(hdr, valName);
  } else {
    speaker.playVoice(valName);
  }
}

void printPairingLine() {
  uint8_t mac[6];
  ski::Link::ownMac(mac);
  Serial.printf("PAIRING: copy into firmware/libraries/SkiLink/src/ski_pairing.h:\n"
                "  constexpr uint8_t kGuideMac[6] = %s;\n",
                ski::Link::macToInitializer(mac).c_str());
}

// ---------------------------------------------------------------------
// Hardware Polling
// ---------------------------------------------------------------------
void readStick(uint32_t now) {
  int8_t x = 0, y = 0;
  bool click = false;
  const bool ok = joy.read(x, y, click) || (joy.present() && joy.read(x, y, click));
  if (ok != joyOk) {
    Serial.println(ok ? "Stick back" : "Stick FAULT: JoyStick Hat not answering");
  }
  joyOk = ok;
  if (ok) {
    rawJoyX = x;
    rawJoyY = y;
    stickClick = click;
    shaper.update(x, y);
  } else {
    rawJoyX = rawJoyY = 0;
    stickClick = false;
  }

  static uint8_t streamDiv = 0;
  if (streamStick && ++streamDiv >= 4) {  // 50 Hz
    streamDiv = 0;
    Serial.printf("STICK t=%lu x=%4d y=%4d sx=%+0.2f sy=%+0.2f click=%d ok=%d\n",
                  (unsigned long)now, rawJoyX, rawJoyY, shaper.x(), shaper.y(), stickClick ? 1 : 0,
                  joyOk ? 1 : 0);
  }
}

void readButtons(uint32_t now) {
  for (int i = 0; i < 2; ++i) {
    const auto b = static_cast<DualButton::Button>(i);
    const bool low = buttons.pressed(b);
    if (low && (!lineLow[i] || now - lastWiringCheckMs[i] >= kWiringCheckMs)) {
      lastWiringCheckMs[i] = now;
      const bool open = (buttons.check(b) == DualButton::Wiring::kOpen);
      if (open != lineOpen[i]) {
        Serial.printf("%s button %s\n", i == DualButton::kRed ? "Red" : "Blue",
                      open ? "UNPLUGGED: both buttons ignored" : "back");
      }
      lineOpen[i] = open;
    } else if (!low && lineOpen[i]) {
      Serial.printf("%s button back\n", i == DualButton::kRed ? "Red" : "Blue");
      lineOpen[i] = false;
    }
    lineLow[i] = low;
  }
}

void sendMotorFrame(uint32_t now, const uint8_t duty[kMotorCount], bool force) {
  uint8_t flags = 0;
  if (engine.isSleeping()) flags |= ski::kMotorFlagSleeping;
  if (engine.isLatched()) flags |= ski::kMotorFlagLatched;
  if (!joyOk || buttonsFault()) flags |= ski::kMotorFlagInputFault;
  if (engine.isLatchedEstopMode()) flags |= ski::kMotorFlagLatchEnabled;
  if (demoMode) flags |= ski::kMotorFlagDemo;

  const uint8_t sl_seq = engine.sleepSeq();
  const uint8_t wk_seq = engine.wakeSeq();
  const uint8_t al_seq = engine.alarmSeq();
  const uint8_t rs_seq = engine.resetSeq();

  const bool changed = force || (flags != lastSentFlags) ||
                       (memcmp(duty, lastSentDuty, kMotorCount) != 0) ||
                       (sl_seq != lastSentSleepSeq) || (wk_seq != lastSentWakeSeq) ||
                       (al_seq != lastSentAlarmSeq) || (rs_seq != lastSentResetSeq);

  bool anyMotorOn = false;
  for (uint8_t i = 0; i < kMotorCount; ++i) {
    if (duty[i] > 0) {
      anyMotorOn = true;
      break;
    }
  }
  const uint32_t period = engine.isSleeping() ? kSleepResendMs
                          : anyMotorOn        ? ski::kStatePeriodMs
                                              : ski::kIdleStatePeriodMs;
  if (!changed && (now - lastTxMs < period)) return;

  ski::MotorFrame f = {};
  f.hdr = ski::makeHeader(ski::kMsgMotors, flags);
  f.seq = txSeq++;
  memcpy(f.duty, duty, kMotorCount);
  f.freq = kVibraFreqIndex;
  f.sleep_seq = sl_seq;
  f.wake_seq = wk_seq;
  f.alarm_seq = al_seq;
  f.reset_seq = rs_seq;
  f.guide_ms = now;

  radio.send(&f, sizeof(f));
  memcpy(lastSentDuty, duty, kMotorCount);
  lastSentFlags = flags;
  lastSentSleepSeq = sl_seq;
  lastSentWakeSeq = wk_seq;
  lastSentAlarmSeq = al_seq;
  lastSentResetSeq = rs_seq;
  lastTxMs = now;
}

// True while the guide is touching any control (stick off-centre, click, Blue/Red, front, side B).
bool guideControlActive() {
  return fabsf(shaper.x()) > 0.3f || fabsf(shaper.y()) > 0.3f || stickClick ||
         lineLow[DualButton::kRed] || lineLow[DualButton::kBlue] || M5.BtnA.isPressed() ||
         M5.BtnB.isPressed();
}

void startDemo(uint32_t now) {
  if (engine.isSleeping()) engine.forceWake(now);
  engine.resetIdle(now);
  demo = ski_ctl::DemoPlayer();
  demoMode = true;
  demoPhase = 0;
  demoStartAtMs = now + 1200;  // let any skier-side acknowledgement cue finish first
  demoLastIdx = 255;
  demoWasPaused = false;
  demoArmed = false;
  setScreenAwake(true);
  screenOffAtMs = now + kScreenTimeoutMs;
  Serial.println("DEMO: started");
}

void exitDemo(uint32_t now) {
  demoMode = false;
  if (engine.isSleeping()) engine.forceWake(now);
  engine.resetIdle(now);
  const uint8_t off[kMotorCount] = {};
  sendMotorFrame(now, off, true);  // flags drop the demo bit, so the skier gets its own buttons back
  screenOffAtMs = now + kScreenTimeoutMs;
  if (M5.BtnB.isPressed()) ignoreBReleaseUntilUp = true;  // don't let the B release open Setup
  speaker.playWakeTick(now);
  Serial.println("DEMO: ended");
}

void handleRx(uint32_t now) {
  ski::RxPacket p;
  while (radio.receive(p)) {
    ski::StatusFrame s;
    if (!ski::parseFrame(p.data, p.len, ski::kMsgStatus, s)) continue;

    if (!radio.hasPeer()) {
      radio.setPeer(p.src);
      Serial.printf("Learned skier MAC %s. For fixed pairing put this in ski_pairing.h:\n"
                    "  constexpr uint8_t kSkierMac[6] = %s;\n",
                    ski::Link::macToString(p.src).c_str(),
                    ski::Link::macToInitializer(p.src).c_str());
    }

    const int32_t rtt = ski::elapsedMs(p.rx_ms, s.echo_guide_ms);
    rttMs = (rtt > 0) ? static_cast<uint32_t>(rtt) : 0;
    rssi = p.rssi;
    if (haveStatus &&
        ski::elapsedMs(p.rx_ms, lastStatusMs) <= static_cast<int32_t>(ski::kLinkTimeoutMs)) {
      if (rxStreak < 2) rxStreak++;
    } else {
      rxStreak = 1;
    }
    haveStatus = true;
    lastStatusMs = p.rx_ms;
    if (rxStreak >= 2) linkEstablished = true;
    remoteLatched = (s.hdr.flags & ski::kStatusLatched) != 0;

    // Skier BOOT demo requests (edges, so a request held for a few frames acts once)
    const uint8_t newFlags = s.hdr.flags & static_cast<uint8_t>(~prevStatusFlags);
    prevStatusFlags = s.hdr.flags;
    if ((newFlags & ski::kStatusDemoToggle) && kSkierDemoEnabled) {
      if (demoMode) {
        exitDemo(now);
      } else if (!engine.isInSetup() &&
                 ski::elapsedMs(now, lastGuideActivityMs) >= static_cast<int32_t>(kDemoMinIdleMs)) {
        startDemo(now);
      } else {
        Serial.println("DEMO request from skier ignored (guide busy)");
        speaker.playResetRefused(now);
      }
    }
    if ((newFlags & ski::kStatusDemoNext) && demoMode && demoPhase == 1) demo.next(now);

    // Skier pressed BOOT to silence the 5 s latched E-Stop buzz (latch stays set until guide resets)
    if ((s.hdr.flags & ski::kStatusAlarmSilenced) && engine.silenceLatchedAlarm()) {
      Serial.println("SKIER BOOT -> SILENCED ALARM (still latched until 1 s Stop hold)");
      const uint8_t off[kMotorCount] = {};
      sendMotorFrame(now, off, true);
    }

    // Handle skier BOOT long-press Sleep / Wake requests
    if (!engine.isInSetup()) {
      if ((s.hdr.flags & ski::kStatusSkierSleepReq) && !engine.isSleeping()) {
        if (engine.setRemoteSleep(true, now)) {
          Serial.println("SKIER BOOT -> SLEEP");
          speaker.playSleepChime(now);
          if (screenOn && !kScreenAlwaysOn) setScreenAwake(false);
          const uint8_t off[kMotorCount] = {};
          sendMotorFrame(now, off, true);
        }
      } else if ((s.hdr.flags & ski::kStatusSkierWakeReq) && engine.isSleeping()) {
        if (engine.setRemoteSleep(false, now)) {
          Serial.println("SKIER BOOT -> WAKE");
          speaker.playWakeTick(now);
          const uint8_t off[kMotorCount] = {};
          sendMotorFrame(now, off, true);
        }
      }
    }
  }
}

// ---------------------------------------------------------------------
// Display Rendering (Portrait 135x240, pushed in 4 non-blocking strips)
// ---------------------------------------------------------------------
uint16_t motorColor565(uint8_t duty) {
  if (duty == 0) return canvas.color565(32, 32, 32);
  const uint8_t r = static_cast<uint8_t>(32 + (223 * duty) / 15);
  const uint8_t g = static_cast<uint8_t>(32 - (16 * duty) / 15);
  return canvas.color565(r, g, 16);
}

void renderSetup() {
  canvas.fillSprite(canvas.color565(10, 16, 36));
  canvas.fillRect(0, 0, 135, 26, canvas.color565(30, 58, 138));
  canvas.setFont(&fonts::Font2);
  canvas.setTextColor(TFT_WHITE);

  const uint8_t step = engine.setupStep();
  const char* titles[6] = {
      "", "SETUP 1/5: STEER", "SETUP 2/5: STOP", "SETUP 3/5: ESTOP",
      "SETUP 4/5: SPEED", "SETUP 5/5: FALL"};
  canvas.drawString(titles[step], 4, 5);

  int y = 34;
  if (step == 1) {
    y = 32;
    for (uint8_t i = 1; i <= kNumSteerModes; ++i) {
      const bool sel = (i == engine.draftSteer());
      canvas.setTextColor(sel ? TFT_GREEN : TFT_LIGHTGREY);
      canvas.setCursor(6, y);
      canvas.printf("%s%s", sel ? "> " : "  ", steerLabel(i));
      y += 22;
    }
    canvas.setTextColor(TFT_CYAN);
    if (engine.draftSteer() == 1) {
      canvas.drawString("3-tap hop d14-15", 6, 152);
      canvas.drawString("L-L-R -> R-R-R", 6, 170);
    } else if (engine.draftSteer() == 2) {
      canvas.drawString("Overlap swipe", 6, 152);
      canvas.drawString("L->R / R->L d14-15", 6, 170);
    } else if (engine.draftSteer() == 3) {
      canvas.drawString("L/R wrists d15", 6, 152);
      canvas.drawString("E-Stop = both arms", 6, 170);
    } else if (engine.draftSteer() == 4) {
      canvas.drawString("Steady phantom", 6, 152);
      canvas.drawString("Power-law d10-15", 6, 170);
    } else {
      canvas.drawString("Dynamic pan 1Hz", 6, 152);
      canvas.drawString("100ms rock L<->R", 6, 170);
    }
  } else if (step == 2) {
    for (uint8_t i = 1; i <= kNumStopButtons; ++i) {
      const bool sel = (i == engine.draftStop());
      canvas.setTextColor(sel ? TFT_GREEN : TFT_LIGHTGREY);
      canvas.setCursor(6, y);
      canvas.printf("%s%s", sel ? "> " : "  ", stopBtnLabel(i));
      y += 22;
    }
    canvas.setTextColor(TFT_YELLOW);
    if (engine.draftStop() == 1) {
      canvas.drawString("Stop: StickClk", 6, 100);
      canvas.drawString("2xClk: Chk/Slp", 6, 118);
      canvas.drawString("E-Stop: FrontM5", 6, 136);
      canvas.drawString("Blue=Fst Red=Slw", 6, 154);
    } else {
      canvas.drawString("Stop: FrontM5", 6, 100);
      canvas.drawString("2xM5: Chk/Slp", 6, 118);
      canvas.drawString("E-Stop: StickClk", 6, 136);
      canvas.drawString("Blue=Fst Red=Slw", 6, 154);
    }
  } else if (step == 3) {
    for (uint8_t i = 1; i <= kNumEstopModes; ++i) {
      const bool sel = (i == engine.draftEstop());
      canvas.setTextColor(sel ? TFT_GREEN : TFT_LIGHTGREY);
      canvas.setCursor(6, y);
      canvas.printf("%s%s", sel ? "> " : "  ", estopModeLabel(i));
      y += 22;
    }
    canvas.setTextColor(TFT_YELLOW);
    if (engine.draftEstop() == 1) {
      canvas.drawString("Hold to E-Stop +", 6, 120);
      canvas.drawString("Blue+Red squeeze", 6, 138);
    } else if (engine.draftEstop() == 2) {
      canvas.drawString("Hold E-Stop only;", 6, 120);
      canvas.drawString("Blue+Red = Slow", 6, 138);
    } else {
      canvas.drawString("5s all-mtr latch", 6, 120);
      canvas.drawString("Hold Stop 1s rst", 6, 138);
    }
  } else if (step == 4) {
    for (uint8_t i = 1; i <= kNumSpeedModes; ++i) {
      const bool sel = (i == engine.draftSpeed());
      canvas.setTextColor(sel ? TFT_GREEN : TFT_LIGHTGREY);
      canvas.setCursor(6, y);
      canvas.printf("%s%s", sel ? "> " : "  ", speedModeLabel(i));
      y += 22;
    }
    canvas.setTextColor(TFT_YELLOW);
    if (engine.draftSpeed() == 1) {
      canvas.drawString("Fast: weak d10", 6, 134);
      canvas.drawString("Slow: strong d15", 6, 152);
    } else if (engine.draftSpeed() == 2) {
      canvas.drawString("Fast: Elb->Wrst", 6, 134);
      canvas.drawString("Slow: Wrst->Elb", 6, 152);
    } else if (engine.draftSpeed() == 3) {
      canvas.drawString("Fast: d0 -> d15", 6, 134);
      canvas.drawString("Slow: d15 -> d0", 6, 152);
    } else {
      canvas.drawString("Fast: speed-up", 6, 134);
      canvas.drawString("Slow: slow-down", 6, 152);
    }
  } else {
    for (uint8_t i = 1; i <= kNumFallModes; ++i) {
      const bool sel = (i == engine.draftFall());
      canvas.setTextColor(sel ? TFT_GREEN : TFT_LIGHTGREY);
      canvas.setCursor(6, y);
      canvas.printf("%s%s", sel ? "> " : "  ", fallModeLabel(i));
      y += 22;
    }
  }

  canvas.fillRect(0, 196, 135, 44, canvas.color565(22, 33, 62));
  canvas.setTextColor(TFT_WHITE);
  canvas.drawString("U/D:Pick L/R:Tab", 4, 202);
  canvas.drawString("Side B: Save/Exit", 4, 220);
}

void renderNormal(uint32_t now, bool connected) {
  const bool latched = engine.isLatched();
  canvas.fillSprite(latched ? canvas.color565(80, 0, 0) : TFT_BLACK);

  // Top status bar
  uint16_t barColor = engine.isSleeping() ? canvas.color565(30, 30, 110)
                      : connected         ? canvas.color565(0, 90, 0)
                                          : canvas.color565(120, 0, 0);
  canvas.fillRect(0, 0, 135, 34, barColor);
  canvas.setFont(&fonts::Font2);
  canvas.setTextColor(TFT_WHITE);
  canvas.setCursor(4, 1);
  if (engine.isSleeping()) {
    canvas.printf("%s SLEEP", steerLabel(engine.steerMode()));
  } else if (connected) {
    canvas.printf("%s %ddBm", steerLabel(engine.steerMode()), rssi);
  } else {
    canvas.printf("%s NO LNK", steerLabel(engine.steerMode()));
  }
  canvas.setCursor(4, 17);
  canvas.setTextColor(canvas.color565(180, 220, 255));
  const char* spTag = (engine.speedMode() == 4) ? "PLS"
                      : (engine.speedMode() == 3) ? "RMP"
                      : (engine.speedMode() == 2) ? "SWP"
                                                  : "H/L";
  const char* esTag = (engine.estopMode() == 3) ? "LTC"
                      : (engine.estopMode() == 2) ? "MOM"
                                                  : "+BK";
  canvas.printf("%s %s %lums", spTag, esTag, (unsigned long)(connected ? rttMs : 0));

  // Skier body diagram (viewed from behind)
  const uint16_t outline = canvas.color565(90, 90, 90);
  canvas.drawCircle(67, 50, 13, outline);
  canvas.drawRoundRect(28, 67, 79, 98, 10, outline);
  canvas.drawLine(28, 73, 12, 136, outline);
  canvas.drawLine(106, 73, 122, 136, outline);

  static constexpr int kMotorXY[kMotorCount][2] = {
      {42, 95}, {92, 95}, {14, 122}, {14, 148}, {120, 148}};
  const bool showAllAlert = latestOut.hasLabel("LINK LOST!");
  for (uint8_t i = 0; i < kMotorCount; ++i) {
    if (i == kLeftArm2 && !kHasLeftArm2) continue;
    const uint8_t d = showAllAlert ? kDutyStrong : latestOut.duty[i];
    canvas.fillCircle(kMotorXY[i][0], kMotorXY[i][1], 10, motorColor565(d));
    canvas.drawCircle(kMotorXY[i][0], kMotorXY[i][1], 10, outline);
  }

  // Bottom cue labels
  canvas.setFont(&fonts::Font2);
  canvas.setTextColor(TFT_WHITE);
  int y = 174;
  for (uint8_t i = 0; i < latestOut.label_count; ++i) {
    if (latestOut.labels[i]) {
      canvas.drawString(latestOut.labels[i], 4, y);
      y += 20;
    }
  }
  if (latched) {
    canvas.setTextColor(TFT_YELLOW);
    canvas.drawString("Hold Stop 1s rst", 4, 220);
  }
  (void)now;
}

// ---------------------------------------------------------------------
// Learning Walkthrough: plays every signal the skier can receive, in order
// ---------------------------------------------------------------------
// Start: hold the FRONT M5 button while powering the guide on, or hold the skier's BOOT ~5 s.
// Needs the skier unit powered and linked. Skier BOOT tap = next cue, BOOT hold = exit. ANY guide
// control (stick, click, Blue, Red, front, side B) ends the demo at once, so E-Stop and steering
// are never locked out by a demo started by mistake. Patterns come from the normal engine with
// your saved Setup choices.
void drawDemoMotors(const uint8_t duty[kMotorCount]) {
  const uint16_t outline = canvas.color565(90, 90, 90);
  canvas.drawCircle(67, 120, 13, outline);
  canvas.drawRoundRect(28, 137, 79, 80, 10, outline);
  canvas.drawLine(28, 143, 12, 190, outline);
  canvas.drawLine(106, 143, 122, 190, outline);
  static constexpr int kXY[kMotorCount][2] = {{42, 165}, {92, 165}, {14, 185}, {14, 205}, {120, 205}};
  for (uint8_t i = 0; i < kMotorCount; ++i) {
    if (i == kLeftArm2 && !kHasLeftArm2) continue;
    canvas.fillCircle(kXY[i][0], kXY[i][1], 9, motorColor565(duty[i]));
    canvas.drawCircle(kXY[i][0], kXY[i][1], 9, outline);
  }
}

void renderDemo(const char* head, const char* title, const char* note, const uint8_t duty[kMotorCount]) {
  canvas.fillSprite(TFT_BLACK);
  canvas.fillRect(0, 0, 135, 20, canvas.color565(90, 60, 0));
  canvas.setFont(&fonts::Font2);
  canvas.setTextColor(TFT_WHITE);
  canvas.setCursor(4, 2);
  canvas.print(head);
  canvas.setTextColor(TFT_YELLOW);
  canvas.setCursor(4, 28);
  canvas.setTextWrap(true);
  canvas.print(title);
  canvas.setTextColor(canvas.color565(180, 220, 255));
  canvas.setCursor(4, 64);
  canvas.print(note);
  drawDemoMotors(duty);
  canvas.setTextColor(canvas.color565(140, 140, 140));
  canvas.drawString("Skier BOOT: tap=next", 4, 212);
  canvas.drawString("hold=exit  any key=exit", 4, 226);
}

void runDemo(uint32_t now) {
  static int strip = -1;
  static uint32_t lastDraw = 0;
  const uint8_t off[kMotorCount] = {};
  uint8_t duty[kMotorCount] = {};
  const char* head = "DEMO";
  const char* title = "";
  const char* note = "";

  // Any real guide control ends the demo (after they have all been seen released once).
  const bool touched = guideControlActive();
  if (!demoArmed) {
    if (!touched) demoArmed = true;
  } else if (touched) {
    Serial.println("DEMO: guide control pressed -> exit");
    exitDemo(now);
    return;
  }

  if (demoPhase == 0) {
    title = "Starting...";
    note = "Waiting for skier link";
    sendMotorFrame(now, off, false);
    if (linkUp(now) && ski::elapsedMs(now, demoStartAtMs) >= 0) {
      demo.begin(now);
      demoPhase = 1;
      Serial.println("DEMO: playing");
    }
  } else if (demoPhase == 1) {
    demo.tick(now);
    if (demo.done()) {
      demoPhase = 2;
      demoFinishedMs = now;
      Serial.println("DEMO: complete");
    } else {
      const ski_ctl::DemoSegment& seg = demo.segment();
      title = seg.title;
      note = seg.note;
      static char headBuf[24];
      snprintf(headBuf, sizeof(headBuf), "DEMO %u/%u", static_cast<unsigned>(demo.index() + 1),
               static_cast<unsigned>(ski_ctl::kDemoSegmentCount));
      head = headBuf;
      if (demo.index() != demoLastIdx) {
        demoLastIdx = demo.index();
        Serial.printf("DEMO %u/%u: %s - %s\n", static_cast<unsigned>(demoLastIdx + 1),
                      static_cast<unsigned>(ski_ctl::kDemoSegmentCount), seg.title, seg.note);
        speaker.playWakeTick(now);  // tick marks the start of each cue
      }

      ski_ctl::DemoEvent ev;
      bool force = false;
      if (demo.takeEvent(ev)) {
        force = true;
        if (ev == ski_ctl::DemoEvent::kLowBattery) engine.triggerLowBatteryHaptic(now);
        if (ev == ski_ctl::DemoEvent::kSleep) engine.forceSleep(now);
        if (ev == ski_ctl::DemoEvent::kWake) engine.forceWake(now);
      }

      const StepOutput out = engine.step(demo.input(now, engine.stopButton()));
      memcpy(duty, out.duty, kMotorCount);
      if (demo.fallActive(now)) {
        for (uint8_t i = 0; i < kMotorCount; ++i) {
          if (i == kLeftArm2 && !kHasLeftArm2) continue;
          duty[i] = kDutyStrong;
        }
      }
      latestOut = out;

      const bool paused = demo.txPaused(now);
      if (!paused) sendMotorFrame(now, duty, force || demoWasPaused);  // paused = silence, so the skier's own watchdog fires
      demoWasPaused = paused;
      if (paused) memset(duty, 0, sizeof(duty));
    }
  } else {
    title = "Demo complete";
    note = "Back to normal";
    sendMotorFrame(now, off, false);
    if (now - demoFinishedMs >= 2000) {
      exitDemo(now);
      return;
    }
  }

  if (strip < 0 && now - lastDraw >= kDrawMs * 2) {
    lastDraw = now;
    renderDemo(head, title, note, duty);
    strip = 0;
  }
  if (strip >= 0) {
    const int h = (canvas.height() + kDrawStrips - 1) / kDrawStrips;
    M5.Display.setClipRect(0, strip * h, canvas.width(), h);
    canvas.pushSprite(0, 0);
    M5.Display.clearClipRect();
    if (++strip == kDrawStrips) strip = -1;
  } else {
    delay(2);
  }
}

// ---------------------------------------------------------------------
// Power button (handled by the M5PM1 power chip): boot / power-off / program-mode sounds
// ---------------------------------------------------------------------
namespace pwrbtn {

constexpr uint8_t kPmicAddr = 0x6E;
constexpr uint8_t kRegIrqButton = 0x42;  // bit 2 = double click, write 0 to clear
constexpr uint8_t kRegStatus = 0x48;     // bit 0 = button is down
constexpr uint8_t kRegConfig1 = 0x49;    // bit 0 = disable the chip's single-click reset
constexpr uint8_t kRegConfig2 = 0x4A;    // bit 0 = disable the chip's own double-click power-off
constexpr uint32_t kI2cHz = 100000;

bool owned = false;               // firmware handles the power button
volatile bool taken = false;      // chip's own single-click reset + double-click off are disabled
volatile uint32_t lastLoopMs = 0; // 0 until loop() is running

// While taken, a single click does nothing (no accidental reboot mid-run) and a double click is ours.
bool take() {
  taken = M5.In_I2C.bitOn(kPmicAddr, kRegConfig2, 0x01, kI2cHz) &&
          M5.In_I2C.bitOn(kPmicAddr, kRegConfig1, 0x01, kI2cHz);
  return taken;
}

void release() {
  const bool a = M5.In_I2C.bitOff(kPmicAddr, kRegConfig1, 0x01, kI2cHz);
  const bool b = M5.In_I2C.bitOff(kPmicAddr, kRegConfig2, 0x01, kI2cHz);
  taken = !(a && b);
}

// If loop() hangs, give the button back to the chip so the guide can still be restarted or turned off.
void hangGuard(void*) {
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(500));
    const uint32_t last = lastLoopMs;
    if (taken && last != 0 && static_cast<int32_t>(millis() - last) > 3000) release();
  }
}

// Blocking: only used at boot and on the way to power-off.
void playTune(const uint16_t* notes, size_t count, uint8_t volume) {
  if (!kSpeakerEnabled) return;
  speaker.stop();
  M5.Speaker.setVolume(volume);
  for (size_t i = 0; i < count; ++i) {
    M5.Speaker.tone(notes[i], 130);
    delay(160);
  }
  M5.Speaker.setVolume(kSpeakerVolume);
}

void begin() {
  const uint16_t boot[] = {1300, 1750, 2300, 3100};
  playTune(boot, 4, kSpeakerVolume);
  if (!kPowerButtonSounds || M5.getBoard() != m5::board_t::board_M5StickS3) return;
  M5.In_I2C.writeRegister8(kPmicAddr, kRegIrqButton, 0x00, kI2cHz);  // drop clicks from before boot
  owned = take();
  if (owned) {
    xTaskCreate(hangGuard, "pwrguard", 3072, nullptr, 2, nullptr);
  } else {
    release();  // never leave it half taken
  }
  Serial.printf("Power button sounds %s\n", owned ? "on" : "unavailable (hardware power-off unchanged)");
}

void powerOff() {
  Serial.println("Power button double-click -> powering off");
  setScreenAwake(true);
  const uint16_t bye[] = {3100, 2300, 1750, 1300, 900};
  playTune(bye, 5, kAlarmVolume);
  release();  // the chip gets its normal button behavior back for the next power-on
  M5.Power.powerOff();
}

void poll(uint32_t now) {
  if (!owned) return;
  lastLoopMs = now ? now : 1;
  static uint32_t nextPoll = 0, downMs = 0, lastPressMs = 0, nextBeepMs = 0;
  static bool wasDown = false, havePress = false;
  if (static_cast<int32_t>(now - nextPoll) < 0) return;
  nextPoll = now + 20;

  bool doubleClick = false;
  const uint8_t irq = M5.In_I2C.readRegister8(kPmicAddr, kRegIrqButton, kI2cHz);
  if (irq != 0xFF && (irq & 0x07)) {
    M5.In_I2C.writeRegister8(kPmicAddr, kRegIrqButton, 0x00, kI2cHz);
    if (irq & 0x04) doubleClick = true;
  }

  const uint8_t status = M5.In_I2C.readRegister8(kPmicAddr, kRegStatus, kI2cHz);
  if (status == 0xFF) return;
  const bool down = status & 0x01;
  if (down && !wasDown) {
    if (havePress && now - lastPressMs <= kPowerDoubleClickMs) doubleClick = true;
    havePress = true;
    lastPressMs = now;
    downMs = now;
    nextBeepMs = now + kPowerHoldWarnMs;
  }
  wasDown = down;

  // A long hold is a request for program mode: let the chip behave normally, take over again after release.
  if (down && now - downMs >= kPowerHoldWarnMs) {
    if (taken) release();
  } else if (!down && !taken && now - downMs >= 1500) {
    take();
  }

  if (doubleClick) {
    powerOff();
    return;
  }
  if (down && static_cast<int32_t>(now - nextBeepMs) >= 0 && now - downMs >= kPowerHoldWarnMs) {
    nextBeepMs = now + 300;
    if (kSpeakerEnabled) {
      speaker.stop();
      M5.Speaker.setVolume(kAlarmVolume);
      M5.Speaker.tone(3800, 90);
    }
  }
}

}  // namespace pwrbtn

// ---------------------------------------------------------------------
// Setup & Main Loop
// ---------------------------------------------------------------------
void setup() {
  // 80 MHz is the official ESP32-S3 minimum for Wi-Fi/ESP-NOW and cuts CPU heat ~50-60%.
  setCpuFrequencyMhz(80);
  auto cfg = M5.config();
  cfg.serial_baudrate = 115200;
  cfg.pmic_button = !kPowerButtonSounds;  // pwrbtn:: reads the power button itself
  M5.begin(cfg);
#if ARDUINO_USB_CDC_ON_BOOT && ARDUINO_USB_MODE
  Serial.setTxTimeoutMs(0);  // never stall loop when running on battery
#endif
  M5.Power.setExtOutput(true);  // Grove 5 V powers Dual Button voltage divider
  M5.Display.setRotation(0);    // Portrait 135x240
  canvas.createSprite(M5.Display.width(), M5.Display.height());
  speaker.begin();
  delay(800);  // speaker & USB settle; keep hands off stick during boot centring
  M5.update();
  const bool demoAtBoot = M5.BtnA.isPressed();  // hold the front button at power-on for the learning walkthrough
  pwrbtn::begin();

  // Load persisted 5-step settings from NVS
  EngineConfig ecfg;
  loadSettings(ecfg);
  engine = PlanEngine(ecfg);
  fallAlarm.setMode(engine.fallMode());

  // JoyStick Hat with 32-sample boot centring + StickShaper (fullScale=100, deadZone=0.15)
  StickConfig sc;
  sc.invertX = kJoystickFlipX;
  sc.invertY = kJoystickFlipY;
  shaper = StickShaper(sc);

  joyOk = joy.begin(Wire, guide_pins::kHatSda, guide_pins::kHatScl);
  if (joyOk) {
    float sx = 0, sy = 0;
    int n = 0;
    for (int i = 0; i < 32; ++i) {
      int8_t x, y;
      bool p;
      if (joy.read(x, y, p)) {
        sx += x;
        sy += y;
        n++;
      }
      delay(10);
    }
    if (n && !shaper.setCenter(sx / n, sy / n)) {
      Serial.println("Stick centre rejected, using nominal");
    }
  } else {
    Serial.println("JoyStick Hat not found on Hat2-Bus (SDA G8, SCL G0)");
  }

  buttons.begin(guide_pins::kBtnRed, guide_pins::kBtnBlue);
  delay(20);

  uint8_t mac[6];
  ski::Link::ownMac(mac);
  Serial.printf("Merged Ski Guide Unit (M5StickS3). Guide MAC %s\n",
                ski::Link::macToString(mac).c_str());
  printPairingLine();
  if (!radio.begin(ski::kChannel, ski::kSkierMac)) Serial.println("ESP-NOW init failed!");
  radioStartMs = millis();
  Serial.printf("Peer: %s\n", radio.hasPeer() ? ski::Link::macToString(radio.peer()).c_str()
                                              : "auto-learning first skier that answers");

  setScreenAwake(true);
  screenOffAtMs = millis() + kScreenTimeoutMs;

  if (demoAtBoot) {
    Serial.println("DEMO MODE: learning walkthrough (front button was held at power-on)");
    startDemo(millis());
  }

  if (kWatchdogEnabled) {
    esp_task_wdt_config_t wdt_cfg = {};
    wdt_cfg.timeout_ms = kWatchdogTimeoutS * 1000;
    wdt_cfg.idle_core_mask = 0;
    wdt_cfg.trigger_panic = true;
    esp_task_wdt_reconfigure(&wdt_cfg);
    esp_task_wdt_add(nullptr);
  }
}

void loop() {
  static uint32_t nextStick = 0, nextImu = 0, nextBatt = 0;
  static uint32_t lastRender = 0, lastStats = 0, lastPairingHint = 0, lastFaultBeep = 0;
  static uint32_t maxPassUs = 0;
  static int strip = -1;

  if (kWatchdogEnabled) esp_task_wdt_reset();
  const uint32_t loopStartUs = micros();

  M5.update();
  const uint32_t now = millis();
  speaker.poll(now);
  pwrbtn::poll(now);  // before any early return, so power-off works in Setup and the demo too
  handleRx(now);
  radio.setLowPower(engine.isSleeping());

  // If the paired skier MAC isn't heard within 5 s of boot (e.g. spare XIAO swapped in on the slope),
  // fall back to open discovery and lock onto the first valid skier that answers.
  if (!haveStatus && radio.hasPeer() &&
      ski::elapsedMs(now, radioStartMs) >= static_cast<int32_t>(ski::kPairFallbackMs)) {
    Serial.println("Paired skier not heard after 5 s -> falling back to open discovery");
    radio.clearPeer();
  }

  if (now - lastStats >= kStatsMs) {
    lastStats = now;
    Serial.printf("STATS loopMax=%luus stickErr=%lu stickWraps=%lu link=%d rtt=%lums rssi=%d temp=%.1fC\n",
                  (unsigned long)maxPassUs, (unsigned long)joy.errorCount(),
                  (unsigned long)joy.wrapCount(), linkUp(now) ? 1 : 0, (unsigned long)rttMs, rssi,
                  temperatureRead());
    maxPassUs = 0;
  }
  if (ski::Link::isZeroMac(ski::kSkierMac) && now - lastPairingHint >= kPairingHintMs) {
    lastPairingHint = now;
    printPairingLine();
  }
  while (Serial.available()) {
    if (Serial.read() == 's') {
      streamStick = !streamStick;
      Serial.printf("Stick stream %s\n", streamStick ? "ON" : "OFF");
    }
  }

  // Poll JoyStick Hat at 200 Hz (5 ms) & Dual Button continuously
  const bool stickTick = (static_cast<int32_t>(now - nextStick) >= 0);
  if (stickTick) {
    nextStick = now + kStickPeriodMs;
    readStick(now);
  }
  readButtons(now);
  if (guideControlActive()) lastGuideActivityMs = now;

  if (demoMode) {
    runDemo(now);
    return;
  }

  const bool btnA = M5.BtnA.isPressed();
  const bool btnB = M5.BtnB.isPressed();
  bool fakeDisconnect = false;
  bool btnBShortRelease = false;

  if (btnB) {
    if (!screenOn) setScreenAwake(true);
    screenOffAtMs = now + kScreenTimeoutMs;
    if (!btnBDown) {
      btnBDown = true;
      btnBLongFired = false;
      btnBDownMs = now;
    } else if (!engine.isInSetup() && (now - btnBDownMs >= kLongPressMs)) {
      btnBLongFired = true;
      fakeDisconnect = true;
    }
  } else {
    if (btnBDown && !btnBLongFired) btnBShortRelease = true;
    btnBDown = false;
    btnBLongFired = false;
    ignoreBReleaseUntilUp = false;
  }
  if (ignoreBReleaseUntilUp) {  // B was the key that ended the demo: don't treat it as Setup / fake-disconnect
    btnBShortRelease = false;
    btnBLongFired = true;
    fakeDisconnect = false;
  }

  // Enter 5-Step Spoken Setup Mode on short Side BtnB press
  if (!engine.isInSetup() && btnBShortRelease && !kSetupLocked) {
    engine.enterSetup(now);
    setScreenAwake(true);
    screenOffAtMs = now + kScreenTimeoutMs;
    speakSetupStep(1, true);
    const uint8_t off[kMotorCount] = {};
    sendMotorFrame(now, off, true);
    renderSetup();
    strip = 0;
    return;
  }

  // Inside 5-Step Spoken Setup Mode: motors OFF, speak & draw choices
  if (engine.isInSetup()) {
    screenOffAtMs = now + kScreenTimeoutMs;
    if (stickTick || btnBShortRelease || M5.BtnA.wasPressed()) {
      const SetupAction act =
          engine.stepSetup(now, shaper.x(), shaper.y(), btnA, btnBShortRelease);
      if (act == SetupAction::kStep) {
        speakSetupStep(engine.setupStep(), true);
      } else if (act == SetupAction::kChanged) {
        speakSetupStep(engine.setupStep(), false);
      } else if (act == SetupAction::kSaved) {
        saveSettings();
        fallAlarm.setMode(engine.fallMode());
        wasFalling = false;
        speaker.playVoice("saved");
      } else if (act == SetupAction::kTimeout) {
        speaker.playVoice("cancelled");
      }
    }
    const uint8_t off[kMotorCount] = {};
    sendMotorFrame(now, off, false);
    if (strip < 0 && now - lastRender >= kDrawMs) {
      lastRender = now;
      if (engine.isInSetup()) renderSetup();
      strip = 0;
    }
    if (strip >= 0) {
      const int h = (canvas.height() + kDrawStrips - 1) / kDrawStrips;
      M5.Display.setClipRect(0, strip * h, canvas.width(), h);
      canvas.pushSprite(0, 0);
      M5.Display.clearClipRect();
      if (++strip == kDrawStrips) strip = -1;
    } else {
      delay(2);
    }
    return;
  }

  // Normal skiing mode: evaluate PlanEngine at 200 Hz (or immediately on BtnA press)
  static uint32_t nextDiscWarbleMs = 0;
  const bool connected = linkUp(now) && !fakeDisconnect;
  const bool justDisconnected = wasConnected && !connected;
  if (connected && !wasConnected && !engine.isSleeping()) {
    speaker.playConnectedChime(now);
  }
  wasConnected = connected;

  // Front M5 double-click while disconnected silences the link-lost siren until the link is stable again.
  static ski_ctl::AlarmMute alarmMute;
  if (alarmMute.update(now, connected, M5.BtnA.wasPressed() && !engine.isSleeping())) {
    Serial.println("LINK LOST alarm silenced by guide");
    speaker.playMuteAck(now);
  }

  if (justDisconnected && !engine.isSleeping() && !alarmMute.muted()) {
    speaker.playDisconnectAlarm(now);
    nextDiscWarbleMs = now + kDisconnectBuzzMs;
  } else if (!connected && !alarmMute.muted() && haveStatus && !engine.isSleeping() && !speaker.isBusy() &&
             ski::elapsedMs(now, nextDiscWarbleMs) >= 0) {
    speaker.playDisconnectWarble(now);
    nextDiscWarbleMs = now + 500;
  }

  if (stickTick || M5.BtnA.wasPressed() || M5.BtnA.wasReleased()) {
    StepInput in;
    in.now_ms = now;
    in.x = shaper.x();
    in.y = shaper.y();
    in.click = stickClick;
    // Bingjian t03 verified: G10 (Blue) = Faster (btn_top), G9 (Red) = Slower (btn_bottom)
    const bool rawBlue = lineLow[DualButton::kBlue];
    const bool rawRed = lineLow[DualButton::kRed];
    in.btn_top = kDualBtnSwap ? rawRed : rawBlue;
    in.btn_bottom = kDualBtnSwap ? rawBlue : rawRed;
    in.btn_a = btnA;
    in.connected = connected;
    in.joystick_ok = joyOk;
    in.buttons_ok = !buttonsFault();
    in.remote_latched = remoteLatched;

    latestOut = engine.step(in);

    // Optional IMU Fall Detection (50 Hz)
    bool falling = false;
    if (engine.fallMode() != kFallOff && !engine.isSleeping() &&
        static_cast<int32_t>(now - nextImu) >= 0) {
      nextImu = now + kImuPeriodMs;
      float ax, ay, az, gx, gy, gz;
      if (M5.Imu.getAccel(&ax, &ay, &az) && M5.Imu.getGyro(&gx, &gy, &gz)) {
        falling = fallAlarm.update({ax, ay, az}, {gx, gy, gz}, now);
      }
    } else if (wasFalling && engine.fallMode() != kFallOff && !engine.isSleeping()) {
      falling = true;
    }
    if (falling && connected && !engine.isSleeping() && !latestOut.hasLabel("LINK LOST!")) {
      for (uint8_t i = 0; i < kMotorCount; ++i) {
        if (i == kLeftArm2 && !kHasLeftArm2) continue;
        latestOut.duty[i] = kDutyStrong;
      }
      latestOut.label_count = 0;
      latestOut.addLabel("FALL");
      if (!wasFalling) speaker.playFallAlarm(now);
    }
    wasFalling = falling;

    // Low-battery check every 5 s
    if (kBatteryWarnEnabled && static_cast<int32_t>(now - nextBatt) >= 0) {
      nextBatt = now + kBatteryCheckMs;
      const int32_t lvl = M5.Power.getBatteryLevel();
      const bool plugged = M5.Power.isCharging() != m5::Power_Class::is_discharging;
      if (lvl >= 0 && battMon.update(now, static_cast<float>(lvl), plugged)) {
        if (!speaker.isBusy() && latestOut.hasLabel("READY") && !engine.isSleeping()) {
          speaker.playLowBattery(now);
          if (connected) engine.triggerLowBatteryHaptic(now);
        }
      }
    }

    // Audio event cues
    const bool isLinkLost = latestOut.hasLabel("LINK LOST!");
    const bool linkAlarm = (isLinkLost && !wasLinkLost && !justDisconnected) || latestOut.disconnected_input_alert;
    if ((linkAlarm && !alarmMute.muted()) || latestOut.joystick_fault_just_started) {
      speaker.playDisconnectAlarm(now);
      nextDiscWarbleMs = now + kDisconnectBuzzMs;
    }
    wasLinkLost = isLinkLost;

    if (latestOut.estop_just_latched && !justDisconnected) speaker.playLatchBeep(now);
    if (latestOut.reset_cleared) speaker.playResetBeep(now);
    if (latestOut.reset_refused) speaker.playResetRefused(now);

    if (latestOut.check_result == CheckResult::kOk) {
      speaker.playConnectedChime(now);
    } else if (latestOut.check_result == CheckResult::kNoLink && !alarmMute.muted()) {
      speaker.playNoLinkBonk(now);
    }

    if (latestOut.sleep_prompt_just_started) speaker.playSleepPromptChime(now);

    if (latestOut.just_slept) {
      speaker.playSleepChime(now);
      if (screenOn && !kScreenAlwaysOn) setScreenAwake(false);
    } else if (latestOut.just_woke && !latestOut.disconnected_input_alert) {
      speaker.playWakeTick(now);
    }

    if ((latestOut.buttons_fault || latestOut.joystick_fault) && !speaker.isBusy() &&
        (now - lastFaultBeep >= 2000)) {
      lastFaultBeep = now;
      speaker.playInputFaultBeep(now);
    }

    // Send immediately on any duty/state change, or at 50 Hz (1.5 s while sleeping).
    // During BtnB fake-disconnect hold, pause TX so the real 350 ms skier watchdog is tested end-to-end.
    if (!fakeDisconnect) {
      sendMotorFrame(now, latestOut.duty, latestOut.just_slept || latestOut.just_woke ||
                                              latestOut.estop_just_latched || latestOut.reset_cleared);
    }
  }

  // Auto-power-off screen after kScreenTimeoutMs
  if (screenOn && !kScreenAlwaysOn && static_cast<int32_t>(now - screenOffAtMs) >= 0) {
    setScreenAwake(false);
  }

  // Only draw/push display strips while screen is awake
  if (screenOn) {
    if (strip < 0 && now - lastRender >= kDrawMs) {
      lastRender = now;
      renderNormal(now, connected);
      strip = 0;
    }
    if (strip >= 0) {
      const int h = (canvas.height() + kDrawStrips - 1) / kDrawStrips;
      M5.Display.setClipRect(0, strip * h, canvas.width(), h);
      canvas.pushSprite(0, 0);
      M5.Display.clearClipRect();
      if (++strip == kDrawStrips) strip = -1;
    }
  } else {
    strip = -1;
  }

  const uint32_t workUs = micros() - loopStartUs;
  if (workUs > maxPassUs) maxPassUs = workUs;

  // Yield CPU to FreeRTOS idle (clock-gates CPU between 5 ms stick ticks -> cuts heat & battery draw).
  if (strip < 0) {
    delay((engine.isSleeping() && !speaker.isBusy()) ? 25 : 2);
  }
}
