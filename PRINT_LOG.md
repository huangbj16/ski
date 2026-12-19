# Physical Print Critique & Test Log — Ski Controller Case

Chronological record of physical 3D-print tests, ergonomic critiques, hardware fit findings, slicer/printing gotchas, and caliper measurements from each printed iteration. Append a new section after every print test.

---

## Print Test 1 — `v7` (`versions/case_v07_usbc_exit.f3d`)

**Parts printed:** `Front Shell`, `Back Shell`, `Joystick Cap`, `Upper Button Plunger`, `Lower Button Plunger`

### What worked
- Overall palm-grip contour and `18 × 10 mm` horizontal back trigger paddles felt good ergonomically.
- Recessed `-X` spine hinge fit well once cleared.
- `22 mm` internal bottom cable pocket height was sufficient for the Grove bend loop.

### Critiques & problems found
1. **Supports were very hard to remove** — supports stuck on the rounded exterior, got trapped inside the tiny `Ø 3.3 mm` hinge pin bores, and were nearly impossible to remove cleanly from `Joystick Cap` (STLs were also exported in assembled orientation rather than flat on the build plate).
2. **Mini Dual Button Unit slid around** inside `Back Shell` (no top/bottom Z-stops or tight Y-clamping).
3. **USB-C cord exit was misaligned** — exit was centered at `Y = 0` directly above the wrist-strap lug, whereas the real M5StickS3 USB-C port is at `Y = -9.9 mm`.
4. **M5StickS3 + Joystick HAT slid around and joystick sat too high** — no `Z = 0` bottom shelf, `2 mm` top slack, and wrong `joy_center_z` estimate.
5. **Bare joystick shaft mismatch** — M5StickC Joystick HAT came with a bare `Ø 4.0 × 3.0 mm` stub shaft (no stock cap) and is a **sliding** (not tilting) thumbstick; `v7`'s cap couldn't reach or grip it.
6. **Back buttons too close together for ski gloves** — `14.0 mm` native pitch (`4.0 mm` gap) risked pressing both buttons at once.

### Addressed in `v8` / `v9`
- Rebuilt for upright bottom-up printing (`Z = -27.0 mm` flat base), pre-oriented STLs (`min_z = 0`), full 3D cradles for all electronics, coaxial `Y = -9.9 mm` USB-C U-slot + hinge-arc clamping tongue, flush lower-back wrist-strap lug, lower-profile sliding `Joystick Cap` (`v9`), and offset (`±3.5 mm`) back paddles spread to `21.0 mm` pitch (`12.0 mm` gap).

---

## Print Test 2 — `v9` (`versions/case_v09_sliding_joy_cap.f3d`)

**Parts printed:** Full 5-part `v9` set (with `v8`/`v9` shells, sliding `Joystick Cap`, and nub-style back plungers)

### What worked
- Overall fit and ergonomic feel were good ("Everything fits pretty well and feels good").
- Flat-card test confirmed the Dual Button Unit's native red/blue caps sit proud of the white bezel rims, so flat-bottom plungers actuate them reliably without needing protruding nubs.

### Critiques & problems found
1. **Back-button plunger round nubs failed** — the `Ø 9.0 × 0.8 mm` nubs printed poorly on supports and did not fit cleanly inside the case. Requested flat bottoms, wider inner flanges that nearly meet, and better anti-rocking guidance.
2. **Hinge top entry channel didn't clear the M3 screw head** — screw head rubbed when pushed down the channel (`6.2 mm` bore vs `5.39 mm` head + print tolerance).
3. **Wrist-strap lug too tall for wristband clip** — printed at `10.7 mm` wide/tall, needed reduction to `≤ 9.0 mm`.
4. **Joystick shaft shape was wrong in CAD** — real shaft is not a single D-flat or star; it has **two opposite parallel flats**.
5. **USB-C strain-relief jacket extended into the bottom dome** — needed slightly wider slot (`5.6 mm` jacket at `25.8 mm` from StickS3 bottom).
6. **Toggle latch package not yet located** — latch mounting hole dimensions (`J, K1/K2, L`) remained estimates.

### Caliper measurements recorded (`MEASURED`)
- **M3 hinge screw head:** `5.39 mm` diameter
- **Wristband clip opening:** `9.0 mm` max (lug printed `10.7 mm`)
- **Joystick HAT bare shaft:** `Ø 4.00 mm` round, **`3.04 mm`** across two opposite parallel flats (`~3 mm` flat width); sticks up **`3.00 mm`** unclicked, **`~2.70 mm`** clicked (**`0.30 mm`** click stroke)
- **Mini Dual Button Unit:** button cap **`Ø 11.55 mm`**, **`3.50 mm`** unpressed, **`~2.85 mm`** pressed (**`0.65 mm`** stroke); flat card clicks them cleanly
- **USB-C cable:** **`3.5 mm`** flexible cord OD; **`5.6 mm`** strain-relief jacket extending **`25.8 mm`** from M5StickS3 bottom

### Addressed in `v10`
- Widened hinge top entry channel (`6.2 → 7.4 mm`), shrunk wrist-strap lug Z-height (`10.0 → 8.5 mm`), widened USB-C slot/tongue (`5.5 → 5.8 mm`), switched `Joystick Cap` to symmetric double-flat socket (`Ø 4.30 / 3.35 mm`, `0.60 mm` click clearance), and replaced back plungers with support-free flat `24.0 × 17.5 × 1.2 mm` nearly-meeting flanges + tighter `18.3 × 9.3 mm` anti-rocking shafts.

---

## Print Test 3 — `v10` (`versions/case_v10_caliper_verified.f3d`)

**Parts printed:** Full 5-part `v10` set (including test with waterproof barrier in place)

### What worked
- General assembly and controls fit well enough to evaluate glove/hand ergonomics and waterproofing retention.

### Critiques & problems found
1. **Joystick cap shape & fall-off risk:**
   - Thumb slid off the flat-ish `Ø 24 mm` cap — needed either more sculpted grip shape *or* a smaller diameter that sits inside the edges of the thumb (requested trying one of each).
   - With the waterproof barrier in place, press-fit retention on the bare shaft was barely tight enough — worried about the cap falling off on the slope. Requested making the cap **captive via an internal flange** passing through the front shell during assembly.
   - Do **not** widen the front joystick hole (a wider hole lets more snow in).
2. **Back buttons lacked vertical depression space ("give")** — plungers needed more travel room inside `Back Shell`.
3. **Hinge hex locknut was very hard to hold while tightening** — no easy way to clamp the nut inside the round pocket while turning the `M3 × 55 mm` screw; needed an **anti-rotation hex-nut pocket** that locks the nut from turning.
4. **Case felt too short / awkward in the palm** — when fingers sat comfortably on the back buttons and thumb sat on the joystick, the bottom didn't sit well in the palm; needed **`~0.5–1.0"` (`+13–25 mm`) more length**.

### Addressed in `v11`
- Extended lower palm handle `+18.0 mm` (`111.5 → 129.5 mm`, `cable_pocket_h = 40.0 mm`, tighter `4.5 mm` cord exit); tightened joystick opening `18.0 → 17.0 mm`; created captive `Ø 19.6 mm` inner-flange `Joystick Cap` (Option 1 compact `Ø 16.0 mm` deep concave cup) + snap-on `Joystick Cap Wide Crown` (Option 2 `Ø 24.0 mm` 12-ribbed crown); deepened Back Shell button cavity `+1.5 mm` (`in_yb = 16.6 mm`, `back_plunger_gap = 4.0 mm`); added `5.75 mm` anti-rotation M3 hex locknut trap.

---

## Print Test 4 — `v11` (`versions/case_v11_captive_joy_hex_nut.f3d`)

**Parts printed:** `v11` set *(note: print ran out of filament toward the top of the shells, but all lower/mid features and small parts completed enough to test)*

### What worked
- **Back buttons are working great now!** The `+1.5 mm` extra depression space + flat `24.0 × 17.5 mm` flanges + `0.30 mm`/side anti-rocking shafts solved the give/actuation issue.

### Critiques & problems found
1. **Joystick center-click didn't work — captive flange bottomed out:** The wide `Ø 19.6 mm` captive flange sat right at the socket entry and bottomed out against the M5Stack Joystick HAT's flat front housing face before the button could click. Needed a **narrow neck (`< 8.15 mm` diameter)** behind the captive flange that fits inside the M5Stack Joystick HAT housing opening.
2. **Snap-on wide joystick crown (Option 2) couldn't snap on:** Slicer generated dense support/infill inside the hollow underside pocket (`Ø 16.25 mm` flat ceiling `3.4 mm` off the bed), blocking it from fitting over Option 1.
3. **Flared lower handle base still felt awkward:** The bottom getting *wider* (`45 × 50 mm` pinky flare) pushed against the palm — requested making the base get **thinner** (tapered inward) at the current `129.5 mm` length instead of wider (or making it even longer if kept wide; chose **thinner at current length** first).
4. **Wanted access to one more M5StickS3 button:** Requested adding a captive plunger for the **Front `M5` button (Button A)** with **two swappable hats** — one **flush** with the case (hard to press accidentally) and one **protruding** like the back buttons.
5. **Print ran out of filament near the top** (spool empty, not a geometry failure).

### Caliper measurements recorded (`MEASURED`)
- **M5Stack Joystick HAT housing opening around shaft:** neck diameter must be **`< 8.15 mm`**

### Addressed in `v12` (`versions/case_v12_tapered_m5btn_joyneck.f3d`)
- Added **`Ø 7.6 mm` cylindrical neck** (`< 8.15 mm`) + recessed `Ø 28.0 mm` inner flange pocket in `Front Shell` so the `Ø 19.6 mm` captive flange sits **`3.10 mm` clear** of the HAT face (cannot bottom out).
- Redesigned Option 2 `Joystick Cap Wide Crown` as an **open-center** `Ø 24.0 × 6.0 mm` 12-ribbed snap-on collar (`min_r = 7.30 mm`, 4 flex-snap slots, `45°` rim stop) — **zero horizontal ceilings** so slicers cannot spawn support/infill inside it.
- Tapered lower handle thinner at `129.5 mm` length (`45 × 50 mm` → slim `29 × 33.5 mm` at `Z = -38`, `-14%` Front Shell volume).
- Added Front `M5` Button (Button A, `Z = 10.50 mm`) cutout + **2 swappable zero-support hats** (`front_m5_button_flush.stl` and `front_m5_button_protruding.stl`).

---

## Print Test 5 — `v13` Latch Test Coupon (`versions/case_v13_measured_latch.f3d`)

**Parts printed:** 31.5 mm 2-piece latch & hinge test coupon (`stl/test_latch_front.stl` + `stl/test_latch_back.stl`) with PATIKIL 1.5" toggle latch mounted

### Caliper measurements recorded (`MEASURED` — PATIKIL 1.5" stainless toggle latch)
- **Catch plate (`Front Shell`):** width `A = 0.874"` (`22.20 mm`), hole center-to-center `B = 0.55"` (`13.97 mm`, 2 side-by-side holes parallel to seam), height `C = 0.50"` (`12.70 mm`)
- **Toggle latch body (`Back Shell`):** baseplate width `E = 0.453"` (`11.51 mm`), hole center-to-center `F = 0.56"` (`14.22 mm`, 2 in-line holes perpendicular to seam, skipping middle hollow rivet)
- **Screw holes:** `D = 0.127"` (`3.23 mm`, M3 screws)
- **Latched assembly (pulled taut):** total latched length `G = 47.5 mm`, catch curved top edge to toggle hinge edge `H = 17.6 mm` (mounted in `v13` at `H_mount = 18.6 mm` → `16.40 mm` catch-to-toggle-Hole-1 center distance)

### What worked
- All 4 M3 mounting holes, flush hex locknut pockets, and the `45°` support-free Back Shell gusset printed cleanly and assembled with the PATIKIL toggle latch.
- Flush `-X` spine hinge feels completely recessed and smooth in the right-hand fingers.

### Critiques & problems found
1. **`3.0 mm` closed gap when latch is snapped shut:** At `v13`'s `16.40 mm` hole separation (`Y = -9.30` to `+7.10`), the stainless coil spring was still unstretched at full closure, leaving a `3.0 mm` gap between Front and Back Shells. Needs **`+4.50 mm` wider separation** (`16.40 → 20.90 mm`: `3.0 mm` to close the gap + `1.5 mm` spring preload).
2. **`+X` side latch sits right in the thumb-index web and sticks out too far:** Holding the controller in the right hand puts the `+X` latch pad and protruding toggle ear directly into the thumb crotch, while the entire **`+Z` top dome** sits completely clear above the hand.

### Addressed in `v14` (`versions/case_v14_top_latch_petg.f3d`)
- Deleted `+X` side latch pad & ear completely (smooth thumb-web curve + internal support-free `+X` seam alignment tongue/pocket at `Z = 18..42 mm`).
- Moved PATIKIL 1.5" toggle latch to a flat **`+Z` top plateau** (`Z = 88.0 mm`, `133.0 mm` tall, max `14°` taper, zero overhangs) with **`+4.50 mm` wider separation** (`Y = -11.50` catch → `Y = +9.40 & +23.62` toggle) and `5.80 mm` anti-rotation hex nut pockets/slots with `0.20 mm` sacrificial bridge diaphragms (clears `M3 × 10–12 mm` screws above Joystick HAT).
- Rolled in MK4IS PETG hardening from Print Test 6: vertical `hinge_pin_d` `3.3 → 3.6 mm`, `latch_hole_d` `3.3 → 3.5 mm`, `hex_af` `5.75 → 5.80 mm`, and `45°` sloped upper cavity ceilings on both shells.
- Exported fast 20 mm top-latch coupon (`stl/test_top_latch_front.stl`, `stl/test_top_latch_back.stl`) plus all 8 full `v14` STLs.

**Things to verify on the fast 20 mm top-latch coupon + full `v14` print (includes all `v12` upgrades):**
- [ ] Top-latch coupon snaps shut with **0 mm gap** and firm spring tension; `0.20 mm` sacrificial diaphragms pop out cleanly and hold M3 locknuts without spinning.
- [ ] Vertical `Ø 3.6 mm` hinge bore passes `M3 × 55 mm` screw smoothly off the MK4IS PETG bed without binding.
- [ ] Joystick center-click & full slide travel with `Ø 7.6 mm` neck + `3.10 mm` flange clearance (bare & with waterproof barrier); print `joystick_cap.stl` with per-object build-plate-only Snug support under the `Ø 19.6 mm` flange.
- [ ] Option 2 open-center `Joystick Cap Wide Crown` prints with zero interior support/infill and snaps cleanly onto Option 1 by hand.
- [ ] Slim tapered lower handle + smooth `+X` thumb-web feel in bare hands & ski gloves.
- [ ] Front `M5` button actuation with both `Flush` (no accidental presses) and `Protruding` hats.
- [ ] `5.80 mm` M3 hex locknut trap holds locknut cleanly while tightening `M3 × 55 mm` hinge screw.

---

## Print Test 6 — Waterproof Coupons 1–3 (`fingercot-versions/versions/coupons_v01_stage1.f3d`)

**Parts printed (Prusa MK4IS, `0.4 mm` nozzle, orange PETG, Textured sheet):**
- Coupon 1 (`c1_joystick_block`, `c1_keyed_bead_washer`, `c1_threaded_bezel_nut`)
- Coupon 2 (`c2_button_plate`, `c2_bead_bezel`)
- Coupon 3 (`c3_flat_lid`, `c3_groove_1.65`, `c3_groove_1.72`, `c3_groove_1.78`)
- Finger cots used: **CONOVOZON Disposable Nitrile Finger Cots, Medium (Blue, ASIN `B0BNJDT8M5`)**

### Slicer & Printer Findings (MK4IS + PETG on Textured Sheet)
1. **Run 1 (all 9 parts together, `0.15 mm`, `1.02` extrusion multiplier, `1°` ramping lift):** Failed with severe repeated single-axis layer shifts within the first `~6 mm` (brims stuck cleanly; shifts caused by MK4IS high travel/accel + PETG blobs + bare heater block clipping).
   - **Working MK4IS PETG settings:** Extrusion multiplier **`1.00`** (not `1.02`), Travel **`200 mm/s`**, Default/Travel acceleration **`2000 mm/s²`**, disable ramping lift → straight **`0.4 mm` Z-hop**, split flat parts (Coupons 1+2) from tall upright parts (Coupon 3).
2. **Coupon 3 Attempt 1 (no brim, dirty textured sheet, crusted bare heater block):** Detached/dragged within the first ~3 mm (narrow `40 × 10 mm` upright base; charred PETG buildup on bare heater block dropped a burnt blob onto the bed).
   - **Fix that solved adhesion & stability:** Wash textured sheet with warm water + dish soap, wipe/clean crust off heater block at `240°C`, add **`6 mm` Outer brim only**, space parts `~25 mm` apart.
3. **Coupon 3 Attempt 2 (`c3_flat_lid` + `c3_groove_1.72`):** Printed dead-straight all the way to `45 mm` with zero layer shift, **but `Perimeters` had accidentally been set to `0`** in PrusaSlicer, producing pure exposed gyroid infill on every vertical wall.
4. **Coupon 3 Attempt 3 (`c3_flat_lid` + `c3_groove_1.72`, `Perimeters = 4`, `0.20 mm`):** Outer walls, `1.72` debossed label, and cavity printed very cleanly up to **`Z ≈ 34 mm`**, then detached from the textured sheet and spaghettied right at the top ceiling of the `22 × 22 × 6 mm` dry-tissue cavity (`16–22 mm` flat horizontal bridge). Photo clearly showed **loose, unfused brim loops** (default `0.1 mm` brim separation gap + `2.5 mm × 45°` bottom corner chamfers gave almost zero gripping torque against a bridge-snag at `34 mm` height on a `10 mm` narrow base).
   - **Next-round Coupon 3 CAD + slicer fixes (when resuming waterproof subproject):**
     - Slope the top ceiling of the `22 × 22 × 6 mm` cavity at `45°` (zero mid-air horizontal bridge to curl/snag the nozzle).
     - Remove the `2.5 mm` bottom corner chamfers on `C3` (full `45 × 10 mm` square bed contact) or add small breakaway Y-stabilizer feet, and slice with **`Brim separation gap = 0.0 mm`** (`8 mm` outer brim) so the brim actually fuses to Layer 1.
     - Keep a silicone sock on the MK4 Nextruder heater block so bare aluminum stops accumulating PETG blobs.

### What worked (Coupons 1 & 2 flat plate — printed cleanly overnight)
- **Coupon 1 (Joystick seal) worked!** The `M30 × 2.0` threaded bezel nut (`-0.22 mm` flank / `~0.254 mm` radial FDM clearance), keyed anti-twist bead washer, and intact CONOVOZON nitrile finger cot assembled and clamped properly.

### Critiques & problems found (Coupon 2 — Back Buttons seal)
1. **`M2.5 × 12 mm` screws did not fit cleanly through `Ø 2.80 mm` holes:** Small-hole PETG shrinkage (`~0.25–0.30 mm`) made holes too tight; driving a screw through by hand helped slightly but was super awkward. **`M2 × 8 mm`** screws were too short for the `5.42 mm` grip stack (and too small for M2.5 hex pockets).
2. **Loose filament / inner-brim strands obstructed bed-facing counterbores & underside hex nut pockets:** Made it hard to test M2.5 nut fit and interfered with screw insertion (caused by global `Outer and inner brim` + unbridged circular roof overhangs where `Ø 2.80 mm` holes start above `5.25 / 5.50 mm` pockets).

### Design & Slicer Actions to Carry Into `v2` (and Any Coupon 2 Revision)
- Bump printed **M2.5 clearance holes** from `Ø 2.80 mm` → **`Ø 3.20 mm`** (drop-through fit off the bed).
- Add **Prusa stepped-bridge / `0.2 mm` sacrificial diaphragm** on every bed-facing counterbore and captive hex nut pocket so zero loose circular-bridge strands form.
- Always slice with **Supports: `None`** and **`Outer brim only`** (never `Outer and inner brim`) on parts with bed-facing pockets.

### Pending Verification on Coupons 1–3
- [ ] **Coupon 1:** 15-min water/slush puddle test (dry paper towel underneath) + 2-hour `-15°C` freezer test for `±4 mm` slide, center-click, and automatic recentering in ski gloves.
- [ ] **Coupon 2:** Clear strands / ream holes (or reprint with `Ø 3.20 mm` holes), verify M2.5 nut fit in hex pockets, confirm single slit CONOVOZON cot spans full U-groove with `≥ 5 mm` margin, then run 50-press + 15-min water/slush + 2-hour `-15°C` freezer test.
- [ ] **Coupon 3:** Reprint `c3_flat_lid` + `c3_groove_1.72` with `Perimeters = 4`, flat-lap `LID` 15 s on `320-grit` sandpaper, test `45°` CA-spliced `2.0 mm` Buna-N loop (`~110 mm`) under 15-min slush/water immersion (dry tissue check).

---

## Print Test 7 — `v14` Small Parts Button Plate (`versions/case_v14_top_latch_petg.f3d`)

**Parts printed (Prusa MK4IS, `0.4 mm` nozzle, orange PETG, Textured sheet):**
- All 6 `v14` small parts (`front_m5_button_flush`, `front_m5_button_protruding`, `upper_button_plunger`, `lower_button_plunger`, `joystick_cap`, `joystick_cap_wide_crown`)

### What worked
- On Run 2 (`10 mm` `Outer brim only`, `0.0 mm` brim separation gap), all 5 flat-based small parts (`upper/lower_button_plunger`, `front_m5_button_flush/protruding`, `joystick_cap_wide_crown`) stayed firmly anchored on the textured sheet.

### Critiques & problems found
1. **Run 1 (`39m.bgcode` — `brim_width = 0`, `support_material = 0`):** Plate failed because `joystick_cap.stl`'s `Ø 19.6 mm` captive flange overhangs `6.0 mm` into mid-air at `Z = 2.8 mm` above a tiny `Ø 6.9 mm` neck ring.
2. **Run 2 (`41m.bgcode` — `brim_width = 10`, `support_material_style = organic`, `0.25 mm` top Z-gap, `travel_speed = 300 mm/s`, `infill_acceleration = 4000 mm/s²`):** Only `joystick_cap.stl` failed around `Z ≈ 11–13 mm` (`IMG_3868.HEIC`):
   - Organic support bases surrounded the cap at `Z = 0` and **stole the `10 mm` outer brim**, leaving the cap's own `Ø 6.9 mm` (`1.3 mm`-wall) center neck with **zero brim** and the `Ø 19.6 mm` flange resting loosely on `0.25 mm`-gapped tree tips that couldn't resist tipping.
   - When the `Ø 16.0 mm` `45°` upper bowl rim curled slightly at `~13 mm` height (`overhang_fan_speed = 0`), a `300 mm/s` travel move / bare heater block clipped and scorched it, snapping the unbrimmed `Ø 6.9 mm` neck loose and printing a shifted second bowl on top.

### Addressed in `v15` (`guide-case/versions/case_v15_safe_side_buttons.f3d`)
- Converted `Joystick Cap` to a **100% zero-support 2-piece assembly**:
  - `joystick_cap.stl` now prints **cup-face down** on its wide `Ø 16.0 mm` flat rim (`80.3 mm²` direct ring contact + fused outer brim), tapering *inward* like a pyramid up to the `Ø 7.60 mm` (`< 8.15 mm`) neck with the `4.30 × 3.35 mm` double-flat shaft socket open skyward at the top (zero support inside the center socket, zero elephant's foot, identical outer contour for `Wide Crown`).
  - `joystick_retaining_clip.stl` (`Ø 19.60 × 1.40 mm` flat snap-on C-clip, `Ø 6.40 mm` bore, `5.00 mm` flared side throat) prints flat on the bed in ~2 min and clicks sideways onto the cap's solid `Ø 6.20 mm` PETG waist groove inside `Front Shell`'s `Ø 28.0 mm` pocket.
- Added guarded raised collars (`|X| = 20.60 mm`, `45°` support-free `-Z` ramps) + `1.60 mm` sub-flush captive zero-support plungers (`side_power_button.stl`, `side_program_button.stl`) over both M5StickS3 side buttons.
- **Slicer rule for `v15` small-parts plate:** **`Supports: None` globally** across all 9 small parts, `5 mm` `Outer brim only` (`0.0 mm` gap), `Travel = 200 mm/s`, `Accel ≤ 2000 mm/s²`.

---

## Print Test 8 — `v14` Top-Latch Assembly + `v15` Solo Cup-Down `Joystick Cap`

**Parts tested:**
1. Assembled `v14` shells with top-mounted PATIKIL 1.5" toggle latch
2. Solo `v15` cup-down `joystick_cap.stl` + `joystick_retaining_clip.stl` (`joystick_cap_0.4n_0.2mm_PETG_MK4IS_13m.bgcode`, `IMG_3869.HEIC`) + condom shaft test

### What worked
- Top-latch hole spacing (`+4.50 mm` wider span: `Y = -11.50` catch → `Y = +9.40 & +23.62` toggle) closed the top seam cleanly when clasped.
- Cup-down `joystick_cap.stl` (`Ø 16.0 mm` flat rim on bed) held rock-solid with zero detachment and printed smoothly up to `Z = 10.7 mm`.

### Critiques & problems found
1. **Top-latch M3 nuts spun when inserting screws:**
   - **Front Shell (2-hole catch side):** The `45°` upper cavity attic chamfer overlapped the two hex pockets (`X = ±6.985, Y = -11.50`), leaving only `~0.6–1.3 mm` of shallow hex wall for a `4.0 mm` locknut.
   - **Back Shell (2-hole toggle side):** Open-sided `5.80 mm` drop-in U-slots allowed M3 locknuts to cam/spin under nylon-insert torque.
2. **Side seam gapped open down `+X` (`90°` to `-X` spine hinge):** Pulling tight at `(X = 0, Z = 88)` pivoted `Back Shell` over the top `-X` hinge knuckle (`0.65 mm` pin clearance), prying the unsupported `+X` right seam open.
3. **Solo `13m` `joystick_cap` top neck heat-soak (`IMG_3869.HEIC`):** Once the `1.4 mm`-tall C-clip finished, `joystick_cap` printed alone; above `Z = 10.7 mm` (`Ø 6.2–7.6 mm` hollow neck, `~2.5 s/layer` at `245°C` / `60%` max fan), layers stayed molten — **always print `joystick_cap.stl` alongside the shells (or as 2 spaced copies w/ `85%` fan)** so the hotend leaves the narrow tip between layers.
4. **`Joystick Cap` double-flat shaft socket (`4.30 × 3.35 mm`) too tight over latex condom:** MK4IS PETG small-hole inward shrinkage (`~0.30 mm`) + `2×` latex condom thickness (`~0.15 mm`) made `4.30 × 3.35 mm` too small for the `4.00 × 3.04 mm` post.

### Addressed in `v16` (`guide-case/versions/case_v16_bottom_hinge_hex_sockets.f3d`)
- **Option A `180°` Bottom Horizontal M3 Hinge (`M3 × 30 mm` stainless bolt):** Deleted the `-X` vertical hinge completely and placed a flat-bottomed `33.0 mm` horizontal captive hinge on the `Z = -45.0 mm` build plate (`Y = +12.10, Z = -41.00 mm`, `180°` opposite the Top Latch, `0.0000 mm³` collision `0–120°`) + 4 symmetric `±X` tongue-and-groove seam rails along both sides — **eliminates the `90°` seesaw gap AND makes BOTH shells print with `Supports: None`!**
- **Spin-proof 360° 6-sided `5.66 mm` vertical hex sockets (`5.6–6.6 mm` deep)** on all 4 top-latch holes (`Front Shell` attic pulled back to `Y = -7.2..0`; `Back Shell` open U-slots replaced by a sealed blind `45°` internal nut chute on the upper `Y = 0` face).
- **Widened `Joystick Cap` socket** from `4.30 × 3.35` → **`4.70 × 3.74 mm`** (`+0.45 mm` smooth latex-safe entry chamfer) for effortless slip-on over a latex condom.

---

## Print Test 9 — Hand-Fit Photo & Inner Joystick Waist Check (`IMG_3876.HEIC`)

**Parts evaluated:** Right-hand grip photo on assembled orange print (`IMG_3876.HEIC`) + inner `Joystick Retaining Clip` deflection test

### Critiques & physical findings
1. **Inner joystick retaining ring ("waist", `Ø 19.6 mm` C-clip) nearly pops out of the `Ø 17.0 mm` hole when deflected:**
   - Only `1.30 mm` radial overlap at center (`0.00 mm` at the `5.0 mm` `-Z` C-throat), so a `3–4 mm` lateral slide uncovers the opposite side by `~2.7 mm`, letting the clip dip into the hole and catch against the `90°` hole rim on the return stroke.
   - Upper front cheeks of `Front Shell` curved inward outside `|X| ≈ 14 mm`, limiting flat internal pocket width.
2. **`~20 mm` lower-front (`-Y`) palm-heel void + bottom overhang (`IMG_3876.HEIC`):**
   - Right hand holds the controller with thumb up `-Y` (Front), 4 fingers wrapping across the **far (`+X`) side** onto the `+Y` back triggers (`-X` side is completely bare), and the palm heel facing `-Y / +X` — leaving a `~20 mm` triangular air gap below the Front `M5` button where the lower front tapered away from the palm, plus `~12–15 mm` of lower palm heel hanging below `Z = -45.0 mm`.
   - Widening `+X` on `Back Shell` would pull the index & middle fingertips back off the `+Y` trigger paddles, whereas swelling the **lower `-Y` Front (`+X`-biased) palm heel** fills the exact hollow without stealing any trigger reach.
3. **Removable anti-drop back-of-hand ski-pole guard clearance:**
   - Needs to clear all 4 bulky ski-gloved fingers (`~115–120 mm` vertical span) without crossing the `+X` finger-wrap corridor or `-Y` thumb zone.

### Addressed in `v17` (`guide-case/versions/case_v17_palm_swell_guard_flat_joy.f3d`)
- **`+15.0 mm` extended lower grip (`133 → 148 mm`, `Z = -60.0..+88.0 mm`, `cable_pocket_h = 55.0 mm`):** Supports the entire palm heel, gives `29.2 mm` of strain-free condom zip-tie room below the `25.8 mm` USB-C boot, and places the lower guard socket cleanly below a ski-gloved pinky.
- **`+20 mm` lower-front (`-Y/+X`) palm-heel swell + sub-flush `Front M5 Button Flush`:** Swells `Front Shell` to `Y = -40.8 mm` (`Z = -35..+15 mm`, meeting `Z = -60.0 mm` bed at `Y = -31.5 mm` with `Supports: None`) and recesses `Front M5 Button Flush` `~1.6 mm` sub-flush so palm pressure cannot click Button A.
- **Removable `25°` (`+X/-Y`) push-fit ski-pole `Hand Guard` (`hand_guard.stl`):** Anchors solely into `Front Shell` (`Z = +80.3` & `-52.2 mm`) via split-fork squeeze-release snap tenons + pinch windows (`127.0 × 60.0 mm` clear glove window, `Back Shell` opens `0–120°` freely without removing the guard, lays `100%` flat on bed with `Supports: None`).
- **Unbroken 360° `Ø 27.40 × 1.60 mm` flat joystick glide plate + dead-flat `Ø 37.0 mm` pocket:** Tightened front hole to `Ø 15.60 mm` (`0.50 mm` inner/outer chamfers) + `Ø 7.20 mm` stem (`±4.20 mm` travel, `+0.25 mm` clicked HAT margin) + `-Z` anti-rotation keyway tail + `90°` bayonet lock (**`≥ +1.70 mm` continuous 360° hole overlap** even at `4.20 mm` extreme deflection — never crosses the hole rim and cannot pop out).

---

## Print Test 10 — `v17` Full Physical Assembly, Buttons, Hand Guard, Nut Tunnel & USB-C Cord

**Parts tested:** Printed `v17` `Front Shell`, `Back Shell`, `Hand Guard`, `Side Program Button`, `Front M5 Button Flush`, and hardware/cord assembly (`Side Power Button` detached on bed during print)

### Critiques & caliper measurements
1. **Right (`+X`) Menu/Program Side Button (`Side Program Button`):**
   - Measured M5StickS3 menu button flap: **`8.0 × 7.0 mm`** (rear-hinged living hinge at `Y ≈ -3.9 mm`, free front edge at `Y = -10.58 mm`).
   - Printed `Side Program Button` inner nose (`0.80 mm` proud of wide captive flange) did not reach deep enough to click `BtnB` before the flange stopped against the rigid M5StickS3 wall, and its outer face sat **`2.2 mm` indented** inside the collar (too deep to press comfortably).
2. **Left (`-X`) On/Off Power Side Button (`Side Power Button`):**
   - Print failed on bed (`5.2 × 6.8 mm` small bed footprint).
   - Measured M5StickS3 power button flap: **`3.8 × 6.10 mm`**, hinged at the **back** — only the front-most free portion should be pressed down.
3. **Long Front `M5` Button Through Joystick/Palm Side (`Front M5 Button Flush`):**
   - Too tight inside its `21 mm`-long horizontal bridged shaft (`0.30 mm`/side clearance rubbed bridge droop).
   - Depressed slightly and bottomed out before clicking `Button A` because its flat `18.6 × 14.0 mm` inner flange had **no raised center nose** for the `11.6 × 2.0 mm` (`0.92 mm`-proud) `Button A` bar, hitting the screen glass/bezel first.
4. **`Hand Guard` ("handle") gap & bottom cross-bar:**
   - Bare-handed gap between palm swell and guard measured **`55 mm`** (`~30 mm` needed in a not-too-puffy mitten → target **`40 mm`** clear gap).
   - The bottom cross-bar pushed the lower hand up by nearly a finger's width, pushing thumb and palm too high and shifting which fingers landed on the `+Y` back triggers → **remove bottom bar completely** and **flare the open-bottom paddle wider at the bottom than the top** (`12.6 → 24.6 mm`) across the back of the hand.
5. **`Back Shell` Top-Latch Nut Tunnel ("latch side"):**
   - `9.0 × 27.1 mm` internal nut gallery was wider than `5.50 mm` M3 nuts and too deep to place nuts accurately → replace with **separate snug `-X` side-entry slots** ending right where each screw comes down, with vertical room for PETG bridge sag.
6. **USB-C Power Cord Trapped Once Bottom Hinge Bolt Installed:**
   - The `33 mm` bottom horizontal hinge (`X = ±16.5 mm`) straddled the `X = 0` USB-C U-slot, trapping the cord inside the closed hinge loop once the bolt was installed.

### Addressed in `v18` (`guide-case/versions/case_v18_buttons_nutslots_cord_openguard.f3d`)
- **`Side Program Button` (`+X`) & `Side Power Button` (`-X`):** Extended inner actuator noses from `0.80 → 1.65 mm` proud of captive flanges inside deeper `|X| = 11.95..15.25 mm` pockets, reduced outer indentation from `2.2 → ~0.75 mm` (`0.55 mm` bore chamfer), placed `Side Power Button`'s `2.30 × 3.10 mm` nose strictly on the front free end (`Y = -10.40..-8.10 mm`), and enlarged `Side Power Button`'s flat bed base `+68%` (`6.60 × 8.40 mm`, `54.4 mm²` bed area).
- **Free-Gliding Nose-Equipped `Front M5 Button Flush` & `Protruding`:** Widened shaft clearance `2×` (`0.60 mm`/side) + `45°` `+Z` peaked tunnel crown (`+2.30 mm` overhead sag room), reoriented outer-tip down (`64.8 mm²` bed face + `45°` flange flare), and added a centered `9.60 × 2.50 × 1.95 mm` inner `Button A` nose (`Y = -17.10..-15.15 mm`). Also stepped `Joystick Cap`'s inner `1.25 mm` tip to `Ø 7.50 mm` (`< 8.15 mm` HAT opening).
- **Two Dedicated `-X` Side-Entry Closed-End M3 Hex Nut Slots w/ Bridge-Sag Relief on `Back Shell`:** Cut two separate `5.68 mm`-wide × `5.00 mm`-tall (`Z = 79.00..84.00 mm`, `+1.0 mm` over nyloc / `+2.6 mm` over standard M3 nut) horizontal slots from `-X` ending in closed `120°` hex V-stops dead-center at `(X = 0.0, Y = +9.40 & +23.62 mm)`, **plus `3.60 × 0.35 mm` recessed ceiling bridge-sag relief channels** (`Z = 84.00..84.35 mm`) so mid-span droop stays recessed above the `1.04 mm`/side clamping shoulders.
- **Hinge-Bypassing Diagonal `-X` USB-C Cord Slot + `M3 × 25 mm` Offset Bottom Hinge:** Shifted the 3-knuckle bottom hinge right to `X = -3.80..+23.40 mm` (`M3 × 25 mm` stainless bolt + `5.72 mm` 60°-peaked hex nut socket) and routed `Front Shell`'s `4.60 mm` USB-C lay-in slot diagonally from `(0, -9.9)` out to `(-9.60, 0.0)` (`5.8 mm` outside `-X` of the hinge!) with a mating `Back Shell` diagonal keeper tongue (`0.0000 mm³` collision `0–90°`).
- **Open-Bottom `40 mm` Flared `Hand Guard` (`hand_guard.stl`):** Deleted bottom arm & bottom boss completely, tightened clear palm gap `55 → 40 mm` (`u_in_bow = 68.0 mm`) on a single reinforced `16.5 mm`-deep top push-fit socket, and flared paddle width smoothly from `12.60 mm` at the top arm (`Z ≥ +55 mm`) to **`24.60 mm` wide** toward the bottom (`Z = -18..-28 mm`) with `s = -6.00 mm` coplanar on the bed (`1536.9 mm²` bed contact, `Supports: None`).

---

## Print Test 11 — `v18` Full Assembly & Ski-Mitten Test (`IMG_3884.HEIC`, `IMG_3885.HEIC`)

**Parts tested:** Printed `v18` `Front Shell`, `Back Shell`, `Hand Guard`, `Joystick Cap`, `Joystick Retaining Clip`, and remodeled buttons in actual ski mitten

### What worked
- Remodeled `Side Power Button` (`6.6 × 8.4 mm` enlarged base + front-only flap nose), `Side Program Button`, `Front M5 Button Flush` (free-gliding shaft + centered `Button A` nose), and `Back Shell`'s `-X` side-entry top-latch nut slots with `3.60 × 0.35 mm` ceiling bridge-sag relief channels printed cleanly!
- Open-bottom `Hand Guard` eliminated all upward push on the lower hand/mitten, keeping thumb and back-trigger finger alignment natural.

### Critiques & physical findings
1. **Bottom hinge `M3 × 25 mm` screw blocked by `Back Shell` `-X` lower wall:**
   - Shifting `Front Shell`'s left knuckle inward to `X = -3.80 mm` placed `Back Shell`'s blind left pocket wall (`X = -4.20..-10.5 mm`) directly in front of the `-X` screw-head counterbore. (Bench-rescued on `v18` by piloting a `1/8"` bit from `+X` through `Back Shell`'s center knuckle and counterboring `1/4"` `~7 mm` deep from `-X`.)
2. **`Front Shell` top hook-piece nut holes (`X = ±6.985, Y = -11.50 mm`) printed messily and unreliably:**
   - Unlike `Back Shell`'s solid-floored horizontal side-entry slots, `Front Shell`'s two vertical push-up hex sockets started in the middle of a flat `90°` mid-air cavity ceiling (`Z = 77.2 mm`), causing floating hex perimeters to sag.
3. **Hard presses on Joystick *or* Front `M5` Button pushed the electronics stack back and clicked the Blue back button:**
   - `Back Shell` had zero rear stop behind `M5StickS3 + Joystick HAT` (`Y = 0.00 mm`) across `Z = +5.5..+67.0 mm`, allowing front thumb pressure to shove `StickS3` `~3.5–4 mm` backward into `Dual Button Unit` until the Blue button cap hit the resting `Upper Button Plunger` flange (`Y = +15.20 mm`).
4. **`Joystick Cap` came off easily through `Joystick Retaining Clip` ("the flange"):**
   - The `9.00 × 6.50 mm` `90°` bayonet oval in `Joystick Retaining Clip` had `1.4 mm`/side lateral slop and zero positive snap/clamp grip around `Joystick Cap`'s `Ø 6.20 mm` groove, and `4.70 × 3.74 mm` straight post socket was slightly loose once `Joystick HAT` backed away.
5. **`Hand Guard` stuck out too far at the top (`IMG_3884.HEIC`) and needed slight inward + flexible tune at the bottom:**
   - Shooting horizontally out `45 mm` at the top left `~25–30 mm` of empty air above the mitten's thumb-index web, while the rigid `11.0 mm` bar couldn't flex with mitten compression.

### Addressed in `v19` (`guide-case/versions/case_v19_hinge_backstops_nutslots_keyhole_flexguard.f3d`)
- **Coaxial `-X` Hinge Screw Tunnel (`Ø 6.80 mm` `45°` teardrop, `X = -24.0 → -4.0 mm` at `Y = +12.10, Z = -56.00 mm`) + Fast `16 mm` Hinge Test Coupon (`stl/test_bottom_hinge_front.stl`, `stl/test_bottom_hinge_back.stl`):** Drops `M3 × 25 mm` bolt + `2.5 mm` hex key straight in from `-X` (`0.0000 mm³` collision `0–120°`, `0.60 mm` solid bed floor).
- **Solid-Floored `-Y` Front-Entry Hook-Piece Hex Nut Slots on `Front Shell` (`Z_top = 93.50 mm` / `153.5 mm` height on both shells):** Replaced flat `Z = 77.2 mm` cavity bridge with a full `45°` self-supporting pyramid roof (`Z = 76.7 → 90.4 mm`, zero mid-air bridge) and cut two short (`~9 mm` deep) `-Y` front-entry `5.68 × 4.50 mm` hex nut slots (`Z = 85.60..90.10 mm`) with `3.60 × 0.35 mm` ceiling bridge-sag relief channels + closed `120°` hex V-stops.
- **Internal `Back Shell` Rear Backstops (`Y = +0.35 mm` `Joystick HAT` arches `Z = 54.4..76.6 mm` + `Y = +11.10 mm` lower `Dual Button` white-housing stops):** Locks `StickS3 + Joystick HAT` forward so hard front thumb presses transfer zero force to `Dual Button Unit` (`0.0000 mm³` false Blue/Red clicks).
- **Keyhole Slide-and-Snap Spring-Jaw `Joystick Retaining Clip` + Solid 360° `Ø 9.00 mm` Cap Head & Tapered Post Socket (`4.58×3.58 → 4.36×3.38 mm`):** Push `Ø 9.00 mm` head through `Ø 9.50 mm` keyhole entry (`-7.80 mm` offset) and slide across the `5.72 mm` spring-jaw snap throat (`2×` enclosed `1.30 mm` PETG flexure slots) into the `Ø 6.24 mm` centered grip socket (geometrically self-locked inside `Ø 36.10 mm` pocket once HAT is installed).
- **Closer-Top (`18 mm` gap), Closer & Flexible-Bottom (`35 mm` gap, `4.60 mm` PETG leaf spring) `Hand Guard` (`hand_guard.stl`):** Cuts `-30.8 mm` off the sticking-out top elbow, hugs the mitten contour, and flexes elastically `~6–10 mm` (`12.6 → 24.6 mm` width flare, `Supports: None`).

---

## Print Test 12 — `v19` PLA Test Assembly, `IMG_3892.MOV` Stack-Shift Video & Final Caliper Measurements

**Parts tested:** Full `v19` PLA test assembly (`Front Shell`, `Back Shell`, `Hand Guard`, `Joystick Cap`, `Joystick Retaining Clip`, `Wide Crown`, and all buttons) + `IMG_3892.MOV` side-window video + final stack caliper verification before full PETG production print

### What worked
- Coaxial `-X` bottom-hinge screw tunnel, `-Y` front-entry & `-X` side-entry top-latch hex nut slots, diagonal USB-C exit, and contoured flexible `Hand Guard` all assembled cleanly without issue.

### Caliper measurements recorded (`MEASURED`)
- **Back-to-back housing stack (`M5StickS3` flat front screen bezel → `Mini Dual Button Unit` flat white housing face at base of buttons):** **`22.14 mm`** *(matches `14.08 + 8.00 = 22.08 mm` reference STLs within `0.06 mm`!)*
- **`M5StickC Joystick HAT` front circular opening around post:** **`8.14 mm`** diameter
- **`M5StickC Joystick HAT` moving post width across flats:** **`3.0 mm`** (`3.04 mm` across opposite `X`-flats → `±2.55 mm` physical Left/Right travel inside `8.14 mm` opening)

### Critiques & root-cause findings
1. **Moving the joystick repeatedly triggered center-click, and Left/Right motion tilted the neck instead of translating the base:**
   - Across `X = -14.00..+14.00 mm`, `front elec cavity` (`Y = -17.00..0.00 mm`) removed the rear wall behind `Joystick Retaining Clip` (`Ø 27.40 × 1.60 mm`, `R = 13.70 mm`), leaving `3.35 mm` of empty air (`Y = -17.05 → -13.70 mm`) supported only by the `0.30 mm` center-click switch spring.
   - Pushing **Left (`-X`) or Right (`+X`)** tipped the leading edge of the `R = 13.70 mm` disk inward past `Y = -16.30 mm`, where it **jammed against the `|X| = 14.00 mm` vertical cavity wall after just `0.30 mm` of lateral travel**, forcing thumb pressure into tilting the `Ø 6.20 mm` neck and cam-clicking the `0.30 mm` switch.
2. **Joystick head collar (`Joystick Cap Wide Crown`) kept falling off:**
   - `Wide Crown` (`Ø 16.40 mm` bore) had `+0.40 mm` radial clearance over `Joystick Cap` (`Ø 16.00 mm`) with no rear undercut hook — and was unnecessary as a separate ring since `Joystick Cap` inserts *inward* from outside `Front Shell`.
3. **Pressing buttons still shifted `M5StickS3` `~3 mm` toward the opposite side (`IMG_3892.MOV`):**
   - Visible directly through the open `-X` `Side Power` window in `IMG_3892.MOV`: the `25.60 mm` housing cavity (`Y = -14.50` to `+11.10 mm`) minus the measured **`22.14 mm`** housing stack left **`~3.5 mm` of floating `Y`-slop** across `Z = 0..54 mm` (where `v19`'s `Y = +11.10 mm` stop only covered `Z = 5.5..17.6 mm`), plus `1.00 mm` of `±X` lateral slop (`±12.50 mm` X-rails around `24.00 mm` `StickS3`) overlapping the `±12.35 mm` retracted side-button noses.
4. **All 5 buttons fell out inward easily when the clamshell was opened.**
5. **Wrist-strap lug needed to move to the opposite side (`Option A`: `-Y` `Front Shell` bottom instead of `+Y` `Back Shell` bottom).**

### Addressed in `v20` (`guide-case/versions/case_v20_integrated_petg_final.f3d` — zero extra snap-in parts!)
- **Integrated Rear Joystick Anti-Tilt Rails + Slide-Up Runway in `Front Shell`:** Added two `≤ 42.4°` self-supporting vertical inner rails (`|X| = 9.00..14.00 mm, Y = -16.45..-14.00 mm, Z = 54.5..76.7 mm`) coplanar with the `|X| = 14.00..18.05 mm` outer pocket back wall (`Y = -16.45 mm`) + `Z = 21.0..54.5 mm` flat drop-in runway, eliminating the `|X| = 14.00 mm` Left/Right cliff, caging the thickened **`2.05 mm`** `Joystick Retaining Clip` (`0.53 mm` front shoulder recess) to `< 1°` tilt, and stopping `Joystick HAT` (`Y = -13.80 mm`) from tipping forward.
- **Two Swappable 1-Piece Monolithic `Firm-Click` Caps (`stl/joystick_cap.stl` `Ø 24 mm` 12-Rib Crown & `stl/joystick_cap_cup18.stl` `Ø 18 mm` Concave Cup; `Wide Crown` retired):** Zero separate collar to fall off, `-4.2 mm` shorter lever arm (`Y = -28.0 mm`), `Ø 10.20 mm` `45°` anti-tilt shoulder, snugger `X`-flat taper (`4.52×3.46 → 4.32×3.26 mm`), and `+0.10 mm` pre-gap + `0.30 mm` `Firm-Click` stroke stopping safely on the `Y = -16.45 mm` rails.
- **Full 3-Axis Hardware Isolation (`~0.16 mm` `Y` play, `~0.20 mm` `X` play, `0.0000 mm³` cross-triggering):** Integrated full-height (`Z = 5.5..54.5 mm`) `Y = +8.15 mm` rigid `Dual Button` white-housing rails (`|X| = 9.45..12.35 mm`) + coplanar `Y = +0.10 mm` full-height `Joystick HAT` stop on `Back Shell` (`22.50 mm` span for measured `22.14 mm` stack + condom), tightened `Front` & `Back` X-rails to `±12.20 mm`, and trimmed `Front M5` (`+0.70 mm` gap) & `Side Power/Program` (`+0.75 mm` gap) inner noses.
- **Zero-Friction Snap-Past Retention Bumps on All 5 Buttons:** Added `0°` vertical entry-threshold snap ribs behind each button's pressed travel zone + compliant flange flex slots (`0.0000 mm³` friction across full press stroke, captive when open).
- **Moved Flush `8.50 mm` Wrist-Strap Lug to `Front Shell` `-Y` Bottom (`Option A`):** `Z = -60.0..-51.5 mm`, `Y = -44.2..-26.0 mm`, open `10 × 5 mm` vertical slot clearing the palm-swell slope (`Supports: None`), tethering `Front Shell` directly and making `Back Shell`'s lower back completely smooth.

---

## Print Test 13 — `v20` Black PETG Production Print Fit Check (`IMG_3897.HEIC`, `IMG_3898.HEIC`, `IMG_3900.HEIC`)

**Parts tested:** Freshly printed black PETG `v20` full set (`Front Shell`, `Back Shell`, `Hand Guard`, `Joystick Retaining Clip`, caps, and buttons) + physical `Mini Dual Button Unit` caliper check

### What worked
- Black PETG `Front Shell`, `Back Shell`, `Hand Guard`, `-Y` lower-front wrist-strap lug, snap-captive buttons, and `24.40 mm` (`±12.20 mm`) outer `Dual Button` X-rail width ("the outer width feels fine") all printed cleanly with `Supports: None`.

### Caliper measurements recorded (`MEASURED`)
- **`Mini Dual Button Unit` raised white stadium collar surrounding Red/Blue buttons (`IMG_3900.HEIC`):**
  - Width: **`17.78 mm`** (clears `Back Shell`'s `18.90 mm` `±9.45 mm` rail channel by `0.56 mm`/side!)
  - Height above `8.00 mm` flat white base: **`4.09 mm`** (`12.09 mm` total to top of white collar — revealing that M5Stack's official `Unit_Dual_Button.stl` (`12.00 mm` max) modeled **only** the `17.78 × 4.09 mm` white collar and completely omitted the protruding Red & Blue button caps!)
- **`Mini Dual Button Unit` total thickness from flat back face to top of Red/Blue button caps:**
  - Unpressed: **`15.13 mm`** (`+3.04 mm` proud of the `12.09 mm` white collar!)
  - Clicked: **`14.35 mm`** (`0.78 mm` click stroke)

### Critiques & root-cause findings
1. **`Ø 27.40 mm` round `Joystick Retaining Clip` ("skirt") could not drop onto `Front Shell`'s lower runway (`IMG_3897.HEIC`):**
   - `Front Shell`'s lower `M5StickS3` cradle ribs (`front yrib` at `±10.50 mm` = **`21.00 mm` gap** across `Z = -0.5..48.0 mm`) sat in front (`+Y`) of the `27.90 mm`-wide lower runway, blocking a `Ø 27.40 mm` round disk from dropping down in `-Y`. (`check_kinematics.py` had only tested `+Z` translation while already seated on the runway.)
2. **`Mini Dual Button Unit` sat `~3.1 mm` proud of `Back Shell` so the clamshell could not close (`IMG_3898.HEIC`, `IMG_3900.HEIC`):**
   - Because M5Stack's `Unit_Dual_Button.stl` ended at `12.00 mm`, `v20` placed `Upper` & `Lower Button Plungers` at `Y = +12.00 mm`, whereas the real `15.13 mm` Red & Blue caps sit at `-0.04 + 15.13 = +15.09 mm` — bottoming out against the resting trigger paddles `3.09 mm` before the `8.00 mm` white housing could reach `Back Shell`'s `Y = +8.15 mm` stop rails!

### Addressed in `v21` (`guide-case/versions/case_v21_double_d_skirt_deep_dbtn.f3d` — ONLY 4 STLs reprinted, zero `Front Shell` reprint!)
- **`Ø 27.20 × 21.30 × 2.05 mm` Double-D Horizontal-Keyhole `Joystick Retaining Clip` (`joystick_retaining_clip.stl`, ~3-min print):** Trimmed parallel top/bottom flats (`21.30 mm`) on a `Ø 27.20 mm` (`R = 13.60 mm`) circle with horizontal `-X` keyhole entry (`-6.80 mm` → `0.00 mm`) so it drops sideways (`~15°` tilt) past the existing `Front Shell`'s `21.00 mm` lower ribs onto the `27.90 mm` lower runway, spins `90°` flat (`13.60 < 13.95 mm`), slides straight up under both `±9.00 mm` upper anti-tilt rails, and clicks horizontally onto the existing `Joystick Cap` (`0.0000 mm³` across all 12 3D drop-in/spin/slide waypoints in `check_kinematics.py`!).
- **Deepened `Back Shell` (`in_yb = 16.90 mm`) + `Upper`/`Lower Button Plungers` (`Y = +15.50..+16.70 mm`) for `15.13 → 14.35 mm` `Dual Button Unit`:** Keeps `Y = +8.15 mm` full-height white-housing stop rails (`18.90 mm` channel around `17.78 mm` white collar) and `24.40 mm` outer width while giving `+0.41 mm` air gap over the `+15.09 mm` unpressed Red/Blue caps (`0.0000 mm³` cross-triggering) and a full crisp click past `+14.31 mm`.
- **Restored `Ø 24.0 mm` 12-Bump Open-Center Ring with `45°` Helical Garmin Twist-Lock (`v22`, `guide-case/versions/case_v22_garmin_twist_wide_crown.f3d`):** Face-down monolithic notches felt smooth compared to `v19`'s top-printed `0.80 mm` raised-bump ring; restored `joystick_cap_wide_crown.stl` (printing back-face down with all 12 `0.80 mm` proud bumps on top, `Supports: None`) and locked it onto `joystick_cap.stl` via two true-radial `45°` helical Garmin bayonet wedges + CW hard stops + end-of-twist click-detent beads (`46°` CW quarter-turn lock, cannot pull off or wobble).
