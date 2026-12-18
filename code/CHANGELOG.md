# Ski Guide Controller — Code & Firmware Changelog

Tracks changes to the merged Arduino C++ ESP-NOW firmware (`firmware/`), the legacy M5StickS3 MicroPython BLE controller (`code/*.py`, `code/voice/`), and the skier-side VibraForge Arduino BLE sketches (`code/vibraforge_firmware/`). For CAD enclosure history, see the root `CHANGELOG.md` and `vibraforge-cases/CHANGELOG.md`.

---

## 2026-12-15

### C++ firmware: guide power-button sounds
- Boot tune, power-off tune (firmware takes over the M5PM1 double-click, `kPowerButtonSounds`), and warning beeps while the power button is held. On/off instructions added to the README and cheat sheet. Compiles; not yet tested on hardware.

- Single-click reset is disabled while the firmware is running, so a bumped power button can't reboot the guide mid-run. It is restored during a long hold (program mode), before power-off, and if `loop()` hangs for 3 s.

### C++ firmware: guide can silence the link-lost siren
- Double-click the front M5 button while disconnected. Stays silent through brief reconnects and re-arms once the link has been up for 10 s. Stick-fault and fall alarms are not affected. Host tested; not yet tested on hardware.

### C++ firmware: E-Stop minimum 1 s buzz
- `kEmergencyHoldMs = 1000`: a click buzzes for 1 s, a longer hold buzzes until release. Fixed `clearActiveCues()` cancelling this timer, which made any non-zero value a no-op. Host tests updated. Not yet tested on hardware.

### C++ firmware: LATCH 5S disabled, learning walkthrough, skier wake fix
- **`LATCH 5S` disabled** (`kNumEstopModes = 2`): Setup offers only the two momentary E-Stop modes; a stale saved or configured 3 falls back to mode 1. Latch code stays in place but unreachable.
- **Learning walkthrough** (`ski_demo.h`, `guide.ino`): play all 12 skier cues in order. Start: hold the front M5 button at guide power-on, or hold skier `BOOT` 5 s (guide must have been idle 10 s). In the demo skier `BOOT` tap = next, hold 1.5 s = exit, and any guide control exits. Ends without a restart. Skier sleep/wake now fires on `BOOT` release (hold 1.5-5 s) so the 5 s demo hold never sleeps first. Described as "Page 2" of the Quick Start in `firmware/README.md`.
- **Skier wake fix** (`skier.ino`): on link recovery, if the guide is awake and the skier is still asleep, the skier wakes with the wake cue (previously it stayed asleep, alarms suppressed, until the first motor command).
- Corrected stale "500 ms" link-timeout comments to 350 ms.

### Added Phantom Pan & Dynamic Between-Tactor Steering Modes (Step 1 Options 4 & 5)
- Expanded Step 1 (Steering Style) in `plans.py`, `config.py`, `main.py`, and `screen.py` from 3 to **5 selectable options** so all four major chest directional illusions (plus `2-ARM`) can be A/B tested on the shirt:
  - **4. `PHANTOM` (*"Phantom pan"* — Seiler et al., EuroHaptics 2020, `10.1007/978-3-030-58147-3_42`):** Simultaneous `chest_left` + `chest_right` vibration using constant-energy power-law weights ($\sqrt{1-u}, \sqrt{u}$) mapped into VibraForge's perceptible `d10–d15` band (`0` at hard opposite turn) so perceived intensity stays uniform across the midpoint without dropping into the dead `d1–d8` range.
  - **5. `DYN-PAN` (*"Dynamic pan"* — Eguchi et al., EuroHaptics 2022, `arXiv:2207.07120`):** On-tactor solid `d15` at hard left/right; between-tactor angles use a `1 Hz` (`DYN_PAN_PERIOD_MS = 1000`) trapezoidal local-motion perturbation with `100 ms` (`DYN_PAN_RAMP_MS = 100`) power-law crossfade ramps, dwelling longer on the target side proportional to inverse distance.
- Generated matching 16 kHz mono spoken prompts (`code/voice/steer_4.wav`, `code/voice/steer_5.wav`) and added unit tests (`test_steer4_phantom_power_law_pan`, `test_steer5_dynamic_between_tactor_pan`; **50/50 tests passing**).
- **Removed Emergency Stop latching (`EMERGENCY_HOLD_MS = 0`):** E-Stop now buzzes only while the E-Stop trigger is held (or while a joystick fault persists) and stops immediately on release instead of latching for 1 second.

---

## 2026-12-15

### Ported `PHANTOM`, `DYN-PAN` Steering & Momentary E-Stop to ESP-NOW `firmware/`
- **Two new chest steering styles in `SkiControl` + `guide.ino` (Setup Step 1 now 1..5):**
  - **`PHANTOM` (mode 4, `steer_4.wav` *"Phantom pan"*):** Seiler et al. (EuroHaptics 2020) steady simultaneous power-law balance (`sqrt(1-u)`, `sqrt(u)`) mapped into perceptible `d10–15` (pure `d15` at hard L/R).
  - **`DYN-PAN` (mode 5, `steer_5.wav` *"Dynamic pan"*):** Eguchi et al. (EuroHaptics 2022) `1 Hz` trapezoidal perturbation with `100 ms` power-law crossfade ramps between chest motors, dwelling longer on the target side (solid `d15` at hard L/R).
- **Momentary default E-Stop (`kEmergencyHoldMs = 0`):** Step 3 modes 1 (`BOTH BK: ON`) and 2 (`BOTH BK: OFF`) now act momentarily (active while E-Stop button / Both Back / sustained stick fault is active, stopping immediately on release with no 1 s hold); Step 3 mode 3 (`LATCH 5S`) remains available as the opt-in Bingjian 5 s latched E-Stop.
- Regenerated `firmware/guide/voice_clips.h` (28 clips, 848.4 KiB) and expanded `firmware/tests/host/test_ski_control.cpp` to 14 test suites.
- **Thermal & battery optimizations (`guide.ino`, `skier.ino`, `SkiLink`):** Dropped CPU clock from `240 MHz` to `80 MHz` (`setCpuFrequencyMhz(80)`), replaced busy-spinning `loop()` with FreeRTOS-yielding `delay(2)` (`delay(25)` / `delay(20)` in Sleep), slowed idle all-motors-off TX from `50 Hz` to `20 Hz` (`50 ms`, still `0 ms` immediate on any input/change), enabled `WIFI_PS_MIN_MODEM` during opt-in Sleep Mode (`Link::setLowPower`), and added `temp=%.1fC` (`temperatureRead()`) to `STATS`.

---

## 2026-12-14

### Merged Arduino C++ ESP-NOW Firmware (`firmware/`) + Parking-Sensor Pulse Speed Mode
- **Moved off BLE to ESP-NOW (`firmware/`):** Merged Bingjian's [`huangbj16/ski_guide`](https://github.com/huangbj16/ski_guide) (`SkiLink` ESP-NOW 100 m / ~3 ms RTT radio, `GuideInputs` with JoyStick Hat `unwrap()` int8 wrap-around fix + boot centring + Dual Button 300 µs open-wire unplug check, and `t01`–`t06` bench tests) with our full multi-mode ski control architecture (`firmware/libraries/SkiControl/`, `firmware/guide/guide.ino`, `firmware/skier/skier.ino`). Legacy MicroPython BLE code remains in `code/` as backup.
- **New Speed Mode 4 — `1-MTR PULSE` (Parking-Sensor Accelerando / Ritardando):**
  - Added Step 4 choice #4 (`1-MTR PULSE`, spoken `speed_4.wav`: *"One motor, pulse rate"*) on `left_arm` at crisp `d15` (`170 Hz` resonant carrier):
    - **Faster (Blue):** 5 × `50 ms` taps with shrinking OFF gaps (`180 → 125 → 80 → 45 ms`, 4 Hz → 10.5 Hz accelerando; 2× on tap, repeats while held).
    - **Slower (Red):** 5 × `50 ms` taps with widening OFF gaps (`45 → 80 → 125 → 180 ms`, 10.5 Hz → 4 Hz ritardando; 1× on tap, repeats while held).
  - Unmistakably distinct from the steady `200 ms` ON/OFF Non-Emergency Stop pulse on `left_arm`.
- **Optional Bingjian Latched E-Stop (`Step 3 = LATCH 5S`):**
  - Expanded Step 3 (`E-STOP`) to 3 choices: `1S + BOTH BK` (default), `1S NO BK`, and `LATCH 5S` (spoken `back_estop_3.wav`). In `LATCH 5S`, E-Stop or `350 ms` link loss fires a 5 s all-motors alarm and latches both units across reboots until the guide holds the chosen Stop button for `1 s` (refused while link down or E-Stop held), triggering a 450 ms chest double-tap all-clear.
  - **Skier alarm silence (`BOOT` button):** Pressing `BOOT` (`GPIO 0`) on the skier's control unit immediately silences the 5 s buzz (notifying the guide via `kStatusAlarmSilenced` so the screen switches `E-STOP 5S` → `LATCHED`), while keeping the E-Stop latch active until the guide resets. Documented in `firmware/README.md`.
- **Hardware Safety Fixes & XIAO Improvements:**
  - Verified Dual Button mapping (`G9` yellow = Red/Slower, `G10` white = Blue/Faster; `kDualBtnSwap` toggle in `ski_config.h`).
  - Lowered default StickS3 speaker volume to `180` (~70%, below M5's 75% battery brownout limit).
  - Embedded all 26 spoken WAV clips directly into StickS3 Flash (`firmware/guide/voice_clips.h` via `firmware/tools/gen_voice_header.py`).
  - XIAO skier LED now blinks at `2 Hz` when disconnected, holds steady ON when linked, and turns OFF while sleeping; supports both 5-motor default wiring and 4-motor 1-per-port (`SKI_WIRING_4MOTOR_PER_CHAIN`).
  - Bumped skier→guide `StatusFrame` rate (`kStatusPeriodMs`) from `200 ms` (5 Hz) to `50 ms` (~16.7–20 Hz) and tightened `kLinkTimeoutMs` to `350 ms` (~6–7× status-packet drop margin, faster dropout detection for racers; default E-Stop mode remains non-latched `1S + BOTH BK`).
  - Guide disconnect audio now plays the full 2 s alternating siren on link loss, followed by repeating `180 ms` warbles (`3400/2600 Hz`) every `500 ms` for as long as the link remains disconnected.
  - Fixed unsigned `now - rx_ms` wrap-around race (`ski::elapsedMs()` signed subtraction) in `guide.ino`, `skier.ino`, and `t04`/`t06` bench tests so an ESP-NOW callback timestamp 1 ms ahead of `loop()`'s `now` can never underflow and trigger a false link-loss alarm.
  - Switched ESP-NOW `kChannel` from `1` to `11` (less crowded than default ch 1 around resort Wi-Fi), added `Serial.setTxTimeoutMs(0)` to `skier.ino` (prevents power-bank USB-CDC stalls), git-ignored `firmware/guide/voice_clips.h` (4 MB, auto-generated by `make compile`/`make flash`), and added `5 s` boot-time open-discovery fallback (`Link::clearPeer()`) so spare StickS3/XIAO swaps work on the mountain without a laptop while still locking to the peer once connected.
  - Kept on-wire motor duties at `0` during non-latched `LINK LOST!` (no spurious 5 ms `d15` spike over ESP-NOW on a return-path hiccup; skier's own `350 ms` watchdog handles skier buzz), paused TX during `BtnB` fake-disconnect to test the real skier watchdog end-to-end, and added 2-packet reconnect hysteresis on the guide (keeping the 2 s link-lost siren unchanged).
- **Skier loop watchdog (`firmware/skier/skier.ino`):** always-on `5 s` task watchdog (`kSkierWatchdogTimeoutS` in `ski_config.h`, independent of the guide's `kWatchdogEnabled`). A hung skier loop would otherwise leave motors buzzing and could never raise the link-loss alarm; it now reboots itself (motors off, then the power-on sweep) and prints `Reset reason:` on boot, flagging `WATCHDOG REBOOT` / `PANIC REBOOT`. Compiles clean for XIAO ESP32-S3; not yet flashed or bench-tested. The guide's watchdog is still **off by default**: set `kWatchdogEnabled = true` before ski day.
- **Native Mac C++ Unit Tests (`make -C firmware test`):** 12 comprehensive `clang++ -std=c++17 -Wall -Wextra -Werror` test suites verifying `MotorFrame` protocol, HaptiX `RABBIT`/`SWIPE`/`2-ARM`, all 4 speed modes (including exact accelerando/ritardando gap timings), `LATCH 5S` + `STOP-7` reset refusal, opt-in sleep sync, 5-step setup, fall detectors, battery monitor, and `uint32_t` rollover.

---

## 2026-12-12

### 5-Step Spoken Setup Mode, Elbow↔Wrist Speed Cue & Fixed Back Triggers
- **Fixed Back Triggers (all chest-steering modes):** Back Top (Blue, `GPIO 9`) is always **Faster**, Back Bottom (Red, `GPIO 10`) is always **Slower**; **Non-Emergency Stop** pulses **ONE left-arm motor only (`left_arm`, `addr 0`)** at `d15` (`200 ms` on/off, **3 crisp pulses on tap** via `STOP_HOLD_MS = 1050`, or continues while held; cancelled immediately by Faster, E-Stop, or double-click Check/Sleep).
- **3-Option Left-Arm Speed Cue (`DEFAULT_SPEED_MODE` / Step 4 — works across ALL steering modes including `2-ARM`):** Updated active 5-motor wiring to **2 chest (`chest_left`, `chest_right`), 2 left arm (`left_arm` elbow `addr 0`, `left_arm_2` wrist `addr 1`), and 1 right arm (`right_arm` `addr 0`)** in `config.py` and `SKI_MOTORS[]` in both `.ino` sketches (removed `right_arm_2`; 5 motors = 15 bytes per BLE write).
  - `1-MTR HI/LO` (`speed_mode=1`): solid `d10` (`27%`) Faster / solid `d15` (`100%`) Slower on `left_arm`.
  - `2-MTR SWIPE` (`speed_mode=2`): overlapping apparent-motion swipe (`80 ms` lead, `73 ms` SOA, `90 ms` land, independent timer so steering works simultaneously): **Faster** = **elbow → wrist** crescendo (`d11` 35% → `d15` 100%), **Slower** = **wrist → elbow** decrescendo (`d15` 100% → `d11` 35%).
  - `1-MTR RAMP` (`speed_mode=3`): fast 16-level intensity sweep on `left_arm` (`SPEED_RAMP_STEP_MS = 30`, `SPEED_RAMP_REST_MS = 120`, `600 ms` cycle): **Faster** = `d0 → d15` crescendo, **Slower** = `d15 → d0` decrescendo.
  - **Tap-to-complete speed cues:** On a quick tap, **Faster (Blue) plays twice** (`2×` ramp `1080 ms`, `2×` swipe `466 ms`, or `2×` weak `200 ms` pulses `520 ms`) and **Slower (Red) plays once** (`1×` ramp `480 ms`, `1×` swipe `163 ms`, or `1×` `400 ms` buzz) without holding the button; holding repeats continuously; interrupted immediately by opposite speed, Stop, E-Stop, double-click, or a fresh Turn Left flick in `2-ARM`.
- **Unified `2-ARM` Steering Mode (`steer_mode=3`):** Joystick Left/Right only (Up/Down ignored so pushing Up never mimics E-Stop); Left = solid `d15` on left wrist (`left_arm_2` in `2-MTR SWIPE`, or `left_arm` in 1-motor speed modes); Right = solid `d15` on `right_arm`; E-Stop = BOTH arms (`left_arm` + `left_arm_2` + `right_arm`); Faster, Slower, and 3-pulse Non-Emergency Stop work identically to chest modes.
- **Stop / E-Stop / Check-Sleep Pairing (Steps 2 & 3):**
  - Choose `STICK CLK` (Stick Click = Stop, `2×` Stick Click = Check/Sleep, Front `M5` = instant 1 s E-Stop) or `FRONT M5` (Front `M5` = Stop, `2×` Front `M5` = Check/Sleep, Stick Click = instant 1 s E-Stop).
  - Independent toggle for **Both Back Buttons E-Stop** (`ON` by default: Blue+Red squeeze also fires 1 s E-Stop; `OFF`: Red/Slower wins safely).
- **Skier VibraForge `BOOT` Button (`GPIO 0`), Two-Way BLE `NOTIFY` & Sleep Confirmation (both `.ino` sketches + `device.py` + `main.py` + `plans.py`):**
  - Added `BLE2902` + `PROPERTY_NOTIFY` on both skier sketches and non-blocking CCCD subscription (`_STATE_DISCOVER_DESC` → `_STATE_ENABLE_NOTIFY`, backwards-compatible with stock firmware) in `device.py`.
  - **Power-on & Skier Self-Check:** VibraForge runs a 5-motor startup sweep on power-on, and **short-pressing `BOOT` (`GPIO 0`)** runs the 5-motor self-check sweep anytime (+ crisp left+right arm double-tap at the end if BLE-linked; cancelled immediately by any active guide command, unaffected by idle all-off keepalives).
  - **Skier Sleep / Wake Toggle & Confirmation Feel:** **Long-pressing `BOOT` (`1.5 s`)** toggles Sleep/Wake (with `40 ms` release debounce) and notifies the guide's StickS3 (`0x02` Sleep / `0x03` Wake) so both sides stay in sync (`b-boo` / wake tick on guide). Entering sleep from **either** skier or guide plays **`left_arm` strong (`d15`) → medium (`d13`) → weak (`d10`) × 1** (`540 ms`); skier-initiated wake plays rising `d10 → d15`. While asleep (whether guide- or skier-initiated), the StickS3 periodically re-sends `0xFF 0xFE 0x00` (`SLEEP_RESEND_MS = 1500`) so chairlift BLE reconnects stay asleep silently (suppressing the connected chime while asleep). Guide-initiated wake immediately sends **`WAKE_COMMAND` (`0xFF 0xFD 0x00`)** to turn the skier LED green and re-arm the disconnect failsafe before the first turn.
- **Guide StickS3 Low-Battery Alert (Both Sides):** Below `20%` (every `60 s`) / `10%` (every `20 s`) while idle, the StickS3 plays **3 descending tones + spoken `"Battery low."` (`code/voice/battery_low.wav`)** AND buzzes the skier's `left_arm` **`strong (d15) → medium (d13) → weak (d10)` × 3** (`1940 ms`, immediately cancelled by any active command).
- **Spoken + Visual 5-Step Setup Mode (`code/voice/`, 24 WAVs including `battery_low.wav`):**
  - Single short-press of side button `BtnB` (protected inside case) enters Setup Mode; motors are forced OFF; pressing `BtnB` again from any step immediately saves all 5 settings to NVS (`steer`, `stopbtn`, `bkestop`, `speed`, `fall`), applies Fall Detection live without rebooting, and speaks `"Saved."`.
  - 4-way joystick D-pad navigation: **Left / Right** switches tabs (`Steer ↔ Stop ↔ Back E-Stop ↔ Speed ↔ Fall`, wrapping around); **Up / Down** (or `M5`) cycles choices and speaks each option aloud via `Speaker.playWavFile()` (with chirp fallback if `/flash/voice/` is absent). Auto-cancels without saving after `20 s` idle.
  - Added `SETUP_LOCKED = False` in `config.py` (set `True` to lock out on ski day).

### HaptiX Directional Cues (`arXiv:2303.16805`) & 50 Hz Loop Tuning
- Replaced static amplitude steering (`PULSE-LR`, `FULL15-LR`, `2D-PAN`, `4D-PAN`) after bench testing showed low duties (`d1–d8`) are imperceptible and steady dual-motor amplitude balance blurs on skin.
- Implemented two spatio-temporal illusions in `plans.py` at crisp **`d14–d15`** (`77%–100%`), plus `2-ARM` minimal fallback:
  - **`RABBIT` (Cutaneous Rabbit / Sensory Saltation):** 3 rapid `40 ms` taps (`40 ms` gap, `80 ms` SOA; `100–220 ms` inter-phrase pause) hopping across chest motors (`L-L-R → L-R-R → R-R-R`); outer/forward push increases cadence.
  - **`SWIPE` (Apparent Vibrotactile Motion):** overlapping `L→R` / `R→L` sweep using Israr & Poupyrev's *Tactile Brush* optimal SOA (`80 ms` lead, `73 ms` SOA, `90 ms` land; `90–220 ms` rest).
- Bumped `UPDATES_PER_SECOND` from `30` → **`50 Hz`** (`20 ms`/tick) and exposed all 9 Rabbit/Swipe timing knobs in `config.py`.

### Hardware Bench Debugging & Safety Hardening
- **MicroPython `math.hypot` crash fix:** Replaced `math.hypot()` (absent in UIFlow2 MicroPython v2.4.8) with `math.sqrt()`, which had caused a connect→crash→reboot loop (`P1 NO LINK` + QT Py 2 s buzz). Added `sys.print_exception(e)` to `main.py`'s crash handler.
- **BLE GATT discovery & write reliability (`device.py`):** Removed `gattc_exchange_mtu()` call that raced NimBLE `gattc_discover_services()` with `EBUSY`; added 18-byte 3-byte-aligned chunking, `_IRQ_GATTC_WRITE_DONE` status checks with immediate resend on failure, and quantized duty diffing (`diff_motor_duties`) to prevent analog-jitter BLE spam.
- **Crash, hang & fault protection:**
  - `main.py`: `try/except Exception:` sends all-off and calls `machine.reset()` (leaving `KeyboardInterrupt` uncaught for `mpremote`), plus optional `machine.WDT` (`WATCHDOG_ENABLED = False` for bench testing; **set `True` before skiing**).
  - `plans.py`: `300 ms` debounced Joystick HAT I2C fault decoupled from BLE `LINK LOST!`, triggering 1 s skier E-Stop + 2 s loud guide siren; pressing/moving any control while still disconnected replays the 2 s guide-only disconnect siren (2 s cooldown, zero motor buzz); wrap-safe `ticks_diff`/`ticks_add`.
  - **Opt-in Sleep Mode:** Never auto-sleeps mid-run; after `3 min` idle plays a 3-note chime with a `10 s` confirmation window; confirmed sleep sends `0xFF 0xFE 0x00` (`SLEEP_COMMAND`, safe for stock VibraForge firmware) so skier Control Unit suppresses false chairlift/lodge disconnect alarms.
- **Skier Arduino sketches (`BLE_peripheral_QTPyS3_ski.ino` & `BLE_peripheral_XIAOESP32S3_ski.ino`):**
  - Added `2.5 s` BLE supervision timeout (`updateConnParams(..., 6, 12, 0, 250)`), `2.0 s` stale-command watchdog (Option B: fires one 2 s all-motors alert then stops if writes stall while vibrating), `0xFF 0xFE 0x00` silent sleep (dim blue LED), `onConnect()` cleanup of active disconnect buzz/LED, and chain `0..3` bounds checking.
- **Added IMU Fall Detection (`falls.py`) & Low-Battery Monitor (`battery.py`):** Opt-in BMI270 guide fall detectors (`docs/fall-detection.md`) and smoothed StickS3 battery warning chirps.
- **Audio-first UI & Power Saving:** Auto-off StickS3 screen after `10 s` (`SCREEN_ALWAYS_ON = False`); built-in `1 W` speaker (`2.6–3.4 kHz` resonance) used for all status/alarm cues.
- **Unit Tests (`code/tests/`):** 48 automated laptop unit tests covering `plans.py`, `vibraforge.py`, `signals.py`, `falls.py`, and `battery.py` (`python3 -m unittest discover -v -s code/tests`).
- **Docs:** Added printable foldable pocket reference card (`docs/ski_plans_cheatsheet.pdf` & `.png`) and flashing guide (`code/vibraforge_firmware/README.md`).

---

## Pre-Snow Checklist (Before Dec 21)
- [ ] Flip `WATCHDOG_ENABLED = True` in `code/config.py` and re-copy to StickS3 *(legacy MicroPython/BLE firmware only)*.
- [ ] **C++ ESP-NOW firmware:** set `kWatchdogEnabled = true` in `firmware/libraries/SkiControl/src/ski_config.h` and reflash `guide`; reflash `skier` once to pick up its always-on watchdog (see `firmware/README.md` Pre-Snow Checklist).
- [ ] Once Steering / Buttons / Speed / Fall choices are finalized on snow, optionally set `SETUP_LOCKED = True` in `code/config.py`.
- [ ] Re-flash `BLE_peripheral_QTPyS3_ski.ino` (or `BLE_peripheral_XIAOESP32S3_ski.ino` when Seeed XIAO arrives) so `SKI_MOTORS[]` includes `left_arm_2` (`{1, 1}`).
- [ ] Charge all power banks to 100%; on Anker banks, **double-press the power button** (green LED/dot) to enable **Trickle-Charge mode**, and **re-enable every ~2 hours** (Anker auto-exits trickle mode after 2 hrs). Bench-test 5 min idle to confirm your bank doesn't auto-sleep.
