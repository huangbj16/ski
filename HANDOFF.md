# Handoff: Ski Controller Case for Claude

The agent reads this at the start of every session and updates it at the end. Keep it short: current facts only, no history (history goes in `CHANGELOG.md`).

## Where things stand

- Latest version: `v22` (`guide-case/versions/case_v22_garmin_twist_wide_crown.f3d`, 17 bodies, 0 overlaps, 0 unhealthy timeline items — **ALL 13 main PETG STLs print with `Supports: None`!**)
- Folder layout: Main ski guide case CAD assets (`steps/`, `stl/`, `versions/`, `renders/`, `gcode/`, `backup/`) live in `guide-case/` (`guide-case/fusion_doc.txt` routes `--doc guide_case` to the `guide_case`-tagged tab in multi-tab Fusion) — invoke runner with `python3 run.py guide-case/steps/<NAME>.py --project guide-case --doc guide_case`. Waterproof v2 subproject lives in `waterproof-guide-case/` (renamed from `fingercot-versions/`).
- Print test log: `PRINT_LOG.md` (append every physical print critique, caliper measurement, and what worked/failed here)
- Target deadline: **2026-12-21** (working v1 ready for skiing)
- Last session stopped at: Built **`v22`** (`guide-case/steps/29_v22_garmin_twist_wide_crown.py`) on top of `v21` (`guide-case/steps/28_v21_double_d_skirt_deep_dbtn.py`) — restoring the user's preferred open-center **`Ø 24.0 mm` 12-bump raised ring** (`stl/joystick_cap_wide_crown.stl`, printing back-face down so all 12 `0.80 mm` bumps print crisp and proud on top!) and locking it onto the inner `Joystick Cap` (`stl/joystick_cap.stl`, `Ø 15.5 mm` Garmin twist-base cap keeping `v21`'s `Ø 10.2 mm` anti-tilt shoulder, `Ø 9.0 mm` keyhole snap head, and `4.52×3.46 → 4.32×3.26 mm` `Firm-Click` tapered post socket) via **two true-radial `45°` Helical Garmin Twist-Lock bayonet wedges + CW hard stops + end-of-twist click-detent beads** (`Supports: None` on both pieces!). Combined with `v21`'s `Ø 27.2 × 21.3 mm` Double-D horizontal-keyhole skirt and `+3.50 mm` deepened `Back Shell` + `Upper`/`Lower Plungers` (`15.13 → 14.35 mm` `Dual Button`), the already-printed black PETG `v20` `Front Shell`, `Hand Guard`, `Front M5`, and `Side Power/Program` buttons remain **100% compatible without reprinting**. Verified `0` overlaps across 17 bodies, `63/63` kinematic & Garmin twist-lock checks clean, inspected renders, exported all 13 STLs (`min_z = 0`), and saved `guide-case/versions/case_v22_garmin_twist_wide_crown.f3d`.
- Not done or not verified:
  - Reprint **only the 6 updated `v21`+`v22` PETG parts** in `guide-case/stl/` (`Supports: None`) to pair with your already-printed black PETG `v20` `Front Shell`, `Hand Guard`, and front/side buttons:
    - **6 Reprints Only:** `joystick_cap.stl` *(Garmin twist-base inner cap)*, `joystick_cap_wide_crown.stl` *(Garmin twist-lock 12-bump raised ring!)*, `joystick_retaining_clip.stl` *(~3-min Double-D skirt)*, `upper_button_plunger.stl`, `lower_button_plunger.stl`, and `back_shell.stl`.
    - **`v22` Double-D Skirt + Garmin Twist-Lock Ring Assembly:** Drop `Joystick Retaining Clip` sideways (`21.3 mm` flats across `X`, tilted `~15°`) past `Front Shell`'s `21.0 mm` lower ribs onto the lower pocket runway, spin `90°` flat, and slide straight up (`+Z`) under both `±9.0 mm` upper rails. Shift the skirt **Right (`+X`)**, poke `Joystick Cap` inward from outside at the **Left (`-X`)** edge of the `Ø 15.6 mm` hole through the `Ø 9.5 mm` keyhole entry, and push both to center (`X = 0`) until it **clicks**. Then drop **`Joystick Cap Wide Crown`** over `Joystick Cap` (turned `~45°` counter-clockwise) and **twist `~45°` clockwise until it clicks tight**!
    - **`v20` Snap-Captive Button Installation:** Push each of the 5 buttons (`Front M5`, `Side Power`, `Side Program`, `Upper Plunger`, `Lower Plunger`) from inside its shell outward until its flex-slotted flange **clicks past** the `0.3–0.5 mm` entry-lip snap bumps — every button then glides freely with zero friction and stays captive when the clamshell is opened!
    - **Slicer settings:** `Supports: None`, `Outer brim only` (`10 mm` on shells, `5 mm` on `hand_guard.stl` & small parts, **`0.0 mm` separation gap**), `EM = 1.00`, `Travel = 200 mm/s`, `Infill/Perimeter/Default accel ≤ 2000 mm/s²`, straight `0.4 mm` Z-hop (ramping lift OFF).
  - Commit & push `v10`–`v17` to `origin/main` when requested.
  - Waterproof v2 subproject (`SPEC_V2_WATERPROOF.md`, `waterproof-guide-case/`): Stage 1 bench/freezer test **Coupons 1–3** built & exported (`waterproof-guide-case/versions/coupons_v01_stage1.f3d`, 9 pre-oriented STLs in `waterproof-guide-case/stl/`, `0` overlaps, `0.0000 mm³` kinematic clearance, sized for CONOVOZON Medium nitrile finger cots `B0BNJDT8M5`) — print & test Coupons 1–3, then build Coupon 4 (USB-C) and full v2 CAD.

## Goal

A handheld, snow- and splash-proof controller case for Claude used while skiing (needed by **2026-12-21**). Held in one hand with a purchased camera wrist strap so it cannot be dropped, and operated blindly (no screen needed) with bulky ski gloves or thinner photographer gloves:
- **Thumb** operates the M5StickC Joystick HAT (with a 3D-printed, glove-friendly joystick cap).
- **Index and middle fingers** operate the Mini Dual Button Unit on the back (trigger/paddle style, with glove-friendly protruding actuators and a parameterized vertical position to tune for hand fit).
- **Tool-free quick access** on the slope via a hinged clamshell + bought over-center draw latch so the user can swap in a warm spare M5StickS3 (or charge via USB-C indoors) without tools or loose screws.
- No access needed to the screen, speaker, or microphone while sealed; M5StickS3 Power (`-X`) and Program/`BtnB` (`+X`) side buttons are guarded inside raised protective collars (`1.6 mm` sub-flush captive plungers) so they cannot trigger by mistake.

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
- Diagonal hinge-bypassing bottom USB-C cable exit (`4.6 mm` lay-in U-slot routing from `(0, -9.9)` to `(-9.6, 0.0)` outside the `X = -3.8..+23.4 mm` `M3 × 25 mm` bottom hinge, with mating `Back Shell` diagonal clamping keeper tongue below `55.0 mm` cable pocket so the cord lifts out with the hinge bolt installed); no screen window and no mic/speaker holes; guarded `~0.75 mm` sub-flush captive buttons over both M5StickS3 side buttons.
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
| Mini Dual Button Unit (SKU: U025) | [Product page](https://shop.m5stack.com/products/mini-dual-button-unit), [Docs](https://docs.m5stack.com/en/unit/dual_button), [Official STL](https://github.com/m5stack/M5_Hardware/blob/master/Products/U025_Unit_Dual_Button/Structures/Unit_Dual_Button.stl) | **Caliper-Measured (`v21`):** `48.0 × 24.0 × 8.0 mm` flat white base + **`17.78 × 4.09 mm` (`12.09 mm`) raised white stadium collar** + **`15.13 mm` unpressed → `14.35 mm` clicked** Red & Blue button cap height *(note: official `Unit_Dual_Button.stl` stops at `12.00 mm` and omits the `+3.04 mm` button cap protrusion!)*. |
| Grove HY2.0-4P cable | Standard M5Stack cable | Connects bottom of M5StickS3 to end of Mini Dual Button Unit. **Estimate:** needs ~12–15 mm internal bend-radius pocket below the bottom edge so cable isn't pinched. |
| Mini over-center draw latch | User-selected flat stainless toggle latch | **Datasheet (from listing):** Flat/straight stainless draw latch; 38.2 mm overall, latch body 30.5 × 15 mm, catch plate 22 × 13 mm. Fits across +X clamshell seam (catch on Back Shell, toggle body on Front Shell). **Estimate:** exact screw hole pitch & dia (~M3) to be measured on arrival. |
| Wrist strap / lanyard | Standard camera/paracord strap | Attaches to integrated bottom/side strap loop (~6 × 3 mm pass-through). |

## Orientation and units

- Up is `+Z` (toward the Joystick HAT / top of the controller when held vertically).
- Front is `-Y` (thumb side / Joystick HAT face).
- Back is `+Y` (finger side / Mini Dual Button Unit face).
- Left / Right are `-X` / `+X` (symmetric palm-grip sides w/ guarded `-X` Power & `+X` Program buttons; offset horizontal `M3 × 25 mm` hinge at `-Z` bottom `X = -3.8..+23.4 mm` with diagonal `-X` USB-C cord exit; PATIKIL toggle latch at `+Z` top `180°` opposite with `-X` side-entry M3 nut slots on `Back Shell`).
- Units are `mm`.
- Part names: `Front Shell` (thumb/joystick/integrated rear joystick anti-tilt rails/`+20 mm` lower-front palm-heel swell/flush `-Y` lower-front wrist-strap lug/snap-captive M5 & guarded side button pockets/top push-fit guard socket/-Y front-entry top-latch nut slots), `Back Shell` (finger/full-height `Y = +8.15 mm` Dual-Button white-housing rails/snap-captive Z-flange plunger pockets/`-X` hinge bolt access tunnel/`-X` side-entry top-latch nut slots), `Hand Guard` (removable flat-printed `25°` open-bottom `35 mm` flexible `4.6 mm` PETG leaf-spring back-of-hand guard flaring `12.6 → 24.6 mm`), `Joystick Cap` (1-piece monolithic `Ø 24.0 mm` 12-ribbed `Firm-Click` mitten crown), `Joystick Cap Cup` (swappable 1-piece monolithic `Ø 18.0 mm` `Firm-Click` compact concave cup), `Joystick Retaining Clip` (`Ø 27.4 × 2.05 mm` anti-tilt keyhole spring-jaw glide puck w/ `0.53 mm` front shoulder recess), `Upper Button Plunger`, `Lower Button Plunger`, `Front M5 Button Flush`, `Front M5 Button Protruding`, `Side Power Button`, `Side Program Button`.

## Designs to borrow from

None specified.
