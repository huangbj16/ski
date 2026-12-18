# Skier Shirt Mounting, Pre-Build & 10-Minute Transfer Guide

Modular, allergy-safe mounting plan for the **5 VibraForge `v15`/`v16` Pro Helical Garmin Twist Motor Armor Pods**, **sealed `v14` Control Unit (+ `v16` drop-in shims, Left Shoulder, Option B)**, and **Anker USB-C Power Bank** across three stages:
1. **Your test shirt** (this week's A/B rehearsal & tuning)
2. **Pre-bought skier shirt** (~10-minute transfer)
3. **Emergency replacement shirt** (night before / morning of, zero sewing machine or glue)

> **Allergy & Skin-Barrier Rule (Critical):** Treat all plastics, elastomers, and adhesives (PETG, TPU, silicone grip strips, KT-tape glue, iron-on adhesive) as potential allergens. **Everything mounts on the OUTSIDE of a snug long-sleeve base-layer shirt** using only plain cloth, woven/nylon Velcro (no silicone backing), and **304 stainless steel** pins/thread.

---

## 1. Materials & Cable Length Checklist

### Shopping List (Buy Now vs. Reuse What You Have)
**Already owned / free at home:**
- [x] **`20 mm` non-elastic Velcro bands** *(already purchased — use for the 3 armbands, and trim scrap strips lengthwise to `~10 mm` for sleeve wire-guide tabs & slider stop collars!)*
- [x] **Old 100% cotton T-shirt / jersey scraps** (for sewing the Left-Shoulder CU pouch & hip power-bank pouch)
- [x] **Spare 3D-printed `v14`/`v15`/`v16` PETG parts ([vibraforge-cases/stl/](../vibraforge-cases/stl/)):** `2×` `CU C-Clip` (`cu_c_clip.stl`) + `3×` `Pod Wire Plug` (`pod_wire_plug.stl`) + `1×` `CU Port Plug` (`cu_port_plug.stl`, `CN4`) + `2×` `CU Wire Clamp Shim` (`cu_wire_clamp_shim.stl`) + `1×` `CU Antenna Coax Saddle` (`cu_ant_coax_saddle.stl`) + `1×` spare `Pod Garmin Shirt Base` (`pod_garmin_shirt_base.stl`)

**Purchase now (allergy-safe — zero silicone grip strips, zero adhesives):**
- [ ] **`3/4" (20 mm)` soft woven / plush knit elastic** (`2–3 yards`, plain polyester/nylon/cotton, **NO silicone backing**) — for the Sliding Shoulder Yoke horizontal bar + tensioned shoulder tabs, optional `~5 cm` stretch splices in your non-elastic Velcro armbands, optional figure-8 shoulder loops, and waist belt
- [ ] **304 stainless steel locking safety pins** (`12–20` pack, `1.5–2"` diaper pins or kilt pins with locking clasps — verify **stainless steel**, not nickel-plated brass)
- [ ] **`3/4" (20 mm)` plain cotton twill tape** (`2–3 yards`, optional — nice & thin for Cloth-Winged Pods and shoulder tabs; you can also reuse your non-elastic Velcro bands)
- [ ] **Basic hand-sewing needle + heavy polyester/cotton thread** (if not already on hand)

**Check your electronics bin TODAY (longest shipping risk before Dec 21):**
- [ ] **`RA-1` (`CN3` → `right_arm`) long JST-SH 4-pin cable (`~70–80 cm` / `1 m`):** Standard STEMMA QT / Qwiic cables often max out at `500 mm`. If you don't have a `750–1000 mm` cable, order either a `1 m` Pin 1→1 JST-SH cable **or** `2×` `400–500 mm` cables + a tiny Qwiic/STEMMA QT dual-header coupler (or splice & heat-shrink two cables cleanly).
- [ ] **Other 4 JST-SH cables + 1–2 spares:** `CH-1` (`15–20 cm`), `CH-2` (`20 cm`), `LA-1` (`30–40 cm`), `LA-2` (`15–20 cm`).
- [ ] **Caliper-measured `USB-C` power cable length (`PWR`):** Must be **`≥ 50–60 cm` (`2–3 ft`)** to reach cleanly from the left shoulder down to the hip pouch or inner jacket pocket (coil any excess neatly at the power bank end).

### Cables to Verify & Label Ahead
> **Before plugging anything in ([README.md](../README.md)):**
> 1. Confirm every 4-pin JST-SH cable is **Pin 1→1 straight-through** (fold into a U with both plugs pointing the same way and silver crimp windows UP — both ends must read **Black – Red – Blue – Yellow** in the exact same order).
> 2. Confirm every pod's inset `→` arrow points **Input (`-X`) → Output (`+X`)**. Reversing input/output can short the driver board.

| Label | Chain / Port | Route (Left-Shoulder CU, `USB-C` Down) | Target Length | Pod Type |
|---|---|---|---|---|
| **`CH-1`** | `CN1` (`chain 0`) | Left-shoulder CU → `chest_left` (`addr 0`) | `~15–20 cm` | `Pod Mid` |
| **`CH-2`** | `CN1` (`chain 0`) | `chest_left` → `chest_right` (`addr 1`, U-loop slack) | `~20 cm` | `Pod End` |
| **`LA-1`** | `CN2` (`chain 1`) | Left-shoulder CU → `left_arm` (`addr 0`, elbow/upper forearm) | `~30–40 cm` | `Pod Mid` |
| **`LA-2`** | `CN2` (`chain 1`) | `left_arm` → `left_arm_2` (`addr 1`, lower forearm) | `~15–20 cm` | `Pod End` |
| **`RA-1`** | `CN3` (`chain 2`) | Left-shoulder CU → across upper chest → `right_arm` (`addr 0`) | **`~70–80 cm`** *(check!)* | `Pod End` |
| **`PWR`** | `USB-C` (`+Y`) | Left-shoulder CU (exiting straight down) → Power bank | `~50–60 cm` | Caliper-verified cord |

> **Check `RA-1` first!** Because the Control Unit sits on the **left shoulder**, `RA-1` (`CN3` → `right_arm`) is the longest run (`~70–80 cm` with shoulder & elbow flex slack). If your longest STEMMA QT/Qwiic cable is `30–50 cm`, prepare a longer `75–100 cm` cable or a 4-pin inline extension/coupler before testing.

---

## 2. Pre-Build Ahead at Home (100% Shirt-Independent)

Build all of these modular sub-assemblies **before** touching any shirt. You will prepare **both** high-chest mounting options so you can A/B test them back-to-back this week.

### A. Control Unit (`v14` + `v16` Shims, Option B — Left Shoulder) & `v15`/`v16` Garmin Pod Fit Check
> **Case Fit Note ([`vibraforge-cases/stl/`](../vibraforge-cases/stl/) — `v14` CU + `v15`/`v16` Garmin Pods & Shims, 11 zero-support STLs):**
> - **Motor Pods (`v15`/`v16` Helical Garmin Twist — `pod_garmin_shirt_base.stl`, `pod_garmin_mid_cap.stl`, `pod_garmin_end_cap.stl`, `pod_wire_plug.stl`):** Wrap *around* your complete original assembled round pucks (`Ø 20.33 × 13.9 mm`). Drop the plugged-in puck straight into the cap's `8.0 mm` plug bay, slide a captive `45°` dovetail `Pod Wire Plug` into each ear to pin the 4 JST-SH wires, and twist `48°` clockwise onto any `Pod Garmin Shirt Base` (`8×` chafe-free `Ø 2.8 mm` sew/pin holes, `2×` scalloped `+Y/-Y` ergonomic pinch-grip tabs for effortless counter-hold when untwisting, and `1.50 mm` proud puck nose against the shirt; cap top has `120°` semicircular slits for `20–26 mm` woven Velcro/elastic straps at straight or diagonal angles).
> - **Control Unit (`v14` shells + `v16` drop-in shims — `cu_bottom_shell.stl`, `cu_top_lid.stl`, `cu_boot_plunger.stl`, `cu_port_plug.stl`, `cu_c_clip.stl`, `cu_wire_clamp_shim.stl`, `cu_ant_coax_saddle.stl`):** **Replaces** any stock VibraForge plastic housing — remove the **bare Small Control Unit PCB (`36.30 × 32.85 mm`) + Seeed XIAO ESP32-S3** and drop the bare PCB directly onto `CU Bottom Shell`'s 3 support pads.

1. Clip the **external 2.4 GHz u.FL antenna** onto the XIAO ESP32-S3 before powering on. Seat the bare Control Unit PCB + XIAO + `CU Boot Plunger` + `CU Port Plug` (in unused **`CN4`**) + `3×` drop-in **`CU Wire Clamp Shim`s** (rib-side down over `CN1`–`CN3` wires) + **`CU Antenna Coax Saddle`** (over the u.FL coax in the high `-Y` window) into the `v14` PETG clamshell with `4×` `CU C-Clip`s, routing the USB-C power cord out the `+Y` top-right pass-through and the thin u.FL antenna coax straight out the high `-Y` `4.4 × 4.4 mm` exit window (sealed underneath by `CU Bottom Shell`'s vertical filler tab; tape/tuck the flat antenna inside the cloth shoulder pouch away from metal).
2. **Orientation on the skier's LEFT shoulder:**
   - Smooth `Z = 0` floor against the shirt/shoulder.
   - **Recessed `Ø 12.8 mm` `BOOT` finger dish & u.FL antenna facing UP/OUTWARD** (clear RF line-of-sight backward to the guide behind).
   - **`USB-C` pass-through (`+Y`) pointing STRAIGHT DOWN** the left front torso (zero 180° hairpin bend, natural drip loop, and `CN2` exits outer-left straight toward the left sleeve while `CN3` exits inner-right straight toward the chest/right sleeve!).
3. **Sew the Left-Shoulder CU Cloth Pouch:**
   - Fold a single layer of thin soft cotton/jersey around the closed `v14` CU (`~70 × 70 mm` pocket, leaving room alongside `-Y` for the flat FPC/bar u.FL antenna inside the cloth pouch), with open side cutouts for `CN1–CN3`, a bottom slot for the `USB-C` cord, and a simple fold-over top flap or Velcro tab so the CU cannot slip out.
   - Keep only **one thin cloth layer** over the front lid so the recessed `Ø 12.8 mm` `BOOT` finger dish stays unmistakably findable by touch.
   - Sew a **`20 mm` flat cloth belt-loop** (or `~12 cm` vertical cotton twill tab) onto the back of the pouch so it anchors onto the left shoulder seam.

### B. Power Bank Pouch (Choose A or B During Testing)
- **Option A — Warm Left-Hip Waist-Belt Pouch *(Recommended for cold + lodge breaks)*:**
  - Sew a snug cloth pouch for the Anker power bank with a top retention flap and a `25 mm` back belt loop.
  - Thread onto a soft `20 mm` woven elastic waist belt worn *outside* the base layer (under mid-layer/jacket) at the **left front hip** (straight drop from the left-shoulder CU's `USB-C` cord, off the sternum/ribs/spine, kept warm by body heat, reachable under the hem to double-press Anker Trickle-Charge every ~2 hours).
- **Option B — Left Inner Ski-Jacket Pocket *(Zero shirt weight)*:**
  - No pouch needed! Route the `USB-C` cord down from the left-shoulder CU and out to the skier's left inside jacket pocket. *(Just remember to unplug at the power bank before taking the jacket off.)*

### C. 3× Velcro Armbands & Sleeve Cable-Guide Tabs
1. Cut `3×` **`35–40 cm`** strips from your existing **`20 mm` non-elastic Velcro bands**.
   - *Optional elastic upgrade (recommended if forearm muscles feel tight when gripping ski poles):* Cut each armband cleanly on the side opposite the pod and sew in a **`~5 cm` stretch splice** of your `20 mm` soft woven elastic so the band flexes comfortably with forearm muscles while keeping constant inward contact.
2. Thread each band through the **`120°` semicircular top strap slits** of `left_arm` (`Pod Garmin Mid Cap`), `left_arm_2` (`Pod Garmin End Cap`), and `right_arm` (`Pod Garmin End Cap`), and twist-lock a `Pod Garmin Shirt Base` onto each cap. Verify the `1.50 mm` proud puck nose faces the shirt sleeve with **zero strap fabric underneath** and the inset `→` arrow points **down toward the wrist**.
3. Trim `6–8×` **`5 cm`** strips (cut lengthwise to `~10 mm` wide from leftover Velcro bands, or use cotton ribbon) for removable sleeve wire-guide loops.

### D. Pre-Build BOTH High-Chest Mount Options (For This Week's A/B Test)

#### Chest Option 1 — Sliding High-Chest Shoulder Yoke *(Tunable spacing, no ribcage strap)*
1. **Horizontal Slider Bar:** Cut **`24–26 cm`** of `20 mm` soft woven elastic.
2. **Two Vertical Shoulder Hanger Tabs:** Cut `2×` **`12 cm`** strips of `20 mm` cotton twill tape and sew one vertically onto each end of the horizontal elastic bar (forming a wide **`H`** / **`U`** yoke).
3. Attach the **Left-Shoulder CU Pouch** onto the **left vertical shoulder tab** (so the entire upper-torso rig lifts off as **one piece**!).
4. Thread `chest_left` (`Pod Mid`) and `chest_right` (`Pod End`) onto the horizontal `20 mm` elastic bar via their back slots:
   - **`chest_left` (`addr 0`):** Arrow **`↓`** (input at TOP from `CH-1`, output at BOTTOM into `CH-2`).
   - **`chest_right` (`addr 1`):** Arrow **`↑`** (input at BOTTOM from `CH-2`, sealed `+X` wall at TOP).
   - The `~20 cm` `CH-2` cable hangs in a gentle **accordion U-loop** underneath so you can slide both pods anywhere from **`8 cm` to `18 cm` apart** without unplugging or kinking!
5. Cut `2×` tiny **`4 cm`** pieces of `10–15 mm` Velcro ONE-WRAP to wrap around the elastic bar beside each pod as **slider stops** once you like the spacing.
6. Route `RA-1` (`CN3` → `right_arm`) neatly along the **back of the horizontal elastic bar** (held by 1–2 tiny Velcro wraps) so zero wire dangles across the chest.

#### Chest Option 2 — Direct-to-Shirt Helical Garmin Twist Rings *(Zero elastic bar across chest — `v15`/`v16` Recommended!)*
Because `v15`/`v16` Motor Pods separate into **`5×` identical ultra-flat `Pod Garmin Shirt Base` rings** (`42.75 × 52.00 × 5.64 mm`, `8×` chafe-free `Ø 2.8 mm` sewing/pinning holes, `2×` scalloped `+Y/-Y` pinch-grip tabs for effortless counter-hold, `1.50 mm` proud puck nose, zero wire slots) and **twist-off wired caps** (`48°` CCW unlock), you can mount `chest_left` and `chest_right` directly onto the outside of the snug base-layer shirt with **zero plastic inside the shirt**:
- **2a. Sewn Washable Shirt Rings *(cleanest permanent ski-day setup)*:** Hand-baste or stitch `Pod Garmin Shirt Base` rings onto the outside of the shirt (`-X` alignment notch facing the incoming cable). On wash day, twist the caps `48°` CCW and lift the entire wired motor harness off in seconds without unplugging any JST-SH cables!
- **2b. 304 Stainless Locking Safety Pins *(fast repositioning / emergency shirt)*:** Pin `2–3×` 304 stainless locking safety pins directly through the ring's `Ø 2.8 mm` flange holes onto the outside of the shirt.
- **2c. Cloth-Winged Backup:** Thread a `7 cm` strip of `20 mm` cotton twill tape/Velcro through the cap's `120°` semicircular top strap slits (with a `Pod Garmin Shirt Base` twisted on underneath) to pin through wider soft cloth wings.

---

## 3. This Week's Test-Shirt Dress Rehearsal (A/B Test Protocol)

Put on **your snug long-sleeve test shirt**, mount the system on the outside, and **put your actual mid-layer, ski jacket, and ski gloves on over it** before judging anything!

### A/B Test: Chest Option 1 (Sliding Yoke) vs. Chest Option 2 (Cloth-Winged Pods)
Test **Option 1** first (4 stainless locking pins: `2×` behind the left & right shoulder seams, `2×` at the outer front armhole/shoulder corners under mild elastic tension), then swap the 2 chest pods onto **Option 2** (4 pins directly on the upper front chest, keeping the CU pouch pinned on the left shoulder):

| Check | Option 1: Sliding Yoke | Option 2: Cloth-Winged Pods |
|---|---|---|
| **Haptic clarity (`RABBIT` & `SWIPE`)** | Slide from `10 cm` → `14 cm` → `18 cm` to find crispest left/right hop & sweep | Test same best spacing; check if shirt fabric alone holds pods snug enough |
| **Vertical position** | Shift top 2 shoulder pins `1–2 cm` forward/back to find ideal height below collarbones | Pin directly at ideal height |
| **Motion stability** | Shrug shoulders, reach overhead, mimic ski tuck & pole plants — do pods stay put once stop collars are wrapped? | Check if shirt wrinkles pull pods away from skin when bending forward |
| **Comfort under ski jacket** | Any pressure from the elastic bar or pins? | Any fabric pulling/tugging at the pin wings? |
| **Transfer speed** | 4 pins total (moves CU + both chest pods + right-arm bridge as 1 unit!) | 4 pins for chest pods + 2 pins for left-shoulder CU pouch |

### Full-System Fit, Contact & RF Checks (Do on Test Shirt!)
- [ ] **10-second "ski tuck" inward-contact test (decides if extra chest elastic is needed):** Crouch into a forward ski tuck (shoulders rolled forward, holding ski poles) and trigger `RABBIT` / `SWIPE`. Press gently on the chest pods with two fingers:
  - *No big jump in clarity:* Your snug shirt + yoke/wings already has enough contact — skip extra straps.
  - *Noticeably crisper when pressed:* Put your **mid-layer + ski jacket** on and re-test in a tuck. If it still feels faint, make the yoke's 2 shoulder tabs out of elastic and pin them slightly farther **behind the shoulder & armhole seams** (or add soft plush-elastic figure-8 shoulder loops threaded through the pods' back slots).
- [ ] **Armband flex check:** Grip ski poles hard and flex your forearms — if your non-elastic Velcro bands feel tight when flexing or loose when relaxed, sew in the `~5 cm` soft elastic stretch splice.
- [ ] **Left-shoulder CU comfort & `BOOT` reach:** Put on your ski jacket and pat your left shoulder with your right hand (bare and with a thinner glove). Can you feel the recessed `Ø 12.8 mm` `BOOT` finger dish and trigger a short press (5-motor sweep) and `1.5 s` hold + release (Sleep/Wake) reliably? Does the case sit cleanly under the jacket shoulder seam without pinching when you raise your left arm?
- [ ] **ESP-NOW range from BEHIND skier (`30–100 m`):** Confirm the XIAO's external u.FL antenna is attached. Have someone hold the M5StickS3 controller `30–100 m` **directly behind you** while you crouch in a forward ski tuck wearing your ski jacket (`t04_espnow_guide` or normal firmware). Confirm instant cues (`~3 ms` RTT) and zero false link-loss alarms (plus clean siren + 2 s buzz when walking past range).
- [ ] **Glove cuff & ski pole strap clearance:** Put on your ski gloves and pole straps. Confirm `left_arm_2` and `right_arm` sit **`6–8 cm` above the wrist bone** so glove gauntlets and Velcro wrist cinch straps never press on the pods or tug cables.
- [ ] **Arm wire slack (critical!):** Route `LA-1` and `RA-1` along the **front/inner shoulder crease → inner bicep → inner elbow → forearm** with a **`3–4 cm` gentle S-wave slack loop** at both the shoulder and elbow. Raise both arms straight overhead and swing poles hard — verify zero tension on any JST-SH plug!
- [ ] **Mark slack with tape flags:** Put a tiny piece of colored tape on `LA-1` and `RA-1` at the shoulder and elbow crease so transferring to the skier's shirt hits the exact slack immediately.
- [ ] **Anker Power Bank test:** Test **Hip Pouch** vs. **Inner Jacket Pocket** for comfort and 2-hour Trickle-Charge button reach, and verify whether your Anker stays awake at idle.

---

## 4. 10-Minute Transfer & Emergency "New Shirt" Assembly Card

### What to Pack in Your Ziploc "Shirt Kit"
- Pre-assembled harness (whichever chest mount won your A/B test, plus the 2 spare `7 cm` cloth-wing strips just in case)
- `12×` 304 stainless steel locking safety pins + needle & heavy thread + small scissors
- `6–8×` cloth Velcro sleeve wire-guide tabs + `2×` extra Velcro slider stops
- Spare `CU C-Clip` (`×2`), `Pod Wire Plug` (`×3`), `Pod Garmin Shirt Base` (`×1`), and `1–2` spare labeled JST-SH cables

### If You Need to Buy a Replacement Shirt Night-Before / Morning-Of
Look for:
- **Snug / fitted long-sleeve base layer** (lightweight or midweight merino wool, cotton-spandex, or athletic compression synthetic — **not** baggy!)
- **Crewneck or short quarter-zip** (avoid full front zippers that bulk up under wires)
- **Smooth, simple cuffs** (avoid bulky wrist zippers or thick gauntlet thumbholes that fight the lower forearm pods)

### 10-Minute Assembly Steps (Pre-Bought Shirt OR New Shirt)
1. **Lift off test shirt intact:** Unpin the `4–6` torso pins and `6` sleeve wire-guide tabs (no need to unplug any JST-SH cables!).
2. **Fit shirt on skier first** (check snugness across upper chest and forearms).
3. **Anchor the upper-torso rig (outside the shirt):**
   - Place the **Control Unit pouch on the left shoulder ridge** (`USB-C` pointing straight down, `BOOT` guard ring facing out/up).
   - Pin/tack the **Sliding Yoke** (4 locking pins: `2×` behind shoulder seams, `2×` at outer front armhole corners) **OR** pin/tack the **Cloth-Winged Pods** directly onto the high front chest (`~12–15 cm` apart) + `2` pins for the CU pouch.
   - *(Yoke only)* Slide `chest_left` and `chest_right` to the skier's preferred spacing and lock with the 2 tiny Velcro stop collars.
4. **Strap the 3 Velcro armbands** (`left_arm` just below left elbow, `left_arm_2` and `right_arm` **`6–8 cm` above the wrist bone** to clear glove cuffs & pole straps; all pod arrows pointing toward the wrist).
5. **Pin the 6 sleeve wire-guide tabs** along the inner shoulder, inner bicep, and forearm — have the skier reach overhead and bend elbows to verify the `3–4 cm` S-wave slack loops at both shoulders and elbows!
6. **Connect power bank:** Place the charged Anker in the **left-hip waist-belt pouch** (or **left inner jacket pocket**), plug in `USB-C`, and double-press for **Trickle-Charge mode (green LED)**.
7. **Run final pre-ski check:** Short-press **`BOOT`** on the left shoulder → confirm crisp **5-motor sweep** (`chest_left` → `chest_right` → `left_arm` → `left_arm_2` → `right_arm` + link double-tap) and have the skier practice one `1.5 s` Sleep/Wake hold blind.
