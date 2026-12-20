# Step 20: VCA pod, variant B "round twist-lock", the small pods' v15-v17 Garmin twist scaled up, built at X = TWIST_PX.
#   VCA Twist Base (sewn): Ø69.0 x 2.0 flange, 12x Ø2.8 sew holes on R31.7, input-side notch, 2 scalloped grip tabs at
#     +-Y, Ø47.0 open bore (the 30 x 40 ring turns inside it), rim R25.9 to Z 5.55 with the v17 helical lugs
#     (68-110 / 248-290 deg, pitch 5.6), hard stops, detent beads and centring pads at the same angles.
#   VCA Twist Cap: Ø60.0 drum, skirt R27.75 with the v17 helical hooks (70-108 / 250-288 deg), unit pocket,
#     plug bays and v17 dovetail wire channels exiting at +-X, wire drop slots, inset arrow.
#   Same use as the small pods: drop the cap on, twist 48 deg CW to lock, 48 deg CCW to release.
#   Base prints right side up, cap upside down, no supports.

TB_BORE_R = 23.5          # the ring's bead corner reaches R23.11
TB_RIM_R = TB_BORE_R + 2.4
TB_LUG_R = TB_RIM_R + 1.7
TB_RIM_TOP = 5.55
TC_R_IN = TB_LUG_R + 0.15
TC_HOOK_IN = TB_RIM_R + 0.15
TC_R_OUT = TC_R_IN + 2.25
TC_SKIRT_TOP = 5.95
TC_X_TIP = math.sqrt(TC_R_OUT ** 2 - (PORT_YC - JST_W / 2.0 - 0.9) ** 2) - 0.1   # drum surface at the channel edge
TB_SEW_R, TB_SEW_N = TC_R_OUT + 1.7, 12          # holes clear outside the cap skirt, as v17
TB_FLANGE_R = TB_SEW_R + 2.8
TB_TAB_RC, TB_TAB_W, TB_TAB_H, TB_TAB_T = TB_FLANGE_R + 1.4, 16.0, 6.4, 2.4


def build_twist_base(px, py):
    tag = 'twist base'
    c = new_comp('VCA Twist Base')
    xy = c.xYConstructionPlane
    r_rim, r_lug = TB_RIM_R, TB_LUG_R

    sk = c.sketches.add(xy)
    sk.name = 'sk %s flange' % tag
    add_circle(sk, (px, py, 0.0), TB_FLANGE_R * 2.0)
    f = extrude(c, profile_by_area(sk), NEW, '%f mm' % FLANGE_T, (0, 0, 1), name='%s sewing flange' % tag)
    b = f.bodies.item(0)
    b.name = 'VCA Twist Base'
    sk.isLightBulbOn = False

    sk = c.sketches.add(xy)
    sk.name = 'sk %s rim' % tag
    add_circle(sk, (px, py, 0.0), r_rim * 2.0)
    extrude(c, profile_by_area(sk), JOIN, '%f mm' % TB_RIM_TOP, (0, 0, 1), participants=[b], name='%s rim' % tag)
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
    add_circle(sk, (px, py, 0.0), TB_BORE_R * 2.0)
    extrude(c, profile_by_area(sk), CUT, '%f mm' % (TB_RIM_TOP + 0.5), (0, 0, 1), participants=[b],
            name='%s open bore' % tag)
    sk.isLightBulbOn = False
    _add_chamfer(c, edges_where(b, lambda e, lo, hi: at_z(lo, hi, 0.0) and is_round(e)
                                and abs(e.geometry.radius / MM - TB_BORE_R) < 0.08),
                 '0.3 mm', '%s bore bottom chamfer' % tag)

    lug_poly = [(r_rim - 0.60, 2.50), (r_rim, 2.50), (r_lug, 4.20), (r_lug, 4.90), (r_rim - 0.60, 4.90)]
    for th0, lab in ((68.0, 'posY'), (248.0, 'negY')):
        _sweep_helical_arc_lug(c, b, px, py, r_rim, th0, 42.0, 2.50, PITCH, lug_poly,
                               '%s helical lug %s' % (tag, lab), '%s hlug %s' % (tag, lab))

    def sectors(theta, half, r1, z1, what):
        pl, axis = _make_radial_plane(c, px, py, theta, 'pl %s %s' % (tag, what))
        ux, uy = math.cos(math.radians(theta)), math.sin(math.radians(theta))
        for sgn, lab in ((1.0, 'a'), (-1.0, 'b')):
            pts = [(px + sgn * r * ux, py + sgn * r * uy, z) for (r, z) in
                   ((r_rim - 0.60, FLANGE_T - 0.2), (r1, FLANGE_T - 0.2), (r1, z1), (r_rim - 0.60, z1))]
            _revolve_sector_on_plane(c, b, pl, axis, pts, half, '%s %s %s' % (tag, what, lab),
                                     'sk %s %s %s' % (tag, what, lab))

    sectors(65.5, 2.5, r_lug, 4.90, 'hard stop')
    sectors(112.5, 2.2, r_rim + 0.40, 3.50, 'detent bead')
    sectors(34.0, 4.0, r_lug, 5.40, 'centring pad')
    return b


def build_twist_cap(px, py):
    tag = 'twist cap'
    c = new_comp('VCA Twist Cap')
    pl_b = zplane(c, Z_SKIRT_BOT, 'pl %s skirt' % tag)

    sk = c.sketches.add(pl_b)
    sk.name = 'sk %s drum' % tag
    add_circle(sk, (px, py, Z_SKIRT_BOT), TC_R_OUT * 2.0)
    f = extrude(c, profile_by_area(sk), NEW, '%f mm' % (Z_TOP - Z_SKIRT_BOT), (0, 0, 1), name='%s drum' % tag)
    b = f.bodies.item(0)
    b.name = 'VCA Twist Cap'
    sk.isLightBulbOn = False
    top_chamfer(c, b, tag)

    sk = c.sketches.add(pl_b)
    sk.name = 'sk %s skirt bore' % tag
    add_circle(sk, (px, py, Z_SKIRT_BOT), TC_R_IN * 2.0)
    extrude(c, profile_by_area(sk), CUT, '%f mm' % (TC_SKIRT_TOP - Z_SKIRT_BOT), (0, 0, 1), participants=[b],
            name='%s bayonet skirt bore' % tag)
    sk.isLightBulbOn = False

    cap_pocket(c, b, px, py, TC_SKIRT_TOP, tag)
    plug_bays_and_channels(c, b, px, py, TC_X_TIP, TC_SKIRT_TOP - 0.05, tag, drop_slot_z0=Z_SKIRT_BOT)

    hook_poly = [(TC_R_IN + 0.60, Z_SKIRT_BOT), (TC_HOOK_IN, Z_SKIRT_BOT), (TC_HOOK_IN, 2.64),
                 (TC_R_IN, 4.34), (TC_R_IN + 0.60, 4.34)]
    for th0, lab in ((70.0, 'posY'), (250.0, 'negY')):
        _sweep_helical_arc_lug(c, b, px, py, TC_R_IN, th0, 38.0, Z_SKIRT_BOT, PITCH, hook_poly,
                               '%s helical hook %s' % (tag, lab), '%s hhk %s' % (tag, lab))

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
        bb = build_twist_base(px, py)
        bc = build_twist_cap(px, py)
        for b in (bb, bc):
            log('%s: %.1f mm3, bbox %s, faces %d' % (b.name, volume_mm3(b), bbox_mm(b), b.faces.count))
    group_since(start, 'VCA twist variant (B)')
