# Step 15 (v11): +18 mm longer palm grip, captive Ø 16 mm compact Joystick Cap + snap-on Ø 24 mm
# 12-ribbed high-grip crown (tighter Ø 17.0 mm snow-blocking opening), +1.5 mm back-button
# depression space, anti-rotation 5.75 mm M3 hex locknut trap, and flush 8.5 mm wrist-strap lug.
#
# Key v11 changes (all physical v10 findings addressed):
#   1. +18.0 mm (~0.71") longer palm handle (111.5 -> 129.5 mm / 5.10"):
#      - cable_pocket_h: 22.0 -> 40.0 mm (Z = -40..0 mm; flat bottom at Z = -45.0 mm).
#      - Thumb (Z = 63.97) and back paddles (Z = 25.5 & 46.5) stay in exact comfortable spots while
#        the lower palm & pinky pommel fill the heel of the gloved hand like a ski-pole grip.
#      - Entire 25.8 mm USB-C plug/boot stays inside the 40 mm pocket; only the 3.5 mm cord exits
#        through a tighter 4.5 mm U-slot & hinge-arc clamping tongue (better snow seal).
#   2. Captive Joystick Cap (cannot fall out) + TWO zero-support thumb options on one Front Shell:
#      - Front Shell opening tightened 18.0 -> 17.0 mm (less snow entry!).
#      - Front Y-datum ribs stop at Z = 48.0 mm; X-rails step back to Y = -14.1 mm above Z = 48.0 mm,
#        giving the Ø 19.6 mm captive flange ±4.20 mm radial slide travel in every direction.
#      - Option 1 (Joystick Cap): 1-piece compact Ø 16.0 mm cup (deep 2.4 mm concave bowl) with
#        Ø 19.6 x 2.4 mm captive inner flange (passes straight through Ø 17.0 mm hole during
#        assembly; acts as snow baffle; eliminates stub-shaft rocking; double-flat Ø 4.30 / 3.35 mm
#        socket; 0.60 mm gap = 2x real 0.30 mm click). Prints flange-down, ZERO supports.
#      - Option 2 (Joystick Cap Wide Crown): snap-on Ø 24.0 mm crown (deep 2.8 mm bowl + 12 raised
#        radial thumb-grip ribs) pressing snugly onto Option 1 outside Front Shell. ZERO supports.
#   3. +1.5 mm more back-button depression space ("give"):
#      - back_plunger_gap: 2.5 -> 4.0 mm (in_yb: 15.1 -> 16.6 mm; Back Shell outer back loft +1.5 mm).
#      - Flat 24.0 x 17.5 x 1.2 mm plunger flanges shift to Y = 15.2..16.4 mm (+1.4 mm more give,
#        zero preload, zero supports); anti-rocking 18.2 x 9.2 mm shafts (0.30 mm/side).
#   4. Anti-rotation M3 hex locknut trap (Front & Back Shell, Z = 4.5..10.0 mm):
#      - 5.75 mm across-flats hex pocket with parallel Y = ±2.875 mm side-entry walls and 60 deg +X
#        V-seat locks a standard 5.5 mm DIN 985 M3 locknut dead-solid while tightening the M3x55 screw.
#      - Ø 3.5 mm screw-tail bore (Z = 0.0..4.5 mm) keeps the screw tip recessed inside the case.
#   5. Wrist-strap lug at new bottom (Z = -45.0..-36.5 mm, 8.5 mm tall for 9 mm clip, flush slot).
#
# Way back to v10: open versions/case_v10_caliper_verified.f3d.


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
    pts = sketch.sketchPoints
    sp_fl = pts.add(sk_pt(sketch, (-half_w, y_center, z_mm)))
    sp_fr = pts.add(sk_pt(sketch, ( half_w, y_center, z_mm)))
    sp_br = pts.add(sk_pt(sketch, ( half_w, y_back, z_mm)))
    sp_bl = pts.add(sk_pt(sketch, (-half_w, y_back, z_mm)))
    sketch.sketchCurves.sketchArcs.addByThreePoints(
        sp_fl, sk_pt(sketch, (0.0, y_center - half_w, z_mm)), sp_fr)
    lines = sketch.sketchCurves.sketchLines
    lines.addByTwoPoints(sp_fr, sp_br)
    lines.addByTwoPoints(sp_br, sp_bl)
    lines.addByTwoPoints(sp_bl, sp_fl)
    return profile_by_area(sketch)


def _hex_trap_pts_xy(cx, af, x_open_left, z_mm):
    """Side-entry M3 hex nut trap polygon: parallel flats at Y = ±af/2, 60 deg +X V-nose."""
    half_af = af / 2.0                       # 2.875
    r_hex = half_af / math.cos(math.radians(30.0))       # 3.3198
    x_corner = half_af * math.tan(math.radians(30.0))    # 1.6599
    return [
        (x_open_left,    -half_af, z_mm),
        (cx + x_corner,  -half_af, z_mm),
        (cx + r_hex,      0.0,     z_mm),
        (cx + x_corner,   half_af, z_mm),
        (x_open_left,     half_af, z_mm),
    ]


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
    need_write('Step 15 builds v11 (+18 mm palm grip, captive Joystick Cap + wide crown, +1.5 mm button give, M3 hex nut trap)')

    for gname in ['15 v11 captive joy and hex nut', '14 v10 caliper verified',
                  '13 v9 sliding joystick cap', '12 v8 cradles and printability']:
        _delete_group_by_name(gname)

    start = timeline().count

    with StepGuard('15 v11 captive joy and hex nut'):
        _set_param('cable_pocket_h', '40 mm', 'v11: +18 mm longer palm grip (129.5 mm total); keeps entire 25.8 mm USB-C boot inside')
        _set_param('usb_exit_d', '4.5 mm', 'v11: tighter snow-blocking exit for 3.5 mm cord (+ silicone tape wrap)')
        _set_param('joy_opening_d', '17 mm', 'v11: tighter snow-blocking opening; passes Ø 16.0 mm compact captive cap')
        _set_param('back_plunger_gap', '4 mm', 'v11: +1.5 mm more back-button depression space -> in_yb = 16.6 mm')
        _set_param('plunger_clr', '0.3 mm', 'v11: smooth anti-rocking paddle guide clearance (18.2 x 9.2 in 18.8 x 9.8 holes)')

        sw = pv('stick_w')                   # 24.0
        sh = pv('stick_h')                   # 48.0
        sd = pv('stick_d')                   # 15.0
        sd_body = 14.0
        jw = pv('joy_w')                     # 24.0
        jh = pv('joy_h')                     # 28.63
        jd = pv('joy_d')                     # 13.7
        jcz = pv('joy_center_z')             # 15.97
        jsd = pv('joy_shaft_d')              # 4.0
        jcd = pv('joy_cap_d')                # 24.0 (used for Wide Crown)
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
        cph = pv('cable_pocket_h')           # 40.0
        usb_d = pv('usb_exit_d')             # 4.5
        usb_y = pv('usb_exit_y')             # -9.9
        clr_xy = pv('clr_xy')                # 2.0
        clr_f = pv('clr_front')              # 2.0
        clr_t = pv('clr_top')                # 0.57
        bpg = pv('back_plunger_gap')         # 4.0
        jod = pv('joy_opening_d')            # 17.0
        p_prot = pv('plunger_protrusion')    # 6.0
        pw = pv('paddle_w')                  # 18.0
        ph = pv('paddle_h')                  # 9.0
        poff = pv('paddle_offset_z')         # 3.5
        h_pin = pv('hinge_pin_d')            # 3.3
        l_hd = pv('latch_hole_d')            # 2.7
        l_hp = pv('latch_hole_pitch')        # 12.0

        in_x = sw / 2.0 + clr_xy             # 14.0
        in_z0 = -cph                         # -40.0
        in_z1 = sh + jh + clr_t              # 77.20
        in_h_front = in_z1 - in_z0           # 117.20
        back_z1 = boz + bh + cclr            # 54.50
        in_h_back = back_z1 - in_z0          # 94.50
        in_yf = -(sd + clr_f)                # -17.0
        in_yb = sg + bd + bch + bpg          # 16.60

        z_btn_low = boz + b_low_end          # 29.0
        z_btn_high = z_btn_low + bp          # 43.0
        z_pad_low = z_btn_low - poff         # 25.5
        z_pad_high = z_btn_high + poff       # 46.5
        z_joy = sh + jcz                     # 63.97

        # ==============================================================
        # 1. HARDWARE STAND-INS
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
        # 2. SCULPTED PALM-GRIP SHELLS (+18 mm longer handle, Z = -45..84.5 mm)
        # ==============================================================
        z_bot_dome = in_z0 - 5.0             # -45.0 (5.0 mm solid flat bottom)
        z_pommel = in_z0 + 2.0               # -38.0 (35.5 deg self-supporting flare)
        front_stations = [
            (z_bot_dome, 17.5, 19.5),
            (z_pommel,   22.5, 24.5),
            (-18.0,      21.0, 23.5),
            (6.0,        19.5, 22.5),
            (30.0,       19.0, 22.0),
            (63.0,       22.0, 22.0),
            (80.5,       19.5, 21.0),
            (84.5,       16.0, 17.0),
        ]
        back_stations = [
            (z_bot_dome, 17.5, 20.5),
            (z_pommel,   22.5, 25.5),
            (-18.0,      21.0, 24.0),
            (6.0,        19.5, 23.0),
            (30.0,       19.0, 22.5),
            (63.0,       22.0, 24.5),
            (80.5,       19.5, 22.5),
            (84.5,       16.0, 18.0),
        ]

        hinge_cx = -20.0
        knuckle_d = 7.6
        pocket_d = knuckle_d + 1.0           # 8.6
        entry_d = 7.4                        # +1.0 mm radial clearance around 5.39 mm M3 head
        hex_af = 5.75                        # anti-rotation M3 hex locknut trap (5.50 mm nut + 0.25)
        tail_d = 3.5                         # M3 screw tail clearance below hex trap (Z=0..4.5)
        latch_x_face = 22.0
        latch_zc = 33.0
        back_outer_y_btn = 23.0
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

        # Coaxial 4.5 mm USB-C cord lay-in U-slot through flat bottom dome (Y = 0..-9.9 mm)
        pl_fusb = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (in_z0 + 1.0), name='pl front usb slot')
        sk = cf.sketches.add(pl_fusb)
        sk.name = 'sk front usb slot'
        prof_uslot = _add_u_slot_xy(sk, in_z0 + 1.0, usb_d / 2.0, 1.0, usb_y)
        extrude(cf, prof_uslot, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, -1), participants=[bf], name='front usb u-slot')
        sk.isLightBulbOn = False

        # Tighter Ø 17.0 mm snow-blocking joystick opening (passes Ø 16.0 mm compact captive cap)
        pl_fw = offset_y_plane(cf, '-26 mm', name='pl front joy cut')
        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front joy opening'
        add_circle(sk, (0.0, -26.0, z_joy), jod, 'joy_opening_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '11 mm', (0, 1, 0), participants=[bf], name='front joy opening')
        sk.isLightBulbOn = False

        # Local 1.0 mm ceiling relief for captive flange top edge at extreme +4.0 mm upward slide
        # (Z = 77.2..78.2, X = -10.5..+10.5, Y = -17.0..-14.1; HAT Z-stop stays at Z = 77.2)
        pl_frel = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (in_z1 - 0.5),
                               name='pl front flange relief')
        sk = cf.sketches.add(pl_frel)
        sk.name = 'sk front flange relief'
        add_poly(sk, _rect_xy(-10.5, 10.5, in_yf, -14.1, in_z1 - 0.5))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '1.5 mm', (0, 0, 1), participants=[bf], name='front flange ceiling relief')
        sk.isLightBulbOn = False

        # X-rails: full depth Y=-17..-0.2 along M5StickS3 (Z=-0.5..48.0), stepped back to Y=-13.8..-0.2
        # above Z=48.0 so the Ø 19.6 mm captive joystick flange slides ±4.20 mm cleanly across X=±14.0!
        z_f_shelf = -cclr                    # -0.5
        pl_fr_y = offset_y_plane(cf, '%f mm' % (-0.2), name='pl front xrails')
        for side_name, x_wall, x_in in [('left', -in_x, -rail_x), ('right', in_x, rail_x)]:
            dx_r = abs(x_wall - x_in)
            # Lower full-depth X-rail (Z = -0.5..48.0, Y = -17.0..-0.2)
            sk = cf.sketches.add(pl_fr_y)
            sk.name = 'sk front xrail low %s' % side_name
            add_poly(sk, [
                (x_wall, -0.2, z_f_shelf - dx_r),
                (x_in,   -0.2, z_f_shelf),
                (x_in,   -0.2, sh),
                (x_wall, -0.2, sh),
            ])
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (abs(in_yf) - 0.2), (0, -1, 0), participants=[bf],
                    name='front xrail low %s' % side_name)
            sk.isLightBulbOn = False

            # Upper stepped-back X-rail (Z = 48.0..77.2, Y = -13.8..-0.2) — holds HAT, clears flange + click
            sk = cf.sketches.add(pl_fr_y)
            sk.name = 'sk front xrail hi %s' % side_name
            add_poly(sk, [
                (x_wall, -0.2, sh),
                (x_in,   -0.2, sh),
                (x_in,   -0.2, in_z1),
                (x_wall, -0.2, in_z1),
            ])
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '13.6 mm', (0, -1, 0), participants=[bf],
                    name='front xrail hi %s' % side_name)
            sk.isLightBulbOn = False

        # Bottom Z-support shelves at Z=-0.5 (17.0 mm plug channel X=-8.5..+8.5) w/ 45 deg -Z underside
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

        # Front edge Y-datum ribs along M5StickS3 (Z=-0.5..48.0, Y=-17.0..-14.5) — stops below flange pocket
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
                (x_start, y_datum, sh),
                (x_start, in_yf,   sh),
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

        pl_htop = offset_plane(cf, cf.xYConstructionPlane, '56 mm', name='pl f hinge entry')
        sk = cf.sketches.add(pl_htop)
        sk.name = 'sk f hinge entry'
        add_circle(sk, (hinge_cx, 0.0, 56.0), entry_d)
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '30 mm', (0, 0, 1), participants=[bf], name='f hinge entry bore')
        sk.isLightBulbOn = False

        # Anti-rotation M3 hex locknut trap (Z = 4.5..10.0 mm) + Ø 3.5 mm tail bore (Z = 0.0..4.5 mm)
        pl_ftail = offset_plane(cf, cf.xYConstructionPlane, '0 mm', name='pl f nut tail')
        sk = cf.sketches.add(pl_ftail)
        sk.name = 'sk f nut tail bore'
        add_circle(sk, (hinge_cx, 0.0, 0.0), tail_d)
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bf], name='f nut tail bore')
        sk.isLightBulbOn = False

        pl_fhex = offset_plane(cf, cf.xYConstructionPlane, '4.5 mm', name='pl f hex trap')
        sk = cf.sketches.add(pl_fhex)
        sk.name = 'sk f hex nut trap'
        add_poly(sk, _hex_trap_pts_xy(hinge_cx, hex_af, -26.0, 4.5))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5.5 mm', (0, 0, 1), participants=[bf], name='f hex nut trap')
        sk.isLightBulbOn = False

        # Bottom 50 deg hinge-opening relief bevel along -X lower palm & pommel (Z = -46..+10 mm)
        pl_fhr = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (z_bot_dome - 1.0), name='pl f hinge relief bot')
        sk = cf.sketches.add(pl_fhr)
        sk.name = 'sk f hinge relief bot'
        add_poly(sk, [
            (hinge_cx,       0.5,  z_bot_dome - 1.0),
            (hinge_cx - 5.0, 0.5,  z_bot_dome - 1.0),
            (hinge_cx - 5.0, -6.0, z_bot_dome - 1.0),
            (hinge_cx,       0.0,  z_bot_dome - 1.0),
        ])
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (10.0 - (z_bot_dome - 1.0)), (0, 0, 1), participants=[bf], name='f hinge relief bot')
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

        # Hinge-arc-cleared USB-C clamping tongue matching 4.5 mm U-slot (R <= 22.00 mm around (-20, 0))
        pl_bt = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_bot_dome, name='pl back usb tongue')
        sk = cb.sketches.add(pl_bt)
        sk.name = 'sk back usb tongue'
        add_poly(sk, [
            (-2.00,  2.5,   z_bot_dome),
            ( 2.00,  2.5,   z_bot_dome),
            ( 2.00,  0.0,   z_bot_dome),
            ( 0.55, -7.65,  z_bot_dome),
            (-2.00, -7.65,  z_bot_dome),
        ])
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bb], name='back usb clamping tongue')
        sk.isLightBulbOn = False

        # Flush lower-back wrist-strap lug at Z=-45.0..-36.5 mm (8.5 mm tall, flush slot cut = ZERO overhang)
        sk = cb.sketches.add(pl_bt)
        sk.name = 'sk wrist strap lug'
        add_poly(sk, _rect_xy(-9.0, 9.0, 17.0, 32.5, z_bot_dome))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '8.5 mm', (0, 0, 1), participants=[bb], name='wrist strap lug')
        sk.isLightBulbOn = False

        pl_ss = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % (z_bot_dome - 1.0), name='pl strap slot')
        sk = cb.sketches.add(pl_ss)
        sk.name = 'sk strap slot'
        add_poly(sk, _rect_xy(-5.0, 5.0, 24.0, 29.0, z_bot_dome - 1.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '9.5 mm', (0, 0, 1), participants=[bb], name='wrist strap slot')
        sk.isLightBulbOn = False

        lug_outer_edges = [
            e for e in bb.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
            and abs(e.startVertex.geometry.x / MM - e.endVertex.geometry.x / MM) < 0.05
            and abs(e.startVertex.geometry.y / MM - e.endVertex.geometry.y / MM) < 0.05
            and abs(abs(e.startVertex.geometry.x / MM) - 9.0) < 0.1
            and abs(e.startVertex.geometry.y / MM - 32.5) < 0.1
        ]
        _add_fillet(cb, lug_outer_edges, '2.5 mm', 'wrist strap lug outer fillet')

        # Offset back button paddle holes (18.8 x 9.8 mm at Z=25.5 & 46.5 mm)
        pl_bw = offset_y_plane(cb, '28 mm', name='pl back btn cut')
        hw_cut = pw + 0.8                    # 18.8 mm
        hh_cut = ph + 0.8                    # 9.8 mm
        for label, zp in [('lower', z_pad_low), ('upper', z_pad_high)]:
            sk = cb.sketches.add(pl_bw)
            sk.name = 'sk back paddle hole %s' % label
            add_poly(sk, _rect_xz(-hw_cut / 2.0, hw_cut / 2.0, zp - hh_cut / 2.0, zp + hh_cut / 2.0, 28.0))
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

        pl_btop = offset_plane(cb, cb.xYConstructionPlane, '56 mm', name='pl b hinge entry')
        sk = cb.sketches.add(pl_btop)
        sk.name = 'sk b hinge entry'
        add_circle(sk, (hinge_cx, 0.0, 56.0), entry_d)
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '30 mm', (0, 0, 1), participants=[bb], name='b hinge entry bore')
        sk.isLightBulbOn = False

        # Anti-rotation M3 hex locknut trap (Z = 4.5..10.0 mm) + Ø 3.5 mm tail bore (Z = 0.0..4.5 mm)
        pl_btail = offset_plane(cb, cb.xYConstructionPlane, '0 mm', name='pl b nut tail')
        sk = cb.sketches.add(pl_btail)
        sk.name = 'sk b nut tail bore'
        add_circle(sk, (hinge_cx, 0.0, 0.0), tail_d)
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bb], name='b nut tail bore')
        sk.isLightBulbOn = False

        pl_bhex = offset_plane(cb, cb.xYConstructionPlane, '4.5 mm', name='pl b hex trap')
        sk = cb.sketches.add(pl_bhex)
        sk.name = 'sk b hex nut trap'
        add_poly(sk, _hex_trap_pts_xy(hinge_cx, hex_af, -26.0, 4.5))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5.5 mm', (0, 0, 1), participants=[bb], name='b hex nut trap')
        sk.isLightBulbOn = False

        pl_bhr = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % (z_bot_dome - 1.0), name='pl b hinge relief bot')
        sk = cb.sketches.add(pl_bhr)
        sk.name = 'sk b hinge relief bot'
        add_poly(sk, [
            (hinge_cx,       -0.5, z_bot_dome - 1.0),
            (hinge_cx - 5.0, -0.5, z_bot_dome - 1.0),
            (hinge_cx - 5.0,  6.0, z_bot_dome - 1.0),
            (hinge_cx,        0.0, z_bot_dome - 1.0),
        ])
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (10.0 - (z_bot_dome - 1.0)), (0, 0, 1), participants=[bb], name='b hinge relief bot')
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
        # 3A. OPTION 1: COMPACT Ø 16.0 mm 1-PIECE CAPTIVE JOYSTICK CAP
        #     (Ø 19.6 mm inner captive flange, passes through Ø 17.0 mm hole,
        #      prints flange-down with ZERO supports, deep 2.4 mm concave bowl)
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        y_flange_base = -14.3                # 0.60 mm gap to HAT face (-13.7) = 2x real 0.30 mm click
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk joy cap v11 revolve'
        rev_pts = [
            (0.0, y_flange_base, z_joy + 0.0),
            (0.0, y_flange_base, z_joy + 9.8),       # Ø 19.6 mm flat bed-contact captive flange
            (0.0, -16.3,         z_joy + 9.8),       # 2.0 mm flange edge
            (0.0, -16.7,         z_joy + 9.4),       # 0.4 mm smooth slide chamfer (0.3 mm clear of -17.0 wall)
            (0.0, -16.7,         z_joy + 4.0),       # Ø 8.0 mm stem (4.5 mm radial slide in Ø 17 mm hole)
            (0.0, -23.7,         z_joy + 4.0),       # clears Front Shell peak (-22.82) + click
            (0.0, -27.7,         z_joy + 8.0),       # exact 45 deg self-supporting flare -> Ø 16.0 mm cup
            (0.0, -29.5,         z_joy + 8.0),       # 1.8 mm outer rim (passes through Ø 17.0 mm hole)
            (0.0, -29.5,         z_joy + 6.8),       # 1.2 mm raised rounded grip rim
            (0.0, -28.1,         z_joy + 5.2),       # steep bowl wall (locks thumb inside)
            (0.0, -27.1,         z_joy + 2.5),       # deep 2.4 mm concave bowl curve
            (0.0, -27.1,         z_joy + 0.0),       # bowl floor center
        ]
        rev_lines = add_poly(sk_rev, rev_pts)
        axis_line = rev_lines[-1]
        revs = cjc.features.revolveFeatures
        rin = revs.createInput(profile_by_area(sk_rev), axis_line,
                               adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin.setAngleExtent(False, vi('360 deg'))
        f_rev = revs.add(rin)
        f_rev.name = 'joy cap v11 revolve'
        bjc = f_rev.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk_rev.isLightBulbOn = False

        # Soften outer thumb rim (0.5 mm fillet) so it feels great in bare hands & gloves
        cup_rim_edges = [
            e for e in bjc.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.center.y / MM - (-29.5)) < 0.05
            and e.geometry.radius / MM > 6.0
        ]
        _add_fillet(cjc, cup_rim_edges, '0.45 mm', 'joy cap cup rim fillet')

        # Symmetric double-flat shaft socket (Ø 4.30 mm round, 3.35 mm across opposite flats, 3.1 mm deep)
        pl_js = offset_y_plane(cjc, '%f mm' % y_flange_base, name='pl joy v11 stem tip')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy v11 double-flat socket'
        prof_df = _add_double_flat_xz(sk, y_flange_base, z_joy, 4.30, 3.35)
        extrude(cjc, prof_df, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3.1 mm', (0, -1, 0), participants=[bjc], name='joy v11 double-flat socket')
        sk.isLightBulbOn = False

        sock_rim_edges = [
            e for e in bjc.edges
            if abs(e.startVertex.geometry.y / MM - y_flange_base) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_flange_base) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM,
                           e.startVertex.geometry.z / MM - z_joy) < 2.6
        ]
        _add_chamfer(cjc, sock_rim_edges, '0.4 mm', 'joy v11 socket entry chamfer')

        # ==============================================================
        # 3B. OPTION 2: SNAP-ON Ø 24.0 mm 12-RIBBED HIGH-GRIP CROWN
        #     (Press-fits onto Option 1 outside Front Shell after assembly,
        #      prints flat underside down with ZERO supports, 0.000 mm3 overlap)
        # ==============================================================
        occ_wc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cwc = occ_wc.component
        cwc.name = 'Joystick Cap Wide Crown'

        # Inner bore Ø 16.25 mm (r=8.125 -> 0.125 mm/side snug snap/press fit over Option 1 Ø 16.0 mm rim)
        # Seats at Y = -29.6 mm (0.10 mm clear of Option 1 top at -29.5 mm -> 0 overlap in assembled model)
        sk_wc = cwc.sketches.add(cwc.yZConstructionPlane)
        sk_wc.name = 'sk wide crown revolve'
        wc_pts = [
            (0.0, -25.7, z_joy + 8.125),             # bottom edge of snap skirt (Ø 16.25 ID)
            (0.0, -25.7, z_joy + 9.8),               # bottom flat bed-contact ring (Ø 19.6 OD)
            (0.0, -27.9, z_joy + 12.0),              # exact 45 deg self-supporting outer flare -> Ø 24.0 mm
            (0.0, -31.8, z_joy + 12.0),              # 3.9 mm outer rim
            (0.0, -31.8, z_joy + 9.5),               # 2.5 mm wide grip rim top
            (0.0, -30.2, z_joy + 7.5),               # steep upper bowl wall
            (0.0, -29.0, z_joy + 3.5),               # deep 2.8 mm concave bowl
            (0.0, -29.0, z_joy + 0.0),               # bowl center (note: crown roof is at -29.6..-29.0? Wait!)
        ]
        # Wait: ensure >= 1.4 mm solid floor between inner bore ceiling (-29.6) and bowl bottom (-31.0)!
        # Let's put outer top rim at Y = -33.2 mm and bowl bottom at Y = -30.6 mm (1.0 mm? No, -30.8 -> 1.2 mm solid)
        # Wait: keep it super compact by letting Option 1 sit inside Y=-27.2..-29.6, and bowl bottom at Y=-30.8,
        # top rim at Y=-33.4 (2.6 mm deep bowl, 1.2 mm solid floor above -29.6 bore ceiling)!
        wc_pts = [
            (0.0, -26.2, z_joy + 8.125),             # snap skirt ID Ø 16.25 mm (0.125 mm/side clear of Option 1)
            (0.0, -26.2, z_joy + 10.0),              # flat bed-contact ring (Ø 20.0 mm OD)
            (0.0, -28.2, z_joy + 12.0),              # exact 45 deg outer flare -> Ø 24.0 mm
            (0.0, -33.6, z_joy + 12.0),              # outer rim
            (0.0, -33.6, z_joy + 9.6),               # 2.4 mm wide raised grip rim
            (0.0, -32.0, z_joy + 7.6),               # steep inner bowl wall
            (0.0, -31.0, z_joy + 3.5),               # deep 2.6 mm concave thumb bowl
            (0.0, -31.0, z_joy + 0.0),               # bowl center (1.4 mm solid core above -29.6 bore!)
            (0.0, -29.6, z_joy + 0.0),               # bore roof center (0.1 mm clear of Option 1 top -29.5)
            (0.0, -29.6, z_joy + 8.125),             # full-diameter roof clearing Option 1 Ø 16.0 rim cleanly
        ]
        wc_lines = add_poly(sk_wc, wc_pts)
        # Axis of revolution: construction line along r=0
        ax_wc = sk_wc.sketchCurves.sketchLines.addByTwoPoints(
            sk_pt(sk_wc, (0.0, -25.0, z_joy)), sk_pt(sk_wc, (0.0, -35.0, z_joy)))
        ax_wc.isConstruction = True
        revs_wc = cwc.features.revolveFeatures
        rin_wc = revs_wc.createInput(profile_by_area(sk_wc), ax_wc,
                                     adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin_wc.setAngleExtent(False, vi('360 deg'))
        f_wc = revs_wc.add(rin_wc)
        f_wc.name = 'wide crown revolve'
        bwc = f_wc.bodies.item(0)
        bwc.name = 'Joystick Cap Wide Crown'
        sk_wc.isLightBulbOn = False

        # Add 12 raised radial thumb-grip ribs around the rim (every 30 deg, 0.8 mm proud on Y = -33.6 mm)
        pl_wrib = offset_y_plane(cwc, '-33.6 mm', name='pl wide crown ribs')
        sk_r = cwc.sketches.add(pl_wrib)
        sk_r.name = 'sk wide crown ribs'
        r_in_rib, r_out_rib, half_w_rib = 9.7, 11.9, 0.65
        for k in range(12):
            ang = math.radians(k * 30.0)
            ca, sa = math.cos(ang), math.sin(ang)
            tx, tz = -sa * half_w_rib, ca * half_w_rib
            p1 = (r_in_rib * ca - tx,  -33.6, z_joy + r_in_rib * sa - tz)
            p2 = (r_out_rib * ca - tx, -33.6, z_joy + r_out_rib * sa - tz)
            p3 = (r_out_rib * ca + tx, -33.6, z_joy + r_out_rib * sa + tz)
            p4 = (r_in_rib * ca + tx,  -33.6, z_joy + r_in_rib * sa + tz)
            add_poly(sk_r, [p1, p2, p3, p4])
        rib_profs = adsk.core.ObjectCollection.create()
        for p in sk_r.profiles:
            rib_profs.add(p)
        extrude(cwc, rib_profs, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '0.8 mm', (0, -1, 0), participants=[bwc], name='wide crown grip ribs')
        sk_r.isLightBulbOn = False

        # ==============================================================
        # 4. SUPPORT-FREE FLAT, WIDER ANTI-ROCKING BACK BUTTON PLUNGERS
        #    (+1.4 mm more depression space inside in_yb = 16.6 mm)
        # ==============================================================
        y_flange0 = 15.2                     # +1.4 mm more depression space vs v10 (13.8 -> 15.2)
        flange_t = 1.2                       # Y = 15.2..16.4 (0.2 mm clear of 16.6 inner back wall)
        flange_w = 24.0                      # X = -12.0..+12.0 (0.5 mm/side to Back Shell X-rails)
        y_pad0 = y_flange0 + flange_t        # 16.4
        y_tip = back_outer_y_btn + p_prot    # 29.0 (~6.0 mm past outer back wall ~23.0 mm)
        pad_len = y_tip - y_pad0             # 12.6
        pw_v11 = 18.2                        # 0.30 mm/side clearance in 18.8 mm hole
        ph_v11 = 9.2                         # 0.30 mm/side clearance in 9.8 mm hole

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
            add_poly(sk, _rect_xz(-pw_v11 / 2.0, pw_v11 / 2.0, z_pad - ph_v11 / 2.0, z_pad + ph_v11 / 2.0, y_pad0))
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
                and (abs(abs(e.startVertex.geometry.x / MM) - pw_v11 / 2.0) < 0.2
                     or abs(abs(e.startVertex.geometry.z / MM - z_pad) - ph_v11 / 2.0) < 0.2)
            ]
            _add_fillet(cp, tip_edges, '1.5 mm', '%s tip rim fillet' % cname)

        design.activateRootComponent()

    group_since(start, '15 v11 captive joy and hex nut')
    for label, _occ, b in visible_solids():
        log(label, 'vol=', round(volume_mm3(b), 2), 'bbox=', bbox_mm(b))
