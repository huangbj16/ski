# Fall detection

The StickS3 has a **BMI270** motion sensor: a 3-axis accelerometer (measured in g, where
1 g is gravity) and a 3-axis gyroscope (measured in degrees per second). This page covers
what the research says about detecting falls with that kind of sensor, which methods this
project implements, and how to tune them.

Pick a method in **Setup Mode Step 5** on the guide StickS3, or set the default in [`ski_config.h`](../firmware/libraries/SkiControl/src/ski_config.h) (`kDefaultFallMode`, C++ ESP-NOW firmware in [`ski_falls.h`](../firmware/libraries/SkiControl/src/ski_falls.h)) / [`config.py`](../code/config.py) (`FALL_DETECTOR`, legacy MicroPython code in [`falls.py`](../code/falls.py)).

## What the research does

Wearable fall detection has been studied for about 20 years, mostly to detect older adults
falling at home. Surveys group the methods into two families
([Mubashir et al. 2013](https://doi.org/10.1016/j.neucom.2011.09.037);
[Igual et al. 2013](https://doi.org/10.1186/1475-925X-12-66);
[Usmani et al. 2021](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8347190/);
[Newaz & Hanada 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10255727/)):

1. **Threshold methods.** Look for the physical pattern of a fall with a few "if this number
   goes above X" checks. They're simple, fast, and run on any microcontroller, but they cause
   more false alarms.
2. **Machine-learning methods.** Compute features over a window of readings and feed them to
   a classifier: SVMs, k-nearest neighbours and decision trees in older work, CNNs and LSTMs
   in newer work. These score higher on benchmark datasets such as
   [SisFall](https://doi.org/10.3390/s17010198), but the reviews note the scores mostly come
   from controlled lab settings and don't carry over well to real life. They also need
   labelled training data recorded with the same sensor in the same place on the body.

A fall usually has phases, and most threshold methods look for one or more of them:

| Phase | What the sensor sees |
|---|---|
| Falling | Acceleration drops toward 0 g (weightless) and/or the body rotates fast |
| Impact | A sharp spike in total acceleration, often 2.5 to 4 g or more |
| Afterwards | Little movement, often in a new orientation (lying down) |

Using total acceleration, `sqrt(x² + y² + z²)`, means the checks work whichever way the
sensor is facing.

### Key papers

- **Bourke, O'Brien & Lyons (2007)**, [*Evaluation of a threshold-based tri-axial accelerometer
  fall detection algorithm*](https://doi.org/10.1016/j.gaitpost.2006.09.012), Gait & Posture.
  A single threshold on total acceleration from a trunk-worn sensor separated simulated falls
  from older adults' daily activities. → `impact`
- **Kangas et al. (2008)**, [*Comparison of low-complexity fall detection algorithms for body
  attached accelerometers*](https://doi.org/10.1016/j.gaitpost.2008.01.003), Gait & Posture.
  Compared methods that check fall onset, falling speed, impact and post-fall posture, with
  sensors on the waist, head and wrist. Impact plus posture at the waist did best (97–98%
  sensitivity, 100% specificity). **The wrist was judged unsuitable.** → `impact_then_still`
- **Bourke & Lyons (2008)**, [*A threshold-based fall-detection algorithm using a bi-axial
  gyroscope sensor*](https://doi.org/10.1016/j.medengphy.2006.12.001), Medical Engineering &
  Physics. A trunk gyroscope with thresholds on angular velocity (about 3.1 rad/s ≈ 180°/s),
  angular acceleration and change in trunk angle. → `spin_impact`
- **Li et al. (2009)**, [*Accurate, fast fall detection using gyroscopes and accelerometer-derived
  posture information*](https://www.cs.wm.edu/~gzhou/files/falldetection-bsn09.pdf), BSN.
  A gyroscope stage flags a possible fall, then posture from accelerometers on the chest and
  thigh confirms it. Two stages cut false alarms. → `spin_impact` (two-stage idea)
- **Bourke et al. (2008)**, [*The identification of vertical velocity profiles using an inertial
  sensor to investigate pre-impact detection of falls*](https://research.universityofgalway.ie/en/publications/the-identification-of-vertical-velocity-profiles-using-an-inertia-3/),
  Medical Engineering & Physics 30(7). Thresholding the trunk's vertical (downward) speed
  separates falls from daily activities *before* impact. A
  [related study](https://pure.ul.ie/en/publications/fall-detection-through-vertical-velocity-thresholding-using-a-tri/)
  used a threshold of −1.3 m/s with an accelerometer alone. → `vertical_drop`
- **Analog Devices AN-1023 / Analog Dialogue**, [*Detecting human falls with a 3-axis digital
  accelerometer*](https://www.analog.com/en/resources/analog-dialogue/articles/detecting-falls-3-axis-digital-accelerometer.html).
  Weightlessness, then impact, then stillness, built on the accelerometer chip's own interrupts.
  → `freefall_impact`

## What this means for skiing

- **No published method was found for detecting falls in skiing.** The skiing IMU research
  found is about detecting turns and jumps (for example,
  [turn detection](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6413051/)), not falls.
- **Skiing is far rougher than daily life at home.** Bumps, pole plants and turns all cause
  jolts. **A jump looks exactly like weightless-then-impact**, so `freefall_impact` will go
  off on jumps.
- **The StickS3 is held in the hand**, and Kangas et al. found the wrist the worst place for a
  fall sensor: hands move a lot on their own. Thresholds from trunk-worn studies are only a
  starting point. Expect to tune them, or move the sensor to the body later.
- **Who is falling?** On the guide's stick, this detects the *guide* falling. To detect the
  *skier* falling, the sensor needs to be in the skier's wearable unit.

## The methods in this project

| `FALL_DETECTOR` | Reports a fall when… | Based on | Settings used |
|---|---|---|---|
| `"off"` (shipped default) | never | | |
| `"impact"` | total acceleration > `FALL_IMPACT_G` | Bourke 2007 | `FALL_IMPACT_G` |
| `"freefall_impact"` | weightless (< `FALL_FREEFALL_G` for `FALL_FREEFALL_MS`), then a jolt within `FALL_LEAD_UP_MS` | AN-1023 | `FALL_FREEFALL_G`, `FALL_FREEFALL_MS`, `FALL_IMPACT_G`, `FALL_LEAD_UP_MS` |
| `"impact_then_still"` (recommended first test) | a jolt, then still (within `FALL_STILL_TOLERANCE_G` of 1 g) for `FALL_STILL_MS`, starting within `FALL_STILL_WITHIN_MS` | Kangas 2008 (stillness instead of posture, since the stick is handheld) | `FALL_IMPACT_G`, `FALL_STILL_*` |
| `"spin_impact"` | rotation > `FALL_SPIN_DPS`, then a jolt within `FALL_LEAD_UP_MS` | Bourke & Lyons 2008, Li 2009 | `FALL_SPIN_DPS`, `FALL_IMPACT_G`, `FALL_LEAD_UP_MS` |
| `"vertical_drop"` | suddenly moving down faster than `FALL_DROP_SPEED` m/s | Bourke et al. 2008 (vertical velocity) | `FALL_DROP_SPEED`, `FALL_DROP_FORGET_MS`, `FALL_UP_SMOOTHING_MS` |

Fall detection ships `"off"` by default until tuned on snow; when testing, `impact_then_still` is the best starting choice because a real fall usually ends with the person (and what
they're holding) stopped, while a bump on the run is followed by more skiing.

### How `vertical_drop` works

1. **Find which way is up.** The gyroscope turns the estimate along with the stick, and it's
   gently corrected towards gravity whenever the stick feels about 1 g. Without the gyroscope,
   a quick 90° turn of the wrist looked like a drop. With it, the same turn barely registers.
2. **Measure up/down acceleration.** Take the part of the accelerometer reading that points
   up, and subtract 1 g. That's 0 when still *or moving steadily in any direction*, and −1 g
   when dropping freely.
3. **Add it up into a recent change in vertical speed,** slowly forgetting old movement
   (`FALL_DROP_FORGET_MS`) so small sensor errors don't build up.
4. **Report a fall** when that speed passes `FALL_DROP_SPEED` downwards. Dropping freely
   reaches the default 1.3 m/s in about 0.14 s.

**On a slope:** an accelerometer can't feel steady speed, only changes in speed. Skiing steadily
downhill or across the slope doesn't count, and neither does speeding up sideways, as long as
gravity still points the same way. Getting suddenly faster *downwards* does. The catch is the
same as `freefall_impact`: **any airtime longer than about 0.14 s, such as a jump, counts as
a drop.** Raising `FALL_DROP_SPEED` lets small hops through but reacts later to real falls.

When a method reports a fall, the `"fall_detected"` trigger stays on for `FALL_ALARM_SECONDS`.
The default profiles use it to buzz every motor and show **FALL** on screen.

## Tuning

- **Too many false alarms:** raise `FALL_IMPACT_G`, raise `FALL_STILL_MS`, or lower
  `FALL_STILL_TOLERANCE_G`.
- **Missing real falls:** lower `FALL_IMPACT_G`, or try another method.
- **Sample rate:** impacts are short (tens of milliseconds), so `UPDATES_PER_SECOND` should stay
  around 50 or higher. Most of the studies above sampled at 50–200 per second.

## Not implemented (yet)

- **Machine-learning classifiers.** Possible on the ESP32-S3, but they need recorded,
  labelled ski falls from this sensor to train on. A first step would be logging motion data
  on real runs.
- **Posture checks** (did the body end up lying down?). These need a body-worn sensor.
- **Barometer-based height change**, used in some papers to confirm a drop. The StickS3
  doesn't have a barometer, and on a slope the height drops steadily anyway, so a barometer
  would need the same "sudden change" logic as `vertical_drop`.
