# Handoff: Waterproof Test Coupons (v2 Finger-Cot & O-Ring Subproject)

Subproject of [SPEC_V2_WATERPROOF.md](../SPEC_V2_WATERPROOF.md). Keeps all Stage 1 bench/freezer waterproof coupons completely isolated from the active `v9` ski case document (`case_v08_cradles_printability`).

## Where things stand

- Fusion document tag: `fingercot_coupons` (isolated from `v9`; run steps with `--project fingercot-versions --doc fingercot_coupons`)
- Latest version: **`v1`** (`versions/coupons_v01_stage1.f3d`, 9 bodies, 0 overlaps, 0 unhealthy timeline items, `0.0000 mm³` kinematic clearance)
- Exported STLs: all 9 pre-oriented, grounded (`min_z = 0`), support-free PETG STLs in `stl/`
- Active scope: **Coupons 1–3** (Stage 1 parallel PETG bench & `-15°C` freezer validation)
  - **Coupon 1:** Joystick intact finger-cot + keyed anti-twist bead washer + `M30 × 2.0` threaded bezel nut
  - **Coupon 2:** Back-button slit finger-cot + 6-bolt M2.5 bead-in-groove bezel (sized for `v9` paddles + CONOVOZON Medium nitrile finger cots)
  - **Coupon 3:** Upright-printed `2.0 mm` Buna-N O-ring groove depth & `45°` CA scarf-splice test (`1.65 / 1.72 / 1.78 mm` depths + shared flat lid, 4× corner M3 bolts)
- Status: **Paused (2026-12-14)** after Stage 1 Coupon 1–3 bench prints (full details in `../PRINT_LOG.md` Print Test 6).
- Next when resuming:
  1. Run 15-min slush/water & 2-hour `-15°C` freezer tests on existing Coupon 1 (dry assembly passed!).
  2. Revise Coupon 2 (`Ø 2.80 → 3.20 mm` M2.5 clearance holes + stepped-bridge / `0.2 mm` sacrificial diaphragms on bed-facing counterbores & hex pockets) and Coupon 3 (`45°` sloped top roof inside `22 × 22 × 6 mm` cavity to eliminate bridge-snag tip-over at `Z ≈ 34 mm` + flat square `45 × 10 mm` base without bottom corner chamfers; slice with `Brim separation gap = 0.0 mm`).
  3. Measure dedicated ski USB-C plug & PATIKIL 1.5" toggle latches for Coupon 4 and full v2 CAD.

## Bought / Real Parts Used in Coupons 1–3

| Part | Source / Model | Dimensions & Notes |
|---|---|---|
| CONOVOZON Disposable Nitrile Finger Cots (Blue, 100-ct, Medium) | Amazon ASIN `B0BNJDT8M5` | **DATASHEET:** Nitrile (latex-free, powder-free, textured), Medium (Asian sizing — runs slightly snug). **ESTIMATE:** ~`20–24 mm` flat unstretched width (~`40–48 × 60–65 mm` slit open). Coupon 2 outer groove kept compact at `25.8 × 37.8 mm` so one slit cot clears with ≥ 7 mm margin per side. |
| 2.0 mm Buna-N 70A O-ring cord | Already owned (`0.079"`, `-30°F` to `250°F`) | **DATASHEET:** `Ø 2.0 mm` cord, spliced at `45°` with thin liquid CA super glue into a `~110 mm` loop (`109.7 mm` centerline on Coupon 3). |
| M5StickC Joystick HAT + `v9` `Joystick Cap` | Existing hardware + `../stl/joystick_cap.stl` | **STL/DRAWING-VERIFIED:** `Ø 8.5 mm` stem, `±4.0 mm` radial slide, `+0.8 mm` click, `Ø 24 mm` thumb pad; `9.0 mm` block height matches `v9` Front Shell standoff. |
| Mini Dual Button Unit + `v9` `Upper/Lower Button Plungers` | Existing hardware + `../stl/*_button_plunger.stl` | **STL-VERIFIED:** Two `18.8 × 9.8 mm` paddle slots at `21.0 mm` center pitch, `6.0 mm` plate thickness matches `v9` Back Shell wall. |
| Fasteners (304 stainless) | Already owned kit | 6× M2.5 pan-head screws + M2.5 hex/locknuts (Coupon 2); 4× M3 screws + M3 hex/locknuts (Coupon 3). |

## Manufacturing & Print Settings

- **Material:** 100% PETG (Bambu or Prusa MK4, `0.4 mm` nozzle, zero TPU, zero supports).
- **Coupon 1:** `0.12–0.16 mm` layers, 5 perimeters, axis-vertical (all 3 parts flat on `Z = 0`).
- **Coupon 2:** `0.16–0.20 mm` layers, 5 perimeters (`C2 Button Plate` bottom-down, `C2 Bead Bezel` top-down so clamping bead prints facing `+Z` support-free).
- **Coupon 3:** `0.20 mm` layers, 5 perimeters, `102%` outer wall flow, **printed upright** (O-ring groove & mating face vertical to match `v2` shell layer lines). Lightly lap `C3 Flat Lid` mating face 15 s on `320-grit` sandpaper on a flat table.

## Orientation & Units

- Units: `mm`. `+Z` is print-bed up (build plate at `Z = 0` for all exported STLs).
- In the combined `fingercot_coupons` Fusion assembly, Coupons 1, 2, and 3 are laid out side-by-side along `+X` (with Coupon 1 & 2 clamping hardware positioned in-situ for interference verification, and Coupon 3 halves upright).
