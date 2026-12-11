# Step 14 (v10): Caliper-verified all-5-parts update addressing physical v9 print findings.
#
# Physical v9 print & caliper measurements incorporated:
#   1. Hinge top screw-head entry channel (Front & Back Shell, Z = 56..86 mm):
#      - Widened entry_d from 6.2 -> 7.4 mm (+1.0 mm radial clearance around measured 5.39 mm
#        M3 socket-cap head; eliminates rubbing while keeping 2.3-3.8 mm solid wall to cavity).
#   2. Back Shell wrist-strap lug (Z = -27.0..-18.5 mm):
#      - Reduced vertical Z-height from 10.0 -> 8.5 mm so the 9 mm wristband clip snaps around cleanly.
#   3. Coaxial USB-C lay-in U-slot & hinge-arc-cleared clamping tongue:
#      - Measured silicone USB-C cable: 3.5 mm cord OD, 5.6 mm strain-relief jacket extending 25.8 mm
#        (reaching 3.8 mm into the 5.0 mm bottom dome). Widened usb_exit_d from 5.5 -> 5.8 mm and
#        matched Back Shell clamping tongue (+X tapered (+2.65, 0) -> (+1.50, -7.0), R <= 22.65 mm).
#   4. Double-flat sliding Joystick Cap (MEASURED shaft: Ø 4.00 mm round, 3.04 mm across TWO opposite
#      parallel flats, 3.00 mm unclicked / 2.70 mm clicked -> 0.30 mm real click stroke):
#      - Symmetric double-flat socket: Ø 4.30 mm round, 3.35 mm across opposite parallel flats,
#        3.1 mm deep (Y = -14.3..-17.4 mm) + 0.4 mm entry chamfer.
#      - Stem nose at Y = -14.3 mm (2.4 mm full-wall engagement, 0.60 mm gap = 2x real 0.30 mm click).
#      - Hardware Joystick HAT stand-in shaft updated to matching Ø 4.00 / 3.04 mm double-flat.
#   5. Support-free, flat, wider anti-rocking Back Button Plungers (MEASURED Dual Button caps:
#      Ø 11.55 mm, 3.50 mm unpressed / 2.85 mm pressed = 0.65 mm stroke; flat-card test confirmed):
#      - Removed Ø 9.0 x 0.8 mm round nub -> 100% flat bottom at Y = 13.8..15.0 mm (zero supports,
#        +0.9 mm more internal room inside Back Shell).
#      - Enlarged inner flanges to 24.0 x 17.5 x 1.2 mm (X = ±12.0 mm, 0.5 mm/side to X-rails;
#        Z = 18.2..35.7 mm Lower & 36.3..53.8 mm Upper -> 0.6 mm center gap, 2.4 mm outer capture).
#      - Tighter anti-rocking paddle shafts: 18.3 x 9.3 mm inside 18.8 x 9.8 mm Back Shell holes
#        (0.25 mm/side vs 0.40 mm/side -> cuts max rocking angle nearly in half).
#
# Way back to v9: open versions/case_v09_sliding_joy_cap.f3d.


def _rect_xy(x0, x1, y0, y1, z=0.0):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def _rect_xz(x0, x1, z0, z1, y=0.0):
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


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


def _add_double_flat_xz(sketch, y_mm, z_center, dia, flat_width):
    """Closed symmetric double-flat profile (two opposite parallel flats on -X and +X)."""
    r = dia / 2.0
    xf = flat_width / 2.0
    dz = math.sqrt(max(0.0, r * r - xf * xf))
    pts = sketch.sketchPoints
    sp_tr = pts.add(sk_pt(sketch, ( xf, y_mm, z_center + dz)))
    sp_tl = pts.add(sk_pt(sketch, (-xf, y_mm, z_center + dz)))
    sp_bl = pts.add(sk_pt(sketch, (-xf, y_mm, z_center - dz)))
    sp_br = pts.add(sk_pt(sketch, ( xf, y_mm, z_center - dz)))
    arcs = sketch.sketchCurves.sketchArcs
    lines = sketch.sketchCurves.sketchLines
    arcs.addByThreePoints(sp_tr, sk_pt(sketch, (0.0, y_mm, z_center + r)), sp_tl)
    lines.addByTwoPoints(sp_tl, sp_bl)
    arcs.addByThreePoints(sp_bl, sk_pt(sketch, (0.0, y_mm, z_center - r)), sp_br)
    lines.addByTwoPoints(sp_br, sp_tr)
    return profile_by_area(sketch)


def _add_u_slot_xy(sketch, z_mm, half_w, y_back, y_center):
    """Closed U-slot on XY plane from Y=y_back forward to semicircular end centered at (0, y_center)."""
    p_fl = sk_pt(sketch, (-half_w, y_center, z_mm))
    p_tip = sk_pt(sketch, (0.0, y_center - half_w, z_mm))
    p_fr = sk_pt(sketch, (half_w, y_center, z_mm))
    arc = sketch.sketchCurves.sketchArcs.addByThreePoints(p_fl, p_tip, p_fr)
    lines = sketch.sketchCurves.sketchLines
    p_br = sk_pt(sketch, (half_w, y_back, z_mm))
    p_bl = sk_pt(sketch, (-half_w, y_back, z_mm))
    l1 = lines.addByTwoPoints(arc.endSketchPoint, p_br)
    l2 = lines.addByTwoPoints(l1.endSketchPoint, p_bl)
    lines.addByTwoPoints(l2.endSketchPoint, arc.startSketchPoint)
    return profile_by_area(sketch)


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


def _add_chamfer(component, edges, dist_expr, name):
    if not edges:
        log('WARNING: no edges matched for chamfer', name)
        return None
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    feats = component.features.chamferFeatures
    cin = feats.createInput2()
    cin.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col, vi(dist_expr), True)
    f = feats.add(cin)
    f.name = name
    log('chamfer %r: %d edges, d=%s' % (name, len(edges), dist_expr))
    return f


def run(_context: str):
    need_write('Step 14 builds v10 with caliper-verified hinge bore, 8.5 mm strap lug, 5.8 mm USB-C exit, double-flat Joystick Cap, and flat wider anti-rocking plungers')

    for gname in ['14 v10 caliper verified', '13 v9 sliding joystick cap', '12 v8 cradles and printability']:
        _delete_group_by_name(gname)

    start = timeline().count

    with StepGuard('14 v10 caliper verified'):
        # ---- Update parameters from physical caliper measurements ----
        _set_param('joy_shaft_d', '4 mm', 'MEASURED: Ø 4.00 mm round dia, 3.04 mm across two opposite parallel flats')
        _set_param('joy_shaft_len', '3 mm', 'MEASURED: 3.00 mm unclicked, 2.70 mm clicked (0.30 mm click stroke)')
        _set_param('btn_cap_d', '11.55 mm', 'MEASURED: native Dual Button cap diameter')
        _set_param('usb_exit_d', '5.8 mm', 'v10: clears measured 5.6 mm USB-C strain-relief jacket (25.8 mm boot, 3.5 mm cord)')
        _set_param('plunger_clr', '0.25 mm', 'v10: tighter anti-rocking paddle guide clearance (18.3 x 9.3 in 18.8 x 9.8 holes)')

        sw = pv('stick_w')                   # 24.0
        sh = pv('stick_h')                   # 48.0
        sd = pv('stick_d')                   # 15.0 (14.0 body + 1.0 M5 button)
        sd_body = 14.0                       # STL-VERIFIED: StickS3 body depth at edges
        jw = pv('joy_w')                     # 24.0
        jh = pv('joy_h')                     # 28.63
        jd = pv('joy_d')                     # 13.7
        jcz = pv('joy_center_z')             # 15.97
        jsd = pv('joy_shaft_d')              # 4.0
        jcd = pv('joy_cap_d')                # 24.0
        bw = pv('btn_unit_w')                # 24.0
        bh = pv('btn_unit_h')                # 48.0
        bd = pv('btn_unit_d')                # 8.0
        bp = pv('btn_pitch')                 # 14.0
        bcd = pv('btn_cap_d')                # 11.55
        bch = pv('btn_cap_h')                # 4.0
        boz = pv('btn_offset_z')             # 6.0
        b_low_end = pv('btn_low_from_end')   # 23.0
        sg = pv('stack_gap')                 # 0.6
        cclr = pv('cradle_clr')              # 0.5
        cph = pv('cable_pocket_h')           # 22.0
        usb_d = pv('usb_exit_d')             # 5.8
        usb_y = pv('usb_exit_y')             # -9.9
        clr_xy = pv('clr_xy')                # 2.0
        clr_f = pv('clr_front')              # 2.0
        clr_t = pv('clr_top')                # 0.57
        bpg = pv('back_plunger_gap')         # 2.5
        jod = pv('joy_opening_d')            # 18.0
        p_prot = pv('plunger_protrusion')    # 6.0
        pw = pv('paddle_w')                  # 18.0 (hole width = 18.8; v10 paddle = 18.3)
        ph = pv('paddle_h')                  # 9.0  (hole height = 9.8; v10 paddle = 9.3)
        poff = pv('paddle_offset_z')         # 3.5
        h_pin = pv('hinge_pin_d')            # 3.3
        l_hd = pv('latch_hole_d')            # 2.7
        l_hp = pv('latch_hole_pitch')        # 12.0

        in_x = sw / 2.0 + clr_xy             # 14.0
        in_z0 = -cph                         # -22.0
        in_z1 = sh + jh + clr_t              # 77.20
        in_h_front = in_z1 - in_z0           # 99.20
        back_z1 = boz + bh + cclr            # 54.50
        in_h_back = back_z1 - in_z0          # 76.50
        in_yf = -(sd + clr_f)                # -17.0
        in_yb = sg + bd + bch + bpg          # 15.10

        z_btn_low = boz + b_low_end          # 29.0
        z_btn_high = z_btn_low + bp          # 43.0
        z_pad_low = z_btn_low - poff         # 25.5
        z_pad_high = z_btn_high + poff       # 46.5
        z_joy = sh + jcz                     # 63.97

        # ==============================================================
        # 1. HARDWARE STAND-INS (Official STL + Drawing + Caliper Verified)
        # ==============================================================
        occ_hw = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        hw = occ_hw.component
        hw.name = 'Hardware'

        sk = hw.sketches.add(hw.xYConstructionPlane)
        sk.name = 'sk hw stick'
        add_poly(sk, _rect_xy(-sw / 2.0, sw / 2.0, -sd_body, 0.0, 0.0))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'stick_h', (0, 0, 1), name='hw M5StickS3')
        stick_body = f.bodies.item(0)
        stick_body.name = 'M5StickS3'
        sk.isLightBulbOn = False

        pl_m5b = offset_y_plane(hw, '%f mm' % (-sd_body), name='pl hw m5btn')
        sk = hw.sketches.add(pl_m5b)
        sk.name = 'sk hw m5btn'
        add_poly(sk, _rect_xz(-5.8, 5.8, 9.5, 11.6, -sd_body))
        extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '1 mm', (0, -1, 0), participants=[stick_body], name='hw M5 button')
        sk.isLightBulbOn = False

        pl_top = offset_plane(hw, hw.xYConstructionPlane, 'stick_h', name='pl stick top')
        sk = hw.sketches.add(pl_top)
        sk.name = 'sk hw joy body'
        add_poly(sk, _rect_xy(-jw / 2.0, jw / 2.0, -jd, 0.0, sh))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'joy_h', (0, 0, 1), name='hw Joystick HAT')
        joy_body = f.bodies.item(0)
        joy_body.name = 'Joystick HAT'
        sk.isLightBulbOn = False

        # Measured double-flat shaft: Ø 4.00 mm round, 3.04 mm across two opposite parallel flats, 3.00 mm long
        pl_jf = offset_y_plane(hw, '-joy_d', name='pl joy front')
        sk = hw.sketches.add(pl_jf)
        sk.name = 'sk hw joy shaft'
        prof_shaft = _add_double_flat_xz(sk, -jd, z_joy, jsd, 3.04)
        extrude(hw, prof_shaft, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                'joy_shaft_len', (0, -1, 0), participants=[joy_body], name='hw Joystick Shaft')
        sk.isLightBulbOn = False

        pl_btn_z = offset_plane(hw, hw.xYConstructionPlane, 'btn_offset_z', name='pl btn bottom')
        sk = hw.sketches.add(pl_btn_z)
        sk.name = 'sk hw dual btn'
        add_poly(sk, _rect_xy(-bw / 2.0, bw / 2.0, sg, sg + bd, boz))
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
        add_poly(sk, _rect_xy(-7.0, 7.0, -12.0, 8.0, 0.0))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'cable_pocket_h', (0, 0, -1), name='hw USB-C + Grove Keepout')
        f.bodies.item(0).name = 'Grove Cable Keepout'
        sk.isLightBulbOn = False

        # ==============================================================
        # 2. SCULPTED PALM-GRIP SHELLS (Bottom-up print on Z = -27.0 mm)
        # ==============================================================
        z_bot_dome = in_z0 - 5.0             # -27.0 (5.0 mm solid flat bottom)
        z_pommel = in_z0 + 2.0               # -20.0 (35.5 deg self-supporting flare)
        front_stations = [
            (z_bot_dome, 17.5, 19.5),
            (z_pommel,   22.5, 24.5),
            (6.0,        19.5, 22.5),
            (30.0,       19.0, 22.0),
            (63.0,       22.0, 22.0),
            (80.5,       19.5, 21.0),
            (84.5,       16.0, 17.0),
        ]
        back_stations = [
            (z_bot_dome, 17.5, 19.0),
            (z_pommel,   22.5, 24.0),
            (6.0,        19.5, 21.5),
            (30.0,       19.0, 21.0),
            (63.0,       22.0, 23.0),
            (80.5,       19.5, 21.0),
            (84.5,       16.0, 16.5),
        ]

        hinge_cx = -20.0
        knuckle_d = 7.6
        pocket_d = knuckle_d + 1.0           # 8.6
        entry_d = 7.4                        # v10: +1.0 mm radial clearance around measured 5.39 mm M3 head
        nut_d = 7.0
        latch_x_face = 22.0
        latch_zc = 33.0
        back_outer_y_btn = 21.5
        rail_x = sw / 2.0 + cclr             # 12.5

        # ---- FRONT SHELL ----
        occ_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cf = occ_f.component
        cf.name = 'Front Shell'

        bf = _loft_stations(cf, front_stations, -1.0, 'f', 'front palm loft')
        bf.name = 'Front Shell'

        pl_iz0 = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % in_z0, name='pl front in z0')
        sk = cf.sketches.add(pl_iz0)
        sk.name = 'sk front cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, in_yf, 0.0, in_z0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h_front, (0, 0, 1), participants=[bf], name='front cavity')
        sk.isLightBulbOn = False

        # Coaxial USB-C lay-in U-slot (5.8 mm wide for measured 5.6 mm cable boot, centered at Y=-9.9)
        pl_fusb = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (in_z0 + 1.0), name='pl front usb slot')
        sk = cf.sketches.add(pl_fusb)
        sk.name = 'sk front usb slot'
        prof_uslot = _add_u_slot_xy(sk, in_z0 + 1.0, usb_d / 2.0, 1.0, usb_y)
        extrude(cf, prof_uslot, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, -1), participants=[bf], name='front usb u-slot')
        sk.isLightBulbOn = False

        pl_fw = offset_y_plane(cf, '-26 mm', name='pl front joy cut')
        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front joy opening'
        add_circle(sk, (0.0, -26.0, z_joy), jod, 'joy_opening_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '11 mm', (0, 1, 0), participants=[bf], name='front joy opening')
        sk.isLightBulbOn = False

        z_f_shelf = -cclr                    # -0.5
        pl_fr_y = offset_y_plane(cf, '%f mm' % (-0.2), name='pl front xrails')
        for side_name, x_wall, x_in in [('left', -in_x, -rail_x), ('right', in_x, rail_x)]:
            sk = cf.sketches.add(pl_fr_y)
            sk.name = 'sk front xrail %s' % side_name
            dx_r = abs(x_wall - x_in)
            add_poly(sk, [
                (x_wall, -0.2, z_f_shelf - dx_r),
                (x_in,   -0.2, z_f_shelf),
                (x_in,   -0.2, in_z1),
                (x_wall, -0.2, in_z1),
            ])
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (abs(in_yf) - 0.2), (0, -1, 0), participants=[bf],
                    name='front xrail %s' % side_name)
            sk.isLightBulbOn = False

        for side_name, x_wall, x_in in [('left', -in_x, -8.5), ('right', in_x, 8.5)]:
            sk = cf.sketches.add(pl_fr_y)
            sk.name = 'sk front zshelf %s' % side_name
            dx_s = abs(x_wall - x_in)
            add_poly(sk, [
                (x_wall, -0.2, z_f_shelf - 1.5 - dx_s),
                (x_in,   -0.2, z_f_shelf - 1.5),
                (x_in,   -0.2, z_f_shelf),
                (x_wall, -0.2, z_f_shelf),
            ])
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (sd_body + cclr - 0.2), (0, -1, 0), participants=[bf],
                    name='front zshelf %s' % side_name)
            sk.isLightBulbOn = False

        y_datum = -(sd_body + cclr)          # -14.5
        dy_rib = abs(in_yf - y_datum)        # 2.5
        for side_name, x_start, direction in [('left', -in_x, (1, 0, 0)), ('right', in_x, (-1, 0, 0))]:
            pl_rib = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % x_start,
                                  name='pl front yrib %s' % side_name)
            sk = cf.sketches.add(pl_rib)
            sk.name = 'sk front yrib %s' % side_name
            add_poly(sk, [
                (x_start, in_yf,   z_f_shelf - dy_rib),
                (x_start, y_datum, z_f_shelf),
                (x_start, y_datum, in_z1),
                (x_start, in_yf,   in_z1),
            ])
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '3.5 mm', direction, participants=[bf], name='front yrib %s' % side_name)
            sk.isLightBulbOn = False

        # Flush-recessed -X spine hinge (Front Shell)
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

        # Widened Ø 7.4 mm screw-head entry channel (Z = 56..86 mm)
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

        # Bottom 50 deg hinge-opening relief bevel on -X pommel (top Z=56..86 is already cleared by Ø 7.4 mm entry bore)
        for rname, rz0, rlen in [('bot', -28.0, 38.0)]:
            pl_hr = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % rz0, name='pl f hinge relief %s' % rname)
            sk = cf.sketches.add(pl_hr)
            sk.name = 'sk f hinge relief %s' % rname
            add_poly(sk, [
                (hinge_cx,       0.5,  rz0),
                (hinge_cx - 5.0, 0.5,  rz0),
                (hinge_cx - 5.0, -6.0, rz0),
                (hinge_cx,       0.0,  rz0),
            ])
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % rlen, (0, 0, 1), participants=[bf], name='f hinge relief %s' % rname)
            sk.isLightBulbOn = False

        pl_fl_y = offset_y_plane(cf, '-0.5 mm', name='pl f latch y')
        sk = cf.sketches.add(pl_fl_y)
        sk.name = 'sk f latch pad'
        add_poly(sk, [
            (16.0, -0.5, latch_zc - 11.0 - (latch_x_face - 16.0)),
            (latch_x_face, -0.5, latch_zc - 11.0),
            (latch_x_face, -0.5, latch_zc + 11.0),
            (16.0, -0.5, latch_zc + 11.0),
        ])
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '15.5 mm', (0, -1, 0), participants=[bf], name='f latch pad')
        sk.isLightBulbOn = False

        pl_rxe = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % latch_x_face, name='pl f latch face')
        for idx, zh in enumerate([latch_zc - l_hp / 2.0, latch_zc + l_hp / 2.0]):
            sk = cf.sketches.add(pl_rxe)
            sk.name = 'sk f latch hole %d' % idx
            add_circle(sk, (latch_x_face, -8.5, zh), l_hd, 'latch_hole_d')
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '9 mm', (-1, 0, 0), participants=[bf], name='f latch hole %d' % idx)
            sk.isLightBulbOn = False

        # ---- BACK SHELL ----
        occ_b = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cb = occ_b.component
        cb.name = 'Back Shell'

        bb = _loft_stations(cb, back_stations, 1.0, 'b', 'back palm loft')
        bb.name = 'Back Shell'

        pl_biz0 = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % in_z0, name='pl back in z0')
        sk = cb.sketches.add(pl_biz0)
        sk.name = 'sk back cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, 0.0, in_yb, in_z0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h_back, (0, 0, 1), participants=[bb], name='back cavity')
        sk.isLightBulbOn = False

        # Hinge-arc-cleared USB-C clamping tongue matching 5.8 mm U-slot (R <= 22.65 mm around (-20, 0))
        pl_bt = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_bot_dome, name='pl back usb tongue')
        sk = cb.sketches.add(pl_bt)
        sk.name = 'sk back usb tongue'
        add_poly(sk, [
            (-2.65,  2.5,  z_bot_dome),
            ( 2.65,  2.5,  z_bot_dome),
            ( 2.65,  0.0,  z_bot_dome),
            ( 1.50, -7.0,  z_bot_dome),
            (-2.65, -7.0,  z_bot_dome),
        ])
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bb], name='back usb clamping tongue')
        sk.isLightBulbOn = False

        # Flush lower-back wrist-strap lug: Z-height reduced 10.0 -> 8.5 mm (Z=-27.0..-18.5) for 9 mm clip
        sk = cb.sketches.add(pl_bt)
        sk.name = 'sk wrist strap lug'
        add_poly(sk, _rect_xy(-9.0, 9.0, 15.5, 31.0, z_bot_dome))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '8.5 mm', (0, 0, 1), participants=[bb], name='wrist strap lug')
        sk.isLightBulbOn = False

        pl_ss = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % (z_bot_dome - 1.0), name='pl strap slot')
        sk = cb.sketches.add(pl_ss)
        sk.name = 'sk strap slot'
        add_poly(sk, _rect_xy(-5.0, 5.0, 22.5, 27.5, z_bot_dome - 1.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10.5 mm', (0, 0, 1), participants=[bb], name='wrist strap slot')
        sk.isLightBulbOn = False

        lug_outer_edges = [
            e for e in bb.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
            and abs(e.startVertex.geometry.x / MM - e.endVertex.geometry.x / MM) < 0.05
            and abs(e.startVertex.geometry.y / MM - e.endVertex.geometry.y / MM) < 0.05
            and abs(abs(e.startVertex.geometry.x / MM) - 9.0) < 0.1
            and abs(e.startVertex.geometry.y / MM - 31.0) < 0.1
        ]
        _add_fillet(cb, lug_outer_edges, '2.5 mm', 'wrist strap lug outer fillet')

        # Offset back button paddle holes (18.8 x 9.8 mm at Z=25.5 & 46.5 mm -> 11.2 mm PETG bridge)
        pl_bw = offset_y_plane(cb, '26 mm', name='pl back btn cut')
        hw_cut = pw + 0.8                    # 18.8 mm (matches v8/v9; v10 paddles are 18.3 mm -> 0.25 mm/side)
        hh_cut = ph + 0.8                    # 9.8 mm  (matches v8/v9; v10 paddles are 9.3 mm -> 0.25 mm/side)
        for label, zp in [('lower', z_pad_low), ('upper', z_pad_high)]:
            sk = cb.sketches.add(pl_bw)
            sk.name = 'sk back paddle hole %s' % label
            add_poly(sk, _rect_xz(-hw_cut / 2.0, hw_cut / 2.0, zp - hh_cut / 2.0, zp + hh_cut / 2.0, 26.0))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '14 mm', (0, -1, 0), participants=[bb], name='back paddle hole %s' % label)
            sk.isLightBulbOn = False

        z_b_shelf = boz - cclr               # 5.5
        pl_br_y = offset_y_plane(cb, '0.2 mm', name='pl back xrails')
        for side_name, x_wall, x_in in [('left', -in_x, -rail_x), ('right', in_x, rail_x)]:
            sk = cb.sketches.add(pl_br_y)
            sk.name = 'sk back xrail %s' % side_name
            dx_r = abs(x_wall - x_in)
            add_poly(sk, [
                (x_wall, 0.2, z_b_shelf - dx_r),
                (x_in,   0.2, z_b_shelf),
                (x_in,   0.2, back_z1),
                (x_wall, 0.2, back_z1),
            ])
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (in_yb - 0.2), (0, 1, 0), participants=[bb],
                    name='back xrail %s' % side_name)
            sk.isLightBulbOn = False

        for side_name, x_wall, x_in in [('left', -in_x, -7.5), ('right', in_x, 7.5)]:
            sk = cb.sketches.add(pl_br_y)
            sk.name = 'sk back zshelf %s' % side_name
            dx_s = abs(x_wall - x_in)
            add_poly(sk, [
                (x_wall, 0.2, z_b_shelf - 1.5 - dx_s),
                (x_in,   0.2, z_b_shelf - 1.5),
                (x_in,   0.2, z_b_shelf),
                (x_wall, 0.2, z_b_shelf),
            ])
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '9.8 mm', (0, 1, 0), participants=[bb],
                    name='back zshelf %s' % side_name)
            sk.isLightBulbOn = False

        # Flush-recessed -X spine hinge (Back Shell)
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

        # Widened Ø 7.4 mm screw-head entry channel (Z = 56..86 mm)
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

        # Bottom 50 deg hinge-opening relief bevel on -X pommel (top Z=56..86 is already cleared by Ø 7.4 mm entry bore)
        for rname, rz0, rlen in [('bot', -28.0, 38.0)]:
            pl_hr = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % rz0, name='pl b hinge relief %s' % rname)
            sk = cb.sketches.add(pl_hr)
            sk.name = 'sk b hinge relief %s' % rname
            add_poly(sk, [
                (hinge_cx,       -0.5, rz0),
                (hinge_cx - 5.0, -0.5, rz0),
                (hinge_cx - 5.0,  6.0, rz0),
                (hinge_cx,        0.0, rz0),
            ])
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % rlen, (0, 0, 1), participants=[bb], name='b hinge relief %s' % rname)
            sk.isLightBulbOn = False

        pl_bl_y = offset_y_plane(cb, '0.5 mm', name='pl b latch y')
        sk = cb.sketches.add(pl_bl_y)
        sk.name = 'sk b latch pad'
        add_poly(sk, [
            (16.0, 0.5, latch_zc - 11.0 - (latch_x_face - 16.0)),
            (latch_x_face, 0.5, latch_zc - 11.0),
            (latch_x_face, 0.5, latch_zc + 11.0),
            (16.0, 0.5, latch_zc + 11.0),
        ])
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '15.0 mm', (0, 1, 0), participants=[bb], name='b latch pad')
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
        # 3. SUPPORT-FREE DOUBLE-FLAT SLIDING JOYSTICK CAP (13.7 mm tall)
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        # Stem nose at Y = -14.3 mm (2.4 mm full engagement on 3.0 mm shaft; 0.60 mm gap = 2x real 0.30 mm click)
        y_stem_tip = -14.3
        r_pad = jcd / 2.0                    # 12.0
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk joy cap v10 revolve'
        rev_pts = [
            (0.0, y_stem_tip, z_joy + 0.0),
            (0.0, y_stem_tip, z_joy + 3.75),         # Ø 7.5 mm beefy nose
            (0.0, -17.5,      z_joy + 4.25),         # Ø 8.5 mm stem
            (0.0, -23.7,      z_joy + 4.25),         # clears Front Shell peak (-22.82) + click
            (0.0, -25.7,      z_joy + r_pad),        # Ø 24 mm beveled underside (zero overhang thumb-down)
            (0.0, -27.2,      z_joy + r_pad),        # 1.5 mm outer pad rim
            (0.0, -28.0,      z_joy + r_pad - 0.8),  # 0.8 mm x 45 deg bed chamfer
            (0.0, -28.0,      z_joy + r_pad - 2.5),  # 1.7 mm flat bed-contact ring
            (0.0, -27.0,      z_joy + r_pad - 3.5),  # 1.0 mm x 45 deg concave thumb dish
            (0.0, -27.0,      z_joy + 0.0),          # flat dish center
        ]
        rev_lines = add_poly(sk_rev, rev_pts)
        axis_line = rev_lines[-1]
        revs = cjc.features.revolveFeatures
        rin = revs.createInput(profile_by_area(sk_rev), axis_line,
                               adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin.setAngleExtent(False, vi('360 deg'))
        f_rev = revs.add(rin)
        f_rev.name = 'joy cap v10 revolve'
        bjc = f_rev.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk_rev.isLightBulbOn = False

        # Symmetric double-flat socket: Ø 4.30 mm round, 3.35 mm across opposite parallel flats, 3.1 mm deep
        pl_js = offset_y_plane(cjc, '%f mm' % y_stem_tip, name='pl joy v10 stem tip')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy v10 double-flat socket'
        prof_df = _add_double_flat_xz(sk, y_stem_tip, z_joy, 4.30, 3.35)
        extrude(cjc, prof_df, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3.1 mm', (0, -1, 0), participants=[bjc], name='joy v10 double-flat socket')
        sk.isLightBulbOn = False

        sock_rim_edges = [
            e for e in bjc.edges
            if abs(e.startVertex.geometry.y / MM - y_stem_tip) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_stem_tip) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM,
                           e.startVertex.geometry.z / MM - z_joy) < 2.6
        ]
        _add_chamfer(cjc, sock_rim_edges, '0.4 mm', 'joy v10 socket entry chamfer')

        # ==============================================================
        # 4. SUPPORT-FREE FLAT, WIDER ANTI-ROCKING BACK BUTTON PLUNGERS
        # ==============================================================
        y_flange0 = 13.8                     # 100% flat inner face (zero nub, zero supports, +0.9 mm room)
        flange_t = 1.2                       # Y = 13.8..15.0 (0.1 mm clear of 15.1 inner back wall)
        flange_w = 24.0                      # X = -12.0..+12.0 (0.5 mm/side to Back Shell X-rails)
        y_pad0 = y_flange0 + flange_t        # 15.0
        y_tip = back_outer_y_btn + p_prot    # 27.5
        pad_len = y_tip - y_pad0             # 12.5
        pw_v10 = 18.3                        # 0.25 mm/side clearance in 18.8 mm hole (anti-rocking)
        ph_v10 = 9.3                         # 0.25 mm/side clearance in 9.8 mm hole (anti-rocking)

        plunger_specs = [
            ('Upper Button Plunger', z_pad_high, 36.3, 53.8, True),
            ('Lower Button Plunger', z_pad_low,  18.2, 35.7, False),
        ]
        for cname, z_pad, zf0, zf1, add_ridge in plunger_specs:
            occ_p = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cp = occ_p.component
            cp.name = cname

            pl_f = offset_y_plane(cp, '%f mm' % y_flange0, name='pl flange')
            sk = cp.sketches.add(pl_f)
            sk.name = 'sk flange'
            add_poly(sk, _rect_xz(-flange_w / 2.0, flange_w / 2.0, zf0, zf1, y_flange0))
            f = extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % flange_t, (0, 1, 0), name='paddle flange')
            bp_body = f.bodies.item(0)
            bp_body.name = cname
            sk.isLightBulbOn = False

            pl_c = offset_y_plane(cp, '%f mm' % y_pad0, name='pl paddle')
            sk = cp.sketches.add(pl_c)
            sk.name = 'sk paddle'
            add_poly(sk, _rect_xz(-pw_v10 / 2.0, pw_v10 / 2.0, z_pad - ph_v10 / 2.0, z_pad + ph_v10 / 2.0, y_pad0))
            extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % pad_len, (0, 1, 0), participants=[bp_body], name='paddle body')
            sk.isLightBulbOn = False

            if add_ridge:
                z_ridge = z_pad + 1.5        # 48.0 mm
                pl_t = offset_y_plane(cp, '%f mm' % y_tip, name='pl ridge')
                sk = cp.sketches.add(pl_t)
                sk.name = 'sk tactile ridge'
                add_poly(sk, _rect_xz(-6.0, 6.0, z_ridge - 1.25, z_ridge + 1.25, y_tip))
                extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '1.8 mm', (0, 1, 0), participants=[bp_body], name='tactile ridge')
                sk.isLightBulbOn = False

            tip_edges = [
                e for e in bp_body.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
                and abs(e.startVertex.geometry.y / MM - y_tip) < 0.2
                and abs(e.endVertex.geometry.y / MM - y_tip) < 0.2
                and (abs(abs(e.startVertex.geometry.x / MM) - pw_v10 / 2.0) < 0.2
                     or abs(abs(e.startVertex.geometry.z / MM - z_pad) - ph_v10 / 2.0) < 0.2)
            ]
            _add_fillet(cp, tip_edges, '1.5 mm', '%s tip rim fillet' % cname)

        design.activateRootComponent()

    group_since(start, '14 v10 caliper verified')
    for label, _occ, b in visible_solids():
        log(label, 'vol=', round(volume_mm3(b), 2), 'bbox=', bbox_mm(b))
