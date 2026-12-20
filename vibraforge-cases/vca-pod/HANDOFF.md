# Handoff: VCA (big-motor) shirt pods

**Status:** v2 (2026-12-20). Two fixes after the first prints of v1:
- The arrow on the cap pointed the wrong way. It is reversed, with the input bar and the base notch.
- The snap barbs were too small to hook into the post windows. They are now twice as deep.

v2 hasn't been printed yet.

**What to reprint:**

| Variant | Reprint | Why |
|---|---|---|
| Snap | Cap **and** base | The base now has a gap in its rim for the arm to flex into. A v2 cap's arm jams on a v1 base's rim. |
| Twist | Cap only | The v1 twist base is the v2 base turned 180°; only the notch moved. Its notch now marks the output side. |

**Goal:** bring the large VibraForge VCA vibration unit in line with the final small round pods (`../` v15–v17). A PETG ring is sewn to the outside of the base-layer shirt, and a cap holds the unit with its cables still plugged in. The cap comes off for washing.

There are two latch options to compare:
- **A, snap:** press on, squeeze to release.
- **B, twist:** the small pods' helical twist-lock, scaled up.

| A: snap | B: twist |
|---|---|
| ![snap](images/snap_assembled.jpg) | ![twist](images/twist_assembled.jpg) |
| ![snap cap from below](images/snap_cap_with_unit_below.jpg) | ![twist cap from below](images/twist_cap_below.jpg) |
| ![snap latch close-up](images/snap_latch.jpg) | |

| | A: snap (`steps/10_snap_variant.py`) | B: twist (`steps/20_twist_variant.py`) |
|---|---|---|
| Sewn base | 47.2 × 57.2 × 2.0 mm flange, 12× Ø2.8 sew holes, 30.6 × 40.6 mm ring window, 1.6 mm locating rim to Z 4.5 with a 12.6 mm gap inside each post, 2 end posts with a 9.8 × 2.05 mm window each; 3,194 mm³ / 4.1 g | Ø69.0 × 2.0 mm flange, 12× Ø2.8 sew holes on R31.7, 2 scalloped grip tabs, Ø47.0 mm open bore, v17 helical lugs, hard stops, detent beads and centring pads; 5,646 mm³ / 7.2 g |
| Cap | 38.2 × 48.2 mm body, wire ears to ±28 mm, barbs to ±25.4 mm, 16.75 mm tall; 13,928 mm³ / 17.7 g | Ø60.0 mm drum, 16.75 mm tall; 25,387 mm³ / 32.2 g |
| On / off | Press down until both ends click / squeeze both arms about 0.65 mm, just above the posts, and lift | Drop on, twist 48° CW / 48° CCW and lift, as on the small pods |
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
- **Orientation:** the VCA's input is on **+X** (`INPUT_SIDE` in `steps/_common.py`), the opposite side from the small pods. v1 copied the small pods' −X; the first prints showed the arrow backwards.
  - The inset arrow on the cap top points from the input (+X) to the output (−X).
  - An inset input bar sits on the +X ear.
  - The base has a notch on the +X flange edge: line it up with the input bar.
- **Allergy rule kept:** 100% PETG, no TPU, silicone or adhesive. The sew holes have a 0.6 mm chamfer below and a 0.6 mm fillet on top, and the flange edge a 0.7 mm fillet.
- **Pod frame:** X = wire axis, Y = the unit's long axis, Z = up from the shirt (Z 0 = flange bottom). From the VibraForge STL frame: `X = x − 11`, `Y = z − 16`, `Z = 6.6 − y`.

## A: snap details

- **Squeeze arms:** at each ±Y end a U-cut frees a 10 × 1.2 mm arm hanging 13.85 mm from the roof. Its barb clicks into the base post's window (a bridge, printed without support).
- **Barb (v2):** 1.3 mm deep (`BARB_DEPTH`), so it reaches 1.08 mm past the post's inner face (measured from the solids).
  - v1's 0.65 mm barb reached only 0.45 mm past it, because the arm stands 0.2 mm inside the post. That was too little to hold once printed.
- **Bending:** going on and off, the arm bends in 1.08 mm at the barb and 1.33 mm at its end.
  - Outer-fibre strain is about 1.4% (estimate, simple cantilever; v1 was about 0.6%).
  - Pressing about 0.65 mm just above the post releases it.
- **Rim gap (v2):** bent in, the arm reaches |Y| 21.57, past the rim's outer face at 21.9. So the base rim has a 12.6 mm gap inside each post (`RIM_GAP_HX`). The rim stays at the corners and along the sides, which still locate the cap.
- **Risk:** the arms bend across the print layers, which is PETG's weak direction, and v2 bends them more than twice as far as v1. They are the part most likely to crack over many wash cycles. If they do:
  - try a 1.0 mm `BARB_DEPTH`, which hooks 0.8 mm and gives about 1.0% strain;
  - or a thinner arm, which is weaker but bends more easily.
- **Overhang:** each barb's catch face overhangs 1.3 mm when the cap prints upside down. It is the only overhang; it printed at 0.65 mm in v1.

## B: twist details

- **Base opening:** the 30 × 40 mm ring has to turn inside the base, so the base has a Ø47.0 bore; the ring's bead corners reach R23.11.
- **Latch geometry:** rim R25.9, lugs R27.6, cap skirt R27.75–30.0.
  - Lugs, hooks, stops, detents and pads keep the v17 profiles and angles (pitch 5.6 mm, 48° twist).
  - The latch was built by `_sweep_helical_arc_lug` and `_revolve_sector_on_plane`, copied from `../steps/29_...py`.
- **Weight:** the drum is solid around the rectangular pocket, which is why it is nearly twice the snap cap's mass. Lightening pockets opening downward could take some of it out.

## Checks (`steps/90_check.py`, against the real meshes)

- **Unit vs. parts:** 29,159 unit surface points (vertices and triangle centres). None falls inside any part, including the twist base with the unit turned 0°, 12°, 24°, 36° and 48°.
- **Snap:**
  - Cap vs. base overlap when assembled is 0 mm³.
  - The barbs hook 1.08 mm into the posts.
  - The arm's whole path while bent in (Y 21.47–22.90, Z 2.2–6.6) vs. the base is 0 mm³.
- **Twist base vs. itself turned 180°:** 5.8 mm³ differ, which is the notch alone. That is why the v1 twist base needs no reprint.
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
- **Found in the first prints (v1):** the arrow pointed the wrong way, and the 0.65 mm barbs were too small to hook into the post windows.
- **Unknown, to test with prints:**
  - Whether 1.0 mm is the right protrusion for the VCA.
  - Grip-rib friction.
  - Whether the 1.3 mm barb holds without cracking the arm.
  - How well the 1.3 mm catch-face overhang prints.
  - The plug length at the VCA board's side connectors.
  - What the enclosure's +Y short-wall slot is for (the pocket leaves 1 mm of relief there).

## Files and running

- `versions/vca_pod_v2.f3d`: the whole design, including the reference unit as mesh bodies (export the ring from there if you need its STL). `vca_pod_v1.f3d` is the first version.
- `steps/`: the build, numbered. `_common.py` holds the shared numbers and the helpers copied from v17.
- `reference/`: the meshes steps 05 and 90 read (STLs are gitignored; see `reference/README.md`).
- `tools/fusion_run.ps1`: a PowerShell version of `run.py` for Windows without Python. It uses the repo's `prelude.py`.

From the repo root:

```
python run.py vibraforge-cases/vca-pod/steps/10_snap_variant.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/20_twist_variant.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/05_reference_unit.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/90_check.py --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/95_export.py --doc vca_pod --project vibraforge-cases/vca-pod --set label=v3
```

Exports go to `stl/vca_*_v3.stl` (bases right side up, caps upside down) and `versions/vca_pod_v3.f3d`, both under `vca-pod/`.
