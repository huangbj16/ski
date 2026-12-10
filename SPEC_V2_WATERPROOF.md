# Design Specification: v2 Balloon-Free Waterproof Ski Controller Case

**Status:** Draft v2.1 Spec (100% PETG + Buna-N O-Ring + Finger-Cot baseline; CAD not started)  
**Relationship to Active v1 (`v9`):** Standalone v2 waterproof specification; active `v9` ski baseline remains untouched in `SPEC.md` and `versions/case_v09_sliding_joy_cap.f3d`. Build v2 if `v9` validates cleanly before 2026-12-21, or as the post-v1 upgrade.  
**Target Waterproofing:** **Dropped-in-slush / wet-snow / rain / soaked-glove proof (IP65/IP66 equivalent) with ZERO balloon around the electronics — and ZERO TPU printing required.** *(Full pressurized underwater submersion / IP67–IP68 is NOT required.)*

---

## 1. Core Architectural Decisions

| Area | v2 Waterproof Choice | Rationale |
|---|---|---|
| **Main Perimeter Seal (`Y = 0`)** | **2.0 mm Buna-N 70A O-ring cord** (already owned, `-30°F` to `250°F`), CA-glued `45°` scarf splice into a continuous unbroken loop | Smooth non-porous elastomer seals reliably at low clamp force in freezing cold. Keeping the loop **100% uninterrupted** (no cable or screw crossing `Y = 0`) eliminates seam/corner leaks. |
| **Clamshell Clamping** | **2× PATIKIL 1.5" stainless spring-loaded toggle latches** on `+X` (upper & lower quarters) + flush `-X` spine hinge + optional **HobbyPark `20 × 300 mm` RC Velcro strap** around waist | Two spaced latches compress the ~300 mm 70A O-ring perimeter uniformly without bowing PETG; optional non-slip RC battery strap adds crash security. |
| **Fastener Isolation** | **Zero cavity penetrations** — all 8 latch screws, hinge pin, back-bezel bolts, and bottom USB-C clamp bolts sit outside the waterproof seal (captive stainless locknuts/hex nuts only; no heat-set inserts) | Uses only stainless hardware already on hand and eliminates screw-hole leak paths. |
| **Dynamic Seals (All 3 Penetrations)** | **User-owned latex/nitrile finger cots** clamped by rigid PETG bezels using smooth rounded **bead-in-groove** pinch geometry *(zero NinjaFlex/TPU required)* | Factory-molded, zero-porosity, ultra-thin (`~0.10–0.15 mm`), stays supple at `-20°C` with near-zero drag on the Joystick HAT and Dual Button Unit, already owned, and fast to swap if worn. |
| **Joystick Seal** | **Intact closed finger cot** over smooth-filleted `v9` `Joystick Cap`, clamped 360° by a **keyed anti-twist PETG bead washer + 3D-printed threaded PETG bezel nut** | Zero shaft hole, 360° uniform pinch with zero twist on the latex, 30-second tool-free field replacement. |
| **Back Button Seal** | **1 slit-open finger cot (flat seamless sheet)** spanning both offset button slots over dry internal rigid PETG paddles, clamped by a **6-bolt PETG bead-in-groove bezel** | Preserves `v9`'s crisp tactile feel, `±3.5 mm` Z-offset cranking, and upper tactile ridge with zero resistance even in freezing temps; raised PETG bezel lip guards clamped edge from snags. |
| **USB-C Cable Exit** | **Finger-cot "turtleneck" gaiter** (tiny `2–3 mm` tip pinhole stretched onto cable jacket + tiny zip-tie) clamped over a section-verified **`13.0 × 8.0 mm` wide-along-X stadium bore** at `(X = 0, Y = -9.9 mm)` inside an `8.0 mm` flat bottom wall (`Z = -30.0..-22.0 mm`) + **rigid PETG zip-tie strain-relief cleat** | Keeps `4.18 mm` horizontally (`3.01 mm` diagonally) of solid PETG to the unbroken `Y = 0` O-ring groove, fits any `3–6 mm` USB-C cable diameter with no split seam, keeps shells + strap lug flat on `Z = -30.0 mm`, and catches all cable pull loads in solid PETG. |
| **Optional Future Abrasion Upgrade** | *(Not part of baseline)* Printed NinjaFlex 85A boots/bung on Prusa MK4 (`0.45 mm` line-width multiples, `≤ 45°` support-free walls) | Same bolted/threaded bezel footprints can accept thicker TPU parts later *only* if slope testing shows finger cots abrade too quickly. |

---

## 2. Inherited Baseline from `v9`

Unless explicitly modified below for waterproofing, v2 inherits all verified internal hardware geometry and ergonomics from `v9` ([SPEC.md](SPEC.md)):
- **Coordinate System & Units:** `mm`; `+Z` up (Joystick HAT), `-Y` front (thumb), `+Y` back (index/middle fingers), `-X` hinge, `+X` latches, `Y = 0` dead-flat split plane, `Z = 0` M5StickS3 bottom face.
- **Verified Electronics Stack (`STL-VERIFIED` / `DRAWING-VERIFIED`):**
  - `M5StickS3`: `24.0 × 48.0 × 15.0 mm` (USB-C at `X = 0, Y = -9.9 mm`; Grove at `X = 0, Y = -4.6 mm`).
  - `Joystick HAT`: `24.0 × 28.63 × 13.7 mm` body (`76.63 mm` combined stack height; bare `Ø 4.0 × 3.0 mm` D-flat shaft at `Z = 64.0 mm`, `Y = -13.7..-16.7 mm`; `±4.0 mm` radial slide + `0.8 mm` center-click).
  - `Mini Dual Button Unit`: `24.0 × 48.0 × 8.0 mm` body + `4.0 mm` shrouds (`12.0 mm` total depth; native buttons `14.0 mm` pitch at `Z = 29.0 & 43.0 mm`).
  - `Grove HY2.0-4P` cable + bottom pocket (`≥ 22.0 mm` internal height).
- **Internal 3D Cradles:** Snug X-rails, top/bottom Z-stops, and front Y-datum ribs; with no internal balloon wrapping the electronics, `cradle_clr` and `stack_gap` can tighten slightly (`0.5 → 0.35 mm` and `0.6 → 0.4 mm`, parameterized) for zero internal rattle.
- **Glove Ergonomics:** Contoured palm grip, `Ø 24 mm` concave thumbstick puck (with generously rounded `R ≥ 2.0 mm` outer rim so nothing chafes the finger cot), offset `18 × 9 mm` back trigger paddles spread to `21.0 mm` pitch (`12.0 mm` gap, smooth `R = 3.0 mm` outer corners + rounded tactile ridge on Upper paddle), and flush lower-back wrist-strap lug.

---

## 3. Detailed Waterproofing Subsystems

### 3.1 Clamshell Perimeter O-Ring Seal (`Y = 0`)
- **O-Ring Material:** `2.0 mm` (`0.079"`) Buna-N 70A cord stock (already owned, `-30°F` to `250°F`).
  - **Splicing:** Make a clean `45°` diagonal scarf cut with a fresh razor blade, wipe ends with rubbing alcohol, bond with a tiny dot of **thin liquid CA super glue** (e.g. Loctite 401/406 or fresh liquid super glue — not thick gel), and seat the spliced joint along a **straight vertical side** of the groove (never on a corner).
- **Groove Design (cut into `Front Shell` `Y = 0` face; mating land on `Back Shell` is flat):**
  - **Target squeeze:** **`12–15%`** (`0.24–0.30 mm` compression — optimized for slush/splash IP65/IP66 with two toggle latches without bowing PETG).
  - **Groove depth (`oring_groove_depth`):** **`1.72 mm`** *(DESIGN, parameterized; validate `1.65 / 1.72 / 1.78 mm` on Coupon 3)*.
  - **Groove width (`oring_groove_w`):** **`2.65 mm`** *(DESIGN; ~25% lateral expansion room + tiny `0.15 mm` retaining pinch nibs every `~35 mm` along the outer groove wall so the O-ring stays seated when opening the case in gloves)*.
  - **Minimum corner centerline radius:** **`≥ 6.0 mm`** around top/bottom/waist transitions so the 2.0 mm cord never kinks.
  - **Minimum rim land width:** **`≥ 6.5 mm`** (`≥ 1.9 mm` inner PETG wall + `2.65 mm` groove + `≥ 1.9 mm` outer PETG wall). Outer palm contour widens smoothly by `~3–4 mm` per side where `v9` walls were `3.0 mm` thick.
  - **Mating face prep:** Lightly lap `Back Shell`'s flat `Y = 0` mating face on `320-grit` sandpaper on a flat table for ~15 seconds to remove upright-print vertical micro-grooves across the O-ring line.

### 3.2 Dual Toggle Latches, Hinge & External Fastener Bosses
- **2× PATIKIL 1.5" Toggle Latches (`+X` side):**
  - Positioned in the **upper quarter (`Z ≈ +52 mm`)** and **lower quarter (`Z ≈ +4 mm`)** on flat `+X` landing pads with `45°` self-supporting `-Z` undersides.
  - Leaves an unobstructed **`~30 mm` center waist (`Z ≈ +20..+36 mm`)** for grip and optional wrapping of a **HobbyPark `20 × 300 mm` RC Velcro battery strap**.
  - **Isolated mounting ears:** All 8 latch screw holes (M2.5/M3 stainless pan-head screws + captive nylon locknuts) sit on thickened external ears **completely outside** the `Y = 0` O-ring loop — zero holes pierce the electronics cavity.
- **Flush-Recessed `-X` Spine Hinge:**
  - Same `M3 × 55 mm` stainless socket-head screw + recessed M3 nylon locknut architecture as `v9`, shifted outward in `-X` as needed to remain **100% outside** the `6.5 mm` O-ring rim land, retaining `50°` opening relief bevels (`0–90°` zero-collision swing).

### 3.3 Smooth Bead-in-Groove Pinch Principle (Used on All 3 Finger-Cot Seals)
Thin `~0.10–0.15 mm` latex/nitrile membranes should **not** be clamped between bare flat faces with sharp `90°` edges (small print tolerances either leave gaps or slice the latex). All three finger-cot seals therefore use the same **rounded bead-in-groove ("embroidery-hoop") clamp**:
- **Shell recess:** Continuous smooth U-groove (`2.0 mm` wide × `0.80 mm` deep, `R ≥ 0.5 mm` softened edge fillets so no sharp corner touches latex).
- **Clamping bezel / washer / plate:** Matching continuous rounded semi-cylindrical bead (`1.4 mm` wide × `0.70 mm` tall, leaving `~0.10 mm` pinch clearance to compress the `0.15 mm` latex snugly 360° without cutting).

### 3.4 Front Joystick Seal (Intact Finger Cot + Threaded PETG Bezel + Keyed Anti-Twist Washer)
- **Architecture:** Circular stepped counterbore (`Ø 26 mm`, `1.60 mm` deep, with continuous `2.0 × 0.80 mm` smooth clamping U-groove) centered on the joystick axis (`X = 0, Z = 64.0 mm`) on `Front Shell`'s `-Y` face, ringed by a **3D-printed coarse PETG thread (`M28 × 2.0` or `M30 × 2.0`, `0.25 mm` radial clearance)**.
- **Clamping stack:**
  1. Smooth-filleted (`R ≥ 2.0 mm`) `v9` rigid PETG `Joystick Cap` mounted on the bare Joystick HAT shaft (`±4.0 mm` radial slide + `+0.8 mm` center-click).
  2. **1 intact closed finger cot** stretched smoothly over `Joystick Cap` (zero hole at the shaft!), with its open skirt draped across the `Ø 26 mm` U-groove.
  3. **Keyed `1.50 mm` PETG anti-twist compression washer** carrying the matching rounded clamping bead (`1.4 × 0.70 mm`) and two tiny outer anti-rotation tabs riding in vertical slots in `Front Shell` — presses straight down axially so tightening the nut never twists or tears the latex.
  4. **Screw-on PETG bezel nut** (with gloved-hand grip ribs / coin notches and a slightly raised protective rim).
- **Field service:** Unscrew nut, swap finger cot, re-tighten — 30 seconds, zero tools.

### 3.5 Back Button Seal (Slit-Open Finger Cot Sheet + 6-Bolt PETG Bead-in-Groove Bezel)
- **Architecture:** Retain `v9`'s **rigid internal captive offset PETG paddles** (`Upper` at `Z = 46.5 mm`, `Lower` at `Z = 25.5 mm`, cranked inward to native buttons at `Z = 43.0 & 29.0 mm`) **completely dry inside `Back Shell`**, with generously rounded outer corners (`R = 3.0 mm` and smooth rounded tactile bar on Upper paddle) so nothing chafes the latex from underneath.
- **Membrane:** Slit **1 finger cot** lengthwise down one side so it opens flat into a seamless `~50 × 65 mm` latex/nitrile sheet spanning both `18 × 9 mm` paddle openings (`~35%` stretch over `6 mm` protrusion — trivial for `500%+` stretch latex).
- **Clamping bezel:** Rigid oval/rectangular PETG retainer bezel carrying the matching rounded `1.4 × 0.70 mm` clamping bead (mating into `Back Shell`'s `2.0 × 0.80 mm` perimeter U-groove) and a **`~2.0 mm` raised protective perimeter rim** guarding the clamped edge from glove/ski-strap snags.
- **Fasteners:** **6× M2.5 stainless pan-head screws** outside the clamping groove threading into **captive M2.5 stainless locknuts in isolated outer pockets** (zero cavity penetrations).

### 3.6 Bottom USB-C Exit (`Front Shell`, `X = 0, Y = -9.9 mm`) — Section-Verified Finger-Cot Turtleneck + Strain-Relief Cleat

Shift **both shells + the flush lower-back wrist-strap lug coplanar together** down `3.0 mm` (`Z = -27.0 → -30.0 mm`, giving an **`8.0 mm`** solid flat bottom wall — 100% dead-flat on the print bed, zero overhang):

```text
YZ SECTION AT X = 0 (Bottom Wall, Z = -22.0 .. -30.0 mm, scale approx)

             -Y (Front)                                        Y = 0 (Split)      +Y (Back)
   Y=-20.5      Y=-13.9       Y=-9.9       Y=-5.9  Y=-3.6 Y=-1.72 |                 Y=+20.0
     |             |            :            |       |      |     |                    |
Z=-22.0 ───────────┘  [Cavity]  :  [Cavity]  └───────┴──────┴─────┼── [Back Cavity] ───┤
     |   6.6 mm    |  USB-C     :  Stadium   |  4.18 mm     |2.2mm|                    |
     |  solid PETG | 13(X)×8(Y) :   Bore     | solid PETG   |─────|                    |
Z=-24.2            |  (clears   :  plug &    |              |O-rng|  Back Shell flat   |
     |             |   cord)    :            |   3.01 mm    |groov|  Y=0 mating land   |
Z=-26.85           |            :            |  diag. PETG  |─────|                    |
     |             |            :            |       |3.15mm|     |                    |
Z=-29.2            |            :            |  [U-groove]  |     |                    |
Z=-30.0 ───────────┴────────────:────────────┴───────┴──────┴─────┴──[Flat Bed & Lug]──┘
     └──────────[ 2.5 mm bolted PETG bead clamp plate (2× M2.5 @ X=±11.5) ]
                           |  ▲  |  ← Finger-cot "turtleneck" + tiny zip-tie on cord
                           |  │  |  ← Rigid PETG zip-tie strain-relief cleat below neck
```

- **Verified clearances (zero O-ring or cavity breach):**
  1. **Unbroken `Y = 0` O-ring land (`Z = -22.0 .. -30.0 mm`):** `2.2 mm` solid wall below cavity (`Z = -22.0..-24.2`) + `2.65 mm` O-ring groove (`Z = -24.2..-26.85`, `1.72 mm` deep into Front Shell: `Y = 0..-1.72`) + `3.15 mm` solid wall to bottom face (`Z = -26.85..-30.0`).
  2. **Stadium USB-C bore (`13.0 mm X × 8.0 mm Y`, centered at `X = 0, Y = -9.9 mm`):** Spans `X = -6.5..+6.5 mm`, `Y = -13.9..-5.9 mm` (clears standard `~11.5 × 6.5 mm` USB-C plug oriented wide-along-X). Leaves **`4.18 mm`** horizontal solid PETG to the `Y = 0` O-ring groove and **`~6.6 mm`** to the front outer wall.
  3. **Bottom bead-in-groove latex clamp:** `1.6 mm` wide × `0.80 mm` deep rounded U-groove on `Front Shell`'s `Z = -30.0 mm` bottom face, spaced `0.7 mm` outside the stadium bore (reaches `Y = -3.6 mm`, `Z = -29.2 mm` → **`3.01 mm` diagonal solid PETG** to the `Y = 0` O-ring groove at `Y = -1.72, Z = -26.85`!).
  4. **Blind front-entry M2.5 hex nuts (`X = ±11.5, Y = -9.9 mm`):** Two horizontal M2.5 hex-nut slots (`5.2 × 2.3 mm`) enter from the `-Y` front rim at `Z = -27.2..-24.9 mm`, stopping at `Y = -7.2 mm`:
     - **`2.9 mm` unbroken solid PETG ceiling** (`Z = -24.9..-22.0 mm`) below the cavity floor → **zero cavity penetration**.
     - **`2.8 mm` solid PETG bridge** below the nut slots (`Z = -30.0..-27.2 mm`).
     - **`2.4 mm` solid PETG web** to the USB-C bore (`X = ±6.5..±8.9`) and **`5.48 mm`** to the `Y = 0` O-ring groove.
  5. **Finger-cot "turtleneck" seal + rigid PETG strain-relief cleat:**
     - Snip a **`2–3 mm` pinhole** in the closed tip of 1 finger cot, stretch it over the USB-C plug down onto the cable jacket (`3–6 mm` OD — seals 360° with zero split seam), and cinch **1 tiny zip-tie** lightly around the latex neck on the cable.
     - Pass the USB-C plug into `Front Shell` and plug into M5StickS3; drape the finger cot's open rim across the bottom U-groove; bolt on the **`2.5 mm` C-slotted PETG clamp plate** (with matching rounded clamping bead and smooth `Ø 9–10 mm` exit hole) using 2× `M2.5 × 8 mm` stainless screws.
     - **Strain relief:** An integrated rigid PETG zip-tie cleat extending `~12 mm` below the clamp plate (clear of the wrist-strap lug) anchors the USB-C cord firmly to solid PETG **below** the latex turtleneck so cable tugs never pull the latex or stress the M5StickS3 USB-C port.

---

## 4. Bill of Materials & Printing (100% Single-Material PETG!)

### Printers & Process
- **All Printed Parts (PETG only — zero TPU required):**
  - `Front Shell`, `Back Shell`, `Joystick Cap`, `Upper/Lower Button Plungers`, `Joystick Threaded Bezel`, `Joystick Keyed Anti-Twist Washer`, `Back Button Clamping Bezel`, `USB-C Bottom Clamp & Strain-Relief Plate`.
  - Printer: **Bambu** or **Prusa MK4** (`0.4 mm` nozzle, dry Bambu/Prusament PETG).
  - Settings: `0.20 mm` layers (adaptive on palm contour), **5 perimeters**, `25%` gyroid infill, `102%` outer wall flow for slush-tight walls. Print threaded joystick bezel & keyed washer axis-vertical at `0.12–0.16 mm` layers for crisp threads and smooth clamping beads.
  - Orientation: Both shells print **upright bottom-up on `Z = -30.0 mm`** (coplanar with flush wrist-strap lug; zero supports except build-plate-only under overhanging hinge knuckle ends).

### Hardware Inventory
- **Already owned (everything major is already on hand!):**
  - `M5StickS3` (×2), `M5StickC Joystick HAT`, `Mini Dual Button Unit`, `Grove HY2.0-4P` cable
  - **2.0 mm Buna-N 70A O-ring cord** (10 ft, `-30°F` to `250°F`)
  - **Finger cots** (uses **3×** per full assembly: 1 joystick, 1 slit-open back buttons, 1 USB-C turtleneck — carry ~5 spares in ski jacket)
  - **PATIKIL 1.5" stainless spring-loaded toggle latches** (uses **2×**)
  - **304 stainless M3 × 55 mm socket-head cap screws** (hinge pin, 1×)
  - **304 stainless M2–M5 pan-head screws w/ captive washers & hex nuts** (8× latches, 6× M2.5 back-button bezel, 2× `M2.5 × 8 mm` + 2× standard M2.5 hex nuts for USB-C clamp plate)
  - **304 stainless M2–M8 nylon-insert locknuts** (matching latches, back-button bezel & hinge)
  - **Adjustable camera/GoPro wrist strap**
  - **Bambu PETG filament**
- **Tiny consumables / optional items to confirm:**
  - **Thin liquid CA super glue** (e.g. Loctite 401/406 or fresh liquid super glue — for `45°` O-ring scarf splice)
  - **2× tiny nylon zip-ties** (1 for USB-C turtleneck neck, 1 for PETG strain-relief cleat)
  - **Dedicated flexible cold-weather USB-C cable** (silicone-jacketed recommended so it stays flexible at `-15°C`)
  - **HobbyPark `20 × 300 mm` RC Battery Straps** *(optional external crash-security Velcro strap)*

---

## 5. Parameterized v2 Dimensions (New / Updated vs. `v9`)

**Source Legend:** `MEASURED` = caliper-verified · `DATASHEET` = product spec · `DESIGN` = CAD parameter · `TBD` = must measure before v2 CAD.

| Parameter | Target / Value | Source | Notes |
|---|---:|---|---|
| `oring_d` | **`2.0 mm`** | **DATASHEET** | Buna-N 70A O-ring cord (`0.079"`, `-30°F` to `250°F`) |
| `oring_groove_depth` / `w` | `1.72 / 2.65 mm` | DESIGN | `~14%` squeeze (`0.28 mm`), ~25% lateral room + tiny retention nibs |
| `oring_min_r` / `rim_land_w` | `6.0 / 6.5 mm` | DESIGN | Minimum corner bend radius & flat `Y = 0` sealing flange width |
| `latch_z_upper` / `latch_z_lower` | `52.0 / 4.0 mm` | DESIGN | 2× PATIKIL 1.5" latches along `+X`, leaving `~30 mm` waist for `20 mm` RC strap |
| `latch_hole_d` (J), `K1/K2`, `L` | **TBD** | **TBD** | Caliper-measure physical PATIKIL 1.5" latch before v2 CAD |
| `cot_groove_w` / `d` | `2.0 / 0.80 mm` | DESIGN | Smooth rounded U-groove (`R ≥ 0.5 mm` edge fillets) on all 3 finger-cot clamps |
| `cot_bead_w` / `h` | `1.4 / 0.70 mm` | DESIGN | Matching rounded clamping bead (`~0.10 mm` pinch gap for `~0.15 mm` latex) |
| `joy_bezel_thread` / `washer_t` | `M28–M30 × 2.0` / `1.50 mm` | DESIGN | Coarse 3D-printed thread (`0.25 mm` clearance) + keyed anti-twist bead washer |
| `z_bot_dome` / bottom wall | **`-30.0 / 8.0 mm`** | DESIGN | Both shells + flush wrist-strap lug shift coplanar `-3.0 mm` vs. `v9` (`-27.0 mm`) |
| `usb_bore_x` / `usb_bore_y` | **`13.0 / 8.0 mm`** | DESIGN | Wide-along-X stadium bore at `(X = 0, Y = -9.9 mm)` (`4.18 mm` clear of O-ring groove, `3.01 mm` diag. to clamping groove) |
| `usb_clamp_screw_x` | **`±11.5 mm`** | DESIGN | 2× `M2.5 × 8 mm` screws into blind front-entry hex-nut slots (`Z = -27.2..-24.9`, `2.9 mm` solid roof under cavity) |
| `usb_plug_w` / `usb_plug_t` / `usb_plug_len` | **TBD** | **TBD** | Caliper-measure dedicated ski USB-C plug & boot to verify `13.0 × 8.0 mm` bore & `22.0 mm` pocket |

---

## 6. Verification & Parallel Coupon-First Test Plan

All four Stage 1 coupons are small (~30–35 min, PETG-only) and completely independent of the active `v9` Fusion document, so they can be printed on your second printer in parallel with `v9` iterations.

### Stage 1 — Parallel PETG Bench & Freezer Coupons

| Coupon | Est. Print | Prerequisites | Test Geometry | Pass / Fail Criteria |
|---|---:|---|---|---|
| **Coupon 1 — Joystick Finger Cot & Threaded Bezel** | ~35 min | **Ready now** (uses `v9` `Joystick Cap` + Joystick HAT + finger cot) | `38 × 38 × 10 mm` PETG block (`Ø 18 mm` bore, `Ø 26 mm` counterbore, `2.0 × 0.80 mm` rounded U-groove, `M30 × 2.0` thread w/ `0.25 mm` clearance, 2 anti-rotation slots) + keyed `1.50 mm` PETG bead washer + threaded bezel nut | 1) Bezel nut spins smoothly by hand off the bed.<br>2) Finger cot clamps 360° with **zero twisting or tearing**.<br>3) Holds pooled water/slush dry underneath for 15 min.<br>4) After **2 h at `-15°C`**, real Joystick HAT achieves full `±4.0 mm` slide, `+0.8 mm` center-click, and **clean automatic recentering** in ski gloves. |
| **Coupon 2 — Back Buttons Slit Finger Cot & Bead Bezel** | ~30 min | **Ready now** (uses `v9` paddles + 6× M2.5 screws/locknuts + finger cot) | Flat `42 × 60 × 6 mm` PETG test plate with both `18 × 9 mm` slots (`21 mm` pitch) + perimeter `2.0 × 0.80 mm` rounded U-groove + 6-bolt PETG bead bezel (`1.4 × 0.70 mm` bead, `2.0 mm` raised snag-guard rim) | 1) Confirm **1 slit-open finger cot** spans full clamping perimeter with `≥ 5 mm` margin.<br>2) Zero membrane slip or tear across **50 presses** at room temp + **2 h at `-15°C`** over Dual Button Unit.<br>3) Crisp click/release; holds pooled water/slush dry underneath for 15 min. |
| **Coupon 3 — Buna-N `2.0 mm` O-Ring Groove & Splice** | ~35 min | **Ready now** (`2.0 mm` Buna-N cord + thin liquid CA super glue; optional PATIKIL latch dims) | Small `45 × 45 mm` 2-piece upright-printed PETG block testing **3 groove depths (`1.65 / 1.72 / 1.78 mm`, `2.65 mm` wide, `R = 6 mm` corners)** with a `~110 mm` `45°` CA-spliced Buna-N loop; mating face flat-lapped 15 s on `320-grit` sandpaper | 1) `45°` CA scarf splice survives firm hand stretch without cracking.<br>2) Identify groove depth that gives comfortable gloved clamping force with **zero seepage** under 15-min slush/water immersion (internal dry tissue check). |
| **Coupon 4 — Bottom USB-C Bore, Blind Nuts, Turtleneck & Strain Relief** | ~30 min | Measure dedicated ski **USB-C plug width/thickness** (`usb_plug_w`, `usb_plug_t`) | Bottom `36 × 24 × 8.0 mm` slice of `Front Shell` printed upright on `Z = -30 mm` (`13.0 × 8.0 mm` stadium bore, bottom `1.6 × 0.80 mm` U-groove, 2× blind front-entry M2.5 hex-nut slots w/ `2.9 mm` solid ceiling) + `2.5 mm` C-slotted bead clamp plate w/ integrated PETG zip-tie strain-relief cleat | 1) USB-C plug passes cleanly through stadium bore.<br>2) Blind M2.5 hex nuts tighten firmly without stripping or bulging the `2.9 mm` ceiling.<br>3) Finger-cot turtleneck (`2–3 mm` pinhole + tiny zip-tie) stays **bone-dry** under 15-min slush/water test.<br>4) Firm cable tug loads PETG strain-relief cleat only (zero pull on latex or plug). |

### Stage 2 — Full v2 CAD & Kinematic Checks
- Zero static overlaps (`check_overlaps.py`), `0.0000 mm³` kinematic sweep (`0–90°` hinge, button presses, `±4.0 mm` slide + click), unbroken `Y = 0` O-ring continuity, and zero cavity fastener penetrations.

### Stage 3 — Full Case Freezer + Slush Immersion Test
- Seal a **dry paper towel** (plus routed USB-C cable) inside the assembled PETG + Buna-N + 3× finger-cot case (no internal balloon).
- Freeze for **2 hours**, cycle joystick, both back triggers, and both latches 20 times in ski gloves, then **bury in wet melting slush / heavy water spray for 15 minutes** while flexing controls.
- Open and verify **zero moisture** on the paper towel and clean membrane condition.

---

## 7. Open Unknowns to Resolve Before Starting v2 CAD

- [ ] **`v9` print & ski-glove fit feedback:** Confirm `btn_offset_z = 6.0 mm`, palm grip comfort (and tolerance for `~6–8 mm` extra overall width for the `6.5 mm` O-ring rim), and `Joystick Cap` ergonomics.
- [ ] **PATIKIL 1.5" toggle latch measurements (`J`, `K1/K2`, `L`):** Caliper-measure screw hole diameter, pitch on body & catch, and latched hole-to-hole span across `Y = 0`.
- [ ] **Dedicated ski USB-C plug & cable measurements:** Caliper-measure `usb_plug_w`, `usb_plug_t`, `usb_plug_len` (plus cable jacket OD for sizing the PETG strain-relief cleat).
- [ ] **Finger-cot brand/thickness check:** Confirm actual flat width/length of your owned finger cots (ensure a single slit-open cot spans the `~28 × 46 mm` back-button clamping perimeter with `≥ 5 mm` grab margin; if narrower, we can use 2 overlapping/trimmed cots or widen the grip tab).
- [ ] **Field abrasion monitoring (post-build):** Track how many ski days the exposed latex finger cots last; only pursue printed NinjaFlex 85A replacement boots (Prusa MK4, `0.45 mm` line-width multiples, `≤ 45°` support-free walls) inside the same bezels if cots tear too frequently.
