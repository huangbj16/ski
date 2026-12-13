# VibraForge Control Unit Ski Firmware (Arduino IDE)

Adapted from [`huangbj16/VibraForge`](https://github.com/huangbj16/VibraForge) (`BLE_peripheral_QTPyS3.ino` and `BLE_peripheral_XIAOESP32S3.ino`) with three additions for skiing:
1. **Silent sleep (`0xFF 0xFE 0x00`):** stops all motors and sets `sleeping = true` so walking out of BLE range during a chairlift/lodge break does **not** trigger a false emergency buzz.
2. **2-second unexpected disconnect failsafe:** if BLE drops while `!sleeping`, buzzes all 5 configured ski motors (`SKI_MOTORS[]`) strong (`duty = 15`, `170 Hz`) for `2000 ms`, then stops and resumes BLE advertising.
3. **Bounds checking** on `serial_group_number` (`0..3`).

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
  {1, 0}, // left_arm     (CN2, addr 0)
  {2, 0}, // right_arm    (CN3, addr 0)
  {2, 1}, // right_arm_2  (CN3, addr 1)
};
```
