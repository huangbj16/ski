# Step 20: VCA pod, variant B "round twist-lock" (the small pods' v15-v17 Garmin twist, scaled), built at the
# twist origin. The joint itself (cone seat, helical lugs and hooks, stops, detents, pads) comes from _common.py,
# where the step-25 test coupons get the same code.
#   VCA Twist Base (sewn): Ø61.4 x 2.0 flange, 12x Ø2.8 sew holes on R27.9, input-side notch, 2 scalloped grip
#     tabs at +-Y, Ø46.7 bore the ring's bead turns in; above it a 45 deg cone foot and a 1.6 rim (R21.62..23.22,
#     top Z 7.2) with 2 helical lugs (68-108 / 248-288 deg), hard stops, round detent pins and centring pads.
#   VCA Twist Cap: Ø52.4 drum (v2: Ø60.0), skirt R24.62..26.22 with a 45 deg seat chamfer and 2 helical hooks
#     (70-108 / 250-288 deg at lock), unit pocket, plug bays, v17 dovetail wire channels in 2 small ears at +-X
#     (tip at X 26.5), wire drop slots, inset arrow.
#   Drop the cap on, twist 48 deg CW to lock (the hooks wedge down onto the seat over the last few degrees, then
#   click past the detents), 48 deg CCW to release. Base prints right side up, cap upside down, no supports.
# v3: tight in Z, XY and rotation (see the twist-lock notes in _common.py), 7.6 smaller, 1.7 lower.

TC_X_TIP_MIN = 26.5       # wire plug face at least here: plug bays end 6.4 past the enclosure wall (v17: 6.3)
TC_X_DRUM = math.sqrt(TW_R_OUT ** 2 - (PORT_YC - JST_W / 2.0 - 0.9) ** 2) - 0.1   # drum surface at the channel edge (v2)
TC_X_TIP = max(TC_X_TIP_MIN, TC_X_DRUM)
TC_EARS = TC_X_TIP > TC_X_DRUM + 1e-6    # v3 (drum R26.22) needed ears to reach 26.5; v4 (R27.96) does not
TC_EAR = dict(x0=20.0, hw=4.4, rc=1.5, z0=6.0)   # ears carry the channel past the drum (R26.22) to TC_X_TIP
TB_SEW_R, TB_SEW_N = TW_R_OUT + 1.7, 12          # holes clear outside the cap, as v17
TB_FLANGE_R = TB_SEW_R + 2.8
TB_TAB_RC, TB_TAB_W, TB_TAB_H, TB_TAB_T = TB_FLANGE_R + 1.4, 16.0, 6.4, 2.4


def build_twist_base(px, py):
    tag = 'twist base'
    c = new_comp('VCA Twist Base')
    xy = c.xYConstructionPlane

    sk = c.sketches.add(xy)
    sk.name = 'sk %s flange' % tag
    add_circle(sk, (px, py, 0.0), TB_FLANGE_R * 2.0)
    f = extrude(c, profile_by_area(sk), NEW, '%f mm' % FLANGE_T, (0, 0, 1), name='%s sewing flange' % tag)
    b = f.bodies.item(0)
    b.name = 'VCA Twist Base'
    sk.isLightBulbOn = False

    holes = []
    for i in range(TB_SEW_N):
        a = math.radians(15.0 + i * 360.0 / TB_SEW_N)
        holes.append((px + TB_SEW_R * math.cos(a), py + TB_SEW_R * math.sin(a)))
    sew_holes(c, b, holes, tag)
    orientation_notch(c, b, px + INPUT_SIDE * TB_FLANGE_R, py, tag)
    _add_chamfer(c, sew_hole_edges(b, 0.0), '0.6 mm', '%s sew hole bottom chamfer' % tag)
    _add_fillet(c, sew_hole_edges(b, FLANGE_T), '0.6 mm', '%s sew hole top fillet' % tag)
    _add_fillet(c, edges_where(b, lambda e, lo, hi: at_z(lo, hi, FLANGE_T) and is_round(e)
                               and e.geometry.radius / MM > TB_FLANGE_R - 1.0),
                '0.7 mm', '%s flange comfort fillet' % tag)

    for sy, lab in ((1.0, 'posY'), (-1.0, 'negY')):
        sk = c.sketches.add(xy)
        sk.name = 'sk %s grip tab %s' % (tag, lab)
        prof = _add_rounded_rect_xy(sk, px, py + sy * TB_TAB_RC, TB_TAB_W, TB_TAB_H, 2.8, 0.0)
        extrude(c, prof, JOIN, '%f mm' % TB_TAB_T, (0, 0, 1), participants=[b], name='%s grip tab %s' % (tag, lab))
        sk.isLightBulbOn = False
        sk = c.sketches.add(xy)
        sk.name = 'sk %s grip scallops %s' % (tag, lab)
        for ox in (-3.8, 0.0, 3.8):
            add_circle(sk, (px + ox, py + sy * (TB_TAB_RC + TB_TAB_H / 2.0 + 0.35), 0.0), 2.0)
        col = adsk.core.ObjectCollection.create()
        for p in sk.profiles:
            col.add(p)
        extrude(c, col, CUT, '3.0 mm', (0, 0, 1), participants=[b], name='%s grip scallops %s' % (tag, lab))
        sk.isLightBulbOn = False
    _add_fillet(c, edges_where(b, lambda e, lo, hi: at_z(lo, hi, TB_TAB_T)
                               and abs((lo[1] + hi[1]) / 2.0 - py) > TB_FLANGE_R - 2.0),
                '0.6 mm', '%s grip tab top fillet' % tag)

    sk = c.sketches.add(xy)
    sk.name = 'sk %s open bore' % tag
    add_circle(sk, (px, py, 0.0), TW_R_BORE * 2.0)
    extrude(c, profile_by_area(sk), CUT, '%f mm' % FLANGE_T, (0, 0, 1), participants=[b], name='%s open bore' % tag)
    sk.isLightBulbOn = False
    _add_chamfer(c, edges_where(b, lambda e, lo, hi: at_z(lo, hi, 0.0) and is_round(e)
                                and abs(e.geometry.radius / MM - TW_R_BORE) < 0.08),
                 '0.3 mm', '%s bore bottom chamfer' % tag)

    twist_base_joint(c, b, px, py, tag)
    return b


def build_twist_cap(px, py):
    tag = 'twist cap'
    c = new_comp('VCA Twist Cap')
    pl_b = zplane(c, TW_Z_SB, 'pl %s bottom' % tag)

    sk = c.sketches.add(pl_b)
    sk.name = 'sk %s drum' % tag
    add_circle(sk, (px, py, TW_Z_SB), TW_R_OUT * 2.0)
    f = extrude(c, profile_by_area(sk), NEW, '%f mm' % (Z_TOP - TW_Z_SB), (0, 0, 1), name='%s drum' % tag)
    b = f.bodies.item(0)
    b.name = 'VCA Twist Cap'
    sk.isLightBulbOn = False

    pl_e = zplane(c, TC_EAR['z0'], 'pl %s ear bot' % tag) if TC_EARS else None
    for lab, sx in ((('in', -1.0), ('out', 1.0)) if TC_EARS else ()):
        sk = c.sketches.add(pl_e)
        sk.name = 'sk %s wire ear %s' % (tag, lab)
        x0, x1 = px + sx * TC_EAR['x0'], px + sx * TC_X_TIP
        prof = _add_rounded_rect_xy(sk, (x0 + x1) / 2.0, py + PORT_YC, abs(x1 - x0), 2.0 * TC_EAR['hw'],
                                    TC_EAR['rc'], TC_EAR['z0'])
        extrude(c, prof, JOIN, '%f mm' % (Z_TOP - TC_EAR['z0']), (0, 0, 1), participants=[b],
                name='%s wire ear %s' % (tag, lab))
        sk.isLightBulbOn = False
    top_chamfer(c, b, tag)

    twist_cap_skirt(c, b, px, py, TW_DELTA, TW_Z_CAPFLOOR, tag)
    cap_pocket(c, b, px, py, TW_Z_CAPFLOOR, tag)
    plug_bays_and_channels(c, b, px, py, TC_X_TIP, TW_Z_CAPFLOOR - 0.05, tag, drop_slot_z0=TW_Z_SB)
    top_marks(c, b, px, py, TC_X_TIP - 5.5, tag)
    return b


def run(_context: str):
    need_write('Building the twist variant')
    start = timeline().count
    with StepGuard('VCA twist variant'):
        if design.designType != adsk.fusion.DesignTypes.ParametricDesignType:
            design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        for n in ('VCA Twist Base', 'VCA Twist Cap'):
            if any(c.name == n for c in design.allComponents):
                raise RuntimeError('%s already exists in this design' % n)
        px, py = VARIANT_ORIGIN['twist']
        log('twist lock: bore R%.2f, rim R%.2f..%.2f top %.2f, lugs to R%.2f, skirt R%.2f..%.2f, seat cone from '
            '(R%.2f, Z%.2f), hooks Z%.2f + delta %.2f, stop at %.2f deg, detent at %.2f deg, cap floor %.2f' % (
                TW_R_BORE, TW_R_RI, TW_R_RO, TW_RIM_TOP, TW_R_LUG, TW_R_SI, TW_R_OUT, TW_R_FOOT, TW_Z_FOOT,
                TW_Z_HOOK, TW_DELTA, TW_STOP_TH1, TW_BEAD_TH, TW_Z_CAPFLOOR))
        bb = build_twist_base(px, py)
        bc = build_twist_cap(px, py)
        for b in (bb, bc):
            log('%s: %.1f mm3, bbox %s, faces %d' % (b.name, volume_mm3(b), bbox_mm(b), b.faces.count))
    group_since(start, 'VCA twist variant (B)')
