# Handoff: Ski Controller Case for Claude

The agent reads this at the start of every session and updates it at the end. Keep it short: current facts only, no history (history goes in `CHANGELOG.md`).

## Where things stand

- Latest version: `v20` (`guide-case/versions/case_v20_integrated_petg_final.f3d`, 16 bodies, 0 overlaps, 0 unhealthy timeline items — **zero extra snap-in frames/spacers; ALL 12 main PETG STLs + 2 bottom-hinge coupon STLs print with `Supports: None`!**)
- Folder layout: Main ski guide case CAD assets (`steps/`, `stl/`, `versions/`, `renders/`, `gcode/`, `backup/`) live in `guide-case/` (`guide-case/fusion_doc.txt` routes `--doc guide_case` to the `guide_case`-tagged tab in multi-tab Fusion) — invoke runner with `python3 run.py guide-case/steps/<NAME>.py --project guide-case --doc guide_case`. Waterproof v2 subproject lives in `waterproof-guide-case/` (renamed from `fingercot-versions/`).
- Print test log: `PRINT_LOG.md` (append every physical print critique, caliper measurement, and what worked/failed here)
- Target deadline: **2026-12-21** (working v1 ready for skiing)
- Last session stopped at: Built **`v20`** (`guide-case/steps/27_v20_integrated_petg_final.py`) for the final full PETG print after `v19` PLA testing (`IMG_3892.MOV` + caliper-verified `22.14 mm` `StickS3`-to-`Dual Button` white-housing stack, `8.14 mm` `Joystick HAT` hole, `3.0 mm` post): (1) integrated two `≤ 42.4°` self-supporting rear joystick anti-tilt bearing rails (`Y = -16.45..-14.00 mm`, `|X| = 9.00..14.00 mm`, `Z = 54.5..76.7 mm`) + `Z = 21.0..54.5 mm` flat drop-in slide-up assembly runway directly into `Front Shell`, coplanar with the `|X| = 14.00..18.05 mm` outer pocket back wall (`Y = -16.45 mm`) to eliminate the `|X| = 14.00 mm` Left/Right cliff, cage the thickened `2.05 mm` `Joystick Retaining Clip` (`0.53 mm` front stadium shoulder recess) to `< 1°` max tilt, and prevent `Joystick HAT` (`Y = -13.80 mm`) from tipping forward; (2) replaced the separate loose `Wide Crown` collar with **two swappable 1-piece monolithic `Firm-Click` joystick caps** (`stl/joystick_cap.stl` = `Ø 24.0 mm` 12-ribbed mitten crown at `Y = -28.0 mm`, `-4.2 mm` lower profile; `stl/joystick_cap_cup18.stl` = `Ø 18.0 mm` compact concave cup at `Y = -27.6 mm`) featuring a wide `Ø 10.20 mm` `45°` anti-tilt shoulder, snugger `X`-flat post taper (`4.52×3.46 → 4.32×3.26 mm`), and `+0.10 mm` pre-gap + `0.30 mm` `Firm-Click` stroke bottoming out on the `Y = -16.45 mm` rear rails; (3) eliminated the `3.5 mm` `Y`-shift (`IMG_3892.MOV`) and all opposite-side cross-triggering by integrating full-height (`Z = 5.5..54.5 mm`) `Y = +8.15 mm` rigid `Dual Button` white-housing stop rails (`|X| = 9.45..12.35 mm`) + coplanar `Y = +0.10 mm` full-height `Joystick HAT` rear stop into `Back Shell` (`22.50 mm` cavity for measured `22.14 mm` stack + condom → `~0.16 mm` play), tightening `Front` & `Back` X-rails `±12.50 → ±12.20 mm`, and trimming `Front M5` (`+0.70 mm` air gap) & `Side Power/Program` (`+0.75 mm` air gap) inner noses; (4) added `0°` vertical entry-threshold snap-retention bumps + compliant flange flex slots on all 5 buttons (`0.0000 mm³` friction during pressing, captive when open); and (5) moved the flush `8.50 mm` wrist-strap lug from `Back Shell` (`+Y`) to `Front Shell`'s `-Y` bottom (`Option A`, `Z = -60.0..-51.5 mm`, `Supports: None`). Exported all 12 pre-oriented PETG STLs + 2 updated `16 mm` hinge coupon STLs (`min_z = 0`), verified 21 renders, and saved `guide-case/versions/case_v20_integrated_petg_final.f3d`.
- Not done or not verified:
  - Print & assemble the final **`v20` PETG set** in `guide-case/stl/` on MK4IS PETG (**`Supports: None` globally on EVERY part!**):
    - **Full `v20` PETG Parts List (11 active parts + 2 optional swappable spares):** `front_shell.stl`, `back_shell.stl`, `hand_guard.stl`, `joystick_cap.stl` *(monolithic `Ø 24 mm` 12-ribbed mitten crown)*, `joystick_cap_cup18.stl` *(optional swappable monolithic `Ø 18 mm` compact cup)*, `joystick_retaining_clip.stl` *(`2.05 mm` anti-tilt keyhole puck)*, `upper_button_plunger.stl`, `lower_button_plunger.stl`, `front_m5_button_flush.stl` *(or optional `front_m5_button_protruding.stl`)*, `side_power_button.stl`, and `side_program_button.stl`. *(Optional fast ~15-min bottom-hinge coupon: `test_bottom_hinge_front.stl` + `test_bottom_hinge_back.stl`.)*
    - **`v20` Slide-Up + Keyhole Joystick Assembly:** Before inserting electronics, place `Joystick Retaining Clip` (`0.53 mm` stadium recess facing `-Y` forward, pull-tab pointing `-Z` down) flat against `Front Shell`'s inner pocket runway below the `Z = 54.5 mm` rear rails and **slide it straight up (`+Z`) into the `2.50 mm` slot**; poke your chosen monolithic `Joystick Cap` (`Ø 24 mm` Crown or `Ø 18 mm` Cup) inward from outside `Front Shell` through the `Ø 15.6 mm` hole while holding it at the **bottom (`-Z`)** of the opening, pass its `Ø 9.0 mm` head through the clip's `Ø 9.5 mm` keyhole entry, and **pull the clip's `-Z` tab slightly down** until the spring jaws **click** around the `Ø 6.2 mm` neck (`Ø 10.2 mm` shoulder seated flush in the clip recess!).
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
| Mini Dual Button Unit (SKU: U025) | [Product page](https://shop.m5stack.com/products/mini-dual-button-unit), [Docs](https://docs.m5stack.com/en/unit/dual_button), [Official STL](https://github.com/m5stack/M5_Hardware/blob/master/Products/U025_Unit_Dual_Button/Structures/Unit_Dual_Button.stl) | **Datasheet:** 48.0 × 24.0 × 8.0 mm; Grove HY2.0-4P port; 2 LEGO-compatible holes; Red & Blue buttons spaced ~24.0 mm center-to-center. **Estimate:** button cap diameter ~6.5 mm, protrusion ~2–3 mm, exact Grove port end-face position (can measure directly from official STL). |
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
