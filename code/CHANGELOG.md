# Ski Guide Controller — Code & Firmware Changelog

Tracks changes to the M5StickS3 MicroPython controller (`code/*.py`, `code/voice/`) and the skier-side VibraForge Arduino sketches (`code/vibraforge_firmware/`). For CAD enclosure history, see the root `CHANGELOG.md` and `vibraforge-cases/CHANGELOG.md`.

---

## 2026-12-15

### Added Phantom Pan & Dynamic Between-Tactor Steering Modes (Step 1 Options 4 & 5)
- Expanded Step 1 (Steering Style) in `plans.py`, `config.py`, `main.py`, and `screen.py` from 3 to **5 selectable options** so all four major chest directional illusions (plus `2-ARM`) can be A/B tested on the shirt:
  - **4. `PHANTOM` (*"Phantom pan"* — Seiler et al., EuroHaptics 2020, `10.1007/978-3-030-58147-3_42`):** Simultaneous `chest_left` + `chest_right` vibration using constant-energy power-law weights ($\sqrt{1-u}, \sqrt{u}$) mapped into VibraForge's perceptible `d10–d15` band (`0` at hard opposite turn) so perceived intensity stays uniform across the midpoint without dropping into the dead `d1–d8` range.
  - **5. `DYN-PAN` (*"Dynamic pan"* — Eguchi et al., EuroHaptics 2022, `arXiv:2207.07120`):** On-tactor solid `d15` at hard left/right; between-tactor angles use a `1 Hz` (`DYN_PAN_PERIOD_MS = 1000`) trapezoidal local-motion perturbation with `100 ms` (`DYN_PAN_RAMP_MS = 100`) power-law crossfade ramps, dwelling longer on the target side proportional to inverse distance.
- Generated matching 16 kHz mono spoken prompts (`code/voice/steer_4.wav`, `code/voice/steer_5.wav`) and added unit tests (`test_steer4_phantom_power_law_pan`, `test_steer5_dynamic_between_tactor_pan`; **50/50 tests passing**).
- **Removed Emergency Stop latching (`EMERGENCY_HOLD_MS = 0`):** E-Stop now buzzes only while the E-Stop trigger is held (or while a joystick fault persists) and stops immediately on release instead of latching for 1 second.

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
- [ ] Flip `WATCHDOG_ENABLED = True` in `code/config.py` and re-copy to StickS3.
- [ ] Once Steering / Buttons / Speed / Fall choices are finalized on snow, optionally set `SETUP_LOCKED = True` in `code/config.py`.
- [ ] Re-flash `BLE_peripheral_QTPyS3_ski.ino` (or `BLE_peripheral_XIAOESP32S3_ski.ino` when Seeed XIAO arrives) so `SKI_MOTORS[]` includes `left_arm_2` (`{1, 1}`).
- [ ] Charge all power banks to 100%; on Anker banks, **double-press the power button** (green LED/dot) to enable **Trickle-Charge mode**, and **re-enable every ~2 hours** (Anker auto-exits trickle mode after 2 hrs). Bench-test 5 min idle to confirm your bank doesn't auto-sleep.
