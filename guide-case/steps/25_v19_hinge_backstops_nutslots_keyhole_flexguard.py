# Step 25 (v19): Physical v18 Print Test Fixes — Coaxial -X Hinge Screw-Access Tunnel, Solid-Floored -Y Front
#                Hook-Piece Hex Nut Slots, Internal Joystick HAT / StickS3 Rear Backstops (Zero False Blue Clicks),
#                Keyhole Slide-and-Grip Joystick Retaining Flange + Tapered Post Socket, & Closer-Top Flexible-Bottom
#                Mitten-Contoured Hand Guard (ALL 12 STLs + 16 mm Hinge Test Coupon print with Supports: None!):
#   1. Front Shell Top Hook-Piece Nut Slots (Z_top raised +5.5 mm -> 93.50 mm on both shells):
#      - Replaces flat Z = 77.2 mm upper cavity bridge with a full 45-deg self-supporting pyramid ceiling (zero mid-air bridge).
#      - Above that solid PETG floor, cuts two short (~9 mm deep) horizontal -Y front-entry 5.68 mm hex nut slots
#        (Z = 85.60..90.10 mm) with 3.60 x 0.35 mm ceiling bridge-sag relief channels + closed 120-deg hex V-stops.
#   2. Coaxial -X Bottom-Hinge Screw & Hex-Key Access Tunnel on Back Shell:
#      - Cuts a Ø 6.80 mm 45-deg teardrop tunnel (X = -24.0 -> -4.0 mm along Y = +12.10, Z = -56.00 mm) so the
#        M3 x 25 mm bolt + 2.5 mm hex key slide straight in from -X while leaving 0.60 mm (3 layers) on Z = -60.0 bed.
#   3. Internal Rear Backstops on Back Shell (Eliminates False Blue/Red Clicks When Pressing Joystick or Front M5):
#      - Adds 45-deg self-supporting Y = +0.35 mm rear bearing arches behind Joystick HAT (Z = 54.5..76.6 mm,
#        |X| = 2.0..13.8 mm) plus Y = +11.10 mm lower Dual-Button white-housing stops (Z = 5.5..17.6 mm), locking
#        StickS3 + Joystick HAT forward so thumb presses transfer zero force to the Blue/Red back buttons.
#   4. Keyhole Slide-and-Grip Joystick Retaining Clip + Solid 360-deg Ø 9.00 mm Cap Head & Tapered Shaft Socket:
#      - Replaces the loose 9.0 x 6.5 mm bayonet oval in Joystick Retaining Clip with a Ø 9.50 mm push-through entry
#        circle (-7.80 mm Z offset) -> 5.72 mm spring-jaw snap throat -> Ø 6.24 mm centered grip socket flanked by
#        two enclosed 1.30 mm internal PETG flexure-relief slots (self-locked inside Ø 36.10 mm pocket once HAT is in).
#      - Gives Joystick Cap a full-360-deg Ø 9.00 mm inner retention head (45-deg cup-down print flare) and a
#        self-wedging tapered double-flat shaft socket (4.58 x 3.58 mm mouth -> 4.36 x 3.38 mm base over 3.30 mm).
#   5. Closer-Top (~18 mm thumb-web gap), Closer & Flexible-Bottom (35 mm gap, 4.6 mm PETG leaf spring) Hand Guard.
#
# Way back to v18: open guide-case/versions/case_v18_buttons_nutslots_cord_openguard.f3d.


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


def _vertical_tilted_plane(component, p0_xy, u_xy, n_xy, s_mm, name):
    """Vertical construction plane perpendicular to n_xy passing through p0_xy + s_mm * n_xy."""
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


def _hex_pts_xy(xc, yc, af, z_mm):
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


def _add_side_entry_hex_slot_xy(sketch, xc, yc, af, x_open_left, z_mm):
    """Prusa-style side-entry M3 hex nut trap from -X ending in a closed 120-deg hex V-stop centered at (xc, yc)."""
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
    """Front-entry (-Y) M3 hex nut trap ending in a closed 120-deg hex V-stop centered at (xc, yc)."""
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
    """Keyhole push-through & snap-grip cutout: Ø 2*r_entry entry circle at zc_entry -> 2*half_throat snap waist -> Ø 2*r_grip center grip socket."""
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


def _add_double_flat_xz(sketch, y_mm, z_center, dia, flat_width, flats_on_x=True):
    r = dia / 2.0
    hf = flat_width / 2.0
    d_perp = math.sqrt(max(0.0, r * r - hf * hf))
    pts = sketch.sketchPoints
    arcs = sketch.sketchCurves.sketchArcs
    lines = sketch.sketchCurves.sketchLines

    if flats_on_x:
        sp_tr = pts.add(sk_pt(sketch, ( hf, y_mm, z_center + d_perp)))
        sp_tl = pts.add(sk_pt(sketch, (-hf, y_mm, z_center + d_perp)))
        sp_bl = pts.add(sk_pt(sketch, (-hf, y_mm, z_center - d_perp)))
        sp_br = pts.add(sk_pt(sketch, ( hf, y_mm, z_center - d_perp)))
        arcs.addByThreePoints(sp_tr, sk_pt(sketch, (0.0, y_mm, z_center + r)), sp_tl)
        lines.addByTwoPoints(sp_tl, sp_bl)
        arcs.addByThreePoints(sp_bl, sk_pt(sketch, (0.0, y_mm, z_center - r)), sp_br)
        lines.addByTwoPoints(sp_br, sp_tr)
    else:
        sp_tr = pts.add(sk_pt(sketch, ( d_perp, y_mm, z_center + hf)))
        sp_tl = pts.add(sk_pt(sketch, (-d_perp, y_mm, z_center + hf)))
        sp_bl = pts.add(sk_pt(sketch, (-d_perp, y_mm, z_center - hf)))
        sp_br = pts.add(sk_pt(sketch, ( d_perp, y_mm, z_center - hf)))
        lines.addByTwoPoints(sp_tr, sp_tl)
        arcs.addByThreePoints(sp_tl, sk_pt(sketch, (-r, y_mm, z_center)), sp_bl)
        lines.addByTwoPoints(sp_bl, sp_br)
        arcs.addByThreePoints(sp_br, sk_pt(sketch, ( r, y_mm, z_center)), sp_tr)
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
    """Diagonal lay-in U-slot in XY from open seam end p_exit_xy down to semicircular cord seat p_seat_xy."""
    dx = p_exit_xy[0] - p_seat_xy[0]
    dy = p_exit_xy[1] - p_seat_xy[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L          # unit vector from seat toward open exit
    nx, ny = -uy, ux                 # perpendicular unit vector

    # Extend exit 2.0 mm past Y=0 so cut clears split seam cleanly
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


def run(_context: str):
    tl = timeline()

    # Clean wipe of existing geometry (history preserved in versions/case_v17_palm_swell_guard_flat_joy.f3d)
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

    # Update user parameters for v19
    _set_param('cable_pocket_h', '55 mm', 'Extended +15 mm lower grip (153.5 mm total height) for full palm heel & cord bend room')
    _set_param('usb_exit_d', '4.6 mm', 'Diagonal hinge-bypassing lay-in U-slot & clamping tongue for 3.5 mm flexible USB-C cord')
    _set_param('joy_opening_d', '15.6 mm', 'Tighter snow-blocking front opening giving ±4.20 mm travel w/ Ø 7.2 mm stem & >= +1.7 mm overlap w/ Ø 27.4 mm plate')
    _set_param('joy_retainer_d', '27.4 mm', 'Unbroken 360-deg flat internal joystick glide disk diameter w/ keyhole snap-grip socket')
    _set_param('palm_swell_y', '40.8 mm', 'Lower-front (-Y) palm-heel swell depth filling right-hand palm hollow')
    _set_param('guard_clear_top', '18 mm', 'Tucked-in top thumb-web radial clearance inside contoured open-bottom hand guard')
    _set_param('guard_clear_depth', '35 mm', 'Closer lower mitten radial clearance behind palm swell w/ 4.6 mm flexible PETG leaf paddle')
    _set_param('guard_leaf_t', '4.6 mm', 'Flexible PETG leaf-spring lower paddle radial wall thickness')
    _set_param('guard_width_top', '12.6 mm', 'Hand Guard width across back-of-hand at top bridge arm')
    _set_param('guard_width_bot', '24.6 mm', 'Flared Hand Guard paddle width across back-of-hand at lower end')
    _set_param('guard_angle_deg', '25 mm', 'Back-of-hand diagonal angle (deg stored as numeric user param) from +X toward -Y')
    _set_param('back_plunger_gap', '4 mm', '+1.5 mm deeper back-button depression space (in_yb = 16.6 mm)')
    _set_param('plunger_clr', '0.3 mm', 'Per-side anti-rocking plunger clearance')
    _set_param('hinge_pin_d', '3.45 mm', 'Teardrop-peaked horizontal M3 hinge pin bore for M3x25 mm stainless bolt')
    _set_param('latch_hole_d', '3.5 mm', 'PETG-compensated M3 clearance hole for top-mounted PATIKIL 1.5 in latch')
    _set_param('latch_hole_pitch', '13.97 mm', 'Measured catch plate hole center-to-center B=0.55 in (13.97 mm)')
    _set_param('side_pwr_z', '8.5 mm', 'STL-verified M5StickS3 left (-X) Power/Reset button Z center')
    _set_param('side_prog_z', '24 mm', 'STL-verified M5StickS3 right (+X) Program/BtnB button Z center')
    _set_param('side_guard_recess', '0.65 mm', 'Shallow finger-friendly sub-flush recess (~0.75 mm w/ slack, down from 2.2 mm) inside guard collar')
    _set_param('joy_sock_d', '4.58 mm', 'Tapered condom-compensated Joystick Cap entry round diameter (tapers to 4.36 mm at base)')
    _set_param('joy_sock_flat', '3.58 mm', 'Tapered condom-compensated Joystick Cap entry double-flat width (tapers to 3.38 mm at base)')

    start = tl.count
    with StepGuard('25 v19 hinge access backstops nut slots keyhole and flex guard'):
        sw = pv('stick_w')                   # 24.0
        sh = pv('stick_h')                   # 48.0
        sd = pv('stick_d')                   # 15.0
        sd_body = 14.0
        jw = pv('joy_w')                     # 24.0
        jh = pv('joy_h')                     # 28.63
        jd = pv('joy_d')                     # 13.7
        jcz = pv('joy_center_z')             # 15.97 -> z_joy = 63.97
        jsd = pv('joy_shaft_d')              # 4.0
        bw = pv('btn_unit_w')                # 24.0
        bh = pv('btn_unit_h')                # 48.0
        bd = pv('btn_unit_d')                # 8.0
        bch = pv('btn_cap_h')                # 4.0
        bcd = pv('btn_cap_d')                # 11.55
        bp = pv('btn_pitch')                 # 14.0
        b_low_end = pv('btn_low_from_end')   # 23.0
        boz = pv('btn_offset_z')             # 6.0
        sg = pv('stack_gap')                 # 0.6
        cph = pv('cable_pocket_h')           # 55.0
        usb_d = pv('usb_exit_d')             # 4.6
        usb_y = pv('usb_exit_y')             # -9.9
        clr_xy = pv('clr_xy')                # 2.0
        clr_f = pv('clr_front')              # 2.0
        clr_top = pv('clr_top')              # 0.57
        cclr = pv('cradle_clr')              # 0.5
        bpg = pv('back_plunger_gap')         # 4.0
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

        # Derived coordinates
        in_x = sw / 2.0 + clr_xy             # 14.0
        in_x_cab = 9.5                       # 19.0 mm Front lower cable pocket width
        in_xb_cab = 7.5                      # 15.0 mm Back lower cable pocket width
        in_z0 = -cph                         # -55.0 (Front Shell full 55.0 mm USB-C + condom tie-off depth)
        in_z0_back = -45.0                   # -45.0 (Back Shell Grove loop depth; leaves 5.3 mm solid wall above offset hinge!)
        in_z1 = 76.80                        # clears 76.63 mm Joystick HAT top before full 45-deg pyramid roof!
        back_z1 = boz + bh + cclr            # 54.50
        in_yf = -(sd + clr_f)                # -17.0
        in_yf_cab = -13.0
        in_yb = sg + bd + bch + bpg          # 16.60
        in_yb_cab = 9.5

        z_btn_low = boz + b_low_end          # 29.0
        z_btn_high = z_btn_low + bp          # 43.0
        z_pad_low = z_btn_low - poff         # 25.5
        z_pad_high = z_btn_high + poff       # 46.5
        z_joy = sh + jcz                     # 63.97
        z_m5_btn = 10.50

        # Top-mounted PATIKIL 1.5" toggle latch (+5.5 mm taller top plateau Z = 93.50 mm so Front Shell's
        # -Y front-entry hook-piece hex nut slots sit on a 100% solid 45-deg-supported floor with zero mid-air bridge!)
        z_top = 93.50
        y_latch_catch = -11.50
        y_latch_tog1 = 9.40
        y_latch_tog2 = y_latch_tog1 + 14.22  # +23.62
        hex_slot_af = 5.68

        # Offset Horizontal Bottom Hinge (M3 x 25 mm bolt: X = -3.80..+23.40 mm + Back Shell coaxial -X screw tunnel!)
        z_bot_dome = in_z0 - 5.0             # -60.0
        y_hinge = 12.10                      # +12.10 - 4.00 = +8.10 mm > +8.00 mm Grove Cable Keepout!
        z_hinge = z_bot_dome + 4.00          # -56.00 (rests flat on Z = -60.00 mm build plate!)
        r_hinge = 4.00
        r_hclear = 4.70
        xh_f_l0, xh_f_l1 = -3.80, 2.70       # Front left knuckle (6.50 mm wide; head cbore -3.80..-1.80 -> 25 mm shank reaches +23.20!)
        xh_b_0,  xh_b_1  =  3.10, 13.30      # Back center knuckle (10.20 mm wide; 0.40 mm axial clearance/side)
        xh_f_r0, xh_f_r1 = 13.70, 23.40      # Front right knuckle (9.70 mm wide; 4.20 mm hex nut socket +19.20..+23.40!)
        xh_cbore_in = -1.80
        xh_hex_in = 19.20
        usb_exit_x0 = -9.60                  # Diagonal USB-C cord seam exit (X = -9.60, Y = 0.0) -> clear left of xh_f_l0 = -3.80!

        # Open-Bottom Top-Hung Back-of-Hand Guard coordinate frame (25 deg from +X toward -Y, single reinforced Top Socket!)
        g_ang = math.radians(25.0)
        g_u = (math.cos(g_ang), -math.sin(g_ang))   # (+0.906308, -0.422618) outward push/pull axis
        g_n = (math.sin(g_ang),  math.cos(g_ang))   # (+0.422618, +0.906308) normal thickness axis
        g_p0 = (11.50, -14.50)
        g_zc_top = 77.80                            # reinforced top socket Z center (Z = 68.5..87.3 boss, clear below nut slots!)
        g_u_in = 6.50                               # deeper 16.50 mm socket blind end along u
        g_u_sh = 17.50                              # internal snap-locking shoulder along u
        g_u_face = 23.00                            # flush outer boss face along u

        # Remodeled guarded side-button specifications:
        #   - Shallower finger-friendly recess (x_col_rim = 19.90, tip = 19.25 -> ~0.75 mm w/ slack, down from 2.2 mm!)
        #   - Deeper 1.65 mm-proud inner actuator noses (x_fl_in = 13.80, x_nose_in = 12.15) inside x_pkt = 11.95..15.25!
        #   - Power (-X): +68% larger 6.60 x 8.40 mm bed face + front-only 2.30 x 3.10 mm nose at Y = -9.25 (-10.40..-8.10)!
        #   - Program/Menu (+X): 6.60 x 11.40 mm face + front-half 3.50 x 6.80 mm nose at Y = -8.65 (-10.40..-6.90)!
        x_col_rim = 19.90
        x_tip_abs = x_col_rim - s_rec        # 19.25
        side_btn_specs = [
            (
                'Side Power Button', -1.0,
                -8.80, z_pwr,
                9.80, 11.60, 2.40,           # outer raised collar (wy, hz, r)
                7.30,  9.10, 1.40,           # guide bore (0.35 mm/side clearance)
                9.60, 11.40,                 # inner flange pocket (wy, hz)
                6.60,  8.40, 1.10,           # outer push face / bed base (+68% larger bed area -> won't fail!)
                8.80, 10.60, 1.50,           # inner captive flange
                -9.25, 2.30, 3.10,           # front-only nose (Y = -10.40..-8.10, strictly front of hinged 3.8x6.10 flap!)
            ),
            (
                'Side Program Button', 1.0,
                -8.40, z_prog,
                9.80, 14.60, 2.50,           # outer raised collar
                7.30, 12.10, 1.60,           # guide bore
                9.60, 14.40,                 # inner flange pocket
                6.60, 11.40, 1.30,           # outer push face
                8.80, 13.60, 1.70,           # inner captive flange
                -8.65, 3.50, 6.80,           # front-half 1.65 mm-proud nose (Y = -10.40..-6.90, Z = 20.6..27.4 on 8x7 flap!)
            ),
        ]

        # ==============================================================
        # 1. HARDWARE STAND-INS (Grove Cable Keepout at 45.0 mm depth, clearing Z = -56 mm hinge)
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
        prof_shaft = _add_double_flat_xz(sk, -jd, z_joy, jsd, 3.04, flats_on_x=True)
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
                    '45 mm', (0, 0, -1), name='hw USB-C + Grove Keepout')
        f.bodies.item(0).name = 'Grove Cable Keepout'
        sk.isLightBulbOn = False

        # ==============================================================
        # 2. SHELLS: +15 mm EXTENDED GRIP, LOWER-FRONT (-Y/+X) PALM SWELL,
        #    SINGLE TOP GUARD SOCKET, -X SIDE-ENTRY NUT SLOTS, & OFFSET M3x25 HINGE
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
        rail_x = sw / 2.0 + cclr             # 12.5

        # ---- FRONT SHELL ----
        occ_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cf = occ_f.component
        cf.name = 'Front Shell'

        bf = _loft_stations(cf, front_stations, -1.0, 'f', 'front palm loft')
        bf.name = 'Front Shell'

        # Single Reinforced Top 25-deg Diagonal Hand-Guard Socket Boss (NO bottom boss -> smooth lower palm base!):
        #   - Boss thickness in s: s = -8.40 .. +6.40 mm (14.80 mm wide), outer face flush at u = g_u_face (23.00 mm)
        #   - Z = +69.50..+88.00 at u = 23.00, with exact 45-deg -Z support-free ramp to u = 4.00 at Z = +50.50!
        pl_gboss = _vertical_tilted_plane(cf, g_p0, g_u, g_n, -8.40, 'pl f guard boss s0')
        sk_gtb = cf.sketches.add(pl_gboss)
        sk_gtb.name = 'sk f guard top boss'
        add_poly(sk_gtb, [
            _uz_pt(g_p0, g_u, g_n, 4.00,        -8.40, 49.50),
            _uz_pt(g_p0, g_u, g_n, g_u_face,    -8.40, 68.50),
            _uz_pt(g_p0, g_u, g_n, g_u_face,    -8.40, 87.30),
            _uz_pt(g_p0, g_u, g_n, 16.80,       -8.40, z_top),
            _uz_pt(g_p0, g_u, g_n, 4.00,        -8.40, z_top),
        ])
        f_gtb = extrude(cf, profile_by_area(sk_gtb), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '14.80 mm', (g_n[0], g_n[1], 0.0), name='f guard top boss raw')
        gtb_body = f_gtb.bodies.item(0)
        sk_gtb.isLightBulbOn = False

        boss_tools = adsk.core.ObjectCollection.create()
        boss_tools.add(gtb_body)
        cin_gb = cf.features.combineFeatures.createInput(bf, boss_tools)
        cin_gb.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
        cin_gb.isKeepToolBodies = False
        f_cgb = cf.features.combineFeatures.add(cin_gb)
        f_cgb.name = 'f guard top boss join'

        # Cut the Reinforced Top Squeeze-Release Push-Fit Mortise Socket + Pinch-Release Window:
        #   - Socket span in s: s = -6.20 .. +4.20 mm (10.40 mm wide for 10.00 mm tenon -> 0.20 mm/side clearance)
        #   - Entry guide throat (u = 17.50..23.50): Z = zc - 6.20 .. zc + 6.20 (12.40 mm tall)
        #   - Inner snap chamber (u = 6.50..17.50, 16.50 mm deep!): steps ±1.30 mm taller (zc - 7.50 .. zc + 7.50)
        pl_gsock = _vertical_tilted_plane(cf, g_p0, g_u, g_n, -6.20, 'pl f guard sock s0')
        pl_gwin = _vertical_tilted_plane(cf, g_p0, g_u, g_n, 4.00, 'pl f guard win s0')

        sk_gs = cf.sketches.add(pl_gsock)
        sk_gs.name = 'sk f guard top socket'
        add_poly(sk_gs, [
            _uz_pt(g_p0, g_u, g_n, g_u_in,          -6.20, g_zc_top - 7.50),
            _uz_pt(g_p0, g_u, g_n, g_u_sh,          -6.20, g_zc_top - 7.50),
            _uz_pt(g_p0, g_u, g_n, g_u_sh,          -6.20, g_zc_top - 6.20),
            _uz_pt(g_p0, g_u, g_n, g_u_face + 1.0,  -6.20, g_zc_top - 6.20),
            _uz_pt(g_p0, g_u, g_n, g_u_face + 1.0,  -6.20, g_zc_top + 6.20),
            _uz_pt(g_p0, g_u, g_n, g_u_sh,          -6.20, g_zc_top + 6.20),
            _uz_pt(g_p0, g_u, g_n, g_u_sh - 1.30,   -6.20, g_zc_top + 7.50),
            _uz_pt(g_p0, g_u, g_n, g_u_in,          -6.20, g_zc_top + 7.50),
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

        # Stepped Front Cavity + local lower -X cable-escape bay (X = -12.60..+9.50 below Z = -38.0 mm w/ 45-deg roof!)
        z_f_shelf = -cclr                    # -0.5
        pl_fcab = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % in_z0, name='pl front cab cav')
        sk = cf.sketches.add(pl_fcab)
        sk.name = 'sk front cable cavity'
        add_poly(sk, _rect_xy(-in_x_cab, in_x_cab, in_yf_cab, 0.0, in_z0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (0.5 - in_z0), (0, 0, 1), participants=[bf], name='front cable cavity')
        sk.isLightBulbOn = False

        # Lower -X cable-escape bay (Z = -55.0..-41.0 at X = -12.60..+9.50, lofting at 45 deg to X = -9.50 at Z = -37.9
        # so the entire diagonal bottom USB-C slot opens directly into the lower cable pocket with ZERO ceiling bridge
        # while keeping >= 1.8 mm solid wall behind f seam groove low left above Z = -35.50!)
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

        # Full 45-deg self-supporting pyramid ceiling over Front Shell's upper electronics cavity (Z = 76.7 -> 90.4 mm,
        # closing to a 0.4 x 3.3 mm hairline ridge so there is ZERO flat mid-air ceiling bridge anywhere in Front Shell,
        # and leaving >= 1.75 mm of solid PETG floor beneath both -Y front-entry hook-piece hex nut slots at Z = 85.60!)
        f_pyr_h = 13.70
        _loft_rect_cut(
            cf, bf,
            in_z1 - 0.10, (-in_x, in_x, in_yf, 0.0),
            in_z1 - 0.10 + f_pyr_h, (-in_x + f_pyr_h, in_x - f_pyr_h, in_yf + f_pyr_h, 0.0),
            'front cavity full 45deg pyramid ceiling',
        )

        # Diagonal Hinge-Bypassing 4.6 mm USB-C Cord Lay-In U-Slot through flat bottom dome:
        #   - Semicircular cord seat at (X = 0.0, Y = -9.9) directly under StickS3 USB-C port
        #   - Exits diagonally to (X = -9.60, Y = 0.00) -> completely LEFT (-X) of the X = -3.80..+23.40 hinge!
        pl_fusb = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (in_z0 + 1.0), name='pl front usb slot')
        sk = cf.sketches.add(pl_fusb)
        sk.name = 'sk front usb diag slot'
        prof_uslot = _add_angled_u_slot_xy(sk, in_z0 + 1.0, usb_d / 2.0, (0.0, usb_y), (usb_exit_x0, 0.0))
        extrude(cf, prof_uslot, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, -1), participants=[bf], name='front usb diag u-slot')
        sk.isLightBulbOn = False

        # Dead-Flat Ø 36.10 mm (R = 18.05 mm) XZ Bearing Pocket + Lower Anti-Rotation Keyway + 45-deg +Z Roof
        # (R = 18.05 gives ±4.35 mm flange travel -> clears full ±4.20 mm test slide while keeping 4.35 + 2.80 = 7.15 < 7.80 mm
        # keyhole exit spacing once Joystick HAT is installed, AND leaves >= 1.40 mm solid floor below Z = 85.60 nut slots!)
        y_jpkt_front = -18.95
        y_jpkt_back = -16.30
        r_jpkt = 18.05
        hw_jkey = 10.90
        z_jkey_bot = 35.20

        pl_jp0 = offset_y_plane(cf, '%f mm' % y_jpkt_front, name='pl f joy pkt front')
        sk_jp0 = cf.sketches.add(pl_jp0)
        sk_jp0.name = 'sk f joy pkt front'
        prof_jp0 = _add_keyhole_pocket_xz(sk_jp0, y_jpkt_front, z_joy, r_jpkt, hw_jkey, z_jkey_bot, top_shift_z=0.0)

        pl_jp1 = offset_y_plane(cf, '%f mm' % y_jpkt_back, name='pl f joy pkt back')
        sk_jp1 = cf.sketches.add(pl_jp1)
        sk_jp1.name = 'sk f joy pkt back'
        prof_jp1 = _add_keyhole_pocket_xz(sk_jp1, y_jpkt_back, z_joy, r_jpkt, hw_jkey, z_jkey_bot, top_shift_z=2.65)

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

        # Tighter Ø 15.60 mm snow-blocking joystick opening + 0.50 mm x 45-deg inner & outer anti-snag chamfers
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

        # Remodeled Front M5 Button (Button A, X = 0, Z = 10.50 mm):
        #   - 45-deg lofted inner flange pocket (Y = -16.80 -> -21.20 mm) giving full inward click travel + zero preload
        #   - Looser 0.60 mm/side guide tunnel (13.00 mm X x 8.80 mm Z w/ 45-deg +Z corner crown -> 1.20 mm clear air
        #     above the 11.80 x 7.00 mm shaft so zero horizontal bridge sag can ever rub!)
        pl_m5p0 = offset_y_plane(cf, '-16.80 mm', name='pl f m5 pkt in')
        sk_m5p0 = cf.sketches.add(pl_m5p0)
        sk_m5p0.name = 'sk f m5 pkt in'
        add_poly(sk_m5p0, _rect_xz(-10.10, 10.10, z_m5_btn - 7.70, z_m5_btn + 7.70, -16.80))

        pl_m5p1 = offset_y_plane(cf, '-17.60 mm', name='pl f m5 pkt mid')
        sk_m5p1 = cf.sketches.add(pl_m5p1)
        sk_m5p1.name = 'sk f m5 pkt mid'
        add_poly(sk_m5p1, _rect_xz(-10.10, 10.10, z_m5_btn - 7.70, z_m5_btn + 7.70, -17.60))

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
        # 13.00 mm wide (0.60 mm/side around 11.80 mm shaft), floor at z_m5_btn - 4.10 (0.60 mm below 7.00 mm shaft),
        # and 45-deg chamfered +Z roof starting at z_m5_btn + 3.60 (above 3.50 shaft top!) peaking at +5.80!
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

        # Front X-rails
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

        # Front edge Y-datum ribs along M5StickS3 (X = ±10.50..±14.00, leaving X = -10.50..+10.50 wide open for M5 flange!)
        y_datum = -(sd_body + cclr)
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

        # Remodeled guarded side-button collars + wider finger bores + deeper inner captive pockets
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

            x_bore_start = sx * 14.80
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

            x_pkt_in = sx * 11.95
            x_pkt_out = sx * 15.25
            pkt_dx = abs(x_pkt_out - x_pkt_in)
            y_pk0 = y_col - pkt_wy / 2.0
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

        # Offset Bottom Horizontal Captive M3x25 Hinge on Front Shell (X = -3.80..+23.40 mm, ZERO supports!):
        #   - Left knuckle: X = -3.80..+2.70 mm (leaves X = -16.50..-3.80 open for USB-C cord removal!)
        #   - Right knuckle: X = +13.70..+23.40 mm (y_root = -6.00 mm so it anchors deeply into Front Shell's +X base!)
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

        # Top-mounted PATIKIL 1.5" catch ("hook piece") holes + TWO SHORT (-Y) FRONT-ENTRY CLOSED-HEX NUT SLOTS:
        #   - Sits on a 100% solid 45-deg-supported PETG floor (Z = 85.60..90.10 mm -> 4.50 mm tall, zero mid-air hex bridge!)
        #   - 3.60 mm-wide x 0.35 mm-tall recessed ceiling bridge-sag relief channel (Z = 90.10..90.45 mm)
        #   - 0.20 mm sacrificial hole diaphragm (Z = 90.45..90.65 mm) + 2.85 mm solid top deck + Ø 3.70 x 1.60 mm tip dimple!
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

        # ---- BACK SHELL (-X side-entry top-latch nut slots + offset M3x25 hinge + diagonal cord keeper tongue) ----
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

        # Flush lower-back wrist-strap lug (Z = -60.0..-51.5 mm, Y = +14.0..+29.0 mm, ZERO overhang)
        pl_bt = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_bot_dome, name='pl back base')
        sk = cb.sketches.add(pl_bt)
        sk.name = 'sk wrist strap lug'
        add_poly(sk, _rect_xy(-9.0, 9.0, 14.0, 29.0, z_bot_dome))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '8.5 mm', (0, 0, 1), participants=[bb], name='wrist strap lug')
        sk.isLightBulbOn = False

        pl_ss = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % (z_bot_dome - 1.0), name='pl strap slot')
        sk = cb.sketches.add(pl_ss)
        sk.name = 'sk strap slot'
        add_poly(sk, _rect_xy(-5.0, 5.0, 20.0, 25.0, z_bot_dome - 1.0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '9.5 mm', (0, 0, 1), participants=[bb], name='wrist strap slot')
        sk.isLightBulbOn = False

        lug_outer_edges = [
            e for e in bb.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
            and abs(e.startVertex.geometry.x / MM - e.endVertex.geometry.x / MM) < 0.05
            and abs(e.startVertex.geometry.y / MM - e.endVertex.geometry.y / MM) < 0.05
            and abs(abs(e.startVertex.geometry.x / MM) - 9.0) < 0.1
            and abs(e.startVertex.geometry.y / MM - 29.0) < 0.1
        ]
        _add_fillet(cb, lug_outer_edges, '2.5 mm', 'wrist strap lug outer fillet')

        # Offset Bottom Horizontal Hinge on Back Shell:
        #   - Left clearance pocket: X = -4.20..+3.10 mm (clears Front's -3.80..+2.70 left knuckle while leaving
        #     Back Shell's X = -16.50..-4.20 mm left base solid for the diagonal USB-C keeper tongue!)
        #   - Right clearance pocket: X = +13.30..+24.50 mm (clears Front's +13.70..+23.40 right knuckle)
        #   - Center knuckle: X = +3.10..+13.30 mm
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

        # Coaxial -X Hinge Screw & Hex-Key Access Tunnel (Ø 6.80 mm 45-deg teardrop from X = -24.0 to -4.0 mm
        # along Y = +12.10, Z = -56.00 mm so M3x25 bolt + 2.5 mm hex key slide straight in from -X while leaving
        # 0.60 mm = 3 solid layers on the Z = -60.0 mm bed and 6.3 mm solid PETG behind the diagonal USB-C tongue!)
        pl_bsa = offset_plane(cb, cb.yZConstructionPlane, '-24.0 mm', name='pl b btm screw access')
        sk_bsa = cb.sketches.add(pl_bsa)
        sk_bsa.name = 'sk b btm screw access'
        _add_teardrop_yz(sk_bsa, -24.0, y_hinge, z_hinge, 6.80)
        extrude(cb, profile_by_area(sk_bsa), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '20.00 mm', (1, 0, 0), participants=[bb], name='b btm screw access tunnel')
        sk_bsa.isLightBulbOn = False

        # Support-free hinge-swing relief bevel FIRST along Back Shell's entire bottom-front edge (Z = -60.0..-55.5 mm),
        # THEN add the flat-bottomed Diagonal USB-C Clamping Keeper Tongue along (0.0, -9.9) <-> (-9.60, 0.0) so
        # Back Shell swings 0..120 deg with 0.0000 mm3 collision while locking the cord at (0.0, -9.9) when closed!
        pl_brf = offset_plane(cb, cb.yZConstructionPlane, '-18.0 mm', name='pl b swing relief')
        sk_brf = cb.sketches.add(pl_brf)
        sk_brf.name = 'sk b swing relief'
        add_poly(sk_brf, [
            (-18.0, -0.50, z_bot_dome - 0.5),
            (-18.0,  2.30, z_bot_dome - 0.5),
            (-18.0, -0.50, z_bot_dome + 4.50),
        ])
        extrude(cb, profile_by_area(sk_brf), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '36.0 mm', (1, 0, 0), participants=[bb], name='b swing relief')
        sk_brf.isLightBulbOn = False

        # Flat-bottomed Diagonal USB-C Keeper Tongue (3.70 mm wide inside 4.60 mm slot = 0.45 mm/side clearance,
        # Z = -60.0..-55.20 mm, running from 2.60 mm behind (0, -9.9) back into Back Shell at Y = +2.60 mm!)
        udx = usb_exit_x0 - 0.0
        udy = 0.0 - usb_y
        uL = math.hypot(udx, udy)
        uux, uuy = udx / uL, udy / uL
        unx, uny = -uuy, uux
        hw_tg = 1.60                         # 3.20 mm wide inside 4.60 mm slot -> 0.70 mm/side swing clearance!
        d_front = 2.60                       # leaves Ø 4.6 mm circular seat open around (0, -9.9) for 3.5 mm cord!
        d_back = uL + 1.80                   # anchors cleanly into Back Shell without sticking past X = -12.2 mm!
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

        # Offset back button paddle holes
        pl_bw = offset_y_plane(cb, '28 mm', name='pl back btn cut')
        hw_cut = pw + 0.8
        hh_cut = ph + 0.8
        for label, zp in [('lower', z_pad_low), ('upper', z_pad_high)]:
            sk = cb.sketches.add(pl_bw)
            sk.name = 'sk back paddle hole %s' % label
            add_poly(sk, _rect_xz(-hw_cut / 2.0, hw_cut / 2.0, zp - hh_cut / 2.0, zp + hh_cut / 2.0, 28.0))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '14 mm', (0, -1, 0), participants=[bb], name='back paddle hole %s' % label)
            sk.isLightBulbOn = False

        # Back X-rails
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

        # Internal Rear Backstops on Back Shell (Eliminates False Blue/Red Clicks From Pressing Joystick or Front M5!):
        #   1. 45-deg self-supporting Joystick HAT rear bearing arches at Y = +0.35 mm (Z = 54.50..76.60 mm,
        #      sitting directly on top of back xrail |X| = 12.5..13.8 mm and ramping inward at exact 45 deg to |X| = 2.0 mm).
        #   2. 45-deg self-supporting lower Dual Button white-housing stop pads at Y = +11.10 mm (Z = 5.50..17.60 mm,
        #      |X| = 5.80..12.60 mm, 4.10 mm in front of the resting Y = +15.20 mm back plungers!).
        pl_bhat = offset_y_plane(cb, '0.35 mm', name='pl b joyhat backstop')
        for sname, sx in [('left', -1.0), ('right', 1.0)]:
            sk_bh = cb.sketches.add(pl_bhat)
            sk_bh.name = 'sk b joyhat backstop %s' % sname
            add_poly(sk_bh, [
                (sx * 13.80, 0.35, 54.40),
                (sx * 12.50, 0.35, 54.40),
                (sx *  2.00, 0.35, 64.90),
                (sx *  2.00, 0.35, 76.60),
                (sx * 13.80, 0.35, 76.60),
            ])
            extrude(cb, profile_by_area(sk_bh), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '11.50 mm', (0, 1, 0), participants=[bb],
                    name='b joyhat backstop %s' % sname)
            sk_bh.isLightBulbOn = False

        for sname, x0_p, dir_x in [('left', -12.60, (1, 0, 0)), ('right', 12.60, (-1, 0, 0))]:
            pl_bdst = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % x0_p, name='pl b dbtn stop %s' % sname)
            sk_bd = cb.sketches.add(pl_bdst)
            sk_bd.name = 'sk b dbtn housing stop %s' % sname
            add_poly(sk_bd, [
                (x0_p, in_yb + 0.20, 5.50),
                (x0_p, 11.10,        5.50 + (in_yb + 0.20 - 11.10)),
                (x0_p, 11.10,        17.60),
                (x0_p, in_yb + 0.20, 17.60),
            ])
            extrude(cb, profile_by_area(sk_bd), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '6.80 mm', dir_x, participants=[bb],
                    name='b dbtn housing stop %s' % sname)
            sk_bd.isLightBulbOn = False

        # Top-mounted PATIKIL 1.5" toggle lever holes on Back Shell (+5.5 mm shifted to match z_top = 93.50 mm):
        #   - 2 separate snug 5.68 mm-wide -X side-entry hex nut slots (Z = 84.50..89.50 mm -> 5.00 mm tall)
        #   - 3.60 x 0.35 mm center ceiling bridge-sag relief recess (Z = 89.50..89.85 mm) + 0.20 mm diaphragm!
        z_bslot_bot = 84.50
        z_bslot_top = 89.50
        z_bsag_top = 89.85
        z_bhole_bot = 90.05
        hex_slot_af_v18 = hex_slot_af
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
            _add_side_entry_hex_slot_xy(sk, 0.0, yh, hex_slot_af_v18, -22.0, z_bslot_bot)
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_bslot_top - z_bslot_bot), (0, 0, 1), participants=[bb],
                    name='b side nut slot %d' % idx)
            sk.isLightBulbOn = False

            # Center 3.60 mm-wide x 0.35 mm-tall ceiling sag-relief channel so mid-span PETG bridge droop
            # hangs harmlessly above Z = 84.00 mm while the outer 1.04 mm/side lands clamp the nut dead-flat!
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
        # 2B. CLOSER-TOP (~18 mm), CLOSER & FLEXIBLE-BOTTOM (35 mm, 4.6 mm PETG LEAF SPRING) HAND GUARD
        #     - Pulls top curve way in (u_in = 41.0 mm at Z = +59 mm -> ~18 mm thumb-web gap, no sticking-out elbow!)
        #     - Sweeps smoothly down back of mitten to 35.0 mm lower palm gap (u_in = 63.0 mm at Z = -22 mm)
        #     - Tapers radial wall from sturdy root down to 4.60 mm flexible PETG leaf spring + 12.6 -> 24.6 mm width flare!
        #     - Coplanar s = -6.00 mm flat side -> prints 100% flat on MK4 bed with Supports: None!
        # ==============================================================
        occ_hg = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        chg = occ_hg.component
        chg.name = 'Hand Guard'

        s_bed = -6.00
        pl_hg = _vertical_tilted_plane(chg, g_p0, g_u, g_n, s_bed, 'pl hg flat bed')

        u_bow0 = g_u_face + 0.20             # 23.20
        u_palm_proj = 28.00                  # effective palm-swell projection on 25-deg diagonal
        u_in_top = g_u_face + g_clr_top      # 23.0 + 18.0 = 41.00 mm (hugs top of mitten!)
        u_in_bow = u_palm_proj + g_clr       # 28.0 + 35.0 = 63.00 mm (35.0 mm clear lower gap!)
        u_out_bow = u_in_bow + g_leaf_t      # 63.0 + 4.6  = 67.60 mm (4.60 mm flexible PETG leaf spring!)
        r_tip = g_leaf_t / 2.0               # 2.30 mm semicircular rounded lower tip
        z_tip_c = -22.00                     # rounded lower tip reaches Z = -24.30 mm, open below!
        z_sh_in = g_zc_top - 9.00            # 68.80
        z_out_top = g_zc_top + 9.00          # 86.80 (tucked cleanly below Z = 93.50 top latch deck!)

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

        # Smooth +s paddle-width flare: 12.60 mm wide at the top arm (s = -6.00..+6.60 above Z = +54.0 mm),
        # flaring smoothly across the back of the right hand to 24.60 mm wide at the bottom (s = -6.00..+18.60
        # below Z = -17.0 mm), while keeping s = -6.00 mm 100% flat on the MK4 bed (0-deg overhang, Supports: None!).
        u_taper0 = 20.00
        s_top_up = s_bed + g_w_top           # +6.60
        s_top_lo = s_bed + g_w_bot           # +18.60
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

        # Reinforced Top Split-Fork Squeeze-Release Snap Tenon (s = -6.00..+4.00 -> 10.00 mm thick, 16.0 mm deep!)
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
        # 3A. ZERO-SUPPORT CUP-DOWN JOYSTICK CAP (SOLID 360-DEG Ø 9.00 mm HEAD + TAPERED CONDOM-GRIP SOCKET)
        #     & KEYHOLE SLIDE-AND-SNAP SPRING-JAW RETAINING FLANGE (Joystick Retaining Clip)
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        y_neck_base = -14.15
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk joy cap v19 cup-down revolve'
        # Full 360-deg solid Ø 9.00 mm (R = 4.50 mm) inner retention head (45-deg support-free cup-down flare
        # from Ø 6.20 mm neck groove, stepping down to Ø 7.50 mm < 8.15 mm HAT opening at the innermost tip!).
        rev_pts = [
            (0.0, y_neck_base, z_joy + 0.00),
            (0.0, y_neck_base, z_joy + 3.45),
            (0.0, -14.45,      z_joy + 3.75),
            (0.0, -14.95,      z_joy + 3.75),
            (0.0, -15.70,      z_joy + 4.50),
            (0.0, -16.10,      z_joy + 4.50),
            (0.0, -17.00,      z_joy + 3.10),
            (0.0, -18.70,      z_joy + 3.10),
            (0.0, -18.70,      z_joy + 4.20),
            (0.0, -19.30,      z_joy + 3.60),
            (0.0, -23.30,      z_joy + 3.60),
            (0.0, -27.70,      z_joy + 8.00),
            (0.0, -29.50,      z_joy + 8.00),
            (0.0, -29.50,      z_joy + 6.20),
            (0.0, -28.10,      z_joy + 4.80),
            (0.0, -28.10,      z_joy + 0.00),
        ]
        rev_lines = add_poly(sk_rev, rev_pts)
        axis_line = rev_lines[-1]
        revs = cjc.features.revolveFeatures
        rin = revs.createInput(profile_by_area(sk_rev), axis_line,
                               adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin.setAngleExtent(False, vi('360 deg'))
        f_rev = revs.add(rin)
        f_rev.name = 'joy cap v19 revolve'
        bjc = f_rev.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk_rev.isLightBulbOn = False

        # Self-wedging tapered double-flat shaft socket: 4.58 x 3.58 mm mouth -> 4.36 x 3.38 mm base over 3.30 mm!
        y_sock_bot = y_neck_base - 3.30
        pl_js0 = offset_y_plane(cjc, '%f mm' % y_neck_base, name='pl joy v19 sock mouth')
        sk_js0 = cjc.sketches.add(pl_js0)
        sk_js0.name = 'sk joy v19 sock mouth'
        prof_df0 = _add_double_flat_xz(sk_js0, y_neck_base, z_joy, pv('joy_sock_d'), pv('joy_sock_flat'), flats_on_x=True)

        pl_js1 = offset_y_plane(cjc, '%f mm' % y_sock_bot, name='pl joy v19 sock base')
        sk_js1 = cjc.sketches.add(pl_js1)
        sk_js1.name = 'sk joy v19 sock base'
        prof_df1 = _add_double_flat_xz(sk_js1, y_sock_bot, z_joy, pv('joy_sock_d') - 0.22, pv('joy_sock_flat') - 0.20, flats_on_x=True)

        lofts_js = cjc.features.loftFeatures
        lin_js = lofts_js.createInput(adsk.fusion.FeatureOperations.CutFeatureOperation)
        lin_js.isSolid = True
        lin_js.loftSections.add(prof_df0)
        lin_js.loftSections.add(prof_df1)
        lin_js.participantBodies = [bjc]
        f_js = lofts_js.add(lin_js)
        f_js.name = 'joy v19 tapered double-flat socket'
        sk_js0.isLightBulbOn = False
        sk_js1.isLightBulbOn = False

        sock_rim_edges = [
            e for e in bjc.edges
            if abs(e.startVertex.geometry.y / MM - y_neck_base) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_neck_base) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM,
                           e.startVertex.geometry.z / MM - z_joy) < 2.8
        ]
        _add_chamfer(cjc, sock_rim_edges, '0.25 mm', 'joy v19 socket entry chamfer')

        # Unbroken 360-deg Ø 27.40 x 1.60 mm Flat Glide Plate + Keyhole Slide-and-Snap Spring-Jaw Grip Socket!
        occ_rc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        crc = occ_rc.component
        crc.name = 'Joystick Retaining Clip'

        y_clip0 = -18.65
        clip_t = 1.60
        r_disk = jrd / 2.0
        hw_tail = 6.00
        z_tail_bot = z_joy - 23.30

        pl_rc = offset_y_plane(crc, '%f mm' % y_clip0, name='pl joy retaining plate')
        sk_rc = crc.sketches.add(pl_rc)
        sk_rc.name = 'sk joy retaining plate outer'
        prof_rc = _add_keyhole_pocket_xz(sk_rc, y_clip0, z_joy, r_disk, hw_tail, z_tail_bot)
        f_rc = extrude(crc, prof_rc, adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                       '%f mm' % clip_t, (0, 1, 0), name='joy retaining plate extrude')
        brc = f_rc.bodies.item(0)
        brc.name = 'Joystick Retaining Clip'
        sk_rc.isLightBulbOn = False

        # Keyhole push-through & snap-grip bore: Ø 9.50 mm entry at z_joy - 7.80 -> 5.72 mm snap throat -> Ø 6.24 mm grip socket
        sk_rcb = crc.sketches.add(pl_rc)
        sk_rcb.name = 'sk joy retaining keyhole snap bore'
        prof_rcb = _add_keyhole_snap_bore_xz(sk_rcb, y_clip0, z_joy, 3.12, z_joy - 7.80, 4.75, 2.86)
        extrude(crc, prof_rcb, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (clip_t + 0.4), (0, 1, 0), participants=[brc],
                name='joy retaining keyhole snap bore')
        sk_rcb.isLightBulbOn = False

        # Enclosed internal PETG spring-jaw flexure-relief slots (|X| = 5.15..6.45 mm, Z = z_joy - 6.80 .. z_joy + 2.00 mm)
        for sname, xc_flex in [('left', -5.80), ('right', 5.80)]:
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
                if abs(rm - r_disk) < 0.25 or zm < z_joy - 13.0 or abs(abs(xm) - hw_tail) < 0.15:
                    rc_glide_edges.append(e)
        _add_chamfer(crc, rc_glide_edges, '0.35 mm', 'joy retaining plate glide chamfer')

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
        # 4. BACK BUTTON PLUNGERS (unchanged)
        # ==============================================================
        y_flange0 = 15.2
        flange_t = 1.2
        flange_w = 24.0
        y_pad0 = y_flange0 + flange_t
        y_tip = back_outer_y_btn + p_prot
        pad_len = y_tip - y_pad0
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
        # 5. REMODELED FRONT M5 BUTTON (BUTTON A):
        #    - Prints flat outer-tip DOWN (82.6 mm2 bed contact, Supports: None!)
        #    - Free-gliding 11.80 x 7.00 mm shaft (0.60 mm/side tunnel clearance + 1.20 mm roof headroom)
        #    - 45-deg self-supporting flange flare (11.8x7.0 -> 18.6x13.8 mm, Y = -20.80..-17.40 -> -17.10 mm)
        #    - Dedicated 9.60 x 2.50 x 1.95 mm centered inner actuator nose (Y = -17.10 -> -15.15 mm) directly
        #      over StickS3's 11.6 x 2.0 mm Button A bar (Y = -14.92 mm) so flange NEVER hits screen glass!
        # ==============================================================
        m5_sw, m5_sh = 11.80, 7.00
        m5_fw, m5_fh = 18.60, 13.80
        m5_y_sh_in = -20.80
        m5_y_fl_mid = -17.40
        m5_y_fl_in = -17.10
        m5_y_nose_in = -15.15                # 0.23 mm zero-preload gap to Y = -14.92 Button A, 1.95 mm proud of flange!

        # Park optional Protruding spare at xc = -42.0 mm (clear outside -X so D-guard renders stay uncluttered!)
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
        # 6. TWO REMODELED CAPTIVE ZERO-SUPPORT SIDE BUTTON PLUNGERS
        #    - 1.65 mm-proud front-targeted actuator noses + ~0.75 mm shallow outer recess!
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
            x_sh_in = sx * 15.05                 # 4.20 mm guided shaft
            x_fl_mid = sx * 13.95                # 1.10 mm 45-deg flange flare
            x_fl_in = sx * 13.80                 # 1.80 mm clear of StickS3 housing wall!
            x_nose_in = sx * 12.15               # 1.65 mm proud of flange, 0.15 mm zero-preload gap at rest!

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

            nose_tip_edges = [
                e for e in bs.edges
                if abs(e.startVertex.geometry.x / MM - x_nose_in) < 0.05
                and abs(e.endVertex.geometry.x / MM - x_nose_in) < 0.05
            ]
            _add_chamfer(cs, nose_tip_edges, '0.25 mm', '%s nose chamfer' % cname)

        design.activateRootComponent()

    group_since(start, '25 v19 hinge access backstops nut slots keyhole and flex guard')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
