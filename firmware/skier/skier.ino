// Merged Ski Skier Unit Firmware (VibraForge Control Unit: Seeed XIAO ESP32S3 or QT Py ESP32-S3)
//
// Combines:
//   - huangbj16/ski_guide: ESP-NOW radio (100 m range on XIAO U.FL antenna, ~16.7-20 Hz StatusFrame,
//     350 ms link-loss watchdog, 2 Hz disconnect blink / steady-ON link LED, MAC pairing with
//     bench auto-learn, optional latched E-Stop + 450 ms chest all-clear double-tap).
//   - make4all/ski: 5-motor wiring default (CN1: chest L+R, CN2: left arm elbow+wrist, CN3: right
//     arm; flip SKI_WIRING_4MOTOR_PER_CHAIN in ski_config.h for 4-motor 1-per-port layout),
//     power-on self-check sweep, skier BOOT (GPIO 0) short-press sweep (+ link double-tap) and
//     1.5 s long-press bidirectional Sleep/Wake sync with sleep/wake haptic cues.
//
// Build & flash (XIAO default): make -C firmware flash T=skier
// Build & flash (QT Py):        make -C firmware flash T=skier SKIER_BOARD=qtpy

#include <SoftwareSerial.h>
#include <esp_system.h>
#include <esp_task_wdt.h>
#include <ski_config.h>
#include <ski_link.h>

#if defined(ARDUINO_XIAO_ESP32S3)
constexpr int kSubchainPins[4] = {1, 2, 3, 4};  // XIAO D0..D3
#define SKIER_USE_NEOPIXEL 0
#elif defined(ARDUINO_ADAFRUIT_QTPY_ESP32S3_NOPSRAM) || defined(PIN_NEOPIXEL)
#include <Adafruit_NeoPixel.h>
constexpr int kSubchainPins[4] = {18, 17, 9, 8};  // QT Py sub-chains
#define SKIER_USE_NEOPIXEL 1
Adafruit_NeoPixel strip(1, PIN_NEOPIXEL, NEO_GRB + NEO_KHZ800);
#else
#error "Unsupported skier board: build with SKIER_BOARD=xiao or SKIER_BOARD=qtpy"
#endif

using namespace ski_cfg;

// Onboard BOOT button (GPIO 0, active LOW; external switch may also wire to GPIO 0 + GND)
constexpr int kSkierBtnPin = 0;
constexpr uint32_t kBtnAlarmSilenceMs = 15;  // fast quick-tap silence while still rejecting spikes
constexpr uint32_t kBtnDebounceMs = 35;
constexpr uint32_t kBtnReleaseMs = 40;
constexpr uint32_t kBtnLongMs = 1500;
constexpr uint32_t kBtnDemoMs = kSkierDemoHoldMs;  // extra-long hold starts the learning demo

constexpr uint32_t kRefreshMs = 250;       // periodic sub-chain refresh
constexpr uint32_t kPairingHintMs = 5000;  // PAIRING line repeat while unpaired
constexpr uint32_t kReqHoldMs = 1500;      // resend BOOT sleep/wake request up to 1.5 s

enum class SkierAnim : uint8_t { kNone, kSweep, kSleepCue, kWakeCue, kAllClear };

EspSoftwareSerial::UART chains[4];
ski::Link radio;

uint8_t curDuty[kMotorCount] = {};
uint8_t guideDuty[kMotorCount] = {};
uint8_t activeFreq = kVibraFreqIndex;

bool linkUp = false;
bool haveEverLinked = false;
bool lostSinceStatus = false;
uint32_t radioStartMs = 0;
bool sleeping = false;
bool latchEnabled = false;
bool latched = false;
bool alarmOn = false;
uint32_t alarmStartMs = 0;
uint32_t alarmDurMs = kDisconnectBuzzMs;

uint32_t lastValidMs = 0;
uint32_t lastStatusMs = 0;
uint32_t lastGuideMs = 0;
uint16_t rxCount = 0;
uint16_t lastSeq = 0;
bool haveSeq = false;
bool haveGuideCounters = false;
uint8_t lastSleepSeq = 0, lastWakeSeq = 0, lastAlarmSeq = 0, lastResetSeq = 0;

// Skier BOOT -> Guide Sleep/Wake & Alarm-Silence sync flags
bool reqSleep = false;
bool reqWake = false;
uint32_t reqStartMs = 0;
bool reqSilence = false;
uint32_t reqSilenceStartMs = 0;

// Learning walkthrough (guide-driven). The guide flags its frames while it runs the demo.
bool demoActive = false;
bool reqDemoToggle = false;
bool reqDemoNext = false;
uint32_t reqDemoToggleMs = 0, reqDemoNextMs = 0;

// Non-blocking skier haptic animation
SkierAnim anim = SkierAnim::kNone;
uint32_t animStartMs = 0;

// BOOT button debounce state
bool btnPressed = false;
bool btnLongFired = false;
bool btnDemoFired = false;
bool btnConsumed = false;
uint32_t btnDownMs = 0;
uint32_t btnUpSinceMs = 0;

// ---------------------------------------------------------------------
// VibraForge Sub-Chain Driver
// ---------------------------------------------------------------------
void sendChainCmd(uint8_t chain, uint8_t addr, uint8_t duty, uint8_t freq) {
  if (chain >= 4) return;
  if (duty > 0) {
    const uint8_t msg[2] = {
        static_cast<uint8_t>((addr << 1) | 1),
        static_cast<uint8_t>(0x80 | ((duty & 0x0F) << 3) | (freq & 0x07)),
    };
    chains[chain].write(msg, 2);
  } else {
    const uint8_t msg = static_cast<uint8_t>((addr << 1) & 0xFE);
    chains[chain].write(&msg, 1);
  }
}

void unitCommand(uint8_t slot, uint8_t duty, uint8_t freq) {
  if (slot >= kMotorCount) return;
  const MotorAddr& m = kMotorMap[slot];
  if (!m.present || m.chain >= 4) return;
  sendChainCmd(m.chain, m.addr, duty, freq);
#if !SKI_WIRING_4MOTOR_PER_CHAIN
  // Mirror right_arm onto otherwise-unused CHAIN#4 (D3 / GPIO 4) so either CHAIN#3 or CHAIN#4 drives it.
  if (slot == kRightArm) sendChainCmd(3, m.addr, duty, freq);
#endif
}

void setMotors(const uint8_t want[kMotorCount], uint8_t freq, bool refresh = false) {
  for (uint8_t i = 0; i < kMotorCount; ++i) {
    if (!kMotorMap[i].present) continue;
    if (refresh || want[i] != curDuty[i]) {
      unitCommand(i, want[i], freq);
      curDuty[i] = want[i];
    }
  }
}

bool anyDutyNonZero(const uint8_t d[kMotorCount]) {
  for (uint8_t i = 0; i < kMotorCount; ++i) {
    if (kMotorMap[i].present && d[i] > 0) return true;
  }
  return false;
}

uint8_t presentMotorCount() {
  uint8_t n = 0;
  for (uint8_t i = 0; i < kMotorCount; ++i) {
    if (kMotorMap[i].present) n++;
  }
  return n;
}

uint8_t presentSlotAt(uint8_t idx) {
  uint8_t k = 0;
  for (uint8_t i = 0; i < kMotorCount; ++i) {
    if (!kMotorMap[i].present) continue;
    if (k == idx) return i;
    k++;
  }
  return kMotorCount;
}

// ---------------------------------------------------------------------
// Animations, Sleep & Alarm
// ---------------------------------------------------------------------
void startAnim(SkierAnim a, uint32_t now) {
  anim = a;
  animStartMs = now;
}

void startAlarm(const char* why, uint32_t durMs, bool setLatch, uint32_t now) {
  Serial.printf("ALARM (%s): all motors d15 for %lums%s\n", why, (unsigned long)durMs,
                setLatch ? " [LATCHED]" : "");
  alarmOn = true;
  alarmStartMs = now;
  alarmDurMs = durMs;
  reqSilence = false;
  if (setLatch) latched = true;
  anim = SkierAnim::kNone;
}

void sendStatus(uint32_t now) {
  uint8_t flags = 0;
  if (lostSinceStatus) flags |= ski::kStatusLinkLost;
  if (latched) flags |= ski::kStatusLatched;
  if (sleeping) flags |= ski::kStatusSleeping;
  if (reqSleep) flags |= ski::kStatusSkierSleepReq;
  if (reqWake) flags |= ski::kStatusSkierWakeReq;
  if (reqSilence) flags |= ski::kStatusAlarmSilenced;
  if (reqDemoToggle) flags |= ski::kStatusDemoToggle;
  if (reqDemoNext) flags |= ski::kStatusDemoNext;

  ski::StatusFrame s = {};
  s.hdr = ski::makeHeader(ski::kMsgStatus, flags);
  s.last_seq = lastSeq;
  s.rx_count = rxCount;
  s.echo_guide_ms = lastGuideMs;
  s.uptime_ms = now;
  if (radio.send(&s, sizeof(s))) lostSinceStatus = false;
}

void enterSleep(bool fromSkierBoot, uint32_t now) {
  sleeping = true;
  alarmOn = false;
  latched = false;
  memset(guideDuty, 0, sizeof(guideDuty));
  startAnim(SkierAnim::kSleepCue, now);  // left_arm d15 -> d13 -> d10
  if (fromSkierBoot) {
    reqSleep = true;
    reqWake = false;
    reqStartMs = now;
    sendStatus(now);
  }
}

void exitSleep(bool fromSkierBoot, bool playCue, uint32_t now) {
  sleeping = false;
  alarmOn = false;
  lastValidMs = now;
  if (playCue) {
    startAnim(SkierAnim::kWakeCue, now);  // left_arm d10 -> d15
  } else if (anim == SkierAnim::kSleepCue || anim == SkierAnim::kWakeCue) {
    anim = SkierAnim::kNone;
  }
  if (fromSkierBoot) {
    reqWake = true;
    reqSleep = false;
    reqStartMs = now;
    sendStatus(now);
  }
}

void computeOutputs(uint32_t now, uint8_t want[kMotorCount]) {
  memset(want, 0, kMotorCount);

  // 1. Highest priority: local alarm (link loss or latched E-Stop)
  if (alarmOn) {
    for (uint8_t i = 0; i < kMotorCount; ++i) {
      if (kMotorMap[i].present) want[i] = kDutyStrong;
    }
    return;
  }

  // 2. Local skier animations (sleep cue, wake cue, self-check sweep, all-clear double-tap)
  if (anim != SkierAnim::kNone) {
    const uint32_t el = now - animStartMs;
    if (anim == SkierAnim::kSleepCue) {
      constexpr uint32_t kStep = 180;
      if (el < 3 * kStep) {
        static constexpr uint8_t kDuties[3] = {kDutyStrong, kDutyMedium, kDutyWeak};
        want[kLeftArm] = kDuties[el / kStep];
        return;
      }
      anim = SkierAnim::kNone;
    } else if (anim == SkierAnim::kWakeCue) {
      constexpr uint32_t kStep = 150;
      if (el < 2 * kStep) {
        static constexpr uint8_t kDuties[2] = {kDutyWeak, kDutyStrong};
        want[kLeftArm] = kDuties[el / kStep];
        return;
      }
      anim = SkierAnim::kNone;
    } else if (anim == SkierAnim::kAllClear) {
      if (el < 3 * kAllClearTapMs) {
        const uint8_t d =
            (el < kAllClearTapMs || el >= 2 * kAllClearTapMs) ? kDutyRabbitLow : kDutyOff;
        want[kChestLeft] = d;
        want[kChestRight] = d;
        return;
      }
      anim = SkierAnim::kNone;
    } else if (anim == SkierAnim::kSweep) {
      const uint8_t count = presentMotorCount();
      const uint32_t sweepEnd = static_cast<uint32_t>(count) * kSweepStepMs;
      if (el < sweepEnd) {
        const uint8_t slot = presentSlotAt(static_cast<uint8_t>(el / kSweepStepMs));
        if (slot < kMotorCount) want[slot] = kDutyMedium;
        return;
      }
      if (linkUp) {
        // Crisp link-OK double-tap on left + right arm
        const uint32_t tail = el - sweepEnd;
        if (tail < 400) {
          if ((tail >= 120 && tail < 220) || (tail >= 300 && tail < 400)) {
            want[kLeftArm] = kDutyMedium;
            want[kRightArm] = kDutyMedium;
          }
          return;
        }
      }
      anim = SkierAnim::kNone;
    }
  }

  if (sleeping || latched || !linkUp) return;
  memcpy(want, guideDuty, kMotorCount);
}

// ---------------------------------------------------------------------
// Skier BOOT Button & Status LED
// ---------------------------------------------------------------------
void silenceActiveAlarm(uint32_t now) {
  alarmOn = false;
  Serial.println(latched ? "BOOT -> SILENCED ALARM (latch stays set)" : "BOOT -> SILENCED ALARM");
  if (latched) {
    reqSilence = true;
    reqSilenceStartMs = now;
    sendStatus(now);
  }
}

void requestDemoToggle(uint32_t now) {
  reqDemoToggle = true;
  reqDemoToggleMs = now;
  sendStatus(now);
}

void requestDemoNext(uint32_t now) {
  reqDemoNext = true;
  reqDemoNextMs = now;
  sendStatus(now);
}

// BOOT button:
//   normal:  tap = self-check sweep | hold 1.5 s, released = sleep/wake | hold 5 s = start demo
//   demo:    tap = next cue | hold 1.5 s = exit demo
//   alarm:   any press silences it
// Sleep/wake now fires on RELEASE (so a hold that grows into the 5 s demo hold never sleeps first).
void pollSkierButton(uint32_t now) {
  const bool rawDown = (digitalRead(kSkierBtnPin) == LOW);
  if (rawDown) {
    btnUpSinceMs = 0;
    if (!btnPressed) {
      btnPressed = true;
      btnLongFired = false;
      btnDemoFired = false;
      btnConsumed = false;
      btnDownMs = now;
      Serial.println("BOOT down");
    } else if (alarmOn && !btnConsumed && (now - btnDownMs >= kBtnAlarmSilenceMs)) {
      // Quick press immediately silences an active alarm buzz; latch stays set until guide resets.
      btnConsumed = true;
      silenceActiveAlarm(now);
    } else if (!btnConsumed && !btnLongFired) {
      const uint32_t held = now - btnDownMs;
      if (demoActive) {
        if (held >= kBtnLongMs) {
          btnLongFired = true;  // release then does nothing
          Serial.println("BOOT long (demo) -> EXIT DEMO");
          requestDemoToggle(now);
        }
      } else if (kSkierDemoEnabled && held >= kBtnDemoMs) {
        btnLongFired = true;
        btnDemoFired = true;
        Serial.println("BOOT extra-long -> START DEMO");
        startAnim(SkierAnim::kAllClear, now);  // chest double-tap = "demo request sent"
        requestDemoToggle(now);
      }
    }
  } else if (btnPressed) {
    if (btnUpSinceMs == 0) btnUpSinceMs = (now == 0) ? 1 : now;
    if (now - btnUpSinceMs >= kBtnReleaseMs) {
      const uint32_t held = btnUpSinceMs - btnDownMs;
      Serial.printf("BOOT up, held %lu ms\n", (unsigned long)held);
      if (!btnConsumed && !btnLongFired) {
        if (alarmOn && held >= kBtnAlarmSilenceMs) {
          silenceActiveAlarm(now);
        } else if (demoActive) {
          if (held >= kBtnDebounceMs) {
            Serial.println("BOOT short (demo) -> NEXT");
            requestDemoNext(now);
          }
        } else if (held >= kBtnLongMs) {
          if (sleeping) {
            Serial.println("BOOT long -> WAKE");
            exitSleep(true, true, now);
          } else {
            Serial.println("BOOT long -> SLEEP");
            enterSleep(true, now);
          }
        } else if (held >= kBtnDebounceMs && !sleeping && !alarmOn && !latched) {
          Serial.println("BOOT short -> SWEEP");
          startAnim(SkierAnim::kSweep, now);
        }
      }
      btnPressed = false;
      btnLongFired = false;
      btnDemoFired = false;
      btnConsumed = false;
      btnUpSinceMs = 0;
    }
  }
}

void updateLed(uint32_t now) {
#if SKIER_USE_NEOPIXEL
  static uint32_t lastLedMs = 0;
  if (now - lastLedMs < 100) return;
  lastLedMs = now;
  if (alarmOn) {
    strip.setPixelColor(0, strip.Color(255, 0, 0));
  } else if (sleeping) {
    strip.setPixelColor(0, strip.Color(0, 0, 40));
  } else if (linkUp) {
    strip.setPixelColor(0, strip.Color(0, 255, 0));
  } else {
    const bool blink = ((now / 250) % 2) != 0;
    strip.setPixelColor(0, blink ? strip.Color(255, 80, 0) : strip.Color(0, 0, 0));
  }
  strip.show();
#else
  // XIAO user LED (GPIO 21, active LOW): OFF sleeping, steady ON linked, 2 Hz blink disconnected
  bool on = false;
  if (!sleeping) {
    on = linkUp || (((now / 250) % 2) != 0);
  }
  digitalWrite(LED_BUILTIN, on ? LOW : HIGH);
#endif
}

// ---------------------------------------------------------------------
// ESP-NOW Frame Handler
// ---------------------------------------------------------------------
void handleFrame(const ski::RxPacket& p, uint32_t now) {
  ski::MotorFrame f;
  if (!ski::parseFrame(p.data, p.len, ski::kMsgMotors, f)) return;

  if (!radio.hasPeer()) {
    radio.setPeer(p.src);
    Serial.printf("Learned guide MAC %s\n", ski::Link::macToString(p.src).c_str());
  }
  if (haveSeq && linkUp) {
    const uint16_t delta = static_cast<uint16_t>(f.seq - lastSeq);
    if (delta == 0 || delta > 0x8000) return;  // duplicate or older
  }
  haveSeq = true;
  lastSeq = f.seq;
  rxCount++;
  lastValidMs = p.rx_ms;
  lastGuideMs = f.guide_ms;

  const bool guideSleeping = (f.hdr.flags & ski::kMotorFlagSleeping) != 0;
  const bool guideLatched = (f.hdr.flags & ski::kMotorFlagLatched) != 0;
  latchEnabled = (f.hdr.flags & ski::kMotorFlagLatchEnabled) != 0;
  demoActive = (f.hdr.flags & ski::kMotorFlagDemo) != 0;
  activeFreq = (f.freq <= 7) ? f.freq : kVibraFreqIndex;

  if (!linkUp) {
    linkUp = true;
    haveEverLinked = true;
    Serial.println("LINK UP");
    // On link recovery, adopt guide's current counters so a rebooted guide never triggers false resets
    lastSleepSeq = f.sleep_seq;
    lastWakeSeq = f.wake_seq;
    lastAlarmSeq = f.alarm_seq;
    lastResetSeq = f.reset_seq;
    haveGuideCounters = true;
    if (guideSleeping && !sleeping) {
      sleeping = true;  // stay silently asleep on chairlift reconnect
    } else if (!guideSleeping && sleeping && !reqSleep) {
      // Guide is awake but we are still asleep. While asleep the guide only sends every 1.5 s, so
      // the link is "down" on the frame that carries the wake: the counters adopted above swallow
      // wake_seq. Wake here (with the cue) rather than staying asleep, with link-loss alarms
      // suppressed, until the first motor command.
      Serial.println("LINK UP: guide is awake -> WAKE");
      exitSleep(false, true, now);
    }
    if (!latchEnabled && alarmOn) {
      alarmOn = false;  // clear 2 s link-lost buzz once guide is back
    }
  } else if (!haveGuideCounters) {
    lastSleepSeq = f.sleep_seq;
    lastWakeSeq = f.wake_seq;
    lastAlarmSeq = f.alarm_seq;
    lastResetSeq = f.reset_seq;
    haveGuideCounters = true;
  }

  // Clear pending BOOT sleep/wake/silence requests once guide acknowledges matching state
  if (reqSleep && guideSleeping) reqSleep = false;
  if (reqWake && !guideSleeping) reqWake = false;
  if (reqSilence && !anyDutyNonZero(f.duty)) reqSilence = false;

  // Guide-initiated sleep / wake counters
  if (f.sleep_seq != lastSleepSeq) {
    lastSleepSeq = f.sleep_seq;
    if (!sleeping) enterSleep(false, now);
  }
  if (f.wake_seq != lastWakeSeq) {
    lastWakeSeq = f.wake_seq;
    if (sleeping) exitSleep(false, false, now);
  }

  // If guide is sleeping (repeat frames), keep skier asleep without replaying sleep cue
  if (guideSleeping && !reqWake) {
    if (!sleeping) enterSleep(false, now);
    memset(guideDuty, 0, sizeof(guideDuty));
  } else if (!guideSleeping && sleeping && !reqSleep && anyDutyNonZero(f.duty)) {
    exitSleep(false, false, now);
  }

  // Latched E-Stop mode (Step 3 = LATCH 5S) counter sync
  if (latchEnabled) {
    if (f.reset_seq != lastResetSeq) {
      lastResetSeq = f.reset_seq;
      if (latched && !guideLatched) {
        latched = false;
        alarmOn = false;
        startAnim(SkierAnim::kAllClear, now);
        Serial.println("RESET: all clear (chest double tap)");
      }
    }
    if (f.alarm_seq != lastAlarmSeq) {
      lastAlarmSeq = f.alarm_seq;
      if (guideLatched) startAlarm("guide E-Stop", kLatchedAlarmMs, true, now);
    } else if (guideLatched && !latched) {
      startAlarm("guide latched", kLatchedAlarmMs, true, now);
    }
  } else {
    latched = false;
  }

  // Copy active motor duties (any non-zero guide command cancels a skier self-check sweep)
  memcpy(guideDuty, f.duty, kMotorCount);
  if (anyDutyNonZero(guideDuty) && anim == SkierAnim::kSweep) {
    anim = SkierAnim::kNone;
  }

  if (now - lastStatusMs >= ski::kStatusPeriodMs) {
    lastStatusMs = now;
    sendStatus(now);
  }
}

void printPairingLine() {
  uint8_t mac[6];
  ski::Link::ownMac(mac);
  Serial.printf("PAIRING: copy into firmware/libraries/SkiLink/src/ski_pairing.h:\n"
                "  constexpr uint8_t kSkierMac[6] = %s;\n",
                ski::Link::macToInitializer(mac).c_str());
}

void setup() {
  // Keep XIAO at native 240 MHz so EspSoftwareSerial 115200-baud bit-banging stays rock-solid
  // across all 4 chains (loop() still yields with delay(2)/delay(20) and modem-sleeps when asleep).
  pinMode(kSkierBtnPin, INPUT_PULLUP);
#if SKIER_USE_NEOPIXEL
  strip.begin();
  strip.setBrightness(20);
#else
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, HIGH);
#endif
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT && ARDUINO_USB_MODE
  Serial.setTxTimeoutMs(0);  // never stall loop() when powered from a USB power bank with no PC host
#endif
  delay(800);

  for (int i = 0; i < 4; ++i) {
    chains[i].begin(115200, SWSERIAL_8E1, -1, kSubchainPins[i], false);
    chains[i].enableIntTx(false);
    delay(20);
  }
  const uint8_t off[kMotorCount] = {};
  setMotors(off, kVibraFreqIndex, true);

  uint8_t mac[6];
  ski::Link::ownMac(mac);
  Serial.printf("Merged Ski Skier Unit (%s wiring). Skier MAC %s. Ensure U.FL antenna is attached!\n",
                SKI_WIRING_4MOTOR_PER_CHAIN ? "4-motor" : "5-motor",
                ski::Link::macToString(mac).c_str());
  printPairingLine();
  if (!radio.begin(ski::kChannel, ski::kGuideMac)) Serial.println("ESP-NOW init failed!");
  radioStartMs = millis();
  Serial.printf("Peer: %s\n", radio.hasPeer() ? ski::Link::macToString(radio.peer()).c_str()
                                              : "auto-learning first guide that talks");

  // Power-on self-check sweep across all configured motors
  startAnim(SkierAnim::kSweep, millis());

  // Loop watchdog: a hung loop would leave motors buzzing and silence the link-loss alarm.
  // Started last, after the slow boot delays above.
  const esp_reset_reason_t why = esp_reset_reason();
  Serial.printf("Reset reason: %d%s\n", static_cast<int>(why),
                (why == ESP_RST_TASK_WDT || why == ESP_RST_INT_WDT || why == ESP_RST_WDT)
                    ? "  <-- WATCHDOG REBOOT (loop hung)"
                    : (why == ESP_RST_PANIC ? "  <-- PANIC REBOOT" : ""));
  esp_task_wdt_config_t wdt_cfg = {};
  wdt_cfg.timeout_ms = kSkierWatchdogTimeoutS * 1000;
  wdt_cfg.idle_core_mask = 0;
  wdt_cfg.trigger_panic = true;
  esp_task_wdt_reconfigure(&wdt_cfg);
  esp_task_wdt_add(nullptr);
}

void loop() {
  static uint32_t lastRefresh = 0, lastPairingHint = 0;
  esp_task_wdt_reset();
  const uint32_t now = millis();

  ski::RxPacket p;
  while (radio.receive(p)) handleFrame(p, now);

  // If the paired guide MAC isn't heard within 5 s of boot (e.g. spare StickS3 swapped in),
  // fall back to open discovery and lock onto the first valid guide that talks.
  if (!haveEverLinked && radio.hasPeer() &&
      ski::elapsedMs(now, radioStartMs) >= static_cast<int32_t>(ski::kPairFallbackMs)) {
    Serial.println("Paired guide not heard after 5 s -> falling back to open discovery");
    radio.clearPeer();
  }

  pollSkierButton(now);

  // Expire BOOT sleep/wake/silence sync requests if guide was out of range
  if ((reqSleep || reqWake) && (now - reqStartMs >= kReqHoldMs)) {
    reqSleep = false;
    reqWake = false;
  }
  if (reqSilence && (now - reqSilenceStartMs >= kReqHoldMs)) {
    reqSilence = false;
  }
  if (reqDemoToggle && (now - reqDemoToggleMs >= kDemoReqHoldMs)) reqDemoToggle = false;
  if (reqDemoNext && (now - reqDemoNextMs >= kDemoReqHoldMs)) reqDemoNext = false;

  if (ski::Link::isZeroMac(ski::kGuideMac) && now - lastPairingHint >= kPairingHintMs) {
    lastPairingHint = now;
    printPairingLine();
  }

  // Link-loss watchdog (suppressed while sleeping on chairlift / lodge!)
  if (linkUp && (ski::elapsedMs(now, lastValidMs) > static_cast<int32_t>(ski::kLinkTimeoutMs))) {
    linkUp = false;
    demoActive = false;
    lostSinceStatus = true;
    memset(guideDuty, 0, sizeof(guideDuty));
    Serial.println("LINK LOST");
    if (!sleeping) {
      if (latchEnabled) {
        if (!latched) startAlarm("link lost", kLatchedAlarmMs, true, now);
      } else {
        startAlarm("link lost", kDisconnectBuzzMs, false, now);
      }
    }
  }

  if (alarmOn && (now - alarmStartMs >= alarmDurMs)) {
    alarmOn = false;
    Serial.println(latched ? "Alarm over: silent, latched until guide resets" : "Alarm over");
  }

  uint8_t want[kMotorCount];
  computeOutputs(now, want);
  const bool refresh = (now - lastRefresh >= kRefreshMs);
  if (refresh) lastRefresh = now;
  setMotors(want, activeFreq, refresh);
  updateLed(now);
  radio.setLowPower(sleeping);
  delay(sleeping ? 20 : 2);
}
