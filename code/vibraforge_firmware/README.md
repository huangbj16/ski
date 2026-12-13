# VibraForge Control Unit Ski Firmware (Arduino IDE)

Adapted from [`huangbj16/VibraForge`](https://github.com/huangbj16/VibraForge) (`BLE_peripheral_QTPyS3.ino` and `BLE_peripheral_XIAOESP32S3.ino`) with ski-specific additions:
1. **Silent sleep (`0xFF 0xFE 0x00`) & immediate wake (`0xFF 0xFD 0x00`):** stops all motors, turns QT Py LED dim blue (XIAO LED off), plays `left_arm` `strong → medium → weak × 1` confirmation (`540 ms`), and suppresses disconnect alarms during chairlift/lodge breaks. Waking (via `0xFF 0xFD 0x00`, active motor command, or skier `BOOT` long-press) immediately turns the LED green and re-arms the disconnect failsafe.
2. **Skier `BOOT` button (`GPIO 0`) + two-way BLE `NOTIFY` (`BLE2902`):**
   - **Power-on:** automatic 5-motor startup sweep confirms power & wiring.
   - **Short press (`BOOT`):** 5-motor self-check sweep (+ left/right arm double-tap if linked; cancelled immediately by any active guide command).
   - **Long press (`1.5 s`):** toggles Sleep/Wake locally AND notifies the guide's StickS3 (`0x02` Sleep / `0x03` Wake) so both sides stay in sync.
3. **2-second unexpected disconnect failsafe & `2.5 s` BLE supervision timeout:** if BLE drops while `!sleeping`, buzzes all 5 configured ski motors (`SKI_MOTORS[]`) strong (`duty = 15`, `170 Hz`) for `2000 ms`, then stops and resumes BLE advertising.
4. **2-second stale-command watchdog:** if any motor is vibrating and no BLE write arrives for `2000 ms` (e.g., guide hung while BLE stayed open), fires one 2 s all-motors alert then stops.
5. **Bounds checking** on `serial_group_number` (`0..3`).

---

## One-Time Arduino IDE Setup

1. Open **Arduino IDE** (v2.x) → **Settings → Additional boards manager URLs** and add:
   ```text
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
   ```
2. **Boards Manager:** search **`esp32`** by *Espressif Systems* and install version **`3.2.1`** (**CRITICAL — do NOT install `3.3.x`**, which switches to NimBLE and breaks Bluedroid BLE callback compilation).
3. **Library Manager:** install:
   - **`EspSoftwareSerial`** `8.1.0` (by Dirk Kaar / Peter Lerup)
   - **`Adafruit NeoPixel`** `1.15.5` (by Adafruit — needed for QT Py sketch)

---

## Flashing Adafruit QT Py ESP32-S3 (`BLE_peripheral_QTPyS3_ski`)

1. **Unplug the power bank** from the Control Unit PCB's top-right USB-C port (never power both USB-C ports at once).
2. Connect a verified **USB-C data cable** from your Mac to the **QT Py's left-facing USB-C port**.
3. Open `BLE_peripheral_QTPyS3_ski/BLE_peripheral_QTPyS3_ski.ino`.
4. Select **Tools → Board → esp32 → `Adafruit QT Py ESP32-S3 (No PSRAM)`**.
5. Select **Tools → Port → `/dev/cu.usbmodem...`** and click **Upload (`→`)**.
   - *If upload cannot connect:* hold **`BOOT`**, tap **`RESET`**, release **`BOOT`**, re-select the port, click **Upload**, then tap **`RESET`** when done.
6. Unplug from Mac and plug the power bank back into the Control Unit PCB's **top-right USB-C port**.

### NeoPixel Status Colors (QT Py)
- **Green:** ready / active
- **Red (2 s):** unexpected BLE disconnect emergency buzz running
- **Dim Blue:** silent sleep mode (`0xFF 0xFE 0x00` received)

---

## Flashing Seeed Studio XIAO ESP32-S3 (`BLE_peripheral_XIAOESP32S3_ski`)

1. Clip on the XIAO's external **u.FL 2.4 GHz antenna** before powering on.
2. Unplug the power bank from the Control Unit PCB and connect your Mac to the **XIAO's left-facing USB-C port**.
3. Open `BLE_peripheral_XIAOESP32S3_ski/BLE_peripheral_XIAOESP32S3_ski.ino`.
4. Select **Tools → Board → esp32 → `XIAO_ESP32S3`**, plus:
   - **Tools → USB Mode → `USB-OTG (TinyUSB)`**
   - **Tools → Upload Mode → `USB-OTG CDC (TinyUSB)`**
5. Select **Tools → Port → `/dev/cu.usbmodem...`** and click **Upload (`→`)**. *(Zero changes needed on the M5StickS3 — it auto-matches both `QT Py ESP32-S3` and `XIAO ESP32-S3`.)*

---

## Updating `SKI_MOTORS[]` If Your Wiring Changes

Keep `SKI_MOTORS[]` near the top of the `.ino` file synced with `MOTORS` in [`../config.py`](../config.py) so the 2-second disconnect failsafe buzzes every connected motor:

```cpp
const MotorTarget SKI_MOTORS[] = {
  {0, 0}, // chest_left   (CN1, addr 0)
  {0, 1}, // chest_right  (CN1, addr 1)
  {1, 0}, // left_arm     (CN2, addr 0, elbow)
  {1, 1}, // left_arm_2   (CN2, addr 1, wrist)
  {2, 0}, // right_arm    (CN3, addr 0)
};
```
