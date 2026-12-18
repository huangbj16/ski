# Handoff: Ruggedized VibraForge Ski Cases (FINALIZED `v14` CU + `v15`–`v17` Garmin Pods)

Subproject for the skier-worn VibraForge hardware (`huangbj16/VibraForge`), kept isolated from the guide's M5StickS3 controller case (`guide-case/`).

## Status: Ready for Ski Day (Finalized 2026-12-18)

- **Active Fusion document tags:**
  - `vibraforge_v11`: **Final `v14` Control Unit Case** (`versions/vibraforge_v14_cu_high_antenna.f3d`)
  - `vibraforge_v17`: **Final `v17` Tapered Wire Plug + `v16` Base Grip Tabs & Drop-In CU Shims + `v15` Pro Garmin Caps** (`versions/vibraforge_v17_tapered_wire_plug.f3d`)
- **All 11 exported STLs in `vibraforge-cases/stl/` are verified:**
  - `100%` PETG, **`Supports: None`**, zero screws/nuts, `min_z = 0.000`, `watertight=True`, `winding=True`, `0` overlaps, `0` unhealthy timeline items.
  - Physically fit-tested on real printed PETG parts with the bare Small Control Unit PCB v2.0 + Seeed XIAO ESP32-S3 + external u.FL antenna + coiled USB-C power cable + caliper-measured round LRA motor pucks (`Ø 20.33 × 13.9 mm`) + `7.0 mm` JST-SH plugs.
- **Target deadline:** **2026-12-21** (complete & ready alongside the M5StickS3 `v17` guide controller).

---

## Final 11-STL Production Print List (`vibraforge-cases/stl/`, 100% PETG, `Supports: None`)

### A. Control Unit Case (`v14` shells + `v16` drop-in strain-relief shims)
| STL File | Qty | Orientation (`min_z = 0`) | Size (mm) | Notes |
|---|---|---|---|---|
| `cu_bottom_shell.stl` | `×1` | Right-side-up | `62.00 × 63.00 × 23.20` | Bare PCB cradle w/ 3 bare-zone support pads, `7.0 mm` under-PCB pocket, `2×` alignment pins, straight open `+Y` USB-C channel, and vertical `-Y` sealing filler tab (`Z = 12.6–23.2 mm`, `0.5 mm` coax saddle) |
| `cu_top_lid.stl` | `×1` | **Upside-down** | `62.00 × 63.00 × 20.40` | Recessed `Ø 12.8 mm` tactile `BOOT` dish (`1.2 mm` bevel, `1.8 mm` anti-tilt guide wall), flush-topped `1/2/3/4` chain dots in recessed squares, open `+Y` USB-C pass-through (`12.8 × 7.6 mm`), high `-Y` lay-in antenna slot (`X = +6.0 mm`, `Z = 12.6–27.6 mm` → `4.4 × 4.4 mm` straight horizontal u.FL window) |
| `cu_boot_plunger.stl` | `×1` | **Upside-down** | `12.20 × 12.20 × 7.45` | Captive zero-support `BOOT` (`GPIO 0`) actuator centered at `(-9.35, -0.65 mm)` over XIAO `B` switch (`Ø 2.90 mm` widened tip, `Ø 9.20 mm` anti-tilt stem, `0.25 mm` clear of XIAO USB-C) |
| `cu_port_plug.stl` | `×1` | Flat | `9.00 × 6.80 × 2.25` | Clamped dust/snow plug for unused `CN4` (`••••`, upper-right) |
| `cu_c_clip.stl` | `×4` + 2 spares | **Flat on side** | `32.80 × 5.80 × 9.50` | Tool-free flush perimeter clamp (`4` walls / `100%` infill for continuous XY fiber loops around C-hooks) |
| `cu_wire_clamp_shim.stl` | `×3` + spares | Flat | `7.80 × 6.40 × 1.35` | Drop-in `v16` T-shaped shim (`CN1`–`CN3`, rib-side down over 4 wires before closing lid → narrows `2.50 mm` tunnel to `1.15–1.40 mm`, trapped inside `7.4 mm` plug pocket) |
| `cu_ant_coax_saddle.stl` | `×1` + spare | Standing on inner flange | `6.20 × 4.10 × 11.00` | Drop-in `v16` U-grooved coax keeper for the `4.4 × 4.4 mm` `-Y` window (`1.35 mm` coax groove, trapped `6.2 mm` inner retention flange `0.60 mm` clear of XIAO) |

### B. Pro 2-Part Helical Garmin Twist Motor Armor Pods (`v15` caps/plug + `v16` grip-tab base)
| STL File | Qty | Orientation (`min_z = 0`) | Size (mm) | Notes |
|---|---|---|---|---|
| `pod_garmin_shirt_base.stl` | `×5` (+ 1 spare) | Right-side-up | `42.75 × 52.00 × 5.64` | **All 5 identical!** Stepped open-center shirt ring (`Ø 19.60 mm` chamfered bore + `Z = 1.50 mm` rigid shelf so puck nose sticks **`1.50 mm` proud** into chest/shirt, `Ø 20.66 mm` snug upper bore), `8×` chafe-free `Ø 2.8 mm` sew/pin holes (`0.6 mm` bottom chamfer + `0.6 mm` top fillet), `2×` smooth scalloped `+Y/-Y` ergonomic pinch-grip tabs (`2.40 mm` thick, `0.80 mm` clear below cap ears), `-X` sew notch, `2×` `45°` helical bayonet lugs (`5.60 mm` pitch), CW hard stops, `0.25 mm` detent beads, and `2×` `34°/214°` radial centering pads |
| `pod_garmin_mid_cap.stl` | `×2` | **Upside-down** | `49.00 × 39.20 × 14.55` | For `chest_left` & `left_arm` (elbow): pass-through `-X/+X` `8.0 mm` full-drop plug bays (`Z = 2.15–9.80 mm`) + `45°` dovetail wire ears, `1.0 mm` inset `→` arrow + `-X` inset input bar, `120°` semicircular strap slits (`+30°..+150°` & `210°..330°` for `20–26 mm` Velcro/elastic w/ `45°` conical ramps), `0.04 mm` self-centering conical helical hooks (`16.70 mm` height above shirt) |
| `pod_garmin_end_cap.stl` | `×3` | **Upside-down** | `44.09 × 39.20 × 14.55` | For `chest_right`, `left_arm_2` (wrist), & `right_arm`: identical with `-X` input bay/ear only and closed `+X` wall |
| `pod_wire_plug.stl` | `×7` + 3 spares | **Standing on flat inner end** | `4.70 × 5.54 × 6.70` | Tapered `v17` captive `45°` dovetail slide-in cable plug (`5.24 mm` easy-start inner end → `5.54 mm` snug wedge outer end, `1.3°` taper, `2` per Mid Cap + `1` per End Cap); pins the 4 wires against the ceiling (`1.65–1.95 mm` gap) with outer fingernail pull notch; mechanically trapped against downward drop-out |

---

## Hard Rules (All Satisfied)

- **Allergy / skin barrier (CRITICAL):** Zero TPU, rubber, silicone, latex, or adhesives. All enclosures are **100% PETG**, worn on the **outside of a snug cloth base-layer shirt** using only plain woven cloth, non-silicone woven Velcro/elastic, and 304 stainless steel pins or thread. All sewing holes and exterior edges are chamfered/filleted snag-free for air-dry washing.
- **Tactile direction indicators:** Every motor cap has a `1.0 mm` deep **inset `→` arrow** (`-X` input → `+X` output) + `-X` inset input bar; `CU Top Lid` has flush-topped `1 / 2 / 3 / 4` tactile dot clusters inside recessed squares beside `CN1`–`CN4` (`CN1 •` = chest, `CN2 ••` = left arm, `CN3 •••` = right arm, `CN4 ••••` = unused/plugged).
- **Blind-findable guarded `BOOT` (`GPIO 0`) button:** Recessed `Ø 12.8 mm` `45°` tactile finger dish + captive slightly-recessed `CU Boot Plunger` (`Ø 2.90 mm` tip) dead-center over the XIAO `B` switch at `(-9.35, -0.65 mm)` — prevents accidental jacket/fall holds while clicking cleanly on demand.
- **Tactile coupling & wash-day convenience:** Motor puck's smooth `Ø 19.2–19.3 × 3.0 mm` lower nose projects **`1.50 mm` proud** through the stepped open-center `Pod Garmin Shirt Base` directly against the base-layer shirt (`0 mm` extra plastic layer) while resting solidly on the `Z = 1.50 mm` rigid PETG shelf. On wash day, counter-hold the `+Y/-Y` scalloped base tabs, twist all 5 caps `48°` CCW, and lift the entire wired 5-motor harness off without unplugging any JST-SH connectors.

---

## Verified Hardware Measurements

| Part | Source | Verified Dimensions |
|---|---|---|
| VibraForge Small Control Unit PCB v2.0 | Caliper (`A–G`) + EasyEDA JSON + `IMG_3873`–`3875` | `36.30 × 32.85 × 1.60 mm`; under-PCB tall parts `6.40 mm` (`7.0 mm` pocket w/ 3 bare-zone pads); `CN1/CN2` (`-X`) & `CN4/CN3` (`+X`) at `Y = -3.425 / -12.025 mm`; `USB1` (`+Y`) at `X = +12.85 mm` |
| Seeed Studio XIAO ESP32-S3 + external u.FL antenna | Caliper (`F1/F2`) + Datasheet + `IMG_3873` / `3877` | `21.0 × 17.5 mm`, centered at `(-2.85, -6.75 mm)`; XIAO PCB top `13.49 mm` above CU PCB (`Z = 24.29 mm`), USB-C top `16.03 mm` (`Z = 26.83 mm`); `B` (`BOOT`) switch at `(-9.35, -0.65 mm)`; u.FL coax exits `+X` edge (`X ≈ +6–7.6 mm`, `Z ≈ 24.3–26.8 mm`) |
| VibraForge Round Vibration Units (`×5`, LRA-X/LRA-Z) | Caliper + official `LRAX`/`LRAZ` `Enclosure.stl` & `Ring.stl` | Upper cylinder `Ø 20.33 mm` measured (`20.50 mm` STL), total height `13.90 mm` measured (`14.10 mm` cradle); lower stepped nose `Ø 19.20 mm` (`Ø 19.30 mm` snap bead at `Z = 0.9–1.4 mm`) × `3.00 mm` tall; JST-SH ports at `Z_puck = 6.60–10.10 mm` |
| JST-SH 4-pin STEMMA QT / Qwiic cables | User measurement (`IMG_3883`) | Plug housing `7.0 mm` wide at widest (`8.0 mm` full-drop bays in motor caps); 4-wire bundle `3.8 mm` wide |
| USB-C power cable | Caliper (`U1–U6`) + `IMG_3874`/`3887` | Housing `11.90 × 6.35 × 18.40 mm`, open straight pass-through `12.8 × 7.6 mm` (`Y_end = 35.0 mm`) |

---

## Orientation & Units

- Units: `mm`. `+Z` is **away from the skier's body** (`Z = 0` is the smooth skier-facing floor).
- Control Unit: `+Y` = top (`USB-C` power), `-Y` = bottom (high u.FL antenna window), `-X` = left (`CN1 •`, `CN2 ••`), `+X` = right (`CN4 ••••`, `CN3 •••`).
- Motor Pods: `-X` = JST-SH input (inset bar + base alignment notch), `+X` = JST-SH output (inset `→` arrow tip), `±Y` = strap slits & base pinch-grip tabs.

## Version Archives (`vibraforge-cases/versions/`)

- **Final production archives:** `vibraforge_v14_cu_high_antenna.f3d` (Control Unit) + `vibraforge_v17_tapered_wire_plug.f3d` (Garmin Pods + Base Grip Tabs + Tapered Wire Plug + Drop-In CU Shims).
- **Historical/alternative archives retained intact:** `v16` (straight `5.24 mm` wire plug), `v15` (pre-grip-tab Garmin Pro), `v13` (open-ring `0.2 mm` protrusion), `v12` (closed `0.8 mm` saucer), `v11` (low antenna CU), `v10`, `v09`, `v08` (internal screw-in pods), `v07` (caliper bayonet pods), `v06`–`v01`.
