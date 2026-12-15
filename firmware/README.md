# Merged Ski Guide Firmware (M5StickS3 + Seeed XIAO ESP32S3 + ESP-NOW)

This folder merges [`huangbj16/ski_guide`](https://github.com/huangbj16/ski_guide) (ESP-NOW 100 m radio, JoyStick Hat wrap-around fix, Dual Button open-wire check, `t01`–`t06` bench tests) with our full multi-mode ski control system (5-Step Spoken Setup Mode, HaptiX steering, 4 left-arm speed modes including **Accelerando/Ritardando** parking-sensor pulses, bidirectional opt-in Sleep, IMU fall detection, low-battery warnings, and 5-motor wiring).

The previous MicroPython BLE implementation remains untouched in [`../code/`](../code/) as a backup.

---

## Hardware & Wiring

### Guide Unit (M5StickS3)
- **JoyStick Hat (U073)** on the Hat2-Bus (`SDA G8`, `SCL G0`, I2C `0x38`). **Fit only while StickS3 is OFF** (double-click power button); the 8 pins sit in the `GND .. 5V_IN` row with the joystick on the screen side.
- **Unit Dual Button (U025)** on the Grove port: **Yellow (`G9`) = Red (Slower)**, **White (`G10`) = Blue (Faster)** *(verified in `t03`; set `kDualBtnSwap = true` in [`libraries/SkiControl/src/ski_config.h`](libraries/SkiControl/src/ski_config.h) if mounted inverted)*.

### Skier Unit (VibraForge Control Unit + Seeed XIAO ESP32S3)
> **Attach the XIAO's external u.FL 2.4 GHz antenna before powering on!** Power the Control Unit from a USB-C power bank via the PCB's **top-right USB-C port** (never plug both USB-C ports at once).

Default 5-motor layout (`SKI_WIRING_4MOTOR_PER_CHAIN = 0` in [`ski_config.h`](libraries/SkiControl/src/ski_config.h)):
- **CN1 (`D0` / `GPIO 1`, chain 0):** `chest_left` (`addr 0`) → `chest_right` (`addr 1`)
- **CN2 (`D1` / `GPIO 2`, chain 1):** `left_arm` elbow (`addr 0`) → `left_arm_2` wrist (`addr 1`)
  - *Slope hotswap to 1 left-arm motor:* unplug `left_arm_2` (`addr 1`, wrist — the tail of CN2) so `left_arm` (`addr 0`) stays connected, and switch Setup Step 4 off `2-MTR SWIPE` to any 1-motor speed mode (`1-MTR HI/LO`, `1-MTR RAMP`, or `1-MTR PULSE`). No reflashing needed (`2-ARM` Left, Stop, E-Stop, Sleep, and Low-Battery all use `left_arm` `addr 0`).
- **CN3 (`D2` / `GPIO 3`, chain 2):** `right_arm` (`addr 0`)

*(Set `SKI_WIRING_4MOTOR_PER_CHAIN = 1` in `ski_config.h` to match Bingjian's 4-motor 1-per-port layout: `D0` left arm, `D1` left chest, `D2` right arm, `D3` right chest. `2-MTR SWIPE` automatically falls back to `1-MTR RAMP`.)*

---

## One-Time Toolchain Setup (macOS / Linux)

```bash
arduino-cli config init
arduino-cli config add board_manager.additional_urls \
  https://static-cdn.m5stack.com/resource/arduino/package_m5stack_index.json \
  https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index
arduino-cli core install m5stack:esp32@3.3.10 esp32:esp32@3.2.1
arduino-cli lib install "M5Unified@0.3.0" "M5GFX@0.3.0" "EspSoftwareSerial@8.1.0"
```

---

## Build, Test & Flash

All commands run from `firmware/`:

```bash
cd firmware

# 1. Run native Mac/Linux C++ unit tests (no hardware needed)
make test

# 2. First upload to a StickS3 running UIFlow2: hold power button ~2 s until green LED blinks (download mode)
make flash T=guide

# 3. Disconnect StickS3, connect XIAO ESP32S3 (attach u.FL antenna first!)
make flash T=skier
```

### Fixed MAC Pairing + Automatic Spare-Swap Fallback
Out of the box, [`libraries/SkiLink/src/ski_pairing.h`](libraries/SkiLink/src/ski_pairing.h) has all-zero MACs so the two units **auto-learn each other on the bench** immediately. Before skiing, copy the `kGuideMac` and `kSkierMac` lines printed in the serial monitor into `libraries/SkiLink/src/ski_pairing.h` (git-ignored) and re-run `make upload T=guide` and `make upload T=skier` so they link to each other immediately at boot.

**Swapping spare hardware in the field (no laptop needed):** If a paired unit is not heard within **`5 s` of boot** (e.g., you swapped in a spare StickS3 or spare XIAO), the board automatically falls back to open discovery and locks onto the first valid partner that answers — and stays locked to that peer for the rest of the session (never unlocks mid-run; power-cycle to swap again).

### Hardware Bench Tests (`t01`–`t06`)
Bingjian's standalone bench tests are included under `tests/`:
- `make flash T=t01_board_check` — StickS3 buttons, speaker, Grove 5 V, I2C scan, MAC
- `make flash T=t02_joystick_hat` — JoyStick Hat range, drift, wrap check
- `make flash T=t03_dual_button` — Dual Button Red/Blue check & unplug detection
- `make upload T=t04_espnow_skier_stub` + `make flash T=t04_espnow_guide` — ESP-NOW range / RSSI / RTT walk test
- `make flash T=t05_inputs_combined` — Combined stick + buttons test
- `make upload T=t06_poc_skier` + `make flash T=t06_poc_guide` — Minimal end-to-end vibration demo

*(To restore UIFlow2 on the StickS3 later, flash it with M5Burner.)*

---

## Quick Start: Controls, Latched E-Stop & 5-Step Spoken Setup Mode

All 28 spoken voice prompts are embedded directly in StickS3 Flash (`guide/voice_clips.h`, git-ignored and auto-generated by `make compile`/`make flash`; if building from Arduino IDE after a fresh clone, run `make voices` once first). The screen auto-sleeps after `10 s` (press side **`BtnB`** to wake it; set `kScreenAlwaysOn = true` in `ski_config.h` for bench testing).

- **Back Top (Blue, `G10`) = Faster**, **Back Bottom (Red, `G9`) = Slower** in all modes.
- **Short-press side `BtnB`:** enter **5-Step Spoken Setup Mode** (all motors OFF; auto-cancels after `20 s`; press **`BtnB`** again from any step to **Save & Exit** to NVS):
  - **Joystick Left / Right:** switch tabs (`Step 1` ↔ `Step 5`, wraps around)
  - **Joystick Up / Down** *(or Front `M5`)*: cycle options
    1. **Step 1 — Steering:**
       - **`RABBIT`** (*"Rabbit hop"*): 3-tap HaptiX cutaneous rabbit hop across chest (`d14–15`)
       - **`SWIPE`** (*"Motion swipe"*): overlapping HaptiX apparent-motion swipe (`d14–15`)
       - **`2-ARM`** (*"Two arm"*): L/R wrists (`d15`), E-Stop = both arms
       - **`PHANTOM`** (*"Phantom pan"*): Seiler et al. (2020) steady simultaneous power-law balance across chest (`d10–15`, pure `d15` at hard L/R)
       - **`DYN-PAN`** (*"Dynamic pan"*): Eguchi et al. (2022) `1 Hz` trapezoidal dynamic perturbation with `100 ms` crossfade ramps dwelling longer on the target chest side (solid `d15` at hard L/R)
    2. **Step 2 — Stop / E-Stop Button:** `STICK CLK` (Click = Stop, `2×` = Check/Sleep, Front `M5` = E-Stop) · `FRONT M5` (swapped)
    3. **Step 3 — E-Stop Behavior:**
       - **`BOTH BK: ON`** *(default)*: **momentary** E-Stop while held (`right_arm`, or both arms in `2-ARM`; stops immediately on release — no latch); squeezing Blue+Red also fires E-Stop.
       - **`BOTH BK: OFF`**: **momentary** E-Stop on dedicated button only; squeezing Blue+Red slows down (Red wins). No latch.
       - **`LATCH 5S`** *(Latched E-Stop — see Quick Start box below)*.
    4. **Step 4 — Left-Arm Speed Cue (works in all steering modes):**
       - **`1-MTR HI/LO`**: weak `d10` Faster / strong `d15` Slower on `left_arm`.
       - **`2-MTR SWIPE`**: elbow→wrist swipe Faster / wrist→elbow Slower.
       - **`1-MTR RAMP`**: fast `d0 → d15` crescendo Faster / `d15 → d0` decrescendo Slower.
       - **`1-MTR PULSE`** *(parking-sensor cadence)*: 5 crisp `50 ms` taps at `d15` on `left_arm` — **Accelerando** (gaps shrink `180 → 125 → 80 → 45 ms`, 4 Hz → 10.5 Hz) = Faster; **Ritardando** (gaps widen `45 → 80 → 125 → 180 ms`) = Slower. Clearly distinct from the steady `200 ms` on/off Non-Emergency Stop pulse.
    5. **Step 5 — Fall Detection:** `OFF` · `IMPACT` · `FREEFALL` · `IMP+STILL` · `SPIN+IMP` · `VERT DROP` (applied immediately on Save).

### How Latched E-Stop (`LATCH 5S`) Works (Quick Start)
*(Default Step 3 mode is **`BOTH BK: ON`** — momentary E-Stop while held, auto-recovers immediately on release. Only when Step 3 is set to **`LATCH 5S`** does the latch below apply.)*

When Step 3 is set to **`LATCH 5S`**, an E-Stop (dedicated E-Stop button, Both Back squeeze, or `> 350 ms` radio dropout) has **two parts**:
1. **5-second alarm (`E-STOP 5S`):** All motors buzz at full strength (`d15`) for `5 s`.
   - **Skier silence button:** The skier can **quick-press the `BOOT` button on their VibraForge Control Unit at any time** to immediately silence the 5 s buzz (all motors stop within ~15 ms; the guide screen switches from `E-STOP 5S` to `LATCHED`).
2. **Latched lockout (`LATCHED`):** Even after the 5 s buzz ends (or is silenced by the skier), **all normal steering, speed, and slow-stop commands stay locked out on both units** (including across dropouts or reboots) so bumped controls cannot accidentally resume guidance.
   - **To re-alarm:** Pressing E-Stop again restarts the 5 s buzz on all motors.
   - **To reset & resume (Guide only):** Once the link is up and the E-Stop button is released, the guide **holds the chosen Stop button for `1 s`** → guide plays a `1.2 kHz` confirmation beep, the latch clears on both units, and the skier feels a **450 ms chest double-tap ("all clear")** before normal steering resumes. *(Reset is refused with a low `300 Hz` buzz if the link is down or the E-Stop button is still held.)*

- **Hold side `BtnB` (`> 1.5 s`):** simulate lost link.
- **Opt-in Sleep (chairlift / lodge):**
  - **Guide:** after `3 min` idle, 3-note chime plays → double-click chosen Stop button within `10 s` to sleep (`left_arm` `d15 → d13 → d10` cue on skier; link-loss alarm suppressed). Move stick or press any button to wake.
  - **Skier (`BOOT` / `GPIO 0`):**
    - **Press during alarm:** immediately silences the 5 s alarm buzz *(latch stays active until guide resets in `LATCH 5S`)*.
    - **Short press (when awake & not latched):** 5-motor self-check sweep (+ link double-tap if linked).
    - **Hold `1.5 s`:** toggle Sleep/Wake and sync the guide StickS3 automatically over ESP-NOW.
- **XIAO LED:** steady ON = linked & awake · **2 Hz blink** = no link · OFF = sleeping.

---

## Pre-Snow Checklist
- [ ] Copy `kGuideMac` and `kSkierMac` into `firmware/libraries/SkiLink/src/ski_pairing.h` and reflash both boards.
- [ ] **Guide watchdog:** set `kWatchdogEnabled = true` in [`libraries/SkiControl/src/ski_config.h`](libraries/SkiControl/src/ski_config.h) and reflash `guide` (`make upload T=guide`). It is `false` by default so USB debugging stays calm; with it off, a hung StickS3 stays frozen until power-cycled. When on, a loop hang for `kWatchdogTimeoutS` (10 s) reboots the guide. Turn it back to `false` only while bench-debugging.
- [ ] **Skier watchdog:** reflash `skier` once (`make upload T=skier`) so it has the always-on loop watchdog (`kSkierWatchdogTimeoutS = 5`). It needs no setting: a hung skier reboots itself, motors off, then the power-on sweep plays. On boot the serial log prints `Reset reason: ...` and flags `WATCHDOG REBOOT` if that is why it restarted.
- [ ] Optionally set `kSetupLocked = true` in the same `ski_config.h` once snow settings are final, and reflash `guide`.
- [ ] Run `t03_dual_button` to confirm Blue = Faster and Red = Slower in your case orientation (flip `kDualBtnSwap` if needed).
- [ ] Charge USB-C power banks and enable Anker Trickle-Charge mode (double-press power button until green LED; re-enable every ~2 hrs).
