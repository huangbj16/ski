# Ski Guide Controller

A guide holds an M5Stack **StickS3** with a **Joystick Hat** on top and a
**Dual Button Unit** in its Grove port (the socket on the bottom). The joystick and
buttons tell vibration motors (buzzers) worn by the skier what to do.

The motors aren't wired up yet, so the StickS3 screen shows the wearer from
behind, with each motor drawn as a circle. The circles go from grey (off)
to bright red (full strength).

## Changing what the signals mean

**Only edit [`code/config.py`](code/config.py).** It has five sections:

1. **Strengths and pulses**: names for vibration levels (`weak`, `medium`, `strong`) and
   for on-and-off patterns (`fast`, `slow`).
2. **Profiles**: each profile is a complete setup with its own motors (and where they're drawn
   on screen) and signals ("when the joystick does X, buzz these motors at this strength";
   signals higher in the list win). A signal can also buzz for a fixed time (`"lasts"`)
   or pulse (`"pulse"`).
3. **Switching profiles**: which profiles the side button cycles through, in order.
4. **Fall detection**: which method to use and its thresholds.
5. **Testing**: an optional button that pretends the connection dropped.

If you make a typo (for example a motor name that doesn't exist), the StickS3
shows a "Fix config.py" message with what's wrong.

## The screen

- **Top:** the current profile's name, and a dot that's green when connected and red when not.
- **Top right, beside the head:** the battery, with a lightning bolt while USB power is plugged in.
- **Middle:** the wearer from behind, with a circle for each motor.
- **Bottom:** the signals that are active right now.

## Default behaviour

The five profiles are **Plan 1** to **Plan 5**. Press the **side button (B)** to move to the
next one. Every plan starts with the same two alarms:

- **Connection lost:** all motors, strong, for 2 seconds.
- **Fall detected:** all motors, strong (see below).

| | Direction | Speed (left arm) | Stop (left arm pulses) | Emergency stop (1 second) |
|---|---|---|---|---|
| **Plan 1** | Joystick left/right: 2 chest motors | Top button: speed up (weak). Bottom: slow down (strong) | Joystick down | Joystick up: right arm |
| **Plan 2** | Joystick left/right: 2 chest motors | Joystick forward: speed up. Back: slow down | Joystick click | Either button: right arm |
| **Plan 3** | Joystick left/right/forward: 3 chest motors | Top button: speed up. Bottom: slow down | Joystick click | Both buttons: right arm |
| **Plan 4** | Top button or joystick left: left arm. Bottom or right: right arm | | | Both buttons, or joystick up/down/click: both arms |
| **Plan 5** | Joystick left/right/forward: 3 chest motors | Top button: speed up. Joystick pulled back at all: slow down | Joystick click | Bottom button or both: right arm |

There's no wireless link yet. For now, "connection lost" means the joystick
hat can't be read (for example, it was unplugged). Noticing that a motor has died
will need the motor side to report back, so it isn't possible yet.

## Fall detection

The StickS3's built-in motion sensor watches for falls. There are five methods to choose
from with `FALL_DETECTOR` in `config.py`; the default, `"impact_then_still"`, looks for a hard
jolt followed by the stick lying still. **[docs/fall-detection.md](docs/fall-detection.md)**
summarises the research each method comes from, what it means for skiing, and how to tune it.

## Files

The program is in the [`code/`](code) folder. The `stl/` and `versions/` folders hold the case designs.

| File (in `code/`) | What it does |
|------|--------------|
| `config.py`  | All settings. Edit this one. |
| `main.py`    | The main loop (`Guide.update()`): read the controls, decide, show. Also switches profiles. |
| `signals.py` | Turns joystick and button input into motor strengths, including timed and pulsing signals. Plain Python, no hardware. |
| `falls.py`   | The fall detection methods. Plain Python, no hardware. |
| `device.py`  | Reads the joystick, buttons, motion sensor and battery. Real motor output goes in `set_motor()`. |
| `screen.py`  | Draws the body, motors and text. |
| `tests/`     | Laptop tests for `signals.py`, `falls.py` and the default settings. |
| `bench/`     | Power consumption tests; see [code/bench/README.md](code/bench/README.md). |

Background reading, such as the fall detection research, is in [`docs/`](docs).

## Putting it on the StickS3

The StickS3 needs **UIFlow2** firmware (tested on v2.4.8; flash it with M5Burner if it doesn't have it).
Plug it in over USB and run these from the `code` folder (`cd code`).

**One time only:** tell UIFlow to run `main.py` at power-up instead of showing its startup menu:

```bash
uvx mpremote resume exec "import esp32; n = esp32.NVS('uiflow'); n.set_u8('boot_option', 0); n.commit()"
```

(To get the UIFlow startup menu back, hold button A while resetting or powering on the stick.)

**Every time you change the code:** copy the files over, then restart the stick:

```bash
uvx mpremote resume cp config.py main.py signals.py falls.py device.py screen.py :/flash/
```

```bash
uvx mpremote resume reset
```

Notes:
- `resume` matters: without it, mpremote restarts UIFlow's startup app first and the command fails.
- `reset` prints an error as the stick disconnects to restart. That's expected.
- If a command fails with `could not exec command`, just run it again; the first try sometimes
  catches the stick mid-loop.

## Running the tests on a laptop

From the `code` folder:

```bash
python3 -m unittest discover tests
```
