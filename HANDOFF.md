# Handoff: Ski Controller Case for Claude

The agent reads this at the start of every session and updates it at the end. Keep it short: current facts only, no history (history goes in `CHANGELOG.md`).

## Where things stand

- Latest version: `v13` (`versions/case_v13_measured_latch.f3d`, 12 bodies, 0 overlaps, 0 unhealthy timeline items)
- Print test log: `PRINT_LOG.md` (append every physical print critique, caliper measurement, and what worked/failed here)
- Target deadline: **2026-12-21** (working v1 ready for skiing)
- Last session stopped at: Built **`v13`** (`17_v13_measured_latch.py`) integrating the user's measured PATIKIL 1.5" toggle latch (`A=22.20`, `B=13.97`, `C=12.70`, `D=3.23`, `E=11.51`, `F=14.22`, `G=47.5`, `H=17.6 mm`; mounted `H_mount=18.6 mm` = `+1.0 mm` spring preload): catch plate on `Front Shell` (`Z=21..45 mm`, 2 side-by-side `Ø 3.3 mm` holes at `Y=-9.30 mm`) and toggle lever on `Back Shell` (`Z=24.5..41.5 mm`, `Y=+0.5..+29.5 mm` extended ear with `45°` support-free underside gusset, 2 in-line `Ø 3.3 mm` holes at `Y=+7.10 & +21.32 mm`), all 4 holes backed by flush `5.75 mm` M3 hex locknut pockets (`4.5 mm` wall for `M3×10–12 mm` screws). Exported fast 31.5 mm 2-piece latch & hinge test coupon (`stl/test_latch_front.stl`, `stl/test_latch_back.stl`) plus all 8 full `v13` STLs, inspected renders, and saved `versions/case_v13_measured_latch.f3d`.
- Not done or not verified:
  - Print the fast 31.5 mm 2-piece latch test coupon (`stl/test_latch_front.stl` + `stl/test_latch_back.stl`) first to verify exact toggle latch hole fit, hex nut pockets, and spring tension before printing full `v13` shells.
  - Print & test all 8 full `v13` STLs in `stl/` (and record feedback in `PRINT_LOG.md`).
  - Commit & push `v10`–`v13` to `origin/main` when requested.
  - Waterproof v2 subproject (`SPEC_V2_WATERPROOF.md`, `fingercot-versions/`): Stage 1 bench/freezer test **Coupons 1–3** built & exported (`fingercot-versions/versions/coupons_v01_stage1.f3d`, 9 pre-oriented STLs in `fingercot-versions/stl/`, `0` overlaps, `0.0000 mm³` kinematic clearance, sized for CONOVOZON Medium nitrile finger cots `B0BNJDT8M5`) — print & test Coupons 1–3, then build Coupon 4 (USB-C) and full v2 CAD.

## Goal

A handheld, snow- and splash-proof controller case for Claude used while skiing (needed by **2026-12-21**). Held in one hand with a purchased camera wrist strap so it cannot be dropped, and operated blindly (no screen needed) with bulky ski gloves or thinner photographer gloves:
- **Thumb** operates the M5StickC Joystick HAT (with a 3D-printed, glove-friendly joystick cap).
- **Index and middle fingers** operate the Mini Dual Button Unit on the back (trigger/paddle style, with glove-friendly protruding actuators and a parameterized vertical position to tune for hand fit).
- **Tool-free quick access** on the slope via a hinged clamshell + bought over-center draw latch so the user can swap in a warm spare M5StickS3 (or charge via USB-C indoors) without tools or loose screws.
- No access needed to the screen, speaker, microphone, or M5StickS3 power button while sealed.

### Phased Strategy
1. **v1 (Fast / Ski-Ready by 12/21):** Hinged PETG clamshell + bought mini draw latch + purchased camera wrist strap, with the hardware stack placed inside a **latex balloon** for waterproofing. Protruding joystick cap and back-button plungers actuate cleanly through/over the balloon.
2. **v2 (Upgraded / Easier Slope Swaps):** Evolve the same parametric shell to add a **TPU 95A / silicone cord perimeter gasket** and **clamped local latex membranes** over only the joystick and back buttons so the user can swap the M5StickS3 without removing/re-inserting a balloon.

## How it will be made

- Process: FDM 3D printing on Bambu and Prusa printers (0.4 mm nozzle, 0.2 mm layer height; design for clean print orientation and minimal supports).
- Materials (recommended; user will purchase as needed):
  - **PETG** for rigid shell halves, joystick cap, button plungers, and retaining bezels (stays tough in freezing ski temperatures, unlike brittle PLA).
  - **TPU 95A** (optional/recommended) for a printed perimeter gasket (or use 2 mm silicone O-ring cord).
  - **Latex sheet / balloon** (or thin nitrile/silicone membrane) for flexible waterproof sealing over the joystick and buttons.
- Machine limits: Standard Bambu/Prusa build volume (easily fits handheld case), 0.4 mm nozzle, min wall thickness >= 2.0–2.4 mm for cold-weather durability.
- Hardware to buy / integrate:
  - Off-the-shelf compact **over-center draw latch / toggle clip** (e.g. mini stainless or spring-loaded draw latch, ~25–35 mm body) + small fasteners (M2/M2.5/M3 screws + nuts or heat-set inserts) to mount latch and hinge pin.
  - Standard **wrist strap / lanyard** (e.g. camera/paracord wrist strap).
  - **2 mm silicone O-ring cord** (or printed TPU gasket) if using a sealed clamshell seam.

## Hard rules

- Handheld, operable with bulky ski gloves (or thinner photographer gloves): joystick cap and back buttons must stick out and be easy to find and actuate by feel.
- Tool-free opening/closing on the slope (no loose bolts/screws to drop in snow).
- Snow-, wet-glove-, and splash-proof (full underwater submersion is NOT required).
- Coaxial bottom USB-C cable exit (`4.5 mm` lay-in U-slot at `X = 0, Y = -9.9 mm` with hinge-arc-cleared clamping tongue below `40.0 mm` cable pocket); no screen window and no mic/speaker/power-button holes.
- Integrated, sturdy **wrist strap loop**.
- **Parameterized dimensions**: Every unmeasured M5Stack dimension AND the back-button vertical offset (`btn_offset_z`) must be named Fusion user parameters so they can be updated once parts are measured or after a hand-fit test.
- Aside from being comfortably handheld, no strict outer size or weight limit.

## Design intent

- Design history export: none yet
- Original documentation and photos: none yet (using M5Stack datasheets + parameterized estimates until user measures physical parts)

## Real parts

Model simplified stand-in bodies for all three M5Stack parts first, driven by named parameters.

| Part | Model or drawing | Notes (Datasheet vs. Estimate) |
|---|---|---|
| M5StickS3 ESP32-S3 Mini IoT Dev Kit (SKU: K150) | [Product page](https://shop.m5stack.com/products/m5sticks3-esp32s3-mini-iot-dev-kit) (no STEP) | **Datasheet:** 48.0 × 24.0 × 15.0 mm. Top (+Z): Hat2-bus 2×8-pin 2.54 mm header. Bottom (-Z): USB-C + Grove HY2.0-4P port. **Estimate:** corner radius ~2 mm, Grove port offset. |
| M5StickC Joystick HAT (SKU: U073) | [Product page](https://shop.m5stack.com/products/m5stickc-joystick-hat), [Docs](https://docs.m5stack.com/en/hat/hat-joystick) (no STEP) | **Datasheet:** 24.0 × 30.0 × 17.0 mm (L × W × H). Plugs into top header of M5StickS3; omnidirectional deflection + center press. **Estimate:** plugged-in Z height above StickS3 ~26–30 mm, joystick center Z offset, shaft diameter (~4 mm) & stick protrusion (~5–6 mm), deflection angle (~25°). |
| Mini Dual Button Unit (SKU: U025) | [Product page](https://shop.m5stack.com/products/mini-dual-button-unit), [Docs](https://docs.m5stack.com/en/unit/dual_button), [Official STL](https://github.com/m5stack/M5_Hardware/blob/master/Products/U025_Unit_Dual_Button/Structures/Unit_Dual_Button.stl) | **Datasheet:** 48.0 × 24.0 × 8.0 mm; Grove HY2.0-4P port; 2 LEGO-compatible holes; Red & Blue buttons spaced ~24.0 mm center-to-center. **Estimate:** button cap diameter ~6.5 mm, protrusion ~2–3 mm, exact Grove port end-face position (can measure directly from official STL). |
| Grove HY2.0-4P cable | Standard M5Stack cable | Connects bottom of M5StickS3 to end of Mini Dual Button Unit. **Estimate:** needs ~12–15 mm internal bend-radius pocket below the bottom edge so cable isn't pinched. |
| Mini over-center draw latch | User-selected flat stainless toggle latch | **Datasheet (from listing):** Flat/straight stainless draw latch; 38.2 mm overall, latch body 30.5 × 15 mm, catch plate 22 × 13 mm. Fits across +X clamshell seam (catch on Back Shell, toggle body on Front Shell). **Estimate:** exact screw hole pitch & dia (~M3) to be measured on arrival. |
| Wrist strap / lanyard | Standard camera/paracord strap | Attaches to integrated bottom/side strap loop (~6 × 3 mm pass-through). |

## Orientation and units

- Up is `+Z` (toward the Joystick HAT / top of the controller when held vertically).
- Front is `-Y` (thumb side / Joystick HAT face).
- Back is `+Y` (finger side / Mini Dual Button Unit face).
- Left / Right are `-X` / `+X` (hinge along one side, bought draw latch on the opposite side).
- Units are `mm`.
- Part names: `Front Shell` (thumb/joystick/M5-button side), `Back Shell` (finger/dual-button side), `Joystick Cap` (Option 1 compact captive w/ `Ø 7.6 mm` neck), `Joystick Cap Wide Crown` (Option 2 open-center snap-on 12-ribbed), `Upper Button Plunger`, `Lower Button Plunger`, `Front M5 Button Flush`, `Front M5 Button Protruding`.

## Designs to borrow from

None specified.
