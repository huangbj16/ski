# Design Specification: Ski Controller Case for Claude & Haptic Motor Pockets

**Status:** v2.0 Final Integrated PETG Build (`v20` integrated rear anti-tilt joystick rails, 1-piece monolithic `Ø 24 mm` Crown & `Ø 18 mm` Cup `Firm-Click` caps, `22.14 mm`-calibrated 3-axis hardware isolation, zero-friction snap-captive buttons, and `-Y` `Front Shell` wrist-strap lug — built & verified)  
**Target Ski-Ready Deadline:** 2026-12-21  
**Current CAD Baseline:** `guide-case/versions/case_v20_integrated_petg_final.f3d` (16 bodies, 0 overlaps, 0 unhealthy timeline items, 12 zero-support main STLs + 2 bottom-hinge coupon STLs)  
**Assembly Guide:** `ASSEMBLY.md` · **Visual Measurement Guide:** `docs/measurement_guide.png` · **Joystick HAT Drawing:** `hardware/hatjoystick_drawing.png`

---

## 1. Purpose & Use Context

A handheld, snow- and splash-proof controller case for Claude designed for single-handed blind operation while skiing, paired with repositionable wearable haptic coin-motor pockets on the skier's base layer.

### Phased Delivery Plan
1. **v1 (Fast / Ski-Ready by 2026-12-21):** Sculpted PETG hinged clamshell + off-the-shelf stainless toggle latch + purchased camera wrist strap, with the electronics stack sealed inside an ultra-thin **latex balloon / condom**. Protruding joystick cap and captured back-button plungers actuate through/over the latex.
2. **v2 (Upgraded / Balloon-Free Waterproofing — see [SPEC_V2_WATERPROOF.md](SPEC_V2_WATERPROOF.md)):** Evolve the same parametric shell with a continuous **2.0 mm Buna-N 70A O-ring perimeter groove**, **2× PATIKIL 1.5" toggle latches** (external blind-nut ears), a flat-printed **NinjaFlex 85A dual-dome back-button boot**, a **clamped finger-cot joystick seal** (threaded PETG bezel + anti-twist washer), and a **bolted split NinjaFlex USB-C compression bung** so on-slope M5StickS3 swaps need zero balloon.

---

## 2. Functional & Ergonomic Requirements

| ID | Requirement | Rationale / Detail |
|---|---|---|
| **FR-1** | Single-handed operation in bulky ski gloves (or thinner photographer gloves) | Oversized 24 mm concave low-profile sliding thumbstick cap mounting directly onto the bare Ø 4.0 mm D-flat Joystick HAT shaft (`±4.0 mm` slide / `+0.8 mm` click design estimates, pending caliper verification); two `18 × 9 mm` offset horizontal back-button trigger paddles spread to `21.0 mm` center-to-center (`12.0 mm` finger-separating gap) protruding 6 mm with asymmetric captive inner flanges, centered Ø 9 mm actuator nubs, and a tactile ridge on the Upper paddle for blind differentiation. |
| **FR-2** | Palm-filling ergonomic grip | Contoured control-handle silhouette (flared bottom pinky pommel, tapered palm waist, bulbous top thumb head, rounded palm-filling back — no flat back). |
| **FR-3** | Blind operation — no screen, speaker, mic, or power-button openings | Eliminates unnecessary leak paths; only the joystick and two back buttons penetrate the shell. *(Intentional tradeoff: power-cycling, resetting, or USB-flashing the StickS3 indoors requires opening the tool-free toggle latch since the StickS3 has an internal battery.)* |
| **FR-4** | External power bank + tool-free quick opening on the slope | External USB-C power bank stays warm inside the skier's jacket pocket, feeding the M5StickS3's bottom USB-C port (`X = 0, Y = -9.9 mm`) through a coaxial `5.5 mm` lay-in U-slot & hinge-arc-cleared Back-Shell clamping tongue through the flat bottom dome with a `22 mm` internal bottom plug/Grove pocket. Hinged clamshell + stainless toggle latch still allows tool-free opening for servicing or swapping M5StickS3s. |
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
- **Components / Printable Parts (`v12`, 8 pre-oriented STLs in `stl/`):**
  1. `Front Shell` (`stl/front_shell.stl`) — `Y <= 0` half (`129.5 mm` tall, slim tapered lower palm grip narrowing to `29 × 33.5 mm` at `Z = -38`), tighter `Ø 17.0 mm` snow-blocking joystick opening (`Z = 63.97 mm`) + recessed `Ø 28.0 mm` inner captive-flange pocket (`Y = -18.6..-17.0 mm`), Front `M5` Button guide opening (`12.8 × 7.8 mm` at `Z = 10.50 mm`) + `1.0 mm` inner flange pocket, 2 outer hinge knuckles + `Ø 7.4 mm` top screw-head channel + `5.75 mm` anti-rotation M3 hex locknut trap (`Z = 4.5..10.0 mm`) + `Ø 3.5 mm` screw-tail bore (`Z = 0..4.5 mm`), front latch pad (`45°` `-Z` underside), stepped self-supporting `19 × 13 mm` lower cable pocket + full 3D cradle for M5StickS3 + Joystick HAT, coaxial `4.5 mm` bottom USB-C cord lay-in U-slot (`Y = -9.9 mm`)
  2. `Back Shell` (`stl/back_shell.stl`) — `Y >= 0` half (`129.5 mm` tall, slim tapered lower palm grip), deepened button cavity (`in_yb = 16.6 mm`), 2 offset back-button paddle openings (`18.8 × 9.8 mm` at `Z = 25.5 & 46.5 mm`), 1 center hinge knuckle + `Ø 7.4 mm` top screw-head channel + `5.75 mm` M3 hex locknut trap + `Ø 3.5 mm` tail bore, back latch catch pad (`45°` `-Z` underside), stepped self-supporting `19 × 9.5 mm` lower cable pocket + full 3D cradle for Dual Button Unit (cavity closed above `Z = 54.5 mm`), hinge-arc-cleared `4.5 mm` bottom USB-C clamping tongue, flush lower-back wrist-strap lug (`Z = -45.0..-36.5 mm`, `8.5 mm` tall for `9 mm` clip, tucked cleanly on slim base)
  3. `Joystick Cap` (`stl/joystick_cap.stl`) — **Option 1 (1-piece compact captive w/ `< 8.15 mm` neck)**: `Ø 16.0 mm` deep (`2.4 mm`) concave thumb cup passing through the `Ø 17.0 mm` opening, retained permanently inside `Front Shell`'s recessed pocket by a `Ø 19.6 × 1.6 mm` inner flange (`Y = -18.4..-16.8 mm`, `3.10 mm` clear of HAT face), plus a **`Ø 7.6 mm` cylindrical neck** (`Y = -16.8..-14.0 mm`, fits inside the `< 8.15 mm` HAT housing opening so it never bottoms out) with symmetric double-flat socket (`Ø 4.30 / 3.35 mm`, `3.5 mm` deep). Prints neck-down.
  4. `Joystick Cap Wide Crown` (`stl/joystick_cap_wide_crown.stl`) — **Option 2 (open-center snap-on high-grip wide crown)**: `Ø 24.0 × 6.0 mm` open-center collar (`min_r = 7.30 mm`, 12 raised radial thumb-grip ribs, `Ø 16.40 mm` bore + 4 vertical flex-snap slots + `45°` self-supporting inner rim stop) using Option 1's bowl as its center floor (`5.1 mm` deep thumb cup). **Zero horizontal overhangs → impossible for slicers to fill underside with support/infill.**
  5. `Upper Button Plunger` (`stl/upper_button_plunger.stl`) — `18.2 × 9.2 mm` (`0.30 mm`/side anti-rocking) offset captive trigger paddle centered at `Z = 46.5 mm` (index finger), support-free flat `24.0 × 17.5 × 1.2 mm` inner flange (`Z = 36.3..53.8 mm`, `Y = 15.2..16.4 mm`), raised horizontal tactile ridge (`Z = 48.0 mm`)
  6. `Lower Button Plunger` (`stl/lower_button_plunger.stl`) — `18.2 × 9.2 mm` (`0.30 mm`/side anti-rocking) offset captive smooth trigger paddle centered at `Z = 25.5 mm` (middle finger), support-free flat `24.0 × 17.5 × 1.2 mm` inner flange (`Z = 18.2..35.7 mm`, `Y = 15.2..16.4 mm`)
  7. `Front M5 Button Flush` (`stl/front_m5_button_flush.stl`) — swappable captive plunger for StickS3 front Button A (`X = 0, Z = 10.50 mm`), flat `18.6 × 14.0 × 1.2 mm` inner flange (`Y = -16.6..-17.8 mm`, zero preload), `12.2 × 7.2 mm` shaft sitting `~0.4 mm` flush/recessed to prevent accidental presses; **zero supports**
  8. `Front M5 Button Protruding` (`stl/front_m5_button_protruding.stl`) — swappable protruding plunger for StickS3 front Button A (`+5.5 mm` proud with `1.5 mm` rounded edges like back paddles); **zero supports**
  - *(Reference only, not printed)* `Hardware` component: `M5StickS3`, `Joystick HAT`, `Dual Button Unit`, `Grove Cable Keepout`

---

## 4. Mechanical Architecture (`v7` Printed Baseline & Completed `v8`/`v9` Revisions)

### 4A. Prior `v7` Baseline (First Printed & Tested Draft)
- **Outer Palm-Grip Loft (7 Z-stations, `Z = -27.0` to `+84.5 mm`):** Contoured control-handle silhouette (flared pinky pommel, tapered palm waist, bulbous top thumb head, rounded palm-filling back), planar-trimmed at `Y = 0` with `22.0 mm` bottom cable pocket (`in_z0 = -22.0 mm`).
- **Flush-Recessed `-X` Spine Hinge:** Pin axis at `X = -20.0 mm, Y = 0.0` (`7.6 mm` knuckle OD, 3 interlocking knuckles, `8.6 mm` clearance pockets, top `6.2 mm` screw-entry bore, bottom `7.0 mm` side-entry M3 locknut pocket). Fit confirmed good on print; only issue was trapped supports in the pin bore.
- **Toggle Latch Mounting Pads (`+X`):** Flat vertical landing pads at `X = +22.0 mm` (`Z = 22..44 mm`) straddling `Y = 0` for the PATIKIL 1.5" stainless spring-loaded toggle latch.
- **Controls:** `18 × 10 mm` horizontal back trigger paddles felt great ergonomically on print, but at `14.0 mm` pitch (`4.0 mm` gap) they are close together for ski gloves.

### 4B. Completed `v8`/`v9` Revisions (Addressing First Print Findings)

| # | Problem Found on `v7` Print | `v8`/`v9` CAD & Export Fix | Bodies / Features Rebuilt |
|---|---|---|---|
| **1** | **Hard-to-remove supports** on rounded exterior, trapped inside tiny `3.3 mm` hinge bores, and impossible to remove from `Joystick Cap` (`Y = 0` couldn't sit flat because hinge knuckles protrude `±3.8 mm` past `Y = 0`, and STLs were exported in assembled coordinates). | **Design all 5 parts for clean support-free (or zero-bore-support) FDM printing:**<br>• Print `Front Shell` & `Back Shell` **upright, bottom-up on the flat `Z = -27.0 mm` bottom face** (outer bottom dome already slopes `35.5°` self-supporting; USB-C U-slot, clamping tongue, and flush bottom-back wrist-strap lug sit dead-flat on the bed; top ceilings at `Z = 77.2` / `54.5 mm` bridge straight across the `25 mm` X-rails).<br>• Add **45° chamfered undersides** (`-Z` side in CAD) on `+X` latch pads and both bottom Z-support shelves into the unused corners of the `22 mm` cable pocket; add **`50°` `-X` hinge-opening relief bevels** outside the knuckle zone (`Z < 10` & `Z > 56`) so the clamshell opens `0–90°` cleanly; use only build-plate-only organic support outside the vertical `3.3 mm` pin bore under overhanging knuckle ends.<br>• Redesign `Joystick Cap` (`v9`) to print **thumb-face down** with a `0.8 mm × 45°` outer rim chamfer, a shallow `1.0 mm` 45°-beveled concave dish (`~17 mm` rectilinear bridge), a beveled underside (`Y = -25.7..-23.7 mm`) to the stem, and the D-flat shaft socket pointing straight up.<br>• Updated `steps/08_export_stls.py` to **pre-orient & ground (`min_z = 0`) all 5 binary STLs** in pure Python after export (keeping the step read-only). | `Front Shell`, `Back Shell`, `Joystick Cap`, `steps/08_export_stls.py` |
| **2** | **Mini Dual Button Unit slides around** inside `Back Shell` (only narrow X-rails existed inside a `101 mm` tall cavity; no Z-stops or Y-clamping). | **Full captive cradle in `Back Shell`** (`0.5 mm` per-side clearance for ultra-thin latex/condom, smooth chamfered edges):<br>• **Top Z-stop ceiling** at `Z = 54.5 mm` (close the `Back Shell` cavity above `Z = 54.5 mm` so nothing rattles and the ceiling forms a clean `25 mm` straight bridge between X-rails).<br>• **Bottom Z-stop shoulders** at `Z = 5.5 mm` (`X = -14..-7.5` & `+7.5..+14`, 45° print chamfer on `-Z` underside), leaving a **`15.0 mm` centered notch** to clear the `12–13 mm` Grove HY2.0-4P plug & latex.<br>• **Snug X-rails** at `X = ±12.5 mm` (`Z = 5.5..54.5 mm`).<br>• **Tighter Y-clamping:** reduce `stack_gap` (`1.0 → 0.6 mm`) so closing the clamshell pins the Dual Button Unit cleanly against the back plungers with zero rattle. | `Back Shell` |
| **3** | **USB-C cord exit misaligned** (`v7` hole was at `Y = 0`, whereas `StickS3.stl` puts the USB-C port at `Y = -9.9 mm`, directly above the old wrist-strap lug; `22 mm` pocket height is confirmed sufficient). | **Coaxial lay-in USB-C exit + hinge-arc clearance + flush lower-back strap lug:**<br>• Cut a `5.5 mm` **lay-in U-slot** in `Front Shell`'s flat bottom dome from `Y = 0` forward to `Y = -9.9 mm` (`X = 0`, semicircular end reaching `Y = -12.65 mm`).<br>• Add a **mating clamping tongue** (`Y = 0..-7.1 mm`, `Z = -27..-22 mm`) on `Back Shell`'s flat bottom dome with its **`+X` edge tapered/arc-cleared from `(X = +2.5, Y = 0)` to `(X = +1.3, Y = -7.1)`** around the `(X = -20, Y = 0)` hinge pivot so the clamshell swings `0–90°` with `0.000 mm³` collision while capturing the cord straight down at `Y = -9.9 mm`.<br>• Move the **wrist-strap lug** flush with `Z = -27.0 mm` on the **lower-back of `Back Shell`** (`Y = +15.5..+31.0 mm`, `X = -9..+9 mm`, `Z = -27.0..-17.0 mm`, vertical `10 × 5 mm` pass-through at `Y = +22.5..+27.5 mm`, `3.5 mm` outer bar with `2.5 mm` corner fillets), completely clear of the USB-C exit and keeping `Z = -27.0 mm` dead-flat on the build plate with zero overhang/bridging. | `Front Shell`, `Back Shell` |
| **4** | **M5StickS3 + Joystick HAT slides around, and joystick is too high** when pushed to the top (`v7` had no `Z = 0` bottom shelf, `2 mm` top gap, and unmeasured `joy_center_z = 15 mm`; real HAT shaft is `12.66 mm` from HAT top = `+3.34 mm` high at the `Z = 79` ceiling). | **Full captive cradle in `Front Shell` + drawing-verified joystick position (trusting official STL + engineering drawing `48.0 + 28.63 = 76.63 mm`):**<br>• Update HAT dims from `hardware/hatjoystick_drawing.png`: `joy_h = 28.63 mm`, `joy_d = 13.7 mm`, `joy_center_z = 15.97 mm` → **`z_joy = 63.97 mm`**.<br>• Add **bottom Z-support shelves** at `Z = -0.5 mm` (`X = -14..-8.5` & `+8.5..+14`, `Y = -14.5..-0.5`, 45° print chamfer on `-Z` underside) leaving a `17.0 mm` wide center channel for USB-C + Grove plugs — StickS3 never rests on the USB-C cord.<br>• Lower **top Z-datum ceiling** to `Z = 77.2 mm` (`77.7 mm` internal height = `~0.53 mm`/end clearance above the `76.63 mm` downloaded-spec stack).<br>• Extend **X-rails** full height (`Z = -0.5..77.2 mm`, `X = ±12.5 mm`) and add **front Y-datum ribs** along the left/right edges (`X = ±10.5..±12.5`, `Y = -17.0..-14.5 mm`) matching `StickS3.stl`'s true `14.0 mm` edge thickness (`0.5 mm` clearance) while leaving `2.0 mm` clearance (`Y = -17.0`) over the centered M5 front button. | `Hardware`, `Front Shell` |
| **5** | **Bare joystick shaft (no stock cap, sliding type)** — bare shaft is `Ø 4.0 mm` (`3.0 mm` D-flat) ending at `Y = -16.7 mm`, which `v7`'s `Y = -18.5 mm` cap could not reach. | **Low-profile sliding `Joystick Cap` (`v9`, `13.5 mm` tall, `Y = -14.5..-28.0 mm`):**<br>• Beefy `Ø 7.5 mm` stem nose at `Y = -14.5 mm` → `Ø 8.5 mm` at `Y = -17.5..-23.7 mm` (`1.6 mm` PETG wall around socket, `0.8 mm` nominal gap to HAT face `Y = -13.7 mm` — zero click margin if real click ≥ `0.8 mm` or latex sits between; `4.75 mm` radial travel inside `Ø 18 mm` hole).<br>• **`Ø 4.30 mm` D-flat socket** (`3.35 mm` across flat, `3.0 mm` deep `Y = -14.5..-17.5 mm`) with `0.4 mm` entry chamfer resists twisting and pull-off on the bare `3.0 mm` stub shaft.<br>• **Low-profile beveled thumb pad:** flares `Y = -23.7..-25.7 mm` to `Ø 24 mm` (front face `Y = -28.0 mm`, `0.8 mm × 45°` bed chamfer, `1.0 mm` dish) — `0.0000 mm³` collision vs `Front Shell` under assumed `±4.0 mm` slide + `+0.8 mm` click; re-verify & lower further if real measured slide travel is `< 4.0 mm`. | `Joystick Cap` |
| **6** | **Back buttons too close together for ski gloves** (`14.0 mm` pitch / `4.0 mm` gap between `10 mm` paddles risks pressing both or the wrong one). | **Offset ("cranked") captive trigger paddles (`±3.5 mm` Z-shift) with asymmetric flanges & centered actuator nubs:**<br>• **Asymmetric `1.2 mm` thick inner flanges (`22 × 16.0 mm`):** Upper spans `Z = 37.0..53.0 mm`, Lower spans `Z = 19.0..35.0 mm` → **`2.0 mm` gap** between flanges (zero collision) and **`≥ 1.6 mm` captive overlap** past all 4 edges of the offset paddle holes (`Z = 20.6..30.4` & `41.6..51.4`).<br>• **Centered `Ø 9.0 × 0.8 mm` inner actuator nubs** at `Z = 29.0` & `43.0 mm` reach cleanly inside `Unit_Dual_Button.stl`'s fixed `Ø 17.8 mm` (`Ø 12 mm` ID) bezel shrouds so offset finger pushes never rock onto the rigid shroud rim; bump `in_yb` to `15.1 mm` (`back_plunger_gap = 2.5 mm`) to fit nub + flange + thin latex.<br>• Shift **Upper paddle** (`18 × 9 mm`) UP to **`Z = 46.5 mm`** (`Z = 42.0..51.0`, tactile ridge at `Z = 48.0 mm`) and **Lower paddle** (`18 × 9 mm`) DOWN to **`Z = 25.5 mm`** (`Z = 21.0..30.0`) → **`21.0 mm` center-to-center pitch** and **`12.0 mm` finger-separating gap** (`11.2 mm` solid PETG bridge — 3× wider than `v7`). | `Back Shell`, `Upper Button Plunger`, `Lower Button Plunger` |

---

## 5. Dimensional & Parameter Specification

**Source Legend:** `MEASURED` = caliper-verified by user · `DATASHEET` = manufacturer spec · `ESTIMATE` = parameterized placeholder pending measurement · `DESIGN` = chosen CAD design parameter.

| Parameter | Value | Source | Notes |
|---|---:|---|---|
| `stick_w` | **`24.0 mm`** | **STL-VERIFIED** | M5StickS3 width (X) — confirmed from official `StickS3.stl` (`24.0 × 48.0 × 15.0 mm`) |
| `stick_h` | **`48.0 mm`** | **STL-VERIFIED** | M5StickS3 height (Z) — confirmed from official `StickS3.stl` |
| `stick_d` | **`15.0 mm`** | **STL-VERIFIED** | M5StickS3 overall depth (Y): `14.0 mm` body at edges + `1.0 mm` centered M5 button (`X = ±5.8 mm`); Front Y-datum ribs sit at `Y = -14.5 mm` |
| `stick_h + joy_h` (A) | **`76.63 mm`** | **DRAWING-VERIFIED** | `48.0 + 28.63 = 76.63 mm` (authoritative downloaded specs; `joy_h = 28.63 mm` in `v8`, cradle `Z = -0.5..77.2 mm`) |
| `joy_w` | **`24.0 mm`** | **DRAWING-VERIFIED** | Joystick HAT width (X) — `hardware/hatjoystick_drawing.png` |
| `joy_d` (B) | **`13.7 mm`** | **DRAWING-VERIFIED** | Joystick HAT body depth (Y, excluding shaft; `16.7 mm` total w/ shaft) — `hardware/hatjoystick_drawing.png` |
| `joy_center_z` (C) | **`15.97 mm`** | **DRAWING-VERIFIED** | `28.63 - 12.66 = 15.97 mm` above StickS3 top seam (`12.66 mm` from HAT top → `z_joy = 63.97 mm`) |
| `joy_shaft_d` (D) | **`4.00 / 3.04 mm`** | **MEASURED** | Bare symmetric double-flat shaft (`Ø 4.00 mm` round, `3.04 mm` across TWO opposite parallel flats) |
| `joy_shaft_len` (E) | **`3.00 / 2.70 mm`** | **MEASURED** | Unclicked `3.00 mm` (`Y = -16.7 mm`), clicked `2.70 mm` → **`0.30 mm` real click stroke** |
| Joystick slide / click travel | `±4.0 (EST) / 0.30 mm (MEAS)` | **EST / MEASURED** | Click stroke measured **`0.30 mm`** (`0.60 mm` nose gap = `2×` margin); max slide travel still estimated at `±4.0 mm` |
| `btn_unit_w` | **`24.0 mm`** | **STL-VERIFIED** | Mini Dual Button Unit width (X) — confirmed from official `Unit_Dual_Button.stl` |
| `btn_unit_h` | **`48.0 mm`** | **STL-VERIFIED** | Mini Dual Button Unit height (Z) — confirmed from official `Unit_Dual_Button.stl` |
| `btn_unit_d` (F) | **`8.0 mm`** | **STL-VERIFIED** | Mini Dual Button Unit body thickness (Y, excluding caps/shrouds) |
| `btn_cap_h` / stroke (G) | **`3.50 / 2.85 mm`** | **MEASURED** | Flat-card test confirmed caps sit proud of white rims; `3.50 mm` unpressed / `2.85 mm` pressed (**`0.65 mm` stroke**); `v10` flat plunger inner face at `Y = 13.8 mm` (`in_yb = 15.1 mm`) |
| `btn_pitch` (H) | **`14.0 mm`** | **STL-VERIFIED** | Real native buttons are `14.0 mm` apart (`23.0 mm` & `37.0 mm` from Grove end → `Z = 29.0 & 43.0 mm`) |
| `btn_cap_d` (I) | **`11.55 mm`** | **MEASURED** | Native red/blue button cap diameter |
| `btn_offset_z` | `6.0 mm` | DESIGN (tunable) | Vertical Z offset of Dual Button Unit for hand/glove ergonomics |
| `stack_gap` | **`0.6 mm`** | **DESIGN (v8)** | Tightened gap between M5StickS3 back and Dual Button Unit front for thin latex (condom) clamping |
| `cradle_clr` | **`0.5 mm`** | **DESIGN (v8)** | Per-side internal cradle clearance for ultra-thin latex membrane + FDM tolerance |
| `cable_pocket_h` (M) | **`40.0 mm`** | **DESIGN / MEASURED (v11)** | Extended `+18.0 mm` (`22 → 40 mm`) for palm-filling `129.5 mm` handle; keeps entire `25.8 mm` USB-C plug/boot inside pocket with `14.2 mm` bend room |
| `usb_exit_d` / `usb_exit_y` | **`4.5 / -9.9 mm`** | **MEASURED (v11)** | Only flexible `3.5 mm` silicone cord exits bottom dome (`25.8 mm` boot stays inside `40 mm` pocket); `4.5 mm` lay-in U-slot & hinge-arc tongue (`Y = -9.9 mm`) |
| `wall` | `3.0 mm` | DESIGN | Minimum PETG shell wall thickness |
| `clr_xy` / `clr_front` / `clr_top` | `2.0 / 2.0 / 0.57 mm` | DESIGN (v8) | Outer cavity clearance (`48.0 + 28.63 + 0.57 = 77.20 mm` ceiling); electronics located positively by `0.5 mm`-clearance cradle rails & Z-stops |
| `back_plunger_gap` | **`4.0 mm`** | **DESIGN (v11)** | `+1.5 mm` deeper depression space (`in_yb = 16.6 mm`); flat `1.2 mm` plunger flanges at `Y = 15.2..16.4 mm` (`0.2 mm` clear of wall, zero nub, zero preload) |
| `joy_opening_d` | **`17.0 mm`** | **DESIGN (v11)** | Tighter snow-blocking opening centered at `Z = 63.97 mm`; passes Option 1 `Ø 16.0 mm` cup during assembly and retains `Ø 19.6 mm` inner flange (`1.3 mm` radial capture) |
| `joy_cap_d` / `joy_cap_h` | **`16.0 / 24.0 mm`** | **DESIGN (v11)** | **Option 1 (`Joystick Cap`):** `Ø 16.0 mm` compact deep (`2.4 mm`) concave cup + `Ø 19.6 × 2.4 mm` captive inner flange (`Y = -14.3..-29.5 mm`, symmetric double-flat `Ø 4.30 / 3.35 mm` socket). **Option 2 (`Joystick Cap Wide Crown`):** `Ø 24.0 mm` snap-on crown (`2.6 mm` concave bowl + 12 radial ribs, `Y = -26.2..-34.4 mm`) |
| `paddle_w` / `paddle_h` / `paddle_offset_z` | **`18.2 / 9.2 / 3.5 mm`** | **DESIGN (v11)** | Offset anti-rocking horizontal trigger paddles at `Z = 25.5 & 46.5 mm` (`21.0 mm` pitch, `0.30 mm`/side in `18.8 × 9.8 mm` holes, `6.0 mm` protrusion); support-free flat `24.0 × 17.5 × 1.2 mm` inner flanges (`Z = 18.2..35.7` & `36.3..53.8 mm`, `Y = 15.2..16.4 mm`, `0.6 mm` center gap) |
| `hinge_pin_d` / entry / hex nut trap | **`3.3 / 7.4 / 5.75 mm`** | **MEASURED (v11)** | M3×55 mm screw (`5.39 mm` head) in `Ø 7.4 mm` top entry channel (`Z = 56..86 mm`); **`5.75 mm` across-flats anti-rotation M3 hex locknut trap** (`Z = 4.5..10.0 mm`, parallel Y-walls + `60°` `+X` V-seat for `5.50 mm` DIN 985 nut) + `Ø 3.5 mm` tail bore (`Z = 0..4.5 mm`) |
| `latch_hole_d` (D) | **`3.30 mm`** | **MEASURED (v13)** | M3 clearance hole for measured `0.127"` (`3.23 mm`) PATIKIL 1.5" latch; all 4 holes backed by flush `5.75 mm` M3 hex locknut pockets (`4.5 mm` wall for `M3×10–12 mm` screws) |
| `latch_hole_pitch` (B / F) | **`13.97 / 14.22 mm`** | **MEASURED (v13)** | Catch plate (`Front Shell`): 2 side-by-side holes `B = 0.55"` (`13.97 mm`) at `Y = -9.30 mm`; Toggle body (`Back Shell` extended ear `Y = +0.5..+29.5 mm`): 2 in-line holes `F = 0.56"` (`14.22 mm`, skipping middle rivet) at `Y = +7.10 & +21.32 mm` |
| Latch span & total length (H / G) | **`17.6 / 47.5 mm`** | **MEASURED (v13)** | Catch `22.20 × 12.70 mm` (`A × C`), toggle base `11.51 mm` (`E`); mounted at `H_mount = 18.6 mm` (`+1.0 mm` spring preload); `31.5 mm` 2-piece fit test coupon exported to `stl/test_latch_front.stl` & `stl/test_latch_back.stl` |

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
- **v1 Waterproofing:** Ultra-thin latex membrane (**condom** or **12" latex balloon**)
- **v2 Waterproofing:** **2.0 mm Buna-N 70A O-ring cord** (rated `-30°F` to `250°F`) + local latex membrane stock

### FDM Print Settings (Prusa MK4IS / Bambu — Updated for `v17`, 100% ZERO SUPPORTS across all 12 STLs!)
- **Material & Strength:** PETG, `0.4 mm` nozzle, `0.20 mm` layer height, **4 perimeters**, **25% gyroid infill**, **`Extrusion multiplier = 1.00`**
- **Supports:** **`None` (`support_material = 0`) across ALL 12 STLs — `Front Shell`, `Back Shell`, `Hand Guard`, and all 9 control parts!**
  - Moving the hinge to the flat-bottomed `-Z` horizontal hinge (`Z = -60.0 mm` directly on the build plate, with `45°` teardrop horizontal M3 bore & `60°`-peaked hex nut socket) and laying `Hand Guard` flat on its coplanar `25°` side face (`84.4 × 148.0 × 12.0 mm`) eliminates all supports completely.
- **MK4IS PETG Anti-Shift / Anti-Knock Settings:**
  - **Travel speed:** **`200 mm/s`** *(drop from default `300 mm/s`)*
  - **Accelerations:** **`Default / Travel / Infill / Perimeter / Solid infill ≤ 2000 mm/s²`** *(drop `Infill` from `4000` and `Perimeter` from `2500`)*
  - **Z-hop:** Straight **`0.4 mm` retract lift** with **Ramping lift OFF** (`travel_ramping_lift = 0`)
  - **Bed prep:** Warm water + dish-soap washed textured sheet + clean heater block / silicone sock
- **`Hand Guard` & Small Parts (`Supports: None`, `Outer brim only` `5 mm` w/ `0.0 mm` separation gap):**
  - `hand_guard.stl` *(flat-printed `60.5 × 111.1 × 24.6 mm` mitten-contoured open-bottom guard: `18 mm` top gap → `35 mm` lower gap w/ `4.6 mm` flexible PETG leaf spring & `12.6 → 24.6 mm` width flare, `887.0 mm²` flat bed contact)*, `joystick_cap.stl` *(cup-face down, solid 360° `Ø 9.0 mm` inner head + tapered `4.58×3.58 → 4.36×3.38 mm` condom-grip socket + `< 8.15 mm` inner tip step — **always print alongside the shells or as 2 copies spaced `60+ mm` apart w/ `85%` max fan** so its narrow top neck cools solid between layers!)*, `joystick_retaining_clip.stl` *(unbroken `Ø 27.4 × 1.6 mm` flat glide plate + keyhole push-through `Ø 9.5 mm` → `5.72 mm` spring-jaw snap throat → `Ø 6.24 mm` center grip socket)*, `joystick_cap_wide_crown.stl`, `upper_button_plunger.stl`, `lower_button_plunger.stl`, `front_m5_button_flush.stl`, `front_m5_button_protruding.stl`, `side_power_button.stl`, `side_program_button.stl`, plus ~15-min bottom-hinge test coupon `test_bottom_hinge_front.stl` & `test_bottom_hinge_back.stl` (`16.0 mm` tall).
- **`Front Shell` & `Back Shell` (`front_shell.stl`, `back_shell.stl` — `153.5 mm` tall, `Supports: None`!):**
  - **Supports:** **`None`** *(lower `-Y` palm-heel swell `≤ 27°`, `45°` top guard socket boss, `45°` side-button collars, full `45°` pyramid upper cavity ceilings, `45°` internal `Joystick HAT` / `Dual Button` rear backstops, `±X` seam rails, solid-floored `-Y` front-entry & `-X` side-entry top-latch hex nut slots w/ `3.60 × 0.35 mm` ceiling bridge-sag relief channels + `0.20 mm` hole diaphragms, and flat-bottomed offset horizontal `M3 × 25 mm` hinge w/ coaxial `-X` `Ø 6.80 mm` teardrop screw tunnel print 100% support-free!)*
  - **Brim:** **`Outer brim only`**, **`10 mm` width**, **`0.0 mm` brim separation gap**.
  - **Hardware & control assembly (`v19`):**
    - **Keyhole Slide-and-Snap Joystick Retainer:** Before inserting electronics, push `Joystick Cap` from outside `Front Shell` through the `Ø 15.6 mm` hole and hold it at the **bottom (`-Z`)** of the opening; drop `Joystick Retaining Clip`'s `Ø 9.5 mm` keyhole entry circle over `Joystick Cap`'s `Ø 9.0 mm` head and **slide the flange down (`-Z`)** until the two PETG spring jaws **click** around the `Ø 6.2 mm` neck at the center of the disk; then seat the condom-wrapped `M5StickS3 + Joystick HAT` post into the tapered double-flat socket.
    - **Removable Flexible Open-Bottom `Hand Guard`:** Push `Hand Guard` straight into `Front Shell`'s reinforced top `25°` diagonal socket (`Z = +68.5..+87.3 mm`) until the split-fork tenon clicks locked (pinch the rear-side release window to pull out).
    - **Offset Bottom Hinge + Removable USB-C Cord:** Press `1× M3` stainless nut into `Front Shell`'s `+X` 6-sided `5.72 mm` hex socket (`X = +19.20..+23.40 mm`), align the two halves, and slide **`1× M3 × 25 mm`** stainless socket-head bolt + `2.5 mm` hex key straight in through `Back Shell`'s coaxial `-X` teardrop access tunnel into `Front Shell`'s counterbore (`X = -1.80 mm` shoulder). The plugged-in USB-C cord lays directly in/out of the diagonal `-X` bottom slot (`(0, -9.9) → (-9.60, 0.0)`) whenever the clamshell is open without touching the hinge bolt.
    - **Top PATIKIL Latch:** Slide `2× M3` nuts ~`6 mm` into `Front Shell`'s two `-Y` front-entry hex slots and `2× M3` nuts into `Back Shell`'s two `-X` side-entry hex slots until all 4 stop in their closed `120°` hex V-stops directly under the holes, poke through the `0.20 mm` bridge diaphragms from the top, and fasten with `4× M3 × 10–12 mm` screws.

### v1 Balloon Waterproofing & Edge-Protection Protocol
- **Edge protection:** Lightly deburr/sand any sharp internal PETG edges around the `Ø 18 mm` joystick opening, both `18.8 × 9.8 mm` back-button openings, internal cradle corners, and hinge pockets before assembly so thin latex cannot nick or tear in freezing temps.
- **USB-C cable neck seal:** Pull the balloon/condom neck down around the silicone USB-C cable inside the `22 mm` bottom pocket and cinch tightly with a **mini zip-tie or silicone band** (if the cable OD is `< 5.0 mm`, add a 2-turn wrap of self-fusing silicone tape where the `5.5 mm` U-slot & clamping tongue grip the cord so snow/slush cannot wick up the slot).
- **Joystick interface:** Validate on the `v9` print whether pressing `Joystick Cap` *over* the stretched latex grips securely without tearing or pulling off, or whether mounting `Joystick Cap` directly on the bare D-shaft *under* a thin latex finger cot / balloon nose works better.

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

1. **CAD Checks (Completed on `v9`):** `check_overlaps.py` verified `0` overlaps across all 9 bodies; `check_kinematics.py` verified `0.0000 mm³` collision vs shells across `0–90°` hinge sweep, `-0.8 mm` plunger presses, and assumed `±4.0 mm` joystick slide + `+0.8 mm` center-click (plus HAT-face & shroud-rim clearance checks); orthographic renders inspected (`renders/v08_*.png`, `renders/v09_*.png`); all 5 pre-oriented STLs grounded at `min_z = 0` in `stl/`.
2. **Draft Hand-Fit & Actuation Print (`v9`):** Print `stl/` parts and test grip, thumb reach, real back-button actuation (no dead travel / no preload / no edge-press binding), joystick slide + center-click + cap retention, and index/middle finger alignment (`btn_offset_z`) in actual ski gloves.
3. **Freezer + Wet-Snow Test (Pre-Slope):** Assemble the PETG case with a **dummy/electronics block wrapped in a dry paper towel** inside the latex balloon/condom, **route the actual silicone USB-C cable out the bottom U-slot with the balloon neck cinched around the cable**, freeze for **2 hours**, cycle latch, hinge, joystick, and both back paddles 20 times in ski gloves, yank the wrist strap firmly, and pack in wet snow/splash water — confirm zero cracks and bone-dry paper towel.
4. **Haptic Slope Test:** Iterate motor placement on the mountain using warm KT-tape + cloth strips before bonding permanent iron-on pockets.

---

## 9. Unknowns & Open Questions (Edit Here)

### A. Hardware Dimensions (Verified vs. Pending)
- [x] **Joystick HAT (`B`, `C`, `D`, `E`):** Verified from official M5Stack engineering drawing (`hardware/hatjoystick_drawing.png`): `24.0 × 28.63 × 13.7 mm` body (`16.7 mm` w/ bare shaft), shaft center `12.66 mm` from HAT top (`joy_center_z = 15.97 mm`), bare `Ø 4.0 mm` (`3.0 mm` flat) shaft protruding `3.0 mm` (no stock cap supplied).
- [x] **M5StickS3 (`StickS3.stl`) & Mini Dual Button Unit (`Unit_Dual_Button.stl`):** Verified exact dimensions (`StickS3`: `24×48×15 mm`, USB-C port at `X = 0, Y = -9.9 mm`, Grove port at `X = 0, Y = -4.6 mm`; `Dual Button`: `24×48×8 mm` body + `4.0 mm` button protrusion = `12.0 mm` total, `14.0 mm` button pitch at `23 mm` & `37 mm` from Grove end, `12 mm` button caps).
- [x] **Dual Button red/blue cap height & click stroke:** Measured `Ø 11.55 mm` caps, `3.50 mm` unpressed / `2.85 mm` pressed (`0.65 mm` stroke); flat-card test confirmed caps sit proud of white rims (`v10` uses support-free flat `24.0 × 17.5 × 1.2 mm` flanges at `Y = 13.8..15.0 mm`).
- [x] **Joystick HAT shaft & click stroke:** Measured symmetric double-flat shaft (`Ø 4.00 mm` round, `3.04 mm` across TWO opposite parallel flats, `3.00 mm` unclicked / `2.70 mm` clicked = `0.30 mm` click stroke); `v10` cap uses matching double-flat socket with `0.60 mm` click clearance (`2×` real stroke). *(Max radial slide travel still conservatively assumed `±4.0 mm`.)*
- [x] **Silicone USB-C cable jacket OD & boot length:** Measured `3.5 mm` cord OD, `5.6 mm` strain-relief jacket extending `25.8 mm` into the bottom dome (`v10` U-slot & tongue widened to `5.8 mm`).
- [x] **M3 hinge screw head & wrist-strap clip:** Measured `5.39 mm` screw head (`v10` top entry bore widened `6.2 → 7.4 mm`) and `9 mm` wrist-strap clip (`v10` strap lug Z-height reduced `10.0 → 8.5 mm`).
- [x] **PATIKIL 1.5" Toggle Latch (`A–H`):** Measured `A = 22.20 mm` (`0.874"`), `B = 13.97 mm` (`0.55"`), `C = 12.70 mm` (`0.50"`), `D = 3.23 mm` (`0.127"`), `E = 11.51 mm` (`0.453"`), `F = 14.22 mm` (`0.56"`, in-line skipping middle rivet), `G = 47.5 mm`, `H = 17.6 mm`. Integrated in `v13` (`17_v13_measured_latch.py`) with 4 flush M3 hex locknut pockets and fast 31.5 mm 2-piece test coupon (`stl/test_latch_front.stl`, `stl/test_latch_back.stl`).
- [x] **CAD `v10` build:** Implemented all caliper-verified updates in [14_v10_caliper_verified.py](steps/14_v10_caliper_verified.py), verified `0` static overlaps, `0` unhealthy timeline items, and `0.0000 mm³` across all 17 kinematic checks, inspected renders (`renders/v10_*.png`), saved `versions/case_v10_caliper_verified.f3d`, and exported all 5 pre-oriented STLs to `stl/`.

### B. Ergonomic & Mechanical Unknowns (Validate on `v9` Print)
- [ ] **Glove grip & `btn_offset_z`:** Whether `btn_offset_z = 6.0 mm` places the two back plungers naturally under index and middle fingers in bulky ski gloves (and thinner photographer gloves).
- [ ] **Plunger stack-up, durability & edge-press binding:** Verify the `1.2 mm` asymmetric flanges (`22 × 16.0 mm`) + `0.8 mm` nubs actuate crisply without preloading, without bottoming on the shroud, and without rocking/binding when pressed near the outer edges of the `±3.5 mm` offset paddles (`0.4 mm` guide clearance).
- [ ] **Joystick Cap retention & rocking load:** Verify whether pressing `Joystick Cap` over stretched latex grips securely under thumb sliding (or should mount under a finger cot / latex boot), and whether the `13.5 mm` height causes excessive rocking load on the `3.0 mm` shaft.
- [ ] **Hinge & latch clearance in cold:** Confirm `0.5 mm` hinge knuckle clearance and `0.4 mm` plunger radial clearance stay bind-free after freezing for 2 hours.

### C. Waterproofing & v2 Upgrade Unknowns (See [SPEC_V2_WATERPROOF.md](SPEC_V2_WATERPROOF.md))
- [ ] **v1 balloon longevity & USB-C neck seal:** How many slope M5StickS3 swaps a single latex membrane survives in freezing temps before tearing, and whether the cinched neck + `5.5 mm` U-slot stays dry around the actual USB-C cable.
- [ ] **v2 O-ring compression & NinjaFlex cold flex:** Validate `2.0 mm` Buna-N 70A O-ring compression under 2× PATIKIL latches (`1.68 / 1.72 / 1.76 mm` test coupon), `0.60 mm` NinjaFlex 85A dual-dome back-button boot stiffness at `-15°C`, clamped finger-cot joystick bezel, and bolted split NinjaFlex USB-C bung.

### D. Wearable Haptic Motor Pocket Unknowns
- [ ] **Optimal body positions:** Best motor locations on torso/arm to feel clearly through a ski base layer while skiing (to be determined on-slope with warm KT-tape + cloth strips).
- [ ] **KT tape cold adhesion:** Confirm friction-activated KT tape holds reliably on the outside of the specific base-layer fabric during multi-hour ski runs.
- [ ] **Base-layer iron tolerance:** Verify the chosen ski base layer tolerates iron-on stretch hem tape (with a pressing cloth) before bonding permanent Phase 2 pockets.
