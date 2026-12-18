# Merged Ski Guide Firmware (M5StickS3 + Seeed XIAO ESP32S3 + ESP-NOW)

This folder merges [`huangbj16/ski_guide`](https://github.com/huangbj16/ski_guide) (ESP-NOW 100 m radio, JoyStick Hat wrap-around fix, Dual Button open-wire check, `t01`–`t06` bench tests) with our full multi-mode ski control system (5-Step Spoken Setup Mode, HaptiX steering, 4 left-arm speed modes including **Accelerando/Ritardando** parking-sensor pulses, bidirectional opt-in Sleep, IMU fall detection, low-battery warnings, and 5-motor wiring).

The previous MicroPython BLE implementation remains untouched in [`../code/`](../code/) as a backup.

- **Hardware Assembly & Waterproofing (`v17` Guide Case + `v14`/`v15` VibraForge Cases):** [`../ASSEMBLY.md`](../ASSEMBLY.md) & [`../docs/shirt-mounting-guide.md`](../docs/shirt-mounting-guide.md)
- **Printable 2-Page Pocket Cheat Sheets (pick the one matching your Setup Step 2 Stop configuration):**
  - **Stick-Click Stop (Default — `STICK CLK`):** [`../docs/cheatsheet/ski_cheatsheet_stick_click_stop.pdf`](../docs/cheatsheet/ski_cheatsheet_stick_click_stop.pdf)
  - **Front-M5 Stop (`FRONT M5`):** [`../docs/cheatsheet/ski_cheatsheet_front_m5_stop.pdf`](../docs/cheatsheet/ski_cheatsheet_front_m5_stop.pdf)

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
- **CN3 (`D2` / `GPIO 3`, chain 2) or CN4 (`D3` / `GPIO 4`, chain 3):** `right_arm` (`addr 0`) — mirrored to both ports in 5-motor mode so either port drives the right arm.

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

## Quick Start: Controls & 5-Step Spoken Setup Mode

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
       - **`BOTH BK: ON`** *(default)*: E-Stop (`right_arm`, or both arms in `2-ARM`): a click buzzes for 1 s, a longer hold buzzes until release, no latch; squeezing Blue+Red also fires E-Stop.
       - **`BOTH BK: OFF`**: E-Stop on dedicated button only; squeezing Blue+Red slows down (Red wins). No latch.
       - *(`LATCH 5S` is disabled and no longer offered.)*
    4. **Step 4 — Left-Arm Speed Cue (works in all steering modes):**
       - **`1-MTR HI/LO`**: weak `d10` Faster / strong `d15` Slower on `left_arm`.
       - **`2-MTR SWIPE`**: elbow→wrist swipe Faster / wrist→elbow Slower.
       - **`1-MTR RAMP`**: fast `d0 → d15` crescendo Faster / `d15 → d0` decrescendo Slower.
       - **`1-MTR PULSE`** *(parking-sensor cadence)*: 5 crisp `50 ms` taps at `d15` on `left_arm` — **Accelerando** (gaps shrink `180 → 125 → 80 → 45 ms`, 4 Hz → 10.5 Hz) = Faster; **Ritardando** (gaps widen `45 → 80 → 125 → 180 ms`) = Slower. Clearly distinct from the steady `200 ms` on/off Non-Emergency Stop pulse.
    5. **Step 5 — Fall Detection:** `OFF` · `IMPACT` · `FREEFALL` · `IMP+STILL` · `SPIN+IMP` · `VERT DROP` (applied immediately on Save).

- **Hold side `BtnB` (`> 1.5 s`):** simulate lost link.
- **Opt-in Sleep (chairlift / lodge):**
  - **Guide:** after `3 min` idle, 3-note chime plays → double-click chosen Stop button within `10 s` to sleep (`left_arm` `d15 → d13 → d10` cue on skier; link-loss alarm suppressed). Move stick or press any button to wake.
  - **Skier (`BOOT` / `GPIO 0`):**
    - **Press during alarm:** immediately silences an active link-lost buzz.
    - **Short press (when awake):** 5-motor self-check sweep (+ link double-tap if linked).
    - **Hold `1.5 s`, then release:** toggle Sleep/Wake and sync the guide StickS3 automatically over ESP-NOW.
- **XIAO LED:** steady ON = linked & awake · **2 Hz blink** = no link · OFF = sleeping.

> **Silencing the link-lost siren:** once the guide has noticed it, double-click the front M5 button. The siren stays off until the link has been back for 10 s, then re-arms. Stick-fault and fall alarms are not affected.

---

### Turning the guide (StickS3) on and off

| You want to | Do this | You hear |
|---|---|---|
| Turn on | Click the power button once | Rising 4-note tune |
| Turn off | Double-click the power button (put the system to sleep first, or the skier gets the link-lost buzz) | Falling tune, then it powers off |
| Restart | Double-click off, then click on. A single click while it is on does nothing (if the firmware freezes, single-click restart comes back after 3 s) | Falling, then rising tune |
| Program mode | Plug in USB, hold the power button until the green LED blinks, let go. Click once to leave | Fast high beeps while you hold |

The firmware takes over the double-click from the power chip to play the tune. Set `kPowerButtonSounds = false` in `ski_config.h` for plain silent hardware behavior.

## Quick Start, Page 2: Learning Walkthrough (feel every skier cue, in order)

Use this before ski day, or to train a new skier or guide. It plays every signal the skier can receive, one after another, using your saved Setup choices (steering style, stop button, speed style).

**Start it** (either way; the skier unit must be on and linked)
- **From the skier:** hold the skier's `BOOT` button for **5 s** (extra-long). The skier feels a chest double-tap to confirm the request, and the guide starts about 1 s later. The guide ignores the request unless its own controls have been untouched for 10 s, so a bumped `BOOT` can't take over a run in progress (it plays a low refusal buzz).
- **From the guide:** hold the **front M5 button while powering the guide on**, until the screen says `DEMO`.

Each cue starts with a short tick on the guide and lasts 4-7 s. The screen shows the cue name, a body diagram of the firing motors, and `n/12`.

**Controls during the demo**
- **Skier `BOOT` tap:** next cue.
- **Skier `BOOT` hold 1.5 s:** exit.
- **Any guide control** (stick, click, Blue, Red, front button, side B) **exits immediately.** E-Stop and steering are never locked out by a demo started by mistake.
- When all 12 cues are done it returns to normal by itself. No restart, so the skier unit does not see a link loss.

Skier `BOOT` summary (normal use): tap = self-check sweep · hold 1.5 s then release = sleep/wake · hold 5 s = start demo. *(Sleep/wake now fires on release, so a long hold never sleeps the unit on its way to the demo.)*

| # | Cue | What the skier feels |
|---|-----|----------------------|
| 1 | Steer left | Chest-left pattern for your steering style (`RABBIT`, `SWIPE`, `2-ARM` left wrist, `PHANTOM`, `DYN-PAN`) |
| 2 | Steer right | Mirror pattern on the right (`2-ARM`: right wrist) |
| 3 | Faster | Left-arm cue for your speed style, played twice on a tap |
| 4 | Slower | Left-arm cue, played once on a tap |
| 5 | Stop | Three fast, strong pulses on the left arm |
| 6 | E-Stop | Right arm solid and strong, at least 1 s (both arms in `2-ARM`) |
| 7 | Connection check | Each motor buzzes in turn, then a left + right arm double-tap |
| 8 | Low battery | Left arm strong, medium, weak, repeated 3 times |
| 9 | Fall warning | All motors strong for 5 s |
| 10 | Link lost | The guide goes silent on purpose; the skier unit raises its own alarm: all motors strong for 2 s |
| 11 | Sleep | Left arm strong, medium, weak (guide goes quiet) |
| 12 | Wake | Left arm weak, then strong |

**Notes**
- Cues 10-12 are made by the skier unit itself. Cue 10 is the one to learn best: it means "the guide is not reaching you".
- E-Stop in the demo is always the plain non-latching one (`LATCH 5S` is disabled).
- The demo makes the skier unit buzz, so only run it when the skier is not in use. Set `kSkierDemoEnabled = false` in `ski_config.h` to disable the skier-side trigger.

## Pre-Snow Checklist
- [ ] Copy `kGuideMac` and `kSkierMac` into `firmware/libraries/SkiLink/src/ski_pairing.h` and reflash both boards.
- [ ] **Guide watchdog:** set `kWatchdogEnabled = true` in [`libraries/SkiControl/src/ski_config.h`](libraries/SkiControl/src/ski_config.h) and reflash `guide` (`make upload T=guide`). It is `false` by default so USB debugging stays calm; with it off, a hung StickS3 stays frozen until power-cycled. When on, a loop hang for `kWatchdogTimeoutS` (10 s) reboots the guide. Turn it back to `false` only while bench-debugging.
- [ ] **Skier watchdog:** reflash `skier` once (`make upload T=skier`) so it has the always-on loop watchdog (`kSkierWatchdogTimeoutS = 5`). It needs no setting: a hung skier reboots itself, motors off, then the power-on sweep plays. On boot the serial log prints `Reset reason: ...` and flags `WATCHDOG REBOOT` if that is why it restarted.
- [ ] Optionally set `kSetupLocked = true` in the same `ski_config.h` once snow settings are final, and reflash `guide`.
- [ ] Run `t03_dual_button` to confirm Blue = Faster and Red = Slower in your case orientation (flip `kDualBtnSwap` if needed).
- [ ] Charge USB-C power banks and enable Anker Trickle-Charge mode (double-press power button until green LED; re-enable every ~2 hrs).
