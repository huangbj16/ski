# Ski Controller Case (v1) — Assembly Instructions

![Figure 1: Assembled Ski Controller Overview](docs/fig1_overview.png)

## 1. Parts & Tools Needed

### 3D-Printed Parts (PETG recommended: 4 walls, 25% gyroid infill, 0.20 mm layers)
- `stl/front_shell.stl` (thumb / joystick side, with wrist-strap lug)
- `stl/back_shell.stl` (finger / dual-button side)
- `stl/joystick_cap.stl` (24 mm concave thumbstick cap)
- `stl/upper_button_plunger.stl` (has a raised horizontal tactile ridge)
- `stl/lower_button_plunger.stl` (smooth rounded face)

### Hardware & Electronics
- 1× **M5StickS3** (plus spare charged unit for slope swaps)
- 1× **M5StickC Joystick HAT**
- 1× **Mini Dual Button Unit** + short **Grove (HY2.0-4P)** cable
- 1× **M3 × 55 mm** 304 stainless socket-head cap screw (hinge pin)
- 1× **M3** 304 stainless nylon-insert locknut (hinge nut)
- 1× **PATIKIL 1.5" stainless spring-loaded toggle latch** (toggle body + catch plate)
- 4× **M2.5 or M3 × 10 mm** 304 stainless pan-head screws + 4× matching **304 stainless nylon locknuts** (latch mounting — use whichever diameter fits your latch holes cleanly)
- 1× **Adjustable camera / GoPro wrist strap**
- 1× **12" latex balloon** (waterproofing for v1)

### Tools
- 2.5 mm hex (Allen) key (for M3×55 mm hinge screw)
- Phillips screwdriver (for latch screws)
- Small needle-nose pliers (to hold locknuts while tightening)

---

## 2. Print Cleanup & Dry-Fit (2 minutes)
1. Remove any tree supports from the hinge knuckles, top hinge access bore, bottom locknut pocket, and wrist-strap lug.
2. Dry-slide the **M3 × 55 mm** screw through each hinge knuckle individually to make sure it spins freely (if snug, spin it back and forth once or chase with a 3.3 mm / 1/8" drill bit by hand).
3. Test-drop the **Upper** and **Lower Button Plungers** from the *inside* of `Back Shell` through their holes — they should slide freely with zero sticking, and their wide inner flange should stop them from falling out.

---

## 3. Assemble the Case Hardware

### Step A: Install the Captured Back Button Plungers

![Figure 2: Back Button Plungers](docs/fig2_back_plungers.png)

1. Hold `Back Shell` with the inside cavity facing you.
2. Insert **`Upper Button Plunger`** (the one with the raised tactile bar) from the **inside** into the **upper** back hole (`Z = 42 mm`).
3. Insert **`Lower Button Plunger`** (smooth face) from the **inside** into the **lower** back hole (`Z = 18 mm`).
   *(Once the Dual Button Unit is seated behind them, both plungers are captive and cannot fall out.)*

### Step B: Assemble the Flush-Recessed Hinge

![Figure 3: Flush-Recessed Spine Hinge Assembly](docs/fig3_flush_hinge.png)

1. Close `Front Shell` and `Back Shell` together along the flat `Y = 0` seam so the 3 hinge knuckles interlock cleanly on the `-X` side.
2. Drop the **M3 × 55 mm** stainless screw straight down through the **top screw-entry bore** on the upper-left shoulder until it passes through all 3 knuckles and appears in the **bottom locknut pocket**.
3. Slide an **M3 nylon locknut** into the **bottom side-entry pocket** (nylon ring facing down/out), hold it with needle-nose pliers, and tighten the screw from the top with a 2.5 mm Allen key until snug — then back off ~1/4 turn so the clamshell swings smoothly without binding. Both the screw head and locknut stay recessed inside the handle.

### Step C: Mount the PATIKIL 1.5" Stainless Toggle Latch
1. With the shells held closed, place the **toggle body** on the flat `+X` pad of `Front Shell` (finger tab pointing toward the front `-Y` face) and the **catch plate** on the flat `+X` pad of `Back Shell`.
2. Insert the 4× stainless screws from the outside, attach the 4× stainless nylon locknuts on the inside cavity wall, and tighten firmly.
3. Test-latch the clamshell a few times to confirm it pulls the seam shut crisply.

### Step D: Attach the Wrist Strap
1. Thread the thin cord loop of your **camera wrist strap** through the bottom wrist-strap lug on `Front Shell` and cinch it through itself (lark's-head knot).

---

## 4. Waterproofing & Installing the Electronics (v1 Balloon Method)

![Figure 4: Internal Electronics Stack](docs/fig4_internal_stack.png)

1. **Assemble electronics:** Plug the **Joystick HAT** firmly into the top Hat2-bus header of the **M5StickS3**. Connect the **Grove (HY2.0-4P)** cable from the bottom of the M5StickS3 to the **Mini Dual Button Unit**, and fold the Dual Button Unit onto the back of the M5StickS3 (buttons facing outward, away from the joystick).
2. **Power on** the M5StickS3 (if your firmware doesn't auto-wake on button press).
3. **Bag in balloon:** Stretch the mouth of a **12" latex balloon** over the Joystick HAT first and gently work the whole hardware stack inside so the **joystick shaft** presses against the rounded tip/side of the balloon and the **balloon neck** exits at the bottom near the Grove cable loop.
4. **Seal the neck:** Squeeze excess air out, twist the balloon neck tightly 3–4 times, fold it over, and tie a simple knot (or secure with a tiny zip-tie / rubber band). Tuck the folded neck into the **14 mm bottom cable pocket** of `Front Shell`.
5. **Seat in case:**
   - Place the bagged stack into `Front Shell` between the internal retention rails, aligning the joystick shaft through the front opening.
   - Verify the two **Back Button Plungers** are seated in `Back Shell`, close the clamshell over the Dual Button Unit, and snap the **PATIKIL toggle latch** shut.
6. **Attach the Joystick Cap:** Press **`Joystick Cap`** firmly onto the joystick shaft from the outside (either gripping directly over the thin latex membrane, or — if you prefer a tighter mechanical fit — snap the cap on first and let the balloon stretch smoothly around the cap's neck). Verify full 360° deflection and center-click!

---

## 5. Pre-Slope Tests & On-Mountain Battery Swap

### Before Your First Ski Day (Freezer + Snow Test)
1. Put a **dry paper towel** inside a balloon instead of electronics, assemble and latch the case, and place it in the **freezer for 2 hours**.
2. Put on your **ski gloves**, unlatch and re-latch it 10–20 times, tug firmly on the wrist strap, and pack it in wet snow / splash it with water.
3. Open it up and confirm the paper towel is bone dry and the hinge/latch/plungers work smoothly cold.

### Swapping a Warm Spare M5StickS3 on the Slope
1. Pop the **PATIKIL toggle latch** open (tool-free) and swing the clamshell open.
2. Pull the Joystick Cap off (if fitted over the latex), slide the bagged stack out, untie/roll back the balloon, unplug the Joystick HAT + Grove cable, plug them into your warm spare M5StickS3 from your inside jacket pocket, re-bag, seat, and latch shut.

---

## 6. Haptic Motor Pockets & On-Slope Placement Testing

### Materials
- **Hypoallergenic KT tape** (for fast, repositionable on-slope testing)
- **Soft knit cloth squares (~`20 × 20 mm`):** cut from an old 100% cotton T-shirt, lightweight merino wool shirt, or **95% cotton / 5% spandex jersey** (~180–200 GSM) — thin so vibrations transmit cleanly, hypoallergenic, and won't fray. *(Non-woven 2"×2" medical gauze pads also work for testing.)*
- **Stretch iron-on hem tape (0.79" / 20 mm)** (for bonding permanent pockets *after* slope testing)
- **Flexible silicone / E6000** (tiny dab at each coin-motor wire exit for strain relief)

### Phase 1: On-Slope Repositionable Testing (KT Tape + Cloth "Band-Aids")
1. **Strain-relieve wires:** Add a tiny dab of flexible silicone or E6000 where the thin leads exit each coin motor and let cure.
2. **Pre-make strips at home:** Cut ~`70 mm` strips of **KT tape** and **round all 4 corners** with scissors (prevents mid-layers from catching and peeling edges). Peel only the center ~20 mm of paper backing and stick a **`20 × 20 mm` soft cloth square** onto the sticky center, leaving the paper backing on the two `~25 mm` sticky wings.
3. **Keep warm:** Carry your pre-made strips in a **warm inside jacket pocket** so the adhesive stays active in freezing temperatures.
4. **Mount on the *outside* of your snug base layer:** Place the coin motor against the outside of your base layer (so the shirt itself acts as a seamless hypoallergenic barrier — no 3D-printed ring, metal, or adhesive touches bare skin), peel the KT tape wings, press down over the motor (cloth center prevents glue from touching the motor or yanking its leads), and **rub firmly for ~10 seconds** to heat-activate the adhesive.
5. **Iterate on the slope:** Peel and re-stick with a fresh warm strip in 5 seconds until you find the clearest haptic positions.

### Phase 2: Permanent Pockets (After Finding the Best Positions)
1. Cut `~30 × 30 mm` squares of **cotton-spandex jersey** (or merino/cotton jersey).
2. Cut thin (`~5 mm`) strips of **stretch iron-on hem tape** along 3 sides (leaving a folded envelope opening on the 4th side so motors slide out before washing).
3. Iron onto the **outside** of the base layer at your tested positions using a **pressing cloth** (test heat on a hidden hem first if the base layer is synthetic spandex).

