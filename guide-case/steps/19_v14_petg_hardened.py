# Step 19 (v14): Top-mounted PATIKIL 1.5" toggle latch (+4.5 mm preload fix) & MK4IS PETG hardening:
#   - Moves PATIKIL 1.5" toggle latch from +X side (thumb-index web) to flat +Z top plateau (Z = 88.0 mm),
#     deleting the +X side latch pad & ear completely for a smooth, rounded thumb-web grip!
#   - Fixes the 3.0 mm closed gap found on the v13 latch test coupon:
#       * Catch-to-toggle Hole 1 span increased +4.50 mm (16.40 -> 20.90 mm):
#         Front catch holes at Y = -11.50 mm, X = ±6.985 mm (B = 13.97 mm)
#         Back toggle holes at Y = +9.40 mm & +23.62 mm, X = 0.0 mm (F = 14.22 mm)
#       * Front catch: 2 vertical 5.80 mm M3 hex locknut pockets (Z = 77.2..83.3 mm) + 0.20 mm sacrificial
#         bridge diaphragms (Z = 83.3..83.5 mm) + 4.5 mm solid top wall (Z = 83.5..88.0 mm). Clears Joystick HAT
#         (Z = 76.63 mm) for both M3x10 and M3x12 screws!
#       * Back toggle: 2 anti-rotation 5.80 mm M3 hex locknut side-entry slots (Z = 79.0..83.3 mm; Hole 1
#         opens into Y=0 seam, Hole 2 opens to +Y upper back) + 0.20 mm sacrificial bridge diaphragms +
#         Ø 3.6 mm tail relief down to Z = 75.0 mm (fits M3x10 and M3x12 screws!).
#   - Adds a support-free internal +X seam alignment tongue/pocket (Z = 18..42 mm, 0.4 mm all-around clearance)
#     so the smooth +X middle seam stays flush without shearing when squeezed in gloves.
#   - MK4IS PETG print hardening (from Print Test 6 PRINT_LOG.md):
#       * Vertical hinge pin bore: hinge_pin_d 3.30 -> 3.60 mm (compensates ~0.25-0.30 mm vertical PETG shrinkage)
#       * Latch M3 clearance holes: latch_hole_d 3.30 -> 3.50 mm
#       * Hex nut traps: hex_af 5.75 -> 5.80 mm
#       * 45-deg sloped upper cavity ceilings on BOTH shells (Back: Z=54.5..67.0 -> 3x4 mm peak; Front:
#         Z=77.2..82.0 -> 18.4x12.2 mm span) to eliminate high-Z flat PETG bridge curl/snag.
#   - All 6 small control parts and 4 Hardware stand-ins unchanged from v12/v13.
#
# Way back to v13: open versions/case_v13_measured_latch.f3d (or backup/case_v13_measured_latch_20261214_084950.f3d).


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


def _loft_rect_cut(component, body_target, z0, r0, z1, r1, name):
    """Loft a 45-deg sloped rectangular attic/chamfer cut between (z0, (x0,x1,y0,y1)) and (z1, (x0,x1,y0,y1))."""
    pl0 = offset_plane(component, component.xYConstructionPlane, '%f mm' % z0, name='pl %s bot' % name)
    sk0 = component.sketches.add(pl0)
    sk0.name = 'sk %s bot' % name
    add_poly(sk0, _rect_xy(r0[0], r0[1], r0[2], r0[3], z0))

    pl1 = offset_plane(component, component.xYConstructionPlane, '%f mm' % z1, name='pl %s top' % name)
    sk1 = component.sketches.add(pl1)
    sk1.name = 'sk %s top' % name
    add_poly(sk1, _rect_xy(r1[0], r1[1], r1[2], r1[3], z1))

    lofts = component.features.loftFeatures
    lin = lofts.createInput(adsk.fusion.FeatureOperations.CutFeatureOperation)
    lin.isSolid = True
    lin.loftSections.add(profile_by_area(sk0))
    lin.loftSections.add(profile_by_area(sk1))
    lin.participantBodies = [body_target]
    f = lofts.add(lin)
    f.name = name
    sk0.isLightBulbOn = False
    sk1.isLightBulbOn = False
    return f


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
    """Side-entry anti-rotation M3 hex nut pocket in XY opening along -X (60-deg V-seat on +X)."""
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


def _hex_trap_y_pts_xy(xc, yc, af, y_open, v_sign, z_mm):
    """Side-entry anti-rotation M3 hex nut slot in XY opening along -Y (v_sign=+1) or +Y (v_sign=-1)."""
    h = af / 2.0
    dy_v = af / math.sqrt(3.0)
    dy_c = dy_v / 2.0
    return [
        (xc - h, y_open,            z_mm),
        (xc - h, yc + v_sign * dy_c, z_mm),
        (xc,     yc + v_sign * dy_v, z_mm),
        (xc + h, yc + v_sign * dy_c, z_mm),
        (xc + h, y_open,            z_mm),
    ]


def _hex_pts_xy(xc, yc, af, z_mm):
    """Regular hexagon in XY with flat walls along X (±af/2) and pointed vertices at ±Y."""
    h = af / 2.0
    r = af / math.sqrt(3.0)
    return [
        (xc,     yc + r,       z_mm),
        (xc + h, yc + r / 2.0, z_mm),
        (xc + h, yc - r / 2.0, z_mm),
        (xc,     yc - r,       z_mm),
        (xc - h, yc - r / 2.0, z_mm),
        (xc - h, yc + r / 2.0, z_mm),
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

    # Clean wipe of existing geometry (history preserved in versions/case_v13_measured_latch.f3d)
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

    # Confirm/update user parameters for v14 (PETG-hardened + top-mounted PATIKIL latch)
    _set_param('cable_pocket_h', '40 mm', 'Extended +18 mm palm-grip pocket keeping full 25.8 mm USB-C boot inside')
    _set_param('usb_exit_d', '4.5 mm', 'Bottom lay-in U-slot & clamping tongue for 3.5 mm flexible USB-C cord')
    _set_param('joy_opening_d', '17 mm', 'Tighter snow-blocking opening passing Option 1 Ø 16 mm cup, retaining Ø 19.6 mm flange')
    _set_param('back_plunger_gap', '4 mm', '+1.5 mm deeper back-button depression space (in_yb = 16.6 mm)')
    _set_param('plunger_clr', '0.3 mm', 'Per-side anti-rocking plunger clearance')
    _set_param('hinge_pin_d', '3.6 mm', 'PETG-compensated vertical M3 hinge bore (+0.30 mm vs v13 for ~0.25-0.30 mm shrinkage)')
    _set_param('latch_hole_d', '3.5 mm', 'PETG-compensated M3 clearance hole for top-mounted PATIKIL 1.5 in latch')
    _set_param('latch_hole_pitch', '13.97 mm', 'Measured catch plate hole center-to-center B=0.55 in (13.97 mm)')

    start = tl.count
    with StepGuard('19 v14 top latch and petg hardened'):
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
        h_pin = pv('hinge_pin_d')            # 3.6
        l_hd = pv('latch_hole_d')            # 3.5
        l_hp = pv('latch_hole_pitch')        # 13.97

        # Derived coordinates
        in_x = sw / 2.0 + clr_xy             # 14.0 (upper electronics cavity half-width)
        in_x_cab = 9.5                       # 19.0 mm slim lower cable pocket width
        in_z0 = -cph                         # -40.0
        in_z1 = sh + jh + clr_top            # 77.20
        back_z1 = boz + bh + cclr            # 54.50
        in_yf = -(sd + clr_f)                # -17.0
        in_yf_cab = -13.0                    # slim front cable pocket (-13.0..0)
        in_yb = sg + bd + bch + bpg          # 16.60
        in_yb_cab = 9.5                      # slim back cable pocket (0..+9.5)

        z_btn_low = boz + b_low_end          # 29.0
        z_btn_high = z_btn_low + bp          # 43.0
        z_pad_low = z_btn_low - poff         # 25.5
        z_pad_high = z_btn_high + poff       # 46.5
        z_joy = sh + jcz                     # 63.97
        z_m5_btn = 10.50                     # StickS3.stl front M5 Button A center

        # Top-mounted PATIKIL 1.5" toggle latch coordinates (+4.5 mm preload fix vs v13!)
        z_top = 88.0                         # +3.5 mm vs v13 -> 4.5 mm wall + M3x10/12 clearance above HAT
        y_latch_catch = -11.50               # 2 side-by-side M3 holes at X = ±6.985 mm
        y_latch_tog1 = 9.40                  # +20.90 mm span across seam (16.40 in v13 + 3.0 gap + 1.5 preload)
        y_latch_tog2 = y_latch_tog1 + 14.22  # +23.62 mm (measured F = 14.22 mm)
        z_latch_diaph_bot = 83.30            # top of hex pocket (0.20 mm sacrificial bridge diaphragm!)
        z_latch_hole_bot = 83.50             # bottom of M3 screw hole -> 4.50 mm solid wall to Z=88.0

        # ==============================================================
        # 1. HARDWARE STAND-INS (unchanged)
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
        # 2. PALM-TAPERED SHELLS WITH SMOOTH +Z TOP LATCH PLATEAU (133.0 mm tall)
        #    - +X side is 100% smooth & rounded (zero latch pad/ear in thumb web!)
        #    - Top plateau at Z = 88.0 mm fits PATIKIL latch directly (max 14 deg slope, ZERO overhangs)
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
            (80.5,         19.5, 21.5),
            (z_top,        16.5, 20.5),
        ]
        back_stations = [
            (z_bot_dome,   12.5, 14.0),
            (z_base_taper, 14.5, 16.0),
            (-20.0,        16.8, 18.8),
            (0.0,          19.2, 22.5),
            (30.0,         19.0, 22.5),
            (63.0,         22.0, 24.5),
            (80.5,         19.5, 27.5),
            (z_top,        16.5, 29.5),
        ]

        hinge_cx = -20.0
        knuckle_d = 7.6
        pocket_d = knuckle_d + 1.0           # 8.6
        entry_d = 7.4                        # +1.0 mm radial clearance around 5.39 mm M3 head
        hex_af = 5.80                        # anti-rotation M3 hex locknut trap (5.50 mm nut + 0.30 PETG)
        tail_d = 3.6                         # M3 screw tail clearance (PETG compensated)
        back_outer_y_btn = 23.0
        rail_x = sw / 2.0 + cclr             # 12.5

        # ---- FRONT SHELL ----
        occ_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cf = occ_f.component
        cf.name = 'Front Shell'

        bf = _loft_stations(cf, front_stations, -1.0, 'f', 'front palm loft')
        bf.name = 'Front Shell'

        # Stepped Front Cavity + 45-deg sloped upper attic (Z = 77.2..82.0 mm -> 18.4x12.2 mm ceiling)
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

        # 45-deg sloped upper cavity ceiling on Front Shell (shrinks 25x17 mm bridge to 18.4x12.2 mm!)
        f_attic_h = 4.8
        _loft_rect_cut(
            cf, bf,
            in_z1 - 0.1, (-in_x, in_x, in_yf, 0.0),
            in_z1 + f_attic_h, (-in_x + f_attic_h, in_x - f_attic_h, in_yf + f_attic_h, 0.0),
            'front cavity 45deg ceiling',
        )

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

        # Recessed Ø 28.0 mm captive-flange pocket inside Front Shell (Y = -18.6..-16.0 mm)
        # Starts at Y = -16.0 so the top arc clears the bottom corner of the 45-deg front attic slope
        # under simultaneous +4.0 mm +Z slide + 0.30 mm click (still 2.3 mm clear of HAT at Y = -13.7).
        pl_fpk_j = offset_y_plane(cf, '-16.0 mm', name='pl front joy flange pocket')
        sk = cf.sketches.add(pl_fpk_j)
        sk.name = 'sk front joy flange pocket'
        add_circle(sk, (0.0, -16.0, z_joy), 28.0)
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.6 mm', (0, -1, 0), participants=[bf], name='front joy flange pocket')
        sk.isLightBulbOn = False

        # Front M5 Button (Button A, X=0, Z=10.50 mm)
        pl_fpk_m5 = offset_y_plane(cf, '%f mm' % (in_yf + 0.2), name='pl front m5btn flange pocket')
        sk = cf.sketches.add(pl_fpk_m5)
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

        # Front X-rails (full depth along StickS3, stepped back above Z=48 for captive joystick flange)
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

        # Front edge Y-datum ribs along M5StickS3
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

        # Internal +X seam alignment pocket on Front Shell (Z=17.6..42.4, 45-deg roof to Z=44.8, Y=-2.4..0)
        pl_fap = offset_plane(cf, cf.yZConstructionPlane, '14.8 mm', name='pl f align pocket')
        sk = cf.sketches.add(pl_fap)
        sk.name = 'sk f align pocket'
        add_poly(sk, [
            (14.8,  0.5, 17.6),
            (14.8, -2.4, 17.6),
            (14.8, -2.4, 42.4),
            (14.8,  0.5, 45.3),
        ])
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.8 mm', (1, 0, 0), participants=[bf], name='f seam align pocket')
        sk.isLightBulbOn = False

        # Flush-recessed -X spine hinge (Front Shell) — PETG-hardened Ø 3.6 mm bore + 34 mm top entry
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
                '34 mm', (0, 0, 1), participants=[bf], name='f hinge entry bore')
        sk.isLightBulbOn = False

        # Anti-rotation M3 hex locknut trap (Z = 4.5..10.0 mm) + Ø 3.6 mm tail bore (Z = 0.0..4.5 mm)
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

        # Top-mounted PATIKIL 1.5" catch plate holes on Front Shell (+Z top at Z = 88.0 mm):
        #   - 2 side-by-side Ø 3.5 mm M3 holes at X = ±6.985 mm, Y = -11.50 mm (Z = 83.5..88.0 mm, 4.5 mm wall)
        #   - 2 vertical 5.80 mm hex locknut pockets (Z = 77.2..83.3 mm) + 0.20 mm sacrificial bridge diaphragm!
        pl_ftoph = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % z_top, name='pl f top latch')
        pl_ftopx = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (in_z1 - 0.2), name='pl f top latch hex')
        for idx, xh in enumerate([-l_hp / 2.0, l_hp / 2.0]):
            sk = cf.sketches.add(pl_ftoph)
            sk.name = 'sk f top latch hole %d' % idx
            add_circle(sk, (xh, y_latch_catch, z_top), l_hd, 'latch_hole_d')
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_top - z_latch_hole_bot), (0, 0, -1), participants=[bf],
                    name='f top latch hole %d' % idx)
            sk.isLightBulbOn = False

            sk = cf.sketches.add(pl_ftopx)
            sk.name = 'sk f top latch hex %d' % idx
            add_poly(sk, _hex_pts_xy(xh, y_latch_catch, hex_af, in_z1 - 0.2))
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_latch_diaph_bot - (in_z1 - 0.2)), (0, 0, 1), participants=[bf],
                    name='f top latch hex %d' % idx)
            sk.isLightBulbOn = False

        # ---- BACK SHELL ----
        occ_b = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cb = occ_b.component
        cb.name = 'Back Shell'

        bb = _loft_stations(cb, back_stations, 1.0, 'b', 'back palm loft')
        bb.name = 'Back Shell'

        # Stepped Back Cavity + 45-deg sloped upper attic (Z = 54.5..67.0 mm -> 3.0x4.1 mm pinpoint peak!)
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

        # 45-deg sloped upper attic on Back Shell (eliminates 25x16.6 mm flat bridge at Z_print=99.5 mm!)
        b_attic_h = 12.5
        _loft_rect_cut(
            cb, bb,
            back_z1 - 0.1, (-in_x, in_x, 0.0, in_yb),
            back_z1 + b_attic_h, (-in_x + b_attic_h, in_x - b_attic_h, 0.0, in_yb - b_attic_h),
            'back cavity 45deg ceiling',
        )

        # Hinge-arc-cleared USB-C clamping tongue matching 4.5 mm U-slot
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

        # Flush lower-back wrist-strap lug (Z=-45.0..-36.5 mm, 8.5 mm tall, ZERO overhang)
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

        # Internal +X seam alignment tongue on Back Shell (Z=18..42, 45-deg underside crossing Y=0 at Z=18.0)
        pl_bat = offset_plane(cb, cb.yZConstructionPlane, '15.2 mm', name='pl b align tongue')
        sk = cb.sketches.add(pl_bat)
        sk.name = 'sk b align tongue'
        add_poly(sk, [
            (15.2,  1.0, 17.0),
            (15.2, -2.0, 20.0),
            (15.2, -2.0, 42.0),
            (15.2,  1.0, 42.0),
        ])
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '2.0 mm', (1, 0, 0), participants=[bb], name='b seam align tongue')
        sk.isLightBulbOn = False

        # Flush-recessed -X spine hinge (Back Shell) — PETG-hardened Ø 3.6 mm bore + 34 mm top entry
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
                '34 mm', (0, 0, 1), participants=[bb], name='b hinge entry bore')
        sk.isLightBulbOn = False

        # Anti-rotation M3 hex locknut trap (Z = 4.5..10.0 mm) + Ø 3.6 mm tail bore (Z = 0.0..4.5 mm)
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

        # Top-mounted PATIKIL 1.5" toggle lever holes on Back Shell (+Z top at Z = 88.0 mm):
        #   - 2 in-line Ø 3.5 mm M3 holes at X = 0.0 mm, Y = +9.40 & +23.62 mm (Z = 83.5..88.0 mm, 4.5 mm wall)
        #   - 2 side-entry anti-rotation 5.80 mm M3 hex locknut slots (Z = 79.0..83.3 mm) + 0.20 mm sacrificial
        #     bridge diaphragms (Z = 83.3..83.5 mm) + Ø 3.6 mm screw tail relief down to Z = 75.0 mm!
        z_btog_slot_bot = 79.0
        z_btog_tail_bot = 75.0
        pl_btoph = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_top, name='pl b top latch')
        pl_btopx = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_btog_slot_bot, name='pl b top latch hex')
        pl_btopt = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_btog_tail_bot, name='pl b top latch tail')
        for idx, (yh, y_open, v_sign) in enumerate([
            (y_latch_tog1, -1.0,  1.0),   # Hole 1: opens at Y=0 seam (60-deg V-seat at +Y)
            (y_latch_tog2, 33.0, -1.0),   # Hole 2: opens at +Y upper back (60-deg V-seat at -Y)
        ]):
            sk = cb.sketches.add(pl_btoph)
            sk.name = 'sk b top latch hole %d' % idx
            add_circle(sk, (0.0, yh, z_top), l_hd, 'latch_hole_d')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_top - z_latch_hole_bot), (0, 0, -1), participants=[bb],
                    name='b top latch hole %d' % idx)
            sk.isLightBulbOn = False

            sk = cb.sketches.add(pl_btopx)
            sk.name = 'sk b top latch hex %d' % idx
            add_poly(sk, _hex_trap_y_pts_xy(0.0, yh, hex_af, y_open, v_sign, z_btog_slot_bot))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_latch_diaph_bot - z_btog_slot_bot), (0, 0, 1), participants=[bb],
                    name='b top latch hex %d' % idx)
            sk.isLightBulbOn = False

            sk = cb.sketches.add(pl_btopt)
            sk.name = 'sk b top latch tail %d' % idx
            add_circle(sk, (0.0, yh, z_btog_tail_bot), tail_d)
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_btog_slot_bot - z_btog_tail_bot + 0.5), (0, 0, 1), participants=[bb],
                    name='b top latch tail %d' % idx)
            sk.isLightBulbOn = False

        # ==============================================================
        # 3A. OPTION 1: COMPACT Ø 16.0 mm CAPTIVE JOYSTICK CAP WITH Ø 7.6 mm NECK (unchanged)
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        y_neck_base = -14.0
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk joy cap v12 revolve'
        rev_pts = [
            (0.0, y_neck_base, z_joy + 0.0),
            (0.0, y_neck_base, z_joy + 3.45),
            (0.0, -14.35,      z_joy + 3.80),
            (0.0, -16.80,      z_joy + 3.80),
            (0.0, -16.80,      z_joy + 9.80),
            (0.0, -18.10,      z_joy + 9.80),
            (0.0, -18.40,      z_joy + 9.50),
            (0.0, -18.40,      z_joy + 4.00),
            (0.0, -23.70,      z_joy + 4.00),
            (0.0, -27.70,      z_joy + 8.00),
            (0.0, -29.50,      z_joy + 8.00),
            (0.0, -29.50,      z_joy + 6.80),
            (0.0, -28.10,      z_joy + 5.20),
            (0.0, -27.10,      z_joy + 2.50),
            (0.0, -27.10,      z_joy + 0.00),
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
        # 3B. OPTION 2: OPEN-CENTER SNAP-ON Ø 24.0 mm 12-RIBBED HIGH-GRIP CROWN (unchanged)
        # ==============================================================
        occ_wc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cwc = occ_wc.component
        cwc.name = 'Joystick Cap Wide Crown'

        sk_wc = cwc.sketches.add(cwc.yZConstructionPlane)
        sk_wc.name = 'sk wide crown open collar'
        wc_pts = [
            (0.0, -26.20, z_joy + 8.60),
            (0.0, -26.20, z_joy + 10.00),
            (0.0, -28.20, z_joy + 12.00),
            (0.0, -31.40, z_joy + 12.00),
            (0.0, -31.40, z_joy + 9.60),
            (0.0, -30.50, z_joy + 7.30),
            (0.0, -29.60, z_joy + 8.20),
            (0.0, -26.60, z_joy + 8.20),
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
        # 4. SUPPORT-FREE FLAT, WIDER ANTI-ROCKING BACK BUTTON PLUNGERS (unchanged)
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
        # 5. FRONT M5 BUTTON (BUTTON A) — TWO SWAPPABLE ZERO-SUPPORT HATS (unchanged)
        # ==============================================================
        m5_y_in = -16.6
        m5_ft = 1.2
        m5_y_sh0 = m5_y_in - m5_ft           # -17.8
        m5_fw, m5_fh = 18.6, 14.0
        m5_sw, m5_sh = 12.2, 7.2

        m5_hat_specs = [
            ('Front M5 Button Flush',      0.0,  -21.6, 0.6),
            ('Front M5 Button Protruding', 36.0, -27.5, 1.5),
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

    group_since(start, '19 v14 top latch and petg hardened')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
