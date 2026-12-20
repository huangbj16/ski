# Handoff: VCA (big-motor) shirt pods

**Status:** proposal v1 (2026-12-20). The parts are built and checked in CAD, but nothing has been printed or fit-tested yet.

**Goal:** bring the large VibraForge VCA vibration unit in line with the final small round pods (`../` v15–v17). A PETG ring is sewn to the outside of the base-layer shirt, and a cap holds the unit with its cables still plugged in. The cap comes off for washing.

There are two latch options to compare:
- **A, snap:** press on, squeeze to release.
- **B, twist:** the small pods' helical twist-lock, scaled up.

| A: snap | B: twist |
|---|---|
| ![snap](images/snap_assembled.jpg) | ![twist](images/twist_assembled.jpg) |
| ![snap cap from below](images/snap_cap_with_unit_below.jpg) | ![twist cap from below](images/twist_cap_below.jpg) |

| | A: snap (`steps/10_snap_variant.py`) | B: twist (`steps/20_twist_variant.py`) |
|---|---|---|
| Sewn base | 47.2 × 57.2 × 2.0 mm flange, 12× Ø2.8 sew holes, 30.6 × 40.6 mm ring window, 1.6 mm locating rim to Z 4.5, 2 end posts with a 9.8 × 2.05 mm window each; 3,292 mm³ / 4.2 g | Ø69.0 × 2.0 mm flange, 12× Ø2.8 sew holes on R31.7, 2 scalloped grip tabs, Ø47.0 mm open bore, v17 helical lugs, hard stops, detent beads and centring pads; 5,646 mm³ / 7.2 g |
| Cap | 38.2 × 48.2 mm body, wire ears to ±28 mm, 16.75 mm tall; 13,917 mm³ / 17.7 g | Ø60.0 mm drum, 16.75 mm tall; 25,387 mm³ / 32.2 g |
| On / off | Press down until both ends click / squeeze both ends about 0.3 mm and lift | Drop on, twist 48° CW / 48° CCW and lift, as on the small pods |
| Print | Base right side up, cap upside down; no supports | Same |

## Shared design

- **The unit:**
  - VibraForge `Mechanical_Design/Vibration_Unit_VCA` `Enclosure.stl` and `Cap.stl`.
  - The VCA ring, with 0.4 mm retaining lips on its short edges so the actuator can't pop out of the open end (`reference/`).
- **Ring position:** the ring face sits **1.0 mm below the flange bottom**, pressing into the shirt.
  - Set by the cap's ceiling: the unit's back cap sits 0.10 mm under it.
  - The ring passes through the base with 0.3 mm clearance on the snap and 0.39 mm on the twist. The base does not touch it.
- **Holding the unit:** four Ø0.9 grip ribs on the long pocket walls, 0.06 mm clear of the enclosure (v17 used 0.055 mm), keep the unit in the cap when the cap is lifted off.
- **Cables:**
  - The enclosure's JST windows on both long walls lead into open-bottom 8.0 mm plug bays.
  - The v17 45° dovetail wire channels are raised to the VCA port height, so the unchanged `pod_wire_plug.stl` (v17) locks the wires in both caps.
- **Orientation:**
  - Inset `→` arrow (−X input → +X output) on the cap top, and an inset input bar on the −X side.
  - −X orientation notch on the flange.
- **Allergy rule kept:** 100% PETG, no TPU, silicone or adhesive. The sew holes have a 0.6 mm chamfer below and a 0.6 mm fillet on top, and the flange edge a 0.7 mm fillet.
- **Pod frame:** X = wire axis, Y = the unit's long axis, Z = up from the shirt (Z 0 = flange bottom). From the VibraForge STL frame: `X = x − 11`, `Y = z − 16`, `Z = 6.6 − y`.

## A: snap details

- **Squeeze arms:** at each ±Y end a U-cut frees a 10 × 1.2 mm arm hanging 13.85 mm from the roof. Its 0.65 mm barb clicks into the base post's window (a bridge, printed without support).
  - Squeezing the arm face about 0.3 mm pulls the barb clear.
  - At release the arm sees about 0.8% strain.
- **Risk:** the arms bend across the print layers, which is PETG's weak direction, so they are the part most likely to fatigue over many wash cycles. Arm thickness and barb depth are constants at the top of `steps/10_snap_variant.py`.
- **Overhang:** each barb's catch face overhangs 0.65 mm when the cap prints upside down. This is the only overhang.

## B: twist details

- **Base opening:** the 30 × 40 mm ring has to turn inside the base, so the base has a Ø47.0 bore; the ring's bead corners reach R23.11.
- **Latch geometry:** rim R25.9, lugs R27.6, cap skirt R27.75–30.0.
  - Lugs, hooks, stops, detents and pads keep the v17 profiles and angles (pitch 5.6 mm, 48° twist).
  - The latch was built by `_sweep_helical_arc_lug` and `_revolve_sector_on_plane`, copied from `../steps/29_...py`.
- **Weight:** the drum is solid around the rectangular pocket, which is why it is nearly twice the snap cap's mass. Lightening pockets opening downward could take some of it out.

## Checks (`steps/90_check.py`, against the real meshes)

- **Unit vs. parts:** 29,159 unit surface points (vertices and triangle centres). None falls inside any part, including the twist base with the unit turned 0°, 12°, 24°, 36° and 48°.
- **Snap:** cap vs. base overlap when assembled is 0 mm³.
- **Twist:** cap vs. base overlap is 0 mm³ locked and 0 mm³ just dropped on (45–48°). From 6° to 42°, only the detent beads overlap (about 0.6 mm³), riding 0.25 mm under the hooks as on the small pods.
- **Closest gaps:** 0.10 mm at the ceiling, 0.16 mm at the pocket walls.
- **STLs:** exported volumes match the solids within 0.06%.

## Measured, chosen, unknown

- **Measured from the STLs:**
  - Ring bead: 30.0 × 40.0 mm, corner R ≈ 4.75, reaching R23.11; Z −1.0..2.4.
  - Enclosure body: 26.38 × 36.38 mm.
  - Back cap: 27.08 × 37.08 mm.
  - JST windows: Y −5.65..1.05, Z 10.1..13.9.
  - Short-wall slot: X ±2.15 at +Y.
- **Chosen:**
  - 1.0 mm ring protrusion.
  - Plug bays sized like v17 (8.0 mm wide, 6.3 mm beyond the enclosure wall).
- **Unknown, to test with prints:**
  - Whether 1.0 mm is the right protrusion for the VCA.
  - Grip-rib friction.
  - Snap arm life.
  - The plug length at the VCA board's side connectors.
  - What the enclosure's +Y short-wall slot is for (the pocket leaves 1 mm of relief there).

## Files and running

- `versions/vca_pod_v1.f3d`: the whole design, including the reference unit as mesh bodies (export the ring from there if you need its STL).
- `steps/`: the build, numbered. `_common.py` holds the shared numbers and the helpers copied from v17.
- `reference/`: the meshes steps 05 and 90 read (STLs are gitignored; see `reference/README.md`).
- `tools/fusion_run.ps1`: a PowerShell version of `run.py` for Windows without Python. It uses the repo's `prelude.py`.

From the repo root:

```
python run.py vibraforge-cases/vca-pod/steps/10_snap_variant.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/20_twist_variant.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/05_reference_unit.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/90_check.py --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/95_export.py --doc vca_pod --project vibraforge-cases/vca-pod --set label=v2
```

Exports go to `stl/` (bases right side up, caps upside down) and `versions/`, both under `vca-pod/`.
