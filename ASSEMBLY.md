# Ski Guide & Skier Hardware — Assembly Instructions (`v22` Final PETG Guide Case + `v14`–`v17` VibraForge Cases)

![Assembled v22 Ski Guide Controller Case with Garmin Twist-Lock 12-Bump Joystick Ring, -Y Wrist-Strap Lug & Flexible Hand Guard](guide-case/renders/v22_full_angled.png)

This guide covers printing, assembling, and waterproofing the **`v22` Final Caliper-Verified PETG M5StickS3 Guide Controller Case** ([`guide-case/stl/`](guide-case/stl/)), plus assembling the skier-worn **`v14` VibraForge Control Unit Case (+ `v16` drop-in shims) & `v15`–`v17` Pro Helical Garmin Twist Motor Armor Pods** ([`vibraforge-cases/stl/`](vibraforge-cases/stl/)).

- **Firmware & flashing:** [`firmware/README.md`](firmware/README.md) (merged C++ ESP-NOW 100 m firmware)
- **Skier shirt harness & 10-minute transfer:** [`docs/shirt-mounting-guide.md`](docs/shirt-mounting-guide.md)
- **Pocket Cheat Sheets (print 2-sided landscape):**
  - **Stick-Click Stop (Default — Setup Step 2 = `STICK CLK`):** [`docs/cheatsheet/ski_cheatsheet_stick_click_stop.pdf`](docs/cheatsheet/ski_cheatsheet_stick_click_stop.pdf)
  - **Front-M5 Stop (Setup Step 2 = `FRONT M5`):** [`docs/cheatsheet/ski_cheatsheet_front_m5_stop.pdf`](docs/cheatsheet/ski_cheatsheet_front_m5_stop.pdf)

---

## 1. Guide Controller Case (`v17`) — Parts & Slicer Settings

### Recommended FDM Slicer Settings (Prusa MK4IS / Bambu — **100% Zero Supports**)
- **Material:** **PETG** (stays tough in freezing temperatures; avoid brittle PLA)
- **Nozzle / Layer / Strength:** `0.4 mm` nozzle, `0.20 mm` layers, `4` perimeters/walls, `25%` gyroid infill
- **Supports:** **`None`** globally on **every** STL (all 12 files in `guide-case/stl/` are pre-oriented flat on `Z = 0` with `≤ 45°` self-supporting overhangs)
- **Brim:** **`Outer brim only`** (`10 mm` on `front_shell.stl` & `back_shell.stl`; `5 mm` on `hand_guard.stl` & small parts) with **`0.0 mm` brim separation gap** (never `Outer and inner brim`, which fills underside pockets)
- **MK4IS PETG reliability tuning:** Extrusion multiplier `1.00`, Travel speed `200 mm/s`, Default/Perimeter/Infill acceleration `≤ 2000 mm/s²`, straight `0.4 mm` Z-hop (ramping lift OFF)
- **Cooling note for `joystick_cap.stl`:** Print `joystick_cap.stl` **on the same plate as the shells** (or as 2 spaced copies with `85%` max cooling fan) so its narrow upper bayonet stem has time to solidify between layers.

### 3D-Printed Parts ([`guide-case/stl/`](guide-case/stl/))
- `front_shell.stl` (`×1`) — thumb / joystick side with integrated rear joystick anti-tilt rails + slide-up runway, `+20 mm` right-hand palm-heel swell, flush `-Y` lower-front wrist-strap lug, snap-captive Front `M5` & guarded side-button pockets, top push-fit guard socket, and `-Y` front-entry top-latch M3 nut slots
- `back_shell.stl` (`×1`) — finger / dual-button trigger side with full-height (`Y = +8.15 mm`) rigid `Dual Button` white-housing stop rails (`18.9 mm` inner channel around the `17.78 × 4.09 mm` white stadium collar), deepened `16.90 mm` snap-captive `Z`-flange plunger pockets for the `15.13 → 14.35 mm` Red/Blue caps, coaxial `-X` bottom-hinge screw tunnel, diagonal `-X` USB-C cord keeper tongue, and `-X` side-entry top-latch M3 nut slots
- `joystick_cap.stl` (`×1`) — inner **`Ø 15.5 mm` Garmin twist-base `Firm-Click` cap** (`Ø 10.2 mm` internal anti-tilt shoulder + `Ø 9.0 mm` keyhole snap head + `4.52×3.46 → 4.32×3.26 mm` double-flat post socket + two `45°` helical bayonet lugs & click-detent beads)
- `joystick_cap_wide_crown.stl` (`×1`, *recommended raised-bump mitten ring*) — open-center **`Ø 24.0 mm` 12-bump Garmin twist-lock ring** (prints back-face down so all 12 `0.80 mm` tactile bumps stand proud on top; twists `~45°` clockwise onto `joystick_cap.stl` with a crisp click detent and zero wobble!)
- `joystick_cap_cup18.stl` (`×1`, *optional spare*) — swappable 1-piece monolithic **`Ø 18.0 mm` deep-concave** `Firm-Click` thumbstick
- `joystick_retaining_clip.stl` (`×1`) — **`Ø 27.2 × 21.3 × 2.05 mm` Double-D** anti-tilt planar glide skirt with horizontal keyhole push-through / spring-jaw snap socket and `0.53 mm` front shoulder seat
- `upper_button_plunger.stl` (`×1`) — snap-captive `Z`-flange upper back trigger paddle (**raised horizontal tactile ridge** → **Faster / Blue**)
- `lower_button_plunger.stl` (`×1`) — snap-captive `Z`-flange lower back trigger paddle (**smooth rounded face** → **Slower / Red**)
- `front_m5_button_flush.stl` (`×1`, *recommended default*) — snap-captive, air-gapped Front `M5` (`BtnA`) plunger recessed `~1.6 mm` sub-flush inside the palm swell *(or optional proud `front_m5_button_protruding.stl`)*
- `side_power_button.stl` (`×1`) — snap-captive `~0.75 mm` sub-flush plunger (`6.6 × 8.4 mm` face, front-flap nose) for the `-X` left M5StickS3 Power button
- `side_program_button.stl` (`×1`) — snap-captive `~0.75 mm` sub-flush plunger (`6.6 × 11.4 mm` face, front-half nose) for the `+X` right M5StickS3 `BtnB` (Setup / Screen Wake) button
- `hand_guard.stl` (`×1`, *optional*) — removable `25°` open-bottom `35 mm` flexible `4.6 mm` PETG leaf-spring back-of-hand guard (`12.6 → 24.6 mm` width flare) with top split-fork snap tenon

### Hardware, Electronics & Tools
- `1×` **M5StickS3** (plus a charged warm spare in an inside jacket pocket for slope swaps)
- `1×` **M5StickC Joystick HAT (`U073`)**
- `1×` **Mini Dual Button Unit (`U025`)** + short **Grove (`HY2.0-4P`)** cable
- `1×` **`M3 × 30 mm`** 304 stainless socket-head cap screw + `1×` **M3** 304 stainless nylon-insert locknut *(bottom horizontal captive hinge)*
- `1×` **PATIKIL 1.5" stainless spring-loaded toggle latch** (toggle body + catch plate)
- `4×` **`M3 × 10 mm` (or `M3 × 12 mm`)** 304 stainless screws + `4×` **M3** 304 stainless nylon-insert locknuts *(top plateau latch mounting)*
- `1×` **Adjustable camera / GoPro wrist strap** (`≤ 8.5–9.0 mm` thin cord loop)
- **Unlubricated latex condoms** (recommended for thin, supple joystick feel) or **12" latex balloons** + **small zip-ties** *(v1 waterproofing)*
- *Optional:* External **USB-C power bank + USB-C cable** (`≤ 3.5–4.2 mm` flexible cord OD; `25.8 mm` plug boot stays inside the `55 mm` lower pocket)
- **Tools:** `2.5 mm` hex (Allen) key, Phillips screwdriver (for M3 latch screws), deburring tool / flush cutters (for peeling outer brims)

---

## 2. Print Cleanup & Sacrificial Diaphragm Punch-Out (2 minutes)

1. **Peel outer brims:** Remove the `Outer brim` from the base of both shells, `hand_guard.stl`, and the small control parts. Confirm every plunger bore and pocket rim is smooth and burr-free.
2. **Punch out the 4 top-latch sacrificial bridge diaphragms:** The 4 M3 latch holes on the flat `+Z` top plateau (`Z = 88.0 mm` — 2 on `Front Shell`, 2 on `Back Shell`) have a single-layer **`0.20 mm` sacrificial PETG bridge diaphragm** (`Z = 83.8..84.0 mm`) so the 6-sided hex nut sockets below print cleanly without supports. Push a `2.5 mm` Allen key firmly straight down through each of the 4 top holes (or twist a `3.2–3.5 mm` drill bit by hand) to clear the thin film.
3. **Dry-check the bottom hinge bore:** Slide the **`M3 × 30 mm`** screw through the bottom horizontal hinge knuckles of `Front Shell` and `Back Shell` individually to verify a smooth slip fit.

---

## 3. Assemble the Guide Case (`v21`)

> **Important:** Snap all 5 self-captive buttons and the Double-D keyhole joystick cap into `Front Shell` and `Back Shell` **before** inserting the electronics stack. Once clicked past their entry bumps, none of the buttons will fall out when you open the case on the slope.

### Step A: Install `Front Shell` Controls (Double-D Keyhole Joystick + Snap-Captive Front & Side Buttons)

![Front Shell Interior — Double-D Keyhole Skirt, Rear Anti-Tilt Rails & Snap-Captive Pockets](guide-case/renders/v21_front_inside_back.png)

1. **Zero-Tilt Double-D Skirt + Horizontal-Keyhole Joystick Assembly:**
   - Hold **`Joystick Retaining Clip`** (`Ø 27.2 × 21.3 × 2.05 mm` Double-D skirt, with its shallow `0.53 mm` stadium recess facing **forward `-Y`** into `Front Shell`) **sideways** (`21.3 mm` flats across `X`), angle it **`~15°`** to drop cleanly past the `21.0 mm` lower `M5StickS3` cradle ribs onto the `27.9 mm`-wide lower pocket runway (`Z ≈ 35 mm`), **spin it `90°` flat** inside the pocket so its `27.2 mm` curved wings are horizontal (wide `Ø 9.5 mm` keyhole circle on the **`-X` left**), and **slide it straight up (`+Z`)** under both `±9.0 mm` upper anti-tilt rails.
   - Slide the skirt **`+3.4 mm` to the Right (`+X`)**, poke **`Joystick Cap`** (`joystick_cap.stl`) inward from the **outside (`-Y`)** at the **Left (`-X`)** edge of the `Ø 15.6 mm` hole so its `Ø 9.0 mm` inner head passes straight through the skirt's `Ø 9.5 mm` keyhole entry, and **push both the skirt and cap to center (`X = 0`)** until the spring jaws **click** around the `Ø 6.2 mm` neck (`Ø 10.2 mm` shoulder seated flush inside the skirt).
   - Drop **`Joystick Cap Wide Crown`** (`joystick_cap_wide_crown.stl`, `12` raised bumps facing out) over `Joystick Cap` turned **`~45°` counter-clockwise**, then **twist `~45°` clockwise** until the `45°` helical cones draw tight and **click** against the clockwise stops!
2. **Snap-Captive Front `M5` Plunger:** From the **inside** of `Front Shell`, push **`Front M5 Button Flush`** (or `Protruding`) outward into the lower-front pocket (`Z = 10.5 mm`) until its flex-slotted flange **clicks past** the two side snap bumps — then verify it glides freely with zero rubbing.
3. **Snap-Captive Guarded Side Buttons:** From the **inside** of `Front Shell`:
   - Push **`Side Power Button`** (`6.6 × 8.4 mm` face, nose toward `-Y` front) outward into the **left (`-X`)** pocket (`Z = 8.5 mm`) until it clicks past the entry ribs.
   - Push **`Side Program Button`** (`6.6 × 11.4 mm` face, nose toward `-Y` front) outward into the **right (`+X`)** pocket (`Z = 24.0 mm`) until it clicks past the entry ribs.

### Step B: Install `Back Shell` Snap-Captive Trigger Plungers

![Back Shell Interior — Full-Height Y = +8.15 mm White-Housing Rails, Deepened 16.9 mm Snap-Captive Pockets & -X Hinge Tunnel](guide-case/renders/v21_back_inside_angled.png)

1. Hold `Back Shell` with the inside cavity facing you.
2. Push **`Upper Button Plunger`** (**raised horizontal tactile ridge** → **Faster / Blue**) outward between the `X = ±9.45 mm` full-height rails at `Z = 46.5 mm` until its flex-slotted `Z`-flange **clicks past** the side snap ribs.
3. Push **`Lower Button Plunger`** (**smooth rounded paddle** → **Slower / Red**) outward at `Z = 25.5 mm` until it **clicks past** the side snap ribs. Confirm both plungers glide `~1.5 mm` freely with zero friction and stay captive when `Back Shell` is turned upside-down.

### Step C: Assemble the Offset Bottom Horizontal `M3 × 25 mm` Hinge (`Z = -56.0 mm`)
1. Mate `Back Shell`'s center knuckle (`X = +3.1..+13.3 mm`) between `Front Shell`'s two outer bottom knuckles (`X = -3.8..+23.4 mm`).
2. Press `1×` **M3 nylon locknut** (or standard M3 nut) into `Front Shell`'s **`+X` right-side 6-sided horizontal hex socket** (`4.2 mm` deep).
3. Slide an **`M3 × 25 mm` stainless socket-head screw** + `2.5 mm` Allen key straight through `Back Shell`'s **coaxial `-X` left access tunnel** into `Front Shell`'s counterbore and tighten into the `+X` nut until snug — then **back off `~1/4` turn** so the clamshell swings freely `0–120°`. *(The diagonal `-X` USB-C cord slot at `(-9.6, 0)` stays completely outside the hinge so the power cord lifts in and out without removing the hinge bolt!)*

### Step D: Mount the Top PATIKIL 1.5" Stainless Toggle Latch (`+Z` Top Plateau, `Z = 93.5 mm`)
1. **Slide in the 4 captive M3 nuts (horizontal side/front-entry closed-hex nut slots with ceiling sag-relief channels):**
   - **`Front Shell` (2 catch-plate holes):** Slide `2×` **M3 nuts** straight into the **two `-Y` front-entry hex slots** (`X = ±6.985, Z = 85.6..90.1 mm`) until each seats against its closed `120°` hex V-stop directly beneath its top screw hole.
   - **`Back Shell` (2 toggle-body holes):** Slide `2×` **M3 locknuts (or standard nuts)** straight into the **two `-X` left side-entry hex slots** (`Y = +9.40 & +23.62, Z = 84.5..89.5 mm`) until each seats against its closed hex V-stop at `X = 0`.
2. **Bolt the latch on from the top (`Z = 93.5 mm`):**
   - Place the **catch plate** on `Front Shell`'s flat top plateau (hook facing `-Y` toward the joystick) and thread in `2×` **`M3 × 10–12 mm`** stainless screws (punching right through the `0.20 mm` sacrificial diaphragms).
   - Place the **toggle latch body** on `Back Shell`'s flat top plateau (2 outer holes, skipping middle rivet) and thread in `2×` **`M3 × 10–12 mm`** stainless screws.
3. Close the clamshell and clasp the top latch — all 4 `±X` tongue-and-groove side rails interlock with **zero seam gap**.

### Step E: Attach the Wrist Strap (`-Y` `Front Shell` Base) & Optional Flexible `Hand Guard`
1. **Wrist strap (`Front Shell` `-Y` bottom):** Thread the thin cord loop of your camera wrist strap through the flush **lower-front (`-Y`) wrist-strap slot on `Front Shell`** (`Z = -60.0..-51.5 mm`, below the palm swell — tethering `Front Shell` directly!) and cinch a lark's-head hitch.
2. **Removable Mitten-Contoured Flexible `Hand Guard` (`hand_guard.stl`, optional):** Push the reinforced top split-fork snap tenon straight into `Front Shell`'s upper `25°` diagonal socket boss (`Z = 77.8 mm`) until it clicks home (`Back Shell` swings open `0–120°` freely with the guard installed; pinch through the boss window to remove).

---

## 4. Waterproofing & Installing the Guide Electronics (`v17` Condom / Balloon Method)

> **CRITICAL — Power OFF Before Plugging/Unplugging the JoyStick HAT:**
> Always turn the M5StickS3 **completely OFF** (double-click the left-side Power button) before fitting or removing the **JoyStick HAT (`U073`)**. The Hat2-Bus shares ESP32-S3 strap pin `G0` (`SCL`), and hot-plugging can glitch I2C or drop the board into download mode.

1. **Assemble electronics (StickS3 OFF):**
   - Plug the **JoyStick HAT** onto the top `2×8` Hat2-Bus header (its 8 pins sit in the `GND .. 5V_IN` row with the joystick on the screen side).
   - Connect the short **Grove (`HY2.0-4P`)** cable from the bottom of the StickS3 to the **Mini Dual Button Unit**, routing the Dual Button onto the back of the StickS3 with its **Grove port pointing down (`-Z`)** and buttons facing outward (`+Y`, away from the joystick): **Blue at Top (`Faster`)**, **Red at Bottom (`Slower`)** *(confirm once with `t03_dual_button`; flip `kDualBtnSwap = true` in `ski_config.h` if physically inverted)*.
   - *(Optional external USB-C power bank):* Plug your caliper-checked USB-C cable into the bottom of the StickS3 now.
2. **Power ON hands-off (`1 s` boot auto-centering):**
   - Single-click the StickS3 left-side Power button to turn it ON while keeping your fingers **completely off the joystick shaft for `~1 second`** so the `32`-sample startup centering routine records true neutral.
3. **Wrap & seal in unlubricated condom (or 12" balloon):**
   - Roll an **unlubricated latex condom** (or stretch a 12" latex balloon) cleanly over the Joystick HAT, StickS3, and folded Dual Button stack so the closed tip sits over the top and the open neck extends down into the lower cable zone.
   - Leave a **small puff of loose latex slack** right around the bare `4.0 × 3.04 mm` joystick shaft so full `±4.2 mm` lateral travel and center-click never stretch the membrane tight.
   - Twist the latex neck below the Grove cable loop (or around the exiting `3.5 mm` USB-C cord jacket below the `25.8 mm` USB-C boot) and cinch tightly with a **small zip-tie** (or overhand knot). The extended **`55.0 mm` lower cable pocket** provides `29.2 mm` of strain-free room below the USB-C boot.
4. **Mate joystick post into captive `Joystick Cap` & latch shut:**
   - Open the clamshell (`Joystick Cap` is already upright and captive inside `Front Shell`).
   - Angle the wrapped stack between `Front Shell`'s internal X-rails and **press the condom-wrapped double-flat joystick shaft straight into the back of `Joystick Cap`'s `4.70 × 3.74 mm` double-flat socket**. *(Once engaged on the double-flat post, `Joystick Cap` cannot twist back to its `90°` bayonet unlock angle!)*
   - If using an external USB-C cord, lay the cord into `Front Shell`'s coaxial bottom `4.5 mm` U-slot (`Y = -9.9 mm`).
   - Seat the wrapped **Mini Dual Button Unit** between `Back Shell`'s X-rails and Z-stops (`Z = 5.5..54.5 mm`), tuck the zip-tied latex tail neatly into the `55 mm` bottom cable pocket, swing `Back Shell` closed (`Back Shell`'s clamping tongue automatically traps the USB-C cord), and snap the top **PATIKIL toggle latch** shut.
5. **Bench function check:** Verify smooth 360° thumbstick slide + crisp center-click, distinct upper/lower back trigger clicks, zero accidental Front `M5` triggers when squeezing the palm swell, and clean audio from the `1 W` speaker through the shell.

---

## 5. Pre-Slope Tests & On-Mountain Spare StickS3 Swap

### Before Your First Ski Day (Freezer + Wet-Snow Test)
1. Place a **dry paper towel** inside a condom/balloon (without electronics), zip-tie the neck, close and latch the `v17` case, and freeze at **`-15°C` (`~5°F`) for 2 hours**.
2. Put on your **bulky ski gloves**, slide your gloved hand inside the `Hand Guard`, unlatch and re-latch the top toggle latch 10–20 times, tug hard on the wrist strap, actuate all controls, and pack wet snow around the joystick bezel and seams.
3. Unlatch and confirm the paper towel inside the barrier is bone dry and no PETG parts bound up cold.

### Swapping a Warm Spare M5StickS3 on the Mountain (Tool-Free)
1. Pop the **top PATIKIL toggle latch** open and swing `Back Shell` down on the bottom hinge (`Hand Guard` stays attached).
2. Gently pull the wrapped electronics stack straight back (`+Y`) to slip the joystick shaft out of `Joystick Cap`'s internal socket (`Joystick Cap` & `Retaining Clip` stay safely captive in `Front Shell` — zero loose parts to drop in snow!).
3. Open a fresh condom/balloon (or unroll), **double-click Power OFF** on the depleted StickS3 before unplugging the Joystick HAT + Grove cable, plug them onto your **powered-OFF warm spare StickS3**, single-click Power ON (hands off stick `1 s`), wrap & zip-tie, press the post back into `Joystick Cap`, and clasp the top latch. *(ESP-NOW automatically pairs to a replacement StickS3 within `5 s` of boot if the primary MAC isn't heard — see [`firmware/README.md`](firmware/README.md).)*

---

## 6. Skier-Worn Ruggedized VibraForge Cases (`v14` Control Unit + `v15`/`v16` Garmin Twist Motor Pods)

> **CRITICAL — Allergy & Skin-Barrier Rule:**
> Treat **all** plastics, polymers, elastomers, and adhesives (PETG, PLA, TPU, latex, silicone grip strips, KT-tape adhesive, iron-on glue) as potential allergens.
> - **100% PETG printed enclosures only** (zero TPU/silicone/adhesives), worn on the **OUTSIDE of a snug long-sleeve cloth base-layer shirt** using only plain woven cloth, non-silicone woven Velcro/elastic, and **304 stainless steel** pins or thread.
> - See [`docs/shirt-mounting-guide.md`](docs/shirt-mounting-guide.md) for the complete left-shoulder pouch, Velcro armbands, chest harness, cable lengths, and 10-minute shirt transfer guide.

### Skier 3D-Printed Parts ([`vibraforge-cases/stl/`](vibraforge-cases/stl/) — **11 STLs, 100% PETG, `Supports: None`, Zero Screws!**)
- **Control Unit Case (`v14` shells + `v16` drop-in strain-relief shims):**
  - `cu_bottom_shell.stl` (`×1`) — bare PCB cradle (`36.30 × 32.85 mm` Small Control Unit v2.0), under-PCB component pocket, `2×` alignment pins, and vertical `-Y` antenna slot sealing filler tab
  - `cu_top_lid.stl` (`×1`, *prints upside-down*) — recessed `Ø 12.8 mm` tactile `BOOT` finger dish, raised `1 / 2 / 3 / 4` chain dot clusters inside recessed squares, open straight-through `+Y` USB-C pass-through (`12.8 × 7.6 mm`), and high `-Y` `4.4 × 4.4 mm` straight horizontal XIAO u.FL antenna coax window
  - `cu_boot_plunger.stl` (`×1`, *prints upside-down*) — captive zero-support `BOOT` (`GPIO 0`) actuator (`Ø 2.90 mm` widened dome tip)
  - `cu_port_plug.stl` (`×1`) — clamped blind dust/snow plug for unused `CN4`
  - `cu_c_clip.stl` (`×4` + `2` spares, *prints flat on side for continuous XY fiber loops; use 4 walls / 100% infill*) — tool-free flush slide-on clamping clips
  - `cu_wire_clamp_shim.stl` (`×3` + spares, `v16`, *prints flat on bed*) — drop-in T-shaped PETG shim (`7.8 × 6.4 × 1.35 mm`) sitting rib-side-down over the 4 JST-SH wires in `CN1`–`CN3` (clamps gently to `1.15–1.40 mm`, trapped inside `7.4 mm` plug pocket)
  - `cu_ant_coax_saddle.stl` (`×1` + spare, `v16`, *prints standing on inner flange*) — drop-in U-grooved coax keeper (`6.2 × 4.1 × 11.0 mm`) for the high `-Y` `4.4 × 4.4 mm` antenna window (`1.35 mm` smooth coax groove, trapped behind lid wall)
- **Pro 2-Part Helical Garmin Twist Motor Armor Pods (`v15` caps/plug + `v16` grip-tab base):**
  - `pod_garmin_shirt_base.stl` (`×5`, **all 5 identical!**, `v16`) — `42.75 × 52.00 × 5.64 mm` ultra-flat stepped open-center shirt ring (`8×` chafe-free `Ø 2.8 mm` sewing/pinning holes, `-X` input alignment notch, `2×` smooth scalloped `+Y/-Y` ergonomic pinch-grip tabs sticking out `6.4 mm` past the cap crown for effortless counter-hold when untwisting, `45°` helical bayonet wedge lugs, `34°/214°` radial centering pads, and `Z = 1.50 mm` internal shelf so the puck's smooth lower nose projects **`1.50 mm` proud** against the shirt for crisp `170 Hz` tactile coupling)
  - `pod_garmin_mid_cap.stl` (`×2`, *prints upside-down* — for `chest_left` & `left_arm` elbow) — pass-through `-X / +X` `8.0 mm` full-drop JST-SH plug bays, `45°` dovetail wire ears, `1.0 mm` inset `→` arrow + `-X` inset input bar, and `120°` semicircular slits for `20–26 mm` Velcro/elastic straps
  - `pod_garmin_end_cap.stl` (`×3`, *prints upside-down* — for `chest_right`, `left_arm_2` wrist, & `right_arm`) — `-X` input bay/ear only with smooth closed `+X` end wall
  - `pod_wire_plug.stl` (`×7` + `3` spares, *prints standing on flat inner end* — `2` per Mid Cap + `1` per End Cap) — captive `45°` dovetail slide-in cable retention plug that pins the 4 JST-SH wires inside each ear

### Step A: Assemble the `v14` Control Unit Case

![Assembled v14 VibraForge Control Unit Case](vibraforge-cases/renders/v14_cu_assembled_angled.png)

1. **Check JST-SH cable polarity & clip on u.FL antenna first:**
   - **Never power the XIAO ESP32-S3 without its external 2.4 GHz u.FL antenna clipped on!**
   - Fold every 4-pin JST-SH cable into a U-shape with both plugs pointing the same way and silver crimp windows UP — both ends must read **Black – Red – Blue – Yellow** in identical Pin `1→1` order.
2. **Plug cables onto bare Control Unit PCB (`v2.0`):**
   - **`CN1` (`•`, left-top, chain 0):** `chest_left` (`addr 0`) → `chest_right` (`addr 1`)
   - **`CN2` (`••`, left-bottom, chain 1):** `left_arm` elbow (`addr 0`) → `left_arm_2` wrist (`addr 1`)
   - **`CN3` (`•••`, right-bottom, chain 2):** `right_arm` (`addr 0`)
   - **`CN4` (`••••`, right-top):** leave empty and seat **`CU Port Plug`** in its wall channel *(note: firmware also mirrors `right_arm` onto `CN4` in 5-motor mode as a spare port)*
   - **`USB1` (`+Y` top-right USB-C power port):** plug in the USB-C power-bank cable *(never plug into the XIAO's left-facing programming USB-C while on battery power)*.
3. **Seat shims, close & clip the clamshell:**
   - Seat the bare PCB onto `CU Bottom Shell`'s 3 support pads, laying each JST-SH cord and the `+Y` USB-C plug into their lower channels.
   - Drop a **`CU Wire Clamp Shim`** (rib-side down, T-shoulder inside the `7.4 mm` pocket) on top of the 4 wires in `CN1`, `CN2`, and `CN3`, and seat **`CU Antenna Coax Saddle`** over the thin u.FL coax on top of `CU Bottom Shell`'s `-Y` vertical sealing filler tab (with its wider `6.2 mm` flange inside the case).
   - Drop **`CU Boot Plunger`** from the inside of **`CU Top Lid`** into its guide bore.
   - Lower **`CU Top Lid`** onto `CU Bottom Shell`'s `2×` alignment pins while guiding the coax + `CU Antenna Coax Saddle` cleanly into the **`-Y` high `4.4 × 4.4 mm` slot** (`CU Bottom Shell`'s vertical filler tab seals the lower slot underneath!).
   - Slide **`4× CU C-Clip`s** horizontally onto the 4 flush perimeter bays (`2×` on `-Y`, `1×` on `-X`, `1×` on `+X`) until their top snap detents click. Test-click the recessed `BOOT` plunger by finger (`short press` = 5-motor sweep, `1.5 s hold + release` = Sleep/Wake, `5 s hold` = Learning Demo).

### Step B: Assemble the `v15`/`v16` Pro Helical Garmin Twist Motor Armor Pods (`×5`)

![Assembled v16 Pro Helical Garmin Twist Mid & End Motor Pods with Pinch-Grip Base & CU Shims](vibraforge-cases/renders/v16_assembled_angled.png)

1. **Check puck `→` arrow direction (CRITICAL — prevents shorting driver boards):**
   - Every stock VibraForge round LRA puck has an arrow/triangle on its cap: **Input is `-X` (arrow tail)**, **Output is `+X` (arrow tip)**. Match it to the **`1.0 mm` inset `→` arrow** and **`-X` inset input bar** on each `Pod Garmin Mid/End Cap`!
2. **Seat wired puck & lock `Pod Wire Plug`s:**
   - With the JST-SH cable(s) already plugged into the stock round puck, drop the puck + `7.0 mm` connector housings straight into the inverted `Pod Garmin Mid Cap` (or `End Cap`) through the `8.0 mm` open-bottom plug bays.
   - Slide a **`Pod Wire Plug`** horizontally inward from each ear tip along the **`45°` dovetail rails** until flush — pinning the 4 wires softly against the channel ceiling so tugs cannot stress the JST-SH header (use the outer fingernail notch to slide the plug back out if ever needed).
3. **Mount onto shirt rings or Velcro bands (`48°` Garmin Twist-Lock):**
   - **Sew-on / safety-pin shirt ring:** Stitch or 304-stainless-pin the `5×` identical **`Pod Garmin Shirt Base`** rings onto the **outside** of the base-layer shirt (`-X` alignment notch facing the incoming cable). Align the cap `~48°` counter-clockwise over the ring, press down (`1.50 mm` puck nose projects gently into the cloth), hold the base steady by its **scalloped `+Y/-Y` pinch-grip tabs**, and **twist `48°` clockwise** past the tactile detent bead until it hits the positive CW hard stop.
   - **Velcro / elastic armband or chest yoke:** Thread a `20–26 mm` non-silicone woven Velcro or plush elastic band through the two **`120°` semicircular top strap slits** on the cap (works straight across or at diagonal shoulder-yoke angles), then twist onto a `Pod Garmin Shirt Base` backing ring so the smooth ring flange and `1.50 mm` proud puck nose sit cleanly against the outer shirt sleeve/chest with zero fuzzy strap fabric under the motor.
   - **Wash day:** Pinch each sewn base's `+Y/-Y` grip tabs with one hand, twist all 5 caps `48°` counter-clockwise with the other, and lift the entire wired 5-motor harness off the shirt in 15 seconds without unplugging a single JST-SH connector!
