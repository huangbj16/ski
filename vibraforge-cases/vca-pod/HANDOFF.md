# Handoff: VCA (big-motor) shirt pods

**Status:** v4 (2026-12-21). v3 was printed and both variants work. Two fixes:
- **The unit pocket was a bit long.** It is 0.5 mm shorter (36.9 mm), and its width is unchanged. The top 1.2 mm keeps v3's 37.4 mm, because the back cap's plate is 37.08 mm long. This applies to both caps.
- **The unit could not leave the twist base with its ring on.** v3's rim stepped in on a cone to R21.62, over the ring's corners (R23.11). The rim's inner face now rises straight from the flange bore (R23.36). With the base sewn on, the cap comes off with the unit and its ring in it. The latch keeps its shape at a 1.74 mm larger radius: cap Ø52.4 → Ø55.9, flange Ø61.4 → Ø64.9.

v4 hasn't been printed yet.

**v3** (same day): three fixes after printing v2, then two changes after printing the v3 test coupons:
- **The caps were 1.7 mm too tall.** The back cap (`Cap.stl`) is exported 1.7 mm above where it sits once pushed into the enclosure, and v1/v2 built the caps around it as exported. Both caps are now 1.7 mm lower (top at Z 17.2).
- **The twist lock was loose in every direction** (up/down, sideways, and a little in rotation). It now seats on a 45° cone, the hooks wedge it down onto that cone, and the hooks lock 0.1 mm from a hard stop on one side and a detent on the other.
- **The round variant was much bigger than the unit.** The cap became Ø52.4 mm (v2: Ø60.0) and the base flange Ø61.4 mm (v2: Ø69.0). v4 gave back 3.5 mm of that so the unit can lift out.
- **Preload 0.3 mm:** the coupon with 4 dots (`TW_DELTA` 0.3) fitted best, so the full twist cap now uses it (the first v3 export used 0.1).
- **Open arrow over the status LED:** the whole arrow is cut through the cap's roof, so the board's LED shows through it. The arrow is still centred left-right (X), but sits 5.4 mm toward +Y, on the LED's line. The LED is under the junction of shaft and head. This is on both caps.


**What to print:**

| Variant | Print | Why |
|---|---|---|
| Twist | Base **and** cap | Straight rim so the unit lifts out, shorter pocket; same latch and preload (0.3) at a larger radius |
| Snap | Cap only | Shorter pocket. The snap base is unchanged since v2 |
| Twist coupons | Not needed | 0.3 was chosen with the v3 coupons. `steps/25` still builds them, at the v4 radius |

The four v4 parts are committed in `stl/`: `vca_snap_base_v4.stl`, `vca_snap_cap_v4.stl`, `vca_twist_base_v4.stl` and `vca_twist_cap_v4.stl`. The repo ignores `*.stl`, so they were added with `git add -f`.
- Bases are right side up and caps upside down, as they print.
- Starting fresh, print all four. Each pod also needs two v17 `pod_wire_plug.stl`, one per cable (`../steps/30_export_v17_wire_plug_stl.py`).

**Goal:** bring the large VibraForge VCA vibration unit in line with the final small round pods (`../` v15–v17). A PETG ring is sewn to the outside of the base-layer shirt, and a cap holds the unit with its cables still plugged in. The cap comes off for washing.

There are two latch options to compare:
- **A, snap:** press on, squeeze to release.
- **B, twist:** the small pods' helical twist-lock, scaled up.

| A: snap | B: twist |
|---|---|
| ![snap](images/snap_assembled.jpg) | ![twist](images/twist_assembled.jpg) |
| ![snap cap from below](images/snap_cap_with_unit_below.jpg) | ![twist cap from below](images/twist_cap_below.jpg) |
| ![snap latch close-up](images/snap_latch.jpg) | ![twist base joint](images/twist_base_joint.jpg) |
| ![snap cap from above, LED in green](images/snap_led_window.jpg) | ![twist cap from above, LED in green](images/twist_led_window.jpg) |

| | A: snap (`steps/10_snap_variant.py`) | B: twist (`steps/20_twist_variant.py`) |
|---|---|---|
| Sewn base | 47.2 × 57.2 × 2.0 mm flange, 12× Ø2.8 sew holes, 30.6 × 40.6 mm ring window, 1.6 mm locating rim to Z 4.5 with a 12.6 mm gap inside each post, 2 end posts with a 9.8 × 2.05 mm window each; 3,194 mm³ / 4.1 g | Ø64.9 × 2.0 mm flange, 12× Ø2.8 sew holes on R29.7, 2 scalloped grip tabs, Ø46.7 mm bore rising straight into a 1.6 mm rim to Z 7.2, 45° cone foot outside it, helical lugs, hard stops, detent pins and centring pads; 5,144 mm³ / 6.5 g |
| Cap | 38.2 × 48.2 mm body, wire ears to ±28 mm, barbs to ±25.4 mm, 15.05 mm tall; 12,302 mm³ / 15.6 g | Ø55.9 mm drum with the wire channels in it, 15.0 mm tall; 16,154 mm³ / 20.5 g (v3: Ø52.4, 16.9 g; v2: Ø60.0, 32.2 g) |
| On / off | Press down until both ends click / squeeze both arms about 0.65 mm, just above the posts, and lift | Drop on, twist 48° CW (it gets stiff over the last 20° or so, then clicks) / 48° CCW and lift: the unit comes off in the cap |
| Print | Base right side up, cap upside down; no supports | Same |

## Shared design

- **The unit:**
  - VibraForge `Mechanical_Design/Vibration_Unit_VCA` `Enclosure.stl` and `Cap.stl`.
  - The VCA ring, with 0.4 mm retaining lips on its short edges so the actuator can't pop out of the open end (`reference/`).
  - **The back cap is pushed in (v3):** `Cap.stl` is a 1.0 mm plate on a 2.0 mm plug. As exported, the plate sits 1.7 mm above the enclosure's top edge; pushed in, it rests on it (`BACK_PUSH` in `steps/_common.py`). Steps 05 and 90 move the back cap mesh down 1.7 mm.
- **Ring position:** the ring face sits **1.0 mm below the flange bottom**, pressing into the shirt.
  - Set by the cap's ceiling (Z 15.0): the pushed-in back cap sits 0.10 mm under it.
  - The ring passes through the base with 0.3 mm clearance on the snap and 0.25 mm on the twist (its bead corners turn in the bore). The base does not touch it.
- **Holding the unit:** four Ø0.9 grip ribs on the long pocket walls, 0.06 mm clear of the enclosure (v17 used 0.055 mm), keep the unit in the cap when the cap is lifted off.
- **Pocket (v4):** 27.4 × 36.9 mm (`POCKET_W`, `POCKET_L`).
  - Along the unit's length it leaves 0.26 mm at each end of the enclosure body (v3: 0.51). Across, 0.51 mm per side, and the ribs take that up.
  - From Z 13.8 to the ceiling it keeps v3's 37.4 mm (`POCKET_L_TOP`), 0.16 mm per end around the back cap's 37.08 mm plate. A pocket 36.9 mm all the way up would be 0.18 mm too short for the plate.
- **Cables:**
  - The enclosure's JST windows on both long walls lead into open-bottom 8.0 mm plug bays.
  - The v17 45° dovetail wire channels are raised to the VCA port height, so the unchanged `pod_wire_plug.stl` (v17) locks the wires in both caps.
- **Orientation:** the VCA's input is on **+X** (`INPUT_SIDE` in `steps/_common.py`), the opposite side from the small pods. v1 copied the small pods' −X; the first prints showed the arrow backwards.
  - The inset arrow on the cap top points from the input (+X) to the output (−X).
  - **v3:** the whole arrow (8.5 × 3.4 mm shaft, 7.0 × 8.6 mm head) is a window through the 2.2 mm roof (`top_marks`).
    - It spans X −7.75..+7.75, centred left-right as before, but its centre line moved from Y 0 to Y +5.44, the LED's line (`arrow_origin`).
    - The LED (X +0.38) sits under the junction of shaft and head.
    - The input bar is still a 1.0 mm inset.
  - An inset input bar sits on the +X ear.
  - The base has a notch on the +X flange edge: line it up with the input bar.
- **Status LED (v3):** the VCA board's one RGB NeoPixel (5050, U3) faces up, about 2.5 mm under the back cap's 1.0 mm plate.
  - From `Board_VCA_CPL.csv` in the VibraForge repo, with the board turned so its RX (input) connector is on +X, as `INPUT_SIDE` says. The other way round it would not fit past the enclosure's corner posts.
  - That puts the LED at X +0.38, Y +5.44 (`LED_X`, `LED_Y`). This is inferred from the files, not measured on a unit.
  - The back cap has no hole there, so the LED shows through its 1.0 mm plate: a light or translucent back cap shows it best.
- **Allergy rule kept:** 100% PETG, no TPU, silicone or adhesive. The sew holes have a 0.6 mm chamfer below and a 0.6 mm fillet on top, and the flange edge a 0.7 mm fillet.
- **Pod frame:** X = wire axis, Y = the unit's long axis, Z = up from the shirt (Z 0 = flange bottom). From the VibraForge STL frame: `X = x − 11`, `Y = z − 16`, `Z = 6.6 − y` (back cap: 1.7 lower).

## A: snap details

- **Squeeze arms:** at each ±Y end a U-cut frees a 10 × 1.2 mm arm hanging from Z 15.5 (`SNAP_ARM_ROOT`, 1.7 mm under the top) down to Z 2.15. Its barb clicks into the base post's window (a bridge, printed without support).
- **Barb (v2):** 1.3 mm deep (`BARB_DEPTH`), so it reaches 1.08 mm past the post's inner face (measured from the solids).
  - v1's 0.65 mm barb reached only 0.45 mm past it, because the arm stands 0.2 mm inside the post. That was too little to hold once printed.
- **Bending:** going on and off, the arm bends in 1.08 mm at the barb and 1.34 mm at its end.
  - Outer-fibre strain is about 1.5% (estimate, simple cantilever; v2 1.4% with its 0.5 mm longer arm, v1 about 0.6%).
  - Pressing about 0.65 mm just above the post releases it.
- **Rim gap (v2):** bent in, the arm reaches |Y| 21.46, past the rim's outer face at 21.9. So the base rim has a 12.6 mm gap inside each post (`RIM_GAP_HX`). The rim stays at the corners and along the sides, which still locate the cap.
- **Risk:** the arms bend across the print layers, which is PETG's weak direction. They are the part most likely to crack over many wash cycles. If they do:
  - try a 1.0 mm `BARB_DEPTH`, which hooks 0.8 mm and gives about 1.1% strain;
  - or a thinner arm, which is weaker but bends more easily.
- **Overhang:** each barb's catch face overhangs 1.3 mm when the cap prints upside down. It is the only overhang.

## B: twist details

| Section through the joint, at lock (blue base, orange cap) | Whole pod, cut through Y |
|---|---|
| ![joint section](images/twist_joint_section.jpg) | ![section](images/twist_section.jpg) |

The joint's numbers and builders are in `steps/_common.py` (the `TW_*` block, `twist_base_joint`, `twist_cap_skirt`), shared by the full parts and the coupons.

- **Why v2 was loose:**
  - Its skirt hung 0.15 mm over the flange, so the cap could drop 0.15 mm.
  - It could also slide 0.15 mm sideways (radial clearance).
  - The hooks had 4.3° (about 2 mm) between the hard stop and the detent.
- **v3 holds it in Z, X and Y:**
  - The skirt's 45° inner chamfer sits on a 45° cone round the foot of the base rim. The cone centres the cap and sets its height.
  - The hooks are raised `TW_DELTA` (0.3 mm, from the coupons) into the lugs. Hooks and lugs share the 5.6 mm pitch, so the gap closes like a screw thread, 0.016 mm per degree.
  - Over the last 64 × `TW_DELTA` degrees of the twist (about 19° for 0.3), the lugs pull the cap down onto the cone, and the hooks, lugs, skirt and rim flex slightly.
  - The 45° hook/lug faces also centre the cap.
- **v3 holds it in rotation:** at lock each hook sits 0.10 mm from a hard stop and 0.11 mm from a round detent pin.
  - The pin is an R0.8 vertical pin reaching 0.25 mm into the hooks' path, just past the shortened lug end (lugs 68–108°, v2 68–110°).
  - Unlocking, the hook's end rides over the pin's round flank (the skirt flexes out 0.25 mm).
  - Total free turn is 0.22 mm, against v2's 4.3°, and the preload's friction holds it.
- **Size, and taking the unit out (v4):** the ring stays on the unit, and with the base sewn on, the cap comes off with the unit in it.
  - So the ring's bead (corners R23.11) has to pass up through the rim. The rim's inner face is the flange bore, R23.36, straight up to Z 7.2 (`TW_R_RI = TW_R_BORE`).
  - v3 stepped the rim in on a 45° cone to R21.62, just over the enclosure (R21.31). That made the pod 3.5 mm smaller, but the ring could only turn under the rim, not come out.
  - Rim R23.36–24.96, lugs to R26.16, skirt R26.36–27.96 (1.6 mm, as the rim). Cap Ø55.9 (v3 Ø52.4, v2 Ø60.0), flange Ø64.9 (v3 Ø61.4, v2 Ø69.0).
  - The drum is now big enough to carry the wire channels, so v3's ears are gone.
    - The plug face is where the drum meets the channel edge, X ±27.39 (v2's rule).
    - The plug bays reach 7.3 mm past the enclosure wall (v3 6.4, v17 6.3).
    - With a smaller drum, `steps/20` adds ears again so the plug face reaches at least X 26.5 (`TC_EARS`).
- **Radial clearances** are 0.2 mm (`TW_CR`), hook to rim and skirt to lugs/pads. They only have to clear; the cones do the centring.
- **Print:** the lug undersides are 45° overhangs on the base (right side up), and v4 has no inner cone; the hooks' top faces are 45° overhangs in the upside-down cap. No supports.
- **Known modelling error:** the helical sweeps (as in v17) drift about ±0.01 mm in height along a hook. The measured preload is 0.29 / 0.28 / 0.27 mm at the start, middle and end of each hook for `TW_DELTA` 0.3. That is below print accuracy.

### Twist-lock test coupons (`steps/25_twist_coupons.py`)

![coupons](images/coupons_all.jpg)

- **What they are:** only the joint, cut from the same code as the full parts.
  - Base ring: the cone foot, rim, lugs, stops, detents and pads on a 1.2 mm ring with two grip tabs; 3.1 g (v4 radius: 4.0 g).
  - Four cap rings: the skirt with its chamfer, hooks and wire drop slots, under a 2.0 mm top ring; 3.3 g each (v4: 4.1 g).
- **The four caps:**

  | Dots on top | `TW_DELTA` | Measured hook-to-lug at lock (middle) |
  |---|---|---|
  | 1 | 0.00 mm | +0.02 mm (a hair loose) |
  | 2 | 0.10 mm | −0.08 mm preload |
  | 3 | 0.20 mm | −0.18 mm |
  | 4 | 0.30 mm | −0.28 mm |

- **Result (2026-12-21, v3 coupons):** coupon 4 (0.3 mm) fitted best, and the full cap uses it. Its skirt and hooks are the same solid as that coupon's (v4: 1,211.05 mm³, all in common).
  - v4 keeps the joint's section and moves it out 1.74 mm. The hooks and lugs are the same, but the arcs are 7% longer, so it should feel about the same.
  - Above the skirt, the full cap is a solid drum, stiffer than the coupon's 2 mm ring, and the full base's flange is thicker than the coupon's. So the full pod may feel a little tighter than the coupon did.
  - If it is too tight, rebuild with `--set twist_delta=0.2`.
- **How to test:** print the base right side up and the caps upside down, at the settings you will use for the real parts. Try each cap.
  - It should drop on freely, get stiff over the last few degrees, click past the detents, and then not move at all.
  - Too loose: try the next cap up. Won't reach the click, or too hard to turn: the next cap down.
- **Then:** rebuild the full twist cap with that value, e.g. `--set twist_delta=0.2` on steps 20, 90, 95 (the default is now 0.3). Step 90 checks the coupon base joint equals the full base's (v4: 1,805.42 mm³ in common), and the matching coupon cap's skirt the full cap's (1,211.05 mm³).
- **Between steps:** the steps are 0.1 mm. In-between values (for example `--set coupon_deltas=0.15,0.25`) can be made the same way.

## Checks (`steps/90_check.py`, against the real meshes)

- **Unit vs. parts:** 29,159 unit surface points (vertices and triangle centres). None falls inside any part, including the twist base with the unit turned 0°, 12°, 24°, 36° and 48°.
- **Snap:**
  - Cap vs. base overlap when assembled is 0 mm³.
  - The barbs hook 1.08 mm into the posts.
  - The arm's whole path while bent in (Y 21.46–22.90, Z 2.2–6.6) vs. the base is 0 mm³.
- **Taking the unit out (v4):** the whole unit, ring included, is lifted straight up out of each base in 0.25 mm steps. For the twist base it is first turned to the unlock angle (48°).
  - No unit point falls inside either base on the way.
  - The same test on the v3 twist base fails: the ring jams after 1.75 mm of lift.
- **Twist base vs. itself turned 180°:** 5.8 mm³ differ, which is the notch alone.
- **Twist fit, measured by walking through the solids** (full cap and every coupon):
  - Seat: cap chamfer on the base cone at 45°, 135°, 225° and 315° (within the 0.01 mm probe step).
  - Hook to lug: as in the coupon table.
  - Hook leading end over the cone: 0.23 mm + `TW_DELTA`.
  - Hard stop 0.104 mm, detent 0.113 mm. Radial: hook to rim 0.205 mm, skirt to pad 0.210 mm.
- **Twist overlap through the turn** (full cap, `TW_DELTA` 0.3; the same as coupon 4):
  - 9.6 mm³ at lock: the preload, 4.4 at 8°, 0.8 at 16°, gone by 24°.
  - About 0.25 mm³ from there to 40°: the detent pins riding under the hooks.
  - 0 from 44° to 48°, so the cap drops on and lifts off freely.
  - Turning 0.5° past lock adds the stop.
- **LED window (both caps):** the roof is open over the LED's centre. The clear circle round it has R1.70 (the shaft's half width), and 73% of the LED's 5 × 5 mm is under the opening.
- **Closest gaps:** 0.10 mm at the ceiling, 0.16 mm at the plate's ends, 0.26 mm at the body's ends.
- **STLs:** exported volumes match the solids within 0.06%.

## Measured, chosen, unknown

- **Measured from the STLs:**
  - Ring bead: 30.0 × 40.0 mm, corner R ≈ 4.75, reaching R23.11 at Z 0.2–0.6; under R22.4 above Z 1.7.
  - Enclosure body: 26.38 × 36.38 mm, corners reaching R21.31.
  - Back cap: 27.08 × 37.08 mm plate, 1.0 mm, on a 22.48 × 32.48 × 2.0 mm plug. Pushed in, its top is at Z 14.9.
  - JST windows: Y −5.65..1.05, Z 10.1..13.9.
  - Short-wall slot: X ±2.15 at +Y.
- **Chosen:**
  - 1.0 mm ring protrusion.
  - Plug bays 8.0 mm wide, reaching at least v17's 6.3 mm beyond the enclosure wall (twist 7.3, snap 7.9).
  - Twist: 1.6 mm rim and skirt, 1.2 mm lugs and hooks, 0.2 mm radial clearance, 0.1 mm rotary gaps.
  - `TW_DELTA` 0.3, from the printed coupons.
- **Found in prints:**
  - v1: the arrow pointed the wrong way, and the 0.65 mm barbs were too small to hook into the post windows.
  - v2: the twist lock was loose in all directions, the caps were 1.7 mm too tall (back cap not pushed in), and the round variant was too large.
  - v3 coupons: 0.3 mm preload fitted best.
  - v3: both variants work. The pocket was a bit long, and the unit could not come out of the twist base with its ring on.
- **Unknown, to test with prints:**
  - Whether the full twist pod at 0.3 feels like coupon 4 (it may be a little tighter).
  - Whether 0.26 mm per end is the right length clearance for the printed unit.
  - Whether the LED is bright enough through the back cap. Its position is inferred from the board files, not measured.
  - Whether the 1.6 mm twist skirt keeps its click after many cycles.
  - Whether 1.0 mm is the right protrusion for the VCA.
  - Grip-rib friction.
  - Whether the 1.3 mm barb holds without cracking the snap arm.
  - Whether the plug bays are long enough for the VCA's JST plugs and their wire bend (twist 7.3 mm, snap 7.9 mm).
  - What the enclosure's +Y short-wall slot is for (the pocket leaves 1 mm of relief there).

## Files and running

- `versions/vca_pod_v4.f3d`: the whole design, including the coupons and the reference unit as mesh bodies (export the ring from there if you need its STL). `vca_pod_v1.f3d` to `vca_pod_v3.f3d` are the earlier versions.
- Fusion cloud, project "VibraForge Organizer": v1 `20261220_vca_shirt_pod`, v2 `20261220_vca_shirt_pod_v2`, v3 `20261221_vca_shirt_pod_v3`. v4 is not saved there yet. Saves use `steps/96_save_cloud.py`.
- `stl/`: the v4 print files (committed). Other exports there stay ignored.
- `steps/`: the build, numbered. `_common.py` holds the shared numbers, the twist joint, and the helpers copied from v17.
- `reference/`: the meshes steps 05, 80 and 90 read (STLs are gitignored; see `reference/README.md`).
- `tools/fusion_run.ps1`: a PowerShell version of `run.py` for Windows without Python. It uses the repo's `prelude.py`.

From the repo root:

```
python run.py vibraforge-cases/vca-pod/steps/05_reference_unit.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/10_snap_variant.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/20_twist_variant.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/25_twist_coupons.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/90_check.py --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/80_render.py --write --doc vca_pod --project vibraforge-cases/vca-pod
python run.py vibraforge-cases/vca-pod/steps/95_export.py --doc vca_pod --project vibraforge-cases/vca-pod --set label=v5
```

Add `--set twist_delta=0.2` (for example) to steps 20, 90 and 95 to build the full twist cap with another preload. Exports go to `stl/vca_*_v5.stl` (bases right side up, caps upside down) and `versions/vca_pod_v5.f3d`, both under `vca-pod/`.
