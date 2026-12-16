# Step 23 (v17): +15 mm Extended Grip + Lower-Front (-Y/+X) Palm-Heel Swell + Removable Squeeze-Release
#                Push-Fit Ski-Pole D-Guard + Unbroken 360-deg Ø 27.4 mm Flat Joystick Glide Retainer:
#   - Built on v16 (keeps Bottom Horizontal M3x30 Hinge 180 deg opposite Top PATIKIL Latch, 360-deg 6-sided
#     closed 5.66 mm M3 hex sockets, ±X tongue-and-groove seam interlock rails, guarded side buttons, and
#     100% Supports: None across ALL 12 printable STLs!).
#   - Upgrade 1 — +15 mm Extended Lower Grip (133 -> 148 mm total height, Z = -60.0..+88.0 mm):
#       * Grows cable_pocket_h from 40.0 -> 55.0 mm (29.2 mm strain-free room below 25.8 mm USB-C boot for
#         condom neck zip-tie seal), extends lower ±X seam rails by +15 mm, supports the full overhanging palm
#         heel, and places the lower D-guard push-fit socket cleanly below a bulky ski-gloved pinky.
#   - Upgrade 2 — Right-Handed Lower-Front (-Y / +X) Palm-Heel Swell + Sub-Flush Front M5 Button:
#       * Expands Front Shell's lower -Y contour outward by +19..21 mm (to Y = -40.8 mm across Z = -35..+15 mm,
#         gently biased toward +X right palm hollow, meeting Z = -60.0 mm bed at Y = -31.5 mm with <= 27 deg
#         zero-support slope) while keeping Y = 0 split seam rx identical to Back Shell so finger reach around
#         +X to the +Y back triggers is 100% preserved and side-button collars at |X| = 20.60 mm stay crisp.
#       * Lengthens Front M5 Button Flush to Y = -37.20 mm (~1.6 mm sub-flush inside a chamfered recess on the
#         new palm swell) so palm pressure can never trigger Button A accidentally.
#   - Upgrade 3 — Unbroken 360-deg Ø 27.4 mm Anti-Pop-Out Joystick Glide Plate + Dead-Flat Ø 36.6 mm Pocket:
#       * Tightens joy_opening_d to 15.60 mm (R = 7.80 mm, 0.50 mm inner/outer anti-snag chamfers) paired with
#         a Ø 7.20 mm solid stem on Joystick Cap (±4.20 mm full 360-deg radial travel), inside a widened,
#         dead-flat Ø 36.60 mm (R = 18.30 mm) XZ internal bearing pocket at Y = -18.80 mm + 21.60 mm-wide lower
#         anti-rotation keyway and 45-deg self-supporting +Z roof.
#       * Replaces the Ø 19.6 mm open C-clip with an unbroken Ø 27.40 x 1.60 mm circular glide disk + 12.0 mm
#         -Z anti-rotation keyway tail + 90-deg bayonet double-flat lock (>= +1.70 mm continuous 360-deg hole
#         overlap even at extreme 4.20 mm deflection -> disk edge never crosses the hole rim and cannot pop out!).
#   - Upgrade 4 — Removable Squeeze-Release Push-Fit Back-of-Hand Ski-Pole D-Guard (Hand Guard -> hand_guard.stl):
#       * Anchors solely into Front Shell along the 25-deg (+X / -Y) back-of-hand diagonal plane (so Back Shell
#         still swings open 0-120 deg freely without removing the guard, thumb on -Y is 100% unobstructed, and
#         4 fingers wrapping +X -> +Y to the back triggers are 100% unobstructed).
#       * Provides a 127.0 mm tall x 60.0 mm deep clear ski-glove window (Z_inner = -49.0..+78.0 mm, flush with
#         Z = -60.0 mm flat base) and dual split-fork cantilever snap tenons with pinch-release windows; prints
#         100% flat on its 25-deg side plane on the MK4 bed with Supports: None.
#
# Way back to v16: open guide-case/versions/case_v16_bottom_hinge_hex_sockets.f3d.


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
    """Front Shell (Y <= 0) profile sharing exact (-rx, 0) .. (+rx, 0) split seam with Back Shell:
       - When ry > 25 mm (lower palm-heel swell): keeps |X| tucked at Y = -4..-14 mm so both ±X side-button
         collars (|X| = 20.60 mm) sit proud and crisp, while swelling smoothly out to -ry around X = +x_bias.
       - When cheek_y_ratio >= 0.94 (upper thumb bezel): holds wide flat front cheeks across |X| <= 18.8 mm so
         >= 2.8 mm solid front wall backs the entire Ø 36.60 mm internal flat joystick bearing pocket."""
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
    """Convert local guard-plane coordinates (u_mm, s_mm, z_mm) into global (X, Y, Z) mm tuple."""
    return (
        p0_xy[0] + u_mm * u_xy[0] + s_mm * n_xy[0],
        p0_xy[1] + u_mm * u_xy[1] + s_mm * n_xy[1],
        z_mm,
    )


def _add_rounded_rect_yz(sketch, x_mm, yc, zc, wy, hz, r):
    """Closed rounded rectangle on a YZ offset plane at X = x_mm."""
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
    """Horizontal bore along X with a 45-deg peaked +Z teardrop roof for zero-sag FDM printing."""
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
    """Regular 6-sided hexagon in YZ with vertical ±Y walls and 60-deg self-supporting ±Z peaked vertices."""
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
    """Regular 6-sided hexagon in XY with flat walls along X (±af/2) and pointed vertices at ±Y."""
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


def _add_front_knuckle_yz(sketch, x_mm, yh, zh, rh, z_bed):
    """Flat-bottomed Front Shell horizontal hinge knuckle profile in YZ (zero overhang > 45 deg!)."""
    pts = sketch.sketchPoints
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs

    s = rh / math.sqrt(2.0)
    yt = yh + s
    zt = zh - s
    dz_bed = zt - z_bed
    yb_foot = yt - dz_bed

    p0 = pts.add(sk_pt(sketch, (x_mm, -1.50, z_bed)))
    p1 = pts.add(sk_pt(sketch, (x_mm, yb_foot, z_bed)))
    p2 = pts.add(sk_pt(sketch, (x_mm, yt, zt)))
    p3 = pts.add(sk_pt(sketch, (x_mm, yh - s, zh + s)))
    p4 = pts.add(sk_pt(sketch, (x_mm, -1.50, zh + s + (yh - s + 1.50))))

    lines.addByTwoPoints(p0, p1)
    lines.addByTwoPoints(p1, p2)
    arcs.addByThreePoints(p2, sk_pt(sketch, (x_mm, yh + s, zh + s)), p3)
    lines.addByTwoPoints(p3, p4)
    lines.addByTwoPoints(p4, p0)
    return profile_by_area(sketch)


def _add_back_knuckle_yz(sketch, x_mm, yh, zh, rh, z_bed):
    """Flat-bottomed Back Shell center horizontal hinge knuckle profile in YZ (zero overhang > 45 deg!)."""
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
    """Concentric R = rc clearance pocket with crisp 0.78 mm hairline 45-deg self-supporting roof."""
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
    p_cb = pts.add(sk_pt(sketch, (x_mm, yh - open_sign_y * rc, z_bed - 0.8)))
    p_cm = pts.add(sk_pt(sketch, (x_mm, yh - open_sign_y * rc, zh)))
    p_ct = pts.add(sk_pt(sketch, (x_mm, y_c_top, z_c_top)))
    p_pk = pts.add(sk_pt(sketch, (x_mm, yh, zh + rc * math.sqrt(2.0))))
    p_ft = pts.add(sk_pt(sketch, (x_mm, y_f_top, z_f_step)))
    p_oo = pts.add(sk_pt(sketch, (x_mm, y_open, z_open_top)))

    lines.addByTwoPoints(p_ob, p_cb)
    lines.addByTwoPoints(p_cb, p_cm)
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
    """Closed symmetric double-flat profile in XZ plane at Y = y_mm.
       - flats_on_x=True: parallel flats at X = ±flat_width/2, circular arcs at Z = ±dia/2 (shaft & cap lugs).
       - flats_on_x=False: parallel flats at Z = ±flat_width/2, circular arcs at X = ±dia/2 (90-deg bayonet bore)."""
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
    """Closed 1-profile flat bearing pocket in XZ: upper Ø(2*r_circ) circle + lower 2*half_key_w keyway.
       top_shift_z lifts ONLY the +Z apex (for a 45-deg self-supporting ceiling) without shrinking lower cheeks."""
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

    # Clean wipe of existing geometry (history preserved in versions/case_v16_bottom_hinge_hex_sockets.f3d)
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

    # Update user parameters for v17
    _set_param('cable_pocket_h', '55 mm', 'Extended +15 mm lower grip (148 mm total height) for full palm heel & ski-glove D-guard clearance')
    _set_param('usb_exit_d', '4.5 mm', 'Bottom lay-in U-slot & clamping tongue for 3.5 mm flexible USB-C cord')
    _set_param('joy_opening_d', '15.6 mm', 'Tighter snow-blocking front opening giving ±4.20 mm travel w/ Ø 7.2 mm stem & >= +1.7 mm overlap w/ Ø 27.4 mm plate')
    _set_param('joy_retainer_d', '27.4 mm', 'Unbroken 360-deg flat internal joystick glide disk diameter (cannot pop out at any deflection)')
    _set_param('palm_swell_y', '40.8 mm', 'Lower-front (-Y) palm-heel swell depth filling right-hand palm hollow')
    _set_param('guard_clear_depth', '60 mm', 'Clear radial ski-glove depth inside push-fit D-guard bow')
    _set_param('guard_angle_deg', '25 mm', 'Back-of-hand diagonal angle (deg stored as numeric user param) from +X toward -Y')
    _set_param('back_plunger_gap', '4 mm', '+1.5 mm deeper back-button depression space (in_yb = 16.6 mm)')
    _set_param('plunger_clr', '0.3 mm', 'Per-side anti-rocking plunger clearance')
    _set_param('hinge_pin_d', '3.45 mm', 'Teardrop-peaked horizontal M3 hinge pin bore for M3x30 mm stainless bolt')
    _set_param('latch_hole_d', '3.5 mm', 'PETG-compensated M3 clearance hole for top-mounted PATIKIL 1.5 in latch')
    _set_param('latch_hole_pitch', '13.97 mm', 'Measured catch plate hole center-to-center B=0.55 in (13.97 mm)')
    _set_param('side_pwr_z', '8.5 mm', 'STL-verified M5StickS3 left (-X) Power/Reset button Z center')
    _set_param('side_prog_z', '24 mm', 'STL-verified M5StickS3 right (+X) Program/BtnB button Z center')
    _set_param('side_guard_recess', '1.6 mm', 'Sub-flush recess depth of side button push faces below raised guard collar rim')
    _set_param('joy_sock_d', '4.7 mm', 'PETG + latex-condom compensated Joystick Cap round socket diameter (for Ø 4.00 mm shaft)')
    _set_param('joy_sock_flat', '3.74 mm', 'PETG + latex-condom compensated Joystick Cap double-flat width (for 3.04 mm shaft flats)')

    start = tl.count
    with StepGuard('23 v17 palm swell hand guard and flat joystick retainer'):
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
        usb_d = pv('usb_exit_d')             # 4.5
        usb_y = pv('usb_exit_y')             # -9.9
        clr_xy = pv('clr_xy')                # 2.0
        clr_f = pv('clr_front')              # 2.0
        clr_top = pv('clr_top')              # 0.57
        cclr = pv('cradle_clr')              # 0.5
        bpg = pv('back_plunger_gap')         # 4.0
        jod = pv('joy_opening_d')            # 15.6
        jrd = pv('joy_retainer_d')           # 27.4
        psy = pv('palm_swell_y')             # 40.8
        g_clr = pv('guard_clear_depth')      # 60.0
        pw = pv('paddle_w')                  # 18.0
        ph = pv('paddle_h')                  # 9.0
        poff = pv('paddle_offset_z')         # 3.5
        p_prot = pv('plunger_protrusion')    # 6.0
        h_pin = pv('hinge_pin_d')            # 3.45
        l_hd = pv('latch_hole_d')            # 3.5
        l_hp = pv('latch_hole_pitch')        # 13.97
        z_pwr = pv('side_pwr_z')             # 8.5
        z_prog = pv('side_prog_z')           # 24.0
        s_rec = pv('side_guard_recess')      # 1.6

        # Derived coordinates
        in_x = sw / 2.0 + clr_xy             # 14.0
        in_x_cab = 9.5                       # 19.0 mm Front lower cable pocket width
        in_xb_cab = 7.5                      # 15.0 mm Back lower cable pocket width (> 14 mm keepout, 1.8 mm wall to hinge!)
        in_z0 = -cph                         # -55.0
        in_z1 = sh + jh + clr_top            # 77.20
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

        # Top-mounted PATIKIL 1.5" toggle latch + 360-deg 6-sided closed M3 hex sockets
        z_top = 88.0
        y_latch_catch = -11.50
        y_latch_tog1 = 9.40
        y_latch_tog2 = y_latch_tog1 + 14.22  # +23.62
        z_latch_diaph_bot = 83.80
        z_latch_hole_bot = 84.00
        hex_af = 5.66

        # Horizontal Bottom Hinge at Z = -60.0..-52.0 mm (M3 x 30 mm stainless bolt, 180 deg opposite Top Latch!)
        z_bot_dome = in_z0 - 5.0             # -60.0
        y_hinge = 12.10                      # 12.10 - 4.00 = +8.10 mm > +8.00 mm Grove Cable Keepout!
        z_hinge = z_bot_dome + 4.00          # -56.00 (R_h = 4.00 -> rests flat on Z = -60.00 mm build plate!)
        r_hinge = 4.00
        r_hclear = 4.70
        x_hbar = 16.50
        x_hsplit_f = 9.70
        x_hsplit_b = 9.30
        x_hcbore_in = -13.30
        x_hhex_in = 12.50

        # Diagonal Back-of-Hand Ski-Pole D-Guard coordinate frame (25 deg from +X toward -Y, anchored solely in Front Shell!)
        g_ang = math.radians(25.0)
        g_u = (math.cos(g_ang), -math.sin(g_ang))   # (+0.906308, -0.422618) outward push/pull axis
        g_n = (math.sin(g_ang),  math.cos(g_ang))   # (+0.422618, +0.906308) normal thickness axis
        g_p0 = (11.50, -14.50)                      # local u=0, s=0 reference line inside Front Shell (+X/-Y quadrant)
        g_zc_top = 80.30                            # top push-fit socket Z center (above gloved index finger, clear of top latch)
        g_zc_bot = -52.20                           # bottom push-fit socket Z center (below gloved pinky in +15 mm extended base)
        g_u_in = 8.00                               # socket blind end along u
        g_u_sh = 17.50                              # internal snap-locking shoulder along u
        g_u_face = 23.00                            # flush outer boss face along u

        # Guarded side-button specifications (unchanged from v15/v16)
        x_col_rim = 20.60
        x_tip_abs = x_col_rim - s_rec        # 19.00
        side_btn_specs = [
            (
                'Side Power Button', -1.0,
                -8.60, z_pwr,
                8.40, 10.00, 2.20,
                5.80,  7.40, 1.30,
                8.40, 10.20,
                5.20,  6.80, 1.00,
                7.70,  9.30, 1.40,
                -8.00, 3.00, 2.80,
            ),
            (
                'Side Program Button', 1.0,
                -8.20, z_prog,
                9.20, 14.20, 2.50,
                6.60, 11.60, 1.60,
                9.20, 14.40,
                6.00, 11.00, 1.30,
                8.50, 13.50, 1.70,
                -7.80, 3.40, 6.80,
            ),
        ]

        # ==============================================================
        # 1. HARDWARE STAND-INS (Grove Cable Keepout grows to 55.0 mm)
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
                    'cable_pocket_h', (0, 0, -1), name='hw USB-C + Grove Keepout')
        f.bodies.item(0).name = 'Grove Cable Keepout'
        sk.isLightBulbOn = False

        # ==============================================================
        # 2. SHELLS: +15 mm EXTENDED GRIP, LOWER-FRONT (-Y/+X) PALM-HEEL SWELL,
        #    DEAD-FLAT Ø 36.6 mm JOYSTICK POCKET, & 25-DEG PUSH-FIT GUARD SOCKETS
        # ==============================================================
        z_base_taper = in_z0 + 2.0           # -53.0
        # Front & Back share exact (z_mm, rx) at every station so the Y = 0 split seam mates to 0.000 mm!
        # Front tuple: (z_mm, rx, ry_front, x_bias, cheek_y_ratio, side_taper)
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
            (80.5,         19.5, 22.0, 0.0, 0.95, 0.97),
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
            (80.5,         19.5, 29.2),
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

        # Add Top & Bottom 25-deg Diagonal D-Guard Socket Bosses BEFORE internal cuts so internal cavities stay crisp!
        # Boss thickness in s: s = -8.20 .. +6.20 mm (14.40 mm wide), outer face flush at u = g_u_face (23.00 mm).
        pl_gboss = _vertical_tilted_plane(cf, g_p0, g_u, g_n, -8.20, 'pl f guard boss s0')

        # Top Guard Boss (Z = +72.50..+88.00 at u = 23.00, with 45-deg -Z support-free ramp to u = 4.00 at Z = +53.50!)
        sk_gtb = cf.sketches.add(pl_gboss)
        sk_gtb.name = 'sk f guard top boss'
        add_poly(sk_gtb, [
            _uz_pt(g_p0, g_u, g_n, 4.00,        -8.20, 53.50),
            _uz_pt(g_p0, g_u, g_n, g_u_face,    -8.20, 72.50),
            _uz_pt(g_p0, g_u, g_n, g_u_face,    -8.20, z_top),
            _uz_pt(g_p0, g_u, g_n, 4.00,        -8.20, z_top),
        ])
        f_gtb = extrude(cf, profile_by_area(sk_gtb), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '14.40 mm', (g_n[0], g_n[1], 0.0), name='f guard top boss raw')
        gtb_body = f_gtb.bodies.item(0)
        sk_gtb.isLightBulbOn = False

        # Bottom Guard Boss (Z = -60.00..-43.80 at u = 4.00..23.00, resting dead-flat on Z = -60.00 mm build plate!)
        sk_gbb = cf.sketches.add(pl_gboss)
        sk_gbb.name = 'sk f guard bot boss'
        add_poly(sk_gbb, [
            _uz_pt(g_p0, g_u, g_n, 4.00,        -8.20, z_bot_dome),
            _uz_pt(g_p0, g_u, g_n, g_u_face,    -8.20, z_bot_dome),
            _uz_pt(g_p0, g_u, g_n, g_u_face,    -8.20, -44.20),
            _uz_pt(g_p0, g_u, g_n, 4.00,        -8.20, -36.00),
        ])
        f_gbb = extrude(cf, profile_by_area(sk_gbb), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '14.40 mm', (g_n[0], g_n[1], 0.0), name='f guard bot boss raw')
        gbb_body = f_gbb.bodies.item(0)
        sk_gbb.isLightBulbOn = False

        boss_tools = adsk.core.ObjectCollection.create()
        boss_tools.add(gtb_body)
        boss_tools.add(gbb_body)
        cin_gb = cf.features.combineFeatures.createInput(bf, boss_tools)
        cin_gb.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
        cin_gb.isKeepToolBodies = False
        f_cgb = cf.features.combineFeatures.add(cin_gb)
        f_cgb.name = 'f guard bosses join'

        # Cut the two Squeeze-Release Push-Fit Mortise Sockets + Pinch-Release Windows into Front Shell:
        #   - Socket span in s: s = -6.00 .. +4.00 mm (10.00 mm wide for 9.60 mm tenons -> 0.20 mm/side clearance)
        #   - Entry guide throat (u = 17.50..23.50): Z = zc - 5.10 .. zc + 5.10 (10.20 mm tall)
        #   - Inner snap chamber (u = 8.00..17.50): steps ±1.30 mm taller (zc - 6.40 .. zc + 6.40, 45-deg +Z transition)
        #   - Pinch-release window through +n boss wall (s = +3.80..+6.80, u = 9.20..16.80, Z = zc - 6.40 .. zc + 6.40)
        pl_gsock = _vertical_tilted_plane(cf, g_p0, g_u, g_n, -6.00, 'pl f guard sock s0')
        pl_gwin = _vertical_tilted_plane(cf, g_p0, g_u, g_n, 3.80, 'pl f guard win s0')
        for gtag, zc in [('top', g_zc_top), ('bot', g_zc_bot)]:
            sk_gs = cf.sketches.add(pl_gsock)
            sk_gs.name = 'sk f guard %s socket' % gtag
            add_poly(sk_gs, [
                _uz_pt(g_p0, g_u, g_n, g_u_in,          -6.00, zc - 6.40),
                _uz_pt(g_p0, g_u, g_n, g_u_sh,          -6.00, zc - 6.40),
                _uz_pt(g_p0, g_u, g_n, g_u_sh,          -6.00, zc - 5.10),
                _uz_pt(g_p0, g_u, g_n, g_u_face + 1.0,  -6.00, zc - 5.10),
                _uz_pt(g_p0, g_u, g_n, g_u_face + 1.0,  -6.00, zc + 5.10),
                _uz_pt(g_p0, g_u, g_n, g_u_sh,          -6.00, zc + 5.10),
                _uz_pt(g_p0, g_u, g_n, g_u_sh - 1.30,   -6.00, zc + 6.40),
                _uz_pt(g_p0, g_u, g_n, g_u_in,          -6.00, zc + 6.40),
            ])
            extrude(cf, profile_by_area(sk_gs), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '10.00 mm', (g_n[0], g_n[1], 0.0), participants=[bf],
                    name='f guard %s socket' % gtag)
            sk_gs.isLightBulbOn = False

            sk_gw = cf.sketches.add(pl_gwin)
            sk_gw.name = 'sk f guard %s release win' % gtag
            add_poly(sk_gw, [
                _uz_pt(g_p0, g_u, g_n, 9.20,  3.80, zc - 6.40),
                _uz_pt(g_p0, g_u, g_n, 16.80, 3.80, zc - 6.40),
                _uz_pt(g_p0, g_u, g_n, 16.80, 3.80, zc + 4.90),
                _uz_pt(g_p0, g_u, g_n, 15.30, 3.80, zc + 6.40),
                _uz_pt(g_p0, g_u, g_n, 9.20,  3.80, zc + 6.40),
            ])
            extrude(cf, profile_by_area(sk_gw), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '3.20 mm', (g_n[0], g_n[1], 0.0), participants=[bf],
                    name='f guard %s release win' % gtag)
            sk_gw.isLightBulbOn = False

        # Stepped Front Cavity + rear-only 45-deg attic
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

        f_attic_h = 3.6
        _loft_rect_cut(
            cf, bf,
            in_z1 - 0.1, (-in_x, in_x, -7.2, 0.0),
            in_z1 + f_attic_h, (-in_x + f_attic_h, in_x - f_attic_h, -7.2 + f_attic_h, 0.0),
            'front cavity rear 45deg ceiling',
        )

        # Coaxial 4.5 mm USB-C cord lay-in U-slot through flat bottom dome (Y = 0..-9.9 mm)
        pl_fusb = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % (in_z0 + 1.0), name='pl front usb slot')
        sk = cf.sketches.add(pl_fusb)
        sk.name = 'sk front usb slot'
        prof_uslot = _add_u_slot_xy(sk, in_z0 + 1.0, usb_d / 2.0, 1.0, usb_y)
        extrude(cf, prof_uslot, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '10 mm', (0, 0, -1), participants=[bf], name='front usb u-slot')
        sk.isLightBulbOn = False

        # Dead-Flat Ø 37.00 mm (R = 18.50 mm) XZ Bearing Pocket + Lower Anti-Rotation Keyway + 45-deg +Z Roof:
        #   - Bearing floor at Y = -18.95 mm (planar XZ across entire ±4.80 mm glide envelope!)
        #   - Lofted from Y = -18.95 mm back to Y = -16.30 mm lifting ONLY the +Z apex by +2.65 mm so the upper
        #     roof slopes at <= 45 deg while the lower cheeks keep 100% full radial clearance!
        y_jpkt_front = -18.95
        y_jpkt_back = -16.30
        r_jpkt = 18.50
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

        # Sub-flush Front M5 Button (Button A, X = 0, Z = 10.50 mm) recessed inside the new -Y palm-heel swell
        pl_fpk_m5 = offset_y_plane(cf, '%f mm' % (in_yf + 0.2), name='pl front m5btn flange pocket')
        sk = cf.sketches.add(pl_fpk_m5)
        sk.name = 'sk front m5btn flange pocket'
        add_poly(sk, _rect_xz(-10.3, 10.3, 2.0, 19.0, in_yf + 0.2))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '1.2 mm', (0, -1, 0), participants=[bf], name='front m5btn flange pocket')
        sk.isLightBulbOn = False

        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front m5btn hole'
        add_poly(sk, _rect_xz(-6.4, 6.4, z_m5_btn - 3.9, z_m5_btn + 3.9, -45.0))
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

        # Front edge Y-datum ribs along M5StickS3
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

        # Guarded raised protective collars + bores + 45-deg inner captive pockets for BOTH side buttons
        for (
            cname, sx, y_col, z_col, col_wy, col_hz, col_r,
            bore_wy, bore_hz, bore_r, pkt_wy, pkt_hz,
            _sh_wy, _sh_hz, _sh_r, _fl_wy, _fl_hz, _fl_r,
            _nose_y, _nose_wy, _nose_hz,
        ) in side_btn_specs:
            tag = 'pwr' if sx < 0 else 'prog'
            x_base = sx * 15.60
            x_rim = sx * x_col_rim
            ramp_drop = 3.20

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

            x_bore_start = sx * 14.70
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
            _add_chamfer(cf, bore_lip_edges, '0.45 mm', 'f %s collar bore chamfer' % tag)

            x_pkt_in = sx * 12.10
            x_pkt_out = sx * 14.90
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

        # Full-length ±X seam interlock grooves on Front Shell (extended +15 mm into the lower grip!)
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

        # Bottom Horizontal Captive M3 Hinge on Front Shell (Z = -60.0..-52.0 mm, M3 x 30 mm bolt, ZERO supports!)
        for sname, x_in_k, sx in [('left', -x_hsplit_f, -1.0), ('right', x_hsplit_f, 1.0)]:
            pl_fk = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % x_in_k, name='pl f btm knuckle %s' % sname)
            sk_fk = cf.sketches.add(pl_fk)
            sk_fk.name = 'sk f btm knuckle %s' % sname
            _add_front_knuckle_yz(sk_fk, x_in_k, y_hinge, z_hinge, r_hinge, z_bot_dome)
            extrude(cf, profile_by_area(sk_fk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (x_hbar - x_hsplit_f), (sx, 0, 0), participants=[bf],
                    name='f btm knuckle %s' % sname)
            sk_fk.isLightBulbOn = False

        pl_fhpin = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (-x_hbar - 0.5), name='pl f btm pin')
        sk_fhpin = cf.sketches.add(pl_fhpin)
        sk_fhpin.name = 'sk f btm pin'
        _add_teardrop_yz(sk_fhpin, -x_hbar - 0.5, y_hinge, z_hinge, h_pin)
        extrude(cf, profile_by_area(sk_fhpin), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (2.0 * x_hbar + 1.0), (1, 0, 0), participants=[bf], name='f btm pin bore')
        sk_fhpin.isLightBulbOn = False

        pl_fhcb = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (-x_hbar - 0.2), name='pl f btm head cbore')
        sk_fhcb = cf.sketches.add(pl_fhcb)
        sk_fhcb.name = 'sk f btm head cbore'
        _add_teardrop_yz(sk_fhcb, -x_hbar - 0.2, y_hinge, z_hinge, 6.80)
        extrude(cf, profile_by_area(sk_fhcb), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (abs(-x_hbar - x_hcbore_in) + 0.2), (1, 0, 0), participants=[bf],
                name='f btm head counterbore')
        sk_fhcb.isLightBulbOn = False

        pl_fhhex = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (x_hbar + 0.2), name='pl f btm hex')
        sk_fhhex = cf.sketches.add(pl_fhhex)
        sk_fhhex.name = 'sk f btm hex'
        add_poly(sk_fhhex, _hex_pts_yz(x_hbar + 0.2, y_hinge, z_hinge, hex_af))
        extrude(cf, profile_by_area(sk_fhhex), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % ((x_hbar - x_hhex_in) + 0.2), (-1, 0, 0), participants=[bf],
                name='f btm hex nut socket')
        sk_fhhex.isLightBulbOn = False

        # Top-mounted PATIKIL 1.5" catch plate holes + 6.60 mm-deep 360-deg 6-sided closed 5.66 mm hex sockets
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

        # ---- BACK SHELL (+15 mm extended lower grip, matching Y=0 seam, ZERO hand-guard attachments) ----
        occ_b = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cb = occ_b.component
        cb.name = 'Back Shell'

        bb = _loft_stations(cb, back_stations, 1.0, 'b', 'back palm loft')
        bb.name = 'Back Shell'

        z_b_shelf = boz - cclr               # 5.5
        pl_bcab = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % in_z0, name='pl back cab cav')
        sk = cb.sketches.add(pl_bcab)
        sk.name = 'sk back cable cavity'
        add_poly(sk, _rect_xy(-in_xb_cab, in_xb_cab, 0.0, in_yb_cab, in_z0))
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

        # Bottom Horizontal Hinge on Back Shell (Z = -60.0..-52.0 mm)
        for sname, x_p0, sx in [('left', -x_hsplit_b, -1.0), ('right', x_hsplit_b, 1.0)]:
            pl_bhp = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % x_p0, name='pl b hinge clr %s' % sname)
            sk_bhp = cb.sketches.add(pl_bhp)
            sk_bhp.name = 'sk b hinge clr %s' % sname
            _add_knuckle_pocket_yz(sk_bhp, x_p0, y_hinge, z_hinge, r_hclear, z_bot_dome, -1.0)
            extrude(cb, profile_by_area(sk_bhp), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (x_hbar - x_hsplit_b + 1.0), (sx, 0, 0), participants=[bb],
                    name='b hinge pocket %s' % sname)
            sk_bhp.isLightBulbOn = False

        pl_bk = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % (-x_hsplit_b), name='pl b btm knuckle')
        sk_bk = cb.sketches.add(pl_bk)
        sk_bk.name = 'sk b btm knuckle'
        _add_back_knuckle_yz(sk_bk, -x_hsplit_b, y_hinge, z_hinge, r_hinge, z_bot_dome)
        extrude(cb, profile_by_area(sk_bk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (2.0 * x_hsplit_b), (1, 0, 0), participants=[bb], name='b btm center knuckle')
        sk_bk.isLightBulbOn = False

        pl_bhpin = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % (-x_hsplit_b - 0.5), name='pl b btm pin')
        sk_bhpin = cb.sketches.add(pl_bhpin)
        sk_bhpin.name = 'sk b btm pin'
        _add_teardrop_yz(sk_bhpin, -x_hsplit_b - 0.5, y_hinge, z_hinge, h_pin)
        extrude(cb, profile_by_area(sk_bhpin), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (2.0 * x_hsplit_b + 1.0), (1, 0, 0), participants=[bb], name='b btm pin bore')
        sk_bhpin.isLightBulbOn = False

        # Flat-bottomed USB-C clamping tongue on Back Shell (Z = -60.0..-55.1 mm)
        sk_ut = cb.sketches.add(pl_bt)
        sk_ut.name = 'sk b usb tongue'
        add_poly(sk_ut, _rect_xy(-1.95, 1.95, -7.65, 2.50, z_bot_dome))
        extrude(cb, profile_by_area(sk_ut), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '4.90 mm', (0, 0, 1), participants=[bb], name='b usb clamping tongue')
        sk_ut.isLightBulbOn = False

        # Support-free hinge-swing relief bevel along Back Shell's bottom-front edge (Z = -60.0..-55.5 mm)
        for sname, xb0, sx in [('left', -2.00, -1.0), ('right', 2.00, 1.0)]:
            pl_brf = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % xb0, name='pl b swing relief %s' % sname)
            sk_brf = cb.sketches.add(pl_brf)
            sk_brf.name = 'sk b swing relief %s' % sname
            add_poly(sk_brf, [
                (xb0, -0.50, z_bot_dome - 0.5),
                (xb0,  2.30, z_bot_dome - 0.5),
                (xb0, -0.50, z_bot_dome + 4.50),
            ])
            extrude(cb, profile_by_area(sk_brf), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '16.0 mm', (sx, 0, 0), participants=[bb], name='b swing relief %s' % sname)
            sk_brf.isLightBulbOn = False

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

        # Full-length ±X seam interlock tongues on Back Shell (extended +15 mm into lower grip!)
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

        # Top-mounted PATIKIL 1.5" toggle lever holes + blind 45-deg internal nut-insertion chute
        z_bgal_bot = 72.00
        z_bgal_top = 78.20
        pl_bgal = offset_plane(cb, cb.yZConstructionPlane, '-4.50 mm', name='pl b top nut gallery')
        sk_bgal = cb.sketches.add(pl_bgal)
        sk_bgal.name = 'sk b top nut gallery'
        add_poly(sk_bgal, [
            (-4.50, -0.50, z_bgal_bot),
            (-4.50, 20.90, z_bgal_bot),
            (-4.50, 27.10, z_bgal_top),
            (-4.50, -0.50, z_bgal_top),
        ])
        extrude(cb, profile_by_area(sk_bgal), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '9.00 mm', (1, 0, 0), participants=[bb],
                name='b top nut access gallery')
        sk_bgal.isLightBulbOn = False

        pl_btoph = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_top, name='pl b top latch')
        pl_btopx = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % (z_bgal_top - 0.2), name='pl b top latch hex')
        for idx, yh in enumerate([y_latch_tog1, y_latch_tog2]):
            sk = cb.sketches.add(pl_btoph)
            sk.name = 'sk b top latch hole %d' % idx
            add_circle(sk, (0.0, yh, z_top), l_hd, 'latch_hole_d')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_top - z_latch_hole_bot), (0, 0, -1), participants=[bb],
                    name='b top latch hole %d' % idx)
            sk.isLightBulbOn = False

            sk = cf_or_cb = cb.sketches.add(pl_btopx)
            sk.name = 'sk b top latch hex %d' % idx
            add_poly(sk, _hex_pts_xy(0.0, yh, hex_af, z_bgal_top - 0.2))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_latch_diaph_bot - (z_bgal_top - 0.2)), (0, 0, 1), participants=[bb],
                    name='b top latch hex %d' % idx)
            sk.isLightBulbOn = False

        # ==============================================================
        # 2B. REMOVABLE SQUEEZE-RELEASE PUSH-FIT SKI-POLE D-GUARD (Hand Guard -> hand_guard.stl)
        #     - Coplanar 25-deg (+X/-Y) back-of-hand hoop + dual split-fork snap tenons
        #     - Both bow (s = -5.80..+6.20, 12.0 mm wide) and tenons (s = -5.80..+3.80, 9.6 mm wide)
        #       share the EXACT flat s = -5.80 mm plane -> lays 100% flat on MK4 bed with Supports: None!
        #     - Clear gloved-hand window: 127.0 mm tall (Z = -49.0..+78.0) x 60.0 mm deep (u = 23.0..83.0)!
        # ==============================================================
        occ_hg = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        chg = occ_hg.component
        chg.name = 'Hand Guard'

        s_bed = -5.80
        pl_hg = _vertical_tilted_plane(chg, g_p0, g_u, g_n, s_bed, 'pl hg flat bed')

        u_bow0 = g_u_face + 0.20             # 23.20 (0.20 mm axial clearance to Front Shell boss face)
        u_in_bow = g_u_face + g_clr          # 83.00 (60.0 mm clear radial ski-glove depth!)
        u_out_bow = u_in_bow + 10.00         # 93.00 (10.0 mm thick cold-tough ski-pole bow wall!)
        z_in_top = 78.00
        z_out_top = z_top                    # 88.00 (flush with top of case)
        z_in_bot = -49.00
        z_out_bot = z_bot_dome               # -60.00 (flush with flat bottom of case!)
        r_in_c = 22.00
        r_out_c = 30.00

        sk_bow = chg.sketches.add(pl_hg)
        sk_bow.name = 'sk hg bow'
        pts_hg = sk_bow.sketchPoints
        lns_hg = sk_bow.sketchCurves.sketchLines
        arcs_hg = sk_bow.sketchCurves.sketchArcs
        k_arc = 1.0 - 1.0 / math.sqrt(2.0)

        # Outer & inner D-bow loop starting from top shoulder (u_bow0, z_out_top) clockwise
        p_t_sh_out = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0,               s_bed, z_out_top)))
        p_t_arc0   = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_out_bow - r_out_c,  s_bed, z_out_top)))
        p_r_out0   = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_out_bow,            s_bed, z_out_top - r_out_c)))
        p_r_out1   = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_out_bow,            s_bed, z_out_bot + r_out_c)))
        p_b_arc0   = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_out_bow - r_out_c,  s_bed, z_out_bot)))
        p_b_sh_out = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0,               s_bed, z_out_bot)))
        p_b_sh_in  = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0,               s_bed, -44.40)))
        p_b_in_slp = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0 + 9.00,        s_bed, z_in_bot)))
        p_b_iarc0  = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_bow - r_in_c,    s_bed, z_in_bot)))
        p_r_in1    = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_bow,             s_bed, z_in_bot + r_in_c)))
        p_r_in0    = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_bow,             s_bed, z_in_top - r_in_c)))
        p_t_iarc0  = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_bow - r_in_c,    s_bed, z_in_top)))
        p_t_in_slp = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0 + 9.00,        s_bed, z_in_top)))
        p_t_sh_in  = pts_hg.add(sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_bow0,               s_bed, 72.80)))

        lns_hg.addByTwoPoints(p_t_sh_out, p_t_arc0)
        arcs_hg.addByThreePoints(
            p_t_arc0,
            sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_out_bow - k_arc * r_out_c, s_bed, z_out_top - k_arc * r_out_c)),
            p_r_out0,
        )
        lns_hg.addByTwoPoints(p_r_out0, p_r_out1)
        arcs_hg.addByThreePoints(
            p_r_out1,
            sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_out_bow - k_arc * r_out_c, s_bed, z_out_bot + k_arc * r_out_c)),
            p_b_arc0,
        )
        lns_hg.addByTwoPoints(p_b_arc0, p_b_sh_out)
        lns_hg.addByTwoPoints(p_b_sh_out, p_b_sh_in)
        lns_hg.addByTwoPoints(p_b_sh_in, p_b_in_slp)
        lns_hg.addByTwoPoints(p_b_in_slp, p_b_iarc0)
        arcs_hg.addByThreePoints(
            p_b_iarc0,
            sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_bow - k_arc * r_in_c, s_bed, z_in_bot + k_arc * r_in_c)),
            p_r_in1,
        )
        lns_hg.addByTwoPoints(p_r_in1, p_r_in0)
        arcs_hg.addByThreePoints(
            p_r_in0,
            sk_pt(sk_bow, _uz_pt(g_p0, g_u, g_n, u_in_bow - k_arc * r_in_c, s_bed, z_in_top - k_arc * r_in_c)),
            p_t_iarc0,
        )
        lns_hg.addByTwoPoints(p_t_iarc0, p_t_in_slp)
        lns_hg.addByTwoPoints(p_t_in_slp, p_t_sh_in)
        lns_hg.addByTwoPoints(p_t_sh_in, p_t_sh_out)

        f_bow = extrude(chg, profile_by_area(sk_bow), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '12.00 mm', (g_n[0], g_n[1], 0.0), name='hg bow extrude')
        bhg = f_bow.bodies.item(0)
        bhg.name = 'Hand Guard'
        sk_bow.isLightBulbOn = False

        # Add both Split-Fork Squeeze-Release Snap Tenons (s = -5.80..+3.80 -> 9.60 mm thick, flush on s = -5.80 bed!)
        for gtag, zc in [('top', g_zc_top), ('bot', g_zc_bot)]:
            for ptag, sz in [('hi', 1.0), ('lo', -1.0)]:
                sk_pr = chg.sketches.add(pl_hg)
                sk_pr.name = 'sk hg %s prong %s' % (gtag, ptag)
                add_poly(sk_pr, [
                    _uz_pt(g_p0, g_u, g_n, u_bow0 + 2.50, s_bed, zc + sz * 1.80),
                    _uz_pt(g_p0, g_u, g_n, 8.60,          s_bed, zc + sz * 1.80),
                    _uz_pt(g_p0, g_u, g_n, 8.60,          s_bed, zc + sz * 4.30),
                    _uz_pt(g_p0, g_u, g_n, 13.00,         s_bed, zc + sz * 6.00),
                    _uz_pt(g_p0, g_u, g_n, 16.05,         s_bed, zc + sz * 6.00),
                    _uz_pt(g_p0, g_u, g_n, 17.30,         s_bed, zc + sz * 4.90),
                    _uz_pt(g_p0, g_u, g_n, u_bow0 + 2.50, s_bed, zc + sz * 4.90),
                ])
                extrude(chg, profile_by_area(sk_pr), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '9.60 mm', (g_n[0], g_n[1], 0.0), participants=[bhg],
                        name='hg %s prong %s' % (gtag, ptag))
                sk_pr.isLightBulbOn = False

            # Extend the center flex slot 1.8 mm into the bow root (u = 23.20..25.00) so the cantilevers pinch easily!
            sk_sl = chg.sketches.add(pl_hg)
            sk_sl.name = 'sk hg %s flex relief' % gtag
            add_poly(sk_sl, [
                _uz_pt(g_p0, g_u, g_n, u_bow0 - 0.50, s_bed, zc - 1.80),
                _uz_pt(g_p0, g_u, g_n, u_bow0 + 2.20, s_bed, zc - 1.80),
                _uz_pt(g_p0, g_u, g_n, u_bow0 + 2.20, s_bed, zc + 1.80),
                _uz_pt(g_p0, g_u, g_n, u_bow0 - 0.50, s_bed, zc + 1.80),
            ])
            extrude(chg, profile_by_area(sk_sl), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '13.00 mm', (g_n[0], g_n[1], 0.0), participants=[bhg],
                    name='hg %s flex relief' % gtag)
            sk_sl.isLightBulbOn = False

        # Smooth 1.2 mm x 45-deg comfort chamfer around the outer D-bow edges (u > 32 mm, <= 45 deg bed-safe!)
        hg_bow_edges = [
            e for e in bhg.edges
            if ((e.startVertex.geometry.x / MM - g_p0[0]) * g_u[0]
                + (e.startVertex.geometry.y / MM - g_p0[1]) * g_u[1]) > 33.0
            and ((e.endVertex.geometry.x / MM - g_p0[0]) * g_u[0]
                 + (e.endVertex.geometry.y / MM - g_p0[1]) * g_u[1]) > 33.0
        ]
        _add_chamfer(chg, hg_bow_edges, '1.20 mm', 'hg bow comfort chamfer')

        # ==============================================================
        # 3A. ZERO-SUPPORT CUP-DOWN JOYSTICK CAP + UNBROKEN 360-DEG Ø 27.4 mm FLAT GLIDE PLATE
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        y_neck_base = -14.25
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk joy cap v17 cup-down revolve'
        # Revolve profile (cup-face down at Y = -29.50 -> 100% <= 45 deg support-free overhangs!):
        #   - Ø 16.00 mm (R = 8.00) cup rim (Y = -29.50..-27.70, compatible w/ Wide Crown!)
        #   - 45-deg cone to Ø 7.20 mm (R = 3.60) smooth glide stem (Y = -23.30..-19.30) -> ±4.20 mm travel in Ø 15.60 hole!
        #   - 45-deg step to Ø 8.40 mm (R = 4.20) inner stop shoulder (Y = -18.70, 0.25 mm behind Y = -18.95 hole!)
        #   - Ø 6.20 mm (R = 3.10) bayonet groove waist (Y = -18.70..-16.90, 1.80 mm wide for 1.60 mm plate)
        #   - 45-deg flare to Ø 8.60 mm (R = 4.30) bayonet lug ring (Y = -16.10..-14.25, +0.25 mm clicked HAT margin!)
        rev_pts = [
            (0.0, y_neck_base, z_joy + 0.00),
            (0.0, y_neck_base, z_joy + 3.95),
            (0.0, -14.60,      z_joy + 4.30),
            (0.0, -16.10,      z_joy + 4.30),
            (0.0, -16.90,      z_joy + 3.10),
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
        f_rev.name = 'joy cap v17 revolve'
        bjc = f_rev.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk_rev.isLightBulbOn = False

        # Cut two parallel bayonet flats at X = ±3.10 mm across the inner lug ring (Y = -16.95..-14.15 mm)
        # leaving 8.60 mm bayonet lugs at ±Z and 6.20 mm parallel flats at ±X (vertical walls when cup-down!)
        pl_jb = offset_y_plane(cjc, '%f mm' % (y_neck_base + 0.1), name='pl joy bayonet flats')
        for sname, x0, x1 in [('left', -5.0, -3.10), ('right', 3.10, 5.0)]:
            sk_bf = cjc.sketches.add(pl_jb)
            sk_bf.name = 'sk joy bayonet flat %s' % sname
            add_poly(sk_bf, _rect_xz(x0, x1, z_joy - 5.0, z_joy + 5.0, y_neck_base + 0.1))
            extrude(cjc, profile_by_area(sk_bf), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '2.85 mm', (0, -1, 0), participants=[bjc], name='joy bayonet flat %s' % sname)
            sk_bf.isLightBulbOn = False

        pl_js = offset_y_plane(cjc, '%f mm' % y_neck_base, name='pl joy v17 stem tip')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy v17 condom double-flat socket'
        prof_df = _add_double_flat_xz(sk, y_neck_base, z_joy, pv('joy_sock_d'), pv('joy_sock_flat'), flats_on_x=True)
        extrude(cjc, prof_df, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3.15 mm', (0, -1, 0), participants=[bjc], name='joy v17 double-flat socket')
        sk.isLightBulbOn = False

        sock_rim_edges = [
            e for e in bjc.edges
            if abs(e.startVertex.geometry.y / MM - y_neck_base) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_neck_base) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM,
                           e.startVertex.geometry.z / MM - z_joy) < 2.8
        ]
        _add_chamfer(cjc, sock_rim_edges, '0.45 mm', 'joy v17 socket entry chamfer')

        # Unbroken 360-deg Ø 27.40 x 1.60 mm Flat Glide Plate + 12.0 mm -Z Anti-Rotation Keyway Tail + 90-deg Bayonet Bore
        occ_rc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        crc = occ_rc.component
        crc.name = 'Joystick Retaining Clip'

        y_clip0 = -18.65
        clip_t = 1.60
        r_disk = jrd / 2.0                   # 13.70 mm (>= +1.70 mm continuous hole overlap even at 4.20 mm deflection!)
        hw_tail = 6.00                       # 12.00 mm wide anti-rotation tail in 21.60 mm keyway (±4.80 mm X travel!)
        z_tail_bot = z_joy - 23.30           # 40.67 mm (total Z height = 37.00 mm > 36.60 mm pocket -> cannot rotate 90 deg!)

        pl_rc = offset_y_plane(crc, '%f mm' % y_clip0, name='pl joy retaining plate')
        sk_rc = crc.sketches.add(pl_rc)
        sk_rc.name = 'sk joy retaining plate outer'
        prof_rc = _add_keyhole_pocket_xz(sk_rc, y_clip0, z_joy, r_disk, hw_tail, z_tail_bot)
        f_rc = extrude(crc, prof_rc, adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                       '%f mm' % clip_t, (0, 1, 0), name='joy retaining plate extrude')
        brc = f_rc.bodies.item(0)
        brc.name = 'Joystick Retaining Clip'
        sk_rc.isLightBulbOn = False

        # Cut 90-deg perpendicular bayonet bore (9.00 mm along ±X, 6.50 mm flats along ±Z -> locks 8.60 mm ±Z lugs!)
        sk_rcb = crc.sketches.add(pl_rc)
        sk_rcb.name = 'sk joy retaining bayonet bore'
        prof_rcb = _add_double_flat_xz(sk_rcb, y_clip0, z_joy, 9.00, 6.50, flats_on_x=False)
        extrude(crc, prof_rcb, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (clip_t + 0.4), (0, 1, 0), participants=[brc],
                name='joy retaining bayonet bore')
        sk_rcb.isLightBulbOn = False

        # Smooth 0.35 mm x 45-deg ski-edge chamfer on the -Y sliding perimeter of the glide plate
        rc_glide_edges = [
            e for e in brc.edges
            if abs(e.startVertex.geometry.y / MM - y_clip0) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_clip0) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM, e.startVertex.geometry.z / MM - z_joy) > 5.5
        ]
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
        # 5. FRONT M5 BUTTON (BUTTON A) — SUB-FLUSH PALM-SAFE & PROTRUDING SWAPPABLE HATS
        # ==============================================================
        m5_y_in = -16.6
        m5_ft = 1.2
        m5_y_sh0 = m5_y_in - m5_ft
        m5_fw, m5_fh = 18.6, 14.0
        m5_sw, m5_sh = 12.2, 7.2

        # At Z = 10.5, X = 0, Front Shell outer palm swell is at Y ~ -38.6 mm -> Flush tip at -37.0 mm sits ~1.6 mm sub-flush!
        m5_hat_specs = [
            ('Front M5 Button Flush',      0.0,  -37.0, 0.6),
            ('Front M5 Button Protruding', 36.0, -43.5, 1.5),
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

        # ==============================================================
        # 6. TWO CAPTIVE ZERO-SUPPORT SIDE BUTTON PLUNGERS (unchanged from v15/v16)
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

            x_tip_s = sx * x_tip_abs
            x_sh_in = sx * 14.75
            x_fl_mid = sx * 13.50
            x_fl_in = sx * 13.30
            x_nose_in = sx * 12.50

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
            _add_rounded_rect_yz(sk_ns, x_fl_in, nose_y, z_col, nose_wy, nose_hz, 0.60)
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

    group_since(start, '23 v17 palm swell hand guard and flat joystick retainer')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
