# Step 05: Rebuild Front Shell, Back Shell, and Controls with an ergonomic palm-shaped
# control-handle loft (rounded palm-filling back, flared bottom pommel, tapered waist,
# bulbous top thumb head, domed ends), keeping the flat Y=0 split plane for clean printing.
#
# Removes old boxy timeline groups ('04 ergonomic fillets', '03 controls', '02 clamshell shells')
# while preserving '01 params and hardware' and all 34 user parameters.
# Way back to the boxy version: open versions/case_v02_fillets.f3d.


def _rect_xy(x0, x1, y0, y1, z=0.0):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def _rect_xz(x0, x1, z0, z1, y=0.0):
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


def _rect_yz(y0, y1, z0, z1, x=0.0):
    return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]


def _add_half_pill_profile(sketch, z_mm, rx, ry, sign_y):
    """Draw a smooth closed half-pill/arch cross-section on Z = z_mm (Y in [0, sign_y*ry]).
    Uses short straight side tangents from Y=0 to Y=sign_y*0.25*ry so Front and Back meet
    smoothly with zero crease and zero bulge across Y=0, joined by a smooth fitted spline dome.
    """
    y_tan = sign_y * ry * 0.25
    pts_spline = [
        (-rx, y_tan, z_mm),
        (-rx * 0.94, sign_y * ry * 0.65, z_mm),
        (-rx * 0.72, sign_y * ry * 0.91, z_mm),
        (-rx * 0.38, sign_y * ry * 0.985, z_mm),
        (0.0, sign_y * ry, z_mm),
        (rx * 0.38, sign_y * ry * 0.985, z_mm),
        (rx * 0.72, sign_y * ry * 0.91, z_mm),
        (rx * 0.94, sign_y * ry * 0.65, z_mm),
        (rx, y_tan, z_mm),
    ]
    col = adsk.core.ObjectCollection.create()
    for p in pts_spline:
        col.add(sk_pt(sketch, p))
    sp = sketch.sketchCurves.sketchFittedSplines.add(col)
    lines = sketch.sketchCurves.sketchLines
    p_left_0 = sk_pt(sketch, (-rx, 0.0, z_mm))
    p_right_0 = sk_pt(sketch, (rx, 0.0, z_mm))
    l_right = lines.addByTwoPoints(sp.endSketchPoint, p_right_0)
    l_base = lines.addByTwoPoints(l_right.endSketchPoint, p_left_0)
    lines.addByTwoPoints(l_base.endSketchPoint, sp.startSketchPoint)
    return sketch.profiles.item(0)


def _loft_stations(component, stations, sign_y, prefix, name):
    """Create a solid loft through [(z_mm, rx, ry), ...] on the sign_y (-1 or +1) side of Y=0."""
    lofts = component.features.loftFeatures
    lin = lofts.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    lin.isSolid = True
    for idx, (z_mm, rx, ry) in enumerate(stations):
        pl = offset_plane(component, component.xYConstructionPlane, '%f mm' % z_mm,
                          name='pl %s s%d' % (prefix, idx))
        sk = component.sketches.add(pl)
        sk.name = 'sk %s s%d' % (prefix, idx)
        prof = _add_half_pill_profile(sk, z_mm, rx, ry, sign_y)
        lin.loftSections.add(prof)
    f = lofts.add(lin)
    f.name = name
    return f.bodies.item(0)


def _delete_group_by_name(group_name):
    tl = timeline()
    for i in range(tl.count - 1, -1, -1):
        item = tl.item(i)
        if item.isGroup and item.name == group_name:
            g = adsk.fusion.TimelineGroup.cast(item)
            g.deleteMe(True)
            log('deleted timeline group:', group_name)
            return True
    return False


def _add_fillet(component, edges, radius_expr, name):
    if not edges:
        log('WARNING: no edges matched for fillet', name)
        return None
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    feats = component.features.filletFeatures
    fin = feats.createInput()
    fin.addConstantRadiusEdgeSet(col, vi(radius_expr), True)
    f = feats.add(fin)
    f.name = name
    log('fillet %r: %d edges, r=%s' % (name, len(edges), radius_expr))
    return f


def run(_context: str):
    need_write('Step 05 rebuilds shells and controls into palm-shaped grip')

    # Remove old groups from end of timeline backward (preserving '01 params and hardware')
    for gname in ['05 palm grip shells and controls', '04 ergonomic fillets', '03 controls', '02 clamshell shells']:
        _delete_group_by_name(gname)

    start = timeline().count

    with StepGuard('05 palm grip shells and controls'):
        sw = pv('stick_w')
        sh = pv('stick_h')
        sd = pv('stick_d')
        jh = pv('joy_h')
        jcz = pv('joy_center_z')
        jsd = pv('joy_shaft_d')
        jcd = pv('joy_cap_d')
        jch = pv('joy_cap_h')
        bw = pv('btn_unit_w')
        bh = pv('btn_unit_h')
        bd = pv('btn_unit_d')
        bp = pv('btn_pitch')
        bch = pv('btn_cap_h')
        boz = pv('btn_offset_z')
        sg = pv('stack_gap')
        cph = pv('cable_pocket_h')
        wall = pv('wall')
        clr_xy = pv('clr_xy')
        clr_f = pv('clr_front')
        clr_t = pv('clr_top')
        bpg = pv('back_plunger_gap')
        jod = pv('joy_opening_d')
        pd = pv('plunger_d')
        pclr = pv('plunger_clr')
        p_prot = pv('plunger_protrusion')
        h_pin = pv('hinge_pin_d')
        h_od = pv('hinge_od')
        l_hd = pv('latch_hole_d')
        l_hp = pv('latch_hole_pitch')

        # Internal cavity bounds (unchanged from v1/v2)
        in_x = sw / 2.0 + clr_xy                     # 14.0
        in_z0 = -cph                                 # -14.0
        in_z1 = sh + jh + clr_t                      # 80.0
        in_h = in_z1 - in_z0                         # 94.0
        in_yf = -(sd + clr_f)                        # -17.0
        in_yb = sg + bd + bch + bpg                  # 12.5

        z_btn_low = boz + bh / 2.0 - bp / 2.0        # 18.0
        z_btn_high = boz + bh / 2.0 + bp / 2.0       # 42.0
        z_joy = sh + jcz                             # 63.0

        # Sculpted ergonomic control-handle loft stations: (z_mm, rx, ry)
        # Flared bottom pommel -> contoured palm waist -> bulbous top thumb head -> rounded dome
        front_stations = [
            (-19.0, 17.5, 19.5),   # bottom dome
            (-12.0, 22.5, 24.5),   # flared pinky pommel
            (6.0,   19.5, 22.5),   # lower palm taper
            (30.0,  19.0, 22.0),   # contoured palm waist
            (63.0,  22.0, 22.0),   # bulbous thumb head (outer front at Y=-22 clears cap at Y=-24)
            (81.5,  19.5, 21.0),   # upper shoulder
            (85.5,  14.5, 15.5),   # top dome
        ]
        back_stations = [
            (-19.0, 17.5, 16.5),   # bottom dome
            (-12.0, 22.5, 21.5),   # flared pinky pommel
            (6.0,   19.5, 19.0),   # lower palm taper
            (30.0,  19.0, 18.5),   # contoured palm waist (rounded back!)
            (63.0,  22.0, 20.5),   # bulbous top head back
            (81.5,  19.5, 18.5),   # upper shoulder
            (85.5,  14.5, 13.5),   # top dome
        ]

        hinge_cx = -26.0                             # clear of curved waist & top head (-19..-21.5)
        latch_x_face = 22.0                          # flat landing face on +X for PATIKIL latch
        latch_zc = 33.0                              # mid-height for draw latch
        back_outer_y_btn = 19.0                      # approximate outer back Y at button zone

        # ==============================================================
        # 1. FRONT SHELL (Y <= 0)
        # ==============================================================
        occ_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cf = occ_f.component
        cf.name = 'Front Shell'

        bf = _loft_stations(cf, front_stations, -1.0, 'f', 'front palm loft')
        bf.name = 'Front Shell'

        # Planar trim at Y = 0 so Front Shell mating face is dead-flat for printing & 0 overlap
        sk = cf.sketches.add(cf.xZConstructionPlane)
        sk.name = 'sk front y0 trim'
        add_poly(sk, _rect_xz(-35.0, 35.0, -30.0, 95.0, 0.0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 1, 0), participants=[bf], name='front y0 trim')

        # Inner cavity cut (Z = in_z0..in_z1, Y = in_yf..0)
        pl_iz0 = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % in_z0, name='pl front in z0')
        sk = cf.sketches.add(pl_iz0)
        sk.name = 'sk front cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, in_yf, 0.0, in_z0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h, (0, 0, 1), participants=[bf], name='front cavity')

        # Joystick circular opening through front wall (X = 0, Z = z_joy)
        pl_fw = offset_y_plane(cf, '-26 mm', name='pl front joy cut')
        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front joy opening'
        add_circle(sk, (0.0, -26.0, z_joy), jod, 'joy_opening_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '11 mm', (0, 1, 0), participants=[bf], name='front joy opening')

        # Internal side retention rails (0.4 mm X clearance from M5StickS3)
        for side_name, x0, x1 in [('left', -in_x, -(sw / 2.0 + 0.4)), ('right', sw / 2.0 + 0.4, in_x)]:
            pl_rail = offset_plane(cf, cf.xYConstructionPlane, '4 mm', name='pl front rail %s' % side_name)
            sk = cf.sketches.add(pl_rail)
            sk.name = 'sk front rail %s' % side_name
            add_poly(sk, _rect_xy(x0, x1, -sd + 1.0, -0.2, 4.0))
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '40 mm', (0, 0, 1), participants=[bf], name='front rail %s' % side_name)

        # Hinge knuckles on -X (2 outer knuckles: Z=[10, 24] and Z=[42, 56], 46 mm stack for M3x55 screw)
        for idx, (kz0, kz1) in enumerate([(10.0, 24.0), (42.0, 56.0)]):
            pl_k = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % kz0, name='pl f knuckle %d' % idx)
            sk_b = cf.sketches.add(pl_k)
            sk_b.name = 'sk f hinge bridge %d' % idx
            add_poly(sk_b, _rect_xy(hinge_cx, -17.5, -h_od / 2.0, 0.0, kz0))
            extrude(cf, profile_by_area(sk_b), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bf], name='f hinge bridge %d' % idx)
            sk_c = cf.sketches.add(pl_k)
            sk_c.name = 'sk f hinge cyl %d' % idx
            add_circle(sk_c, (hinge_cx, 0.0, kz0), h_od, 'hinge_od')
            extrude(cf, profile_by_area(sk_c), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bf], name='f hinge cyl %d' % idx)

        pl_pin = offset_plane(cf, cf.xYConstructionPlane, '8 mm', name='pl f hinge pin')
        sk = cf.sketches.add(pl_pin)
        sk.name = 'sk f hinge hole'
        add_circle(sk, (hinge_cx, 0.0, 8.0), h_pin, 'hinge_pin_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '52 mm', (0, 0, 1), participants=[bf], name='f hinge hole')

        # Flat draw-latch landing pad on +X (extruded from X=17 out to X=latch_x_face=22)
        pl_rx = offset_plane(cf, cf.yZConstructionPlane, '17 mm', name='pl f latch base')
        sk = cf.sketches.add(pl_rx)
        sk.name = 'sk f latch pad'
        add_poly(sk, _rect_yz(-16.0, -0.5, latch_zc - 11.0, latch_zc + 11.0, 17.0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (latch_x_face - 17.0), (1, 0, 0), participants=[bf], name='f latch pad')

        pl_rxe = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % latch_x_face, name='pl f latch face')
        for idx, zh in enumerate([latch_zc - l_hp / 2.0, latch_zc + l_hp / 2.0]):
            sk = cf.sketches.add(pl_rxe)
            sk.name = 'sk f latch hole %d' % idx
            add_circle(sk, (latch_x_face, -8.5, zh), l_hd, 'latch_hole_d')
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '9 mm', (-1, 0, 0), participants=[bf], name='f latch hole %d' % idx)

        # Wrist strap lug on bottom (-Z) of Front Shell (fuses into bottom dome at Z=-17.5..-28)
        pl_bot = offset_plane(cf, cf.xYConstructionPlane, '-17.5 mm', name='pl strap top')
        sk = cf.sketches.add(pl_bot)
        sk.name = 'sk wrist strap lug'
        add_poly(sk, _rect_xy(-9.0, 9.0, -14.0, -6.0, -17.5))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '11 mm', (0, 0, -1), participants=[bf], name='wrist strap lug')

        pl_s = offset_y_plane(cf, '-15 mm', name='pl strap slot')
        sk = cf.sketches.add(pl_s)
        sk.name = 'sk strap slot'
        add_poly(sk, _rect_xz(-5.0, 5.0, -25.5, -20.5, -15.0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '12 mm', (0, 1, 0), participants=[bf], name='wrist strap slot')

        # ==============================================================
        # 2. BACK SHELL (Y >= 0)
        # ==============================================================
        occ_b = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cb = occ_b.component
        cb.name = 'Back Shell'

        bb = _loft_stations(cb, back_stations, 1.0, 'b', 'back palm loft')
        bb.name = 'Back Shell'

        # Planar trim at Y = 0 so Back Shell mating face is dead-flat for printing & 0 overlap
        sk = cb.sketches.add(cb.xZConstructionPlane)
        sk.name = 'sk back y0 trim'
        add_poly(sk, _rect_xz(-35.0, 35.0, -30.0, 95.0, 0.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, -1, 0), participants=[bb], name='back y0 trim')

        # Inner cavity cut (Z = in_z0..in_z1, Y = 0..in_yb)
        pl_biz0 = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % in_z0, name='pl back in z0')
        sk = cb.sketches.add(pl_biz0)
        sk.name = 'sk back cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, 0.0, in_yb, in_z0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h, (0, 0, 1), participants=[bb], name='back cavity')

        # Two back button plunger openings cut through curved back wall
        pl_bw = offset_y_plane(cb, '24 mm', name='pl back btn cut')
        hole_d = pd + 2.0 * pclr
        for label, zb in [('lower', z_btn_low), ('upper', z_btn_high)]:
            sk = cb.sketches.add(pl_bw)
            sk.name = 'sk back btn hole %s' % label
            add_circle(sk, (0.0, 24.0, zb), hole_d, 'plunger_d + 2 * plunger_clr')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '13 mm', (0, -1, 0), participants=[bb], name='back btn hole %s' % label)

        # Internal side retention rails for Dual Button Unit (0.4 mm X clearance)
        for side_name, x0, x1 in [('left', -in_x, -(bw / 2.0 + 0.4)), ('right', bw / 2.0 + 0.4, in_x)]:
            pl_r = offset_plane(cb, cb.xYConstructionPlane, 'btn_offset_z', name='pl back rail %s' % side_name)
            sk = cb.sketches.add(pl_r)
            sk.name = 'sk back rail %s' % side_name
            add_poly(sk, _rect_xy(x0, x1, sg, sg + bd, boz))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    'btn_unit_h', (0, 0, 1), participants=[bb], name='back rail %s' % side_name)

        # Center hinge knuckle on -X (Z = [24.5, 41.5])
        kz0, kz1 = 24.5, 41.5
        pl_bk = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % kz0, name='pl b knuckle')
        sk_bb = cb.sketches.add(pl_bk)
        sk_bb.name = 'sk b hinge bridge'
        add_poly(sk_bb, _rect_xy(hinge_cx, -17.5, 0.0, h_od / 2.0, kz0))
        extrude(cb, profile_by_area(sk_bb), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bb], name='b hinge bridge')

        sk_bc = cb.sketches.add(pl_bk)
        sk_bc.name = 'sk b hinge cyl'
        add_circle(sk_bc, (hinge_cx, 0.0, kz0), h_od, 'hinge_od')
        extrude(cb, profile_by_area(sk_bc), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bb], name='b hinge cyl')

        sk_bh = cb.sketches.add(pl_bk)
        sk_bh.name = 'sk b hinge hole'
        add_circle(sk_bh, (hinge_cx, 0.0, kz0), h_pin, 'hinge_pin_d')
        extrude(cb, profile_by_area(sk_bh), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (kz1 - kz0 + 2.0), (0, 0, 1), participants=[bb], name='b hinge hole')

        # Flat draw-latch keeper landing pad on +X (extruded from X=17 out to X=latch_x_face=22)
        pl_bx = offset_plane(cb, cb.yZConstructionPlane, '17 mm', name='pl b latch base')
        sk = cb.sketches.add(pl_bx)
        sk.name = 'sk b latch pad'
        add_poly(sk, _rect_yz(0.5, 14.0, latch_zc - 11.0, latch_zc + 11.0, 17.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (latch_x_face - 17.0), (1, 0, 0), participants=[bb], name='b latch pad')

        pl_bxe = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % latch_x_face, name='pl b latch face')
        for idx, zh in enumerate([latch_zc - l_hp / 2.0, latch_zc + l_hp / 2.0]):
            sk = cb.sketches.add(pl_bxe)
            sk.name = 'sk b latch hole %d' % idx
            add_circle(sk, (latch_x_face, 7.25, zh), l_hd, 'latch_hole_d')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '9 mm', (-1, 0, 0), participants=[bb], name='b latch hole %d' % idx)

        # ==============================================================
        # 3. JOYSTICK CAP (clears curved front head at Y=-22, thumb pad Y=-24..-31)
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        y_stem_start = -18.5
        stem_d = jsd + 4.5                           # 9.0 mm
        y_pad_start = -24.0
        pad_t = jch - 4.0                            # 7.0 mm
        y_pad_end = y_pad_start - pad_t              # -31.0

        pl_js = offset_y_plane(cjc, '%f mm' % y_stem_start, name='pl joy stem start')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy stem'
        add_circle(sk, (0.0, y_stem_start, z_joy), stem_d)
        f = extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % abs(y_pad_start - y_stem_start), (0, -1, 0), name='joy stem')
        bjc = f.bodies.item(0)
        bjc.name = 'Joystick Cap'

        pl_jp = offset_y_plane(cjc, '%f mm' % y_pad_start, name='pl joy pad start')
        sk = cjc.sketches.add(pl_jp)
        sk.name = 'sk joy thumb pad'
        add_circle(sk, (0.0, y_pad_start, z_joy), jcd, 'joy_cap_d')
        extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % pad_t, (0, -1, 0), participants=[bjc], name='joy thumb pad')

        pl_jd = offset_y_plane(cjc, '%f mm' % y_pad_end, name='pl joy dish')
        sk = cjc.sketches.add(pl_jd)
        sk.name = 'sk joy dish'
        add_circle(sk, (0.0, y_pad_end, z_joy), jcd - 5.0)
        extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2 mm', (0, 1, 0), participants=[bjc], name='joy thumb dish')

        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy socket'
        add_circle(sk, (0.0, y_stem_start, z_joy), jsd + 0.4, 'joy_shaft_d + 0.4 mm')
        extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '4.5 mm', (0, -1, 0), participants=[bjc], name='joy shaft socket')

        # Smooth rims on Joystick Cap
        joy_front_rim = [
            e for e in bjc.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.radius / MM - jcd / 2.0) < 0.2
            and abs(e.geometry.center.y / MM - y_pad_end) < 0.2
        ]
        _add_fillet(cjc, joy_front_rim, '1.5 mm', 'joy cap front rim fillet')
        joy_back_rim = [
            e for e in bjc.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.radius / MM - jcd / 2.0) < 0.2
            and abs(e.geometry.center.y / MM - y_pad_start) < 0.2
        ]
        _add_fillet(cjc, joy_back_rim, '1 mm', 'joy cap back rim fillet')

        # ==============================================================
        # 4. CAPTURED BACK BUTTON PLUNGERS (extended for curved back at Y ~ 19.0)
        # ==============================================================
        y_flange0 = in_yb - 0.9                      # 11.6
        flange_t = 0.8                               # to 12.4
        flange_d = pd + 4.0                          # 19.0 mm
        y_cyl0 = y_flange0 + flange_t                # 12.4
        y_tip = back_outer_y_btn + p_prot            # 25.0 mm (~6 mm past curved back)
        cyl_len = y_tip - y_cyl0                     # 12.6 mm

        for cname, zb, add_ridge in [
            ('Upper Button Plunger', z_btn_high, True),
            ('Lower Button Plunger', z_btn_low, False),
        ]:
            occ_p = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cp = occ_p.component
            cp.name = cname

            pl_f = offset_y_plane(cp, '%f mm' % y_flange0, name='pl flange')
            sk = cp.sketches.add(pl_f)
            sk.name = 'sk flange'
            add_circle(sk, (0.0, y_flange0, zb), flange_d)
            f = extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % flange_t, (0, 1, 0), name='plunger flange')
            bp_body = f.bodies.item(0)
            bp_body.name = cname

            pl_c = offset_y_plane(cp, '%f mm' % y_cyl0, name='pl cyl')
            sk = cp.sketches.add(pl_c)
            sk.name = 'sk cyl'
            add_circle(sk, (0.0, y_cyl0, zb), pd, 'plunger_d')
            extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % cyl_len, (0, 1, 0), participants=[bp_body], name='plunger body')

            if add_ridge:
                pl_t = offset_y_plane(cp, '%f mm' % y_tip, name='pl ridge')
                sk = cp.sketches.add(pl_t)
                sk.name = 'sk tactile ridge'
                add_poly(sk, _rect_xz(-5.0, 5.0, zb - 1.25, zb + 1.25, y_tip))
                extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '1.8 mm', (0, 1, 0), participants=[bp_body], name='tactile ridge')

            rim = [
                e for e in bp_body.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
                and abs(e.geometry.radius / MM - pd / 2.0) < 0.2
                and abs(e.geometry.center.y / MM - y_tip) < 0.2
            ]
            _add_fillet(cp, rim, '1.5 mm', '%s rim fillet' % cname)

        design.activateRootComponent()

    group_since(start, '05 palm grip shells and controls')
    for label, _occ, b in visible_solids():
        log(label, 'vol=', round(volume_mm3(b), 1), 'bbox=', bbox_mm(b))
