# Handoff: Ruggedized VibraForge Ski Cases

Subproject for the skier-worn VibraForge hardware (`huangbj16/VibraForge`), kept isolated from the guide's M5StickS3 controller case (`v12` in repo root) and `fingercot-versions/`.

## Where things stand

- Fusion document tags: `vibraforge_v12` (**latest `v13` Open-Ring Helical Garmin Twist Pods**), `vibraforge_v11` (**latest `v11` Photo-Verified Control Unit Case**), `vibraforge_v7` (`v10` Garmin Twist), `vibraforge_v6` (`v9` CU + `v8` Caliper Screw-In Pods), `vibraforge_v3` (`v7` Caliper Bayonet Pods).
- Latest caliper- & photo-verified zero-support builds (ALL STLs in `stl/` print with **`Supports: None`**, `0` overlaps, `0` unhealthy timeline items, 100% PETG!):
  - **`v13` (LATEST & RECOMMENDED Motor Pods — Stepped Open-Center Shirt Ring + `16.90 mm` Slimmer Helical Garmin Caps w/ `8.0 mm` Full-Drop Plug Bays!):** `versions/vibraforge_v13_garmin_open_ring.f3d` → dedicated STLs `pod_garmin_shirt_base.stl` (`×5` identical flat `5.64 mm` stepped open ring: `Ø 19.60 mm` chamfered bore + `Z = 2.80 mm` rigid shelf matched to official `Ring.stl` so the puck's `3.00 mm` lower nose sits `0.20 mm` proud directly against the shirt!), `pod_garmin_mid_cap.stl` (`×2`, `49.0 × 33.8 × 14.75 mm`), `pod_garmin_end_cap.stl` (`×3`, `41.4 × 33.8 × 14.75 mm`, `1.00 mm` slimmer upside-down cap w/ `8.0 mm` full-drop plug bays `Z = 2.15..11.15 mm` & rounded `3.8 mm` S-jog wire channels). Pair with the **`v11`** Control Unit STLs below!
  - **`v12` (Closed `0.80 mm` Saucer Garmin Pods w/ `8.0 mm` Plug Bays):** `versions/vibraforge_v12_garmin_wide_plug.f3d` (archived fallback if closed floor preferred).
  - **`v11` (LATEST Control Unit Case — all 3 physical fit issues fixed!):** `versions/vibraforge_v11_cu_fixes.f3d` → updated `cu_bottom_shell.stl` (`62.0 × 63.0 × 15.0 mm`), `cu_top_lid.stl` (pre-oriented **upside-down**, `62.0 × 63.0 × 20.4 mm`), `cu_boot_plunger.stl` (`11.8 × 11.8 × 7.25 mm`, moved to real XIAO `B` switch at **`(-9.35, -0.65)`**!), `cu_port_plug.stl`, `cu_c_clip.stl`. Adds `-Y` `4.4 × 5.5 mm` split-seam antenna coax exit at `X = +5.0 mm` (right next to XIAO u.FL) and straight-through `12.8 × 7.6 mm` open USB-C channel (no narrowing!).
  - **`v10` (Prior Garmin Twist Pods, `7.4 mm` bays):** `versions/vibraforge_v10_garmin_twist.f3d` (superseded by `v12`).
  - **`v9` (100% Zero-Support Upside-Down `CU Top Lid` + Recessed `BOOT` Dish & Recessed-Square Raised Chain Dots + `v8` Screw-In Pods):** `versions/vibraforge_v09_zero_support_lid.f3d` → updated `cu_top_lid.stl` (pre-oriented **upside-down**, `62.0 × 66.5 × 20.4 mm`, zero floating cantilevers!) & `cu_boot_plunger.stl` (`11.8 × 11.8 × 7.25 mm`, `0.50 mm` recessed inside `Ø 12.8 × 1.6 mm` `45°` tactile dish), plus unchanged `cu_bottom_shell.stl`, `cu_port_plug.stl`, `cu_c_clip.stl`, and `v8` Screw-In Pods (`pod_screw_mid_base.stl`, `pod_screw_end_base.stl`, `pod_screw_cap.stl`).
  - **`v7` (Caliper Bayonet Twist Sew-On Pods):** `versions/vibraforge_v07_caliper_bayonet.f3d` → Bayonet pod STLs `pod_mid_base.stl` (`×2`, `46.0 × 39.0 × 16.70 mm`), `pod_end_base.stl` (`×3`, `42.5 × 39.0 × 16.70 mm`), `pod_bayonet_cap.stl` (`×5` universal, `18.95 mm` assembled height, `2.10 mm` above wire ears).
- Prior archives: `v8` (`versions/vibraforge_v08_caliper_screw.f3d`), `v6` (`versions/vibraforge_v06_screw_pods.f3d`), `v5` (`versions/vibraforge_v05_bayonet_pods.f3d`), `v4` (`versions/vibraforge_v04_shirt_clip.f3d`), `v3`, `v2`
- Target deadline: **2026-12-21** (ski-ready alongside the M5StickS3 `v14` controller)

## Goal & Who Uses It

Protect the skier-worn VibraForge haptic array during downhill skiing and falls while preserving crisp 170 Hz tactile cues:
1. **Control Unit Case (×1):** Fully enclosed, pebble-rounded **PETG** clamshell for the **Small Control Unit PCB v2.0** (fitted with either the current **Adafruit QT Py ESP32-S3** or incoming **Seeed XIAO ESP32-S3 + clip-on u.FL external 2.4 GHz antenna**), powered by an **external USB-C power bank** (no internal LiPos). Carried inside the **shirt pocket of the skier's thin base-layer shirt** (cloth barrier).
2. **Motor Armor Pods (×5):** Compact, drop-in **100% PETG** sew-on **Bayonet Twist** armor pods (no TPU/elastomers, no Velcro straps, no loose C-clips) housing the existing assembled round VibraForge LRA pucks (`Ø 20.5 × 12.5 mm`). The smooth circular bases (`Ø 39.0 mm` flange w/ `8×` `Ø 2.6 mm` sewing holes) are basted and then sewn onto the **outside of the thin base-layer shirt** (cloth barrier between PETG and skin; air-dry washable!). On wash day, twist off the 5 identical `Pod Bayonet Cap` lids (`50°` CCW, clearing all wires!) and lift the entire wired motor chain straight out through the open-topped U-slots without unplugging any JST-SH connectors.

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
- **Parts to design & export (8 zero-support PETG STLs in `stl/`, all grounded `min_z = 0`, ZERO screws/nuts!):**
  1. `CU Bottom Shell` (`cu_bottom_shell.stl`, `×1`) — PCB cradle, under-PCB pocket, `2×` molded alignment pins, `4×` flush C-clip underside jaw channels, lower JST-SH channels, and lower half of the pull-out-proof `+Y` USB-C clamping collar (`12.4 × 6.8 mm` housing pocket → `5.75 × 5.4 mm` strain-relief lock).
  2. `CU Top Lid` (`cu_top_lid.stl`, `×1`) — pebble dome, `2×` alignment sockets, `4×` flush C-clip top jaw bays + snap-detent notches, upper USB-C collar & JST-SH tongues, `42 × 10 mm` internal XIAO antenna pocket, `0.6 mm` closed LED dimple, `1/2/3/4` tactile dot clusters, and blind-findable `Ø 14.4 × 2.0 mm` circular guard ring over XIAO `BOOT` (`GPIO 0`).
  3. `CU Boot Plunger` (`cu_boot_plunger.stl`, `×1`) — captive zero-support plunger (`Ø 9.0 mm`, `0.4 mm` recessed inside guard ring).
  4. `CU Port Plug` (`cu_port_plug.stl`, `×1`) — clamped blind plug for unused `CN4`.
  5. `CU C-Clip` (`cu_c_clip.stl`, print **`×4` + 2 spares**) — slide-on flush PETG C-clip (`22.6 × 5.8 × 9.5 mm`), pre-oriented **flat on its side** for continuous XY filament loops around the C-hook (`4` perimeters / `100%` infill recommended!).
  6. `Pod Mid Base` (`pod_mid_base.stl`, print **`×2`** for `chest_left` & `left_arm` elbow) — `Ø 39.0 × 1.6 mm` smooth filleted sewing flange (`8×` `Ø 2.6 mm` holes), `0.8 mm` rigid floor w/ interior `→` cue, deep `Ø 25.8 mm` cup, opposing `-X/+X` open-topped `6.6 mm` U-slots + low-profile (`Z ≤ 9.6 mm`) press-in S-jog wire strain-relief cleats + `-X` tactile input ridge, `2×` `45°` support-free bayonet lugs (`+Y/-Y`, `Z = 11.35..15.35 mm`, above wires), clockwise hard-stop ribs, and `0.30 mm` anti-vibration detent beads.
  7. `Pod End Base` (`pod_end_base.stl`, print **`×3`** for `chest_right`, `left_arm_2` wrist, `right_arm`) — identical sew-on bayonet base with `-X` U-slot + S-jog wire cleat only and smooth closed `+X` wall.
  8. `Pod Bayonet Cap` (`pod_bayonet_cap.stl`, print **`×5` + 2 spares**, identical for BOTH `Pod Mid` and `Pod End`!) — pre-oriented **upside-down dead-flat on `Z = 0`** (`Ø 35.0 × 7.25 mm`, `17.85 mm` assembled height), **`1.0 mm` deep inset tactile `→` arrow** (`3.0 mm` solid PETG behind arrow), `12×` finger-grip flutes, central `Ø 19.6 mm` puck-preload boss, and `2×` `45°` inward bayonet hooks (`50°` CCW twist to unlock, skirt stops at `Z = 10.6 mm` clear above wires).
  9. **Alternative `v8` Caliper Internal Screw-In Motor Pod STLs:**
     - `pod_screw_mid_base.stl` (`×2`) & `pod_screw_end_base.stl` (`×3`) + `pod_screw_cap.stl` (`×5` universal, `22.80 mm` assembled height, `4.95 mm` above wire ears).
  10. **Recommended `v13` Caliper 2-Part Helical Garmin Twist-Lock STLs (stepped open-center shirt ring matched to `Ring.stl`, `0.75 mm` helical draw-down clamp, `8.0 mm` full-drop plug bays for `7.0 mm` plugs, `16.90 mm` assembled height!):**
      - `pod_garmin_shirt_base.stl` (print **`×5`**, **all 5 identical!**, `Ø 42.8 × 5.64 mm`, right-side-up on `Z = 0`) — ultra-flat smooth sewn open ring, `Ø 19.60 mm` chamfered open bore (`0.4 mm` `45°` bottom chamfer) stepping out at **`Z = 2.80 mm`** to `Ø 21.20 mm` (puck `20.33 mm` shoulder lands on rigid PETG shelf while its `3.00 mm` lower nose sits `0.20 mm` proud directly against the shirt!), `8×` chafe-free `Ø 2.8 mm` holes (`0.6 mm` bottom chamfer + `0.6 mm` top fillet), `-X` sew notch, `2×` `45°` helical wedge bayonet lugs (`5.60 mm` pitch), CW hard-stop ribs, `0.30 mm` detent beads.
      - `pod_garmin_mid_cap.stl` (`×2`, `49.0 × 33.8 × 14.75 mm`) & `pod_garmin_end_cap.stl` (`×3`, `41.4 × 33.8 × 14.75 mm`) — pre-oriented **upside-down dead-flat on `Z = 0`**, `1.00 mm` slimmer (`Z_top = 16.90 mm`), built-in `13.8 mm` ears with **`8.0 mm` full-drop plug bays (`Z = 2.15..11.15 mm`, straight through lower skirt)** + rounded `3.8 mm` S-jog wire channels, `14.1 mm` caliper puck cradle w/ `2×` retention ribs, `1.0 mm` inset `→` arrow + `-X` input bar, and matching `45°` helical inward bayonet hooks.

## Orientation & Units

- Units: `mm`.
- `+Z` is **away from the skier's body** (lid/outer impact side up; smooth skier-facing floor on `Z = 0` build plate).
- For the Control Unit: `+Y` is top edge (`USB-C` power exit), `-X` is left (`CN1/CN2`), `+X` is right (`CN4/CN3`).
- For the Motor Pod: `-X` is JST-SH input, `+X` is JST-SH output; Velcro strap passes along `±Y` (perpendicular to the cable axis so the strap doesn't pinch the cables!).

## Still Unknown / To Verify Before Final Print

1. ~~**Exact physical height** of your assembled round VibraForge puck~~ — **MEASURED & integrated in `v7`/`v8`** (`Ø 20.33 × 13.9 mm` → `puck_h = 14.1 mm` pocket, `+1.10 mm` shift on both Bayonet and Screw-In pods).
2. ~~**Exact USB-C power cable boot width/diameter**~~ — **MEASURED & integrated in `v2`** (`U1=11.90`, `U2=6.35`, `U3=18.40`, `U4=30.95`, `U5=5.60`, `U6=3.25 mm`).
3. **Exact Seeed XIAO ESP32-S3 antenna size** — internal `-Y` lid recess sized generously at `38 × 10 × 2.2 mm` (clear of `+Y` `BOOT` guard ring).
4. **Control Unit PCB & XIAO stack heights** — **MEASURED & integrated in `v7`/`v8`** (`A=36.30`, `B=32.85`, `C1=4.4`, `C2=13.0`, `D=1.3`, `E=5.3`, `F1=17.63` → `16.03 mm` USB-C above PCB, `F2=15.09` → `13.49 mm` XIAO PCB above PCB, `G=8.0` → `6.40 mm` below PCB; cleared `L2`/`VCC->`/`D2`/`C3` with 3 bare-zone support pads).
5. ~~**Exact Seeed XIAO ESP32-S3 `BOOT` (`B`) switch `(X, Y, Z)` coordinates**~~ — **PHOTO-VERIFIED (`IMG_3873`) & fixed in `v11`** (`mcu_cx = -2.85`, `mcu_cy = -6.75` from EasyEDA `H1/H2` → `boot_x = -9.35`, `boot_y = -0.65`, `Ø 2.2 mm` tip hitting `B` dome dead-center with `0.60 mm` clearance to XIAO USB-C).
