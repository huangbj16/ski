# Step 12 (v8): Full 3D hardware cradles, print-ready bottom-up geometry, hinge-arc-cleared
# coaxial USB-C exit, offset captive trigger paddles with centered actuator nubs, and
# support-free D-socket Joystick Cap.
#
# Key v8 changes (per SPEC.md Draft v1.2, trusting official M5Stack STLs & engineering drawing):
#   1. Hardware stand-ins synced to official specs:
#      - M5StickS3: 24 x 48 x 14.0 mm body + centered M5 button (+1.0 mm to Y=-15.0)
#      - Joystick HAT: 24 x 28.63 x 13.7 mm body + bare Ø 4.0 mm (3.0 mm D-flat) x 3.0 mm shaft at Z=63.97
#      - Dual Button Unit: 24 x 48 x 8.0 mm body + 4.0 mm button shrouds at Z=29.0 & 43.0, stack_gap=0.6 mm
#      - Grove Cable Keepout: 14.0 mm wide (X=-7..+7, Y=-12..+8, Z=-22..0)
#   2. Print-ready upright BOTTOM-UP orientation (Z = -27.0 mm dead-flat on build plate):
#      - Outer bottom dome slopes 35.5 deg (self-supporting); USB-C U-slot, clamping tongue,
#        and flush lower-back wrist-strap lug all sit flat on Z = -27.0 mm.
#      - Exact 45 deg -Z undersides on +X latch pads, Front/Back bottom Z-support shelves,
#        Front X-rails, and Front Y-datum ribs.
#      - Removed no-op y0 trims (0 unhealthy timeline items).
#   3. Coaxial USB-C lay-in U-slot (Front Shell, X=0, Y=0..-9.9, Ø 5.5 mm end) +
#      hinge-arc-cleared Back Shell clamping tongue (+X tapered (+2.5, 0) -> (+1.3, -7.1))
#      so clamshell swings 0..180 deg around (-20, 0) with >= 0.25 mm clearance.
#   4. Full captive 3D cradles (0.5 mm per-side clearance):
#      - Front Shell: Z = -0.5..77.2 mm (77.7 mm vs 76.63 mm stack), 17.0 mm bottom plug channel,
#        full-height X-rails (X=±12.5), front edge Y-datum ribs (Y=-14.5, 2 mm clear of M5 button).
#      - Back Shell: cavity stops at Z=54.5 mm top Z-stop ceiling, bottom shoulders at Z=5.5 mm
#        with 15.0 mm Grove notch (X=-7.5..+7.5), snug X-rails (X=±12.5), stack_gap=0.6 mm.
#   5. Support-free Joystick Cap: tapered stem nose (Ø 6.5 @ Y=-14.5 -> Ø 8.5 @ Y=-17.5),
#      Ø 4.30 mm (3.35 mm D-flat, 3.0 mm deep) socket, conical-beveled Ø 24 mm thumb pad
#      (Y=-26.0..-29.0, 0.8 mm x 45 deg bed chamfer, 1.0 mm dish) for > 20 deg tilt & click clearance.
#   6. Offset ("cranked") back trigger paddles (Z=25.5 & 46.5 mm, 21 mm pitch, 12 mm gap):
#      - Asymmetric 22 x 16.0 x 1.2 mm inner flanges (Z=19..35 & 37..53 mm; 2.0 mm gap, >= 1.6 mm capture)
#      - Centered Ø 9.0 x 0.8 mm inner actuator nubs at Z=29.0 & 43.0 mm (clear fixed Ø 17.8 mm shrouds).
#
# Way back to v7: open versions/case_v07_usbc_exit.f3d or backup/case_v07_usbc_exit_20261209_110305.f3d.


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


def _add_d_profile_xz(sketch, y_mm, z_center, dia, flat_width):
    """Closed D-shaped profile centered at (0, y_mm, z_center) with flat on +X side."""
    r = dia / 2.0
    xf = flat_width - r
    dz = math.sqrt(max(0.0, r * r - xf * xf))
    p_top = sk_pt(sketch, (xf, y_mm, z_center + dz))
    p_mid = sk_pt(sketch, (-r, y_mm, z_center))
    p_bot = sk_pt(sketch, (xf, y_mm, z_center - dz))
    arc = sketch.sketchCurves.sketchArcs.addByThreePoints(p_top, p_mid, p_bot)
    sketch.sketchCurves.sketchLines.addByTwoPoints(arc.startSketchPoint, arc.endSketchPoint)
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
    need_write('Step 12 builds v8 with full 3D cradles, bottom-up printability, and hinge-cleared USB-C exit')

    for gname in ['12 v8 cradles and printability', '11 v7 usbc exit']:
        _delete_group_by_name(gname)

    start = timeline().count

    with StepGuard('12 v8 cradles and printability'):
        # ---- Update parameters to official downloaded specs & v8 design ----
        _set_param('joy_h', '28.63 mm', 'DRAWING-VERIFIED: hatjoystick_drawing.png body height')
        _set_param('joy_d', '13.7 mm', 'DRAWING-VERIFIED: hatjoystick_drawing.png body depth')
        _set_param('joy_center_z', '15.97 mm', 'DRAWING-VERIFIED: 28.63 - 12.66 mm above StickS3 top')
        _set_param('joy_shaft_d', '4 mm', 'DRAWING-VERIFIED: bare Ø 4.0 mm shaft (3.0 mm D-flat)')
        _set_param('joy_shaft_len', '3 mm', 'DRAWING-VERIFIED: 16.7 - 13.7 = 3.0 mm bare protrusion')
        _set_param('stack_gap', '0.6 mm', 'v8: tightened Y-clamping gap for thin latex')
        _set_param('cradle_clr', '0.5 mm', 'v8: per-side cradle clearance for thin latex + FDM tolerance')
        _set_param('clr_top', '0.57 mm', 'v8: top clearance above 76.63 mm stack -> Z=77.20 mm ceiling')
        _set_param('back_plunger_gap', '2.5 mm', 'v8: space for 0.8 mm nub + 1.2 mm flange + latex -> in_yb=15.1 mm')
        _set_param('usb_exit_d', '5.5 mm', 'v8: coaxial lay-in USB-C U-slot diameter')
        _set_param('usb_exit_y', '-9.9 mm', 'STL-VERIFIED: StickS3 USB-C port center Y from back face')
        _set_param('paddle_w', '18 mm', 'v8: offset horizontal back trigger paddle width')
        _set_param('paddle_h', '9 mm', 'v8: offset horizontal back trigger paddle height')
        _set_param('paddle_offset_z', '3.5 mm', 'v8: ±3.5 mm Z-shift -> 21.0 mm pitch / 12.0 mm gap')
        _set_param('joy_cap_h', '6.5 mm', 'v8: support-free thumbstick cap profile')

        sw = pv('stick_w')                   # 24.0
        sh = pv('stick_h')                   # 48.0
        sd = pv('stick_d')                   # 15.0 (14.0 body + 1.0 M5 button)
        sd_body = 14.0                       # STL-VERIFIED: StickS3 body depth at edges
        jw = pv('joy_w')                     # 24.0
        jh = pv('joy_h')                     # 28.63
        jd = pv('joy_d')                     # 13.7
        jcz = pv('joy_center_z')             # 15.97
        jsd = pv('joy_shaft_d')              # 4.0
        jsl = pv('joy_shaft_len')            # 3.0
        jcd = pv('joy_cap_d')                # 24.0
        bw = pv('btn_unit_w')                # 24.0
        bh = pv('btn_unit_h')                # 48.0
        bd = pv('btn_unit_d')                # 8.0
        bp = pv('btn_pitch')                 # 14.0
        bcd = pv('btn_cap_d')                # 12.0
        bch = pv('btn_cap_h')                # 4.0
        boz = pv('btn_offset_z')             # 6.0
        b_low_end = pv('btn_low_from_end')   # 23.0
        sg = pv('stack_gap')                 # 0.6
        cclr = pv('cradle_clr')              # 0.5
        cph = pv('cable_pocket_h')           # 22.0
        usb_d = pv('usb_exit_d')             # 5.5
        usb_y = pv('usb_exit_y')             # -9.9
        clr_xy = pv('clr_xy')                # 2.0
        clr_f = pv('clr_front')              # 2.0
        clr_t = pv('clr_top')                # 0.57
        bpg = pv('back_plunger_gap')         # 2.5
        jod = pv('joy_opening_d')            # 18.0
        pclr = pv('plunger_clr')             # 0.4
        p_prot = pv('plunger_protrusion')    # 6.0
        pw = pv('paddle_w')                  # 18.0
        ph = pv('paddle_h')                  # 9.0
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
        # 1. HARDWARE STAND-INS (Official STL + Drawing verified)
        # ==============================================================
        occ_hw = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        hw = occ_hw.component
        hw.name = 'Hardware'

        # M5StickS3: 24 x 48 x 14.0 mm main body + centered M5 front button (+1.0 mm to Y=-15.0)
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

        # Joystick HAT: 24 x 28.63 x 13.7 mm body + bare Ø 4.0 mm (3.0 mm D-flat) x 3.0 mm shaft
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
        prof_shaft = _add_d_profile_xz(sk, -jd, z_joy, jsd, 3.0)
        extrude(hw, prof_shaft, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                'joy_shaft_len', (0, -1, 0), participants=[joy_body], name='hw Joystick Shaft')
        sk.isLightBulbOn = False

        # Mini Dual Button Unit: 24 x 48 x 8.0 mm body + 4.0 mm shrouds/caps at Z=29 & 43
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

        # USB-C + Grove Cable Keepout: 14.0 mm wide centered (clears 17 mm Front & 15 mm Back channels)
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
        entry_d = 6.2
        nut_d = 7.0
        latch_x_face = 22.0
        latch_zc = 33.0
        back_outer_y_btn = 21.5

        # ---- FRONT SHELL ----
        occ_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cf = occ_f.component
        cf.name = 'Front Shell'

        bf = _loft_stations(cf, front_stations, -1.0, 'f', 'front palm loft')
        bf.name = 'Front Shell'

        # Main interior cavity: Z = -22.0..77.20 mm
        pl_iz0 = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % in_z0, name='pl front in z0')
        sk = cf.sketches.add(pl_iz0)
        sk.name = 'sk front cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, in_yf, 0.0, in_z0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h_front, (0, 0, 1), participants=[bf], name='front cavity')
        sk.isLightBulbOn = False

        # Coaxial USB-C lay-in U-slot through flat bottom dome (X=0, Y=0..-9.9, Ø 5.5 mm end)
        pl_fusb = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (in_z0 + 1.0), name='pl front usb slot')
        sk = cf.sketches.add(pl_fusb)
        sk.name = 'sk front usb slot'
        prof_uslot = _add_u_slot_xy(sk, in_z0 + 1.0, usb_d / 2.0, 1.0, usb_y)
        extrude(cf, prof_uslot, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, -1), participants=[bf], name='front usb u-slot')
        sk.isLightBulbOn = False

        # Front joystick opening centered at Z = 63.97 mm
        pl_fw = offset_y_plane(cf, '-26 mm', name='pl front joy cut')
        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front joy opening'
        add_circle(sk, (0.0, -26.0, z_joy), jod, 'joy_opening_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '11 mm', (0, 1, 0), participants=[bf], name='front joy opening')
        sk.isLightBulbOn = False

        # Full-height snug X-rails (X=±12.5, Z=-0.5..77.2) with 45 deg -Z print chamfer
        rail_x = sw / 2.0 + cclr             # 12.5
        z_f_shelf = -cclr                    # -0.5
        pl_fr_y = offset_y_plane(cf, '%f mm' % (-0.2), name='pl front xrails')
        for side_name, x_wall, x_in in [('left', -in_x, -rail_x), ('right', in_x, rail_x)]:
            sk = cf.sketches.add(pl_fr_y)
            sk.name = 'sk front xrail %s' % side_name
            dx_r = abs(x_wall - x_in)        # 1.5 mm -> 45 deg ramp Z=-2.0..-0.5
            pts = [
                (x_wall, -0.2, z_f_shelf - dx_r),
                (x_in,   -0.2, z_f_shelf),
                (x_in,   -0.2, in_z1),
                (x_wall, -0.2, in_z1),
            ]
            add_poly(sk, pts)
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (abs(in_yf) - 0.2), (0, -1, 0), participants=[bf],
                    name='front xrail %s' % side_name)
            sk.isLightBulbOn = False

        # Bottom Z-support shelves at Z=-0.5 (17.0 mm center channel X=-8.5..+8.5) w/ 45 deg -Z underside
        for side_name, x_wall, x_in in [('left', -in_x, -8.5), ('right', in_x, 8.5)]:
            sk = cf.sketches.add(pl_fr_y)
            sk.name = 'sk front zshelf %s' % side_name
            dx_s = abs(x_wall - x_in)        # 5.5 mm -> exact 45 deg ramp
            pts = [
                (x_wall, -0.2, z_f_shelf - 1.5 - dx_s),
                (x_in,   -0.2, z_f_shelf - 1.5),
                (x_in,   -0.2, z_f_shelf),
                (x_wall, -0.2, z_f_shelf),
            ]
            add_poly(sk, pts)
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (sd_body + cclr - 0.2), (0, -1, 0), participants=[bf],
                    name='front zshelf %s' % side_name)
            sk.isLightBulbOn = False

        # Front edge Y-datum ribs (Y=-17.0..-14.5, X=±10.5..±14.0) w/ 45 deg -Z underside
        y_datum = -(sd_body + cclr)          # -14.5
        dy_rib = abs(in_yf - y_datum)        # 2.5 mm -> exact 45 deg ramp Z=-3.0..-0.5
        for side_name, x_start, direction in [('left', -in_x, (1, 0, 0)), ('right', in_x, (-1, 0, 0))]:
            pl_rib = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % x_start,
                                  name='pl front yrib %s' % side_name)
            sk = cf.sketches.add(pl_rib)
            sk.name = 'sk front yrib %s' % side_name
            pts = [
                (x_start, in_yf,   z_f_shelf - dy_rib),
                (x_start, y_datum, z_f_shelf),
                (x_start, y_datum, in_z1),
                (x_start, in_yf,   in_z1),
            ]
            add_poly(sk, pts)
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '3.5 mm', direction, participants=[bf], name='front yrib %s' % side_name)
            sk.isLightBulbOn = False

        # Flush-recessed -X spine hinge (Front Shell: center pocket + 2 outer knuckles + bores)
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

        # 50 deg hinge-opening relief bevel on -X spine outside knuckle zone (Z=-27..10 & Z=56..84.5)
        # Allows Back Shell to swing open > 90 deg around X=-20, Y=0 without pommel/head binding
        for rname, rz0, rlen in [('bot', -28.0, 38.0), ('top', 56.0, 30.0)]:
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

        # +X Toggle latch pad with exact 45 deg -Z self-supporting underside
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

        # Main interior cavity stops at Z = 54.50 mm (built-in top Z-stop ceiling for Dual Button Unit)
        pl_biz0 = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % in_z0, name='pl back in z0')
        sk = cb.sketches.add(pl_biz0)
        sk.name = 'sk back cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, 0.0, in_yb, in_z0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h_back, (0, 0, 1), participants=[bb], name='back cavity')
        sk.isLightBulbOn = False

        # Hinge-arc-cleared USB-C clamping tongue on flat bottom dome (Z=-27..-22, Y=0..-7.1)
        # +X edge tapers (+2.5, 0) -> (+1.3, -7.1) so R <= 22.5 mm from hinge (-20, 0) -> zero swing collision
        pl_bt = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_bot_dome, name='pl back usb tongue')
        sk = cb.sketches.add(pl_bt)
        sk.name = 'sk back usb tongue'
        add_poly(sk, [
            (-2.5,  2.5,  z_bot_dome),
            ( 2.5,  2.5,  z_bot_dome),
            ( 2.5,  0.0,  z_bot_dome),
            ( 1.3, -7.1,  z_bot_dome),
            (-2.5, -7.1,  z_bot_dome),
        ])
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bb], name='back usb clamping tongue')
        sk.isLightBulbOn = False

        # Flush lower-back wrist-strap lug (Z=-27..-17, flat on build plate, vertical 10x5 mm pass-through)
        sk = cb.sketches.add(pl_bt)
        sk.name = 'sk wrist strap lug'
        add_poly(sk, _rect_xy(-9.0, 9.0, 15.5, 31.0, z_bot_dome))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '10 mm', (0, 0, 1), participants=[bb], name='wrist strap lug')
        sk.isLightBulbOn = False

        pl_ss = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % (z_bot_dome - 1.0), name='pl strap slot')
        sk = cb.sketches.add(pl_ss)
        sk.name = 'sk strap slot'
        add_poly(sk, _rect_xy(-5.0, 5.0, 22.5, 27.5, z_bot_dome - 1.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '12 mm', (0, 0, 1), participants=[bb], name='wrist strap slot')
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
        hw_cut = pw + 2.0 * pclr             # 18.8
        hh_cut = ph + 2.0 * pclr             # 9.8
        for label, zp in [('lower', z_pad_low), ('upper', z_pad_high)]:
            sk = cb.sketches.add(pl_bw)
            sk.name = 'sk back paddle hole %s' % label
            add_poly(sk, _rect_xz(-hw_cut / 2.0, hw_cut / 2.0, zp - hh_cut / 2.0, zp + hh_cut / 2.0, 26.0))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '14 mm', (0, -1, 0), participants=[bb], name='back paddle hole %s' % label)
            sk.isLightBulbOn = False

        # Snug X-rails (X=±12.5, Z=5.5..54.5) w/ 45 deg -Z underside
        z_b_shelf = boz - cclr               # 5.5
        pl_br_y = offset_y_plane(cb, '0.2 mm', name='pl back xrails')
        for side_name, x_wall, x_in in [('left', -in_x, -rail_x), ('right', in_x, rail_x)]:
            sk = cb.sketches.add(pl_br_y)
            sk.name = 'sk back xrail %s' % side_name
            dx_r = abs(x_wall - x_in)        # 1.5 mm -> 45 deg ramp
            pts = [
                (x_wall, 0.2, z_b_shelf - dx_r),
                (x_in,   0.2, z_b_shelf),
                (x_in,   0.2, back_z1),
                (x_wall, 0.2, back_z1),
            ]
            add_poly(sk, pts)
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (in_yb - 0.2), (0, 1, 0), participants=[bb],
                    name='back xrail %s' % side_name)
            sk.isLightBulbOn = False

        # Bottom Z-stop shoulders at Z=5.5 (15.0 mm Grove notch X=-7.5..+7.5) w/ 45 deg -Z underside
        for side_name, x_wall, x_in in [('left', -in_x, -7.5), ('right', in_x, 7.5)]:
            sk = cb.sketches.add(pl_br_y)
            sk.name = 'sk back zshelf %s' % side_name
            dx_s = abs(x_wall - x_in)        # 6.5 mm -> exact 45 deg ramp
            pts = [
                (x_wall, 0.2, z_b_shelf - 1.5 - dx_s),
                (x_in,   0.2, z_b_shelf - 1.5),
                (x_in,   0.2, z_b_shelf),
                (x_wall, 0.2, z_b_shelf),
            ]
            add_poly(sk, pts)
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '9.8 mm', (0, 1, 0), participants=[bb],
                    name='back zshelf %s' % side_name)
            sk.isLightBulbOn = False

        # Flush-recessed -X spine hinge (Back Shell: 2 outer pockets + center knuckle + bores)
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

        # 50 deg hinge-opening relief bevel on -X spine outside knuckle zone (Z=-27..10 & Z=56..84.5)
        for rname, rz0, rlen in [('bot', -28.0, 38.0), ('top', 56.0, 30.0)]:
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

        # +X Toggle latch catch pad with exact 45 deg -Z self-supporting underside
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
        # 3. SUPPORT-FREE JOYSTICK CAP (Revolved profile + D-flat socket)
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        # Half-section on YZ plane (X=0), revolved 360 deg around axis (0, y, z_joy):
        #   - Tapered stem nose Ø 6.5 mm at Y=-14.5 -> Ø 8.5 mm at Y=-17.5 (0.8 mm click clearance to HAT -13.7)
        #   - Cylindrical stem Ø 8.5 mm from Y=-17.5 to Y=-23.5 (clears Ø 18 mm hole at full 20 deg tilt)
        #   - Conical flare to Ø 24.0 mm at Y=-28.5 (> 20 deg tilt clearance to Front Shell Y=-22.0 in all axes)
        #   - 0.8 mm x 45 deg bed-contact chamfer at Y=-30.2..-31.0
        #   - Shallow 1.0 mm x 45 deg beveled concave thumb dish at Y=-31.0..-30.0
        y_stem_tip = -14.5
        r_pad = jcd / 2.0                    # 12.0
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk joy cap revolve'
        rev_pts = [
            (0.0, y_stem_tip, z_joy + 0.0),
            (0.0, y_stem_tip, z_joy + 3.25),
            (0.0, -17.5,      z_joy + 4.25),
            (0.0, -24.5,      z_joy + 4.25),
            (0.0, -29.2,      z_joy + r_pad),
            (0.0, -30.2,      z_joy + r_pad),
            (0.0, -31.0,      z_joy + r_pad - 0.8),
            (0.0, -31.0,      z_joy + r_pad - 2.5),
            (0.0, -30.0,      z_joy + r_pad - 3.5),
            (0.0, -30.0,      z_joy + 0.0),
        ]
        rev_lines = add_poly(sk_rev, rev_pts)
        axis_line = rev_lines[-1]            # closing line along r=0 axis
        revs = cjc.features.revolveFeatures
        rin = revs.createInput(profile_by_area(sk_rev), axis_line,
                               adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin.setAngleExtent(False, vi('360 deg'))
        f_rev = revs.add(rin)
        f_rev.name = 'joy cap revolve'
        bjc = f_rev.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk_rev.isLightBulbOn = False

        # Bare-shaft D-flat socket: Ø 4.30 mm, 3.35 mm across flat, 3.0 mm deep (Y=-14.5..-17.5)
        pl_js = offset_y_plane(cjc, '%f mm' % y_stem_tip, name='pl joy stem tip')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy d-socket'
        prof_dsock = _add_d_profile_xz(sk, y_stem_tip, z_joy, 4.30, 3.35)
        extrude(cjc, prof_dsock, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3.0 mm', (0, -1, 0), participants=[bjc], name='joy d-socket')
        sk.isLightBulbOn = False

        # Gentle 0.4 mm entry chamfer on D-socket rim at Y = -14.5 mm
        sock_rim_edges = [
            e for e in bjc.edges
            if abs(e.startVertex.geometry.y / MM - y_stem_tip) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_stem_tip) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM,
                           e.startVertex.geometry.z / MM - z_joy) < 2.6
        ]
        _add_chamfer(cjc, sock_rim_edges, '0.4 mm', 'joy socket entry chamfer')

        # ==============================================================
        # 4. OFFSET CAPTIVE TRIGGER PADDLES (Asymmetric flanges + Ø 9 mm nubs)
        # ==============================================================
        # Native shroud tips at Y = 12.6; inner back wall at Y = 15.1 (back_plunger_gap = 2.5 mm)
        #   - Centered Ø 9.0 x 0.8 mm nub: Y = 12.9..13.7 (0.3 mm clear of stand-in tip)
        #   - Rigid 22 x 16.0 x 1.2 mm flange: Y = 13.7..14.9 (0.2 mm clear of inner back wall)
        #   - Offset 18 x 9.0 mm paddle: Y = 14.9..27.5 (~6 mm past outer back wall)
        y_nub0 = sg + bd + bch + 0.3         # 12.9
        nub_h = 0.8                          # to 13.7
        nub_d = 9.0
        y_flange0 = y_nub0 + nub_h           # 13.7
        flange_t = 1.2                       # to 14.9
        flange_w = pw + 4.0                  # 22.0 (1.6 mm capture per X side; 1.5 mm clear of X-rails)
        y_pad0 = y_flange0 + flange_t        # 14.9
        y_tip = back_outer_y_btn + p_prot    # 27.5
        pad_len = y_tip - y_pad0             # 12.6

        plunger_specs = [
            ('Upper Button Plunger', z_btn_high, z_pad_high, 37.0, 53.0, True),
            ('Lower Button Plunger', z_btn_low,  z_pad_low,  19.0, 35.0, False),
        ]
        for cname, z_btn, z_pad, zf0, zf1, add_ridge in plunger_specs:
            occ_p = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cp = occ_p.component
            cp.name = cname

            # Asymmetric captive inner flange (22 x 16.0 x 1.2 mm)
            pl_f = offset_y_plane(cp, '%f mm' % y_flange0, name='pl flange')
            sk = cp.sketches.add(pl_f)
            sk.name = 'sk flange'
            add_poly(sk, _rect_xz(-flange_w / 2.0, flange_w / 2.0, zf0, zf1, y_flange0))
            f = extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % flange_t, (0, 1, 0), name='paddle flange')
            bp_body = f.bodies.item(0)
            bp_body.name = cname
            sk.isLightBulbOn = False

            # Centered Ø 9.0 x 0.8 mm inner actuator nub aligned to native button center
            sk = cp.sketches.add(pl_f)
            sk.name = 'sk actuator nub'
            add_circle(sk, (0.0, y_flange0, z_btn), nub_d)
            extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % nub_h, (0, -1, 0), participants=[bp_body], name='actuator nub')
            sk.isLightBulbOn = False

            # Offset horizontal trigger paddle (18 x 9.0 mm)
            pl_c = offset_y_plane(cp, '%f mm' % y_pad0, name='pl paddle')
            sk = cp.sketches.add(pl_c)
            sk.name = 'sk paddle'
            add_poly(sk, _rect_xz(-pw / 2.0, pw / 2.0, z_pad - ph / 2.0, z_pad + ph / 2.0, y_pad0))
            extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % pad_len, (0, 1, 0), participants=[bp_body], name='paddle body')
            sk.isLightBulbOn = False

            # Tactile ridge near upper edge of Upper paddle (Z = 48.0 mm)
            if add_ridge:
                z_ridge = z_pad + 1.5        # 48.0 mm
                pl_t = offset_y_plane(cp, '%f mm' % y_tip, name='pl ridge')
                sk = cp.sketches.add(pl_t)
                sk.name = 'sk tactile ridge'
                add_poly(sk, _rect_xz(-6.0, 6.0, z_ridge - 1.25, z_ridge + 1.25, y_tip))
                extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '1.8 mm', (0, 1, 0), participants=[bp_body], name='tactile ridge')
                sk.isLightBulbOn = False

            # Smooth 1.5 mm tip rim fillets on outer paddle perimeter
            tip_edges = [
                e for e in bp_body.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
                and abs(e.startVertex.geometry.y / MM - y_tip) < 0.2
                and abs(e.endVertex.geometry.y / MM - y_tip) < 0.2
                and (abs(abs(e.startVertex.geometry.x / MM) - pw / 2.0) < 0.2
                     or abs(abs(e.startVertex.geometry.z / MM - z_pad) - ph / 2.0) < 0.2)
            ]
            _add_fillet(cp, tip_edges, '1.5 mm', '%s tip rim fillet' % cname)

        design.activateRootComponent()

    group_since(start, '12 v8 cradles and printability')
    for label, _occ, b in visible_solids():
        log(label, 'vol=', round(volume_mm3(b), 2), 'bbox=', bbox_mm(b))
