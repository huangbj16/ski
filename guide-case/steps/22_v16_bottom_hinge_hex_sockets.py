# Step 22 (v16): Option A — Bottom Horizontal M3 Hinge (180 deg opposite Top Latch) + 360-deg Closed M3 Hex Sockets
#                + Full-Length ±X Tongue-and-Groove Seam Interlock Rails:
#   - Built on v15 (keeps both guarded side buttons + zero-support 2-piece cup-down Joystick Cap + Retaining Clip
#     and all 9 small control parts 100% unchanged!).
#   - Fixes physical v14/v15 assembly Problem (1) — Top-latch M3 nuts spinning:
#       * Front Shell (2 catch holes at X = ±6.985, Y = -11.50 mm): limits the 45-deg upper cavity attic slope to
#         the rear half (Y = -7.2..0.0 mm, leaving a short 9.8 mm flat ceiling bridge over Y = -17.0..-7.2 mm) so
#         100% solid PETG surrounds both catch holes down to Z = 77.20 mm; cuts two 6.60 mm-deep (Z = 77.2..83.8 mm)
#         360-deg 6-sided closed vertical hex sockets at tightened hex_af = 5.66 mm + 0.20 mm sacrificial bridge
#         diaphragm (Z = 83.8..84.0 mm) + 4.00 mm solid top wall (Z = 84.0..88.0 mm; fits M3x10 & M3x12 clear of HAT).
#       * Back Shell (2 toggle holes at X = 0, Y = +9.40 & +23.62 mm): replaces the open side-entry U-slots with
#         two 5.60 mm-deep (Z = 78.2..83.8 mm) 360-deg 6-sided closed vertical hex sockets (hex_af = 5.66 mm) +
#         0.20 mm sacrificial bridge diaphragms + 4.00 mm top wall, accessed from inside Back Shell via a clean
#         9.0 mm-wide internal nut-insertion gallery (Z = 72.0..78.2 mm, Y = 0..+26.8 mm, zero exterior holes).
#   - Fixes physical v14/v15 assembly Problem (2) — +X side seam gap from 90-deg hinge/latch seesaw:
#       * Deletes the -X vertical spine hinge completely (both -X and +X grip contours are smooth & symmetric,
#         and BOTH Front Shell & Back Shell now print upright with Supports: None!).
#       * Adds a flush, flat-bottomed Horizontal Captive M3 Hinge at the bottom base (Z = -45.0..-37.0 mm, axis
#         parallel to X at Y = +4.20 mm, Z = -41.00 mm — 180 deg directly opposite the Top Latch, 14.1 mm behind
#         the Y = -9.9 mm USB-C U-slot, and clear in front of the wrist-strap slot):
#           - Sized for an M3 x 30 mm stainless socket-head bolt across a flush 33.0 mm (X = ±16.50 mm) base:
#             recessed Ø 6.80 mm teardrop bolt-head counterbore on -X (X = -16.50..-13.30 mm), two outer Front
#             knuckles (X = -13.30..-5.30 & +5.30..+12.30), one wide center Back knuckle (X = -4.90..+4.90),
#             teardrop-peaked Ø 3.45 mm horizontal pin bore, and a 4.20 mm-deep closed 6-sided horizontal hex nut
#             socket on +X (X = +12.30..+16.50 mm, 60-deg peaked roof/floor so zero bridge sag).
#       * Adds 45-deg support-free arc-cleared USB-C cord retention tongue on Back Shell (Z = -39.5..-30.5 mm)
#         entering Front Shell's open cable pocket above the U-slot (0.0000 mm3 collision 0-120 deg).
#       * Adds dual-side (±X) support-free tongue-and-groove seam interlock rails along BOTH upper (Z = 3..72 mm)
#         and lower (Z = -29..-4 mm) walls (clear behind both side-button pockets; 0.0000 mm3 collision 0-120 deg).
#
# Way back to v15: open guide-case/versions/case_v15_safe_side_buttons.f3d.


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

    s = rh / math.sqrt(2.0)              # 2.828
    yt = yh + s                          # 7.828
    zt = zh - s                          # -43.828
    dz_bed = zt - z_bed                  # 1.172
    yb_foot = yt - dz_bed                # 6.656 (max radius from (yh,zh) = hypot(1.656, 4.0) = 4.329 < 4.70!)

    p0 = pts.add(sk_pt(sketch, (x_mm, -1.50, z_bed)))
    p1 = pts.add(sk_pt(sketch, (x_mm, yb_foot, z_bed)))
    p2 = pts.add(sk_pt(sketch, (x_mm, yt, zt)))
    p3 = pts.add(sk_pt(sketch, (x_mm, yh - s, zh + s)))      # (2.172, -38.172)
    p4 = pts.add(sk_pt(sketch, (x_mm, -1.50, zh + s + (yh - s + 1.50))))  # (-1.50, -34.50)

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
    yt = yh - s                          # 2.172
    zt = zh - s                          # -43.828
    dz_bed = zt - z_bed                  # 1.172
    yf_foot = yt + dz_bed                # 3.344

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
    y_c_top = yh - open_sign_y * s       # 15.423 (on +Y side when open_sign_y = -1)
    z_c_top = zh + s                     # -37.677
    y_f_top = yh + open_sign_y * s       # 8.777 (on -Y side)
    z_f_step = z_c_top + 1.10            # +0.78 mm perpendicular gap above Front's 45-deg knuckle blend!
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


def _add_c_clip_xz(sketch, y_mm, z_center, r_out, r_in, throat_w):
    """Closed C-clip profile in XZ plane at Y = y_mm with bottom (-Z) snap-in throat + flared entry."""
    hw = throat_w / 2.0
    dz_in = math.sqrt(max(0.0, r_in * r_in - hw * hw))
    hw_out = hw + 1.4
    dz_out = math.sqrt(max(0.0, r_out * r_out - hw_out * hw_out))
    pts = sketch.sketchPoints
    arcs = sketch.sketchCurves.sketchArcs
    lines = sketch.sketchCurves.sketchLines

    p_out_r = pts.add(sk_pt(sketch, ( hw_out, y_mm, z_center - dz_out)))
    p_out_l = pts.add(sk_pt(sketch, (-hw_out, y_mm, z_center - dz_out)))
    p_in_l = pts.add(sk_pt(sketch, (-hw, y_mm, z_center - dz_in)))
    p_in_r = pts.add(sk_pt(sketch, ( hw, y_mm, z_center - dz_in)))

    arcs.addByThreePoints(p_out_r, sk_pt(sketch, (0.0, y_mm, z_center + r_out)), p_out_l)
    lines.addByTwoPoints(p_out_l, p_in_l)
    arcs.addByThreePoints(p_in_l, sk_pt(sketch, (0.0, y_mm, z_center + r_in)), p_in_r)
    lines.addByTwoPoints(p_in_r, p_out_r)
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

    # Clean wipe of existing geometry (history preserved in versions/case_v15_safe_side_buttons.f3d)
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

    # Update user parameters for v16
    _set_param('cable_pocket_h', '40 mm', 'Extended +18 mm palm-grip pocket keeping full 25.8 mm USB-C boot inside')
    _set_param('usb_exit_d', '4.5 mm', 'Bottom lay-in U-slot & clamping tongue for 3.5 mm flexible USB-C cord')
    _set_param('joy_opening_d', '17 mm', 'Tighter snow-blocking opening passing Option 1 Ø 16 mm cup, retaining Ø 19.6 mm clip')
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
    with StepGuard('22 v16 bottom hinge and closed hex sockets'):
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
        cph = pv('cable_pocket_h')           # 40.0
        usb_d = pv('usb_exit_d')             # 4.5
        usb_y = pv('usb_exit_y')             # -9.9
        clr_xy = pv('clr_xy')                # 2.0
        clr_f = pv('clr_front')              # 2.0
        clr_top = pv('clr_top')              # 0.57
        cclr = pv('cradle_clr')              # 0.5
        bpg = pv('back_plunger_gap')         # 4.0
        jod = pv('joy_opening_d')            # 17.0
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
        in_z0 = -cph                         # -40.0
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
        z_latch_diaph_bot = 83.80            # top of deep 6-sided hex socket
        z_latch_hole_bot = 84.00             # 0.20 mm diaphragm + 4.00 mm solid top wall to Z=88.0
        hex_af = 5.66                        # snug anti-spin 6-sided closed M3 hex socket across-flats

        # Horizontal Bottom Hinge (Z = -45.0..-37.0 mm, M3 x 30 mm stainless bolt, 180 deg opposite Top Latch!)
        z_bot_dome = in_z0 - 5.0             # -45.0
        y_hinge = 12.10                      # 12.10 - 4.00 = +8.10 mm > +8.00 mm Grove Cable Keepout!
        z_hinge = -41.00                     # R_h = 4.00 mm -> rests flat on Z = -45.00 mm build plate!
        r_hinge = 4.00
        r_hclear = 4.70                      # > 4.329 mm max foot corner radius -> 0.0000 mm3 collision 0..360 deg!
        x_hbar = 16.50                       # 33.0 mm total width -> flush with rx=16.50 lower base
        x_hsplit_f = 9.70                    # Front outer knuckles: ±9.70..±16.50 (1.80 mm sealed wall outside Back cab!)
        x_hsplit_b = 9.30                    # Back center knuckle: -9.30..+9.30 (18.6 mm wide, 0.40 mm axial clr/side)
        x_hcbore_in = -13.30                 # 3.20 mm deep bolt-head counterbore (-16.50..-13.30)
        x_hhex_in = 12.50                    # 4.00 mm deep 6-sided hex nut pocket (+12.50..+16.50; -13.3+30 = +16.7!)

        # Guarded side-button specifications (unchanged from v15)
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
        # 2. SHELLS WITH BOTTOM HORIZONTAL M3 HINGE, ±X TONGUE-AND-GROOVE RAILS,
        #    AND 360-DEG CLOSED 6-SIDED TOP-LATCH HEX SOCKETS (ZERO SHELL SUPPORTS!)
        # ==============================================================
        z_base_taper = in_z0 + 2.0           # -38.0
        # Widened lower rx slightly (12.5 -> 16.5 mm = 33.0 mm) so the M3x30 bottom hinge sits 100% flush!
        front_stations = [
            (z_bot_dome,   16.5, 15.5),
            (z_base_taper, 16.6, 17.5),
            (-20.0,        17.0, 19.5),
            (0.0,          19.2, 22.0),
            (30.0,         19.0, 22.0),
            (63.0,         22.0, 22.0),
            (80.5,         19.5, 21.5),
            (z_top,        16.5, 20.5),
        ]
        back_stations = [
            (z_bot_dome,   16.5, 14.0),
            (z_base_taper, 16.6, 16.0),
            (-20.0,        17.0, 18.8),
            (0.0,          19.2, 22.5),
            (30.0,         19.0, 22.5),
            (63.0,         22.0, 24.5),
            (80.5,         19.5, 27.5),
            (z_top,        16.5, 29.5),
        ]

        back_outer_y_btn = 23.0
        rail_x = sw / 2.0 + cclr             # 12.5

        # ---- FRONT SHELL ----
        occ_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cf = occ_f.component
        cf.name = 'Front Shell'

        bf = _loft_stations(cf, front_stations, -1.0, 'f', 'front palm loft')
        bf.name = 'Front Shell'

        # Stepped Front Cavity + rear-only 45-deg attic (keeps 100% solid PETG around Y = -11.50 catch hex bosses!)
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

        # Rear-only 45-deg attic over Y = -7.2..0.0 (leaves short 9.8 mm flat bridge at Y = -17.0..-7.2 and full
        # 6.60 mm-deep solid PETG bosses around both top-latch hex sockets at X = ±6.985, Y = -11.50!)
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

        # Tighter Ø 17.0 mm snow-blocking joystick opening + Ø 28.0 mm C-clip pocket
        pl_fw = offset_y_plane(cf, '-26 mm', name='pl front joy cut')
        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front joy opening'
        add_circle(sk, (0.0, -26.0, z_joy), jod, 'joy_opening_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '11 mm', (0, 1, 0), participants=[bf], name='front joy opening')
        sk.isLightBulbOn = False

        pl_fpk_j = offset_y_plane(cf, '-16.0 mm', name='pl front joy flange pocket')
        sk = cf.sketches.add(pl_fpk_j)
        sk.name = 'sk front joy flange pocket'
        add_circle(sk, (0.0, -16.0, z_joy), 28.0)
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.9 mm', (0, -1, 0), participants=[bf], name='front joy flange pocket')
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
                    '7.0 mm', (sx, 0, 0), participants=[bf], name='f %s guide bore' % tag)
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

        # Full-length ±X seam interlock grooves on Front Shell (BOTH -X and +X, upper & lower spans!)
        #   - Upper grooves: |X| = 15.15..17.45 mm (2.30 mm wide), Y = -2.20..0.00 mm, Z = 1.50..72.50 mm (45-deg roof)
        #   - Lower grooves: |X| = 11.35..13.65 mm (2.30 mm wide), Y = -2.20..0.00 mm, Z = -31.50..-3.50 mm (45-deg roof)
        #   - Clear behind side-button pockets (Y <= -3.60 mm -> 1.40 mm solid wall!)
        seam_rail_spans = [
            ('low', 11.35, 2.30, -20.50, -3.50, -18.20, -4.20),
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

        # Bottom Horizontal Captive M3 Hinge on Front Shell (180 deg opposite Top Latch, ZERO supports!):
        #   - Left & Right flat-bottomed outer knuckles (X = -16.50..-7.30 and +7.30..+16.50)
        #     (Back Shell's center knuckle stays at Y >= +2.17 mm, already clear of Front Shell's Y = 0.00 split face!)
        #   - Teardrop Ø 3.45 mm horizontal pin bore, -X Ø 6.80 mm recessed bolt-head counterbore,
        #     and +X 4.20 mm-deep 6-sided closed horizontal M3 hex nut socket!
        for sname, x_in_k, sx in [('left', -x_hsplit_f, -1.0), ('right', x_hsplit_f, 1.0)]:
            pl_fk = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % x_in_k, name='pl f btm knuckle %s' % sname)
            sk_fk = cf.sketches.add(pl_fk)
            sk_fk.name = 'sk f btm knuckle %s' % sname
            _add_front_knuckle_yz(sk_fk, x_in_k, y_hinge, z_hinge, r_hinge, z_bot_dome)
            extrude(cf, profile_by_area(sk_fk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (x_hbar - x_hsplit_f), (sx, 0, 0), participants=[bf],
                    name='f btm knuckle %s' % sname)
            sk_fk.isLightBulbOn = False

        # Horizontal M3 pin bore through both Front knuckles
        pl_fhpin = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (-x_hbar - 0.5), name='pl f btm pin')
        sk_fhpin = cf.sketches.add(pl_fhpin)
        sk_fhpin.name = 'sk f btm pin'
        _add_teardrop_yz(sk_fhpin, -x_hbar - 0.5, y_hinge, z_hinge, h_pin)
        extrude(cf, profile_by_area(sk_fhpin), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (2.0 * x_hbar + 1.0), (1, 0, 0), participants=[bf], name='f btm pin bore')
        sk_fhpin.isLightBulbOn = False

        # -X recessed M3 socket-head counterbore (X = -16.50..-13.30 mm, Ø 6.80 mm teardrop-peaked)
        pl_fhcb = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (-x_hbar - 0.2), name='pl f btm head cbore')
        sk_fhcb = cf.sketches.add(pl_fhcb)
        sk_fhcb.name = 'sk f btm head cbore'
        _add_teardrop_yz(sk_fhcb, -x_hbar - 0.2, y_hinge, z_hinge, 6.80)
        extrude(cf, profile_by_area(sk_fhcb), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (abs(-x_hbar - x_hcbore_in) + 0.2), (1, 0, 0), participants=[bf],
                name='f btm head counterbore')
        sk_fhcb.isLightBulbOn = False

        # +X 360-deg 6-sided closed horizontal M3 hex nut socket (X = +12.30..+16.50 mm, 60-deg self-supporting roof!)
        pl_fhhex = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (x_hbar + 0.2), name='pl f btm hex')
        sk_fhhex = cf.sketches.add(pl_fhhex)
        sk_fhhex.name = 'sk f btm hex'
        add_poly(sk_fhhex, _hex_pts_yz(x_hbar + 0.2, y_hinge, z_hinge, hex_af))
        extrude(cf, profile_by_area(sk_fhhex), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % ((x_hbar - x_hhex_in) + 0.2), (-1, 0, 0), participants=[bf],
                name='f btm hex nut socket')
        sk_fhhex.isLightBulbOn = False

        # Top-mounted PATIKIL 1.5" catch plate holes on Front Shell (+Z top at Z = 88.0 mm):
        #   - 2 side-by-side Ø 3.5 mm M3 holes at X = ±6.985 mm, Y = -11.50 mm (Z = 84.0..88.0 mm, 4.0 mm wall)
        #   - 2 full 6.60 mm-deep (Z = 77.2..83.8 mm) 360-deg 6-sided closed 5.66 mm vertical hex sockets
        #     + 0.20 mm sacrificial bridge diaphragm (Z = 83.8..84.0 mm)!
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

        # Flush lower-back wrist-strap lug (Z = -45.0..-36.5 mm, Y = +14.0..+29.0 mm, ZERO overhang)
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

        # Bottom Horizontal Hinge on Back Shell:
        #   - Left & Right clearance pockets (X = ±4.90..±17.00) clearing Front Shell's outer knuckles
        #   - Wide flat-bottomed center knuckle (X = -4.90..+4.90) + teardrop Ø 3.45 mm horizontal pin bore!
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

        # Flat-bottomed USB-C clamping tongue on Back Shell (Z = -45.0..-40.1 mm, X = -1.95..+1.95 mm, Y = +2.5..-7.65 mm):
        #   - Sits dead-flat on Z = -45.00 mm build plate (ZERO overhang!), stays strictly below Z = -40.0 mm
        #     Grove Cable Keepout (0.000 mm3 overlap!), and drops straight down/back out the open bottom U-slot
        #     when Back Shell rotates open around (Y=+5.0, Z=-41.0) with 0.0000 mm3 collision!
        sk_ut = cb.sketches.add(pl_bt)
        sk_ut.name = 'sk b usb tongue'
        add_poly(sk_ut, _rect_xy(-1.95, 1.95, -7.65, 2.50, z_bot_dome))
        extrude(cb, profile_by_area(sk_ut), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '4.90 mm', (0, 0, 1), participants=[bb], name='b usb clamping tongue')
        sk_ut.isLightBulbOn = False

        # Support-free 2.3 x 4.2 mm hinge-swing relief bevel along Back Shell's bottom-front edge (Y=0, Z=-45..-40.8)
        # outside the X=±1.95 USB-C tongue so Back Shell swings 0..120 deg with 0.0000 mm3 collision!
        for sname, xb0, sx in [('left', -2.00, -1.0), ('right', 2.00, 1.0)]:
            pl_brf = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % xb0, name='pl b swing relief %s' % sname)
            sk_brf = cb.sketches.add(pl_brf)
            sk_brf.name = 'sk b swing relief %s' % sname
            add_poly(sk_brf, [
                (xb0, -0.50, z_bot_dome - 0.5),
                (xb0,  2.30, z_bot_dome - 0.5),
                (xb0, -0.50, -40.50),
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

        # Full-length ±X seam interlock tongues on Back Shell (built via NewBody + Combine Join so all 4 tongues
        # merge 100% into Back Shell as one single solid body!)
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

        # Top-mounted PATIKIL 1.5" toggle lever holes on Back Shell (+Z top at Z = 88.0 mm):
        #   - Internal nut-insertion gallery opening onto Back Shell's upper Y=0 split face (Z = 72.0..78.2 mm,
        #     X = -4.50..+4.50 mm = 9.0 mm clean bridge, Y = -0.20..+27.00 mm; completely sealed when closed!)
        #   - 2 in-line Ø 3.5 mm M3 holes at X = 0.0 mm, Y = +9.40 & +23.62 mm (Z = 84.0..88.0 mm, 4.0 mm wall)
        #   - 2 full 5.60 mm-deep (Z = 78.2..83.8 mm) 360-deg 6-sided closed 5.66 mm vertical hex sockets
        #     + 0.20 mm sacrificial bridge diaphragms (Z = 83.8..84.0 mm) — ZERO open side U-slots!
        z_bgal_bot = 72.00
        z_bgal_top = 78.20
        pl_bgal = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % z_bgal_bot, name='pl b top nut gallery')
        sk_bgal = cb.sketches.add(pl_bgal)
        sk_bgal.name = 'sk b top nut gallery'
        add_poly(sk_bgal, _rect_xy(-4.50, 4.50, -0.50, 27.00, z_bgal_bot))
        extrude(cb, profile_by_area(sk_bgal), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_bgal_top - z_bgal_bot), (0, 0, 1), participants=[bb],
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

            sk = cb.sketches.add(pl_btopx)
            sk.name = 'sk b top latch hex %d' % idx
            add_poly(sk, _hex_pts_xy(0.0, yh, hex_af, z_bgal_top - 0.2))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_latch_diaph_bot - (z_bgal_top - 0.2)), (0, 0, 1), participants=[bb],
                    name='b top latch hex %d' % idx)
            sk.isLightBulbOn = False

        # ==============================================================
        # 3A. ZERO-SUPPORT CUP-DOWN JOYSTICK CAP + SNAP-ON RETAINING C-CLIP (unchanged from v15)
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        y_neck_base = -14.0
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk joy cap v15 cup-down revolve'
        rev_pts = [
            (0.0, y_neck_base, z_joy + 0.00),
            (0.0, y_neck_base, z_joy + 3.45),
            (0.0, -14.35,      z_joy + 3.80),
            (0.0, -16.45,      z_joy + 3.80),
            (0.0, -17.15,      z_joy + 3.10),
            (0.0, -18.80,      z_joy + 3.10),
            (0.0, -18.80,      z_joy + 4.20),
            (0.0, -23.90,      z_joy + 4.20),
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
        f_rev.name = 'joy cap v15 revolve'
        bjc = f_rev.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk_rev.isLightBulbOn = False

        pl_js = offset_y_plane(cjc, '%f mm' % y_neck_base, name='pl joy v15 stem tip')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy v16 condom double-flat socket'
        prof_df = _add_double_flat_xz(sk, y_neck_base, z_joy, pv('joy_sock_d'), pv('joy_sock_flat'))
        extrude(cjc, prof_df, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3.15 mm', (0, -1, 0), participants=[bjc], name='joy v16 double-flat socket')
        sk.isLightBulbOn = False

        sock_rim_edges = [
            e for e in bjc.edges
            if abs(e.startVertex.geometry.y / MM - y_neck_base) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_neck_base) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM,
                           e.startVertex.geometry.z / MM - z_joy) < 2.8
        ]
        _add_chamfer(cjc, sock_rim_edges, '0.45 mm', 'joy v16 socket entry chamfer')

        occ_rc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        crc = occ_rc.component
        crc.name = 'Joystick Retaining Clip'

        y_clip0 = -18.70
        clip_t = 1.40
        pl_rc = offset_y_plane(crc, '%f mm' % y_clip0, name='pl joy retaining clip')
        sk_rc = crc.sketches.add(pl_rc)
        sk_rc.name = 'sk joy retaining clip'
        prof_rc = _add_c_clip_xz(sk_rc, y_clip0, z_joy, 9.80, 3.20, 5.00)
        f_rc = extrude(crc, prof_rc, adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                       '%f mm' % clip_t, (0, 1, 0), name='joy retaining clip extrude')
        brc = f_rc.bodies.item(0)
        brc.name = 'Joystick Retaining Clip'
        sk_rc.isLightBulbOn = False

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
        # 5. FRONT M5 BUTTON (BUTTON A) — TWO SWAPPABLE ZERO-SUPPORT HATS (unchanged)
        # ==============================================================
        m5_y_in = -16.6
        m5_ft = 1.2
        m5_y_sh0 = m5_y_in - m5_ft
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

        # ==============================================================
        # 6. TWO CAPTIVE ZERO-SUPPORT SIDE BUTTON PLUNGERS (unchanged from v15)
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

    group_since(start, '22 v16 bottom hinge and closed hex sockets')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
