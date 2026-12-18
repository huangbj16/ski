# Step 27 (v20): Final Integrated PETG Ski Controller Case — Zero Extra Snap-In Parts, Zero Supports!
#   Built from physical v19 assembly testing, IMG_3892.MOV stack-motion analysis, and caliper measurements
#   (22.14 mm StickS3-to-DualButton housing stack, 8.14 mm Joystick HAT opening, 3.04 mm double-flat post):
#
#   1. Integrated Rear Joystick Anti-Tilt & Anti-Cliff Rails in Front Shell (NO loose Rear Guide needed):
#      - Coplanar Y = -16.45 mm rear pocket wall across both outer shelves (|X| = 14.00..18.05 mm) AND two
#        45-deg self-supporting vertical inner rails (|X| = 9.00..14.00 mm, Y = -16.45..-14.00 mm, Z = 53.5..76.7 mm)
#        plus a Z = 25.3..53.5 mm slide-up insertion runway so the Ø 27.40 x 2.05 mm Joystick Retaining Clip
#        slides smoothly in from below, stays caged to < 1 deg max tilt, never catches on an |X| = 14.00 mm cliff
#        in Left/Right steering, and holds Joystick HAT (Y = -13.80 mm) from ever tipping forward.
#   2. Two Swappable 1-Piece Monolithic Firm-Click Joystick Caps (NO separate Wide Crown collar to fall off):
#      - Joystick Cap (Ø 24.00 mm 12-ribbed mitten crown, Y = -28.00 mm -> 4.2 mm shorter lever arm than v19)
#      - Joystick Cap Cup (Ø 18.00 mm compact concave cup, Y = -27.60 mm)
#      - Both feature a wide Ø 10.20 mm (45-deg support-free) anti-tilt clamping shoulder nesting into a 0.55 mm
#        front stadium recess on the thickened 2.05 mm keyhole Joystick Retaining Clip, snugger X-flat post taper
#        (3.46 -> 3.26 mm), and +0.10 mm pre-gap + 0.30 mm Firm-Click stroke bottoming out on the Y = -16.45 mm rails.
#   3. Full 3-Axis Hardware Isolation (Eliminates IMG_3892.MOV ~3.5 mm Y-Shift & Opposite-Side False Triggers):
#      - Back Shell integrates full-height (Z = 5.5..54.5 mm) Y = +8.15 mm rigid Dual-Button white-housing stop rails
#        (|X| = 9.45..12.20 mm, outside the ±8.90 mm bezel) + lower Z = 5.5..16.5 mm stop pad, sizing the total housing
#        span (Front Y = -14.35 to Back Y = +8.15 -> 22.50 mm) directly to the caliper-measured 22.14 mm stack + condom
#        (~0.16 mm play, down from 3.52 mm!).
#      - Tightens Front & Back X-rails from ±12.50 -> ±12.20 mm (~0.20 mm lateral play, down from 1.00 mm).
#      - Trims inner noses on Front M5 (+0.70 mm gap) and Side Power / Side Program (+0.75 mm gap) so opposite-side
#        presses never cross-trigger while retaining full intentional click travel.
#   4. Built-In Zero-Friction Snap-Past Entry Bumps on ALL 5 Buttons (Front M5, Side Power, Side Program, Upper/Lower Back):
#      - 0-deg vertical entry-threshold detent bumps placed behind each button's pressed travel zone + compliant
#        skyward-open flex slots on each button flange: click in once (~3-4 N), glide with 0.0000 mm3 friction across
#        the entire press stroke, and never fall out when the clamshell is opened on the mountain.
#
# Way back to v19: open guide-case/versions/case_v19_hinge_backstops_nutslots_keyhole_flexguard.f3d
# or guide-case/backup/case_v19_hinge_backstops_nutslots_keyhole_flexguard_20261217_205449.f3d.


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


def _add_front_ergo_profile(sketch, z_mm, rx, ry, x_bias, cheek_y_ratio, side_taper):
    y_side = -min(5.5, ry * 0.24)
    xl_mid = -rx * side_taper
    xr_mid = rx * side_taper + x_bias * 0.25
    y_mid = -min(15.0, ry * 0.62)
    pts_spline = [
        (-rx, y_side, z_mm),
        (xl_mid, y_mid, z_mm),
        (-rx * 0.74 + x_bias * 0.55, -ry * cheek_y_ratio, z_mm),
        (-rx * 0.36 + x_bias * 0.85, -ry * 0.99, z_mm),
        (x_bias, -ry, z_mm),
        (rx * 0.36 + x_bias * 0.85, -ry * 0.99, z_mm),
        (rx * 0.74 + x_bias * 0.55, -ry * cheek_y_ratio, z_mm),
        (xr_mid, y_mid, z_mm),
        (rx, y_side, z_mm),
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
        if len(st) == 3:
            prof = _add_half_pill_profile(sk, z_mm, st[1], st[2], sign_y)
        else:
            prof = _add_front_ergo_profile(sk, z_mm, st[1], st[2], st[3], st[4], st[5])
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


def _loft_rect_join(component, body_target, z0, r0, z1, r1, name):
    pl0 = offset_plane(component, component.xYConstructionPlane, '%f mm' % z0, name='pl %s bot' % name)
    sk0 = component.sketches.add(pl0)
    sk0.name = 'sk %s bot' % name
    add_poly(sk0, _rect_xy(r0[0], r0[1], r0[2], r0[3], z0))

    pl1 = offset_plane(component, component.xYConstructionPlane, '%f mm' % z1, name='pl %s top' % name)
    sk1 = component.sketches.add(pl1)
    sk1.name = 'sk %s top' % name
    add_poly(sk1, _rect_xy(r1[0], r1[1], r1[2], r1[3], z1))

    lofts = component.features.loftFeatures
    lin = lofts.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    lin.isSolid = True
    lin.loftSections.add(profile_by_area(sk0))
    lin.loftSections.add(profile_by_area(sk1))
    lin.participantBodies = [body_target]
    f = lofts.add(lin)
    f.name = name
    sk0.isLightBulbOn = False
    sk1.isLightBulbOn = False
    return f


def _vertical_tilted_plane(component, p0_xy, u_xy, n_xy, s_mm, name):
    ox = p0_xy[0] + s_mm * n_xy[0]
    oy = p0_xy[1] + s_mm * n_xy[1]
    sk_ref = component.sketches.add(component.xYConstructionPlane)
    sk_ref.name = 'sk ref ' + name
    ln = sk_ref.sketchCurves.sketchLines.addByTwoPoints(
        sk_pt(sk_ref, (ox, oy, 0.0)),
        sk_pt(sk_ref, (ox + 25.0 * u_xy[0], oy + 25.0 * u_xy[1], 0.0)),
    )
    ln.isConstruction = True
    sk_ref.isLightBulbOn = False
    planes = component.constructionPlanes
    pin = planes.createInput()
    pin.setByAngle(ln, vi('90 deg'), component.xYConstructionPlane)
    pl = planes.add(pin)
    pl.name = name
    return pl


def _uz_pt(p0_xy, u_xy, n_xy, u_mm, s_mm, z_mm):
    return (
        p0_xy[0] + u_mm * u_xy[0] + s_mm * n_xy[0],
        p0_xy[1] + u_mm * u_xy[1] + s_mm * n_xy[1],
        z_mm,
    )


def _add_rounded_rect_yz(sketch, x_mm, yc, zc, wy, hz, r):
    y0, y1 = yc - wy / 2.0, yc + wy / 2.0
    z0, z1 = zc - hz / 2.0, zc + hz / 2.0
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    k = 1.0 - 1.0 / math.sqrt(2.0)

    p_b0 = pts.add(sk_pt(sketch, (x_mm, y0 + r, z0)))
    p_b1 = pts.add(sk_pt(sketch, (x_mm, y1 - r, z0)))
    p_r0 = pts.add(sk_pt(sketch, (x_mm, y1, z0 + r)))
    p_r1 = pts.add(sk_pt(sketch, (x_mm, y1, z1 - r)))
    p_t1 = pts.add(sk_pt(sketch, (x_mm, y1 - r, z1)))
    p_t0 = pts.add(sk_pt(sketch, (x_mm, y0 + r, z1)))
    p_l1 = pts.add(sk_pt(sketch, (x_mm, y0, z1 - r)))
    p_l0 = pts.add(sk_pt(sketch, (x_mm, y0, z0 + r)))

    lines.addByTwoPoints(p_b0, p_b1)
    arcs.addByThreePoints(p_b1, sk_pt(sketch, (x_mm, y1 - k * r, z0 + k * r)), p_r0)
    lines.addByTwoPoints(p_r0, p_r1)
    arcs.addByThreePoints(p_r1, sk_pt(sketch, (x_mm, y1 - k * r, z1 - k * r)), p_t1)
    lines.addByTwoPoints(p_t1, p_t0)
    arcs.addByThreePoints(p_t0, sk_pt(sketch, (x_mm, y0 + k * r, z1 - k * r)), p_l1)
    lines.addByTwoPoints(p_l1, p_l0)
    arcs.addByThreePoints(p_l0, sk_pt(sketch, (x_mm, y0 + k * r, z0 + k * r)), p_b0)
    return profile_by_area(sketch)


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


def _hex_pts_yz(x_mm, yc, zc, af):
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


def _add_front_entry_hex_slot_xy(sketch, xc, yc, af, y_open_front, z_mm):
    h = af / 2.0
    r = af / math.sqrt(3.0)
    a = r / 2.0
    return add_poly(sketch, [
        (xc - h, y_open_front, z_mm),
        (xc - h, yc + a,       z_mm),
        (xc,     yc + r,       z_mm),
        (xc + h, yc + a,       z_mm),
        (xc + h, y_open_front, z_mm),
    ])


def _add_keyhole_snap_bore_xz(sketch, y_mm, zc_grip, r_grip, zc_entry, r_entry, half_throat):
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    dz_g = math.sqrt(max(0.0, r_grip * r_grip - half_throat * half_throat))
    x_lead = half_throat + 0.45
    dz_e = math.sqrt(max(0.0, r_entry * r_entry - x_lead * x_lead))
    z_pinch = zc_grip - dz_g - 0.90

    p_gr = pts.add(sk_pt(sketch, ( half_throat, y_mm, zc_grip - dz_g)))
    p_gl = pts.add(sk_pt(sketch, (-half_throat, y_mm, zc_grip - dz_g)))
    p_pl = pts.add(sk_pt(sketch, (-half_throat, y_mm, z_pinch)))
    p_el = pts.add(sk_pt(sketch, (-x_lead,      y_mm, zc_entry + dz_e)))
    p_er = pts.add(sk_pt(sketch, ( x_lead,      y_mm, zc_entry + dz_e)))
    p_pr = pts.add(sk_pt(sketch, ( half_throat, y_mm, z_pinch)))

    arcs.addByThreePoints(p_gr, sk_pt(sketch, (0.0, y_mm, zc_grip + r_grip)), p_gl)
    lines.addByTwoPoints(p_gl, p_pl)
    lines.addByTwoPoints(p_pl, p_el)
    arcs.addByThreePoints(p_el, sk_pt(sketch, (0.0, y_mm, zc_entry - r_entry)), p_er)
    lines.addByTwoPoints(p_er, p_pr)
    lines.addByTwoPoints(p_pr, p_gr)
    return profile_by_area(sketch)


def _add_stadium_slot_xz(sketch, y_mm, xc, z0, z1, half_w):
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    p_bl = pts.add(sk_pt(sketch, (xc - half_w, y_mm, z0)))
    p_br = pts.add(sk_pt(sketch, (xc + half_w, y_mm, z0)))
    p_tr = pts.add(sk_pt(sketch, (xc + half_w, y_mm, z1)))
    p_tl = pts.add(sk_pt(sketch, (xc - half_w, y_mm, z1)))
    arcs.addByThreePoints(p_bl, sk_pt(sketch, (xc, y_mm, z0 - half_w)), p_br)
    lines.addByTwoPoints(p_br, p_tr)
    arcs.addByThreePoints(p_tr, sk_pt(sketch, (xc, y_mm, z1 + half_w)), p_tl)
    lines.addByTwoPoints(p_tl, p_bl)
    return profile_by_area(sketch)


def _add_front_knuckle_yz(sketch, x_mm, yh, zh, rh, z_bed, y_root=-1.50, z_cap=None):
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    s = rh / math.sqrt(2.0)
    yt = yh + s
    zt = zh - s
    dz_bed = zt - z_bed
    yb_foot = yt - dz_bed
    z_top_root = zh + s + (yh - s - y_root)

    p0 = pts.add(sk_pt(sketch, (x_mm, y_root, z_bed)))
    p1 = pts.add(sk_pt(sketch, (x_mm, yb_foot, z_bed)))
    p2 = pts.add(sk_pt(sketch, (x_mm, yt, zt)))
    p3 = pts.add(sk_pt(sketch, (x_mm, yh - s, zh + s)))
    lines.addByTwoPoints(p0, p1)
    lines.addByTwoPoints(p1, p2)
    arcs.addByThreePoints(p2, sk_pt(sketch, (x_mm, yh + s, zh + s)), p3)
    if z_cap is not None and z_top_root > z_cap:
        y_cap = (yh - s) - (z_cap - (zh + s))
        p3b = pts.add(sk_pt(sketch, (x_mm, y_cap, z_cap)))
        p4 = pts.add(sk_pt(sketch, (x_mm, y_root, z_cap)))
        lines.addByTwoPoints(p3, p3b)
        lines.addByTwoPoints(p3b, p4)
    else:
        p4 = pts.add(sk_pt(sketch, (x_mm, y_root, z_top_root)))
        lines.addByTwoPoints(p3, p4)
    lines.addByTwoPoints(p4, p0)
    return profile_by_area(sketch)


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


def _add_double_flat_xz(sketch, y_mm, z_center, dia, flat_width, flats_on_x=True, xc=0.0):
    r = dia / 2.0
    hf = flat_width / 2.0
    d_perp = math.sqrt(max(0.0, r * r - hf * hf))
    pts = sketch.sketchPoints
    arcs = sketch.sketchCurves.sketchArcs
    lines = sketch.sketchCurves.sketchLines

    if flats_on_x:
        sp_tr = pts.add(sk_pt(sketch, (xc + hf, y_mm, z_center + d_perp)))
        sp_tl = pts.add(sk_pt(sketch, (xc - hf, y_mm, z_center + d_perp)))
        sp_bl = pts.add(sk_pt(sketch, (xc - hf, y_mm, z_center - d_perp)))
        sp_br = pts.add(sk_pt(sketch, (xc + hf, y_mm, z_center - d_perp)))
        arcs.addByThreePoints(sp_tr, sk_pt(sketch, (xc, y_mm, z_center + r)), sp_tl)
        lines.addByTwoPoints(sp_tl, sp_bl)
        arcs.addByThreePoints(sp_bl, sk_pt(sketch, (xc, y_mm, z_center - r)), sp_br)
        lines.addByTwoPoints(sp_br, sp_tr)
    else:
        sp_tr = pts.add(sk_pt(sketch, (xc + d_perp, y_mm, z_center + hf)))
        sp_tl = pts.add(sk_pt(sketch, (xc - d_perp, y_mm, z_center + hf)))
        sp_bl = pts.add(sk_pt(sketch, (xc - d_perp, y_mm, z_center - hf)))
        sp_br = pts.add(sk_pt(sketch, (xc + d_perp, y_mm, z_center - hf)))
        lines.addByTwoPoints(sp_tr, sp_tl)
        arcs.addByThreePoints(sp_tl, sk_pt(sketch, (xc - r, y_mm, z_center)), sp_bl)
        lines.addByTwoPoints(sp_bl, sp_br)
        arcs.addByThreePoints(sp_br, sk_pt(sketch, (xc + r, y_mm, z_center)), sp_tr)
    return profile_by_area(sketch)


def _add_keyhole_pocket_xz(sketch, y_mm, z_center, r_circ, half_key_w, z_key_bot, top_shift_z=0.0):
    dz = math.sqrt(max(0.0, r_circ * r_circ - half_key_w * half_key_w))
    z_join = z_center - dz
    r_bot = half_key_w
    z_arc_c = z_key_bot + r_bot
    pts = sketch.sketchPoints
    arcs = sketch.sketchCurves.sketchArcs
    lines = sketch.sketchCurves.sketchLines

    p_jr = pts.add(sk_pt(sketch, ( half_key_w, y_mm, z_join)))
    p_jl = pts.add(sk_pt(sketch, (-half_key_w, y_mm, z_join)))
    p_bl = pts.add(sk_pt(sketch, (-half_key_w, y_mm, z_arc_c)))
    p_br = pts.add(sk_pt(sketch, ( half_key_w, y_mm, z_arc_c)))

    arcs.addByThreePoints(p_jr, sk_pt(sketch, (0.0, y_mm, z_center + r_circ + top_shift_z)), p_jl)
    lines.addByTwoPoints(p_jl, p_bl)
    arcs.addByThreePoints(p_bl, sk_pt(sketch, (0.0, y_mm, z_key_bot)), p_br)
    lines.addByTwoPoints(p_br, p_jr)
    return profile_by_area(sketch)


def _add_angled_u_slot_xy(sketch, z_mm, half_w, p_seat_xy, p_exit_xy):
    dx = p_exit_xy[0] - p_seat_xy[0]
    dy = p_exit_xy[1] - p_seat_xy[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux

    ex = p_exit_xy[0] + 2.0 * ux
    ey = p_exit_xy[1] + 2.0 * uy
    sx, sy = p_seat_xy

    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    p_el = pts.add(sk_pt(sketch, (ex + half_w * nx, ey + half_w * ny, z_mm)))
    p_er = pts.add(sk_pt(sketch, (ex - half_w * nx, ey - half_w * ny, z_mm)))
    p_sr = pts.add(sk_pt(sketch, (sx - half_w * nx, sy - half_w * ny, z_mm)))
    p_sl = pts.add(sk_pt(sketch, (sx + half_w * nx, sy + half_w * ny, z_mm)))

    lines.addByTwoPoints(p_el, p_er)
    lines.addByTwoPoints(p_er, p_sr)
    arcs.addByThreePoints(p_sr, sk_pt(sketch, (sx - half_w * ux, sy - half_w * uy, z_mm)), p_sl)
    lines.addByTwoPoints(p_sl, p_el)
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


def _build_monolithic_joy_cap(root, comp_name, xc, z_joy, is_wide_crown, sock_d, sock_flat):
    """Build a 1-piece monolithic Firm-Click Joystick Cap (prints flat crown-down with Supports: None)."""
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = comp_name

    y_neck_base = -14.30
    pl_yz = offset_plane(comp, comp.yZConstructionPlane, '%f mm' % xc, name='pl %s rev' % comp_name)
    sk_rev = comp.sketches.add(pl_yz)
    sk_rev.name = 'sk %s revolve' % comp_name

    if is_wide_crown:
        # Ø 24.00 mm (R = 12.00 mm) low-profile 12-ribbed monolithic crown (Y = -28.00 mm -> 4.20 mm lower than v19!)
        head_pts = [
            (xc, -23.10, z_joy + 3.80),
            (xc, -26.80, z_joy + 12.00),
            (xc, -28.00, z_joy + 12.00),
            (xc, -28.00, z_joy + 5.30),
            (xc, -26.50, z_joy + 3.80),
            (xc, -26.50, z_joy + 0.00),
        ]
    else:
        # Ø 18.00 mm (R = 9.00 mm) compact deep-concave monolithic cup (Y = -27.60 mm)
        head_pts = [
            (xc, -23.10, z_joy + 3.80),
            (xc, -26.40, z_joy + 9.00),
            (xc, -27.60, z_joy + 9.00),
            (xc, -27.60, z_joy + 5.10),
            (xc, -25.80, z_joy + 3.30),
            (xc, -25.80, z_joy + 0.00),
        ]

    # Shared inner stem (Ø 7.60 mm), 45-deg Ø 10.20 mm (R = 5.10 mm) wide anti-tilt shoulder,
    # Ø 6.20 mm keyhole neck, and 45-deg Ø 9.00 mm inner snap head stepping to Ø 7.50 mm (< 8.14 mm HAT hole!).
    rev_pts = [
        (xc, y_neck_base, z_joy + 0.00),
        (xc, y_neck_base, z_joy + 3.45),
        (xc, -14.60,      z_joy + 3.75),
        (xc, -14.85,      z_joy + 3.75),
        (xc, -15.60,      z_joy + 4.50),
        (xc, -15.40,      z_joy + 4.50),
    ]
    # Monotonic Y from -14.30 -> -28.00 so polygon never self-intersects:
    rev_pts = [
        (xc, y_neck_base, z_joy + 0.00),
        (xc, y_neck_base, z_joy + 3.45),
        (xc, -14.60,      z_joy + 3.75),
        (xc, -14.90,      z_joy + 3.75),
        (xc, -15.20,      z_joy + 4.50),
        (xc, -15.40,      z_joy + 4.50),
        (xc, -16.80,      z_joy + 3.10),
        (xc, -18.35,      z_joy + 3.10),
        (xc, -18.35,      z_joy + 5.10),
        (xc, -19.65,      z_joy + 3.80),
    ] + head_pts

    rev_lines = add_poly(sk_rev, rev_pts)
    axis_line = rev_lines[-1]
    revs = comp.features.revolveFeatures
    rin = revs.createInput(profile_by_area(sk_rev), axis_line,
                           adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    rin.setAngleExtent(False, vi('360 deg'))
    f_rev = revs.add(rin)
    f_rev.name = '%s revolve' % comp_name
    b_cap = f_rev.bodies.item(0)
    b_cap.name = comp_name
    sk_rev.isLightBulbOn = False

    if is_wide_crown:
        # 12 crisp radial mitten-grip notches around the outer rim/perimeter (leaves R = 5.30..9.80 mm solid ring
        # 100% continuous on the Z_print = 0 bed -> zero floating islands, Supports: None!)
        pl_rib = offset_y_plane(comp, '-28.20 mm', name='pl %s grip notches' % comp_name)
        sk_r = comp.sketches.add(pl_rib)
        sk_r.name = 'sk %s grip notches' % comp_name
        r_in_n, r_out_n, hw_n = 9.90, 12.60, 0.72
        for k in range(12):
            ang = math.radians(k * 30.0 + 15.0)
            ca, sa = math.cos(ang), math.sin(ang)
            tx, tz = -sa * hw_n, ca * hw_n
            add_poly(sk_r, [
                (xc + r_in_n * ca - tx,  -28.20, z_joy + r_in_n * sa - tz),
                (xc + r_out_n * ca - tx, -28.20, z_joy + r_out_n * sa - tz),
                (xc + r_out_n * ca + tx, -28.20, z_joy + r_out_n * sa + tz),
                (xc + r_in_n * ca + tx,  -28.20, z_joy + r_in_n * sa + tz),
            ])
        notch_profs = adsk.core.ObjectCollection.create()
        for p in sk_r.profiles:
            notch_profs.add(p)
        # Cut 1.35 mm deep (Y = -28.20 -> -26.85 mm -> 1.15 mm into the 1.20 mm outer rim, zero overhang!)
        extrude(comp, notch_profs, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '1.35 mm', (0, 1, 0), participants=[b_cap], name='%s 12 radial grip notches' % comp_name)
        sk_r.isLightBulbOn = False

    # Snugger Firm-Click tapered double-flat shaft socket:
    #   - Unclicked HAT post tip sits at Y = -16.80 mm; socket ceiling y_sock_bot = -16.90 mm (+0.10 mm free pre-gap
    #     so lateral sliding has zero hair-trigger click, while a deliberate +0.38 mm press depresses the post 0.28 mm
    #     right as the 2.05 mm glide puck bottoms out on Front Shell's Y = -16.45 mm rear rails!)
    #   - Snugger X-flat taper: 4.52 x 3.46 mm mouth -> 4.32 x 3.26 mm base over 2.60 mm!
    y_sock_bot = -16.90
    pl_js0 = offset_y_plane(comp, '%f mm' % y_neck_base, name='pl %s sock mouth' % comp_name)
    sk_js0 = comp.sketches.add(pl_js0)
    sk_js0.name = 'sk %s sock mouth' % comp_name
    prof_df0 = _add_double_flat_xz(sk_js0, y_neck_base, z_joy, sock_d, sock_flat, flats_on_x=True, xc=xc)

    pl_js1 = offset_y_plane(comp, '%f mm' % y_sock_bot, name='pl %s sock base' % comp_name)
    sk_js1 = comp.sketches.add(pl_js1)
    sk_js1.name = 'sk %s sock base' % comp_name
    prof_df1 = _add_double_flat_xz(sk_js1, y_sock_bot, z_joy, sock_d - 0.20, sock_flat - 0.20, flats_on_x=True, xc=xc)

    lofts_js = comp.features.loftFeatures
    lin_js = lofts_js.createInput(adsk.fusion.FeatureOperations.CutFeatureOperation)
    lin_js.isSolid = True
    lin_js.loftSections.add(prof_df0)
    lin_js.loftSections.add(prof_df1)
    lin_js.participantBodies = [b_cap]
    f_js = lofts_js.add(lin_js)
    f_js.name = '%s tapered double-flat socket' % comp_name
    sk_js0.isLightBulbOn = False
    sk_js1.isLightBulbOn = False

    sock_rim_edges = [
        e for e in b_cap.edges
        if abs(e.startVertex.geometry.y / MM - y_neck_base) < 0.05
        and abs(e.endVertex.geometry.y / MM - y_neck_base) < 0.05
        and math.hypot(e.startVertex.geometry.x / MM - xc,
                       e.startVertex.geometry.z / MM - z_joy) < 2.8
    ]
    _add_chamfer(comp, sock_rim_edges, '0.25 mm', '%s socket entry chamfer' % comp_name)
    return b_cap


def run(_context: str):
    tl = timeline()

    # Clean wipe of existing geometry (v19 preserved in versions/ and backup/)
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

    # Update user parameters for v20 (caliper-verified 22.14 mm stack, 8.14 mm HAT hole, 3.04 mm post)
    _set_param('cable_pocket_h', '55 mm', 'Extended +15 mm lower grip (153.5 mm total height) for full palm heel & cord bend room')
    _set_param('usb_exit_d', '4.6 mm', 'Diagonal hinge-bypassing lay-in U-slot & clamping tongue for 3.5 mm flexible USB-C cord')
    _set_param('joy_opening_d', '15.6 mm', 'Tighter snow-blocking front opening giving ±3.60 mm travel w/ Ø 7.6 mm stem & continuous overlap')
    _set_param('joy_retainer_d', '27.4 mm', 'Unbroken 360-deg Ø 27.4 x 2.05 mm anti-tilt planar glide disk w/ keyhole snap-grip socket')
    _set_param('palm_swell_y', '40.8 mm', 'Lower-front (-Y) palm-heel swell depth filling right-hand palm hollow')
    _set_param('guard_clear_top', '18 mm', 'Tucked-in top thumb-web radial clearance inside contoured open-bottom hand guard')
    _set_param('guard_clear_depth', '35 mm', 'Closer lower mitten radial clearance behind palm swell w/ 4.6 mm flexible PETG leaf paddle')
    _set_param('guard_leaf_t', '4.6 mm', 'Flexible PETG leaf-spring lower paddle radial wall thickness')
    _set_param('guard_width_top', '12.6 mm', 'Hand Guard width across back-of-hand at top bridge arm')
    _set_param('guard_width_bot', '24.6 mm', 'Flared Hand Guard paddle width across back-of-hand at lower end')
    _set_param('guard_angle_deg', '25 mm', 'Back-of-hand diagonal angle (deg stored as numeric user param) from +X toward -Y')
    _set_param('back_plunger_gap', '1.94 mm', 'Tightened Back Shell plunger pocket (in_yb = 13.40 mm) eliminating 3.5 mm Y-slop')
    _set_param('plunger_clr', '0.3 mm', 'Per-side anti-rocking plunger clearance')
    _set_param('hinge_pin_d', '3.45 mm', 'Teardrop-peaked horizontal M3 hinge pin bore for M3x25 mm stainless bolt')
    _set_param('latch_hole_d', '3.5 mm', 'PETG-compensated M3 clearance hole for top-mounted PATIKIL 1.5 in latch')
    _set_param('latch_hole_pitch', '13.97 mm', 'Measured catch plate hole center-to-center B=0.55 in (13.97 mm)')
    _set_param('side_pwr_z', '8.5 mm', 'STL-verified M5StickS3 left (-X) Power/Reset button Z center')
    _set_param('side_prog_z', '24 mm', 'STL-verified M5StickS3 right (+X) Program/BtnB button Z center')
    _set_param('side_guard_recess', '0.65 mm', 'Shallow finger-friendly sub-flush recess (~0.75 mm w/ slack) inside guard collar')
    _set_param('joy_sock_d', '4.52 mm', 'Snugger condom-compensated Joystick Cap socket mouth diameter (tapers to 4.32 mm at base)')
    _set_param('joy_sock_flat', '3.46 mm', 'Snugger condom-compensated Joystick Cap socket mouth X-flat width (tapers to 3.26 mm at base)')
    _set_param('stack_housing_y', '22.14 mm', 'Caliper-measured M5StickS3 screen bezel to Dual Button flat white housing base')

    start = tl.count
    with StepGuard('27 v20 integrated petg final'):
        sw = pv('stick_w')                   # 24.0
        sh = pv('stick_h')                   # 48.0
        sd = pv('stick_d')                   # 15.0
        sd_body = 14.08                      # STL-verified StickS3 housing body thickness (excl. 0.92 mm Button A)
        jw = pv('joy_w')                     # 24.0
        jh = pv('joy_h')                     # 28.63
        jd = pv('joy_d')                     # 13.7
        jcz = pv('joy_center_z')             # 15.97 -> z_joy = 63.97
        jsd = pv('joy_shaft_d')              # 4.0
        bw = pv('btn_unit_w')                # 24.0
        bh = pv('btn_unit_h')                # 48.0
        bd = pv('btn_unit_d')                # 8.0
        bch = 3.50                           # Caliper-measured Dual Button cap protrusion above 8.0 mm white housing
        bcd = pv('btn_cap_d')                # 11.55
        bp = pv('btn_pitch')                 # 14.0
        b_low_end = pv('btn_low_from_end')   # 23.0
        boz = pv('btn_offset_z')             # 6.0
        cph = pv('cable_pocket_h')           # 55.0
        usb_d = pv('usb_exit_d')             # 4.6
        usb_y = pv('usb_exit_y')             # -9.9
        clr_xy = pv('clr_xy')                # 2.0
        clr_f = pv('clr_front')              # 2.0
        cclr = pv('cradle_clr')              # 0.5
        jod = pv('joy_opening_d')            # 15.6
        jrd = pv('joy_retainer_d')           # 27.4
        psy = pv('palm_swell_y')             # 40.8
        g_clr_top = pv('guard_clear_top')    # 18.0
        g_clr = pv('guard_clear_depth')      # 35.0
        g_leaf_t = pv('guard_leaf_t')        # 4.6
        g_w_top = pv('guard_width_top')      # 12.6
        g_w_bot = pv('guard_width_bot')      # 24.6
        pw = pv('paddle_w')                  # 18.0
        ph = pv('paddle_h')                  # 9.0
        poff = pv('paddle_offset_z')         # 3.5
        p_prot = pv('plunger_protrusion')    # 6.0
        h_pin = pv('hinge_pin_d')            # 3.45
        l_hd = pv('latch_hole_d')            # 3.5
        l_hp = pv('latch_hole_pitch')        # 13.97
        z_pwr = pv('side_pwr_z')             # 8.5
        z_prog = pv('side_prog_z')           # 24.0
        s_rec = pv('side_guard_recess')      # 0.65
        sock_d = pv('joy_sock_d')            # 4.52
        sock_flat = pv('joy_sock_flat')      # 3.46
        stack_hy = pv('stack_housing_y')     # 22.14

        # Tightened 3-axis cradle & cavity coordinates
        in_x = sw / 2.0 + clr_xy             # 14.0
        rail_x = 12.20                       # Tightened from 12.50 -> 12.20 mm (0.20 mm/side bare, ~0.10 mm/side w/ condom!)
        y_datum = -14.35                     # Front StickS3 bezel datum ribs
        y_stick_front = -14.18               # Seated StickS3 front bezel (0.17 mm condom allowance off -14.35)
        y_stick_back = y_stick_front + sd_body   # -0.10 mm
        y_hat_back = y_stick_back            # -0.10 mm
        y_hat_front = y_hat_back - jd        # -13.80 mm (post protrudes 3.00 mm to -16.80 mm!)
        y_db_white = y_stick_front + stack_hy    # -14.18 + 22.14 = +7.96 mm (caliper-measured!)
        y_db_back = y_db_white - bd          # -0.04 mm (flush against StickS3 back inside condom)
        y_db_stop = 8.15                     # Back Shell full-height rigid white-housing stop rails (0.19 mm condom allowance!)

        in_x_cab = 9.5
        in_xb_cab = 7.5
        in_z0 = -cph                         # -55.0
        in_z0_back = -45.0                   # -45.0
        in_z1 = 76.80
        back_z1 = boz + bh + cclr            # 54.50
        in_yf = -(sd + clr_f)                # -17.0
        in_yf_cab = -13.0
        in_yb = 13.40                        # Tightened from 16.60 -> 13.40 mm (eliminates 3.5 mm Y-slop, thickens rear wall!)
        in_yb_cab = 9.5

        z_btn_low = boz + b_low_end          # 29.0
        z_btn_high = z_btn_low + bp          # 43.0
        z_pad_low = z_btn_low - poff         # 25.5
        z_pad_high = z_btn_high + poff       # 46.5
        z_joy = sh + jcz                     # 63.97
        z_m5_btn = 10.50

        z_top = 93.50
        y_latch_catch = -11.50
        y_latch_tog1 = 9.40
        y_latch_tog2 = y_latch_tog1 + 14.22  # +23.62
        hex_slot_af = 5.68

        z_bot_dome = in_z0 - 5.0             # -60.0
        y_hinge = 12.10
        z_hinge = z_bot_dome + 4.00          # -56.00
        r_hinge = 4.00
        r_hclear = 4.70
        xh_f_l0, xh_f_l1 = -3.80, 2.70
        xh_b_0,  xh_b_1  =  3.10, 13.30
        xh_f_r0, xh_f_r1 = 13.70, 23.40
        xh_cbore_in = -1.80
        xh_hex_in = 19.20
        usb_exit_x0 = -9.60

        g_ang = math.radians(25.0)
        g_u = (math.cos(g_ang), -math.sin(g_ang))
        g_n = (math.sin(g_ang),  math.cos(g_ang))
        g_p0 = (11.50, -14.50)
        g_zc_top = 77.80
        g_u_in = 6.50
        g_u_sh = 17.50
        g_u_face = 23.00

        x_col_rim = 19.90
        x_tip_abs = x_col_rim - s_rec        # 19.25
        side_btn_specs = [
            (
                'Side Power Button', -1.0,
                -8.80, z_pwr,
                9.80, 11.60, 2.40,
                7.30,  9.10, 1.40,
                9.60, 11.40,
                6.60,  8.40, 1.10,
                8.80, 10.60, 1.50,
                -9.25, 2.30, 3.10,
            ),
            (
                'Side Program Button', 1.0,
                -8.40, z_prog,
                9.80, 14.60, 2.50,
                7.30, 12.10, 1.60,
                9.60, 14.40,
                6.60, 11.40, 1.30,
                8.80, 13.60, 1.70,
                -8.65, 3.50, 6.80,
            ),
        ]

        # ==============================================================
        # 1. HARDWARE STAND-INS (at caliper-verified seated Y positions)
        # ==============================================================
        occ_hw = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        hw = occ_hw.component
        hw.name = 'Hardware'

        sk = hw.sketches.add(hw.xYConstructionPlane)
        sk.name = 'sk hw stick'
        add_poly(sk, _rect_xy(-sw / 2.0, sw / 2.0, y_stick_front, y_stick_back, 0.0))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'stick_h', (0, 0, 1), name='hw M5StickS3')
        stick_body = f.bodies.item(0)
        stick_body.name = 'M5StickS3'
        sk.isLightBulbOn = False

        pl_m5b = offset_y_plane(hw, '%f mm' % y_stick_front, name='pl hw m5btn')
        sk = hw.sketches.add(pl_m5b)
        sk.name = 'sk hw m5btn'
        add_poly(sk, _rect_xz(-5.8, 5.8, 9.5, 11.5, y_stick_front))
        extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '0.92 mm', (0, -1, 0), participants=[stick_body], name='hw M5 button')
        sk.isLightBulbOn = False

        pl_top = offset_plane(hw, hw.xYConstructionPlane, 'stick_h', name='pl stick top')
        sk = hw.sketches.add(pl_top)
        sk.name = 'sk hw joy body'
        add_poly(sk, _rect_xy(-jw / 2.0, jw / 2.0, y_hat_front, y_hat_back, sh))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'joy_h', (0, 0, 1), name='hw Joystick HAT')
        joy_body = f.bodies.item(0)
        joy_body.name = 'Joystick HAT'
        sk.isLightBulbOn = False

        pl_jf = offset_y_plane(hw, '%f mm' % y_hat_front, name='pl joy front')
        sk = hw.sketches.add(pl_jf)
        sk.name = 'sk hw joy shaft'
        prof_shaft = _add_double_flat_xz(sk, y_hat_front, z_joy, jsd, 3.04, flats_on_x=True)
        extrude(hw, prof_shaft, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                'joy_shaft_len', (0, -1, 0), participants=[joy_body], name='hw Joystick Shaft')
        sk.isLightBulbOn = False

        pl_btn_z = offset_plane(hw, hw.xYConstructionPlane, 'btn_offset_z', name='pl btn bottom')
        sk = hw.sketches.add(pl_btn_z)
        sk.name = 'sk hw dual btn'
        add_poly(sk, _rect_xy(-bw / 2.0, bw / 2.0, y_db_back, y_db_white, boz))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'btn_unit_h', (0, 0, 1), name='hw Dual Button Unit')
        btn_body = f.bodies.item(0)
        btn_body.name = 'Dual Button Unit'
        sk.isLightBulbOn = False

        pl_bb = offset_y_plane(hw, '%f mm' % y_db_white, name='pl btn back')
        for label, zb in [('lower', z_btn_low), ('upper', z_btn_high)]:
            sk = hw.sketches.add(pl_bb)
            sk.name = 'sk hw btn %s' % label
            add_circle(sk, (0.0, y_db_white, zb), bcd, 'btn_cap_d')
            extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % bch, (0, 1, 0), participants=[btn_body], name='hw btn %s' % label)
            sk.isLightBulbOn = False

        sk = hw.sketches.add(hw.xYConstructionPlane)
        sk.name = 'sk hw cable keepout'
        add_poly(sk, _rect_xy(-7.0, 7.0, -12.0, 7.5, 0.0))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '45 mm', (0, 0, -1), name='hw USB-C + Grove Keepout')
        f.bodies.item(0).name = 'Grove Cable Keepout'
        sk.isLightBulbOn = False

        # ==============================================================
        # 2. SHELLS: INTEGRATED JOYSTICK REAR RAILS, FULL-HEIGHT DUAL-BUTTON
        #    WHITE-HOUSING RAILS, TIGHTER ±12.20 mm X-RAILS, & SNAP-CAPTIVE POCKETS
        # ==============================================================
        z_base_taper = in_z0 + 2.0           # -53.0
        front_stations = [
            (z_bot_dome,   16.5, 31.5, 2.0, 0.86, 0.94),
            (z_base_taper, 16.6, 35.0, 2.4, 0.87, 0.94),
            (-35.0,        17.0, 40.0, 3.0, 0.88, 0.94),
            (-15.0,        18.2, psy,  3.4, 0.88, 0.94),
            (0.0,          19.2, 40.0, 3.0, 0.88, 0.93),
            (15.0,         19.1, 37.6, 2.4, 0.87, 0.92),
            (30.0,         19.0, 29.5, 1.2, 0.88, 0.93),
            (46.0,         20.8, 22.5, 0.0, 0.95, 0.97),
            (63.0,         22.0, 22.3, 0.0, 0.97, 0.98),
            (80.5,         19.8, 22.0, 0.0, 0.95, 0.97),
            (87.5,         18.3, 21.3, 0.0, 0.93, 0.96),
            (z_top,        16.5, 20.5, 0.0, 0.90, 0.95),
        ]
        back_stations = [
            (z_bot_dome,   16.5, 14.0),
            (z_base_taper, 16.6, 16.0),
            (-35.0,        17.0, 18.8),
            (-15.0,        18.2, 21.0),
            (0.0,          19.2, 22.5),
            (15.0,         19.1, 22.5),
            (30.0,         19.0, 22.5),
            (46.0,         20.8, 23.4),
            (63.0,         22.0, 24.5),
            (80.5,         19.8, 28.5),
            (87.5,         18.3, 29.4),
            (z_top,        16.5, 29.8),
        ]

        back_outer_y_btn = 23.0

        # ---- FRONT SHELL ----
        occ_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cf = occ_f.component
        cf.name = 'Front Shell'

        bf = _loft_stations(cf, front_stations, -1.0, 'f', 'front palm loft')
        bf.name = 'Front Shell'

        # Single Reinforced Top 25-deg Diagonal Hand-Guard Socket Boss
        pl_gboss = _vertical_tilted_plane(cf, g_p0, g_u, g_n, -8.40, 'pl f guard boss s0')
        sk_gtb = cf.sketches.add(pl_gboss)
        sk_gtb.name = 'sk f guard top boss'
        add_poly(sk_gtb, [
            _uz_pt(g_p0, g_u, g_n, 4.00,     -8.40, 50.50),
            _uz_pt(g_p0, g_u, g_n, g_u_face, -8.40, 69.50),
            _uz_pt(g_p0, g_u, g_n, g_u_face, -8.40, 88.00),
            _uz_pt(g_p0, g_u, g_n, 4.00,     -8.40, 88.00),
        ])
        extrude(cf, profile_by_area(sk_gtb), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '14.80 mm', (g_n[0], g_n[1], 0.0), participants=[bf],
                name='f guard top boss')
        sk_gtb.isLightBulbOn = False

        pl_gsock = _vertical_tilted_plane(cf, g_p0, g_u, g_n, -6.20, 'pl f guard sock s0')
        pl_gwin = _vertical_tilted_plane(cf, g_p0, g_u, g_n, 4.00, 'pl f guard win s0')

        sk_gs = cf.sketches.add(pl_gsock)
        sk_gs.name = 'sk f guard top socket'
        add_poly(sk_gs, [
            _uz_pt(g_p0, g_u, g_n, g_u_face + 2.0, -6.20, g_zc_top - 6.20),
            _uz_pt(g_p0, g_u, g_n, g_u_sh,         -6.20, g_zc_top - 6.20),
            _uz_pt(g_p0, g_u, g_n, g_u_sh,         -6.20, g_zc_top - 7.50),
            _uz_pt(g_p0, g_u, g_n, g_u_in,         -6.20, g_zc_top - 7.50),
            _uz_pt(g_p0, g_u, g_n, g_u_in,         -6.20, g_zc_top + 6.30),
            _uz_pt(g_p0, g_u, g_n, g_u_in + 1.20,  -6.20, g_zc_top + 7.50),
            _uz_pt(g_p0, g_u, g_n, g_u_sh,         -6.20, g_zc_top + 7.50),
            _uz_pt(g_p0, g_u, g_n, g_u_sh + 1.30,  -6.20, g_zc_top + 6.20),
            _uz_pt(g_p0, g_u, g_n, g_u_face + 2.0, -6.20, g_zc_top + 6.20),
        ])
        extrude(cf, profile_by_area(sk_gs), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10.40 mm', (g_n[0], g_n[1], 0.0), participants=[bf],
                name='f guard top socket')
        sk_gs.isLightBulbOn = False

        sk_gw = cf.sketches.add(pl_gwin)
        sk_gw.name = 'sk f guard top release win'
        add_poly(sk_gw, [
            _uz_pt(g_p0, g_u, g_n, 8.00,  4.00, g_zc_top - 7.50),
            _uz_pt(g_p0, g_u, g_n, 16.80, 4.00, g_zc_top - 7.50),
            _uz_pt(g_p0, g_u, g_n, 16.80, 4.00, g_zc_top + 6.00),
            _uz_pt(g_p0, g_u, g_n, 15.30, 4.00, g_zc_top + 7.50),
            _uz_pt(g_p0, g_u, g_n, 8.00,  4.00, g_zc_top + 7.50),
        ])
        extrude(cf, profile_by_area(sk_gw), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3.20 mm', (g_n[0], g_n[1], 0.0), participants=[bf],
                name='f guard top release win')
        sk_gw.isLightBulbOn = False

        # Stepped Front Cavity + lower -X cable-escape bay
        z_f_shelf = -cclr                    # -0.5
        pl_fcab = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % in_z0, name='pl front cab cav')
        sk = cf.sketches.add(pl_fcab)
        sk.name = 'sk front cable cavity'
        add_poly(sk, _rect_xy(-in_x_cab, in_x_cab, in_yf_cab, 0.0, in_z0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (0.5 - in_z0), (0, 0, 1), participants=[bf], name='front cable cavity')
        sk.isLightBulbOn = False

        sk_fcl = cf.sketches.add(pl_fcab)
        sk_fcl.name = 'sk front cab escape low'
        add_poly(sk_fcl, _rect_xy(-13.30, -in_x_cab + 0.5, in_yf_cab, 0.0, in_z0))
        extrude(cf, profile_by_area(sk_fcl), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '14.0 mm', (0, 0, 1), participants=[bf], name='front cab escape low')
        sk_fcl.isLightBulbOn = False
        _loft_rect_cut(
            cf, bf,
            in_z0 + 13.9, (-13.30, -in_x_cab + 0.5, in_yf_cab, 0.0),
            in_z0 + 17.7, (-in_x_cab, -in_x_cab + 0.5, in_yf_cab, 0.0),
            'front cab escape 45deg roof',
        )

        pl_felec = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % z_f_shelf, name='pl front elec cav')
        sk = cf.sketches.add(pl_felec)
        sk.name = 'sk front elec cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, in_yf, 0.0, z_f_shelf))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (in_z1 - z_f_shelf), (0, 0, 1), participants=[bf], name='front elec cavity')
        sk.isLightBulbOn = False

        f_pyr_h = 13.70
        _loft_rect_cut(
            cf, bf,
            in_z1 - 0.10, (-in_x, in_x, in_yf, 0.0),
            in_z1 - 0.10 + f_pyr_h, (-in_x + f_pyr_h, in_x - f_pyr_h, in_yf + f_pyr_h, 0.0),
            'front cavity full 45deg pyramid ceiling',
        )

        # Diagonal Hinge-Bypassing 4.6 mm USB-C Cord Lay-In U-Slot
        pl_fusb = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (in_z0 + 1.0), name='pl front usb slot')
        sk = cf.sketches.add(pl_fusb)
        sk.name = 'sk front usb diag slot'
        prof_uslot = _add_angled_u_slot_xy(sk, in_z0 + 1.0, usb_d / 2.0, (0.0, usb_y), (usb_exit_x0, 0.0))
        extrude(cf, prof_uslot, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, -1), participants=[bf], name='front usb diag u-slot')
        sk.isLightBulbOn = False

        # Flush lower-front (-Y Option A) wrist-strap lug on Front Shell (Z = -60.0..-51.5 mm = 8.50 mm tall for <= 9.0 mm clip,
        # centered on x_bias = +1.50 mm, Y = -26.00..-44.20 mm with open vertical 10.0 x 5.0 mm slot Y = -36.20..-41.20 mm
        # clearing the Z = -51.5 mm Y = -35.42 mm outer shell slope -> 100% flat on bed, ZERO overhang, Supports: None!)
        xc_flug = 1.50
        pl_fbase = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % z_bot_dome, name='pl front base lug')
        sk_flg = cf.sketches.add(pl_fbase)
        sk_flg.name = 'sk front wrist strap lug'
        add_poly(sk_flg, _rect_xy(xc_flug - 9.00, xc_flug + 9.00, -44.20, -26.00, z_bot_dome))
        extrude(cf, profile_by_area(sk_flg), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '8.50 mm', (0, 0, 1), participants=[bf], name='front wrist strap lug')
        sk_flg.isLightBulbOn = False

        pl_fss = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (z_bot_dome - 1.0), name='pl front strap slot')
        sk_fss = cf.sketches.add(pl_fss)
        sk_fss.name = 'sk front strap slot'
        add_poly(sk_fss, _rect_xy(xc_flug - 5.00, xc_flug + 5.00, -41.20, -36.20, z_bot_dome - 1.0))
        extrude(cf, profile_by_area(sk_fss), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10.50 mm', (0, 0, 1), participants=[bf], name='front wrist strap slot')
        sk_fss.isLightBulbOn = False

        flug_outer_edges = [
            e for e in bf.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
            and abs(e.startVertex.geometry.x / MM - e.endVertex.geometry.x / MM) < 0.05
            and abs(e.startVertex.geometry.y / MM - e.endVertex.geometry.y / MM) < 0.05
            and abs(abs(e.startVertex.geometry.x / MM - xc_flug) - 9.00) < 0.12
            and abs(e.startVertex.geometry.y / MM - (-44.20)) < 0.12
        ]
        _add_fillet(cf, flug_outer_edges, '2.5 mm', 'front wrist strap lug outer fillet')

        # Tighter ±12.20 mm Front X-rails (low: Z = -0.5..48.0 to Y = -17.0; hi: Z = 48.0..76.8 to Y = -14.00)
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
                    '13.80 mm', (0, -1, 0), participants=[bf],
                    name='front xrail hi %s' % side_name)
            sk.isLightBulbOn = False

        # Front Y-datum ribs along M5StickS3 (|X| = 10.50..14.00, Y = -17.00..-14.35 mm)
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
                    '3.50 mm', direction, participants=[bf], name='front yrib %s' % side_name)
            sk.isLightBulbOn = False

        # Integrated Rear Joystick Anti-Tilt & Anti-Cliff Bearing Rails on Front Shell (ZERO loose Rear Guide needed!):
        #   - Lofted at <= 42.4 deg (100% support-free!) from front xrail hi (|X| = 12.20..14.00, Y = -14.35..-14.00)
        #     at Z = 51.00 mm out to (|X| = 9.00..14.00, Y = -16.45..-14.00) at Z = 54.50 mm, then vertical to Z = 76.70 mm!
        #   - Front face Y = -16.45 mm is 100% COPLANAR with the outer Ø 36.10 mm pocket back wall (y_jpkt_back = -16.45 mm),
        #     eliminating the |X| = 14.00 mm Left/Right cliff completely and caging the 2.05 mm puck to < 1 deg max tilt!
        y_jpkt_front = -18.95
        y_jpkt_back = -16.45
        r_jpkt = 18.05
        for sname, sx in [('left', -1.0), ('right', 1.0)]:
            x_out_r = sx * in_x
            x_in0 = sx * rail_x
            x_in1 = sx * 9.00
            r0 = (min(x_out_r, x_in0), max(x_out_r, x_in0), -14.35, -14.00)
            r1 = (min(x_out_r, x_in1), max(x_out_r, x_in1), y_jpkt_back, -14.00)
            _loft_rect_join(cf, bf, 51.00, r0, 54.50, r1, 'front joy rear rail ramp %s' % sname)
            pl_jrr = offset_plane(cf, cf.xYConstructionPlane, '54.45 mm', name='pl f joy rrail %s' % sname)
            sk_jrr = cf.sketches.add(pl_jrr)
            sk_jrr.name = 'sk f joy rrail %s' % sname
            add_poly(sk_jrr, _rect_xy(r1[0], r1[1], y_jpkt_back, -14.00, 54.45))
            extrude(cf, profile_by_area(sk_jrr), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (76.70 - 54.45), (0, 0, 1), participants=[bf],
                    name='front joy rear rail %s' % sname)
            sk_jrr.isLightBulbOn = False

        # Cut Dead-Flat Ø 36.10 x 2.50 mm (Y = -18.95..-16.45 mm) XZ Bearing Pocket + Slide-Up Assembly Runway
        # (hw_jkey = 13.95 mm down to Z = 23.00 mm lets the Ø 27.40 mm Retaining Clip drop in flat at Y = -18.88 mm
        # below the Z = 54.50 mm rails at dz = -23.70 mm and slide straight up +Z into the 2.50 mm anti-tilt slot!)
        hw_jkey = 13.95
        z_jkey_bot = 21.00

        pl_jp0 = offset_y_plane(cf, '%f mm' % y_jpkt_front, name='pl f joy pkt front')
        sk_jp0 = cf.sketches.add(pl_jp0)
        sk_jp0.name = 'sk f joy pkt front'
        prof_jp0 = _add_keyhole_pocket_xz(sk_jp0, y_jpkt_front, z_joy, r_jpkt, hw_jkey, z_jkey_bot, top_shift_z=0.0)

        pl_jp1 = offset_y_plane(cf, '%f mm' % y_jpkt_back, name='pl f joy pkt back')
        sk_jp1 = cf.sketches.add(pl_jp1)
        sk_jp1.name = 'sk f joy pkt back'
        prof_jp1 = _add_keyhole_pocket_xz(sk_jp1, y_jpkt_back, z_joy, r_jpkt, hw_jkey, z_jkey_bot, top_shift_z=2.50)

        lofts_jp = cf.features.loftFeatures
        lin_jp = lofts_jp.createInput(adsk.fusion.FeatureOperations.CutFeatureOperation)
        lin_jp.isSolid = True
        lin_jp.loftSections.add(prof_jp0)
        lin_jp.loftSections.add(prof_jp1)
        lin_jp.participantBodies = [bf]
        f_jp = lofts_jp.add(lin_jp)
        f_jp.name = 'front joy flat bearing pocket'
        sk_jp0.isLightBulbOn = False
        sk_jp1.isLightBulbOn = False

        # Tighter Ø 15.60 mm snow-blocking joystick opening + 0.50 mm inner & outer chamfers
        pl_fw = offset_y_plane(cf, '-45.0 mm', name='pl front outer cut')
        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front joy opening'
        add_circle(sk, (0.0, -45.0, z_joy), jod, 'joy_opening_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '28.0 mm', (0, 1, 0), participants=[bf], name='front joy opening')
        sk.isLightBulbOn = False

        joy_hole_edges = [
            e for e in bf.edges
            if abs(math.hypot(e.startVertex.geometry.x / MM, e.startVertex.geometry.z / MM - z_joy) - jod / 2.0) < 0.15
            and abs(e.startVertex.geometry.y / MM - y_jpkt_front) < 4.5
        ]
        _add_chamfer(cf, joy_hole_edges, '0.50 mm', 'front joy hole inner-outer chamfers')

        # Front M5 Button Pocket (Y = -21.20 -> -17.80 45-deg seat -> -16.80 straight) + Zero-Friction Entry Snap Cheeks!
        pl_m5p0 = offset_y_plane(cf, '-16.80 mm', name='pl f m5 pkt in')
        sk_m5p0 = cf.sketches.add(pl_m5p0)
        sk_m5p0.name = 'sk f m5 pkt in'
        add_poly(sk_m5p0, _rect_xz(-9.90, 9.90, z_m5_btn - 7.50, z_m5_btn + 7.50, -16.80))

        pl_m5p1 = offset_y_plane(cf, '-17.80 mm', name='pl f m5 pkt mid')
        sk_m5p1 = cf.sketches.add(pl_m5p1)
        sk_m5p1.name = 'sk f m5 pkt mid'
        add_poly(sk_m5p1, _rect_xz(-9.90, 9.90, z_m5_btn - 7.50, z_m5_btn + 7.50, -17.80))

        pl_m5p2 = offset_y_plane(cf, '-21.20 mm', name='pl f m5 pkt out')
        sk_m5p2 = cf.sketches.add(pl_m5p2)
        sk_m5p2.name = 'sk f m5 pkt out'
        add_poly(sk_m5p2, _rect_xz(-6.50, 6.50, z_m5_btn - 4.10, z_m5_btn + 4.10, -21.20))

        lofts_m5 = cf.features.loftFeatures
        lin_m5a = lofts_m5.createInput(adsk.fusion.FeatureOperations.CutFeatureOperation)
        lin_m5a.isSolid = True
        lin_m5a.loftSections.add(profile_by_area(sk_m5p0))
        lin_m5a.loftSections.add(profile_by_area(sk_m5p1))
        lin_m5a.participantBodies = [bf]
        f_m5a = lofts_m5.add(lin_m5a)
        f_m5a.name = 'front m5btn pocket straight'

        lin_m5b = lofts_m5.createInput(adsk.fusion.FeatureOperations.CutFeatureOperation)
        lin_m5b.isSolid = True
        lin_m5b.loftSections.add(profile_by_area(sk_m5p1))
        lin_m5b.loftSections.add(profile_by_area(sk_m5p2))
        lin_m5b.participantBodies = [bf]
        f_m5b = lofts_m5.add(lin_m5b)
        f_m5b.name = 'front m5btn pocket 45deg seat'
        sk_m5p0.isLightBulbOn = False
        sk_m5p1.isLightBulbOn = False
        sk_m5p2.isLightBulbOn = False

        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front m5btn hole'
        add_poly(sk, [
            (-6.50, -45.0, z_m5_btn - 4.10),
            ( 6.50, -45.0, z_m5_btn - 4.10),
            ( 6.50, -45.0, z_m5_btn + 3.60),
            ( 4.30, -45.0, z_m5_btn + 5.80),
            (-4.30, -45.0, z_m5_btn + 5.80),
            (-6.50, -45.0, z_m5_btn + 3.60),
        ])
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '29.0 mm', (0, 1, 0), participants=[bf], name='front m5btn hole')
        sk.isLightBulbOn = False

        # Vertical 0-deg-overhang Snap-Past Entry Cheeks for Front M5 Button (Y = -15.30..-14.60 mm, |X| = 9.90 -> 9.16 mm;
        # Front M5 flange ±9.30 mm operates in Y = -17.50..-15.90 mm -> 100% friction-free across full 1.30 mm press!)
        for sname, sx in [('left', -1.0), ('right', 1.0)]:
            r_c0 = (min(sx * 9.90, sx * 10.60), max(sx * 9.90, sx * 10.60), -17.05, -16.50)
            r_c1 = (min(sx * 9.90, sx * 10.60), max(sx * 9.90, sx * 10.60), -17.05, -14.60)
            _loft_rect_join(cf, bf, 1.60, r_c0, 3.60, r_c1, 'front m5 cheek ramp %s' % sname)
            pl_mc = offset_plane(cf, cf.xYConstructionPlane, '3.55 mm', name='pl f m5 cheek %s' % sname)
            sk_mc = cf.sketches.add(pl_mc)
            sk_mc.name = 'sk f m5 snap cheek %s' % sname
            add_poly(sk_mc, [
                (sx * 10.60, -17.05, 3.55),
                (sx *  9.90, -17.05, 3.55),
                (sx *  9.90, -15.30, 3.55),
                (sx *  9.16, -14.95, 3.55),
                (sx *  9.90, -14.60, 3.55),
                (sx * 10.60, -14.60, 3.55),
            ])
            extrude(cf, profile_by_area(sk_mc), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '13.90 mm', (0, 0, 1), participants=[bf], name='front m5 snap cheek %s' % sname)
            sk_mc.isLightBulbOn = False

        # Guarded Side-Button Collars + Bores + Deeper Flange Pockets + Vertical Entry-Threshold Snap Ribs!
        for (
            cname, sx, y_col, z_col, col_wy, col_hz, col_r,
            bore_wy, bore_hz, bore_r, pkt_wy, pkt_hz,
            _sh_wy, _sh_hz, _sh_r, _fl_wy, _fl_hz, _fl_r,
            _nose_y, _nose_wy, _nose_hz,
        ) in side_btn_specs:
            tag = 'pwr' if sx < 0 else 'prog'
            x_base = sx * 15.20
            x_rim = sx * x_col_rim
            ramp_drop = 3.00

            pl_cb = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % x_base, name='pl f %s collar' % tag)
            sk_cb = cf.sketches.add(pl_cb)
            sk_cb.name = 'sk f %s collar' % tag
            _add_rounded_rect_yz(
                sk_cb, x_base, y_col, z_col - ramp_drop / 2.0,
                col_wy, col_hz + ramp_drop, col_r,
            )
            f_cb = extrude(cf, profile_by_area(sk_cb), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                           '%f mm' % abs(x_rim - x_base), (sx, 0, 0),
                           name='f %s guard collar raw' % tag)
            collar_body = f_cb.bodies.item(0)
            sk_cb.isLightBulbOn = False

            y_bev0 = y_col - col_wy / 2.0 - 0.5
            y_bev1 = y_col + col_wy / 2.0 + 0.5
            z_rim_bot = z_col - col_hz / 2.0
            pl_bev = offset_y_plane(cf, '%f mm' % y_bev0, name='pl f %s collar bevel' % tag)
            sk_bev = cf.sketches.add(pl_bev)
            sk_bev.name = 'sk f %s collar bevel' % tag
            add_poly(sk_bev, [
                (x_rim + sx * 1.0,                y_bev0, z_rim_bot + 1.0),
                (x_rim + sx * 1.0,                y_bev0, z_rim_bot - ramp_drop - 1.0),
                (x_rim - sx * (ramp_drop + 1.0),  y_bev0, z_rim_bot - ramp_drop - 1.0),
            ])
            extrude(cf, profile_by_area(sk_bev), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (y_bev1 - y_bev0), (0, 1, 0), participants=[collar_body],
                    name='f %s collar 45deg ramp' % tag)
            sk_bev.isLightBulbOn = False

            tools_col = adsk.core.ObjectCollection.create()
            tools_col.add(collar_body)
            cin_col = cf.features.combineFeatures.createInput(bf, tools_col)
            cin_col.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
            cin_col.isKeepToolBodies = False
            f_comb = cf.features.combineFeatures.add(cin_col)
            f_comb.name = 'f %s guard collar join' % tag

            x_bore_start = sx * 15.10
            pl_br = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % x_bore_start, name='pl f %s bore' % tag)
            sk_br = cf.sketches.add(pl_br)
            sk_br.name = 'sk f %s bore' % tag
            _add_rounded_rect_yz(sk_br, x_bore_start, y_col, z_col, bore_wy, bore_hz, bore_r)
            extrude(cf, profile_by_area(sk_br), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '8.0 mm', (sx, 0, 0), participants=[bf], name='f %s guide bore' % tag)
            sk_br.isLightBulbOn = False

            bore_lip_edges = [
                e for e in bf.edges
                if abs(e.startVertex.geometry.x / MM - x_rim) < 0.08
                and abs(e.endVertex.geometry.x / MM - x_rim) < 0.08
                and abs((e.startVertex.geometry.y / MM + e.endVertex.geometry.y / MM) / 2.0 - y_col) < bore_wy / 2.0 + 0.3
                and abs((e.startVertex.geometry.z / MM + e.endVertex.geometry.z / MM) / 2.0 - z_col) < bore_hz / 2.0 + 0.3
            ]
            _add_chamfer(cf, bore_lip_edges, '0.55 mm', 'f %s collar bore chamfer' % tag)

            x_pkt_in = sx * 12.05
            x_pkt_out = sx * 15.60
            pkt_dx = abs(x_pkt_out - x_pkt_in)
            y_pk0 = y_col - pkt_wy / 2.0
            y_pk1 = y_col + pkt_wy / 2.0
            z_pk0 = z_col - pkt_hz / 2.0
            z_pk1 = z_col + pkt_hz / 2.0
            pl_pk = offset_y_plane(cf, '%f mm' % y_pk0, name='pl f %s flange pocket' % tag)
            sk_pk = cf.sketches.add(pl_pk)
            sk_pk.name = 'sk f %s flange pocket' % tag
            add_poly(sk_pk, [
                (x_pkt_in,  y_pk0, z_pk0),
                (x_pkt_out, y_pk0, z_pk0),
                (x_pkt_out, y_pk0, z_pk1),
                (x_pkt_in,  y_pk0, z_pk1 + pkt_dx),
            ])
            extrude(cf, profile_by_area(sk_pk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % pkt_wy, (0, 1, 0), participants=[bf], name='f %s flange pocket' % tag)
            sk_pk.isLightBulbOn = False

            # Vertical 0-deg-overhang Entry-Threshold Snap Ribs on front/back side-pocket walls (|X| = 12.20..12.76 mm,
            # narrowing wy 9.60 -> 8.56 mm right at the pocket mouth; flange 8.80 mm operates in |X| = 12.85..15.35 mm!)
            pl_spb = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % z_pk0, name='pl f %s snap' % tag)
            for sside, y_wall, dy_in in [('front', y_pk0, 1.0), ('back', y_pk1, -1.0)]:
                sk_sb = cf.sketches.add(pl_spb)
                sk_sb.name = 'sk f %s snap %s' % (tag, sside)
                add_poly(sk_sb, [
                    (sx * 12.20, y_wall - dy_in * 0.15, z_pk0),
                    (sx * 12.76, y_wall - dy_in * 0.15, z_pk0),
                    (sx * 12.76, y_wall,                z_pk0),
                    (sx * 12.48, y_wall + dy_in * 0.52, z_pk0),
                    (sx * 12.20, y_wall,                z_pk0),
                ])
                extrude(cf, profile_by_area(sk_sb), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '%f mm' % (pkt_hz - 0.80), (0, 0, 1), participants=[bf],
                        name='f %s snap rib %s' % (tag, sside))
                sk_sb.isLightBulbOn = False

        # Full-length ±X seam interlock grooves on Front Shell
        seam_rail_spans = [
            ('low', 11.35, 2.30, -35.50, -3.50, -33.20, -4.20),
            ('hi',  15.15, 2.30,   1.50, 72.50,   3.80, 71.80),
        ]
        for rtag, x_gr_in, gr_w, zg0, zg1, _zt0, _zt1 in seam_rail_spans:
            for sname, sx in [('left', -1.0), ('right', 1.0)]:
                x0 = sx * x_gr_in
                pl_gr = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % x0,
                                     name='pl f seam gr %s %s' % (rtag, sname))
                sk_gr = cf.sketches.add(pl_gr)
                sk_gr.name = 'sk f seam gr %s %s' % (rtag, sname)
                add_poly(sk_gr, [
                    (x0,  0.50, zg0),
                    (x0, -2.20, zg0),
                    (x0, -2.20, zg1),
                    (x0,  0.50, zg1 + 2.70),
                ])
                extrude(cf, profile_by_area(sk_gr), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '%f mm' % gr_w, (sx, 0, 0), participants=[bf],
                        name='f seam groove %s %s' % (rtag, sname))
                sk_gr.isLightBulbOn = False

        # Offset Bottom Horizontal Captive M3x25 Hinge on Front Shell
        for sname, x0_k, w_k, y_rt, z_cp in [
            ('left',  xh_f_l0, xh_f_l1 - xh_f_l0, -1.00, -45.20),
            ('right', xh_f_r0, xh_f_r1 - xh_f_r0, -6.00, None),
        ]:
            pl_fk = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % x0_k, name='pl f btm knuckle %s' % sname)
            sk_fk = cf.sketches.add(pl_fk)
            sk_fk.name = 'sk f btm knuckle %s' % sname
            _add_front_knuckle_yz(sk_fk, x0_k, y_hinge, z_hinge, r_hinge, z_bot_dome, y_root=y_rt, z_cap=z_cp)
            extrude(cf, profile_by_area(sk_fk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % w_k, (1, 0, 0), participants=[bf],
                    name='f btm knuckle %s' % sname)
            sk_fk.isLightBulbOn = False

        pl_fhpin = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (xh_f_l0 - 0.5), name='pl f btm pin')
        sk_fhpin = cf.sketches.add(pl_fhpin)
        sk_fhpin.name = 'sk f btm pin'
        _add_teardrop_yz(sk_fhpin, xh_f_l0 - 0.5, y_hinge, z_hinge, h_pin)
        extrude(cf, profile_by_area(sk_fhpin), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % ((xh_f_r1 - xh_f_l0) + 1.0), (1, 0, 0), participants=[bf], name='f btm pin bore')
        sk_fhpin.isLightBulbOn = False

        pl_fhcb = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (xh_f_l0 - 0.2), name='pl f btm head cbore')
        sk_fhcb = cf.sketches.add(pl_fhcb)
        sk_fhcb.name = 'sk f btm head cbore'
        _add_teardrop_yz(sk_fhcb, xh_f_l0 - 0.2, y_hinge, z_hinge, 6.80)
        extrude(cf, profile_by_area(sk_fhcb), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (abs(xh_cbore_in - xh_f_l0) + 0.2), (1, 0, 0), participants=[bf],
                name='f btm head counterbore')
        sk_fhcb.isLightBulbOn = False

        pl_fhhex = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (xh_f_r1 + 0.2), name='pl f btm hex')
        sk_fhhex = cf.sketches.add(pl_fhhex)
        sk_fhhex.name = 'sk f btm hex'
        add_poly(sk_fhhex, _hex_pts_yz(xh_f_r1 + 0.2, y_hinge, z_hinge, 5.72))
        extrude(cf, profile_by_area(sk_fhhex), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % ((xh_f_r1 - xh_hex_in) + 0.2), (-1, 0, 0), participants=[bf],
                name='f btm hex nut socket')
        sk_fhhex.isLightBulbOn = False

        # Top-mounted PATIKIL 1.5" catch holes + -Y front-entry closed-hex nut slots
        z_fslot_bot = 85.60
        z_fslot_top = 90.10
        z_fsag_top = 90.45
        z_fhole_bot = 90.65
        pl_ftoph = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % z_top, name='pl f top latch')
        pl_fslot = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % z_fslot_bot, name='pl f front nut slots')
        pl_fsag = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (z_fslot_top - 0.05), name='pl f nut sag relief')
        for idx, xh in enumerate([-l_hp / 2.0, l_hp / 2.0]):
            sk = cf.sketches.add(pl_ftoph)
            sk.name = 'sk f top latch hole %d' % idx
            add_circle(sk, (xh, y_latch_catch, z_top), l_hd, 'latch_hole_d')
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_top - z_fhole_bot), (0, 0, -1), participants=[bf],
                    name='f top latch hole %d' % idx)
            sk.isLightBulbOn = False

            sk = cf.sketches.add(pl_fslot)
            sk.name = 'sk f front nut slot %d' % idx
            _add_front_entry_hex_slot_xy(sk, xh, y_latch_catch, hex_slot_af, -25.0, z_fslot_bot)
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_fslot_top - z_fslot_bot), (0, 0, 1), participants=[bf],
                    name='f front nut slot %d' % idx)
            sk.isLightBulbOn = False

            sk_fsg = cf.sketches.add(pl_fsag)
            sk_fsg.name = 'sk f nut sag relief %d' % idx
            add_poly(sk_fsg, _rect_xy(xh - 1.80, xh + 1.80, -25.0, y_latch_catch + 2.20, z_fslot_top - 0.05))
            extrude(cf, profile_by_area(sk_fsg), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_fsag_top - (z_fslot_top - 0.05)), (0, 0, 1), participants=[bf],
                    name='f nut sag relief %d' % idx)
            sk_fsg.isLightBulbOn = False

            sk_fd = cf.sketches.add(pl_fslot)
            sk_fd.name = 'sk f screw tip dimple %d' % idx
            add_circle(sk_fd, (xh, y_latch_catch, z_fslot_bot), 3.70)
            extrude(cf, profile_by_area(sk_fd), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '1.60 mm', (0, 0, -1), participants=[bf],
                    name='f screw tip dimple %d' % idx)
            sk_fd.isLightBulbOn = False

        # ---- BACK SHELL (Full-height Y = +8.15 mm Dual-Button white-housing rails + snap-captive Z-flange pockets!) ----
        occ_b = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cb = occ_b.component
        cb.name = 'Back Shell'

        bb = _loft_stations(cb, back_stations, 1.0, 'b', 'back palm loft')
        bb.name = 'Back Shell'

        z_b_shelf = boz - cclr               # 5.5
        pl_bcab = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % in_z0_back, name='pl back cab cav')
        sk = cb.sketches.add(pl_bcab)
        sk.name = 'sk back cable cavity'
        add_poly(sk, _rect_xy(-in_xb_cab, in_xb_cab, 0.0, in_yb_cab, in_z0_back))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_b_shelf + 0.5 - in_z0_back), (0, 0, 1), participants=[bb], name='back cable cavity')
        sk.isLightBulbOn = False

        pl_belec = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_b_shelf, name='pl back elec cav')
        sk = cb.sketches.add(pl_belec)
        sk.name = 'sk back elec cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, 0.0, in_yb, z_b_shelf))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (back_z1 - z_b_shelf), (0, 0, 1), participants=[bb], name='back elec cavity')
        sk.isLightBulbOn = False

        b_attic_h = 12.5
        _loft_rect_cut(
            cb, bb,
            back_z1 - 0.1, (-in_x, in_x, 0.0, in_yb),
            back_z1 + b_attic_h, (-in_x + b_attic_h, in_x - b_attic_h, 0.0, in_yb - b_attic_h),
            'back cavity 45deg ceiling',
        )

        # Base construction plane on Back Shell (wrist-strap lug moved to Front Shell -Y bottom in v20!)
        pl_bt = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_bot_dome, name='pl back base')

        # Offset Bottom Horizontal Hinge + Coaxial -X Screw Access Tunnel on Back Shell
        for sname, xp0, w_p, sx in [
            ('left',  xh_b_0, (xh_b_0 - (xh_f_l0 - 0.40)), -1.0),
            ('right', xh_b_1, (xh_f_r1 + 1.00 - xh_b_1),    1.0),
        ]:
            pl_bhp = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % xp0, name='pl b hinge clr %s' % sname)
            sk_bhp = cb.sketches.add(pl_bhp)
            sk_bhp.name = 'sk b hinge clr %s' % sname
            _add_knuckle_pocket_yz(sk_bhp, xp0, y_hinge, z_hinge, r_hclear, z_bot_dome, -1.0)
            extrude(cb, profile_by_area(sk_bhp), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % w_p, (sx, 0, 0), participants=[bb],
                    name='b hinge pocket %s' % sname)
            sk_bhp.isLightBulbOn = False

        pl_bk = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % xh_b_0, name='pl b btm knuckle')
        sk_bk = cb.sketches.add(pl_bk)
        sk_bk.name = 'sk b btm knuckle'
        _add_back_knuckle_yz(sk_bk, xh_b_0, y_hinge, z_hinge, r_hinge, z_bot_dome)
        extrude(cb, profile_by_area(sk_bk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (xh_b_1 - xh_b_0), (1, 0, 0), participants=[bb], name='b btm center knuckle')
        sk_bk.isLightBulbOn = False

        pl_bhpin = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % (xh_b_0 - 0.5), name='pl b btm pin')
        sk_bhpin = cb.sketches.add(pl_bhpin)
        sk_bhpin.name = 'sk b btm pin'
        _add_teardrop_yz(sk_bhpin, xh_b_0 - 0.5, y_hinge, z_hinge, h_pin)
        extrude(cb, profile_by_area(sk_bhpin), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % ((xh_b_1 - xh_b_0) + 1.0), (1, 0, 0), participants=[bb], name='b btm pin bore')
        sk_bhpin.isLightBulbOn = False

        pl_bsa = offset_plane(cb, cb.yZConstructionPlane, '-24.0 mm', name='pl b btm screw access')
        sk_bsa = cb.sketches.add(pl_bsa)
        sk_bsa.name = 'sk b btm screw access'
        _add_teardrop_yz(sk_bsa, -24.0, y_hinge, z_hinge, 6.80)
        extrude(cb, profile_by_area(sk_bsa), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '20.00 mm', (1, 0, 0), participants=[bb], name='b btm screw access tunnel')
        sk_bsa.isLightBulbOn = False

        pl_brf = offset_plane(cb, cb.yZConstructionPlane, '-18.0 mm', name='pl b swing relief')
        sk_brf = cb.sketches.add(pl_brf)
        sk_brf.name = 'sk b swing relief'
        add_poly(sk_brf, [
            (-18.0, -0.50, z_bot_dome - 0.5),
            (-18.0,  2.95, z_bot_dome - 0.5),
            (-18.0, -0.50, z_bot_dome + 5.15),
        ])
        extrude(cb, profile_by_area(sk_brf), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '36.0 mm', (1, 0, 0), participants=[bb], name='b swing relief')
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
        sk_ut.name = 'sk b usb diag tongue'
        add_poly(sk_ut, [
            (0.0 + d_front * uux + hw_tg * unx, usb_y + d_front * uuy + hw_tg * uny, z_bot_dome),
            (0.0 + d_front * uux - hw_tg * unx, usb_y + d_front * uuy - hw_tg * uny, z_bot_dome),
            (0.0 + d_back  * uux - hw_tg * unx, usb_y + d_back  * uuy - hw_tg * uny, z_bot_dome),
            (0.0 + d_back  * uux + hw_tg * unx, usb_y + d_back  * uuy + hw_tg * uny, z_bot_dome),
        ])
        extrude(cb, profile_by_area(sk_ut), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '4.30 mm', (0, 0, 1), participants=[bb], name='b usb diag clamping tongue')
        sk_ut.isLightBulbOn = False

        # Tighter ±12.20 mm Back X-rails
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

        # Integrated Full-Height (Z = 5.50..54.50 mm) Dual-Button White-Housing Stop Rails at Y = +8.15 mm
        # (|X| = 9.45..12.30 mm, clear outside Unit_Dual_Button.stl's ±8.90 mm bezel!) + Lower Z = 5.50..16.50 mm Stop Pad!
        x_db_rail_in = 9.45
        for sname, x0_p, dir_x in [('left', -12.35, (1, 0, 0)), ('right', 12.35, (-1, 0, 0))]:
            pl_bsr = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % x0_p, name='pl b dbtn rail %s' % sname)
            sk_bsr = cb.sketches.add(pl_bsr)
            sk_bsr.name = 'sk b dbtn full rail %s' % sname
            dz_ramp = (in_yb + 0.20) - y_db_stop
            add_poly(sk_bsr, [
                (x0_p, in_yb + 0.20, 5.50),
                (x0_p, y_db_stop,    5.50 + dz_ramp),
                (x0_p, y_db_stop,    back_z1),
                (x0_p, in_yb + 0.20, back_z1),
            ])
            extrude(cb, profile_by_area(sk_bsr), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (12.35 - x_db_rail_in), dir_x, participants=[bb],
                    name='b dbtn full housing rail %s' % sname)
            sk_bsr.isLightBulbOn = False

        pl_blp = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % (-x_db_rail_in - 0.20), name='pl b dbtn low pad')
        sk_blp = cb.sketches.add(pl_blp)
        sk_blp.name = 'sk b dbtn low stop pad'
        dz_ramp = (in_yb + 0.20) - y_db_stop
        add_poly(sk_blp, [
            (-x_db_rail_in - 0.20, in_yb + 0.20, 5.50),
            (-x_db_rail_in - 0.20, y_db_stop,    5.50 + dz_ramp),
            (-x_db_rail_in - 0.20, y_db_stop,    16.50),
            (-x_db_rail_in - 0.20, in_yb + 0.20, 16.50),
        ])
        extrude(cb, profile_by_area(sk_blp), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (2.0 * (x_db_rail_in + 0.20)), (1, 0, 0), participants=[bb],
                name='b dbtn lower housing pad')
        sk_blp.isLightBulbOn = False

        # Offset back button paddle holes (cut AFTER rails, reaching Y = +12.00 mm inside X = ±9.40 mm!)
        pl_bw = offset_y_plane(cb, '28 mm', name='pl back btn cut')
        hw_cut = pw + 0.8                    # 18.80 (X = ±9.40 < ±9.45 rail channel!)
        hh_cut = ph + 0.8                    # 9.80
        for label, zp in [('lower', z_pad_low), ('upper', z_pad_high)]:
            sk = cb.sketches.add(pl_bw)
            sk.name = 'sk back paddle hole %s' % label
            add_poly(sk, _rect_xz(-hw_cut / 2.0, hw_cut / 2.0, zp - hh_cut / 2.0, zp + hh_cut / 2.0, 28.0))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '16.0 mm', (0, -1, 0), participants=[bb], name='back paddle hole %s' % label)
            sk.isLightBulbOn = False

        # Vertical 0-deg-overhang Entry-Threshold Snap Ribs on X = ±9.45 mm rail walls (Y = +9.40..+10.00 mm -> ±9.03 mm;
        # Plunger flanges ±9.15 mm operate in Y = +10.50..+13.20 mm -> 0.0000 mm3 friction across full 1.50 mm press!)
        for ptag, z_rib0, z_rib_h in [('low', 19.20, 15.20), ('hi', 37.30, 15.20)]:
            pl_brs = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_rib0, name='pl b snap %s' % ptag)
            for sname, sx in [('left', -1.0), ('right', 1.0)]:
                sk_brs = cb.sketches.add(pl_brs)
                sk_brs.name = 'sk b plunger snap %s %s' % (ptag, sname)
                add_poly(sk_brs, [
                    (sx * (x_db_rail_in + 0.25),  9.40, z_rib0),
                    (sx * x_db_rail_in,           9.40, z_rib0),
                    (sx * 9.03,                   9.70, z_rib0),
                    (sx * x_db_rail_in,          10.00, z_rib0),
                    (sx * (x_db_rail_in + 0.25), 10.00, z_rib0),
                ])
                extrude(cb, profile_by_area(sk_brs), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '%f mm' % z_rib_h, (0, 0, 1), participants=[bb],
                        name='b plunger snap rib %s %s' % (ptag, sname))
                sk_brs.isLightBulbOn = False

        # Full-length ±X seam interlock tongues on Back Shell
        tongue_tools = adsk.core.ObjectCollection.create()
        for rtag, x_gr_in, _gr_w, _zg0, _zg1, zt0, zt1 in seam_rail_spans:
            x_tg_in = x_gr_in + 0.35
            for sname, sx in [('left', -1.0), ('right', 1.0)]:
                x0 = sx * x_tg_in
                pl_tg = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % x0,
                                     name='pl b seam tg %s %s' % (rtag, sname))
                sk_tg = cb.sketches.add(pl_tg)
                sk_tg.name = 'sk b seam tg %s %s' % (rtag, sname)
                add_poly(sk_tg, [
                    (x0,  1.50, zt0 - 3.30),
                    (x0, -1.80, zt0),
                    (x0, -1.80, zt1),
                    (x0,  1.50, zt1),
                ])
                f_tg = extrude(cb, profile_by_area(sk_tg), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                               '1.60 mm', (sx, 0, 0), name='b seam tongue raw %s %s' % (rtag, sname))
                tongue_tools.add(f_tg.bodies.item(0))
                sk_tg.isLightBulbOn = False
        cin_tg = cb.features.combineFeatures.createInput(bb, tongue_tools)
        cin_tg.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
        cin_tg.isKeepToolBodies = False
        f_ctg = cb.features.combineFeatures.add(cin_tg)
        f_ctg.name = 'b seam tongues join'

        # Coplanar Y = +0.10 mm upper Joystick HAT rear seat (Z = 63.0..77.0, X = ±12.30 mm) + 45-deg lower arches
        # (Z = 54.4..76.6 mm) so the entire Z = 54.4..76.63 mm rear face of Joystick HAT (Y = -0.10 mm) has a
        # dead-flat, uniform 0.20 mm condom clearance across 100% of its height!
        pl_bh_cut = offset_y_plane(cb, '-0.20 mm', name='pl b joyhat coplanar seat')
        sk_bhc = cb.sketches.add(pl_bh_cut)
        sk_bhc.name = 'sk b joyhat coplanar seat'
        add_poly(sk_bhc, _rect_xz(-12.30, 12.30, 63.00, 77.00, -0.20))
        extrude(cb, profile_by_area(sk_bhc), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '0.30 mm', (0, 1, 0), participants=[bb], name='b joyhat upper coplanar seat')
        sk_bhc.isLightBulbOn = False

        pl_bhat = offset_y_plane(cb, '0.10 mm', name='pl b joyhat backstop')
        for sname, sx in [('left', -1.0), ('right', 1.0)]:
            sk_bh = cb.sketches.add(pl_bhat)
            sk_bh.name = 'sk b joyhat backstop %s' % sname
            add_poly(sk_bh, [
                (sx * 13.80, 0.10, 54.40),
                (sx * 12.20, 0.10, 54.40),
                (sx *  2.00, 0.10, 64.60),
                (sx *  2.00, 0.10, 76.60),
                (sx * 13.80, 0.10, 76.60),
            ])
            extrude(cb, profile_by_area(sk_bh), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '11.50 mm', (0, 1, 0), participants=[bb],
                    name='b joyhat backstop %s' % sname)
            sk_bh.isLightBulbOn = False

        # Top-mounted PATIKIL 1.5" toggle lever holes + -X side-entry hex nut slots on Back Shell
        z_bslot_bot = 84.50
        z_bslot_top = 89.50
        z_bsag_top = 89.85
        z_bhole_bot = 90.05
        pl_btoph = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_top, name='pl b top latch')
        pl_bslot = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_bslot_bot, name='pl b side nut slots')
        pl_bsag = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % (z_bslot_top - 0.05), name='pl b nut sag relief')
        for idx, yh in enumerate([y_latch_tog1, y_latch_tog2]):
            sk = cb.sketches.add(pl_btoph)
            sk.name = 'sk b top latch hole %d' % idx
            add_circle(sk, (0.0, yh, z_top), l_hd, 'latch_hole_d')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_top - z_bhole_bot), (0, 0, -1), participants=[bb],
                    name='b top latch hole %d' % idx)
            sk.isLightBulbOn = False

            sk = cb.sketches.add(pl_bslot)
            sk.name = 'sk b side nut slot %d' % idx
            _add_side_entry_hex_slot_xy(sk, 0.0, yh, hex_slot_af, -22.0, z_bslot_bot)
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_bslot_top - z_bslot_bot), (0, 0, 1), participants=[bb],
                    name='b side nut slot %d' % idx)
            sk.isLightBulbOn = False

            sk_sg = cb.sketches.add(pl_bsag)
            sk_sg.name = 'sk b nut sag relief %d' % idx
            add_poly(sk_sg, _rect_xy(-22.0, 2.20, yh - 1.80, yh + 1.80, z_bslot_top - 0.05))
            extrude(cb, profile_by_area(sk_sg), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_bsag_top - (z_bslot_top - 0.05)), (0, 0, 1), participants=[bb],
                    name='b nut sag relief %d' % idx)
            sk_sg.isLightBulbOn = False

            sk_d = cb.sketches.add(pl_bslot)
            sk_d.name = 'sk b screw tip dimple %d' % idx
            add_circle(sk_d, (0.0, yh, z_bslot_bot), 3.70)
            extrude(cb, profile_by_area(sk_d), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '2.50 mm', (0, 0, -1), participants=[bb],
                    name='b screw tip dimple %d' % idx)
            sk_d.isLightBulbOn = False

        # ==============================================================
        # 2B. MITTEN-CONTOURED FLEXIBLE HAND GUARD (unchanged from v19)
        # ==============================================================
        occ_hg = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        chg = occ_hg.component
        chg.name = 'Hand Guard'

        s_bed = -6.00
        pl_hg = _vertical_tilted_plane(chg, g_p0, g_u, g_n, s_bed, 'pl hg flat bed')

        u_bow0 = g_u_face + 0.20
        u_palm_proj = 28.00
        u_in_top = g_u_face + g_clr_top
        u_in_bow = u_palm_proj + g_clr
        u_out_bow = u_in_bow + g_leaf_t
        r_tip = g_leaf_t / 2.0
        z_tip_c = -22.00
        z_sh_in = g_zc_top - 9.00
        z_out_top = g_zc_top + 9.00

        sk_bow = chg.sketches.add(pl_hg)
        sk_bow.name = 'sk hg flex bow'
        pts_hg = sk_bow.sketchPoints
        lns_hg = sk_bow.sketchLines if hasattr(sk_bow, 'sketchLines') else sk_bow.sketchCurves.sketchLines
        arcs_hg = sk_bow.sketchCurves.sketchArcs

        p_t_sh_out = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0,         s_bed, z_out_top)))
        p_t_arc0   = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0 + 5.30,  s_bed, z_out_top)))
        p_r_out0   = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_top + 7.20, s_bed, 61.50)))
        p_tip_out  = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_out_bow,      s_bed, z_tip_c)))
        p_tip_in   = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_bow,       s_bed, z_tip_c)))
        p_r_in0    = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_top,       s_bed, 59.00)))
        p_t_iarc0  = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0 + 6.80,  s_bed, z_sh_in)))
        p_t_sh_in  = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0,         s_bed, z_sh_in)))

        lns_hg.addByTwoPoints(p_t_sh_out, p_t_arc0)
        arcs_hg.addByThreePoints(
            p_t_arc0,
            sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_top + 0.50, s_bed, z_out_top - 6.30)),
            p_r_out0,
        )
        arcs_hg.addByThreePoints(
            p_r_out0,
            sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, 0.5 * (u_in_top + 7.20 + u_out_bow) + 1.10, s_bed, 20.00)),
            p_tip_out,
        )
        arcs_hg.addByThreePoints(
            p_tip_out,
            sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_bow + r_tip, s_bed, z_tip_c - r_tip)),
            p_tip_in,
        )
        arcs_hg.addByThreePoints(
            p_tip_in,
            sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, 0.5 * (u_in_top + u_in_bow) + 1.20, s_bed, 18.80)),
            p_r_in0,
        )
        arcs_hg.addByThreePoints(
            p_r_in0,
            sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0 + 13.60, s_bed, z_sh_in - 3.00)),
            p_t_iarc0,
        )
        lns_hg.addByTwoPoints(p_t_iarc0, p_t_sh_in)
        lns_hg.addByTwoPoints(p_t_sh_in, p_t_sh_out)

        f_bow = extrude(chg, profile_by_area(sk_bow), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % g_w_bot, (g_n[0], g_n[1], 0.0), name='hg open bow extrude')
        bhg = f_bow.bodies.item(0)
        bhg.name = 'Hand Guard'
        sk_bow.isLightBulbOn = False

        u_taper0 = 20.00
        s_top_up = s_bed + g_w_top
        s_top_lo = s_bed + g_w_bot
        z_fl_hi = 54.00
        z_fl_lo = -17.00
        pl_hg_taper = _vertical_tilted_plane(chg, g_p0, g_n, g_u, u_taper0, 'pl hg width taper u0')
        sk_tap = chg.sketches.add(pl_hg_taper)
        sk_tap.name = 'sk hg width flare cut'
        add_poly(sk_tap, [
            _uz_pt(g_p0, g_u, g_n, u_taper0, s_top_up,        z_out_top + 4.00),
            _uz_pt(g_p0, g_u, g_n, u_taper0, s_top_up,        z_fl_hi),
            _uz_pt(g_p0, g_u, g_n, u_taper0, s_top_lo,        z_fl_lo),
            _uz_pt(g_p0, g_u, g_n, u_taper0, s_top_lo + 4.00, z_fl_lo),
            _uz_pt(g_p0, g_u, g_n, u_taper0, s_top_lo + 4.00, z_out_top + 4.00),
        ])
        extrude(chg, profile_by_area(sk_tap), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '55.00 mm', (g_u[0], g_u[1], 0.0), participants=[bhg],
                name='hg width flare cut')
        sk_tap.isLightBulbOn = False

        hg_flare_creases = []
        for e in bhg.edges:
            p1, p2 = e.startVertex.geometry, e.endVertex.geometry
            u1 = (p1.x / MM - g_p0[0]) * g_u[0] + (p1.y / MM - g_p0[1]) * g_u[1]
            u2 = (p2.x / MM - g_p0[0]) * g_u[0] + (p2.y / MM - g_p0[1]) * g_u[1]
            s1 = (p1.x / MM - g_p0[0]) * g_n[0] + (p1.y / MM - g_p0[1]) * g_n[1]
            z1, z2 = p1.z / MM, p2.z / MM
            if (abs(u1 - u2) > 3.5 and abs(z1 - z2) < 0.05 and s1 > 6.0
                    and (abs(z1 - z_fl_hi) < 0.15 or abs(z1 - z_fl_lo) < 0.15)):
                hg_flare_creases.append(e)
        _add_fillet(chg, hg_flare_creases, '20.0 mm', 'hg flare transition fillet')

        for ptag, sz in [('hi', 1.0), ('lo', -1.0)]:
            sk_pr = chg.sketches.add(pl_hg)
            sk_pr.name = 'sk hg top prong %s' % ptag
            add_poly(sk_pr, [
                _uz_pt(g_p0, g_u, g_n, u_bow0 + 2.50, s_bed, g_zc_top + sz * 2.10),
                _uz_pt(g_p0, g_u, g_n, 7.10,          s_bed, g_zc_top + sz * 2.10),
                _uz_pt(g_p0, g_u, g_n, 7.10,          s_bed, g_zc_top + sz * 5.20),
                _uz_pt(g_p0, g_u, g_n, 11.80,         s_bed, g_zc_top + sz * 7.10),
                _uz_pt(g_p0, g_u, g_n, 16.05,         s_bed, g_zc_top + sz * 7.10),
                _uz_pt(g_p0, g_u, g_n, 17.30,         s_bed, g_zc_top + sz * 6.00),
                _uz_pt(g_p0, g_u, g_n, u_bow0 + 2.50, s_bed, g_zc_top + sz * 6.00),
            ])
            extrude(chg, profile_by_area(sk_pr), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '10.00 mm', (g_n[0], g_n[1], 0.0), participants=[bhg],
                    name='hg top prong %s' % ptag)
            sk_pr.isLightBulbOn = False

        sk_sl = chg.sketches.add(pl_hg)
        sk_sl.name = 'sk hg top flex relief'
        add_poly(sk_sl, [
            _uz_pt(g_p0, g_u, g_n, u_bow0 - 0.50, s_bed, g_zc_top - 2.10),
            _uz_pt(g_p0, g_u, g_n, u_bow0 + 2.20, s_bed, g_zc_top - 2.10),
            _uz_pt(g_p0, g_u, g_n, u_bow0 + 2.20, s_bed, g_zc_top + 2.10),
            _uz_pt(g_p0, g_u, g_n, u_bow0 - 0.50, s_bed, g_zc_top + 2.10),
        ])
        extrude(chg, profile_by_area(sk_sl), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '13.50 mm', (g_n[0], g_n[1], 0.0), participants=[bhg],
                name='hg top flex relief')
        sk_sl.isLightBulbOn = False

        hg_bow_edges = []
        for e in bhg.edges:
            p1, p2 = e.startVertex.geometry, e.endVertex.geometry
            u1 = (p1.x / MM - g_p0[0]) * g_u[0] + (p1.y / MM - g_p0[1]) * g_u[1]
            u2 = (p2.x / MM - g_p0[0]) * g_u[0] + (p2.y / MM - g_p0[1]) * g_u[1]
            s1 = (p1.x / MM - g_p0[0]) * g_n[0] + (p1.y / MM - g_p0[1]) * g_n[1]
            s2 = (p2.x / MM - g_p0[0]) * g_n[0] + (p2.y / MM - g_p0[1]) * g_n[1]
            z1, z2 = p1.z / MM, p2.z / MM
            z_mid = 0.5 * (z1 + z2)
            is_tangent_rib = (abs(s1 - s2) < 0.05 and s1 > 6.0 and abs(z1 - z2) < 0.05 and -20.0 < z_mid < 57.0)
            is_cross_s_edge = abs(s1 - s2) > 3.0
            if u1 > 27.0 and u2 > 27.0 and not is_tangent_rib and not is_cross_s_edge:
                hg_bow_edges.append(e)
        _add_chamfer(chg, hg_bow_edges, '0.85 mm', 'hg bow comfort chamfer')

        # ==============================================================
        # 3. TWO SWAPPABLE 1-PIECE MONOLITHIC FIRM-CLICK JOYSTICK CAPS
        #    (Ø 24 mm 12-Rib Crown + Ø 18 mm Concave Cup) + THICKENED 2.05 mm RETAINING CLIP
        # ==============================================================
        _build_monolithic_joy_cap(root, 'Joystick Cap',     0.0,   z_joy, True,  sock_d, sock_flat)
        _build_monolithic_joy_cap(root, 'Joystick Cap Cup', -42.0, z_joy, False, sock_d, sock_flat)

        # Thickened 2.05 mm (Y = -18.88..-16.83 mm) Anti-Tilt Keyhole Retaining Clip
        # (Prints rear-face-down Y = -16.83 -> Z = 0 so the 0.55 mm front shoulder seat faces skyward, Supports: None!)
        occ_rc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        crc = occ_rc.component
        crc.name = 'Joystick Retaining Clip'

        y_clip0 = -18.88
        clip_t = 2.05
        r_disk = jrd / 2.0
        hw_tail = 6.00
        z_tail_bot = z_joy - 18.90           # clean tangent tail down to Z = 45.07 mm (clears Z = 21.0 runway at dz = -23.7!)

        pl_rc = offset_y_plane(crc, '%f mm' % y_clip0, name='pl joy retaining plate')
        sk_rc = crc.sketches.add(pl_rc)
        sk_rc.name = 'sk joy retaining plate outer'
        prof_rc = _add_keyhole_pocket_xz(sk_rc, y_clip0, z_joy, r_disk, hw_tail, z_tail_bot)
        f_rc = extrude(crc, prof_rc, adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                       '%f mm' % clip_t, (0, 1, 0), name='joy retaining plate extrude')
        brc = f_rc.bodies.item(0)
        brc.name = 'Joystick Retaining Clip'
        sk_rc.isLightBulbOn = False

        # Front 0.55 mm stadium shoulder recess (R = 5.30 mm, Z = z_joy - 7.80 .. z_joy) nesting Joystick Cap's Ø 10.20 mm shoulder!
        sk_rcs = crc.sketches.add(pl_rc)
        sk_rcs.name = 'sk joy shoulder stadium seat'
        prof_rcs = _add_stadium_slot_xz(sk_rcs, y_clip0, 0.0, z_joy - 7.80, z_joy, 5.30)
        extrude(crc, prof_rcs, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '0.53 mm', (0, 1, 0), participants=[brc],
                name='joy shoulder stadium seat')
        sk_rcs.isLightBulbOn = False

        # Keyhole push-through & snap-grip bore: Ø 9.50 mm entry at z_joy - 7.80 -> 5.72 mm throat -> Ø 6.24 mm center socket
        sk_rcb = crc.sketches.add(pl_rc)
        sk_rcb.name = 'sk joy retaining keyhole snap bore'
        prof_rcb = _add_keyhole_snap_bore_xz(sk_rcb, y_clip0, z_joy, 3.12, z_joy - 7.80, 4.75, 2.86)
        extrude(crc, prof_rcb, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (clip_t + 0.4), (0, 1, 0), participants=[brc],
                name='joy retaining keyhole snap bore')
        sk_rcb.isLightBulbOn = False

        # Enclosed PETG spring-jaw flexure-relief slots (|X| = 5.85..7.15 mm -> clear outside the R = 5.30 mm shoulder seat!)
        for sname, xc_flex in [('left', -6.50), ('right', 6.50)]:
            sk_rf = crc.sketches.add(pl_rc)
            sk_rf.name = 'sk joy spring jaw flex %s' % sname
            prof_rf = _add_stadium_slot_xz(sk_rf, y_clip0, xc_flex, z_joy - 6.15, z_joy + 1.35, 0.65)
            extrude(crc, prof_rf, adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (clip_t + 0.4), (0, 1, 0), participants=[brc],
                    name='joy spring jaw flex %s' % sname)
            sk_rf.isLightBulbOn = False

        rc_glide_edges = []
        for e in brc.edges:
            p1, p2 = e.startVertex.geometry, e.endVertex.geometry
            pm = e.pointOnEdge
            if abs(p1.y / MM - y_clip0) < 0.05 and abs(p2.y / MM - y_clip0) < 0.05 and abs(pm.y / MM - y_clip0) < 0.05:
                xm = pm.x / MM
                zm = pm.z / MM
                rm = math.hypot(xm, zm - z_joy)
                if abs(rm - r_disk) < 0.20 or zm < z_joy - 18.0 or (zm < z_joy - 12.1 and abs(abs(xm) - hw_tail) < 0.08):
                    rc_glide_edges.append(e)
        _add_chamfer(crc, rc_glide_edges, '0.35 mm', 'joy retaining plate glide chamfer')

        # ==============================================================
        # 4. SNAP-CAPTIVE Z-FLANGE BACK BUTTON PLUNGERS (pass between X = ±9.45 mm housing rails!)
        # ==============================================================
        y_flange0 = 12.00
        flange_t = 1.20
        flange_w = 18.30                     # ±9.15 mm: clicks past ±9.03 mm snap ribs, glides free in ±9.45 mm channel!
        y_pad0 = y_flange0 + flange_t
        y_tip = back_outer_y_btn + p_prot    # 29.00
        pad_len = y_tip - y_pad0
        pw_v20 = 18.20
        ph_v20 = 9.20

        plunger_specs = [
            ('Upper Button Plunger', z_pad_high, 36.30, 53.80, True),
            ('Lower Button Plunger', z_pad_low,  18.20, 35.70, False),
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
            add_poly(sk, _rect_xz(-pw_v20 / 2.0, pw_v20 / 2.0, z_pad - ph_v20 / 2.0, z_pad + ph_v20 / 2.0, y_pad0))
            extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % pad_len, (0, 1, 0), participants=[bp_body], name='paddle body')
            sk.isLightBulbOn = False

            # Compliant flex-relief slots behind the ±9.15 mm snap edges on the upper & lower Z-flange wings
            # (through-cut in Y = 0-deg overhang when printed flange-down, Supports: None!)
            for sx_f in [-1.0, 1.0]:
                for z_wing0, z_wing1 in [(zf0 + 1.0, z_pad - ph_v20 / 2.0 - 0.6), (z_pad + ph_v20 / 2.0 + 0.6, zf1 - 1.0)]:
                    sk_flx = cp.sketches.add(pl_f)
                    sk_flx.name = 'sk plunger flex'
                    x_c = sx_f * 7.80
                    add_poly(sk_flx, _rect_xz(x_c - 0.45, x_c + 0.45, z_wing0, z_wing1, y_flange0))
                    extrude(cp, profile_by_area(sk_flx), adsk.fusion.FeatureOperations.CutFeatureOperation,
                            '%f mm' % (flange_t + 0.3), (0, 1, 0), participants=[bp_body],
                            name='plunger snap flex slot')
                    sk_flx.isLightBulbOn = False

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
                and (abs(abs(e.startVertex.geometry.x / MM) - pw_v20 / 2.0) < 0.2
                     or abs(abs(e.startVertex.geometry.z / MM - z_pad) - ph_v20 / 2.0) < 0.2)
            ]
            _add_fillet(cp, tip_edges, '1.5 mm', '%s tip rim fillet' % cname)

        # ==============================================================
        # 5. AIR-GAPPED, SNAP-CAPTIVE FRONT M5 BUTTON (FLUSH & PROTRUDING)
        #    - Trimmed inner nose (Y = -15.80 mm -> +0.70 mm air gap to Button A at Y = -15.10 mm!)
        #    - Skyward-open flex-relief grooves inside ±9.30 mm flange ears for smooth snap-in retention!
        # ==============================================================
        m5_sw, m5_sh = 11.80, 7.00
        m5_fw, m5_fh = 18.60, 13.80
        m5_y_sh_in = -20.90
        m5_y_fl_mid = -17.50
        m5_y_fl_in = -17.20
        m5_y_nose_in = -15.80

        m5_hat_specs = [
            ('Front M5 Button Flush',       0.0, -38.10, 0.50),
            ('Front M5 Button Protruding', -42.0, -43.50, 0.80),
        ]
        for cname, xc, y_m5_tip, d_cham in m5_hat_specs:
            occ_m = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cm = occ_m.component
            cm.name = cname

            pl_mt = offset_y_plane(cm, '%f mm' % y_m5_tip, name='pl m5 tip')
            sk_mt = cm.sketches.add(pl_mt)
            sk_mt.name = 'sk m5 shaft'
            add_poly(sk_mt, _rect_xz(xc - m5_sw / 2.0, xc + m5_sw / 2.0,
                                     z_m5_btn - m5_sh / 2.0, z_m5_btn + m5_sh / 2.0, y_m5_tip))
            f_ms = extrude(cm, profile_by_area(sk_mt), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                           '%f mm' % abs(m5_y_sh_in - y_m5_tip), (0, 1, 0), name='m5 shaft')
            bm = f_ms.bodies.item(0)
            bm.name = cname
            sk_mt.isLightBulbOn = False

            pl_mf0 = offset_y_plane(cm, '%f mm' % m5_y_sh_in, name='pl m5 flare0')
            sk_mf0 = cm.sketches.add(pl_mf0)
            sk_mf0.name = 'sk m5 flare0'
            add_poly(sk_mf0, _rect_xz(xc - m5_sw / 2.0, xc + m5_sw / 2.0,
                                      z_m5_btn - m5_sh / 2.0, z_m5_btn + m5_sh / 2.0, m5_y_sh_in))

            pl_mf1 = offset_y_plane(cm, '%f mm' % m5_y_fl_mid, name='pl m5 flare1')
            sk_mf1 = cm.sketches.add(pl_mf1)
            sk_mf1.name = 'sk m5 flare1'
            add_poly(sk_mf1, _rect_xz(xc - m5_fw / 2.0, xc + m5_fw / 2.0,
                                      z_m5_btn - m5_fh / 2.0, z_m5_btn + m5_fh / 2.0, m5_y_fl_mid))

            lofts_m = cm.features.loftFeatures
            lin_m = lofts_m.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
            lin_m.isSolid = True
            lin_m.loftSections.add(profile_by_area(sk_mf0))
            lin_m.loftSections.add(profile_by_area(sk_mf1))
            lin_m.participantBodies = [bm]
            f_ml = lofts_m.add(lin_m)
            f_ml.name = 'm5 45deg flange flare'
            sk_mf0.isLightBulbOn = False
            sk_mf1.isLightBulbOn = False

            sk_mfr = cm.sketches.add(pl_mf1)
            sk_mfr.name = 'sk m5 flange rim'
            add_poly(sk_mfr, _rect_xz(xc - m5_fw / 2.0, xc + m5_fw / 2.0,
                                      z_m5_btn - m5_fh / 2.0, z_m5_btn + m5_fh / 2.0, m5_y_fl_mid))
            extrude(cm, profile_by_area(sk_mfr), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % abs(m5_y_fl_in - m5_y_fl_mid), (0, 1, 0), participants=[bm], name='m5 flange rim')
            sk_mfr.isLightBulbOn = False

            pl_mn = offset_y_plane(cm, '%f mm' % m5_y_fl_in, name='pl m5 nose')
            sk_mn = cm.sketches.add(pl_mn)
            sk_mn.name = 'sk m5 actuator nose'
            add_poly(sk_mn, _rect_xz(xc - 4.80, xc + 4.80,
                                     z_m5_btn - 1.25, z_m5_btn + 1.25, m5_y_fl_in))
            extrude(cm, profile_by_area(sk_mn), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % abs(m5_y_nose_in - m5_y_fl_in), (0, 1, 0), participants=[bm], name='m5 actuator nose')
            sk_mn.isLightBulbOn = False

            # Skyward-open flex-relief grooves inside ±9.30 mm flange ears (cut from Y = -17.15 -> -18.25 mm, 0-deg overhang!)
            for sx_m in [-1.0, 1.0]:
                sk_mfx = cm.sketches.add(pl_mn)
                sk_mfx.name = 'sk m5 snap flex'
                add_poly(sk_mfx, _rect_xz(xc + sx_m * 7.85 - 0.42, xc + sx_m * 7.85 + 0.42,
                                          z_m5_btn - 5.40, z_m5_btn + 5.40, m5_y_fl_in))
                extrude(cm, profile_by_area(sk_mfx), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '1.05 mm', (0, -1, 0), participants=[bm], name='m5 snap flex groove')
                sk_mfx.isLightBulbOn = False

            m5_tip_edges = [
                e for e in bm.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
                and abs(e.startVertex.geometry.y / MM - y_m5_tip) < 0.1
                and abs(e.endVertex.geometry.y / MM - y_m5_tip) < 0.1
            ]
            _add_chamfer(cm, m5_tip_edges, '%f mm' % d_cham, '%s tip bed chamfer' % cname)

            m5_nose_edges = [
                e for e in bm.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
                and abs(e.startVertex.geometry.y / MM - m5_y_nose_in) < 0.1
                and abs(e.endVertex.geometry.y / MM - m5_y_nose_in) < 0.1
            ]
            _add_chamfer(cm, m5_nose_edges, '0.30 mm', '%s nose chamfer' % cname)

        # ==============================================================
        # 6. AIR-GAPPED, SNAP-CAPTIVE SIDE POWER & SIDE PROGRAM BUTTONS
        #    - Trimmed inner noses (|X| = 12.75 mm -> +0.75 mm air gap to StickS3, +0.55 mm outside ±12.20 mm rails!)
        #    - Skyward-open flex-relief grooves inside ±4.40 mm flange ears for smooth snap-in retention!
        # ==============================================================
        for (
            cname, sx, y_col, z_col, _col_wy, _col_hz, _col_r,
            _bore_wy, _bore_hz, _bore_r, _pkt_wy, _pkt_hz,
            sh_wy, sh_hz, sh_r, fl_wy, fl_hz, fl_r,
            nose_y, nose_wy, nose_hz,
        ) in side_btn_specs:
            occ_s = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cs = occ_s.component
            cs.name = cname

            x_tip_s = sx * x_tip_abs             # ±19.25
            x_sh_in = sx * 15.35                 # 3.90 mm guided shaft
            x_fl_mid = sx * 14.25                # 1.10 mm 45-deg flange flare
            x_fl_in = sx * 14.10                 # 1.34 mm outside |X| = 12.76 mm snap rib -> 1.25 mm free stroke!
            x_nose_in = sx * 12.75               # 1.35 mm proud of flange, +0.75 mm zero-preload air gap!

            pl_st = offset_plane(cs, cs.yZConstructionPlane, '%f mm' % x_tip_s, name='pl side tip')
            sk_st = cs.sketches.add(pl_st)
            sk_st.name = 'sk side shaft'
            _add_rounded_rect_yz(sk_st, x_tip_s, y_col, z_col, sh_wy, sh_hz, sh_r)
            f_sh = extrude(cs, profile_by_area(sk_st), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                           '%f mm' % abs(x_tip_s - x_sh_in), (-sx, 0, 0), name='side shaft')
            bs = f_sh.bodies.item(0)
            bs.name = cname
            sk_st.isLightBulbOn = False

            pl_f0 = offset_plane(cs, cs.yZConstructionPlane, '%f mm' % x_sh_in, name='pl side flare0')
            sk_f0 = cs.sketches.add(pl_f0)
            sk_f0.name = 'sk side flare0'
            p_f0 = _add_rounded_rect_yz(sk_f0, x_sh_in, y_col, z_col, sh_wy, sh_hz, sh_r)

            pl_f1 = offset_plane(cs, cs.yZConstructionPlane, '%f mm' % x_fl_mid, name='pl side flare1')
            sk_f1 = cs.sketches.add(pl_f1)
            sk_f1.name = 'sk side flare1'
            p_f1 = _add_rounded_rect_yz(sk_f1, x_fl_mid, y_col, z_col, fl_wy, fl_hz, fl_r)

            lofts_s = cs.features.loftFeatures
            lin_s = lofts_s.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
            lin_s.isSolid = True
            lin_s.loftSections.add(p_f0)
            lin_s.loftSections.add(p_f1)
            lin_s.participantBodies = [bs]
            f_lf = lofts_s.add(lin_s)
            f_lf.name = 'side 45deg flange flare'
            sk_f0.isLightBulbOn = False
            sk_f1.isLightBulbOn = False

            sk_fr = cs.sketches.add(pl_f1)
            sk_fr.name = 'sk side flange rim'
            _add_rounded_rect_yz(sk_fr, x_fl_mid, y_col, z_col, fl_wy, fl_hz, fl_r)
            extrude(cs, profile_by_area(sk_fr), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % abs(x_fl_mid - x_fl_in), (-sx, 0, 0), participants=[bs],
                    name='side flange rim')
            sk_fr.isLightBulbOn = False

            pl_ns = offset_plane(cs, cs.yZConstructionPlane, '%f mm' % x_fl_in, name='pl side nose')
            sk_ns = cs.sketches.add(pl_ns)
            sk_ns.name = 'sk side nose'
            _add_rounded_rect_yz(sk_ns, x_fl_in, nose_y, z_col, nose_wy, nose_hz, 0.55)
            extrude(cs, profile_by_area(sk_ns), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % abs(x_fl_in - x_nose_in), (-sx, 0, 0), participants=[bs],
                    name='side actuator nose')
            sk_ns.isLightBulbOn = False

            # Skyward-open flex-relief grooves inside ±4.40 mm flange ears (0-deg overhang when printed tip-down!)
            for sy_s in [-1.0, 1.0]:
                sk_sfx = cs.sketches.add(pl_ns)
                sk_sfx.name = 'sk side snap flex'
                yc_g = y_col + sy_s * 3.35
                add_poly(sk_sfx, [
                    (x_fl_in, yc_g - 0.35, z_col - fl_hz / 2.0 + 1.90),
                    (x_fl_in, yc_g + 0.35, z_col - fl_hz / 2.0 + 1.90),
                    (x_fl_in, yc_g + 0.35, z_col + fl_hz / 2.0 - 1.90),
                    (x_fl_in, yc_g - 0.35, z_col + fl_hz / 2.0 - 1.90),
                ])
                extrude(cs, profile_by_area(sk_sfx), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '0.95 mm', (sx, 0, 0), participants=[bs], name='side snap flex groove')
                sk_sfx.isLightBulbOn = False

            nose_tip_edges = [
                e for e in bs.edges
                if abs(e.startVertex.geometry.x / MM - x_nose_in) < 0.05
                and abs(e.endVertex.geometry.x / MM - x_nose_in) < 0.05
            ]
            _add_chamfer(cs, nose_tip_edges, '0.25 mm', '%s nose chamfer' % cname)

        design.activateRootComponent()

    group_since(start, '27 v20 integrated petg final')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
