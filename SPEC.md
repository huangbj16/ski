# Design Specification: Ski Controller Case for Claude & Haptic Motor Pockets

**Status:** Draft v1.0 (editable working specification — distinct from operational `HANDOFF.md`)  
**Target Ski-Ready Deadline:** 2026-12-21  
**Current CAD Baseline:** `versions/case_v05_hinge_access.f3d` (9 bodies, 0 overlaps)  
**Assembly Guide:** `ASSEMBLY.md` · **Visual Measurement Guide:** `docs/measurement_guide.png`

---

## 1. Purpose & Use Context

A handheld, snow- and splash-proof controller case for Claude designed for single-handed blind operation while skiing, paired with repositionable wearable haptic coin-motor pockets on the skier's base layer.

### Phased Delivery Plan
1. **v1 (Fast / Ski-Ready by 2026-12-21):** Sculpted PETG hinged clamshell + off-the-shelf stainless toggle latch + purchased camera wrist strap, with the electronics stack sealed inside a **12" latex balloon**. Protruding joystick cap and captured back-button plungers actuate through/over the balloon.
2. **v2 (Upgraded / Faster Slope Swaps):** Evolve the same parametric shell to add a **2.0 mm Buna-N 70A O-ring perimeter groove** along the split face and **clamped local latex membrane bezels** over only the joystick and back buttons, allowing on-slope M5StickS3 swaps without unwrapping a balloon.

---

## 2. Functional & Ergonomic Requirements

| ID | Requirement | Rationale / Detail |
|---|---|---|
| **FR-1** | Single-handed operation in bulky ski gloves (or thinner photographer gloves) | Oversized 24 mm concave thumbstick cap; two 15 mm back-button plungers protruding 6 mm with tactile ridge on Upper button for blind differentiation. |
| **FR-2** | Palm-filling ergonomic grip | Contoured control-handle silhouette (flared bottom pinky pommel, tapered palm waist, bulbous top thumb head, rounded palm-filling back — no flat back). |
| **FR-3** | Blind operation — no screen, speaker, mic, or power-button openings | Eliminates unnecessary leak paths; only the joystick and two back buttons penetrate the shell. |
| **FR-4** | External power bank + tool-free quick opening on the slope | External USB-C power bank stays warm inside the skier's jacket pocket, feeding the M5StickS3's bottom USB-C port through a clamped split-seam `5.5 mm` cable exit channel (`X = 0, Y = 0`, bottom `-Z`) with a `22 mm` internal bottom plug/Grove pocket. Hinged clamshell + stainless toggle latch still allows tool-free opening for servicing or swapping M5StickS3s. |
| **FR-5** | Snow-, wet-glove-, and splash-proof | Full underwater submersion is **not** required. Cold-weather performance down to freezing ski temps is required. |
| **FR-6** | Anti-drop wrist tether | Integrated bottom wrist-strap lug (`10 × 5 mm` slot) sized for a purchased adjustable camera/GoPro wrist lanyard that cinches over ski gloves. |
| **FR-7** | Flush hardware integration | Hinge must not dig into the palm; screw head and locknut must stay recessed inside the grip contour. |
| **FR-8** | Parameterized hand-fit & hardware dimensions | Unmeasured hardware dimensions and back-button vertical offset (`btn_offset_z`) are Fusion user parameters for one-pass updates after caliper measurement and glove fit testing. |
| **FR-9** | Skin-safe, slope-repositionable haptic motor pockets | Coin-sized vibration motors (~10–12 mm) must never expose raw 3D-printed plastic or metal to bare skin, must transmit vibration cleanly, and must be repositionable on the slope during testing. |

---

## 3. Coordinate System & Part Naming

- **Units:** `mm`
- **Origin:** `X = 0` (left/right centerline), `Y = 0` (dead-flat clamshell mating split plane), `Z = 0` (bottom face of M5StickS3)
- **Axes:**
  - `+Z`: Up (toward Joystick HAT / top thumb head)
  - `-Y`: Front (thumb / Joystick Cap side)
  - `+Y`: Back (index & middle fingers / Dual Button Plungers side)
  - `-X`: Left (flush-recessed spine hinge side)
  - `+X`: Right (flat draw-latch landing pads side)
- **Components / Printable Parts:**
  1. `Front Shell` (`stl/front_shell.stl`) — `Y <= 0` half, wrist-strap lug, joystick opening, 2 outer hinge knuckles, front latch pad, internal retention rails
  2. `Back Shell` (`stl/back_shell.stl`) — `Y >= 0` half, 2 back-button openings, 1 center hinge knuckle, back latch catch pad, internal Dual Button retention rails
  3. `Joystick Cap` (`stl/joystick_cap.stl`) — 24 mm concave thumb pad + shaft socket
  4. `Upper Button Plunger` (`stl/upper_button_plunger.stl`) — 15 mm captured plunger with raised horizontal tactile ridge (index finger)
  5. `Lower Button Plunger` (`stl/lower_button_plunger.stl`) — 15 mm captured smooth plunger (middle finger)
  - *(Reference only, not printed)* `Hardware` component: `M5StickS3`, `Joystick HAT`, `Dual Button Unit`, `Grove Cable Keepout`

---

## 4. Mechanical Architecture (Current `v5` Baseline)

- **Outer Palm-Grip Loft (7 Z-stations, `Z = -19.0` to `+85.5 mm`):**
  - Bottom dome (`Z = -19.0`) → Flared pinky pommel (`Z = -12.0`, `±22.5 mm` X) → Lower taper (`Z = +6.0`) → Contoured palm waist (`Z = +30.0`, `±19.0 mm` X, rounded back to `Y = +18.5 mm`) → Bulbous top thumb head (`Z = +63.0`, `±22.0 mm` X) → Upper shoulder (`Z = +81.5`) → Domed top (`Z = +85.5`).
  - Planar-trimmed at `Y = 0` so both shell halves print flat on the build plate with minimal supports and 0 overlap.
- **Flush-Recessed `-X` Spine Hinge:**
  - Pin axis at `X = -20.0 mm, Y = 0.0` (`7.6 mm` knuckle OD → outer edge at `X = -23.8 mm`, nearly flush with the `22.5 mm` pommel/head).
  - 3 interlocking knuckles (`46 mm` stack: `Front Shell` `Z = 10..24` & `42..56`; `Back Shell` `Z = 24.5..41.5`) with `8.6 mm` recessed cylindrical clearance pockets (`0.5 mm` radial & axial swing clearance; `>= 1.7 mm` solid wall preserved outside the `-14.0 mm` cavity).
  - **Pin access:** Top `6.2 mm` screw-entry bore (`Z = 56..86 mm`, exits smooth upper-left shoulder; clears 5.5 mm M3 socket head) + bottom `7.0 mm` side-entry locknut pocket (`Z = 0..10 mm`). Both screw head and locknut stay completely recessed.
- **Toggle Latch Mounting Pads (`+X`):**
  - Flat vertical landing pads at `X = +22.0 mm` (`Z = 22..44 mm`) straddling `Y = 0` for the PATIKIL 1.5" stainless spring-loaded toggle latch (toggle body on Front pad, catch plate on Back pad, 4× stainless screws + nylon locknuts).
- **Controls:**
  - `Joystick Cap`: 24 mm OD × 11 mm tall concave thumb pad, 9.0 mm stem collar passing through 18 mm front opening for full ±25° deflection + center press.
  - `Upper/Lower Button Plungers`: T-shaped captive plungers (`19.0 mm` inner flange × `0.8 mm` thick behind `15.8 mm` holes, `0.4 mm` radial clearance), protruding `6 mm` past the curved back (`Y = 25.0 mm`, Upper tactile ridge to `26.8 mm`).

---

## 5. Dimensional & Parameter Specification

**Source Legend:** `MEASURED` = caliper-verified by user · `DATASHEET` = manufacturer spec · `ESTIMATE` = parameterized placeholder pending measurement · `DESIGN` = chosen CAD design parameter.

| Parameter | Value | Source | Notes |
|---|---:|---|---|
| `stick_w` | **`24.0 mm`** | **STL-VERIFIED** | M5StickS3 width (X) — confirmed from official `StickS3.stl` (`24.0 × 48.0 × 15.0 mm`) |
| `stick_h` | **`48.0 mm`** | **STL-VERIFIED** | M5StickS3 height (Z) — confirmed from official `StickS3.stl` |
| `stick_d` | **`15.0 mm`** | **STL-VERIFIED** | M5StickS3 depth (Y) — confirmed from official `StickS3.stl` |
| `stick_h + joy_h` (A) | **`77.0 mm`** | **MEASURED** | Current `v5` CAD uses `78.0 mm` (`joy_h = 30`); update `joy_h` to `29.0 mm` in `v6` |
| `joy_w` | `24.0 mm` | MEASURED / DATASHEET | Joystick HAT width (X) |
| `joy_d` (B) | `15.0 mm` | ESTIMATE (TBD) | Front-to-back depth of Joystick HAT body (excluding stick) |
| `joy_center_z` (C) | `15.0 mm` | ESTIMATE (TBD) | HAT/M5StickS3 seam up to joystick shaft center |
| `joy_shaft_d` (D) | `4.5 mm` | ESTIMATE (TBD) | Joystick shaft diameter (confirm if stock cap pulls off) |
| `joy_shaft_len` (E) | `7.0 mm` | ESTIMATE (TBD) | Stick protrusion past front face of HAT |
| `btn_unit_w` | **`24.0 mm`** | **STL-VERIFIED** | Mini Dual Button Unit width (X) — confirmed from official `Unit_Dual_Button.stl` |
| `btn_unit_h` | **`48.0 mm`** | **STL-VERIFIED** | Mini Dual Button Unit height (Z) — confirmed from official `Unit_Dual_Button.stl` |
| `btn_unit_d` (F) | **`8.0 mm`** | **STL-VERIFIED** | Mini Dual Button Unit body thickness (Y, excluding buttons) — `12.0 mm` total w/ buttons |
| `btn_cap_h` (G) | **`4.0 mm`** | **STL-VERIFIED** | **CRITICAL FIX FOR v6:** Native buttons protrude `4.0 mm` (`8→12 mm`), NOT `2.5 mm`! Needs `+1.5 mm` deeper Back Shell cavity (`Y = 14.0 mm`) |
| `btn_pitch` (H) | **`14.0 mm`** | **STL-VERIFIED** | **CRITICAL FIX FOR v6:** Real buttons are **14.0 mm apart** (`23.0 mm` & `37.0 mm` from Grove end), NOT `24.0 mm`! Bottom 14 mm is Grove port + LEGO holes |
| `btn_cap_d` (I) | **`12.0 mm`** | **STL-VERIFIED** | Native button top cap ~`12.0 mm` dia (`~17.8 mm` bezel collar), NOT `6.5 mm` |
| `btn_offset_z` | `6.0 mm` | DESIGN (tunable) | Vertical Z offset of Dual Button Unit for hand/glove ergonomics |
| `stack_gap` | `1.0 mm` | DESIGN | Gap between M5StickS3 back and Dual Button Unit front |
| `cable_pocket_h` (M) | **`22.0 mm`** | **DESIGN (v7)** | Deepened bottom internal pocket for USB-C plug/boot + Grove HY2.0-4P loop + tied balloon neck (was `14.0 mm` in v5/v6) |
| `usb_exit_d` | **`5.5 mm`** | **DESIGN (v7)** | Clamped split-seam bottom USB-C cable exit channel (`X = 0, Y = 0`, fits round or flat retractable 60W USB-C cables) |
| `wall` | `3.0 mm` | DESIGN | Minimum PETG shell wall thickness |
| `clr_xy` / `clr_front` / `clr_top` | `2.0 mm` | DESIGN | Internal balloon + print tolerance clearances |
| `back_plunger_gap` | `1.0 mm` | DESIGN | Space between native button tip and inner back wall for balloon + captive flange |
| `joy_opening_d` | `18.0 mm` | DESIGN | Front opening diameter for full joystick deflection |
| `joy_cap_d` / `joy_cap_h` | `24.0 / 11.0 mm` | DESIGN | Glove-friendly thumbstick cap |
| `plunger_d` / `plunger_clr` / `plunger_protrusion` | `15.0 / 0.4 / 6.0 mm` | DESIGN | Captured back button plungers |
| `hinge_pin_d` / knuckle OD | `3.3 / 7.6 mm` | DESIGN | M3×55 mm stainless screw, recessed at `X = -20.0 mm` |
| `latch_hole_d` (J) | `2.7 mm` | ESTIMATE (TBD) | PATIKIL 1.5" latch screw hole diameter (update when latch arrives) |
| `latch_hole_pitch` (K1/K2) | `12.0 mm` | ESTIMATE (TBD) | PATIKIL 1.5" latch hole-to-hole spacing (update when latch arrives) |
| Latch span across seam (L) | `16.0 mm` | ESTIMATE (TBD) | Hole-to-hole across `Y = 0` when latched flat (update when latch arrives) |

---

## 6. Bill of Materials (BOM) & Manufacturing

### Electronics (User-Supplied)
- **M5StickS3 ESP32-S3 Mini IoT Dev Kit** (SKU: K150) — 2 units (1 active + 1 warm spare in jacket pocket)
- **M5StickC Joystick HAT** (SKU: U073)
- **Mini Dual Button Unit** (SKU: U025) + short **Grove HY2.0-4P** cable — [Official M5Stack STL](https://github.com/m5stack/M5_Hardware/blob/master/Products/U025_Unit_Dual_Button/Structures/Unit_Dual_Button.stl)
- **Coin vibration motors** (~10–12 mm, slightly larger than a coin cell) for wearable haptic feedback

### Purchased Mechanical & Waterproofing Parts
- **Filament (rigid case & controls):** Bambu Lab **PETG** (1.75 mm, cold-weather impact resistant)
- **Filament (optional v2 flexible parts):** Prusament **TPU 95A** (1.75 mm)
- **Toggle latch:** PATIKIL **1.5" (38.2 mm) flat stainless spring-loaded toggle latch** (30.5×15 mm body, 22×13 mm catch plate)
- **Hinge pin:** Kozelo **M3-0.5 × 55 mm** 304 stainless socket-head cap screw
- **Latch screws:** 304 stainless **M2/M2.5/M3** pan-head machine screws (8–12 mm) with captive washers
- **Locknuts:** Hmevsafinect **304 stainless nylon-insert locknuts** (M2–M8 assortment; uses 1× M3 for hinge, 4× M2.5/M3 for latch)
- **Wrist strap:** Fly Equation **adjustable camera / GoPro wrist lanyard**
- **v1 Waterproofing:** **12" latex balloons**
- **v2 Waterproofing:** **2.0 mm Buna-N 70A O-ring cord** (rated `-30°F` to `250°F`) + local latex membrane stock

### FDM Print Settings (Single Print Head — Bambu / Prusa)
- **Material:** PETG (single extruder, all 5 parts can print on one plate; PLA acceptable for indoor draft fit check only)
- **Nozzle / Layers:** `0.4 mm` nozzle, `0.20 mm` base layer height + **Adaptive / Variable Layer Height** on shells for a smooth palm contour
- **Strength:** 4 perimeters (walls), 25% gyroid infill
- **Supports (PETG):** Tree (auto), **build plate only**, **Top Z-Distance `0.22–0.25 mm`** so inner-cavity supports pop out cleanly in one piece
- **Orientation:**
  - `Front Shell` & `Back Shell`: **Flat on `Y = 0` mating face** (cavity facing **down**, curved exterior facing **up** — supports stay inside the hidden cavity, outer grip stays scar-free, mating seam stays dead-flat, continuous perimeters around wrist-strap lug & hinge barrels).
  - `Joystick Cap`: **Face-down on 24 mm thumb pad** (stem & socket pointing **up**, no supports or light build-plate support for 2 mm dish).
  - `Upper/Lower Button Plungers`: **Flat on wide 19 mm inner flange** (button & tactile ridge pointing **up**, zero supports).

---

## 7. Wearable Haptic Motor Pockets Spec

- **Skin-Safety Rule:** Mount motors on the **outside of a snug ski base layer** so the shirt itself acts as a seamless hypoallergenic barrier (zero raw 3D-printed plastic, metal, or scratchy seams against bare skin; coin vibrations transmit cleanly through thin knit base layers).
- **Wire Strain Relief:** Apply a tiny dab of flexible silicone or E6000 where thin leads exit each coin motor.
- **Phase 1 — On-Slope Placement Testing (Repositionable):**
  - Pre-make "Band-Aid style" strips at home: ~`70 mm` strips of **hypoallergenic KT tape** with **rounded corners** (prevents mid-layer snagging), with a **`20 × 20 mm` soft knit cloth square** (old 100% cotton T-shirt, lightweight merino jersey, or `95% cotton / 5% spandex` ~180–200 GSM jersey — or non-woven gauze pad) stuck to the center so zero adhesive touches the motor or pulls on leads.
  - Keep pre-made strips (paper backing still on sticky wings) in a **warm inside jacket pocket**.
  - Stick onto the outside of the base layer and **rub firmly for ~10 seconds** to heat-activate the acrylic adhesive. Reposition in ~5 seconds during ski runs.
- **Phase 2 — Permanent Pockets (Post-Testing):**
  - Bond `~30 × 30 mm` squares of cotton-spandex or merino jersey onto the outside of the base layer along 3 sides using thin (`~5 mm`) strips of **stretch iron-on hem tape (0.79" / 20 mm)** and a **pressing cloth**, leaving a folded envelope opening on the 4th side so motors slide out before washing.

---

## 8. Verification & Acceptance Plan

1. **CAD Checks (Completed on `v5`):** `check_overlaps.py` verified `0` overlaps across all 9 bodies; orthographic renders inspected (`renders/v05_*.png`); shareable `stl/ski_controller_v5_assembled.stl` and `.step` exported.
2. **Draft Hand-Fit Print:** Print `stl/` parts and test grip, thumb reach, and index/middle finger alignment (`btn_offset_z`) in actual ski gloves.
3. **Freezer + Wet-Snow Test (Pre-Slope):** Seal a **dry paper towel** inside a latex balloon in the PETG case, freeze for **2 hours**, cycle latch & hinge 20 times in ski gloves, yank the wrist strap firmly, and pack in wet snow/splash water — confirm zero cracks and bone-dry paper towel.
4. **Haptic Slope Test:** Iterate motor placement on the mountain using warm KT-tape + cloth strips before bonding permanent iron-on pockets.

---

## 9. Unknowns & Open Questions (Edit Here)

### A. Unmeasured Hardware Dimensions (Need Calipers)
- [ ] **Joystick HAT (`B`, `C`, `D`, `E`):** Exact front-to-back body depth (`B`), seam-to-stick-center height (`C`), shaft diameter (`D`) + whether the stock thumb cap pulls off or stays on, and stick protrusion length (`E`). *(No official `U073` STL in `m5stack/M5_Hardware`.)*
- [x] **M5StickS3 (`StickS3.stl`) & Mini Dual Button Unit (`Unit_Dual_Button.stl`):** Downloaded official STLs into `hardware/` and verified exact dimensions (`StickS3`: `24×48×15 mm` exact match; `Dual Button`: `24×48×8 mm` body + **`4.0 mm`** button protrusion = `12.0 mm` total, **`14.0 mm`** button pitch at `23 mm` & `37 mm` from Grove end, `~12 mm` button caps).
- [ ] **PATIKIL 1.5" Toggle Latch (`J`, `K1/K2`, `L`):** Exact mounting hole diameter (`J`), hole-to-hole pitch on Toggle Body (`K1`) & Catch Plate (`K2`), and latched hole-to-hole span across `Y = 0` (`L`).
- [ ] **CAD `v6` sync:** Update `joy_h` (`30→29 mm` for `A=77 mm`), deepen `Back Shell` cavity by `+1.5 mm` (`Y=14.0 mm` for `12 mm` Dual Button total depth), and redesign back plungers to match the real **`14.0 mm`** button pitch at `23 mm` & `37 mm` from the Grove end (e.g. `18 × 10 mm` horizontal trigger paddles or `11 mm` round plungers).

### B. Ergonomic & Mechanical Unknowns (Validate on Draft Print)
- [ ] **Glove grip & `btn_offset_z`:** Whether `btn_offset_z = 6.0 mm` places the two back plungers naturally under index and middle fingers in bulky ski gloves (and thinner photographer gloves).
- [ ] **Plunger flange durability:** Whether the `0.8 mm` thick captive flange on the back button plungers feels sturdy enough in PETG (easy bump to `1.2 mm` if needed).
- [ ] **Joystick Cap retention over latex:** Whether pressing `Joystick Cap` over the 12" latex balloon grips tightly enough during aggressive thumb steering, or if the cap should mount *under* a thin latex boot / with a tighter socket tolerance.
- [ ] **Hinge & latch clearance in cold:** Confirm `0.5 mm` hinge knuckle clearance and `0.4 mm` plunger radial clearance stay bind-free after freezing for 2 hours.

### C. Waterproofing & v2 Upgrade Unknowns
- [ ] **v1 balloon longevity:** How many slope M5StickS3 swaps a single 12" latex balloon survives in freezing temps before tearing (carry spare balloons in jacket pocket).
- [ ] **v2 O-ring compression:** Whether the single PATIKIL 1.5" spring-loaded toggle latch generates uniform compression on a `2.0 mm` Buna-N 70A O-ring around the full `Y = 0` perimeter, or if a stiffer groove depth / second latch is needed.
- [ ] **v2 local latex membrane bezels:** Exact screw pattern and clamping flange geometry for the joystick and dual-button membrane bezels.

### D. Wearable Haptic Motor Pocket Unknowns
- [ ] **Optimal body positions:** Best motor locations on torso/arm to feel clearly through a ski base layer while skiing (to be determined on-slope with warm KT-tape + cloth strips).
- [ ] **KT tape cold adhesion:** Confirm friction-activated KT tape holds reliably on the outside of the specific base-layer fabric during multi-hour ski runs.
- [ ] **Base-layer iron tolerance:** Verify the chosen ski base layer tolerates iron-on stretch hem tape (with a pressing cloth) before bonding permanent Phase 2 pockets.
