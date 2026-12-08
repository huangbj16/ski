# Ski Guide Controller

A guide holds an M5Stack **StickS3** with a **Joystick Hat**. Moving the joystick
tells vibration motors (buzzers) worn by the skier what to do.

The motors aren't wired up yet, so the StickS3 screen shows the wearer from
behind, with each motor drawn as a circle. The circles go from grey (off)
to bright red (full strength).

## Changing what the signals mean

**Only edit [`config.py`](config.py).** It has five sections:

1. **Strengths**: names for vibration levels (`weak`, `medium`, `strong`) and their numbers.
2. **Profiles**: each profile is a complete setup with its own motors (and where they're drawn
   on screen) and signals ("when the joystick does X, buzz these motors at this strength";
   signals higher in the list win).
3. **Switching profiles**: which profiles the side button cycles through, in order.
4. **Fall detection**: which method to use and its thresholds.
5. **Testing**: an optional button that pretends the connection dropped.

If you make a typo (for example a motor name that doesn't exist), the StickS3
shows a "Fix config.py" message with what's wrong.

## The screen

- **Top:** the current profile's name, and a dot that's green when connected and red when not.
- **Middle:** the wearer from behind, with a circle for each motor.
- **Bottom:** the signals that are active right now.

## Default behaviour

Press the **side button (B)** to switch between the two profiles.

**"5 buzzers"** (the current design): three across the chest, one on each arm.

| Controller action             | Signal       | Motors                      |
|-------------------------------|--------------|-----------------------------|
| Connection lost               | EMERGENCY    | all, strong                 |
| Fall detected                 | FALL         | all, strong                 |
| Push joystick all the way up  | EMERGENCY    | all, strong                 |
| Press front button **A**      | STOP         | right arm, strong           |
| Pull joystick down            | SLOW DOWN    | left arm, strong            |
| Click joystick in             | SPEED UP     | left arm, weak              |
| Nothing (always)              | KEEP PACE    | left arm, medium            |
| Push left (a little / a lot)  | LEFT / SHARP LEFT  | left chest, weak / strong   |
| Push right (a little / a lot) | RIGHT / SHARP RIGHT | right chest, weak / strong |

**"11 buzzers"** (the original design): two stop motors, three across the chest, three down each arm.

| Controller action             | Signal       | Motors                      |
|-------------------------------|--------------|-----------------------------|
| Connection lost / fall / all the way up | EMERGENCY / FALL | all, strong |
| Press front button **A**      | STOP         | both stop motors            |
| Pull joystick down            | SLOW DOWN    | whole chest, strong         |
| Click joystick in             | SPEED UP     | whole chest, weak           |
| Push left (further = further down the arm) | LEFT 1 / 2 / 3 | left arm motor 1, 2 or 3 |
| Push right (same idea)        | RIGHT 1 / 2 / 3 | right arm motor 1, 2 or 3 |

There's no wireless link yet. For now, "connection lost" means the joystick
hat can't be read (for example, it was unplugged).

## Fall detection

The StickS3's built-in motion sensor watches for falls. There are five methods to choose
from with `FALL_DETECTOR` in `config.py`; the default, `"impact_then_still"`, looks for a hard
jolt followed by the stick lying still. **[docs/fall-detection.md](docs/fall-detection.md)**
summarises the research each method comes from, what it means for skiing, and how to tune it.

## Files

| File | What it does |
|------|--------------|
| `config.py`  | All settings. Edit this one. |
| `main.py`    | The main loop: read the controls, decide, show. Also switches profiles. |
| `signals.py` | Turns joystick input into motor strengths. Plain Python, no hardware. |
| `falls.py`   | The fall detection methods. Plain Python, no hardware. |
| `device.py`  | Reads the joystick, buttons and motion sensor. Real motor output goes in `set_motor()`. |
| `screen.py`  | Draws the body, motors and text. |
| `tests/`     | Laptop tests for `signals.py`, `falls.py` and the default settings. |
| `docs/`      | Background reading, such as the fall detection research. |

## Putting it on the StickS3

The StickS3 needs **UIFlow2** firmware (tested on v2.4.8; flash it with M5Burner if it doesn't have it).
Plug it in over USB and run these from this folder.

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

```bash
python3 -m unittest discover tests
```
