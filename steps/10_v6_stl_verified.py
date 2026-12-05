# Step 10 (v6): Update hardware stand-ins, Back Shell depth, and back button plungers to match
# the official M5Stack STLs (StickS3.stl & Unit_Dual_Button.stl) + measured A = 77.0 mm:
#   - joy_h: 30.0 -> 29.0 mm (A = 48 + 29 = 77.0 mm)
#   - btn_cap_h: 2.5 -> 4.0 mm (official Unit_Dual_Button.stl total depth = 12.0 mm)
#   - btn_pitch: 24.0 -> 14.0 mm (official centers at 23.0 mm and 37.0 mm from Grove bottom edge)
#   - btn_cap_d: 6.5 -> 12.0 mm
#   - Back Shell cavity deepened by +1.5 mm (Y = 14.0 mm) and back loft bumped +1.5 mm for >=4.5 mm wall
#   - Back plungers upgraded to 18 x 10 mm horizontal trigger paddles (with 1.5 mm rounded rims
#     and tactile ridge on Upper paddle) at the exact 14.0 mm pitch, leaving a 3.2 mm PETG bridge.
# Way back to v5: open versions/case_v05_hinge_access.f3d.


def _rect_xy(x0, x1, y0, y1, z=0.0):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def _rect_xz(x0, x1, z0, z1, y=0.0):
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


def _rect_yz(y0, y1, z0, z1, x=0.0):
    return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]


def _set_param(name, expr, comment=None):
    p = design.userParameters.itemByName(name)
    if p is None:
        design.userParameters.add(name, vi(expr), 'mm', comment or '')
        log('param added', name, '=', expr)
    else:
        p.expression = expr
        if comment is not None:
            p.comment = comment
        log('param updated', name, '=', expr)


def _add_half_pill_profile(sketch, z_mm, rx, ry, sign_y):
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
    lofts = component.features.loftFeatures
    lin = lofts.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    lin.isSolid = True
    sketches = []
    for idx, (z_mm, rx, ry) in enumerate(stations):
        pl = offset_plane(component, component.xYConstructionPlane, '%f mm' % z_mm,
                          name='pl %s s%d' % (prefix, idx))
        sk = component.sketches.add(pl)
        sk.name = 'sk %s s%d' % (prefix, idx)
        prof = _add_half_pill_profile(sk, z_mm, rx, ry, sign_y)
        lin.loftSections.add(prof)
        sketches.append(sk)
    f = lofts.add(lin)
    f.name = name
    for sk in sketches:
        sk.isLightBulbOn = False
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
    need_write('Step 10 rebuilds design to v6 with STL-verified Dual Button & A=77 mm')

    # Clear previous timeline groups so we rebuild cleanly from updated parameters
    for gname in ['10 v6 stl verified', '07 hinge access', '06 flush hinge palm grip', '01 params and hardware']:
        _delete_group_by_name(gname)

    start = timeline().count

    with StepGuard('10 v6 stl verified'):
        # Update STL-verified & caliper-measured parameters
        _set_param('joy_h', '29 mm', 'MEASURED: A=77.0 mm total -> 77 - 48 = 29.0 mm')
        _set_param('btn_cap_h', '4 mm', 'STL-VERIFIED: Unit_Dual_Button.stl button protrusion (8->12 mm)')
        _set_param('btn_pitch', '14 mm', 'STL-VERIFIED: Unit_Dual_Button.stl pitch (23 mm & 37 mm from Grove end)')
        _set_param('btn_cap_d', '12 mm', 'STL-VERIFIED: Unit_Dual_Button.stl button top cap dia')
        ensure_param('btn_low_from_end', '23 mm', comment='STL-VERIFIED: lower button center from Grove end')
        ensure_param('paddle_w', '18 mm', comment='Glove-friendly horizontal trigger paddle width (X)')
        ensure_param('paddle_h', '10 mm', comment='Horizontal trigger paddle height (Z, 3.2 mm PETG bridge at 14 mm pitch)')

        sw = pv('stick_w')               # 24.0
        sh = pv('stick_h')               # 48.0
        sd = pv('stick_d')               # 15.0
        jw = pv('joy_w')                 # 24.0
        jh = pv('joy_h')                 # 29.0
        jd = pv('joy_d')                 # 15.0
        jcz = pv('joy_center_z')         # 15.0
        jsd = pv('joy_shaft_d')          # 4.5
        jsl = pv('joy_shaft_len')        # 7.0
        jcd = pv('joy_cap_d')            # 24.0
        jch = pv('joy_cap_h')            # 11.0
        bw = pv('btn_unit_w')            # 24.0
        bh = pv('btn_unit_h')            # 48.0
        bd = pv('btn_unit_d')            # 8.0
        bp = pv('btn_pitch')             # 14.0
        bcd = pv('btn_cap_d')            # 12.0
        bch = pv('btn_cap_h')            # 4.0
        boz = pv('btn_offset_z')         # 6.0
        b_low_end = pv('btn_low_from_end')  # 23.0
        sg = pv('stack_gap')             # 1.0
        cph = pv('cable_pocket_h')       # 14.0
        clr_xy = pv('clr_xy')            # 2.0
        clr_f = pv('clr_front')          # 2.0
        clr_t = pv('clr_top')            # 2.0
        bpg = pv('back_plunger_gap')     # 1.0
        jod = pv('joy_opening_d')        # 18.0
        pclr = pv('plunger_clr')         # 0.4
        p_prot = pv('plunger_protrusion')  # 6.0
        pw = pv('paddle_w')              # 18.0
        ph = pv('paddle_h')              # 10.0
        h_pin = pv('hinge_pin_d')        # 3.3
        l_hd = pv('latch_hole_d')        # 2.7
        l_hp = pv('latch_hole_pitch')    # 12.0

        # Derived internal cavity bounds
        in_x = sw / 2.0 + clr_xy                     # 14.0
        in_z0 = -cph                                 # -14.0
        in_z1 = sh + jh + clr_t                      # 79.0 (1 mm shorter for A=77 mm)
        in_h = in_z1 - in_z0                         # 93.0
        in_yf = -(sd + clr_f)                        # -17.0
        in_yb = sg + bd + bch + bpg                  # 1 + 8 + 4 + 1 = 14.0 mm (+1.5 mm deeper!)

        # Real STL-verified Dual Button centers (23.0 mm and 37.0 mm above Grove bottom edge)
        z_btn_low = boz + b_low_end                  # 29.0 mm
        z_btn_high = z_btn_low + bp                  # 43.0 mm
        z_joy = sh + jcz                             # 63.0 mm

        # ==============================================================
        # 1. HARDWARE STAND-INS (STL-verified StickS3 & Dual Button)
        # ==============================================================
        occ_hw = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        hw = occ_hw.component
        hw.name = 'Hardware'

        sk = hw.sketches.add(hw.xYConstructionPlane)
        sk.name = 'sk hw stick'
        add_poly(sk, _rect_xy(-sw / 2, sw / 2, -sd, 0.0, 0.0))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'stick_h', (0, 0, 1), name='hw M5StickS3')
        f.bodies.item(0).name = 'M5StickS3'
        sk.isLightBulbOn = False

        pl_top = offset_plane(hw, hw.xYConstructionPlane, 'stick_h', name='pl stick top')
        sk = hw.sketches.add(pl_top)
        sk.name = 'sk hw joy body'
        add_poly(sk, _rect_xy(-jw / 2, jw / 2, -jd, 0.0, sh))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'joy_h', (0, 0, 1), name='hw Joystick HAT')
        joy_body = f.bodies.item(0)
        joy_body.name = 'Joystick HAT'
        sk.isLightBulbOn = False

        pl_jf = offset_y_plane(hw, '-joy_d', name='pl joy front')
        sk = hw.sketches.add(pl_jf)
        sk.name = 'sk hw joy shaft'
        add_circle(sk, (0.0, -jd, z_joy), jsd, 'joy_shaft_d')
        extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                'joy_shaft_len', (0, -1, 0), participants=[joy_body], name='hw Joystick Shaft')
        sk.isLightBulbOn = False

        pl_btn_z = offset_plane(hw, hw.xYConstructionPlane, 'btn_offset_z', name='pl btn bottom')
        sk = hw.sketches.add(pl_btn_z)
        sk.name = 'sk hw dual btn'
        add_poly(sk, _rect_xy(-bw / 2, bw / 2, sg, sg + bd, boz))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'btn_unit_h', (0, 0, 1), name='hw Dual Button Unit')
        btn_body = f.bodies.item(0)
        btn_body.name = 'Dual Button Unit'
        sk.isLightBulbOn = False

        pl_bb = offset_y_plane(hw, 'stack_gap + btn_unit_d', name='pl btn back')
        for label, zb in [('lower', z_btn_low), ('upper', z_btn_high)]:
            sk = hw.sketches.add(pl_bb)
            sk.name = 'sk hw btn %s' % label
            add_circle(sk, (0.0, sg + bd, zb), bcd, 'btn_cap_d')
            extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    'btn_cap_h', (0, 1, 0), participants=[btn_body], name='hw btn %s' % label)
            sk.isLightBulbOn = False

        sk = hw.sketches.add(hw.xYConstructionPlane)
        sk.name = 'sk hw cable keepout'
        add_poly(sk, _rect_xy(-10.0, 10.0, -12.0, 8.0, 0.0))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'cable_pocket_h', (0, 0, -1), name='hw Grove Cable Keepout')
        f.bodies.item(0).name = 'Grove Cable Keepout'
        sk.isLightBulbOn = False

        # ==============================================================
        # 2. SCULPTED PALM-GRIP SHELLS (Back loft bumped +1.5 mm for 12 mm Dual Button)
        # ==============================================================
        front_stations = [
            (-19.0, 17.5, 19.5),
            (-12.0, 22.5, 24.5),
            (6.0,   19.5, 22.5),
            (30.0,  19.0, 22.0),
            (63.0,  22.0, 22.0),
            (80.5,  19.5, 21.0),
            (84.5,  14.5, 15.5),
        ]
        back_stations = [
            (-19.0, 17.5, 18.0),
            (-12.0, 22.5, 23.0),
            (6.0,   19.5, 20.5),
            (30.0,  19.0, 20.0),   # +1.5 mm deeper rounded back -> 6.0 mm wall at center!
            (63.0,  22.0, 22.0),
            (80.5,  19.5, 20.0),
            (84.5,  14.5, 15.0),
        ]

        hinge_cx = -20.0
        knuckle_d = 7.6
        pocket_d = knuckle_d + 1.0                   # 8.6 mm
        entry_d = 6.2
        nut_d = 7.0
        latch_x_face = 22.0
        latch_zc = 33.0
        back_outer_y_btn = 20.5                      # outer curved back Y at Z=29..43

        # ---- FRONT SHELL ----
        occ_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cf = occ_f.component
        cf.name = 'Front Shell'

        bf = _loft_stations(cf, front_stations, -1.0, 'f', 'front palm loft')
        bf.name = 'Front Shell'

        sk = cf.sketches.add(cf.xZConstructionPlane)
        sk.name = 'sk front y0 trim'
        add_poly(sk, _rect_xz(-35.0, 35.0, -30.0, 95.0, 0.0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 1, 0), participants=[bf], name='front y0 trim')
        sk.isLightBulbOn = False

        pl_iz0 = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % in_z0, name='pl front in z0')
        sk = cf.sketches.add(pl_iz0)
        sk.name = 'sk front cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, in_yf, 0.0, in_z0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h, (0, 0, 1), participants=[bf], name='front cavity')
        sk.isLightBulbOn = False

        pl_fw = offset_y_plane(cf, '-26 mm', name='pl front joy cut')
        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front joy opening'
        add_circle(sk, (0.0, -26.0, z_joy), jod, 'joy_opening_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '11 mm', (0, 1, 0), participants=[bf], name='front joy opening')
        sk.isLightBulbOn = False

        for side_name, x0, x1 in [('left', -in_x, -(sw / 2.0 + 0.4)), ('right', sw / 2.0 + 0.4, in_x)]:
            pl_rail = offset_plane(cf, cf.xYConstructionPlane, '4 mm', name='pl front rail %s' % side_name)
            sk = cf.sketches.add(pl_rail)
            sk.name = 'sk front rail %s' % side_name
            add_poly(sk, _rect_xy(x0, x1, -sd + 1.0, -0.2, 4.0))
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '40 mm', (0, 0, 1), participants=[bf], name='front rail %s' % side_name)
            sk.isLightBulbOn = False

        # Flush hinge pocket + 2 outer knuckles + M3 hole + top entry bore + bottom nut pocket
        pl_fpk = offset_plane(cf, cf.xYConstructionPlane, '24 mm', name='pl f knuckle pocket')
        sk = cf.sketches.add(pl_fpk)
        sk.name = 'sk f knuckle pocket'
        add_circle(sk, (hinge_cx, 0.0, 24.0), pocket_d)
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '18 mm', (0, 0, 1), participants=[bf], name='f knuckle pocket')
        sk.isLightBulbOn = False

        for idx, (kz0, kz1) in enumerate([(10.0, 24.0), (42.0, 56.0)]):
            pl_k = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % kz0, name='pl f knuckle %d' % idx)
            sk_c = cf.sketches.add(pl_k)
            sk_c.name = 'sk f hinge cyl %d' % idx
            add_circle(sk_c, (hinge_cx, 0.0, kz0), knuckle_d)
            extrude(cf, profile_by_area(sk_c), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bf], name='f hinge cyl %d' % idx)
            sk_c.isLightBulbOn = False

        pl_pin = offset_plane(cf, cf.xYConstructionPlane, '8 mm', name='pl f hinge pin')
        sk = cf.sketches.add(pl_pin)
        sk.name = 'sk f hinge hole'
        add_circle(sk, (hinge_cx, 0.0, 8.0), h_pin, 'hinge_pin_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '52 mm', (0, 0, 1), participants=[bf], name='f hinge hole')
        sk.isLightBulbOn = False

        pl_htop = offset_plane(cf, cf.xYConstructionPlane, '56 mm', name='pl f hinge entry')
        sk = cf.sketches.add(pl_htop)
        sk.name = 'sk f hinge entry'
        add_circle(sk, (hinge_cx, 0.0, 56.0), entry_d)
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '30 mm', (0, 0, 1), participants=[bf], name='f hinge entry bore')
        sk.isLightBulbOn = False

        pl_hnut = offset_plane(cf, cf.xYConstructionPlane, '0 mm', name='pl f nut pocket')
        sk = cf.sketches.add(pl_hnut)
        sk.name = 'sk f nut bore'
        add_circle(sk, (hinge_cx, 0.0, 0.0), nut_d)
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, 1), participants=[bf], name='f nut bore')
        sk.isLightBulbOn = False

        sk = cf.sketches.add(pl_hnut)
        sk.name = 'sk f nut slot'
        add_poly(sk, _rect_xy(-26.0, hinge_cx, -nut_d / 2.0, nut_d / 2.0, 0.0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, 1), participants=[bf], name='f nut side slot')
        sk.isLightBulbOn = False

        # Flat latch pad on +X
        pl_rx = offset_plane(cf, cf.yZConstructionPlane, '17 mm', name='pl f latch base')
        sk = cf.sketches.add(pl_rx)
        sk.name = 'sk f latch pad'
        add_poly(sk, _rect_yz(-16.0, -0.5, latch_zc - 11.0, latch_zc + 11.0, 17.0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (latch_x_face - 17.0), (1, 0, 0), participants=[bf], name='f latch pad')
        sk.isLightBulbOn = False

        pl_rxe = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % latch_x_face, name='pl f latch face')
        for idx, zh in enumerate([latch_zc - l_hp / 2.0, latch_zc + l_hp / 2.0]):
            sk = cf.sketches.add(pl_rxe)
            sk.name = 'sk f latch hole %d' % idx
            add_circle(sk, (latch_x_face, -8.5, zh), l_hd, 'latch_hole_d')
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '9 mm', (-1, 0, 0), participants=[bf], name='f latch hole %d' % idx)
            sk.isLightBulbOn = False

        # Wrist strap lug on -Z
        pl_bot = offset_plane(cf, cf.xYConstructionPlane, '-17.5 mm', name='pl strap top')
        sk = cf.sketches.add(pl_bot)
        sk.name = 'sk wrist strap lug'
        add_poly(sk, _rect_xy(-9.0, 9.0, -14.0, -6.0, -17.5))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '11 mm', (0, 0, -1), participants=[bf], name='wrist strap lug')
        sk.isLightBulbOn = False

        pl_s = offset_y_plane(cf, '-15 mm', name='pl strap slot')
        sk = cf.sketches.add(pl_s)
        sk.name = 'sk strap slot'
        add_poly(sk, _rect_xz(-5.0, 5.0, -25.5, -20.5, -15.0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '12 mm', (0, 1, 0), participants=[bf], name='wrist strap slot')
        sk.isLightBulbOn = False

        # ---- BACK SHELL ----
        occ_b = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cb = occ_b.component
        cb.name = 'Back Shell'

        bb = _loft_stations(cb, back_stations, 1.0, 'b', 'back palm loft')
        bb.name = 'Back Shell'

        sk = cb.sketches.add(cb.xZConstructionPlane)
        sk.name = 'sk back y0 trim'
        add_poly(sk, _rect_xz(-35.0, 35.0, -30.0, 95.0, 0.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, -1, 0), participants=[bb], name='back y0 trim')
        sk.isLightBulbOn = False

        pl_biz0 = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % in_z0, name='pl back in z0')
        sk = cb.sketches.add(pl_biz0)
        sk.name = 'sk back cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, 0.0, in_yb, in_z0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h, (0, 0, 1), participants=[bb], name='back cavity')
        sk.isLightBulbOn = False

        # Two horizontal trigger paddle openings at STL-verified 14.0 mm pitch (Z=29.0 & Z=43.0)
        # Hole size = (pw + 2*pclr) x (ph + 2*pclr) = 18.8 x 10.8 mm -> 3.2 mm solid PETG bridge!
        pl_bw = offset_y_plane(cb, '26 mm', name='pl back btn cut')
        hw_cut = pw + 2.0 * pclr                     # 18.8 mm
        hh_cut = ph + 2.0 * pclr                     # 10.8 mm
        for label, zb in [('lower', z_btn_low), ('upper', z_btn_high)]:
            sk = cb.sketches.add(pl_bw)
            sk.name = 'sk back paddle hole %s' % label
            add_poly(sk, _rect_xz(-hw_cut / 2.0, hw_cut / 2.0, zb - hh_cut / 2.0, zb + hh_cut / 2.0, 26.0))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '14 mm', (0, -1, 0), participants=[bb], name='back paddle hole %s' % label)
            sk.isLightBulbOn = False

        # Internal side retention rails for Dual Button Unit
        for side_name, x0, x1 in [('left', -in_x, -(bw / 2.0 + 0.4)), ('right', bw / 2.0 + 0.4, in_x)]:
            pl_r = offset_plane(cb, cb.xYConstructionPlane, 'btn_offset_z', name='pl back rail %s' % side_name)
            sk = cb.sketches.add(pl_r)
            sk.name = 'sk back rail %s' % side_name
            add_poly(sk, _rect_xy(x0, x1, sg, sg + bd, boz))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    'btn_unit_h', (0, 0, 1), participants=[bb], name='back rail %s' % side_name)
            sk.isLightBulbOn = False

        # Flush hinge pockets + center knuckle + M3 hole + top entry bore + bottom nut pocket
        for idx, (pz0, pz1) in enumerate([(9.5, 24.5), (41.5, 56.5)]):
            pl_bpk = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % pz0, name='pl b knuckle pocket %d' % idx)
            sk = cb.sketches.add(pl_bpk)
            sk.name = 'sk b knuckle pocket %d' % idx
            add_circle(sk, (hinge_cx, 0.0, pz0), pocket_d)
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (pz1 - pz0), (0, 0, 1), participants=[bb], name='b knuckle pocket %d' % idx)
            sk.isLightBulbOn = False

        kz0, kz1 = 24.5, 41.5
        pl_bk = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % kz0, name='pl b knuckle')
        sk_bc = cb.sketches.add(pl_bk)
        sk_bc.name = 'sk b hinge cyl'
        add_circle(sk_bc, (hinge_cx, 0.0, kz0), knuckle_d)
        extrude(cb, profile_by_area(sk_bc), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bb], name='b hinge cyl')
        sk_bc.isLightBulbOn = False

        sk_bh = cb.sketches.add(pl_bk)
        sk_bh.name = 'sk b hinge hole'
        add_circle(sk_bh, (hinge_cx, 0.0, kz0), h_pin, 'hinge_pin_d')
        extrude(cb, profile_by_area(sk_bh), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (kz1 - kz0 + 2.0), (0, 0, 1), participants=[bb], name='b hinge hole')
        sk_bh.isLightBulbOn = False

        pl_btop = offset_plane(cb, cb.xYConstructionPlane, '56 mm', name='pl b hinge entry')
        sk = cb.sketches.add(pl_btop)
        sk.name = 'sk b hinge entry'
        add_circle(sk, (hinge_cx, 0.0, 56.0), entry_d)
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '30 mm', (0, 0, 1), participants=[bb], name='b hinge entry bore')
        sk.isLightBulbOn = False

        pl_bnut = offset_plane(cb, cb.xYConstructionPlane, '0 mm', name='pl b nut pocket')
        sk = cb.sketches.add(pl_bnut)
        sk.name = 'sk b nut bore'
        add_circle(sk, (hinge_cx, 0.0, 0.0), nut_d)
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, 1), participants=[bb], name='b nut bore')
        sk.isLightBulbOn = False

        sk = cb.sketches.add(pl_bnut)
        sk.name = 'sk b nut slot'
        add_poly(sk, _rect_xy(-26.0, hinge_cx, -nut_d / 2.0, nut_d / 2.0, 0.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, 1), participants=[bb], name='b nut side slot')
        sk.isLightBulbOn = False

        # Flat latch keeper pad on +X (Y = 0.5..15.5)
        pl_bx = offset_plane(cb, cb.yZConstructionPlane, '17 mm', name='pl b latch base')
        sk = cb.sketches.add(pl_bx)
        sk.name = 'sk b latch pad'
        add_poly(sk, _rect_yz(0.5, 15.5, latch_zc - 11.0, latch_zc + 11.0, 17.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (latch_x_face - 17.0), (1, 0, 0), participants=[bb], name='b latch pad')
        sk.isLightBulbOn = False

        pl_bxe = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % latch_x_face, name='pl b latch face')
        for idx, zh in enumerate([latch_zc - l_hp / 2.0, latch_zc + l_hp / 2.0]):
            sk = cb.sketches.add(pl_bxe)
            sk.name = 'sk b latch hole %d' % idx
            add_circle(sk, (latch_x_face, 8.0, zh), l_hd, 'latch_hole_d')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '9 mm', (-1, 0, 0), participants=[bb], name='b latch hole %d' % idx)
            sk.isLightBulbOn = False

        # ==============================================================
        # 3. JOYSTICK CAP
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        y_stem_start = -18.5
        stem_d = jsd + 4.5
        y_pad_start = -24.0
        pad_t = jch - 4.0
        y_pad_end = y_pad_start - pad_t

        pl_js = offset_y_plane(cjc, '%f mm' % y_stem_start, name='pl joy stem start')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy stem'
        add_circle(sk, (0.0, y_stem_start, z_joy), stem_d)
        f = extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % abs(y_pad_start - y_stem_start), (0, -1, 0), name='joy stem')
        bjc = f.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk.isLightBulbOn = False

        pl_jp = offset_y_plane(cjc, '%f mm' % y_pad_start, name='pl joy pad start')
        sk = cjc.sketches.add(pl_jp)
        sk.name = 'sk joy thumb pad'
        add_circle(sk, (0.0, y_pad_start, z_joy), jcd, 'joy_cap_d')
        extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % pad_t, (0, -1, 0), participants=[bjc], name='joy thumb pad')
        sk.isLightBulbOn = False

        pl_jd = offset_y_plane(cjc, '%f mm' % y_pad_end, name='pl joy dish')
        sk = cjc.sketches.add(pl_jd)
        sk.name = 'sk joy dish'
        add_circle(sk, (0.0, y_pad_end, z_joy), jcd - 5.0)
        extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2 mm', (0, 1, 0), participants=[bjc], name='joy thumb dish')
        sk.isLightBulbOn = False

        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy socket'
        add_circle(sk, (0.0, y_stem_start, z_joy), jsd + 0.4, 'joy_shaft_d + 0.4 mm')
        extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '4.5 mm', (0, -1, 0), participants=[bjc], name='joy shaft socket')
        sk.isLightBulbOn = False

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
        # 4. CAPTURED HORIZONTAL TRIGGER PADDLES (18 x 10 mm at 14.0 mm pitch)
        # ==============================================================
        # Inner flange: 22.0 x 12.6 mm (0.8 mm thick at Y = [13.1, 13.9], leaves 1.4 mm Z gap
        # between Upper & Lower flanges and 0.1 mm Y clearance from native button tips at Y=13.0
        # and inner back wall at Y=14.0!).
        y_flange0 = in_yb - 0.9                      # 13.1
        flange_t = 0.8                               # to 13.9
        flange_w = pw + 4.0                          # 22.0 mm (captures cleanly inside 28 mm cavity)
        flange_h = ph + 2.6                          # 12.6 mm (1.4 mm gap between adjacent flanges!)
        y_cyl0 = y_flange0 + flange_t                # 13.9
        y_tip = back_outer_y_btn + p_prot            # 26.5 mm (~6 mm past curved back)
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
            add_poly(sk, _rect_xz(-flange_w / 2.0, flange_w / 2.0, zb - flange_h / 2.0, zb + flange_h / 2.0, y_flange0))
            f = extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % flange_t, (0, 1, 0), name='paddle flange')
            bp_body = f.bodies.item(0)
            bp_body.name = cname
            sk.isLightBulbOn = False

            pl_c = offset_y_plane(cp, '%f mm' % y_cyl0, name='pl paddle')
            sk = cp.sketches.add(pl_c)
            sk.name = 'sk paddle'
            add_poly(sk, _rect_xz(-pw / 2.0, pw / 2.0, zb - ph / 2.0, zb + ph / 2.0, y_cyl0))
            extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % cyl_len, (0, 1, 0), participants=[bp_body], name='paddle body')
            sk.isLightBulbOn = False

            if add_ridge:
                pl_t = offset_y_plane(cp, '%f mm' % y_tip, name='pl ridge')
                sk = cp.sketches.add(pl_t)
                sk.name = 'sk tactile ridge'
                add_poly(sk, _rect_xz(-6.0, 6.0, zb - 1.25, zb + 1.25, y_tip))
                extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '1.8 mm', (0, 1, 0), participants=[bp_body], name='tactile ridge')
                sk.isLightBulbOn = False

            # Round the 4 outer tip edges at Y = y_tip for smooth glove feel
            tip_edges = [
                e for e in bp_body.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
                and abs(e.startVertex.geometry.y / MM - y_tip) < 0.2
                and abs(e.endVertex.geometry.y / MM - y_tip) < 0.2
                and (abs(abs(e.startVertex.geometry.x / MM) - pw / 2.0) < 0.2
                     or abs(abs(e.startVertex.geometry.z / MM - zb) - ph / 2.0) < 0.2)
            ]
            _add_fillet(cp, tip_edges, '1.5 mm', '%s tip rim fillet' % cname)

        design.activateRootComponent()

    group_since(start, '10 v6 stl verified')
    for label, _occ, b in visible_solids():
        log(label, 'vol=', round(volume_mm3(b), 1), 'bbox=', bbox_mm(b))
