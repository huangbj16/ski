# Handoff: Ruggedized VibraForge Ski Cases

Subproject for the skier-worn VibraForge hardware (`huangbj16/VibraForge`), kept isolated from the guide's M5StickS3 controller case (`v12` in repo root) and `fingercot-versions/`.

## Where things stand

- Fusion document tag: `vibraforge_v3` (active tab holds `v4`; run steps with `--project vibraforge-cases --doc none` when multiple version tabs are open)
- Latest version: **`v4`** (`versions/vibraforge_v04_shirt_clip.f3d`, **100% zero-screw Slide-On Flush PETG C-Clips + Dual-Mode Inside-Shirt Mounting (`Pod Shirt Ring` & `4×` stainless safety-pin/sew eyes)**, 15 bodies, 0 overlaps, 0 unhealthy timeline items, **11** pre-oriented zero-support STLs in `stl/`)
- Prior archives: `v3` (`versions/vibraforge_v03_clips.f3d`, clips without shirt-ring lugs), `v2` (`versions/vibraforge_v02_usbc_and_end_pod.f3d`, screw version)
- Target deadline: **2026-12-21** (ski-ready alongside the M5StickS3 `v13` controller)

## Goal & Who Uses It

Protect the skier-worn VibraForge haptic array during downhill skiing and falls while preserving crisp 170 Hz tactile cues:
1. **Control Unit Case (×1):** Fully enclosed, pebble-rounded **PETG** clamshell for the **Small Control Unit PCB v2.0** (fitted with either the current **Adafruit QT Py ESP32-S3** or incoming **Seeed XIAO ESP32-S3 + clip-on u.FL external 2.4 GHz antenna**), powered by an **external USB-C power bank** (no internal LiPos). Carried inside the **shirt pocket of the skier's thin base-layer shirt** (cloth barrier).
2. **Motor Armor Pods (×5):** Compact, drop-in **100% PETG** armor shells (no TPU/elastomers) housing the existing assembled round VibraForge LRA pucks (`Ø 20.5 × 12.5 mm`) with zero disassembly of the fragile pogo-pin stack. Worn **outside the thin base-layer shirt** (chest ×3, arms ×2) via molded `20 mm` Velcro strap slots, and smooth/compact enough to slip inside a thin cloth barrier pocket/sleeve if desired.

## Hard Rules

- **Allergy / skin barrier (CRITICAL):** **Cloth and metal (304 stainless steel) are OK; treat ALL plastics/polymers/elastomers (PLA, PETG, TPU, latex, silicone, adhesives) as likely allergens:**
  - **Zero TPU / rubber / silicone / latex parts** on the skier-worn enclosures.
  - System is worn **outside a thin base-layer shirt** (Control Unit inside the shirt pocket; Motor Pods strapped outside the shirt with plain woven cloth/nylon Velcro straps — no silicone-grip strips — and/or tucked inside thin cloth barrier pockets/sleeves).
  - Every exterior face — especially every skier-facing floor — must be **100% closed, smooth, rounded, and snag-free** so it never chafes through a thin cloth layer.
- **Tactile direction indicators (CRITICAL — prevents shorting boards):**
  - Every **Motor Pod** carries a bold, unmistakably feelable **tactile arrow (`→`, `1.0 mm` proud)** pointing from **Input (`-X`) → Output (`+X`)** on the outer `Pod Lid` (and a matching interior alignment cue on `Pod Base` so the puck can't be dropped in backwards), plus a raised tactile ridge on the `-X` Input ear.
  - `CU Top Lid` carries raised tactile dot markers (`•`, `••`, `•••`, `••••`) beside `CN1–CN4` so chains `0–3` are identifiable by touch.
- **Fall & cold durability:**
  - Print all structural shells and port plugs in **PETG** (no PLA, no TPU).
  - Minimum structural wall thickness `≥ 2.0–2.4 mm` on Control Unit (`≥ 1.8–2.0 mm` side walls on Motor Pods), **zero open top windows or ventilation cutouts** (only the skier's `BOOT` button actuator on `CU Top Lid` — guarded/captive so snow, pocket lint, and accidental chest pressure can't trigger it).
  - **Mandatory cable strain relief:** Clamped exit channels grip every USB-C cord and 1.0 mm-pitch JST-SH cable right outside the plug so tugs or falls cannot unplug connectors or shear SMD pads off the PCBs.
  - **No internal LiPos** in the Control Unit (external USB-C power bank only).
- **Skier `BOOT` button (`GPIO 0`) access (REQUIRED — blind-findable, Seeed XIAO ESP32-S3):**
  - Target MCU: **Seeed XIAO ESP32-S3** (external u.FL antenna).
  - Expose the XIAO's onboard **`BOOT` (`GPIO 0`)** button (short press = 5-motor + link self-check sweep; `1.5 s` hold = toggle Sleep/Wake) on `CU Top Lid` using a **bold raised circular guard ring (`Ø 14 mm` OD, `2.0 mm` proud)** surrounding a **captive slightly-recessed PETG plunger (`CU Boot Plunger`, `Ø 9.0 mm`, `~0.4 mm` below the guard rim with a tactile center dot)**. Unmistakable to find by touch without looking (even through a shirt pocket), while flat jacket/fall pressure hits the rigid guard ring instead of accidentally holding `BOOT` for `1.5 s`.
- **Tactile sensitivity preservation (Motor Pods):**
  - Solid, tightly preloaded **`0.8 mm` rigid PETG** skier-facing floor with **zero air gap** under the puck (lid compresses the stock puck flat against the floor); Velcro strap passes across the **back** (away from skin) so fuzzy fabric never sits between the LRA and the base layer.
- **Parameterized dimensions:** All unmeasured/estimated clearances, cable diameters, and screw/washer counterbores must be named Fusion user parameters.

## Real / Bought Parts

| Part | Source / CAD Reference | Dimensions & Notes (Measured vs. Datasheet vs. Estimate) |
|---|---|---|
| VibraForge Small Control Unit PCB v2.0 | Cloned `VibraForge/Electrical_Design/Control_Unit/Small_Unit/Board_Small_Unit_EasyEDA.json` & `Enclosure_Battery_Free.step` | **MEASURED (EasyEDA JSON):** PCB outline `36.05 × 32.86 mm` (`~1.6 mm` thick). `USB1` (USB-C power, top edge) at `X = 30.86 mm` from left, `Y = 4.83 mm` from top. `CN1/CN2` (left edge) at `Y = 19.30 / 27.94 mm`; `CN4/CN3` (right edge) at `Y = 19.30 / 27.94 mm` (`8.64 mm` pitch). `H1/H2` MCU headers centered at `X = 19.05 mm`, `Y = 15.49 / 30.86 mm`. Bottom-side tall parts (`C3/C9` `10SVPC120MV` `Ø 6.3 × 5.9 mm`, `L1/L2` `6.0 × 6.0 × 4.5 mm`) need `~6.5 mm` clearance beneath PCB. |
| Adafruit QT Py ESP32-S3 (current) / Seeed XIAO ESP32-S3 (incoming) | Datasheet (pin-compatible `0.6"` header footprint) | **DATASHEET:** `21.0 × 17.5 mm` (`~4.5 mm` tall above headers, USB-C faces `-X` left). **XIAO external antenna:** u.FL/IPEX connector at `+X` edge + included adhesive 2.4 GHz FPC/bar antenna (`~38 × 7 × 1 mm` on thin coax, **ESTIMATE** to confirm on arrival) — routed flat inside the PETG lid cavity. |
| VibraForge Round Vibration Units (×5, assembled LRA-X or LRA-Z) | Cloned `VibraForge/Mechanical_Design/Vibration_Unit_LRAX/*.stl` & `LRAZ/*.stl` | **MEASURED (STL):** Outer puck `Ø 20.50 mm × 12.50 mm` tall (identical outer envelope for LRA-X & LRA-Z; stock cap adds `~1.0–1.5 mm` lip). Two opposing horizontal JST-SH 4-pin ports centered near mid-upper wall (`~5.5 mm` below top rim). |
| STEMMA QT / Qwiic JST-SH 4-pin cables (100 mm+) | Adafruit `#4210` / DigiKey | **DATASHEET / ESTIMATE:** Plug housing `~6.0 × 4.3 × 3.0 mm` (protrudes `~4–5 mm` past PCB edge); 4-wire ribbon/bundle `~3.2 × 1.2 mm` (or `Ø 2.5–3.0 mm` bunched). Clamping channel sized parametrically (`~3.4 × 1.6 mm` flat / `Ø 3.0 mm` cord, confirm with caliper). |
| USB-C power cable (power bank → Control Unit) | User's cable (caliper-measured `U1–U6`) | **MEASURED:** Rigid housing `11.90 × 6.35 × 18.40 mm` (`U1 × U2 × U3`), narrowing strain-relief `Ø 5.60 mm` (`U5`) to `30.95 mm` total (`U4`), flexible cord `Ø 3.25 mm` (`U6`). Integrated pull-out-proof `+Y` clamping collar in `v2` locking behind the `18.4 mm` rigid shoulder. |
| Fasteners (v3: **ZERO SCREWS!**) | Printed **100% PETG Slide-On Flush C-Clips** (replaces all M3/M2.5 screws & nuts) | **DESIGN:** **Control Unit:** `4×` identical `CU C-Clip` (`9.5 × 22.6 × 5.8 mm`, `0.55 mm` snap detent). **Motor Pods (Mid & End):** `2×` identical `Pod C-Clip` per pod (`7.5 × 14.5 × 5.3 mm`, `10×` total for 5 pods + spares). Both clips are pre-oriented **flat on their side** (`Z = 0`) so continuous XY filament loops wrap around every C-hook for cold-weather toughness! *(Legacy `v2` screw version using HanTof M3×12 / M2.5×12 SEMS screws remains archived in `versions/vibraforge_v02_usbc_and_end_pod.f3d`.)* |
| Elastic Velcro straps (`20 mm` wide) | To purchase (e.g. Velcro ONE-WRAP / elastic cinch) | **DATASHEET:** `20 mm` wide × `~1.5–2.0 mm` thick → molded strap slots `21.5 × 2.8 mm` on back of each motor pod. |

## How It Will Be Made

- **Printers:** Bambu / Prusa FDM (`0.4 mm` nozzle, `0.20 mm` layers for Control Unit, `0.16–0.20 mm` layers for Motor Pods, zero supports).
- **Materials:** **100% PETG** (zero TPU/elastomers — all printed parts live behind the skier's cloth base layer / cloth pockets).
- **Parts to design & export (11 zero-support PETG STLs in `stl/`, all grounded `min_z = 0`, ZERO screws/nuts!):**
  1. `CU Bottom Shell` (`cu_bottom_shell.stl`, `×1`) — PCB cradle, under-PCB pocket, `2×` molded alignment pins, `4×` flush C-clip underside jaw channels, lower JST-SH channels, and lower half of the pull-out-proof `+Y` USB-C clamping collar (`12.4 × 6.8 mm` housing pocket → `5.75 × 5.4 mm` strain-relief lock).
  2. `CU Top Lid` (`cu_top_lid.stl`, `×1`) — pebble dome, `2×` alignment sockets, `4×` flush C-clip top jaw bays + snap-detent notches, upper USB-C collar & JST-SH tongues, `42 × 10 mm` internal XIAO antenna pocket, `0.6 mm` closed LED dimple, `1/2/3/4` tactile dot clusters, and blind-findable `Ø 14.4 × 2.0 mm` circular guard ring over XIAO `BOOT` (`GPIO 0`).
  3. `CU Boot Plunger` (`cu_boot_plunger.stl`, `×1`) — captive zero-support plunger (`Ø 9.0 mm`, `0.4 mm` recessed inside guard ring).
  4. `CU Port Plug` (`cu_port_plug.stl`, `×1`) — clamped blind plug for unused `CN4`.
  5. `CU C-Clip` (`cu_c_clip.stl`, print **`×4` + 2 spares**) — slide-on flush PETG C-clip (`22.6 × 5.8 × 9.5 mm`), pre-oriented **flat on its side** for continuous XY filament loops around the C-hook (`4` perimeters / `100%` infill recommended!).
  6. `Pod Mid Base` & `Pod Mid Lid` (`pod_mid_base.stl`, `pod_mid_lid.stl`, print **`×2`** for `chest_left` & `left_arm` elbow) — `0.8 mm` rigid floor, opposing `-X/+X` JST-SH ears, `2×` prong-free diagonal C-clip clamping tabs, `+Y/-Y` inside-shirt snap lugs + `4×` flush stainless safety-pin/sew eyes, `20 mm` Velcro slots, `1.0 mm` raised `→` arrow + `-X` input ridge.
  7. `Pod End Base` & `Pod End Lid` (`pod_end_base.stl`, `pod_end_lid.stl`, print **`×3`** for `chest_right`, `left_arm_2` wrist, `right_arm`) — compact `38.0 mm` length, `-X` input ear only, 100% solid sealed `+X` wall with centered C-clip tab, `+Y/-Y` inside-shirt snap lugs + `4×` flush stainless safety-pin/sew eyes, `20 mm` Velcro slots, `1.0 mm` raised `→` arrow + `-X` input ridge.
  8. `Pod C-Clip` (`pod_c_clip.stl`, print **`×10` + 4 spares**) — compact slide-on flush PETG C-clip (`14.5 × 5.3 × 7.5 mm`, identical for BOTH `Pod Mid` and `Pod End`!), pre-oriented **flat on its side** (`4` perimeters / `100%` infill recommended!).
  9. `Pod Shirt Ring` (`pod_shirt_ring.stl`, print **`×5` + 2 spares**) — thin (`1.4 mm`), pebble-filleted, open-center (`Ø 21.0 mm`) split PETG ring (`28.2 × 35.4 × 6.55 mm`) that flexes in XY and snaps from inside the base-layer shirt onto `Pod Mid Base` or `Pod End Base` (zero holes in shirt; wrap ring in thin cotton/jersey cloth rather than plastic wrap for allergy safety!).

## Orientation & Units

- Units: `mm`.
- `+Z` is **away from the skier's body** (lid/outer impact side up; smooth skier-facing floor on `Z = 0` build plate).
- For the Control Unit: `+Y` is top edge (`USB-C` power exit), `-X` is left (`CN1/CN2`), `+X` is right (`CN4/CN3`).
- For the Motor Pod: `-X` is JST-SH input, `+X` is JST-SH output; Velcro strap passes along `±Y` (perpendicular to the cable axis so the strap doesn't pinch the cables!).

## Still Unknown / To Verify Before Final Print

1. **Exact physical height** of your assembled round VibraForge puck (measured `12.50 mm` from `Enclosure.stl` + cap overhang — verify with calipers if handy, otherwise parameterized as `puck_h = 13.0 mm`).
2. ~~**Exact USB-C power cable boot width/diameter**~~ — **MEASURED & integrated in `v2`** (`U1=11.90`, `U2=6.35`, `U3=18.40`, `U4=30.95`, `U5=5.60`, `U6=3.25 mm`).
3. **Exact Seeed XIAO ESP32-S3 antenna size** once it arrives (we'll size the internal lid recess generously at `42 × 10 × 2.0 mm` so the stock adhesive FPC antenna fits with room to spare).
4. **Whether your 5 motors are wired across 3 chains** (recommended: chest = Chain 0, left arm = Chain 1, right arm = Chain 2) — our Control Unit case supports all 4 chain ports with snap-in blind plugs for any unused ports.
5. **Exact Seeed XIAO ESP32-S3 `BOOT` (`B`) switch `(X, Y, Z)` coordinates:** Pull from official Seeed XIAO ESP32-S3 STEP/drawing (or verify with calipers once XIAO arrives) and parameterize `xiao_boot_x`, `xiao_boot_y`, `xiao_boot_z` so `CU Top Lid` + `CU Boot Plunger` align cleanly.
