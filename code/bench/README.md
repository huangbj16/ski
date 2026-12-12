# Power tests

Measures how much current the stick draws, with a USB meter between the Mac
and the stick. Each test switches battery charging **off** while it runs, so
the meter shows only what the stick uses, then switches it back on. The main
program also switches charging on whenever it starts, as a safety net.

| Test    | What runs                                                       |
|---------|-----------------------------------------------------------------|
| `idle`  | Screen on with a countdown, nothing else                        |
| `app`   | The real guide program (the same code as `main.py`)             |
| `radio` | The real guide program + ESP-NOW broadcast of the motor strengths after every update |

Subtract one from the next to see what each part adds.

## Steps

With the stick on a normal data cable, start a test from the top of the repository:

```bash
code/bench/power_test.sh idle
```

The script restarts the stick (clearing anything left over), copies the current
code onto it, starts the test and returns. The test runs on the stick by itself,
so now:

1. Swap to the meter cable. The stick keeps going on its battery while unplugged.
2. Note the meter reading once it settles.
3. Wait for the stick to say **Done. Charging on.**
4. Swap back to the data cable and start the next test:

```bash
code/bench/power_test.sh app
```

```bash
code/bench/power_test.sh radio
```

Each test runs for 3 minutes. For a different length, add the seconds:
`code/bench/power_test.sh radio 120`.

When you're done, restart the stick so the normal program runs again
(press the power button, or `uvx mpremote resume reset`).

## Things to know

- To stop a test early, press the stick's power button. It restarts into the
  normal program, which switches charging back on.
- Don't use Ctrl-C or `mpremote` while a test is running: the stick is busy
  and answers "could not enter raw repl". The script restarts it first, so
  it always works.
- If a test reads close to 0 mA, the stick is running from its battery
  instead of USB while charging is off, and the meter isn't seeing the load.
- `radio` only sends. A real link would also have a receiver on the skier,
  and possibly replies; neither is measured here.
