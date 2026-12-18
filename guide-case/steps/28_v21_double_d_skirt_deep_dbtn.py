# Step 28 (v21): Double-D Keyhole Joystick Skirt + Caliper-Verified 15.13 mm Dual-Button Back Shell & Plungers
#   Built from physical v20 black PETG assembly testing (IMG_3897.HEIC, IMG_3898.HEIC, IMG_3900.HEIC)
#   and caliper measurements of the real Mini Dual Button Unit (17.78 x 4.09 mm raised white stadium collar
#   + 15.13 mm unpressed -> 14.35 mm clicked Red/Blue button cap height):
#
#   ZERO reprint of Front Shell, Hand Guard, Joystick Caps (Crown24 / Cup18), Front M5, or Side Buttons!
#   Only 4 printable bodies change (in their own undoable timeline group '28 v21 double d skirt deep dbtn'):
#     1. Joystick Retaining Clip (joystick_retaining_clip.stl, ~3 min print):
#        - Reshaped from Ø 27.40 mm round + bottom tail to a Ø 27.20 x 21.30 mm Double-D disk (R = 13.60 mm
#          with parallel top/bottom flats at Z = z_joy ± 10.65 mm) and horizontal -X -> center keyhole
#          (Ø 9.50 mm entry at X = -6.80 mm -> 5.72 mm throat -> Ø 6.24 mm grip socket + 0.53 mm horizontal
#          stadium shoulder seat + horizontal PETG spring-jaw flex slots).
#        - Installs directly into the EXISTING printed black PETG v20 Front Shell: hold sideways (21.50 mm)
#          and angle ~15 deg past the 21.00 mm lower M5StickS3 cradle ribs onto the 27.90 mm lower runway,
#          spin 90 deg flat inside the pocket (R = 13.60 < 13.95 mm), slide straight up (+Z) under both
#          ±9.00 mm upper anti-tilt rails, shift right (+3.40 mm), poke existing Joystick Cap in at right
#          (+3.40 mm), and push left to center (X = 0) -> CLICK!
#     2. Back Shell (back_shell.stl):
#        - Keeps the Y = +8.15 mm full-height rigid white-housing stop rails (|X| = 9.45..12.20 mm -> 18.90 mm
#          channel clears the measured 17.78 mm raised white stadium collar by 0.56 mm/side!) and 24.40 mm
#          outer X-rail width ("the outer width feels fine"), plus identical Y = 0 split seam, bottom hinge,
#          and top latch holes so it bolts directly onto the existing v20 Front Shell.
#        - Deepens the plunger pocket by +3.50 mm (in_yb = 13.40 -> 16.90 mm, mid-back outer loft +1.2 mm
#          to 23.7..25.0 mm so rear wall stays >= 6.8 mm thick) with entry-threshold snap ribs moved to
#          Y = +12.90..+13.50 mm so resting plungers sit at Y = +15.50 mm (+0.41 mm air gap over the measured
#          +15.09 mm Red/Blue caps, zero cross-triggering, full click past +14.31 mm!).
#     3. Upper Button Plunger & Lower Button Plunger (upper_button_plunger.stl, lower_button_plunger.stl):
#        - Snap-slotted 18.30 x 17.50 x 1.20 mm flanges shifted to Y = +15.50..+16.70 mm (+0.41 mm pre-gap,
#          clicks Red/Blue cleanly across -0.80..-1.40 mm stroke with 0.0000 mm3 shell friction).
#     4. Hardware -> Dual Button Unit stand-in updated to true caliper geometry (8.00 mm base + 17.78 x 4.09 mm
#        white stadium collar + Ø 11.55 mm Red/Blue caps to 15.13 mm total height).
#
# Way back to v20: suppress timeline group '28 v21 double d skirt deep dbtn', or open
# guide-case/versions/case_v20_integrated_petg_final.f3d or guide-case/backup/case_v20_integrated_petg_final_20261218_115937.f3d.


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
    for idx, st in enumerate(stations):
        z_mm = st[0]
        pl = offset_plane(component, component.xYConstructionPlane, '%f mm' % z_mm,
                          name='pl %s s%d' % (prefix, idx))
        sk = component.sketches.add(pl)
        sk.name = 'sk %s s%d' % (prefix, idx)
        prof = _add_half_pill_profile(sk, z_mm, st[1], st[2], sign_y)
        lin.loftSections.add(prof)
        sketches.append(sk)
    f = lofts.add(lin)
    f.name = name
    for sk in sketches:
        sk.isLightBulbOn = False
    return f.bodies.item(0)


def _loft_rect_cut(component, body_target, z0, r0, z1, r1, name):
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


def _add_teardrop_yz(sketch, x_mm, yc, zc, dia):
    r = dia / 2.0
    s = r / math.sqrt(2.0)
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    p_r = pts.add(sk_pt(sketch, (x_mm, yc + s, zc + s)))
    p_top = pts.add(sk_pt(sketch, (x_mm, yc, zc + r * math.sqrt(2.0))))
    p_l = pts.add(sk_pt(sketch, (x_mm, yc - s, zc + s)))
    lines.addByTwoPoints(p_r, p_top)
    lines.addByTwoPoints(p_top, p_l)
    arcs.addByThreePoints(p_l, sk_pt(sketch, (x_mm, yc, zc - r)), p_r)
    return profile_by_area(sketch)


def _add_side_entry_hex_slot_xy(sketch, xc, yc, af, x_open_left, z_mm):
    h = af / 2.0
    r = af / math.sqrt(3.0)
    a = r / 2.0
    return add_poly(sketch, [
        (x_open_left, yc - h, z_mm),
        (xc + a,      yc - h, z_mm),
        (xc + r,      yc,     z_mm),
        (xc + a,      yc + h, z_mm),
        (x_open_left, yc + h, z_mm),
    ])


def _add_back_knuckle_yz(sketch, x_mm, yh, zh, rh, z_bed):
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    s = rh / math.sqrt(2.0)
    yt = yh - s
    zt = zh - s
    dz_bed = zt - z_bed
    yf_foot = yt + dz_bed

    p0 = pts.add(sk_pt(sketch, (x_mm, 8.20, z_bed)))
    p1 = pts.add(sk_pt(sketch, (x_mm, yf_foot, z_bed)))
    p2 = pts.add(sk_pt(sketch, (x_mm, yt, zt)))
    p3 = pts.add(sk_pt(sketch, (x_mm, yh + s, zh + s)))
    p4 = pts.add(sk_pt(sketch, (x_mm, 17.50, zh + s + (17.50 - (yh + s)))))
    p5 = pts.add(sk_pt(sketch, (x_mm, 17.50, z_bed)))

    lines.addByTwoPoints(p0, p1)
    lines.addByTwoPoints(p1, p2)
    arcs.addByThreePoints(p2, sk_pt(sketch, (x_mm, yh - s, zh + s)), p3)
    lines.addByTwoPoints(p3, p4)
    lines.addByTwoPoints(p4, p5)
    lines.addByTwoPoints(p5, p0)
    return profile_by_area(sketch)


def _add_knuckle_pocket_yz(sketch, x_mm, yh, zh, rc, z_bed, open_sign_y):
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    s = rc / math.sqrt(2.0)
    y_open = -1.50 if open_sign_y < 0 else (yh + rc + 2.5)
    y_c_top = yh - open_sign_y * s
    z_c_top = zh + s
    y_f_top = yh + open_sign_y * s
    z_f_step = z_c_top + 1.10
    z_open_top = z_f_step + abs(y_open - y_f_top)

    p_ob = pts.add(sk_pt(sketch, (x_mm, y_open, z_bed - 0.8)))
    p_cb = pts.add(sk_pt(sketch, (x_mm, yh - open_sign_y * (rc + 1.80), z_bed - 0.8)))
    p_cl = pts.add(sk_pt(sketch, (x_mm, yh - open_sign_y * (rc + 1.80), zh - 1.80)))
    p_cm = pts.add(sk_pt(sketch, (x_mm, yh - open_sign_y * rc, zh)))
    p_ct = pts.add(sk_pt(sketch, (x_mm, y_c_top, z_c_top)))
    p_pk = pts.add(sk_pt(sketch, (x_mm, yh, zh + rc * math.sqrt(2.0))))
    p_ft = pts.add(sk_pt(sketch, (x_mm, y_f_top, z_f_step)))
    p_oo = pts.add(sk_pt(sketch, (x_mm, y_open, z_open_top)))

    lines.addByTwoPoints(p_ob, p_cb)
    lines.addByTwoPoints(p_cb, p_cl)
    lines.addByTwoPoints(p_cl, p_cm)
    arcs.addByThreePoints(
        p_cm,
        sk_pt(sketch, (x_mm, yh - open_sign_y * rc * 0.9239, zh + rc * 0.3827)),
        p_ct,
    )
    lines.addByTwoPoints(p_ct, p_pk)
    lines.addByTwoPoints(p_pk, p_ft)
    lines.addByTwoPoints(p_ft, p_oo)
    lines.addByTwoPoints(p_oo, p_ob)
    return profile_by_area(sketch)


def _add_double_d_xz(sketch, y_mm, z_center, dia, flat_height_z):
    """Double-D disk in XZ plane: circle of diameter `dia` clipped by horizontal flats at z_center ± flat_height_z/2."""
    r = dia / 2.0
    hz = flat_height_z / 2.0
    dx = math.sqrt(max(0.0, r * r - hz * hz))
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    p_tr = pts.add(sk_pt(sketch, ( dx, y_mm, z_center + hz)))
    p_tl = pts.add(sk_pt(sketch, (-dx, y_mm, z_center + hz)))
    p_bl = pts.add(sk_pt(sketch, (-dx, y_mm, z_center - hz)))
    p_br = pts.add(sk_pt(sketch, ( dx, y_mm, z_center - hz)))

    lines.addByTwoPoints(p_tr, p_tl)
    arcs.addByThreePoints(p_tl, sk_pt(sketch, (-r, y_mm, z_center)), p_bl)
    lines.addByTwoPoints(p_bl, p_br)
    arcs.addByThreePoints(p_br, sk_pt(sketch, ( r, y_mm, z_center)), p_tr)
    return profile_by_area(sketch)


def _add_stadium_slot_horiz_xz(sketch, y_mm, x0, x1, zc, half_h):
    """Horizontal stadium slot in XZ plane from x0 to x1 (x0 < x1) centered at zc with half-height half_h."""
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    p_tl = pts.add(sk_pt(sketch, (x0, y_mm, zc + half_h)))
    p_bl = pts.add(sk_pt(sketch, (x0, y_mm, zc - half_h)))
    p_br = pts.add(sk_pt(sketch, (x1, y_mm, zc - half_h)))
    p_tr = pts.add(sk_pt(sketch, (x1, y_mm, zc + half_h)))

    arcs.addByThreePoints(p_tl, sk_pt(sketch, (x0 - half_h, y_mm, zc)), p_bl)
    lines.addByTwoPoints(p_bl, p_br)
    arcs.addByThreePoints(p_br, sk_pt(sketch, (x1 + half_h, y_mm, zc)), p_tr)
    lines.addByTwoPoints(p_tr, p_tl)
    return profile_by_area(sketch)


def _add_keyhole_snap_bore_horiz_xz(sketch, y_mm, xc_grip, r_grip, xc_entry, r_entry, half_throat, zc):
    """Horizontal (-X entry -> center grip) keyhole push-through & snap-grip bore in XZ plane (xc_entry < xc_grip)."""
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    dx_g = math.sqrt(max(0.0, r_grip * r_grip - half_throat * half_throat))
    z_lead = half_throat + 0.45
    dx_e = math.sqrt(max(0.0, r_entry * r_entry - z_lead * z_lead))
    x_pinch = xc_grip - dx_g - 0.85

    p_gt = pts.add(sk_pt(sketch, (xc_grip - dx_g,  y_mm, zc + half_throat)))
    p_gb = pts.add(sk_pt(sketch, (xc_grip - dx_g,  y_mm, zc - half_throat)))
    p_pb = pts.add(sk_pt(sketch, (x_pinch,         y_mm, zc - half_throat)))
    p_eb = pts.add(sk_pt(sketch, (xc_entry + dx_e, y_mm, zc - z_lead)))
    p_et = pts.add(sk_pt(sketch, (xc_entry + dx_e, y_mm, zc + z_lead)))
    p_pt = pts.add(sk_pt(sketch, (x_pinch,         y_mm, zc + half_throat)))

    arcs.addByThreePoints(p_gb, sk_pt(sketch, (xc_grip + r_grip, y_mm, zc)), p_gt)
    lines.addByTwoPoints(p_gt, p_pt)
    lines.addByTwoPoints(p_pt, p_et)
    arcs.addByThreePoints(p_et, sk_pt(sketch, (xc_entry - r_entry, y_mm, zc)), p_eb)
    lines.addByTwoPoints(p_eb, p_pb)
    lines.addByTwoPoints(p_pb, p_gb)
    return profile_by_area(sketch)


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


def _remove_bodies(comp, target_names=None):
    removed = []
    rm_feats = comp.features.removeFeatures
    for idx in range(comp.bRepBodies.count - 1, -1, -1):
        b = comp.bRepBodies.item(idx)
        if target_names is None or b.name in target_names:
            bname = b.name
            rf = rm_feats.add(b)
            rf.name = 'rm v20 ' + bname
            removed.append(bname)
    return removed


def run(_context: str):
    tl = timeline()

    # If re-running Step 28, remove the previous Step 28 group cleanly so v20 stays intact at row 0
    for idx in range(tl.count - 1, -1, -1):
        it = tl.item(idx)
        if it.isGroup and it.name == '28 v21 double d skirt deep dbtn':
            it.deleteMe(True)
            log('deleted previous 28 v21 double d skirt deep dbtn group')

    # Update user parameters for v21 caliper-measured Dual Button height (15.13 -> 14.35 mm) & Double-D skirt
    _set_param('joy_retainer_d', '27.2 mm', 'Double-D Ø 27.20 x 21.30 x 2.05 mm keyhole skirt (drops sideways past 21 mm lower ribs)')
    _set_param('joy_retainer_hz', '21.3 mm', 'Double-D skirt vertical height across flats (passes 21.0 mm lower ribs w/ generous PETG margin)')
    _set_param('dbtn_collar_w', '17.78 mm', 'Caliper-measured raised white stadium collar width on Mini Dual Button Unit')
    _set_param('dbtn_collar_h', '4.09 mm', 'Caliper-measured raised white stadium collar height above 8.0 mm base (12.09 mm)')
    _set_param('dbtn_total_unpressed', '15.13 mm', 'Caliper-measured Dual Button total thickness from back face to unpressed Red/Blue cap top')
    _set_param('dbtn_total_clicked', '14.35 mm', 'Caliper-measured Dual Button total thickness when Red/Blue cap is clicked')
    _set_param('back_plunger_gap', '5.44 mm', 'Deepened Back Shell plunger pocket (in_yb = 16.90 mm) for 15.13 mm Dual Button caps')

    start = tl.count
    with StepGuard('28 v21 double d skirt deep dbtn'):
        sw = pv('stick_w')                   # 24.0
        sh = pv('stick_h')                   # 48.0
        jcz = pv('joy_center_z')             # 15.97 -> z_joy = 63.97
        bw = pv('btn_unit_w')                # 24.0
        bh = pv('btn_unit_h')                # 48.0
        bd = pv('btn_unit_d')                # 8.0
        bcd = pv('btn_cap_d')                # 11.55
        bp = pv('btn_pitch')                 # 14.0
        b_low_end = pv('btn_low_from_end')   # 23.0
        boz = pv('btn_offset_z')             # 6.0
        cph = pv('cable_pocket_h')           # 55.0
        usb_y = pv('usb_exit_y')             # -9.9
        clr_xy = pv('clr_xy')                # 2.0
        cclr = pv('cradle_clr')              # 0.5
        jrd = pv('joy_retainer_d')           # 27.2
        jrhz = pv('joy_retainer_hz')         # 21.5
        pw = pv('paddle_w')                  # 18.0
        ph = pv('paddle_h')                  # 9.0
        poff = pv('paddle_offset_z')         # 3.5
        p_prot = pv('plunger_protrusion')    # 6.0
        h_pin = pv('hinge_pin_d')            # 3.45
        l_hd = pv('latch_hole_d')            # 3.5
        stack_hy = pv('stack_housing_y')     # 22.14
        col_w = pv('dbtn_collar_w')          # 17.78
        col_h = pv('dbtn_collar_h')          # 4.09
        db_tot = pv('dbtn_total_unpressed')  # 15.13

        # Exact coordinates matching existing printed black PETG v20 Front Shell
        in_x = sw / 2.0 + clr_xy             # 14.0
        rail_x = 12.20                       # Confirmed by user: "the outer width feels fine"
        y_stick_front = -14.18
        y_db_white = y_stick_front + stack_hy    # +7.96 mm
        y_db_back = y_db_white - bd          # -0.04 mm
        y_db_stop = 8.15                     # Full-height rigid white-housing stop rails (0.19 mm condom allowance)
        y_db_collar = y_db_white + col_h     # +12.05 mm (clears resting plungers at +15.50 mm by 3.45 mm!)
        y_db_cap = y_db_back + db_tot        # -0.04 + 15.13 = +15.09 mm (clicked = +14.31 mm!)

        in_xb_cab = 7.5
        in_z0 = -cph                         # -55.0
        in_z0_back = -45.0
        back_z1 = boz + bh + cclr            # 54.50
        in_yb = 16.90                        # Deepened +3.50 mm (from 13.40 -> 16.90 mm) for 15.13 mm caps!
        in_yb_cab = 9.5

        z_btn_low = boz + b_low_end          # 29.0
        z_btn_high = z_btn_low + bp          # 43.0
        z_pad_low = z_btn_low - poff         # 25.5
        z_pad_high = z_btn_high + poff       # 46.5
        z_joy = sh + jcz                     # 63.97

        z_top = 93.50
        y_latch_tog1 = 9.40
        y_latch_tog2 = y_latch_tog1 + 14.22  # +23.62
        hex_slot_af = 5.68

        z_bot_dome = in_z0 - 5.0             # -60.0
        y_hinge = 12.10
        z_hinge = z_bot_dome + 4.00          # -56.00
        r_hinge = 4.00
        r_hclear = 4.70
        xh_f_l0 = -3.80
        xh_b_0, xh_b_1 = 3.10, 13.30
        xh_f_r1 = 23.40
        usb_exit_x0 = -9.60

        seam_rail_spans = [
            ('low', 11.35, 2.30, -35.50, -3.50, -33.20, -4.20),
            ('hi',  15.15, 2.30,   1.50, 72.50,   3.80, 71.80),
        ]

        # ==============================================================
        # 1. UPDATE HARDWARE -> DUAL BUTTON UNIT STAND-IN TO MEASURED 15.13 mm
        # ==============================================================
        hw = body('Hardware', 'Dual Button Unit').parentComponent
        _remove_bodies(hw, {'Dual Button Unit'})

        pl_btn_z = offset_plane(hw, hw.xYConstructionPlane, '%f mm' % boz, name='pl v21 btn bot')
        sk_db = hw.sketches.add(pl_btn_z)
        sk_db.name = 'sk v21 hw dual btn base'
        add_poly(sk_db, _rect_xy(-bw / 2.0, bw / 2.0, y_db_back, y_db_white, boz))
        f_db = extrude(hw, profile_by_area(sk_db), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                       '%f mm' % bh, (0, 0, 1), name='hw v21 Dual Button Base')
        btn_body = f_db.bodies.item(0)
        btn_body.name = 'Dual Button Unit'
        sk_db.isLightBulbOn = False

        # Raised 17.78 x 4.09 mm white stadium collar around Red & Blue buttons (Z = boz + 14.11 .. boz + 45.89)
        pl_dbc = offset_y_plane(hw, '%f mm' % y_db_white, name='pl v21 btn white face')
        sk_col = hw.sketches.add(pl_dbc)
        sk_col.name = 'sk v21 hw white collar'
        pts_c = sk_col.sketchPoints
        lns_c = sk_col.sketchCurves.sketchLines
        arcs_c = sk_col.sketchCurves.sketchArcs
        rc_col = col_w / 2.0                 # 8.89 mm
        p_bl = pts_c.add(sk_pt(sk_col, (-rc_col, y_db_white, z_btn_low)))
        p_br = pts_c.add(sk_pt(sk_col, ( rc_col, y_db_white, z_btn_low)))
        p_tr = pts_c.add(sk_pt(sk_col, ( rc_col, y_db_white, z_btn_high)))
        p_tl = pts_c.add(sk_pt(sk_col, (-rc_col, y_db_white, z_btn_high)))
        arcs_c.addByThreePoints(p_bl, sk_pt(sk_col, (0.0, y_db_white, z_btn_low - rc_col)), p_br)
        lns_c.addByTwoPoints(p_br, p_tr)
        arcs_c.addByThreePoints(p_tr, sk_pt(sk_col, (0.0, y_db_white, z_btn_high + rc_col)), p_tl)
        lns_c.addByTwoPoints(p_tl, p_bl)
        extrude(hw, profile_by_area(sk_col), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % col_h, (0, 1, 0), participants=[btn_body], name='hw v21 white stadium collar')
        sk_col.isLightBulbOn = False

        # Red & Blue button caps protruding to 15.13 mm total thickness (y_db_cap = +15.09 mm)
        cap_above_white = y_db_cap - y_db_white  # 7.13 mm above 8.0 mm base (3.04 mm above 4.09 mm white collar!)
        for label, zb in [('lower', z_btn_low), ('upper', z_btn_high)]:
            sk_cp = hw.sketches.add(pl_dbc)
            sk_cp.name = 'sk v21 hw cap %s' % label
            add_circle(sk_cp, (0.0, y_db_white, zb), bcd, 'btn_cap_d')
            extrude(hw, profile_by_area(sk_cp), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % cap_above_white, (0, 1, 0), participants=[btn_body], name='hw v21 cap %s' % label)
            sk_cp.isLightBulbOn = False

        # ==============================================================
        # 2. REBUILD BACK SHELL (Deepened 16.90 mm plunger pocket + Y=+8.15 rails,
        #    100% bolt-compatible with already-printed black PETG v20 Front Shell!)
        # ==============================================================
        cb = body('Back Shell', 'Back Shell').parentComponent
        _remove_bodies(cb)

        z_base_taper = in_z0 + 2.0           # -53.0
        # Gently +1.2..1.5 mm deeper mid-back dome (23.8..25.0 mm) so wall behind in_yb = 16.90 mm stays >= 6.9 mm thick,
        # while keeping rx (seam width), bottom hinge (Z = -60..-53), and top latch (Z = 80.5..93.5) 100% IDENTICAL to v20!
        back_stations = [
            (z_bot_dome,   16.5, 14.0),
            (z_base_taper, 16.6, 16.0),
            (-35.0,        17.0, 19.0),
            (-15.0,        18.2, 21.6),
            (0.0,          19.2, 23.4),
            (15.0,         19.1, 23.8),
            (30.0,         19.0, 23.8),
            (46.0,         20.8, 24.6),
            (63.0,         22.0, 25.4),
            (80.5,         19.8, 28.5),
            (87.5,         18.3, 29.4),
            (z_top,        16.5, 29.8),
        ]
        back_outer_y_btn = 24.0

        bb = _loft_stations(cb, back_stations, 1.0, 'bv21', 'back v21 palm loft')
        bb.name = 'Back Shell'

        z_b_shelf = boz - cclr               # 5.5
        pl_bcab = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % in_z0_back, name='pl v21 back cab cav')
        sk = cb.sketches.add(pl_bcab)
        sk.name = 'sk v21 back cable cavity'
        add_poly(sk, _rect_xy(-in_xb_cab, in_xb_cab, 0.0, in_yb_cab, in_z0_back))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_b_shelf + 0.5 - in_z0_back), (0, 0, 1), participants=[bb], name='back v21 cable cavity')
        sk.isLightBulbOn = False

        pl_belec = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_b_shelf, name='pl v21 back elec cav')
        sk = cb.sketches.add(pl_belec)
        sk.name = 'sk v21 back elec cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, 0.0, in_yb, z_b_shelf))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (back_z1 - z_b_shelf), (0, 0, 1), participants=[bb], name='back v21 elec cavity')
        sk.isLightBulbOn = False

        b_attic_h = 12.5
        _loft_rect_cut(
            cb, bb,
            back_z1 - 0.1, (-in_x, in_x, 0.0, in_yb),
            back_z1 + b_attic_h, (-in_x + b_attic_h, in_x - b_attic_h, 0.0, in_yb - b_attic_h),
            'back v21 cavity 45deg ceiling',
        )

        pl_bt = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_bot_dome, name='pl v21 back base')

        # Offset Bottom Horizontal Hinge + Coaxial -X Screw Access Tunnel (identical to v20)
        for sname, xp0, w_p, sx in [
            ('left',  xh_b_0, (xh_b_0 - (xh_f_l0 - 0.40)), -1.0),
            ('right', xh_b_1, (xh_f_r1 + 1.00 - xh_b_1),    1.0),
        ]:
            pl_bhp = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % xp0, name='pl v21 b hinge clr %s' % sname)
            sk_bhp = cb.sketches.add(pl_bhp)
            sk_bhp.name = 'sk v21 b hinge clr %s' % sname
            _add_knuckle_pocket_yz(sk_bhp, xp0, y_hinge, z_hinge, r_hclear, z_bot_dome, -1.0)
            extrude(cb, profile_by_area(sk_bhp), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % w_p, (sx, 0, 0), participants=[bb],
                    name='b v21 hinge pocket %s' % sname)
            sk_bhp.isLightBulbOn = False

        pl_bk = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % xh_b_0, name='pl v21 b btm knuckle')
        sk_bk = cb.sketches.add(pl_bk)
        sk_bk.name = 'sk v21 b btm knuckle'
        _add_back_knuckle_yz(sk_bk, xh_b_0, y_hinge, z_hinge, r_hinge, z_bot_dome)
        extrude(cb, profile_by_area(sk_bk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (xh_b_1 - xh_b_0), (1, 0, 0), participants=[bb], name='b v21 btm center knuckle')
        sk_bk.isLightBulbOn = False

        pl_bhpin = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % (xh_b_0 - 0.5), name='pl v21 b btm pin')
        sk_bhpin = cb.sketches.add(pl_bhpin)
        sk_bhpin.name = 'sk v21 b btm pin'
        _add_teardrop_yz(sk_bhpin, xh_b_0 - 0.5, y_hinge, z_hinge, h_pin)
        extrude(cb, profile_by_area(sk_bhpin), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % ((xh_b_1 - xh_b_0) + 1.0), (1, 0, 0), participants=[bb], name='b v21 btm pin bore')
        sk_bhpin.isLightBulbOn = False

        pl_bsa = offset_plane(cb, cb.yZConstructionPlane, '-24.0 mm', name='pl v21 b btm screw access')
        sk_bsa = cb.sketches.add(pl_bsa)
        sk_bsa.name = 'sk v21 b btm screw access'
        _add_teardrop_yz(sk_bsa, -24.0, y_hinge, z_hinge, 6.80)
        extrude(cb, profile_by_area(sk_bsa), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '20.00 mm', (1, 0, 0), participants=[bb], name='b v21 btm screw access tunnel')
        sk_bsa.isLightBulbOn = False

        pl_brf = offset_plane(cb, cb.yZConstructionPlane, '-18.0 mm', name='pl v21 b swing relief')
        sk_brf = cb.sketches.add(pl_brf)
        sk_brf.name = 'sk v21 b swing relief'
        add_poly(sk_brf, [
            (-18.0, -0.50, z_bot_dome - 0.5),
            (-18.0,  2.95, z_bot_dome - 0.5),
            (-18.0, -0.50, z_bot_dome + 5.15),
        ])
        extrude(cb, profile_by_area(sk_brf), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '36.0 mm', (1, 0, 0), participants=[bb], name='b v21 swing relief')
        sk_brf.isLightBulbOn = False

        udx = usb_exit_x0 - 0.0
        udy = 0.0 - usb_y
        uL = math.hypot(udx, udy)
        uux, uuy = udx / uL, udy / uL
        unx, uny = -uuy, uux
        hw_tg = 1.60
        d_front = 2.60
        d_back = uL + 1.80
        sk_ut = cb.sketches.add(pl_bt)
        sk_ut.name = 'sk v21 b usb diag tongue'
        add_poly(sk_ut, [
            (0.0 + d_front * uux + hw_tg * unx, usb_y + d_front * uuy + hw_tg * uny, z_bot_dome),
            (0.0 + d_front * uux - hw_tg * unx, usb_y + d_front * uuy - hw_tg * uny, z_bot_dome),
            (0.0 + d_back  * uux - hw_tg * unx, usb_y + d_back  * uuy - hw_tg * uny, z_bot_dome),
            (0.0 + d_back  * uux + hw_tg * unx, usb_y + d_back  * uuy + hw_tg * uny, z_bot_dome),
        ])
        extrude(cb, profile_by_area(sk_ut), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '4.30 mm', (0, 0, 1), participants=[bb], name='b v21 usb diag clamping tongue')
        sk_ut.isLightBulbOn = False

        # Confirmed ±12.20 mm Back X-rails
        pl_br_y = offset_y_plane(cb, '0.2 mm', name='pl v21 back xrails')
        for side_name, x_wall, x_in in [('left', -in_x, -rail_x), ('right', in_x, rail_x)]:
            sk = cb.sketches.add(pl_br_y)
            sk.name = 'sk v21 back xrail %s' % side_name
            add_poly(sk, [
                (x_wall, 0.2, z_b_shelf),
                (x_in,   0.2, z_b_shelf),
                (x_in,   0.2, back_z1),
                (x_wall, 0.2, back_z1),
            ])
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (in_yb - 0.2), (0, 1, 0), participants=[bb],
                    name='back v21 xrail %s' % side_name)
            sk.isLightBulbOn = False

        # Full-height (Z = 5.50..54.50 mm) Y = +8.15 mm Dual-Button White-Housing Stop Rails
        # (|X| = 9.45..12.35 mm -> 18.90 mm clear inner channel around the measured 17.78 mm white stadium collar!)
        # + Lower Z = 5.50..16.50 mm Stop Pad (supporting the LEGO-hole end, Z_collar_bot = 6.0 + 14.11 = 20.11 mm -> 3.6 mm clear!)
        x_db_rail_in = 9.45
        dz_ramp = (in_yb + 0.20) - y_db_stop    # 8.95 mm 45-deg self-supporting bottom ramp (Z = 5.50 -> 14.45 mm)
        for sname, x0_p, dir_x in [('left', -12.35, (1, 0, 0)), ('right', 12.35, (-1, 0, 0))]:
            pl_bsr = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % x0_p, name='pl v21 b dbtn rail %s' % sname)
            sk_bsr = cb.sketches.add(pl_bsr)
            sk_bsr.name = 'sk v21 b dbtn full rail %s' % sname
            add_poly(sk_bsr, [
                (x0_p, in_yb + 0.20, 5.50),
                (x0_p, y_db_stop,    5.50 + dz_ramp),
                (x0_p, y_db_stop,    back_z1),
                (x0_p, in_yb + 0.20, back_z1),
            ])
            extrude(cb, profile_by_area(sk_bsr), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (12.35 - x_db_rail_in), dir_x, participants=[bb],
                    name='b v21 dbtn full housing rail %s' % sname)
            sk_bsr.isLightBulbOn = False

        pl_blp = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % (-x_db_rail_in - 0.20), name='pl v21 b dbtn low pad')
        sk_blp = cb.sketches.add(pl_blp)
        sk_blp.name = 'sk v21 b dbtn low stop pad'
        add_poly(sk_blp, [
            (-x_db_rail_in - 0.20, in_yb + 0.20, 5.50),
            (-x_db_rail_in - 0.20, y_db_stop,    5.50 + dz_ramp),
            (-x_db_rail_in - 0.20, y_db_stop,    17.50),
            (-x_db_rail_in - 0.20, in_yb + 0.20, 17.50),
        ])
        extrude(cb, profile_by_area(sk_blp), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (2.0 * (x_db_rail_in + 0.20)), (1, 0, 0), participants=[bb],
                name='b v21 dbtn lower housing pad')
        sk_blp.isLightBulbOn = False

        # Offset back button paddle holes (cut to Y = +15.50 mm inside X = ±9.40 mm)
        pl_bw = offset_y_plane(cb, '30 mm', name='pl v21 back btn cut')
        hw_cut = pw + 0.8                    # 18.80 (X = ±9.40 < ±9.45 rail channel!)
        hh_cut = ph + 0.8                    # 9.80
        for label, zp in [('lower', z_pad_low), ('upper', z_pad_high)]:
            sk = cb.sketches.add(pl_bw)
            sk.name = 'sk v21 back paddle hole %s' % label
            add_poly(sk, _rect_xz(-hw_cut / 2.0, hw_cut / 2.0, zp - hh_cut / 2.0, zp + hh_cut / 2.0, 30.0))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '14.50 mm', (0, -1, 0), participants=[bb], name='back v21 paddle hole %s' % label)
            sk.isLightBulbOn = False

        # Vertical 0-deg-overhang Entry-Threshold Snap Ribs on X = ±9.45 mm rail walls, shifted +3.50 mm outward
        # to Y = +12.90..+13.50 mm (±9.03 mm)!
        # Plunger flanges (±9.15 mm) sit at Y = +15.50..+16.70 mm and operate in Y = +14.00..+16.70 mm across
        # the full -1.50 mm press stroke -> 0.0000 mm3 friction during pressing, captive against dropout!
        for ptag, z_rib0, z_rib_h in [('low', 19.20, 15.20), ('hi', 37.30, 15.20)]:
            pl_brs = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_rib0, name='pl v21 b snap %s' % ptag)
            for sname, sx in [('left', -1.0), ('right', 1.0)]:
                sk_brs = cb.sketches.add(pl_brs)
                sk_brs.name = 'sk v21 b plunger snap %s %s' % (ptag, sname)
                add_poly(sk_brs, [
                    (sx * (x_db_rail_in + 0.25), 12.90, z_rib0),
                    (sx * x_db_rail_in,          12.90, z_rib0),
                    (sx * 9.03,                  13.20, z_rib0),
                    (sx * x_db_rail_in,          13.50, z_rib0),
                    (sx * (x_db_rail_in + 0.25), 13.50, z_rib0),
                ])
                extrude(cb, profile_by_area(sk_brs), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '%f mm' % z_rib_h, (0, 0, 1), participants=[bb],
                        name='b v21 plunger snap rib %s %s' % (ptag, sname))
                sk_brs.isLightBulbOn = False

        # Full-length ±X seam interlock tongues (identical to v20)
        tongue_tools = adsk.core.ObjectCollection.create()
        for rtag, x_gr_in, _gr_w, _zg0, _zg1, zt0, zt1 in seam_rail_spans:
            x_tg_in = x_gr_in + 0.35
            for sname, sx in [('left', -1.0), ('right', 1.0)]:
                x0 = sx * x_tg_in
                pl_tg = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % x0,
                                     name='pl v21 b seam tg %s %s' % (rtag, sname))
                sk_tg = cb.sketches.add(pl_tg)
                sk_tg.name = 'sk v21 b seam tg %s %s' % (rtag, sname)
                add_poly(sk_tg, [
                    (x0,  1.50, zt0 - 3.30),
                    (x0, -1.80, zt0),
                    (x0, -1.80, zt1),
                    (x0,  1.50, zt1),
                ])
                f_tg = extrude(cb, profile_by_area(sk_tg), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                               '1.60 mm', (sx, 0, 0), name='b v21 seam tongue raw %s %s' % (rtag, sname))
                tongue_tools.add(f_tg.bodies.item(0))
                sk_tg.isLightBulbOn = False
        cin_tg = cb.features.combineFeatures.createInput(bb, tongue_tools)
        cin_tg.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
        cin_tg.isKeepToolBodies = False
        f_ctg = cb.features.combineFeatures.add(cin_tg)
        f_ctg.name = 'b v21 seam tongues join'

        # Coplanar Y = +0.10 mm upper Joystick HAT rear seat + 45-deg lower arches
        pl_bh_cut = offset_y_plane(cb, '-0.20 mm', name='pl v21 b joyhat seat')
        sk_bhc = cb.sketches.add(pl_bh_cut)
        sk_bhc.name = 'sk v21 b joyhat seat'
        add_poly(sk_bhc, _rect_xz(-12.30, 12.30, 63.00, 77.00, -0.20))
        extrude(cb, profile_by_area(sk_bhc), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '0.30 mm', (0, 1, 0), participants=[bb], name='b v21 joyhat upper coplanar seat')
        sk_bhc.isLightBulbOn = False

        pl_bhat = offset_y_plane(cb, '0.10 mm', name='pl v21 b joyhat backstop')
        for sname, sx in [('left', -1.0), ('right', 1.0)]:
            sk_bh = cb.sketches.add(pl_bhat)
            sk_bh.name = 'sk v21 b joyhat backstop %s' % sname
            add_poly(sk_bh, [
                (sx * 13.80, 0.10, 54.40),
                (sx * 12.20, 0.10, 54.40),
                (sx *  2.00, 0.10, 64.60),
                (sx *  2.00, 0.10, 76.60),
                (sx * 13.80, 0.10, 76.60),
            ])
            extrude(cb, profile_by_area(sk_bh), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '15.00 mm', (0, 1, 0), participants=[bb],
                    name='b v21 joyhat backstop %s' % sname)
            sk_bh.isLightBulbOn = False

        # Top-mounted PATIKIL 1.5" toggle lever holes + -X side-entry hex nut slots (identical to v20)
        z_bslot_bot = 84.50
        z_bslot_top = 89.50
        z_bsag_top = 89.85
        z_bhole_bot = 90.05
        pl_btoph = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_top, name='pl v21 b top latch')
        pl_bslot = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_bslot_bot, name='pl v21 b side nut slots')
        pl_bsag = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % (z_bslot_top - 0.05), name='pl v21 b nut sag relief')
        for idx, yh in enumerate([y_latch_tog1, y_latch_tog2]):
            sk = cb.sketches.add(pl_btoph)
            sk.name = 'sk v21 b top latch hole %d' % idx
            add_circle(sk, (0.0, yh, z_top), l_hd, 'latch_hole_d')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_top - z_bhole_bot), (0, 0, -1), participants=[bb],
                    name='b v21 top latch hole %d' % idx)
            sk.isLightBulbOn = False

            sk = cb.sketches.add(pl_bslot)
            sk.name = 'sk v21 b side nut slot %d' % idx
            _add_side_entry_hex_slot_xy(sk, 0.0, yh, hex_slot_af, -22.0, z_bslot_bot)
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_bslot_top - z_bslot_bot), (0, 0, 1), participants=[bb],
                    name='b v21 side nut slot %d' % idx)
            sk.isLightBulbOn = False

            sk_sg = cb.sketches.add(pl_bsag)
            sk_sg.name = 'sk v21 b nut sag relief %d' % idx
            add_poly(sk_sg, _rect_xy(-22.0, 2.20, yh - 1.80, yh + 1.80, z_bslot_top - 0.05))
            extrude(cb, profile_by_area(sk_sg), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_bsag_top - (z_bslot_top - 0.05)), (0, 0, 1), participants=[bb],
                    name='b v21 nut sag relief %d' % idx)
            sk_sg.isLightBulbOn = False

            sk_d = cb.sketches.add(pl_bslot)
            sk_d.name = 'sk v21 b screw tip dimple %d' % idx
            add_circle(sk_d, (0.0, yh, z_bslot_bot), 3.70)
            extrude(cb, profile_by_area(sk_d), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '2.50 mm', (0, 0, -1), participants=[bb],
                    name='b v21 screw tip dimple %d' % idx)
            sk_d.isLightBulbOn = False

        # ==============================================================
        # 3. REBUILD UPPER & LOWER BUTTON PLUNGERS FOR 15.13 mm DUAL BUTTON CAPS
        #    (Flanges at Y = +15.50..+16.70 mm -> +0.41 mm air gap over +15.09 mm unpressed caps!)
        # ==============================================================
        y_flange0 = 15.50
        flange_t = 1.20
        flange_w = 18.30                     # ±9.15 mm: clicks past ±9.03 mm snap ribs, glides free in ±9.45 mm channel!
        y_pad0 = y_flange0 + flange_t        # 16.70
        y_tip = back_outer_y_btn + p_prot    # 30.00 (6.0 mm glove-friendly protrusion above 24.0 mm back dome)
        pad_len = y_tip - y_pad0             # 13.30
        pw_v21 = 18.20
        ph_v21 = 9.20

        plunger_specs = [
            ('Upper Button Plunger', z_pad_high, 36.30, 53.80, True),
            ('Lower Button Plunger', z_pad_low,  18.20, 35.70, False),
        ]
        for cname, z_pad, zf0, zf1, add_ridge in plunger_specs:
            cp = body(cname, cname).parentComponent
            _remove_bodies(cp)

            pl_f = offset_y_plane(cp, '%f mm' % y_flange0, name='pl v21 flange')
            sk = cp.sketches.add(pl_f)
            sk.name = 'sk v21 flange'
            add_poly(sk, _rect_xz(-flange_w / 2.0, flange_w / 2.0, zf0, zf1, y_flange0))
            f = extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % flange_t, (0, 1, 0), name='paddle v21 flange')
            bp_body = f.bodies.item(0)
            bp_body.name = cname
            sk.isLightBulbOn = False

            pl_c = offset_y_plane(cp, '%f mm' % y_pad0, name='pl v21 paddle')
            sk = cp.sketches.add(pl_c)
            sk.name = 'sk v21 paddle'
            add_poly(sk, _rect_xz(-pw_v21 / 2.0, pw_v21 / 2.0, z_pad - ph_v21 / 2.0, z_pad + ph_v21 / 2.0, y_pad0))
            extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % pad_len, (0, 1, 0), participants=[bp_body], name='paddle v21 body')
            sk.isLightBulbOn = False

            for sx_f in [-1.0, 1.0]:
                for z_wing0, z_wing1 in [(zf0 + 1.0, z_pad - ph_v21 / 2.0 - 0.6), (z_pad + ph_v21 / 2.0 + 0.6, zf1 - 1.0)]:
                    sk_flx = cp.sketches.add(pl_f)
                    sk_flx.name = 'sk v21 plunger flex'
                    x_c = sx_f * 7.80
                    add_poly(sk_flx, _rect_xz(x_c - 0.45, x_c + 0.45, z_wing0, z_wing1, y_flange0))
                    extrude(cp, profile_by_area(sk_flx), adsk.fusion.FeatureOperations.CutFeatureOperation,
                            '%f mm' % (flange_t + 0.3), (0, 1, 0), participants=[bp_body],
                            name='plunger v21 snap flex slot')
                    sk_flx.isLightBulbOn = False

            if add_ridge:
                z_ridge = z_pad + 1.5
                pl_t = offset_y_plane(cp, '%f mm' % y_tip, name='pl v21 ridge')
                sk = cp.sketches.add(pl_t)
                sk.name = 'sk v21 tactile ridge'
                add_poly(sk, _rect_xz(-6.0, 6.0, z_ridge - 1.25, z_ridge + 1.25, y_tip))
                extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '1.8 mm', (0, 1, 0), participants=[bp_body], name='tactile v21 ridge')
                sk.isLightBulbOn = False

            tip_edges = [
                e for e in bp_body.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
                and abs(e.startVertex.geometry.y / MM - y_tip) < 0.2
                and abs(e.endVertex.geometry.y / MM - y_tip) < 0.2
                and (abs(abs(e.startVertex.geometry.x / MM) - pw_v21 / 2.0) < 0.2
                     or abs(abs(e.startVertex.geometry.z / MM - z_pad) - ph_v21 / 2.0) < 0.2)
            ]
            _add_fillet(cp, tip_edges, '1.5 mm', '%s v21 tip rim fillet' % cname)

        # ==============================================================
        # 4. REBUILD JOYSTICK RETAINING CLIP AS Ø 27.20 x 21.50 mm DOUBLE-D
        #    HORIZONTAL-KEYHOLE SKIRT (Fits EXISTING printed black PETG v20 Front Shell!)
        # ==============================================================
        crc = body('Joystick Retaining Clip', 'Joystick Retaining Clip').parentComponent
        _remove_bodies(crc)

        y_clip0 = -18.88
        clip_t = 2.05
        r_disk = jrd / 2.0                   # 13.60 mm (< 13.95 mm runway half-width -> spins 90 deg freely!)
        xc_entry = -6.80                     # Horizontal -X keyhole entry (-6.80 - 4.75 = -11.55 -> 2.05 mm solid left wall!)

        pl_rc = offset_y_plane(crc, '%f mm' % y_clip0, name='pl v21 joy double-d plate')
        sk_rc = crc.sketches.add(pl_rc)
        sk_rc.name = 'sk v21 joy double-d outer'
        prof_rc = _add_double_d_xz(sk_rc, y_clip0, z_joy, jrd, jrhz)
        f_rc = extrude(crc, prof_rc, adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                       '%f mm' % clip_t, (0, 1, 0), name='joy v21 double-d extrude')
        brc = f_rc.bodies.item(0)
        brc.name = 'Joystick Retaining Clip'
        sk_rc.isLightBulbOn = False

        # Horizontal front 0.53 mm stadium shoulder recess (X = -6.80 .. 0.00, R = 5.30 mm)
        # nesting existing printed Joystick Cap's Ø 10.20 mm shoulder!
        sk_rcs = crc.sketches.add(pl_rc)
        sk_rcs.name = 'sk v21 joy shoulder stadium seat'
        prof_rcs = _add_stadium_slot_horiz_xz(sk_rcs, y_clip0, xc_entry, 0.0, z_joy, 5.30)
        extrude(crc, prof_rcs, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '0.53 mm', (0, 1, 0), participants=[brc],
                name='joy v21 shoulder stadium seat')
        sk_rcs.isLightBulbOn = False

        # Horizontal keyhole push-through & snap-grip bore:
        # Ø 9.50 mm entry at X = -6.80 -> 5.72 mm throat -> Ø 6.24 mm centered grip socket at X = 0.00!
        sk_rcb = crc.sketches.add(pl_rc)
        sk_rcb.name = 'sk v21 joy keyhole horiz bore'
        prof_rcb = _add_keyhole_snap_bore_horiz_xz(sk_rcb, y_clip0, 0.0, 3.12, xc_entry, 4.75, 2.86, z_joy)
        extrude(crc, prof_rcb, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (clip_t + 0.4), (0, 1, 0), participants=[brc],
                name='joy v21 keyhole horiz bore')
        sk_rcb.isLightBulbOn = False

        # Top & bottom horizontal PETG spring-jaw flexure-relief slots (|Z - z_joy| = 5.85..7.15 mm,
        # clear outside the ±5.30 mm shoulder recess and leaving 3.60 mm solid top/bottom outer rims!)
        for sname, zc_flex in [('top', z_joy + 6.50), ('bot', z_joy - 6.50)]:
            sk_rf = crc.sketches.add(pl_rc)
            sk_rf.name = 'sk v21 joy spring jaw flex %s' % sname
            prof_rf = _add_stadium_slot_horiz_xz(sk_rf, y_clip0, -5.20, 1.35, zc_flex, 0.65)
            extrude(crc, prof_rf, adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (clip_t + 0.4), (0, 1, 0), participants=[brc],
                    name='joy v21 spring jaw flex %s' % sname)
            sk_rf.isLightBulbOn = False

        # Outer front perimeter 0.35 mm glide chamfer (strictly outer Double-D perimeter edges at y = y_clip0)
        rc_glide_edges = []
        for e in brc.edges:
            p1, p2 = e.startVertex.geometry, e.endVertex.geometry
            pm = e.pointOnEdge
            if abs(p1.y / MM - y_clip0) < 0.05 and abs(p2.y / MM - y_clip0) < 0.05 and abs(pm.y / MM - y_clip0) < 0.05:
                xm = pm.x / MM
                zm = pm.z / MM
                rm = math.hypot(xm, zm - z_joy)
                if abs(rm - r_disk) < 0.15 or abs(abs(zm - z_joy) - jrhz / 2.0) < 0.12:
                    rc_glide_edges.append(e)
        _add_chamfer(crc, rc_glide_edges, '0.35 mm', 'joy v21 double-d glide chamfer')

        design.activateRootComponent()

    group_since(start, '28 v21 double d skirt deep dbtn')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
