# Step 17 (v13): Caliper-verified PATIKIL 1.5" toggle latch mounting on Front Shell & Back Shell:
#   - Measured latch dims: A=22.20 mm (catch width), B=13.97 mm (catch hole pitch), C=12.70 mm (catch height),
#     D=3.23 mm (M3 screw hole dia), E=11.51 mm (toggle base width), F=14.22 mm (toggle in-line hole pitch,
#     skipping middle hollow rivet), G=47.5 mm (total latched length), H=17.6 mm (catch top to toggle hinge).
#   - Mounted with +1.0 mm spring preload (H_mount = 18.6 mm):
#     * Catch plate on Front Shell (Z=21..45 mm, Y=-16..-0.5 mm): 2 side-by-side Ø 3.3 mm holes at
#       Y=-9.30 mm, Z=26.015 & 39.985 mm + 2 flush 5.75 mm M3 hex locknut pockets (X=+12.0..+17.5 mm).
#     * Toggle lever on Back Shell (Z=24.5..41.5 mm, Y=+0.5..+29.5 mm) with 2-section 45-deg support-free
#       underside gusset (Z=14.5..24.5 mm): 2 in-line Ø 3.3 mm holes at Z=33.0 mm, Y=+7.10 & +21.32 mm +
#       2 flush 5.75 mm M3 hex locknut pockets ending at X=+17.5 mm (all 4 screws use M3 x 10-12 mm!).
#   - All 6 small control parts unchanged from v12.
#
# Way back to v12: open versions/case_v12_tapered_m5btn_joyneck.f3d.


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
    """Closed U-slot from y_back down to a semicircle centered at (0, y_center)."""
    pts = sketch.sketchPoints
    sp_bl = pts.add(sk_pt(sketch, (-half_w, y_back,   z_mm)))
    sp_br = pts.add(sk_pt(sketch, ( half_w, y_back,   z_mm)))
    sp_fr = pts.add(sk_pt(sketch, ( half_w, y_center, z_mm)))
    sp_fl = pts.add(sk_pt(sketch, (-half_w, y_center, z_mm)))
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    lines.addByTwoPoints(sp_bl, sp_br)
    lines.addByTwoPoints(sp_br, sp_fr)
    arcs.addByThreePoints(sp_fr, sk_pt(sketch, (0.0, y_center - half_w, z_mm)), sp_fl)
    lines.addByTwoPoints(sp_fl, sp_bl)
    return profile_by_area(sketch)


def _hex_trap_pts_xy(cx, af, x_open, z_mm):
    """Side-entry anti-rotation M3 hex nut pocket in XY (parallel flats along Y, 60-deg V-seat on +X)."""
    h = af / 2.0
    dx_v = af / math.sqrt(3.0)
    dx_c = dx_v / 2.0
    return [
        (x_open,     -h, z_mm),
        (cx + dx_c,  -h, z_mm),
        (cx + dx_v, 0.0, z_mm),
        (cx + dx_c,   h, z_mm),
        (x_open,      h, z_mm),
    ]


def _hex_pts_yz(x_mm, yc, zc, af):
    """Regular hexagon in YZ with pointed vertices at ±Z (60-deg self-supporting roof) and flat Y walls."""
    h = af / 2.0
    r = af / math.sqrt(3.0)
    return [
        (x_mm, yc,     zc + r),
        (x_mm, yc + h, zc + r / 2.0),
        (x_mm, yc + h, zc - r / 2.0),
        (x_mm, yc,     zc - r),
        (x_mm, yc - h, zc - r / 2.0),
        (x_mm, yc - h, zc + r / 2.0),
    ]


def _add_fillet(component, edges, radius_expr, name):
    if not edges:
        log('fillet skipped (0 edges):', name)
        return
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    fils = component.features.filletFeatures
    fin = fils.createInput()
    fin.addConstantRadiusEdgeSet(col, vi(radius_expr), True)
    f = fils.add(fin)
    f.name = name
    log('fillet %r: %d edges, r=%s' % (name, len(edges), radius_expr))


def _add_chamfer(component, edges, dist_expr, name):
    if not edges:
        log('chamfer skipped (0 edges):', name)
        return
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    chams = component.features.chamferFeatures
    cin = chams.createInput2()
    cin.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col, vi(dist_expr), True)
    f = chams.add(cin)
    f.name = name
    log('chamfer %r: %d edges, d=%s' % (name, len(edges), dist_expr))


def run(_context: str):
    tl = timeline()

    # Clean wipe of existing geometry (history preserved in versions/case_v11_captive_joy_hex_nut.f3d)
    for idx in range(tl.count - 1, -1, -1):
        item = tl.item(idx)
        if item.isGroup:
            name = item.name
            item.deleteMe(True)
            log('deleted timeline group:', name)
    for idx in range(root.occurrences.count - 1, -1, -1):
        occ = root.occurrences.item(idx)
        name = occ.name
        occ.deleteMe()
        log('deleted leftover occ:', name)

    # Confirm/update user parameters for v13
    _set_param('cable_pocket_h', '40 mm', 'Extended +18 mm palm-grip pocket keeping full 25.8 mm USB-C boot inside')
    _set_param('usb_exit_d', '4.5 mm', 'Bottom lay-in U-slot & clamping tongue for 3.5 mm flexible USB-C cord')
    _set_param('joy_opening_d', '17 mm', 'Tighter snow-blocking opening passing Option 1 Ø 16 mm cup, retaining Ø 19.6 mm flange')
    _set_param('back_plunger_gap', '4 mm', '+1.5 mm deeper back-button depression space (in_yb = 16.6 mm)')
    _set_param('plunger_clr', '0.3 mm', 'Per-side anti-rocking plunger clearance')
    _set_param('latch_hole_d', '3.3 mm', 'M3 clearance hole for measured D=3.23 mm (0.127 in) PATIKIL 1.5 in latch')
    _set_param('latch_hole_pitch', '13.97 mm', 'Measured catch plate hole center-to-center B=0.55 in (13.97 mm)')

    start = tl.count
    with StepGuard('17 v13 measured toggle latch'):
        sw = pv('stick_w')                   # 24.0
        sh = pv('stick_h')                   # 48.0
        sd = pv('stick_d')                   # 15.0 (14.0 body + 1.0 front M5 button)
        sd_body = 14.0
        jw = pv('joy_w')                     # 24.0
        jh = pv('joy_h')                     # 28.63
        jd = pv('joy_d')                     # 13.7
        jcz = pv('joy_center_z')             # 15.97 -> z_joy = 63.97
        jsd = pv('joy_shaft_d')              # 4.0
        bw = pv('btn_unit_w')                # 24.0
        bh = pv('btn_unit_h')                # 48.0
        bd = pv('btn_unit_d')                # 8.0
        bch = pv('btn_cap_h')                # 4.0 (stand-in shroud rim Y = 12.6)
        bcd = pv('btn_cap_d')                # 11.55
        bp = pv('btn_pitch')                 # 14.0
        b_low_end = pv('btn_low_from_end')   # 23.0
        boz = pv('btn_offset_z')             # 6.0
        sg = pv('stack_gap')                 # 0.6
        cph = pv('cable_pocket_h')           # 40.0
        usb_d = pv('usb_exit_d')             # 4.5
        usb_y = pv('usb_exit_y')             # -9.9
        clr_xy = pv('clr_xy')                # 2.0
        clr_f = pv('clr_front')              # 2.0
        clr_top = pv('clr_top')              # 0.57
        cclr = pv('cradle_clr')              # 0.5
        bpg = pv('back_plunger_gap')         # 4.0
        jod = pv('joy_opening_d')            # 17.0
        pw = pv('paddle_w')                  # 18.0 (hole width = pw + 0.8 = 18.8)
        ph = pv('paddle_h')                  # 9.0  (hole height = ph + 0.8 = 9.8)
        poff = pv('paddle_offset_z')         # 3.5
        p_prot = pv('plunger_protrusion')    # 6.0
        h_pin = pv('hinge_pin_d')            # 3.3
        l_hd = pv('latch_hole_d')            # 2.7
        l_hp = pv('latch_hole_pitch')        # 12.0

        # Derived coordinates
        in_x = sw / 2.0 + clr_xy             # 14.0 (upper electronics cavity half-width)
        in_x_cab = 9.5                       # 19.0 mm slim lower cable pocket width (clears Grove ±7 mm + USB-C)
        in_z0 = -cph                         # -40.0
        in_z1 = sh + jh + clr_top            # 77.20
        back_z1 = boz + bh + cclr            # 54.50
        in_yf = -(sd + clr_f)                # -17.0
        in_yf_cab = -13.0                    # slim front cable pocket (-13.0..0, clears USB-C -9.9 & Grove -12)
        in_yb = sg + bd + bch + bpg          # 16.60
        in_yb_cab = 9.5                      # slim back cable pocket (0..+9.5, clears Grove +8)

        z_btn_low = boz + b_low_end          # 29.0
        z_btn_high = z_btn_low + bp          # 43.0
        z_pad_low = z_btn_low - poff         # 25.5
        z_pad_high = z_btn_high + poff       # 46.5
        z_joy = sh + jcz                     # 63.97
        z_m5_btn = 10.50                     # StickS3.stl front M5 Button A center (9.48..11.52)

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
        add_poly(sk, _rect_xz(-5.8, 5.8, 9.5, 11.5, -sd_body))
        extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '0.92 mm', (0, -1, 0), participants=[stick_body], name='hw M5 button')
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
        # 2. PALM-TAPERED SHELLS (129.5 mm tall, slim tapered lower handle!)
        #    Base slims from 45x50 mm (v11 flare) down to 29x33.5 mm at Z=-38!
        # ==============================================================
        z_bot_dome = in_z0 - 5.0             # -45.0 (5.0 mm solid flat bottom)
        z_base_taper = in_z0 + 2.0           # -38.0 (gentle 16 deg self-supporting bottom bevel)
        front_stations = [
            (z_bot_dome,   12.5, 15.5),
            (z_base_taper, 14.5, 17.5),
            (-20.0,        16.8, 19.5),
            (0.0,          19.2, 22.0),
            (30.0,         19.0, 22.0),
            (63.0,         22.0, 22.0),
            (80.5,         19.5, 21.0),
            (84.5,         16.0, 17.0),
        ]
        back_stations = [
            (z_bot_dome,   12.5, 14.0),
            (z_base_taper, 14.5, 16.0),
            (-20.0,        16.8, 18.8),
            (0.0,          19.2, 22.5),
            (30.0,         19.0, 22.5),
            (63.0,         22.0, 24.5),
            (80.5,         19.5, 22.5),
            (84.5,         16.0, 18.0),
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

        # Stepped Front Cavity (100% self-supporting bottom-up!):
        #   - Lower slim cable cavity: Z = -40.0..0.0 mm, X = ±9.5, Y = -13.0..0.0
        #   - Upper electronics cavity: Z = -0.5..77.20 mm, X = ±14.0, Y = -17.0..0.0
        z_f_shelf = -cclr                    # -0.5
        pl_fcab = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % in_z0, name='pl front cab cav')
        sk = cf.sketches.add(pl_fcab)
        sk.name = 'sk front cable cavity'
        add_poly(sk, _rect_xy(-in_x_cab, in_x_cab, in_yf_cab, 0.0, in_z0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (0.5 - in_z0), (0, 0, 1), participants=[bf], name='front cable cavity')
        sk.isLightBulbOn = False

        pl_felec = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % z_f_shelf, name='pl front elec cav')
        sk = cf.sketches.add(pl_felec)
        sk.name = 'sk front elec cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, in_yf, 0.0, z_f_shelf))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (in_z1 - z_f_shelf), (0, 0, 1), participants=[bf], name='front elec cavity')
        sk.isLightBulbOn = False

        # Coaxial 4.5 mm USB-C cord lay-in U-slot through flat bottom dome (Y = 0..-9.9 mm)
        pl_fusb = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (in_z0 + 1.0), name='pl front usb slot')
        sk = cf.sketches.add(pl_fusb)
        sk.name = 'sk front usb slot'
        prof_uslot = _add_u_slot_xy(sk, in_z0 + 1.0, usb_d / 2.0, 1.0, usb_y)
        extrude(cf, prof_uslot, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, -1), participants=[bf], name='front usb u-slot')
        sk.isLightBulbOn = False

        # Tighter Ø 17.0 mm snow-blocking joystick opening (passes Ø 16.0 mm Option 1 cup)
        pl_fw = offset_y_plane(cf, '-26 mm', name='pl front joy cut')
        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front joy opening'
        add_circle(sk, (0.0, -26.0, z_joy), jod, 'joy_opening_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '11 mm', (0, 1, 0), participants=[bf], name='front joy opening')
        sk.isLightBulbOn = False

        # Recessed Ø 28.0 mm captive-flange pocket inside Front Shell (Y = -18.6..-17.0 mm)
        # Gives Ø 19.6 mm captive flange ±4.20 mm radial slide in EVERY direction AND keeps
        # flange 3.10 mm clear of Joystick HAT face (-13.7 mm) so it can NEVER bottom out!
        pl_fpk_j = offset_y_plane(cf, '%f mm' % (in_yf + 0.2), name='pl front joy flange pocket')
        sk = cf.sketches.add(pl_fpk_j)
        sk.name = 'sk front joy flange pocket'
        add_circle(sk, (0.0, in_yf + 0.2, z_joy), 28.0)
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '1.8 mm', (0, -1, 0), participants=[bf], name='front joy flange pocket')
        sk.isLightBulbOn = False

        # Front M5 Button (Button A, X=0, Z=10.50 mm):
        #   - 1.0 mm local inner flange pocket (X=±10.3, Z=2.0..19.0, Y=-18.0..-17.0)
        #   - 12.8 x 7.8 mm guide slot through front wall (X=±6.4, Z=6.6..14.4)
        sk = cf.sketches.add(pl_fpk_j)
        sk.name = 'sk front m5btn flange pocket'
        add_poly(sk, _rect_xz(-10.3, 10.3, 2.0, 19.0, in_yf + 0.2))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '1.2 mm', (0, -1, 0), participants=[bf], name='front m5btn flange pocket')
        sk.isLightBulbOn = False

        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front m5btn hole'
        add_poly(sk, _rect_xz(-6.4, 6.4, z_m5_btn - 3.9, z_m5_btn + 3.9, -26.0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '11 mm', (0, 1, 0), participants=[bf], name='front m5btn hole')
        sk.isLightBulbOn = False

        # X-rails: full depth Y=-17..-0.2 along M5StickS3 (Z=-0.5..48.0), stepped back to Y=-13.8..-0.2
        # above Z=48.0 so the Ø 19.6 mm captive joystick flange slides ±4.20 mm cleanly across X=±14.0!
        pl_fr_y = offset_y_plane(cf, '%f mm' % (-0.2), name='pl front xrails')
        for side_name, x_wall, x_in in [('left', -in_x, -rail_x), ('right', in_x, rail_x)]:
            sk = cf.sketches.add(pl_fr_y)
            sk.name = 'sk front xrail low %s' % side_name
            add_poly(sk, [
                (x_wall, -0.2, z_f_shelf),
                (x_in,   -0.2, z_f_shelf),
                (x_in,   -0.2, sh),
                (x_wall, -0.2, sh),
            ])
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (abs(in_yf) - 0.2), (0, -1, 0), participants=[bf],
                    name='front xrail low %s' % side_name)
            sk.isLightBulbOn = False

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

        # Front edge Y-datum ribs along M5StickS3 (Z=-0.5..48.0, X=±10.5..±14.0, Y=-17.0..-14.5)
        # Note: X=±10.5 cleanly flanks the Front M5 Button inner pocket (X=±10.3)!
        y_datum = -(sd_body + cclr)          # -14.5
        for side_name, x_start, direction in [('left', -in_x, (1, 0, 0)), ('right', in_x, (-1, 0, 0))]:
            pl_rib = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % x_start,
                                  name='pl front yrib %s' % side_name)
            sk = cf.sketches.add(pl_rib)
            sk.name = 'sk front yrib %s' % side_name
            add_poly(sk, [
                (x_start, in_yf,   z_f_shelf),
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

        # Measured PATIKIL 1.5" catch plate pad on Front Shell (A=22.2 mm, B=13.97 mm, C=12.7 mm, D=3.23 mm)
        # Pad Z=21..45 mm (24 mm tall), Y=-16.0..-0.5 mm, 45-deg -Z underside (Z=15..21 mm)
        pl_fl_y = offset_y_plane(cf, '-0.5 mm', name='pl f latch y')
        sk = cf.sketches.add(pl_fl_y)
        sk.name = 'sk f latch pad'
        add_poly(sk, [
            (16.0,         -0.5, latch_zc - 12.0 - (latch_x_face - 16.0)),
            (latch_x_face, -0.5, latch_zc - 12.0),
            (latch_x_face, -0.5, latch_zc + 12.0),
            (16.0,         -0.5, latch_zc + 12.0),
        ])
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '15.5 mm', (0, -1, 0), participants=[bf], name='f latch pad')
        sk.isLightBulbOn = False

        # 2 side-by-side M3 holes (Y=-9.30 mm, Z=33.0 ± 6.985 mm) + flush 5.75 mm M3 hex nut pockets (X=+12..+17.5)
        pl_rxe = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % latch_x_face, name='pl f latch face')
        pl_fhex_in = offset_plane(cf, cf.yZConstructionPlane, '12 mm', name='pl f latch hex')
        for idx, zh in enumerate([latch_zc - l_hp / 2.0, latch_zc + l_hp / 2.0]):
            sk = cf.sketches.add(pl_rxe)
            sk.name = 'sk f latch hole %d' % idx
            add_circle(sk, (latch_x_face, -9.30, zh), l_hd, 'latch_hole_d')
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '11 mm', (-1, 0, 0), participants=[bf], name='f latch hole %d' % idx)
            sk.isLightBulbOn = False

            sk = cf.sketches.add(pl_fhex_in)
            sk.name = 'sk f latch hex %d' % idx
            add_poly(sk, _hex_pts_yz(12.0, -9.30, zh, hex_af))
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '5.5 mm', (1, 0, 0), participants=[bf], name='f latch hex %d' % idx)
            sk.isLightBulbOn = False

        # ---- BACK SHELL ----
        occ_b = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cb = occ_b.component
        cb.name = 'Back Shell'

        bb = _loft_stations(cb, back_stations, 1.0, 'b', 'back palm loft')
        bb.name = 'Back Shell'

        # Stepped Back Cavity (100% self-supporting bottom-up!):
        #   - Lower slim cable cavity: Z = -40.0..5.5 mm, X = ±9.5, Y = 0.0..9.5
        #   - Upper Dual-Button cavity: Z = 5.5..54.5 mm, X = ±14.0, Y = 0.0..16.60
        z_b_shelf = boz - cclr               # 5.5
        pl_bcab = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % in_z0, name='pl back cab cav')
        sk = cb.sketches.add(pl_bcab)
        sk.name = 'sk back cable cavity'
        add_poly(sk, _rect_xy(-in_x_cab, in_x_cab, 0.0, in_yb_cab, in_z0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_b_shelf + 0.5 - in_z0), (0, 0, 1), participants=[bb], name='back cable cavity')
        sk.isLightBulbOn = False

        pl_belec = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_b_shelf, name='pl back elec cav')
        sk = cb.sketches.add(pl_belec)
        sk.name = 'sk back elec cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, 0.0, in_yb, z_b_shelf))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (back_z1 - z_b_shelf), (0, 0, 1), participants=[bb], name='back elec cavity')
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

        # Flush lower-back wrist-strap lug on slimmer base (Z=-45.0..-36.5 mm, 8.5 mm tall, ZERO overhang)
        sk = cb.sketches.add(pl_bt)
        sk.name = 'sk wrist strap lug'
        add_poly(sk, _rect_xy(-9.0, 9.0, 10.5, 25.5, z_bot_dome))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '8.5 mm', (0, 0, 1), participants=[bb], name='wrist strap lug')
        sk.isLightBulbOn = False

        pl_ss = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % (z_bot_dome - 1.0), name='pl strap slot')
        sk = cb.sketches.add(pl_ss)
        sk.name = 'sk strap slot'
        add_poly(sk, _rect_xy(-5.0, 5.0, 17.0, 22.0, z_bot_dome - 1.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '9.5 mm', (0, 0, 1), participants=[bb], name='wrist strap slot')
        sk.isLightBulbOn = False

        lug_outer_edges = [
            e for e in bb.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
            and abs(e.startVertex.geometry.x / MM - e.endVertex.geometry.x / MM) < 0.05
            and abs(e.startVertex.geometry.y / MM - e.endVertex.geometry.y / MM) < 0.05
            and abs(abs(e.startVertex.geometry.x / MM) - 9.0) < 0.1
            and abs(e.startVertex.geometry.y / MM - 25.5) < 0.1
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

        # Back X-rails sitting directly on Z = 5.5 mm shelf (ZERO overhang!)
        pl_br_y = offset_y_plane(cb, '0.2 mm', name='pl back xrails')
        for side_name, x_wall, x_in in [('left', -in_x, -rail_x), ('right', in_x, rail_x)]:
            sk = cb.sketches.add(pl_br_y)
            sk.name = 'sk back xrail %s' % side_name
            add_poly(sk, [
                (x_wall, 0.2, z_b_shelf),
                (x_in,   0.2, z_b_shelf),
                (x_in,   0.2, back_z1),
                (x_wall, 0.2, back_z1),
            ])
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (in_yb - 0.2), (0, 1, 0), participants=[bb],
                    name='back xrail %s' % side_name)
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

        # Measured PATIKIL 1.5" toggle body pad + extended ear on Back Shell (E=11.51 mm, F=14.22 mm,
        # H_mount=18.6 mm = +1.0 mm spring preload -> holes at Y=+7.10 & +21.32 mm, Z=33.0 mm):
        #   - 2-section 45-deg support-free underside gusset loft:
        #       Z=14.5 mm: X=14.0..17.5, Y=0.5..19.5 (buried inside Back Shell)
        #       Z=24.5 mm: X=14.0..22.0, Y=0.5..29.5 (24 deg X, 45 deg Y -> 100% support-free!)
        #   - Vertical flat landing ear Z=24.5..41.5 mm (17.0 mm tall, X=14.0..22.0, Y=0.5..29.5)
        pl_bg0 = offset_plane(cb, cb.xYConstructionPlane, '14.5 mm', name='pl b latch gusset bot')
        sk_bg0 = cb.sketches.add(pl_bg0)
        sk_bg0.name = 'sk b latch gusset bot'
        add_poly(sk_bg0, _rect_xy(14.0, 17.5, 0.5, 19.5, 14.5))

        pl_bg1 = offset_plane(cb, cb.xYConstructionPlane, '24.5 mm', name='pl b latch gusset top')
        sk_bg1 = cb.sketches.add(pl_bg1)
        sk_bg1.name = 'sk b latch gusset top'
        add_poly(sk_bg1, _rect_xy(14.0, latch_x_face, 0.5, 29.5, 24.5))

        lofts_b = cb.features.loftFeatures
        lin_bg = lofts_b.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
        lin_bg.isSolid = True
        lin_bg.loftSections.add(profile_by_area(sk_bg0))
        lin_bg.loftSections.add(profile_by_area(sk_bg1))
        lin_bg.participantBodies = [bb]
        f_bg = lofts_b.add(lin_bg)
        f_bg.name = 'b latch ear 45deg gusset'
        sk_bg0.isLightBulbOn = False

        extrude(cb, profile_by_area(sk_bg1), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '17 mm', (0, 0, 1), participants=[bb], name='b latch ear flat pad')
        sk_bg1.isLightBulbOn = False

        # 2 in-line M3 holes (Z=33.0 mm, Y=+7.10 & +21.32 mm) + flush 5.75 mm M3 hex nut pockets ending at X=+17.5
        pl_bxe = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % latch_x_face, name='pl b latch face')
        for idx, (yh, x_hex_start, hex_depth) in enumerate([
            (7.10,  12.0, 5.5),   # Hole 1: opens into Back Shell cavity at X=+12.5, ends X=+17.5 (4.5 mm wall)
            (21.32, 11.5, 6.0),   # Hole 2: opens into backside of ear at X=+14.0, ends X=+17.5 (4.5 mm wall)
        ]):
            sk = cb.sketches.add(pl_bxe)
            sk.name = 'sk b latch hole %d' % idx
            add_circle(sk, (latch_x_face, yh, latch_zc), l_hd, 'latch_hole_d')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '11 mm', (-1, 0, 0), participants=[bb], name='b latch hole %d' % idx)
            sk.isLightBulbOn = False

            pl_bhx = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % x_hex_start,
                                  name='pl b latch hex %d' % idx)
            sk = cb.sketches.add(pl_bhx)
            sk.name = 'sk b latch hex %d' % idx
            add_poly(sk, _hex_pts_yz(x_hex_start, yh, latch_zc, hex_af))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % hex_depth, (1, 0, 0), participants=[bb], name='b latch hex %d' % idx)
            sk.isLightBulbOn = False

        # ==============================================================
        # 3A. OPTION 1: COMPACT Ø 16.0 mm CAPTIVE JOYSTICK CAP WITH Ø 7.6 mm NECK
        #     - Ø 7.6 mm neck (< 8.15 mm measured HAT opening) Y = -14.0..-16.8 mm
        #     - Ø 19.6 x 1.6 mm captive flange Y = -16.8..-18.4 mm (3.10 mm clear of HAT face!)
        #     - Passes through Ø 17.0 mm opening during assembly, cannot fall out!
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        y_neck_base = -14.0                  # 0.30 mm clear of HAT face (-13.7), neck Ø 7.6 fits inside >8.15 mm HAT well!
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk joy cap v12 revolve'
        rev_pts = [
            (0.0, y_neck_base, z_joy + 0.0),
            (0.0, y_neck_base, z_joy + 3.45),        # Ø 6.9 mm flat bed-contact neck ring (0.35 mm chamfer to Ø 7.6)
            (0.0, -14.35,      z_joy + 3.80),        # Ø 7.60 mm neck (< 8.15 mm!)
            (0.0, -16.80,      z_joy + 3.80),        # 2.80 mm long neck keeps flange 3.10 mm off HAT face!
            (0.0, -16.80,      z_joy + 9.80),        # Ø 19.6 mm captive flange back face
            (0.0, -18.10,      z_joy + 9.80),        # 1.3 mm flange rim
            (0.0, -18.40,      z_joy + 9.50),        # 0.3 mm slide chamfer (0.2 mm clear of -18.6 pocket wall)
            (0.0, -18.40,      z_joy + 4.00),        # Ø 8.0 mm stem (4.5 mm radial slide in Ø 17 mm hole)
            (0.0, -23.70,      z_joy + 4.00),        # clears Front Shell peak (-22.0) + click
            (0.0, -27.70,      z_joy + 8.00),        # exact 45 deg self-supporting flare -> Ø 16.0 mm cup
            (0.0, -29.50,      z_joy + 8.00),        # 1.8 mm outer rim (passes through Ø 17.0 mm hole)
            (0.0, -29.50,      z_joy + 6.80),        # 1.2 mm raised rounded grip rim
            (0.0, -28.10,      z_joy + 5.20),        # steep bowl wall (locks thumb inside)
            (0.0, -27.10,      z_joy + 2.50),        # deep 2.4 mm concave bowl curve
            (0.0, -27.10,      z_joy + 0.00),        # bowl floor center
        ]
        rev_lines = add_poly(sk_rev, rev_pts)
        axis_line = rev_lines[-1]
        revs = cjc.features.revolveFeatures
        rin = revs.createInput(profile_by_area(sk_rev), axis_line,
                               adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin.setAngleExtent(False, vi('360 deg'))
        f_rev = revs.add(rin)
        f_rev.name = 'joy cap v12 revolve'
        bjc = f_rev.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk_rev.isLightBulbOn = False

        cup_rim_edges = [
            e for e in bjc.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.center.y / MM - (-29.5)) < 0.05
            and e.geometry.radius / MM > 6.0
        ]
        _add_fillet(cjc, cup_rim_edges, '0.45 mm', 'joy cap cup rim fillet')

        # Symmetric double-flat shaft socket (Ø 4.30 mm round, 3.35 mm across opposite flats, 3.5 mm deep)
        # Grips 2.70 mm of the 3.00 mm shaft (Y=-16.7..-14.0) with 0.80 mm internal tip headroom!
        pl_js = offset_y_plane(cjc, '%f mm' % y_neck_base, name='pl joy v12 stem tip')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy v12 double-flat socket'
        prof_df = _add_double_flat_xz(sk, y_neck_base, z_joy, 4.30, 3.35)
        extrude(cjc, prof_df, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3.5 mm', (0, -1, 0), participants=[bjc], name='joy v12 double-flat socket')
        sk.isLightBulbOn = False

        sock_rim_edges = [
            e for e in bjc.edges
            if abs(e.startVertex.geometry.y / MM - y_neck_base) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_neck_base) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM,
                           e.startVertex.geometry.z / MM - z_joy) < 2.6
        ]
        _add_chamfer(cjc, sock_rim_edges, '0.35 mm', 'joy v12 socket entry chamfer')

        # ==============================================================
        # 3B. OPTION 2: OPEN-CENTER SNAP-ON Ø 24.0 mm 12-RIBBED HIGH-GRIP CROWN
        #     - ZERO flat ceilings anywhere -> impossible for slicers to fill with support/infill!
        #     - Ø 16.40 mm bore (0.20 mm/side) + 4 flex-snap slots + 45 deg inner rim stop
        #     - Uses Option 1's concave bowl as its floor -> 5.1 mm deep thumb cup, 2.2 mm lower profile!
        # ==============================================================
        occ_wc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cwc = occ_wc.component
        cwc.name = 'Joystick Cap Wide Crown'

        sk_wc = cwc.sketches.add(cwc.yZConstructionPlane)
        sk_wc.name = 'sk wide crown open collar'
        wc_pts = [
            (0.0, -26.20, z_joy + 8.60),             # bottom inner lead-in chamfer (0.40 mm)
            (0.0, -26.20, z_joy + 10.00),            # flat bed-contact ring (Ø 20.0 mm OD)
            (0.0, -28.20, z_joy + 12.00),            # exact 45 deg self-supporting outer flare -> Ø 24.0 mm
            (0.0, -31.40, z_joy + 12.00),            # outer cylinder
            (0.0, -31.40, z_joy + 9.60),             # 2.4 mm wide raised grip rim top
            (0.0, -30.50, z_joy + 7.30),             # cupped inner rim wall
            (0.0, -29.60, z_joy + 8.20),             # exact 45 deg self-supporting stop over Option 1 rim (-29.5)
            (0.0, -26.60, z_joy + 8.20),             # Ø 16.40 mm bore (0.20 mm/side clearance over Ø 16.0 cup)
        ]
        add_poly(sk_wc, wc_pts)
        ax_wc = sk_wc.sketchCurves.sketchLines.addByTwoPoints(
            sk_pt(sk_wc, (0.0, -25.0, z_joy)), sk_pt(sk_wc, (0.0, -33.0, z_joy)))
        ax_wc.isConstruction = True
        revs_wc = cwc.features.revolveFeatures
        rin_wc = revs_wc.createInput(profile_by_area(sk_wc), ax_wc,
                                     adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin_wc.setAngleExtent(False, vi('360 deg'))
        f_wc = revs_wc.add(rin_wc)
        f_wc.name = 'wide crown open collar revolve'
        bwc = f_wc.bodies.item(0)
        bwc.name = 'Joystick Cap Wide Crown'
        sk_wc.isLightBulbOn = False

        # 4 flex-snap relief slots (at 45, 135, 225, 315 deg) through lower skirt Y=-26.2..-28.6
        pl_wslot = offset_y_plane(cwc, '-26.0 mm', name='pl wide crown flex slots')
        sk_s = cwc.sketches.add(pl_wslot)
        sk_s.name = 'sk wide crown flex slots'
        r_s0, r_s1, hw_s = 7.5, 12.6, 0.70
        for ang_deg in [45.0, 135.0, 225.0, 315.0]:
            ang = math.radians(ang_deg)
            ca, sa = math.cos(ang), math.sin(ang)
            tx, tz = -sa * hw_s, ca * hw_s
            add_poly(sk_s, [
                (r_s0 * ca - tx, -26.0, z_joy + r_s0 * sa - tz),
                (r_s1 * ca - tx, -26.0, z_joy + r_s1 * sa - tz),
                (r_s1 * ca + tx, -26.0, z_joy + r_s1 * sa + tz),
                (r_s0 * ca + tx, -26.0, z_joy + r_s0 * sa + tz),
            ])
        slot_profs = adsk.core.ObjectCollection.create()
        for p in sk_s.profiles:
            slot_profs.add(p)
        extrude(cwc, slot_profs, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.6 mm', (0, -1, 0), participants=[bwc], name='wide crown flex slots')
        sk_s.isLightBulbOn = False

        # 12 raised radial thumb-grip ribs around rim (every 30 deg, 0.8 mm proud on Y = -31.4 mm)
        pl_wrib = offset_y_plane(cwc, '-31.4 mm', name='pl wide crown ribs')
        sk_r = cwc.sketches.add(pl_wrib)
        sk_r.name = 'sk wide crown ribs'
        r_in_rib, r_out_rib, half_w_rib = 9.7, 11.9, 0.65
        for k in range(12):
            ang = math.radians(k * 30.0)
            ca, sa = math.cos(ang), math.sin(ang)
            tx, tz = -sa * half_w_rib, ca * half_w_rib
            add_poly(sk_r, [
                (r_in_rib * ca - tx,  -31.4, z_joy + r_in_rib * sa - tz),
                (r_out_rib * ca - tx, -31.4, z_joy + r_out_rib * sa - tz),
                (r_out_rib * ca + tx, -31.4, z_joy + r_out_rib * sa + tz),
                (r_in_rib * ca + tx,  -31.4, z_joy + r_in_rib * sa + tz),
            ])
        rib_profs = adsk.core.ObjectCollection.create()
        for p in sk_r.profiles:
            rib_profs.add(p)
        extrude(cwc, rib_profs, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '0.8 mm', (0, -1, 0), participants=[bwc], name='wide crown grip ribs')
        sk_r.isLightBulbOn = False

        # ==============================================================
        # 4. SUPPORT-FREE FLAT, WIDER ANTI-ROCKING BACK BUTTON PLUNGERS
        #    (Confirmed working great in v11 — unchanged!)
        # ==============================================================
        y_flange0 = 15.2
        flange_t = 1.2
        flange_w = 24.0
        y_pad0 = y_flange0 + flange_t        # 16.4
        y_tip = back_outer_y_btn + p_prot    # 29.0
        pad_len = y_tip - y_pad0             # 12.6
        pw_v12 = 18.2
        ph_v12 = 9.2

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
            add_poly(sk, _rect_xz(-pw_v12 / 2.0, pw_v12 / 2.0, z_pad - ph_v12 / 2.0, z_pad + ph_v12 / 2.0, y_pad0))
            extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % pad_len, (0, 1, 0), participants=[bp_body], name='paddle body')
            sk.isLightBulbOn = False

            if add_ridge:
                z_ridge = z_pad + 1.5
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
                and (abs(abs(e.startVertex.geometry.x / MM) - pw_v12 / 2.0) < 0.2
                     or abs(abs(e.startVertex.geometry.z / MM - z_pad) - ph_v12 / 2.0) < 0.2)
            ]
            _add_fillet(cp, tip_edges, '1.5 mm', '%s tip rim fillet' % cname)

        # ==============================================================
        # 5. FRONT M5 BUTTON (BUTTON A) — TWO SWAPPABLE ZERO-SUPPORT HATS
        #    - Hat 1 (Flush): installed in Front Shell at X=0, Y=-16.6..-21.5 mm (~0.5 mm recessed/flush)
        #    - Hat 2 (Protruding): parked beside case at X=+36 mm (0 overlaps; STL auto-centered!),
        #      Y=-16.6..-27.5 mm (+5.5 mm proud of Front Shell like back paddles)
        # ==============================================================
        m5_y_in = -16.6                      # 1.68 mm clear of StickS3 M5 button (-14.92) -> zero preload
        m5_ft = 1.2                          # flange Y = -16.6..-17.8 (0.2 mm clear of -18.0 pocket)
        m5_y_sh0 = m5_y_in - m5_ft           # -17.8
        m5_fw, m5_fh = 18.6, 14.0            # captive flange (2.9 mm X / 3.1 mm Z overlap past 12.8x7.8 hole)
        m5_sw, m5_sh = 12.2, 7.2             # shaft (0.30 mm/side anti-rocking clearance in 12.8x7.8 hole)

        m5_hat_specs = [
            ('Front M5 Button Flush',      0.0,  -21.6, 0.6),   # flush/0.4mm recessed vs -22.0 front face
            ('Front M5 Button Protruding', 36.0, -27.5, 1.5),   # +5.5 mm proud like back paddles
        ]
        for cname, xc, y_m5_tip, r_fil in m5_hat_specs:
            occ_m = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cm = occ_m.component
            cm.name = cname

            pl_mf = offset_y_plane(cm, '%f mm' % m5_y_in, name='pl m5 flange')
            sk = cm.sketches.add(pl_mf)
            sk.name = 'sk m5 flange'
            add_poly(sk, _rect_xz(xc - m5_fw / 2.0, xc + m5_fw / 2.0,
                                  z_m5_btn - m5_fh / 2.0, z_m5_btn + m5_fh / 2.0, m5_y_in))
            f = extrude(cm, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % m5_ft, (0, -1, 0), name='m5 flange')
            bm = f.bodies.item(0)
            bm.name = cname
            sk.isLightBulbOn = False

            pl_ms = offset_y_plane(cm, '%f mm' % m5_y_sh0, name='pl m5 shaft')
            sk = cm.sketches.add(pl_ms)
            sk.name = 'sk m5 shaft'
            add_poly(sk, _rect_xz(xc - m5_sw / 2.0, xc + m5_sw / 2.0,
                                  z_m5_btn - m5_sh / 2.0, z_m5_btn + m5_sh / 2.0, m5_y_sh0))
            extrude(cm, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % abs(y_m5_tip - m5_y_sh0), (0, -1, 0), participants=[bm], name='m5 shaft')
            sk.isLightBulbOn = False

            m5_tip_edges = [
                e for e in bm.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
                and abs(e.startVertex.geometry.y / MM - y_m5_tip) < 0.2
                and abs(e.endVertex.geometry.y / MM - y_m5_tip) < 0.2
            ]
            _add_fillet(cm, m5_tip_edges, '%f mm' % r_fil, '%s tip rim fillet' % cname)

        design.activateRootComponent()

    group_since(start, '17 v13 measured latch')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
