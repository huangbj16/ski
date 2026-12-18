# Ski Guide Controller (M5StickS3 + VibraForge)

  - [`firmware/README.md`](firmware/README.md) — merged Arduino C++ **ESP-NOW** firmware (100 m range on Seeed XIAO ESP32S3 + U.FL antenna, `1-MTR PULSE` parking-sensor speed cue, Learning Walkthrough demo, link-lost siren mute, and `t01`–`t06` bench tests).
  - [`ASSEMBLY.md`](ASSEMBLY.md) & [`docs/shirt-mounting-guide.md`](docs/shirt-mounting-guide.md) — `v17` Guide Controller Case + `v14`/`v15`/`v16` Skier VibraForge Case assembly, waterproofing, and allergy-safe shirt mounting.
  - **Pocket Cheat Sheets (2-page landscape PDFs, one per Stop configuration):**
    - [`docs/cheatsheet/ski_cheatsheet_stick_click_stop.pdf`](docs/cheatsheet/ski_cheatsheet_stick_click_stop.pdf) — **Stick-Click Stop** *(Default: Joystick Click = Stop, Front `M5` = E-Stop)*
    - [`docs/cheatsheet/ski_cheatsheet_front_m5_stop.pdf`](docs/cheatsheet/ski_cheatsheet_front_m5_stop.pdf) — **Front-M5 Stop** *(Front `M5` = Stop, Joystick Click = E-Stop)*
  - The instructions below cover the legacy MicroPython BLE firmware in `code/`.

A ski guide holds an M5Stack **StickS3** with a **Joystick Hat** and **Mini Dual Button Unit** (back triggers). Moving the joystick and pressing buttons sends Bluetooth Low Energy (BLE) commands to a **VibraForge** ESP32-S3 Control Unit (QT Py ESP32-S3 or Seeed XIAO ESP32-S3) driving 5 wearable vibration motors (round LRA-X pucks) on the skier.

Because the StickS3 screen is hidden inside the ski case while skiing, **audio (`1 W` built-in speaker)** is the guide's primary status channel and the screen powers off automatically after `10 s` (press side button **`BtnB`** anytime to wake it for `10 s`).

---

## Motor Wiring (Matches `code/config.py`)

Hold the VibraForge Small Control Unit face-up with the **top-right USB-C power port** at top-right (the QT Py/XIAO's left-facing USB-C is for Arduino programming only and does **not** power the motors):

- **Connector 1 (left-top, `chain: 0`):** `chest_left` (`addr 0`) → `chest_right` (`addr 1`)
- **Connector 2 (left-bottom, `chain: 1`):** `left_arm` (`addr 0`, elbow) → `left_arm_2` (`addr 1`, wrist)
- **Connector 3 (right-BOTTOM, `chain: 2`):** `right_arm` (`addr 0`)

> **Safety checks before powering on:**
> 1. Every round puck has a `→` arrow on its cap: **Input is on the left** (small triangle), **Output is on the right**. Reversing input/output can short the driver board.
> 2. All 4-pin JST-SH cables must be **Pin 1→1 (STEMMA QT / Qwiic straight-through)**: fold the cable into a U-shape with both plugs pointing the same way and both silver crimp windows UP — both ends must read **Black – Red – Blue – Yellow** in the same order.
> 3. Power the Control Unit via its **top-right USB-C port** from a USB power bank's female USB-C port (use Trickle-Charge mode if the bank auto-sleeps at low idle current).

---

## Controls, 5-Step Spoken Setup Mode & Opt-In Sleep

- **Back Top (Blue) = Faster** and **Back Bottom (Red) = Slower** in **all** steering modes (including `2-ARM`). On a quick tap, **Faster plays twice** and **Slower plays once** without holding the button (holding repeats continuously; interrupted immediately by the opposite speed button, Stop, E-Stop, or Turn Left in `2-ARM`).
- **Short-press side button `BtnB` (protected inside case):** enters **5-Step Spoken Setup Mode** *(speaks aloud via `/flash/voice/*.wav` + shown on screen; all skier motors stay OFF; auto-cancels after `20 s` idle; set `SETUP_LOCKED = True` in `code/config.py` to lock out on ski day)* — press side `BtnB` again from any step to **Save & Exit** immediately:
  - **Joystick Left / Right:** switch between **Step 1 (Steering)** ↔ **Step 2 (Stop/E-Stop Button)** ↔ **Step 3 (Both Back E-Stop)** ↔ **Step 4 (Left-Arm Speed Cue)** ↔ **Step 5 (Fall Detection)** *(wraps around, so Left once from Step 1 jumps straight to Fall Detection!)*.
  - **Joystick Up / Down** *(or Front `M5`)*: cycle choices inside the current step:
    1. **Step 1 — Steering Style:** `Rabbit hop` → `Motion swipe` → `Two arm` → `Phantom pan` → `Dynamic pan`.
    2. **Step 2 — Stop / E-Stop Button:**
       - **`STICK CLK`** (*"Stick click stop, front E stop"*): **Stick Click** = Stop (`left_arm` fast pulse), **2× Stick Click** = Check/Sleep, **Front `M5`** = E-Stop (click = 1 s buzz, hold = until release).
       - **`FRONT M5`** (*"Front button stop, stick E stop"*): **Front `M5`** = Stop (`left_arm` fast pulse), **2× Front `M5`** = Check/Sleep, **Stick Click** = E-Stop (click = 1 s buzz, hold = until release).
    3. **Step 3 — Both Back Buttons E-Stop:** **`ON`** *(Blue+Red squeezed together ALSO fire E-Stop; default)* or **`OFF`** *(squeezing both simply slows down — Red wins over Blue)*.
    4. **Step 4 — Left-Arm Speed Cue (works in ALL steering modes):**
       - **`1-MTR HI/LO`** (*"One motor, weak or strong"*): solid `d10` = Faster, solid `d15` = Slower on `left_arm`.
       - **`2-MTR SWIPE`** (*"Two motors, elbow to wrist"*): overlapping swipe **elbow (`addr 0`, `d11`) → wrist (`addr 1`, `d15`)** = Faster, **wrist (`d15`) → elbow (`d11`)** = Slower.
       - **`1-MTR RAMP`** (*"One motor, ramp"*): fast intensity sweep **`d0 → d15`** = Faster, **`d15 → d0`** = Slower on `left_arm` (`30 ms`/level, `600 ms` cycle).
    5. **Step 5 — Fall Detection (for snow testing):** `Fall off` → `Impact` → `Freefall impact` → `Impact then still` → `Spin impact` → `Vertical drop` *(applied immediately on Save, no reboot needed)*.
- **Hold side button `BtnB` (`> 1.5 s`):** simulates a lost BLE connection (tests the 2 s all-motors buzz + 2 s guide siren).
- **How to enter Sleep Mode (chairlift / lodge):**
  - **From the guide's StickS3:** after `3 min` idle, the stick plays a 3-note chime (`up-down`). Within `10 s`, **double-click your chosen Stop button** (Stick Click or Front `M5`) → descending `b-boo` on guide + **`left_arm` strong → medium → weak × 1** on skier + QT Py LED dim blue (false disconnect alarms suppressed). Ignore the chime to stay 100% awake. Move the stick or press any button to wake in `< 100 ms`.
  - **From the skier's VibraForge (`BOOT` / `GPIO 0`):** **hold `BOOT` `1.5 s`** to toggle Sleep / Wake — plays **`left_arm` strong → medium → weak × 1** on sleep (or rising `weak → strong` on wake) and **syncs the guide's StickS3 automatically** over two-way BLE `NOTIFY` (`b-boo` / wake tick).
- **Link & motor check anytime:**
  - **Guide:** **double-click your chosen Stop button** outside the sleep-prompt window for a rising chime + 5-motor sweep (immediately cancelled by any turn/stop/E-Stop; low double-bonk if disconnected).
  - **Skier:** automatic **5-motor sweep on power-on**, or **short-press `BOOT`** (`< 1.5 s`) anytime for a 5-motor self-check sweep (+ crisp left+right double-tap at the end if linked to the guide).

### Skier Haptic Outputs
- **Chest (`chest_left` + `chest_right`):** Steering direction (HaptiX Rabbit Hop, Motion Swipe, Phantom Pan, or Dynamic Pan in perceptible `d10–15`)
- **Left arm FASTER *(Back Top / Blue)*:** `1-MTR HI/LO` solid `d10` · OR · `2-MTR SWIPE` elbow (`d11`) → wrist (`d15`) · OR · `1-MTR RAMP` fast `d0 → d15` sweep
- **Left arm SLOWER *(Back Bottom / Red)*:** `1-MTR HI/LO` solid `d15` · OR · `2-MTR SWIPE` wrist (`d15`) → elbow (`d11`) · OR · `1-MTR RAMP` fast `d15 → d0` sweep
- **Left arm single motor (`left_arm`, `addr 0`) rapid pulse (`d15`, `200 ms` on/off, 3 pulses on tap or continuous while held):** **Non-Emergency Stop** *(chosen Stop button; only pulsing cue on left arm — cancelled early by Faster, E-Stop, or double-click)*
- **Right arm (`right_arm`, solid `d15`, at least 1 s or until release, no latch; BOTH arms in `2-ARM`):** **Emergency Stop** *(the other button + optional Both Back)*
- **Left arm strong → medium → weak × 1 (`d15 → d13 → d10`, `540 ms`):** **System Entering Sleep** *(whether triggered by guide or skier)*
- **Left arm strong → medium → weak × 3 (`d15 → d13 → d10` × 3, idle only):** **Guide StickS3 Low Battery (`< 20%` / `< 10%`)** *(guide speaker also plays 3 descending tones + speaks `"Battery low."`)*
- **All motors strong (`d15`, 2 s on disconnect / 5 s on fall):** **BLE Disconnect / Stale Hang (`2 s`) or Fall Alarm (`5 s`)** *(+ loud guide speaker siren/warble)*

### Step 1 — Steering Styles (Joystick = Steering ONLY)

| # | Style | Spoken Name | Behavior |
|---|---|---|---|
| **1** | `RABBIT` | *"Rabbit hop"* | HaptiX Cutaneous Rabbit: 3 crisp `40 ms` taps (`40 ms` gap, `d14–15`) hop across chest (`L-L-R` → `L-R-R` → `R-R-R`); outer/forward speeds up cadence |
| **2** | `SWIPE` | *"Motion swipe"* | HaptiX Apparent Motion: overlapping `L→R` / `R→L` sweep (`80 ms` lead, `73 ms` SOA, `90 ms` land, `d14–15`); outer/forward speeds up tempo |
| **3** | `2-ARM` | *"Two arm"* | Arm-only mode: Joystick Left = solid `d15` on left wrist (`left_arm_2` in `2-MTR SWIPE`, else `left_arm`), Right = solid `d15` on `right_arm` (Up/Down ignored); E-Stop = BOTH arms; Faster/Slower & Stop work identically to chest modes |
| **4** | `PHANTOM` | *"Phantom pan"* | Seiler et al. (EuroHaptics 2020) Phantom Tactile Sensation: simultaneous `chest_left` + `chest_right` power-law (constant-energy) balance mapped into perceptible `d10–15` (pure `d15` at hard L/R) |
| **5** | `DYN-PAN` | *"Dynamic pan"* | Eguchi et al. (EuroHaptics 2022) Dynamic Between-Tactor Display: `1 Hz` trapezoidal perturbation with `100 ms` crossfade ramps between chest motors, dwelling longer on the target side (solid `d15` at hard L/R) |

### Step 2 & 3 — Button Choices (Blue = Faster, Red = Slower ALWAYS)

| Stop Button Choice | Faster (`L d10`) | Slower (`L d15`) | Stop (`L pulse`) | Check / Confirm Sleep | E-Stop (`R`, held) |
|---|---|---|---|---|---|
| **1. `STICK CLK`** | Back Top (Blue) | Back Bot (Red) | **Stick Click** | **2× Stick Click** | **Front `M5`** *(+ Both Back if Step 3 = ON)* |
| **2. `FRONT M5`** | Back Top (Blue) | Back Bot (Red) | **Front `M5`** | **2× Front `M5`** | **Stick Click** *(+ Both Back if Step 3 = ON)* |

### Guide Audio Cues (`1 W` Built-in Speaker)
- **Setup Mode:** spoken voice prompts (`"Setup steering..."`, `"Rabbit hop"`, `"Motion swipe"`, `"Setup buttons..."`, `"Saved"`) — falls back to chirps if `/flash/voice/` isn't uploaded
- **BLE Connected / Link Check OK:** bright rising chime (`2200 → 3100 Hz`)
- **Link Check NO LINK:** low double-bonk (`450 Hz × 2`)
- **Unexpected Disconnect / Stick Fault / Input While Disconnected:** loud 2 s alternating siren (`3400 / 2600 Hz`) — also replays if you press a button or move the joystick while still disconnected (guide-only reminder)
- **3 min Idle Sleep Prompt:** inquisitive 3-note chime (`2000 → 2600 → 2000 Hz`) — confirm within `10 s` to sleep
- **Guide StickS3 Low Battery (`< 20%` / `< 10%`):** 3 slow descending tones + spoken **`"Battery low."`** (every `60 s` / `20 s` while idle; skier also feels `left_arm` `strong → medium → weak × 3`)
- **Confirmed Sleep:** descending chime (`2600 → 1800 Hz`)
- **Wake from Sleep:** single crisp tick (`3000 Hz`)

---

## Files in `code/`

| File | What it does |
|------|--------------|
| `config.py`     | All settings (steering/button/speed defaults, `WATCHDOG_ENABLED`, `SETUP_LOCKED`, timings, motor map). Edit this one. |
| `main.py`       | Main loop: joystick + Dual Button, 5-Step spoken Setup Mode, audio/screen power saving, sleep, BLE. |
| `plans.py`      | 5 Steering Styles (`RABBIT`, `SWIPE`, `2-ARM`, `PHANTOM`, `DYN-PAN`), Stop/E-Stop/Speed choices, 5-Step Setup Mode, sleep. Plain Python. |
| `vibraforge.py` | Encodes VibraForge BLE commands (`170 Hz` LRA-X, `0xFF 0xFE 0x00` sleep) & matches QT Py / XIAO ads. |
| `device.py`     | Reads Joystick HAT, Dual Button (`GPIO 9/10`), NVS settings, `SpeakerCue` (tones + spoken WAVs), and BLE link. |
| `screen.py`     | Draws the body, motors, active Steering + Stop/E-Stop status, and the 5-Step Setup Mode menu. |
| `voice/`        | 26 spoken 16 kHz mono WAV prompts (Setup Mode + `"Battery low."`; `copy to :/flash/voice/`). |
| `CHANGELOG.md`  | Chronological changelog of StickS3 code, HaptiX tuning, safety fixes, and VibraForge firmware. |
| `battery.py`    | Low-battery chirp logic (smoothed; `BATTERY_*` in `config.py`). Plain Python. |
| `falls.py`      | Opt-in fall detection from the StickS3 IMU (`FALL_DETECTOR` in `config.py`, default `"off"`; see `docs/fall-detection.md`). Plain Python. |
| `signals.py`    | Joystick deadzone helper (`to_amount`) & legacy rule helpers. Plain Python. |
| `vibraforge_firmware/` | Ski Arduino sketches (`QT Py ESP32-S3` & `Seeed XIAO ESP32-S3`) + flashing guide. |
| `tests/`        | Laptop unit tests (`plans.py`, `vibraforge.py`, `signals.py`). |

---

## Putting Code on the M5StickS3

The StickS3 needs **UIFlow2** firmware (tested on v2.4.8). Plug it in over a verified **USB-C data cable** (`uvx mpremote devs` should list a port) and run from `code/`:

**One time only** (auto-run `main.py` at boot instead of UIFlow menu — hold Button A on power-up to enter the menu again):
```bash
uvx mpremote resume exec "import esp32; n = esp32.NVS('uiflow'); n.set_u8('boot_option', 0); n.commit()"
```

**Every time you change the code:**
```bash
cd code
uvx mpremote resume cp config.py main.py plans.py signals.py vibraforge.py device.py screen.py falls.py battery.py :/flash/
uvx mpremote resume cp -r voice :/flash/
uvx mpremote resume reset
```

Notes:
- `resume` matters: without it, `mpremote` restarts UIFlow's startup app first and fails.
- `reset` prints an error as the stick disconnects to restart (expected).
- If `cp` fails with `could not exec command`, run it once more.
- To check live logs/errors: `uvx mpremote resume repl`.
- **Before ski day:**
  - **C++ ESP-NOW firmware (`firmware/`):** set **`kWatchdogEnabled = true`** in `firmware/libraries/SkiControl/src/ski_config.h` and reflash the **guide** (reboots the StickS3 if its loop hangs for 10 s; off by default for USB debugging). Reflash the **skier** once too: its watchdog is always on. Full list: `firmware/README.md` → Pre-Snow Checklist.
  - **Legacy MicroPython code (`code/config.py`):** set **`WATCHDOG_ENABLED = True`** (10 s hardware watchdog auto-reboots StickS3 if it ever hangs; once enabled, **hold Front `M5` (`BtnA`) while plugging in USB** to enter UIFlow's menu when copying new code). Optionally set **`SETUP_LOCKED = True`** once snow settings are finalized.
  - **Power banks (skier Control Unit + guide backup):** charge all banks to 100%, plug the skier's VibraForge into the bank's **female USB-C port** (into the Control Unit's **top-right USB-C**, never the QT Py's left USB-C), and enable **Anker Trickle-Charging Mode**: **double-press** the power button until the first LED/dot turns **green** *(note: Anker trickle mode auto-exits after **2 hours**, so re-enable it every ~2 hrs or at lunch; bench-test 5 min at idle to see if your specific Anker model stays awake without it)*.

---

## Flashing the VibraForge Control Unit (Arduino IDE)

See [`code/vibraforge_firmware/README.md`](code/vibraforge_firmware/README.md) for the complete QT Py ESP32-S3 and Seeed XIAO ESP32-S3 flashing steps (including the required **`esp32` core `3.2.1`** version pin, `EspSoftwareSerial 8.1.0`, and `Adafruit NeoPixel 1.15.5`).

---

## Running the Laptop Unit Tests

```bash
python3 -m unittest discover -v -s code/tests
```
