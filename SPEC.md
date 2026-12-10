# Design Specification: Ski Controller Case for Claude & Haptic Motor Pockets

**Status:** Draft v1.3 (updated with official Joystick HAT drawing + `v9` sliding Joystick Cap built & verified)  
**Target Ski-Ready Deadline:** 2026-12-21  
**Current CAD Baseline:** `versions/case_v09_sliding_joy_cap.f3d` (9 bodies, 0 overlaps, 0 unhealthy timeline items)  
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
- **Components / Printable Parts:**
  1. `Front Shell` (`stl/front_shell.stl`) — `Y <= 0` half, joystick opening (`Z = 63.97 mm`), 2 outer hinge knuckles + `50°` `-X` opening relief bevel, front latch pad (45° `-Z` underside), full 3D cradle for M5StickS3 + Joystick HAT, coaxial bottom USB-C lay-in U-slot (`Y = -9.9 mm`)
  2. `Back Shell` (`stl/back_shell.stl`) — `Y >= 0` half, 2 offset back-button paddle openings (`Z = 25.5 & 46.5 mm`), 1 center hinge knuckle + `50°` `-X` opening relief bevel, back latch catch pad (45° `-Z` underside), full 3D cradle for Dual Button Unit (cavity closed above `Z = 54.5 mm`), hinge-arc-cleared bottom USB-C clamping tongue, flush lower-back wrist-strap lug (`Z = -27.0..-17.0 mm`, vertical `10 × 5 mm` pass-through)
  3. `Joystick Cap` (`stl/joystick_cap.stl`) — `Ø 24 mm` support-free low-profile sliding thumb puck (`13.5 mm` tall, `Y = -14.5..-28.0 mm`, `±4.0 mm` slide + `+0.8 mm` click clearance) with beefy `Ø 7.5→8.5 mm` stem and `Ø 4.30 mm` (`3.35 mm` D-flat) bare-shaft socket
  4. `Upper Button Plunger` (`stl/upper_button_plunger.stl`) — `18 × 9 mm` offset captive trigger paddle centered at `Z = 46.5 mm` (index finger), asymmetric inner flange (`Z = 37.0..53.0 mm`) with Ø 9 mm actuator nub at `Z = 43.0 mm`, raised horizontal tactile ridge
  5. `Lower Button Plunger` (`stl/lower_button_plunger.stl`) — `18 × 9 mm` offset captive smooth trigger paddle centered at `Z = 25.5 mm` (middle finger), asymmetric inner flange (`Z = 19.0..35.0 mm`) with Ø 9 mm actuator nub at `Z = 29.0 mm`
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
| `joy_shaft_d` (D) | **`4.0 mm`** | **DRAWING-VERIFIED** | Bare joystick shaft (`Ø 4.0 mm`, `3.0 mm` D-flat; no stock cap supplied) — `hardware/hatjoystick_drawing.png` |
| `joy_shaft_len` (E) | **`3.0 mm`** | **DRAWING-VERIFIED** | Bare shaft protrusion past HAT front face (`16.7 - 13.7 = 3.0 mm`, ending at `Y = -16.7 mm`) |
| Joystick slide / click travel | `±4.0 / 0.8 mm` | **ESTIMATE (TBD)** | **Not on drawing** — caliper-measure real radial slide stop and inward click stroke before `v10`/`v2` |
| `btn_unit_w` | **`24.0 mm`** | **STL-VERIFIED** | Mini Dual Button Unit width (X) — confirmed from official `Unit_Dual_Button.stl` |
| `btn_unit_h` | **`48.0 mm`** | **STL-VERIFIED** | Mini Dual Button Unit height (Z) — confirmed from official `Unit_Dual_Button.stl` |
| `btn_unit_d` (F) | **`8.0 mm`** | **STL-VERIFIED** | Mini Dual Button Unit body thickness (Y, excluding shrouds) — `12.0 mm` total to shroud rim |
| `btn_cap_h` (G) | **`4.0 mm`** | **STL-VERIFIED (shroud only)** | Fixed `Ø 17.8 mm` bezel shrouds protrude `4.0 mm` (`8→12 mm`); **red/blue cap face height & click stroke are UNMEASURED (TBD — measure with calipers!)** |
| `btn_pitch` (H) | **`14.0 mm`** | **STL-VERIFIED** | Real native buttons are `14.0 mm` apart (`23.0 mm` & `37.0 mm` from Grove end → `Z = 29.0 & 43.0 mm`) |
| `btn_cap_d` (I) | **`12.0 mm`** | **STL-VERIFIED** | Native button top cap `12.0 mm` dia (`~17.8 mm` bezel collar) |
| `btn_offset_z` | `6.0 mm` | DESIGN (tunable) | Vertical Z offset of Dual Button Unit for hand/glove ergonomics |
| `stack_gap` | **`0.6 mm`** | **DESIGN (v8)** | Tightened gap between M5StickS3 back and Dual Button Unit front for thin latex (condom) clamping |
| `cradle_clr` | **`0.5 mm`** | **DESIGN (v8)** | Per-side internal cradle clearance for ultra-thin latex membrane + FDM tolerance |
| `cable_pocket_h` (M) | **`22.0 mm`** | **MEASURED / VERIFIED** | Bottom internal pocket for USB-C plug/boot + Grove loop + tied latex neck (confirmed sufficient on `v7` print) |
| `usb_exit_d` / `usb_exit_y` | **`5.5 / -9.9 mm`** | **STL-VERIFIED (v8)** | Coaxial USB-C lay-in U-slot & clamping tongue aligned to StickS3 USB-C port (`X = 0, Y = -9.9 mm`; Grove at `Y = -4.6 mm`); **actual silicone USB-C cable OD TBD (measure)** |
| `wall` | `3.0 mm` | DESIGN | Minimum PETG shell wall thickness |
| `clr_xy` / `clr_front` / `clr_top` | `2.0 / 2.0 / 0.57 mm` | DESIGN (v8) | Outer cavity clearance (`48.0 + 28.63 + 0.57 = 77.20 mm` ceiling); electronics located positively by `0.5 mm`-clearance cradle rails & Z-stops |
| `back_plunger_gap` | **`2.5 mm`** | **DESIGN (v8)** | Space from native button shrouds (`Y = 12.6`) to inner back wall (`Y = 15.1`) for `0.8 mm` Ø 9 mm actuator nub + `1.2 mm` flange + thin latex + smooth travel |
| `joy_opening_d` | `18.0 mm` | DESIGN | Front opening diameter centered at `Z = 63.97 mm` for full `±4.75 mm` radial sliding travel around `Ø 8.5 mm` stem |
| `joy_cap_d` / `joy_cap_h` | `24.0 / 6.5 mm` | DESIGN (v9) | Low-profile support-free sliding thumbstick cap (`13.5 mm` total, `Y = -28.0` front, underside `Y = -25.7..-23.7`); `Ø 7.5→8.5 mm` stem reaches `Y = -14.5 mm` (`Ø 4.30 mm`, `3.35 mm` D-flat, `3.0 mm` deep socket) |
| `paddle_w` / `paddle_h` / `paddle_offset_z` | **`18.0 / 9.0 / 3.5 mm`** | **DESIGN (v8)** | Offset horizontal trigger paddles at `Z = 25.5 & 46.5 mm` (`21.0 mm` pitch, `12.0 mm` gap, `0.4 mm` clearance, `6.0 mm` protrusion); asymmetric `22 × 16.0 mm` inner flanges (`Z = 19..35` & `37..53 mm`) + Ø 9 × 0.8 mm centered nubs |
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
- **v1 Waterproofing:** Ultra-thin latex membrane (**condom** or **12" latex balloon**)
- **v2 Waterproofing:** **2.0 mm Buna-N 70A O-ring cord** (rated `-30°F` to `250°F`) + local latex membrane stock

### FDM Print Settings (Single Print Head — Bambu / Prusa)
- **Material:** PETG (single extruder, all 5 parts can print on one plate; PLA acceptable for indoor draft fit check only)
- **Nozzle / Layers:** `0.4 mm` nozzle, `0.20 mm` base layer height + **Adaptive / Variable Layer Height** on shells for a smooth palm contour
- **Strength:** 4 perimeters (walls), 25% gyroid infill
- **Supports (PETG — `v8`/`v9`):** **None** on `Joystick Cap`; minimal build-plate-only supports on the other parts:
  - `Front Shell` & `Back Shell`: all outer domes, cavities, cradle shelves, USB-C slot/tongue, and flush bottom-back wrist-strap lug print support-free; only the overhanging hinge knuckle ends need **Organic, On build plate only, `0.25 mm` top Z-gap** outside the vertical `3.3 mm` hinge pin bores so the pin bores stay 100% clear. Use a `5 mm` outer brim on the tall shells for Prusa bed adhesion.
  - `Upper/Lower Button Plungers`: print **flange-side down** with a tiny `0.8 mm` (4-layer) build-plate-only support under the outer flange rim around the centered `Ø 9.0 × 0.8 mm` actuator nub (snaps off flat in seconds; or omit the nub if native button caps sit `≥ 1.5 mm` proud of the shroud). *(Never use "Everywhere" supports.)*
- **Orientation (auto-oriented & grounded `min_z = 0` in exported STLs for `v9`):**
  - `Front Shell` & `Back Shell`: **Upright, bottom-up on the flat `Z = -27.0 mm` bottom face** (USB-C lay-in slot, clamping tongue, and flush bottom-back wrist-strap lug sit dead-flat on the bed; outer bottom dome slopes `35.5°` self-supporting; vertical hinge pin bores stay 100% clear; bottom Z-support shelves & `+X` latch pads self-support via 45° `-Z` chamfers; top ceilings at `Z = 77.2` / `54.5 mm` bridge cleanly across the `25 mm` X-rails).
  - `Joystick Cap`: **Thumb-face down on the `24 mm` pad** (`13.5 mm` tall, `0.8 mm × 45°` outer rim chamfer, `1.0 mm` dish bridged rectilinearly, beveled underside to `Ø 8.5→7.5 mm` stem, and `Ø 4.30 mm` / `3.35 mm` D-flat shaft socket pointing straight up).
  - `Upper/Lower Button Plungers`: **Inner-flange / nub-side down** (`Ø 9.0 × 0.8 mm` centered nub on the bed, `22 × 16.0 mm` flange `0.8 mm` above bed with tiny breakaway rim support, offset paddle & tactile ridge pointing straight up).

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
- [ ] **Dual Button red/blue cap height & click stroke (CRITICAL):** Caliper-measure unpressed cap height relative to the `12.0 mm` white shroud rim AND depressed click height (needed to guarantee the `Ø 9 mm` nub actuates cleanly with `≥ 0.5 mm` overtravel before the `22 × 16 mm` flange hits the shroud, without preloading the button).
- [ ] **Joystick HAT slide & click travel (CRITICAL):** Caliper-measure real max radial slide travel and inward center-click stroke (currently estimated at `±4.0 mm` / `0.8 mm`; `Y = -14.5` vs `-13.7` has zero margin if real click ≥ `0.8 mm` + latex, and shorter real slide travel lets us lower the cap to reduce rocking loads on the `3.0 mm` stub shaft).
- [ ] **Silicone USB-C cable jacket OD & plug boot dimensions:** Measure actual cable OD against the `5.5 mm` exit slot and confirm balloon-neck cinching/sealing.
- [ ] **PATIKIL 1.5" Toggle Latch (`J`, `K1/K2`, `L`):** Exact mounting hole diameter (`J`), hole-to-hole pitch on Toggle Body (`K1`) & Catch Plate (`K2`), and latched hole-to-hole span across `Y = 0` (`L`).
- [x] **CAD `v8`/`v9` build:** Implemented all 6 items in Section 4B ([12_v8_cradles_and_printability.py](steps/12_v8_cradles_and_printability.py) + `50°` `-X` hinge-opening relief bevel, and [13_v9_sliding_joystick_cap.py](steps/13_v9_sliding_joystick_cap.py) low-profile sliding `Joystick Cap`), verified `0` static overlaps, `0` unhealthy timeline items, and `0.0000 mm³` shell kinematic clearance (`0–90°` hinge, plunger press, assumed `±4.0 mm` slide + `+0.8 mm` click), inspected renders (`renders/v08_*.png`, `renders/v09_*.png`), saved `versions/case_v09_sliding_joy_cap.f3d`, and exported all 5 pre-oriented STLs to `stl/`.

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
