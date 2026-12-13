// Ski-adapted VibraForge Control Unit firmware for Adafruit QT Py ESP32-S3
// Based on huangbj16/VibraForge BLE_peripheral_QTPyS3.ino, adding:
//   1. Silent sleep (0xFF 0xFE 0x00 from guide OR long-press BOOT 1.5 s from skier):
//      stops motors, dims LED blue, suppresses disconnect buzz, plays left_arm
//      strong (d15) -> medium (d13) -> weak (d10) x1 confirmation, and syncs guide via BLE NOTIFY
//   2. Power-on 5-motor sweep + BOOT (GPIO 0) short-press self-check sweep (+ link double-tap if linked)
//   3. Unexpected BLE disconnect failsafe -> buzzes all 5 configured motors strong for 2 s, then stops
//   4. Stale-command watchdog -> if no BLE write arrives for 2.0 s while any motor is on,
//      buzzes all 5 motors strong for 2 s (same as link-lost alert), then stops
//   5. Bounds check on serial_group_number (0..3)
//
// Arduino IDE: esp32 core <= 3.2.1, EspSoftwareSerial 8.1.0, Adafruit_NeoPixel 1.15.5
// Board: Adafruit QT Py ESP32-S3 No PSRAM

#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>
#include <BLEClient.h>
#include <BLE2902.h>
#include <Adafruit_NeoPixel.h>
#include <SoftwareSerial.h>

#define SERVICE_UUID        "f10016f6-542b-460a-ac8b-bbb0b2010599"
#define CHARACTERISTIC_UUID "f22535de-5375-44bd-8ca9-d0ea9ff9e410"

// Active motor list matching code/config.py (chain 0-3, addr 0-15)
struct MotorTarget { uint8_t chain; uint8_t addr; };
const MotorTarget SKI_MOTORS[] = {
  {0, 0}, // chest_left
  {0, 1}, // chest_right
  {1, 0}, // left_arm (elbow)
  {1, 1}, // left_arm_2 (wrist)
  {2, 0}, // right_arm
};
const int NUM_SKI_MOTORS = sizeof(SKI_MOTORS) / sizeof(SKI_MOTORS[0]);
const MotorTarget LEFT_ARM_MOTOR  = {1, 0};
const MotorTarget RIGHT_ARM_MOTOR = {2, 0};

const int SKI_FREQ_INDEX = 2; // 170 Hz resonant peak for LRA-X
const unsigned long DISCONNECT_BUZZ_MS   = 2000;
const unsigned long STALE_CMD_TIMEOUT_MS = 2000;

// Onboard BOOT button (GPIO 0, active LOW; an external button can also be wired to GPIO 0 + GND)
const int SKIER_BTN_PIN = 0;
const unsigned long SKIER_BTN_DEBOUNCE_MS = 35;
const unsigned long SKIER_BTN_LONG_MS     = 1500;

// Skier->Guide 1-byte BLE notifications
const uint8_t SKIER_EVT_SLEEP = 0x02;
const uint8_t SKIER_EVT_WAKE  = 0x03;

enum SkierAnim { ANIM_NONE, ANIM_SWEEP, ANIM_SLEEP_CUE, ANIM_WAKE_CUE };

BLECharacteristic *pMotorChar = nullptr;
bool deviceConnected = false;
bool sleeping = false;
bool connParamsRetried = false;
bool staleAlertFired = false;
unsigned long disconnectBuzzUntil = 0;
unsigned long lastWriteMs = 0;
bool motorActive[4][16] = {};

// Non-blocking skier haptic animation state
SkierAnim skierAnim = ANIM_NONE;
unsigned long animStartMs = 0;
int animLastPhase = -1;

// BOOT button state
bool btnPressed = false;
bool btnLongFired = false;
unsigned long btnDownMs = 0;

Adafruit_NeoPixel strip(1, PIN_NEOPIXEL, NEO_GRB + NEO_KHZ800);

const int subchain_pins[4] = {18, 17, 9, 8};
const int subchain_num = 4;
EspSoftwareSerial::UART serial_group[4];

void sendMotorCommand(int serial_group_number, int motor_addr, int is_start, int duty, int freq, int wave) {
  if (serial_group_number < 0 || serial_group_number >= subchain_num) return;
  if (motor_addr >= 0 && motor_addr < 16) {
    motorActive[serial_group_number][motor_addr] = (is_start == 1 && duty > 0);
  }
  if (is_start == 1) {
    uint8_t message[2];
    message[0] = (motor_addr << 1) | 1;
    message[1] = 0x80 | ((duty & 0x0F) << 3) | ((freq & 0x03) << 1) | (wave & 0x01);
    serial_group[serial_group_number].write(message, 2);
  } else {
    uint8_t message = (motor_addr << 1) & 0xFE;
    serial_group[serial_group_number].write(&message, 1);
  }
}

void setSkiMotor(const MotorTarget &m, bool on, int duty) {
  int freq = (SKI_FREQ_INDEX >> 1) & 0x03;
  int wave = SKI_FREQ_INDEX & 0x01;
  sendMotorCommand(m.chain, m.addr, on ? 1 : 0, duty, freq, wave);
}

bool anyMotorActive() {
  for (int g = 0; g < subchain_num; ++g) {
    for (int a = 0; a < 16; ++a) {
      if (motorActive[g][a]) return true;
    }
  }
  return false;
}

void setAllSkiMotors(bool on, int duty) {
  int freq = (SKI_FREQ_INDEX >> 1) & 0x03;
  int wave = SKI_FREQ_INDEX & 0x01;
  for (int i = 0; i < NUM_SKI_MOTORS; ++i) {
    sendMotorCommand(SKI_MOTORS[i].chain, SKI_MOTORS[i].addr, on ? 1 : 0, duty, freq, wave);
  }
  if (!on) {
    memset(motorActive, 0, sizeof(motorActive));
  }
}

void setStatusLed(uint8_t r, uint8_t g, uint8_t b) {
  strip.setPixelColor(0, strip.Color(r, g, b));
  strip.show();
}

void notifyGuide(uint8_t evt) {
  if (!deviceConnected || pMotorChar == nullptr) return;
  pMotorChar->setValue(&evt, 1);
  pMotorChar->notify();
}

void startSkierAnim(SkierAnim anim) {
  setAllSkiMotors(false, 0);
  skierAnim = anim;
  animStartMs = millis();
  animLastPhase = -1;
}

void stopSkierAnim() {
  if (skierAnim != ANIM_NONE) {
    skierAnim = ANIM_NONE;
    animLastPhase = -1;
    setAllSkiMotors(false, 0);
  }
}

void enterSkierSleep(bool notifyPeer) {
  sleeping = true;
  disconnectBuzzUntil = 0;
  staleAlertFired = false;
  setStatusLed(0, 0, 40); // dim blue = sleeping
  startSkierAnim(ANIM_SLEEP_CUE); // left_arm strong -> medium -> weak x1
  if (notifyPeer) {
    notifyGuide(SKIER_EVT_SLEEP);
  }
}

void exitSkierSleep(bool notifyPeer, bool playCue) {
  sleeping = false;
  disconnectBuzzUntil = 0;
  staleAlertFired = false;
  lastWriteMs = millis();
  setStatusLed(0, 255, 0); // green = awake
  if (playCue) {
    startSkierAnim(ANIM_WAKE_CUE);
  } else {
    stopSkierAnim();
  }
  if (notifyPeer) {
    notifyGuide(SKIER_EVT_WAKE);
  }
}

void updateSkierAnim(unsigned long now) {
  if (skierAnim == ANIM_NONE) return;
  unsigned long elapsed = now - animStartMs;

  if (skierAnim == ANIM_SWEEP) {
    const unsigned long stepMs = 180;
    unsigned long sweepEnd = (unsigned long)NUM_SKI_MOTORS * stepMs;
    if (elapsed < sweepEnd) {
      int phase = (int)(elapsed / stepMs);
      if (phase != animLastPhase) {
        setAllSkiMotors(false, 0);
        setSkiMotor(SKI_MOTORS[phase], true, 13); // medium d13
        animLastPhase = phase;
      }
      return;
    }
    // If linked to guide, add a crisp link-OK double-tap on left + right arm
    if (deviceConnected) {
      unsigned long tail = elapsed - sweepEnd;
      int phase = -1;
      if (tail < 120)      phase = 100; // pause
      else if (tail < 220) phase = 101; // tap 1
      else if (tail < 300) phase = 102; // gap
      else if (tail < 400) phase = 103; // tap 2
      if (phase != -1) {
        if (phase != animLastPhase) {
          bool on = (phase == 101 || phase == 103);
          setAllSkiMotors(false, 0);
          if (on) {
            setSkiMotor(LEFT_ARM_MOTOR, true, 13);
            setSkiMotor(RIGHT_ARM_MOTOR, true, 13);
          }
          animLastPhase = phase;
        }
        return;
      }
    }
    stopSkierAnim();
  } else if (skierAnim == ANIM_SLEEP_CUE) {
    // Left arm: strong (d15) -> medium (d13) -> weak (d10) x1 (180 ms each = 540 ms)
    const unsigned long stepMs = 180;
    if (elapsed < 3 * stepMs) {
      int phase = (int)(elapsed / stepMs);
      if (phase != animLastPhase) {
        const int duties[3] = {15, 13, 10};
        setAllSkiMotors(false, 0);
        setSkiMotor(LEFT_ARM_MOTOR, true, duties[phase]);
        animLastPhase = phase;
      }
      return;
    }
    stopSkierAnim();
  } else if (skierAnim == ANIM_WAKE_CUE) {
    // Left arm: weak (d10) -> strong (d15) rising wake confirmation (150 ms each = 300 ms)
    const unsigned long stepMs = 150;
    if (elapsed < 2 * stepMs) {
      int phase = (int)(elapsed / stepMs);
      if (phase != animLastPhase) {
        const int duties[2] = {10, 15};
        setAllSkiMotors(false, 0);
        setSkiMotor(LEFT_ARM_MOTOR, true, duties[phase]);
        animLastPhase = phase;
      }
      return;
    }
    stopSkierAnim();
  }
}

// A release only counts after the pin has read HIGH for SKIER_BTN_RELEASE_MS, so a contact
// glitch in the middle of a long hold can't turn it into a short press (which starts the sweep).
const unsigned long SKIER_BTN_RELEASE_MS = 40;
unsigned long btnUpSinceMs = 0;

void pollSkierButton(unsigned long now) {
  bool rawDown = (digitalRead(SKIER_BTN_PIN) == LOW);
  if (rawDown) {
    btnUpSinceMs = 0;
    if (!btnPressed) {
      btnPressed = true;
      btnLongFired = false;
      btnDownMs = now;
      Serial.println("BTN down");
    } else if (!btnLongFired && (now - btnDownMs) >= SKIER_BTN_LONG_MS) {
      btnLongFired = true;
      Serial.println(sleeping ? "BTN long -> WAKE" : "BTN long -> SLEEP");
      if (sleeping) {
        exitSkierSleep(true, true);
      } else {
        enterSkierSleep(true);
      }
    }
  } else if (btnPressed) {
    if (btnUpSinceMs == 0) btnUpSinceMs = (now == 0) ? 1 : now;
    if ((now - btnUpSinceMs) >= SKIER_BTN_RELEASE_MS) {
      unsigned long held = btnUpSinceMs - btnDownMs;
      Serial.print("BTN up, held ms: ");
      Serial.println(held);
      if (!btnLongFired && held >= SKIER_BTN_DEBOUNCE_MS && !sleeping && disconnectBuzzUntil == 0) {
        // Short press while awake: 5-motor + link self-check sweep
        Serial.println("BTN short -> SWEEP");
        startSkierAnim(ANIM_SWEEP);
      }
      btnPressed = false;
      btnLongFired = false;
      btnUpSinceMs = 0;
    }
  }
}

void gapEventHandler(esp_gap_ble_cb_event_t event, esp_ble_gap_cb_param_t *param) {
  if (event != ESP_GAP_BLE_UPDATE_CONN_PARAMS_EVT) return;
  if (param->update_conn_params.status != ESP_BT_STATUS_SUCCESS && !connParamsRetried) {
    connParamsRetried = true;
    esp_ble_conn_update_params_t conn_params = {};
    memcpy(conn_params.bda, param->update_conn_params.bda, sizeof(esp_bd_addr_t));
    conn_params.min_int = 12;   // 15 ms
    conn_params.max_int = 12;
    conn_params.latency = 0;
    conn_params.timeout = 250;  // 2.5 s supervision timeout (reduces body-shadow false drops)
    esp_ble_gap_update_conn_params(&conn_params);
  }
}

class MyCharacteristicCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *pCharacteristic) {
    String value = pCharacteristic->getValue();
    if (value.length() % 3 != 0) return;
    lastWriteMs = millis();
    staleAlertFired = false;

    bool hasSleepCmd = false;
    bool hasWakeCmd = false;
    bool hasActiveMotor = false;
    for (int i = 0; i < value.length(); i += 3) {
      uint8_t b1 = value[i];
      uint8_t b2 = value[i + 1];
      uint8_t b3 = value[i + 2];
      if (b1 == 0xFF) {
        if (b2 == 0xFE) hasSleepCmd = true;
        else if (b2 == 0xFD) hasWakeCmd = true;
      } else if ((b1 & 0x01) == 1 && (((b3 >> 3) & 0x0F) > 0)) {
        hasActiveMotor = true;
      }
    }

    if (hasSleepCmd) {
      // The guide repeats the sleep command while it sleeps (in case one write was lost),
      // so only play the sleep cue the first time.
      if (!sleeping) enterSkierSleep(false); // plays left_arm strong -> medium -> weak x1
      return;
    }

    if (hasWakeCmd && sleeping) {
      exitSkierSleep(false, false); // re-arms disconnect failsafe & turns LED green immediately
    }

    // Don't let idle all-off keepalives cut off a skier sweep/sleep/wake animation or wake from sleep
    if (!hasActiveMotor && (sleeping || skierAnim != ANIM_NONE)) {
      return;
    }

    if (hasActiveMotor) {
      if (sleeping) {
        exitSkierSleep(false, false);
      } else {
        stopSkierAnim();
      }
      disconnectBuzzUntil = 0;
    }

    for (int i = 0; i < value.length(); i += 3) {
      uint8_t byte1 = value[i];
      uint8_t byte2 = value[i + 1];
      uint8_t byte3 = value[i + 2];
      if (byte1 == 0xFF) continue;

      int serial_group_number = (byte1 >> 2) & 0x0F;
      int is_start = byte1 & 0x01;
      int addr = byte2 & 0x3F;
      int duty = (byte3 >> 3) & 0x0F;
      int freq = (byte3 >> 1) & 0x03;
      int wave = byte3 & 0x01;

      sendMotorCommand(serial_group_number, addr, is_start, duty, freq, wave);
    }
  }
};

class MyServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *pServer, esp_ble_gatts_cb_param_t *param) {
    connParamsRetried = false;
    deviceConnected = true;
    staleAlertFired = false;
    sleeping = false;
    if (disconnectBuzzUntil != 0) {
      disconnectBuzzUntil = 0;
      setAllSkiMotors(false, 0);
    }
    setStatusLed(0, 255, 0);
    lastWriteMs = millis();
    // 7.5-15 ms interval, latency 0, 2.5 s supervision timeout (fewer body-shadow false drops)
    pServer->updateConnParams(param->connect.remote_bda, 6, 12, 0, 250);
  }

  void onDisconnect(BLEServer *pServer) {
    deviceConnected = false;
    if (!sleeping) {
      // Unexpected link loss while skiing -> buzz all motors strong for 2 seconds
      stopSkierAnim();
      setAllSkiMotors(true, 15);
      disconnectBuzzUntil = millis() + DISCONNECT_BUZZ_MS;
      setStatusLed(255, 0, 0);
    } else if (skierAnim == ANIM_NONE) {
      setAllSkiMotors(false, 0);
    }
    BLEDevice::startAdvertising();
  }
};

void setup() {
  Serial.begin(500000);
  pinMode(SKIER_BTN_PIN, INPUT_PULLUP);
  for (int i = 0; i < subchain_num; ++i) {
    serial_group[i].begin(115200, SWSERIAL_8E1, -1, subchain_pins[i], false);
    serial_group[i].enableIntTx(false);
    delay(50);
  }

  strip.begin();
  strip.setBrightness(20);
  setStatusLed(0, 255, 0);

  BLEDevice::init("QT Py ESP32-S3");
  BLEDevice::setCustomGapHandler(gapEventHandler);
  BLEServer *pServer = BLEDevice::createServer();
  pServer->setCallbacks(new MyServerCallbacks());
  BLEDevice::setMTU(128);

  BLEService *pService = pServer->createService(SERVICE_UUID);
  pMotorChar = pService->createCharacteristic(
    CHARACTERISTIC_UUID,
    BLECharacteristic::PROPERTY_READ |
    BLECharacteristic::PROPERTY_WRITE |
    BLECharacteristic::PROPERTY_NOTIFY
  );
  pMotorChar->addDescriptor(new BLE2902());
  pMotorChar->setValue("0");
  pMotorChar->setCallbacks(new MyCharacteristicCallbacks());
  pService->start();

  BLEAdvertising *pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(true);
  BLEDevice::startAdvertising();

  // Power-on self-check: sweep all 5 configured motors once so skier feels power & wiring OK
  startSkierAnim(ANIM_SWEEP);
}

void loop() {
  unsigned long now = millis();
  pollSkierButton(now);
  updateSkierAnim(now);

  if (disconnectBuzzUntil != 0 && (long)(now - disconnectBuzzUntil) >= 0) {
    disconnectBuzzUntil = 0;
    setAllSkiMotors(false, 0);
    setStatusLed(0, 255, 0);
  }
  // Stale-command watchdog: if any motor is vibrating and no BLE write arrived for 2.0 s
  // (e.g., guide controller hung while BLE stayed open), trigger one 2 s all-motors alert then stop.
  if (disconnectBuzzUntil == 0 && skierAnim == ANIM_NONE && !sleeping && !staleAlertFired &&
      anyMotorActive() && (now - lastWriteMs) >= STALE_CMD_TIMEOUT_MS) {
    staleAlertFired = true;
    setAllSkiMotors(true, 15);
    disconnectBuzzUntil = now + DISCONNECT_BUZZ_MS;
    setStatusLed(255, 0, 0);
  }
  delay(20);
}
