# Step 22 (v13): Stepped Open-Center Shirt Ring (Matched to Official VibraForge Ring.stl) + Slimmer 16.90 mm Garmin Caps!
#   - Measured official VibraForge LRAX/LRAZ Enclosure.stl & Ring.stl:
#       * Stock puck lower nose: Ø 19.20 mm (Ø 19.30 mm snap bead at Z=0.90..1.40) x 3.00 mm tall,
#         sharp horizontal step at Z=3.00 mm to Ø 20.50 mm (20.33 mm caliper-measured) upper cylinder.
#       * Official Ring.stl: Ø 19.40 mm bore x 2.80 mm tall (lets puck nose project 0.20 mm into fabric).
#   - Pod Garmin Shirt Base (x5 identical, 42.8 x 5.64 mm, right-side-up zero supports):
#       * Replaces the closed 0.80 mm floor with a STEPPED OPEN BORE: Ø 19.60 mm through-hole (Z=0..2.80 mm,
#         +0.30 mm easy-slip clearance over 19.30 mm bead + 0.4 mm 45 deg bottom chamfer) stepping out at
#         Z=2.80 mm to Ø 21.20 mm (Z=2.80..5.55 mm). Puck upper shoulder lands solidly on the 360 deg PETG shelf
#         while its smooth bottom nose sits 0.20 mm proud directly against the base-layer shirt!
#   - Pod Garmin Mid Cap (x2) & Pod Garmin End Cap (x3) (upside-down dead-flat on Z=0, zero supports):
#       * Lowered 1.00 mm to match the deeper-seated puck (puck top Z=13.70 mm -> ceiling Z=13.95 mm,
#         outer cap top Z=16.90 mm, still 2.95 mm roof behind the 1.0 mm inset -> arrow!).
#       * Keeps v12 8.0 mm full-drop plug bays (Z=2.15..11.15 mm) & 3.8 mm rounded S-jog wire channels
#         (Z=5.95..11.15 mm), centered over the puck's Z=6.40..9.90 mm JST-SH port cutouts.
#
# Way back to v12 (closed 0.80 mm saucer): open vibraforge_v12_garmin_wide_plug.f3d.


def _set_param(name, expr, comment=''):
    p = design.userParameters.itemByName(name)
    if p is None:
        design.userParameters.add(name, vi(expr), 'mm', comment)
    else:
        p.expression = expr
        if comment:
            p.comment = comment


def _rect_xy(x0, x1, y0, y1, z=0.0):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def _add_rounded_rect_xy(sketch, cx, cy, w, h, r, z=0.0):
    hw, hh = w / 2.0, h / 2.0
    r = min(r, hw - 0.1, hh - 0.1)
    x0, x1 = cx - hw, cx + hw
    y0, y1 = cy - hh, cy + hh
    pts = sketch.sketchPoints
    p_br_b = pts.add(sk_pt(sketch, (x1 - r, y0,     z)))
    p_br_r = pts.add(sk_pt(sketch, (x1,     y0 + r, z)))
    p_tr_r = pts.add(sk_pt(sketch, (x1,     y1 - r, z)))
    p_tr_t = pts.add(sk_pt(sketch, (x1 - r, y1,     z)))
    p_tl_t = pts.add(sk_pt(sketch, (x0 + r, y1,     z)))
    p_tl_l = pts.add(sk_pt(sketch, (x0,     y1 - r, z)))
    p_bl_l = pts.add(sk_pt(sketch, (x0,     y0 + r, z)))
    p_bl_b = pts.add(sk_pt(sketch, (x0 + r, y0,     z)))
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    d = r * (1.0 - math.sqrt(0.5))
    lines.addByTwoPoints(p_bl_b, p_br_b)
    arcs.addByThreePoints(p_br_b, sk_pt(sketch, (x1 - d, y0 + d, z)), p_br_r)
    lines.addByTwoPoints(p_br_r, p_tr_r)
    arcs.addByThreePoints(p_tr_r, sk_pt(sketch, (x1 - d, y1 - d, z)), p_tr_t)
    lines.addByTwoPoints(p_tr_t, p_tl_t)
    arcs.addByThreePoints(p_tl_t, sk_pt(sketch, (x0 + d, y1 - d, z)), p_tl_l)
    lines.addByTwoPoints(p_tl_l, p_bl_l)
    arcs.addByThreePoints(p_bl_l, sk_pt(sketch, (x0 + d, y0 + d, z)), p_bl_b)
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


def _cut_clip_bay(base_comp, base_body, lid_comp, lid_body,
                  axis, sign_out, edge_pos, center_along,
                  bay_w, spine_d, jaw_d, z_bot_ledge, z_lid_shelf, z_lid_top, tag,
                  cut_spine=True):
    hw = bay_w / 2.0

    def _box_rect(d0, d1, z):
        p0 = edge_pos - sign_out * d0
        p1 = edge_pos - sign_out * d1
        lo, hi = min(p0, p1), max(p0, p1)
        if axis == 'y':
            return _rect_xy(center_along - hw, center_along + hw, lo, hi, z)
        else:
            return _rect_xy(lo, hi, center_along - hw, center_along + hw, z)

    if cut_spine:
        sk = base_comp.sketches.add(base_comp.xYConstructionPlane)
        sk.name = 'sk %s b spine' % tag
        add_poly(sk, _box_rect(-1.5, spine_d, 0.0))
        extrude(base_comp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '15 mm', (0, 0, 1), participants=[base_body], name='%s base spine recess' % tag)
        sk.isLightBulbOn = False

    sk = base_comp.sketches.add(base_comp.xYConstructionPlane)
    sk.name = 'sk %s b jaw' % tag
    add_poly(sk, _box_rect(-1.5, jaw_d, 0.0))
    extrude(base_comp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % z_bot_ledge, (0, 0, 1), participants=[base_body], name='%s base jaw bay' % tag)
    sk.isLightBulbOn = False

    if cut_spine:
        pl_l0 = offset_plane(lid_comp, lid_comp.xYConstructionPlane, '%f mm' % (z_bot_ledge + 1.0),
                             name='pl %s l spine' % tag)
        sk = lid_comp.sketches.add(pl_l0)
        sk.name = 'sk %s l spine' % tag
        add_poly(sk, _box_rect(-1.5, spine_d, z_bot_ledge + 1.0))
        extrude(lid_comp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_lid_top - z_bot_ledge + 2.0), (0, 0, 1), participants=[lid_body],
                name='%s lid spine recess' % tag)
        sk.isLightBulbOn = False

    pl_l1 = offset_plane(lid_comp, lid_comp.xYConstructionPlane, '%f mm' % z_lid_shelf,
                         name='pl %s l jaw' % tag)
    sk = lid_comp.sketches.add(pl_l1)
    sk.name = 'sk %s l jaw' % tag
    add_poly(sk, _box_rect(-1.5, jaw_d, z_lid_shelf))
    extrude(lid_comp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (z_lid_top - z_lid_shelf + 2.0), (0, 0, 1), participants=[lid_body],
            name='%s lid jaw bay' % tag)
    sk.isLightBulbOn = False

    sk = lid_comp.sketches.add(pl_l1)
    sk.name = 'sk %s l detent' % tag
    add_poly(sk, _box_rect(jaw_d - 2.0, jaw_d - 0.2, z_lid_shelf))
    extrude(lid_comp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '0.70 mm', (0, 0, -1), participants=[lid_body], name='%s lid detent notch' % tag)
    sk.isLightBulbOn = False


def _build_c_clip(comp_name, edge_y, sign_out, x_center, clip_w, spine_t, jaw_reach,
                  z_bot_ledge, z_lid_shelf, jaw_t):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cc = occ.component
    cc.name = comp_name

    x0 = x_center - clip_w / 2.0
    pl_yz = offset_plane(cc, cc.yZConstructionPlane, '%f mm' % x0, name='pl %s yz' % comp_name)
    sk = cc.sketches.add(pl_yz)
    sk.name = 'sk %s profile' % comp_name

    y_out = edge_y
    y_sp = edge_y - sign_out * spine_t
    y_det0 = edge_y - sign_out * (jaw_reach - 1.75)
    y_det1 = edge_y - sign_out * (jaw_reach - 0.45)
    y_tip = edge_y - sign_out * jaw_reach

    z_b0 = z_bot_ledge - jaw_t - 0.05
    z_b1 = z_bot_ledge - 0.05
    z_t0 = z_lid_shelf + 0.05
    z_t1 = z_lid_shelf + jaw_t + 0.05
    z_dn = z_lid_shelf - 0.55

    pts = [
        (x0, y_out,  z_b0 + 0.4),
        (x0, y_out - sign_out * 0.4, z_b0),
        (x0, y_tip + sign_out * 0.4, z_b0),
        (x0, y_tip,  z_b0 + 0.4),
        (x0, y_tip,  z_b1),
        (x0, y_sp,   z_b1),
        (x0, y_sp,   z_t0),
        (x0, y_det0, z_t0),
        (x0, y_det0 - sign_out * 0.30, z_dn),
        (x0, y_det1 + sign_out * 0.30, z_dn),
        (x0, y_det1, z_t0),
        (x0, y_tip,  z_t0),
        (x0, y_tip,  z_t1 - 0.4),
        (x0, y_tip + sign_out * 0.4, z_t1),
        (x0, y_out - sign_out * 0.4, z_t1),
        (x0, y_out,  z_t1 - 0.4),
    ]
    add_poly(sk, pts)
    f = extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                '%f mm' % clip_w, (1, 0, 0), name='%s body' % comp_name)
    b = f.bodies.item(0)
    b.name = comp_name
    sk.isLightBulbOn = False
    return b


def _make_radial_plane(comp, px, py, theta_deg, name):
    """Create a vertical construction plane through Z-axis at (px, py) at exact angle theta_deg (CCW from +X)."""
    pl_yz = offset_plane(comp, comp.yZConstructionPlane, '%f mm' % px, name='pl %s yzref' % name)
    sk_ax = comp.sketches.add(pl_yz)
    sk_ax.name = 'sk %s zaxis' % name
    z_line = sk_ax.sketchCurves.sketchLines.addByTwoPoints(
        sk_pt(sk_ax, (px, py, 0.0)), sk_pt(sk_ax, (px, py, 20.0))
    )
    sk_ax.isLightBulbOn = False

    delta = theta_deg - 90.0
    planes = comp.constructionPlanes
    pin = planes.createInput()
    pin.setByAngle(z_line, vi('%f deg' % delta), pl_yz)
    pl = planes.add(pin)
    pl.name = name

    rad_v = adsk.core.Vector3D.create(math.cos(math.radians(theta_deg)),
                                      math.sin(math.radians(theta_deg)), 0.0)
    if abs(pl.geometry.normal.dotProduct(rad_v)) > 0.05:
        pl.deleteMe()
        pin2 = planes.createInput()
        pin2.setByAngle(z_line, vi('%f deg' % (-delta)), pl_yz)
        pl = planes.add(pin2)
        pl.name = name
    return pl, z_line


def _sweep_helical_arc_lug(comp, target_body, px, py, r_path, theta_start_deg, theta_span_deg,
                           z_start, pitch, rz_poly, name, sk_prefix):
    """Sweep a 45 deg bayonet wedge cross-section along a right-hand helical arc (CCW = +Z)!
    - `rz_poly` is a list of (r, z_abs) points evaluated at `theta_start_deg`!
    - Creates a vertical radial plane at `theta_start_deg`, sketches `rz_poly` on it, and sweeps along
      a smooth 3D helical spline from `theta_start_deg` to `theta_start_deg + theta_span_deg`.
    """
    pl_rad, _ = _make_radial_plane(comp, px, py, theta_start_deg, 'pl %s rad' % sk_prefix)

    # 3D helical spline path (12 sample points over ~40 deg -> smooth to < 0.001 mm)
    sk_path = comp.sketches.add(comp.xYConstructionPlane)
    sk_path.name = 'sk %s helix' % sk_prefix
    n_pts = 12
    oc = adsk.core.ObjectCollection.create()
    for i in range(n_pts + 1):
        frac = float(i) / float(n_pts)
        th_deg = theta_start_deg + theta_span_deg * frac
        th = math.radians(th_deg)
        x = px + r_path * math.cos(th)
        y = py + r_path * math.sin(th)
        z = z_start + pitch * (theta_span_deg * frac / 360.0)
        oc.add(P(x, y, z))
    spline = sk_path.sketchCurves.sketchFittedSplines.add(oc)
    sk_path.isLightBulbOn = False

    # Cross-section on radial plane at theta_start_deg
    ux = math.cos(math.radians(theta_start_deg))
    uy = math.sin(math.radians(theta_start_deg))
    sk_prof = comp.sketches.add(pl_rad)
    sk_prof.name = 'sk %s prof' % sk_prefix
    add_poly(sk_prof, [(px + r * ux, py + r * uy, z) for (r, z) in rz_poly])
    sk_prof.isLightBulbOn = False

    path = comp.features.createPath(spline, False)
    sweeps = comp.features.sweepFeatures
    sin = sweeps.createInput(profile_by_area(sk_prof), path, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    sin.orientation = adsk.fusion.SweepOrientationTypes.PerpendicularOrientationType
    sin.participantBodies = [target_body]
    f = sweeps.add(sin)
    f.name = name
    return f


def _revolve_sector_on_plane(comp, target_body, plane, axis_line, poly_pts, half_angle_deg, name, sk_name):
    sk = comp.sketches.add(plane)
    sk.name = sk_name
    add_poly(sk, poly_pts)
    revs = comp.features.revolveFeatures
    rin = revs.createInput(profile_by_area(sk), axis_line, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    rin.participantBodies = [target_body]
    rin.setAngleExtent(True, vi('%f deg' % half_angle_deg))
    f = revs.add(rin)
    f.name = name
    sk.isLightBulbOn = False
    return f


def _build_shirt_base(comp_name, body_name, px, py, ring_bore_d, ring_shelf_z, flange_d, flange_t, sew_d, bay_pitch):
    """Build ultra-flat 5.55 mm Stepped Open-Center Sewn-On Shirt Ring (100% IDENTICAL for all 5 shirt positions!).
    Prints RIGHT-SIDE-UP flat on Z=0 with ZERO SUPPORTS!
    """
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cpb = occ.component
    cpb.name = comp_name

    r_in = 10.60                         # Ø 21.2 mm smooth saucer pocket (0.35 mm/side around 20.5 puck!)
    r_rim = 12.80                        # Ø 25.6 mm rim OD (2.20 mm sturdy wall)
    r_lug = 14.50                        # 1.70 mm outward 45 deg helical bayonet lug
    z_rim_top = 5.55                     # ultra-flat 5.55 mm height — like a flat coat button in laundry!

    # 1. Smooth circular sewing flange (Ø 42.8 x 2.0 mm)
    sk = cpb.sketches.add(cpb.xYConstructionPlane)
    sk.name = 'sk %s flange' % comp_name
    add_circle(sk, (px, py, 0.0), flange_d, 'v7_flange_d')
    f = extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                'v7_flange_t', (0, 0, 1), name='%s sewing flange' % comp_name)
    bpb = f.bodies.item(0)
    bpb.name = body_name
    sk.isLightBulbOn = False

    # 2. Low smooth saucer rim (R = 12.80 mm, Z = 0..5.55 mm)
    sk = cpb.sketches.add(cpb.xYConstructionPlane)
    sk.name = 'sk %s rim' % comp_name
    add_circle(sk, (px, py, 0.0), r_rim * 2.0)
    extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
            '%f mm' % z_rim_top, (0, 0, 1), participants=[bpb], name='%s saucer rim' % comp_name)
    sk.isLightBulbOn = False

    # 3. 8x CHAFE-FREE sewing/basting holes (Ø 2.8 mm on R = 18.6 mm -> clear OUTSIDE R=16.9 Cap skirt!)
    sk_sew = cpb.sketches.add(cpb.xYConstructionPlane)
    sk_sew.name = 'sk %s sew holes' % comp_name
    for i in range(8):
        rad = math.radians(i * 45.0 + 22.5)
        hx = px + 18.60 * math.cos(rad)
        hy = py + 18.60 * math.sin(rad)
        add_circle(sk_sew, (hx, hy, 0.0), sew_d)
    sew_profs = adsk.core.ObjectCollection.create()
    for p in sk_sew.profiles:
        sew_profs.add(p)
    extrude(cpb, sew_profs, adsk.fusion.FeatureOperations.CutFeatureOperation,
            '3.0 mm', (0, 0, 1), participants=[bpb], name='%s 8x sewing holes' % comp_name)
    sk_sew.isLightBulbOn = False

    # Subtle -X sew-orientation notch on outer flange edge so all 5 identical saucers align cleanly!
    sk = cpb.sketches.add(cpb.xYConstructionPlane)
    sk.name = 'sk %s input notch' % comp_name
    add_circle(sk, (px - flange_d / 2.0, py, 0.0), 2.8)
    extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '3.0 mm', (0, 0, 1), participants=[bpb], name='%s -X orientation notch' % comp_name)
    sk.isLightBulbOn = False

    # Chafe-free 0.6 mm 45 deg bottom chamfers + 0.6 mm smooth top fillets on ALL 8 sewing holes!
    sew_bot_edges = [
        e for e in bpb.edges
        if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
        and abs(e.geometry.radius / MM - sew_d / 2.0) < 0.08
        and abs(e.boundingBox.minPoint.z / MM) < 0.05
        and abs(e.boundingBox.maxPoint.z / MM) < 0.05
    ]
    _add_chamfer(cpb, sew_bot_edges, '0.6 mm', '%s sew hole bottom chafe chamfer' % comp_name)

    sew_top_edges = [
        e for e in bpb.edges
        if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
        and abs(e.geometry.radius / MM - sew_d / 2.0) < 0.08
        and abs(e.boundingBox.minPoint.z / MM - flange_t) < 0.05
        and abs(e.boundingBox.maxPoint.z / MM - flange_t) < 0.05
    ]
    _add_fillet(cpb, sew_top_edges, '0.6 mm', '%s sew hole top chafe fillet' % comp_name)

    # Smooth 0.7 mm outer flange top-rim comfort fillet (snag-free in wash!)
    fl_edges = [
        e for e in bpb.edges
        if abs(e.boundingBox.minPoint.z / MM - flange_t) < 0.05
        and abs(e.boundingBox.maxPoint.z / MM - flange_t) < 0.05
        and e.geometry.curveType in (adsk.core.Curve3DTypes.Circle3DCurveType,
                                     adsk.core.Curve3DTypes.Arc3DCurveType)
        and e.geometry.radius / MM > 19.5
    ]
    _add_fillet(cpb, fl_edges, '0.7 mm', '%s flange comfort fillet' % comp_name)

    # 4. Stepped open center bore (matched to official VibraForge Ring.stl!):
    #    - Lower through-hole: Ø 19.60 mm (Z = 0..2.80 mm) -> lets Ø 19.20/19.30 mm puck nose sit directly on shirt!
    #    - Rigid landing shelf at Z = 2.80 mm -> steps outward to Ø 21.20 mm (Z = 2.80..5.55 mm, zero overhangs!).
    sk = cpb.sketches.add(cpb.xYConstructionPlane)
    sk.name = 'sk %s open nose bore' % comp_name
    add_circle(sk, (px, py, 0.0), ring_bore_d, 'ring_bore_d')
    extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (z_rim_top + 0.5), (0, 0, 1), participants=[bpb],
            name='%s open nose through-hole' % comp_name)
    sk.isLightBulbOn = False

    # 0.4 mm 45 deg bottom chamfer on the Ø 19.60 mm bore at Z=0 (eliminates elephant's foot, smooth on shirt!)
    bore_bot_edges = [
        e for e in bpb.edges
        if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
        and abs(e.geometry.radius / MM - ring_bore_d / 2.0) < 0.08
        and abs(e.boundingBox.minPoint.z / MM) < 0.05
        and abs(e.boundingBox.maxPoint.z / MM) < 0.05
    ]
    _add_chamfer(cpb, bore_bot_edges, '0.4 mm', '%s nose bore bottom chamfer' % comp_name)

    pl_sh = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % ring_shelf_z, name='pl %s shelf' % comp_name)
    sk = cpb.sketches.add(pl_sh)
    sk.name = 'sk %s upper puck pocket' % comp_name
    add_circle(sk, (px, py, ring_shelf_z), r_in * 2.0)
    extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (z_rim_top - ring_shelf_z + 0.5), (0, 0, 1), participants=[bpb],
            name='%s stepped upper puck pocket' % comp_name)
    sk.isLightBulbOn = False

    # 5. 2x 45 deg Support-Free HELICAL WEDGE Outward Bayonet Lugs ([68..110 deg] & [248..290 deg])
    #    Helical pitch = 5.60 mm/turn -> +0.653 mm rise across 42 deg! Draws Cap DOWN tight as you twist CW!
    #    At theta_start (68 / 248 deg): 45 deg ramp (12.80, 2.50) -> (14.50, 4.20), vertical to 4.90 mm!
    lug_poly = [
        (r_rim - 0.60, 2.50),
        (r_rim,        2.50),
        (r_lug,        4.20),
        (r_lug,        4.90),
        (r_rim - 0.60, 4.90),
    ]
    for th0, ltag in [(68.0, 'posY'), (248.0, 'negY')]:
        _sweep_helical_arc_lug(cpb, bpb, px, py, r_rim, th0, 42.0, 2.50, bay_pitch, lug_poly,
                               '%s helical lug %s' % (comp_name, ltag), '%s hlug %s' % (comp_name, ltag))

    # 6. 2x Clockwise Hard-Stop Ribs ([63..68 deg] & [243..248 deg], sitting directly on Z=2.00 flange -> 0 overhang!)
    pl_stop, z_line_stop = _make_radial_plane(cpb, px, py, 65.5, 'pl %s stop' % comp_name)
    ux = math.cos(math.radians(65.5))
    uy = math.sin(math.radians(65.5))
    for sgn, stag in [(1.0, 'posY'), (-1.0, 'negY')]:
        pts_s = [
            (px + sgn * (r_rim - 0.60) * ux, py + sgn * (r_rim - 0.60) * uy, flange_t - 0.2),
            (px + sgn * r_lug * ux,          py + sgn * r_lug * uy,          flange_t - 0.2),
            (px + sgn * r_lug * ux,          py + sgn * r_lug * uy,          4.90),
            (px + sgn * (r_rim - 0.60) * ux, py + sgn * (r_rim - 0.60) * uy, 4.90),
        ]
        _revolve_sector_on_plane(cpb, bpb, pl_stop, z_line_stop, pts_s, 2.5,
                                 '%s hard stop %s' % (comp_name, stag), 'sk %s stop %s' % (comp_name, stag))

    # 7. 2x Anti-Vibration Detent Beads (112.5 deg & 292.5 deg, sitting on Z=2.00 flange -> 0 overhang!)
    #    R_det = 13.45 mm -> 0.30 mm crisp elastic click past R=13.15 Cap hook; 0.0000 mm3 overlap locked!
    pl_det, z_line_det = _make_radial_plane(cpb, px, py, 112.5, 'pl %s det' % comp_name)
    dx = math.cos(math.radians(112.5))
    dy = math.sin(math.radians(112.5))
    r_det = r_rim + 0.65  # 13.45 mm
    for sgn, dtag in [(1.0, 'posY'), (-1.0, 'negY')]:
        pts_d = [
            (px + sgn * (r_rim - 0.60) * dx, py + sgn * (r_rim - 0.60) * dy, flange_t - 0.2),
            (px + sgn * r_det * dx,          py + sgn * r_det * dy,          flange_t - 0.2),
            (px + sgn * r_det * dx,          py + sgn * r_det * dy,          3.50),
            (px + sgn * (r_rim - 0.60) * dx, py + sgn * (r_rim - 0.60) * dy, 3.50),
        ]
        _revolve_sector_on_plane(cpb, bpb, pl_det, z_line_det, pts_d, 2.2,
                                 '%s detent bead %s' % (comp_name, dtag), 'sk %s det %s' % (comp_name, dtag))

    return bpb


def _build_twist_cap(comp_name, body_name, px, py, has_out, puck_d, puck_h, puck_clr, puck_z0, jst_w, bay_pitch):
    """Build 1-Piece Twist Armor Cap w/ Built-In Wire Ears & Nested Motor Puck Cradle!
    Prints UPSIDE-DOWN dead-flat on Z=0 with ZERO SUPPORTS (dome + ears both flat on bed!).
    """
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cc = occ.component
    cc.name = comp_name

    port_sides = [('in', -1.0), ('out', 1.0)] if has_out else [('in', -1.0)]
    r_puck_in = puck_d / 2.0 + puck_clr  # 10.415 mm (Ø 20.83 mm)
    r_cap_in = 14.80                     # 0.30 mm radial clearance over Base R=14.50 helical lugs!
    r_cap_out = 16.90                    # Ø 33.8 mm sleek dome OD (2.10 mm sturdy skirt wall!)
    r_hook_in = 13.15                    # 0.35 mm radial clearance to Base rim; 1.35 mm radial engagement!

    z_skirt_bot = 2.15                   # 0.15 mm clear above Z=2.00 sewing flange when wedged locked!
    z_ear_bot = 5.95                     # 0.40 mm clear above Z=5.55 saucer rim at ALL twist angles!
    z_puck_ceil = puck_z0 + puck_h + 0.05  # 13.95 mm (-1.00 mm vs v12; 0.25 mm above 13.70 physical puck top!)
    z_cap_top = z_puck_ceil + 2.95         # 16.90 mm (2.95 mm roof -> 1.95 mm solid PETG under 1.0 mm inset -> arrow!)

    # 1. Main armor cylinder (Z = 2.15..16.80 mm, Ø 33.8 mm)
    pl_b = offset_plane(cc, cc.xYConstructionPlane, '%f mm' % z_skirt_bot, name='pl %s skirt' % comp_name)
    sk = cc.sketches.add(pl_b)
    sk.name = 'sk %s dome' % comp_name
    add_circle(sk, (px, py, z_skirt_bot), r_cap_out * 2.0)
    f = extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                '%f mm' % (z_cap_top - z_skirt_bot), (0, 0, 1), name='%s armor dome' % comp_name)
    bc = f.bodies.item(0)
    bc.name = body_name
    sk.isLightBulbOn = False

    # 2. Built-in wire-holding side ears (Z = 5.95..16.80 mm -> starts DEAD-FLAT on Z=0 when upside-down!)
    pl_eb = offset_plane(cc, cc.xYConstructionPlane, '%f mm' % z_ear_bot, name='pl %s ear bot' % comp_name)
    for label, sign_x in port_sides:
        sk = cc.sketches.add(pl_eb)
        sk.name = 'sk %s ear %s' % (comp_name, label)
        ear_cx = px + sign_x * 17.0
        prof_e = _add_rounded_rect_xy(sk, ear_cx, py, 15.0, 13.8, 3.2, z_ear_bot)
        extrude(cc, prof_e, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (z_cap_top - z_ear_bot), (0, 0, 1), participants=[bc],
                name='%s wire ear %s' % (comp_name, label))
        sk.isLightBulbOn = False

    # 3. 45 deg top outer perimeter chamfer (0.60 mm) so upside-down print starts cleanly with zero lip sag!
    top_edges = [
        e for e in bc.edges
        if abs(e.boundingBox.minPoint.z / MM - z_cap_top) < 0.05
        and abs(e.boundingBox.maxPoint.z / MM - z_cap_top) < 0.05
    ]
    _add_chamfer(cc, top_edges, '0.6 mm', '%s top rim chamfer' % comp_name)

    # 4. Internal bores (zero overhangs when printed upside-down!):
    #    - Lower bayonet skirt bore: Ø 29.6 mm (R=14.80), Z = 2.15..5.95 mm
    #    - Upper stock puck cradle:  Ø 21.0 mm (R=10.50), Z = 5.95..13.85 mm
    sk = cc.sketches.add(pl_b)
    sk.name = 'sk %s skirt bore' % comp_name
    add_circle(sk, (px, py, z_skirt_bot), r_cap_in * 2.0)
    extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (z_ear_bot - z_skirt_bot), (0, 0, 1), participants=[bc],
            name='%s bayonet skirt bore' % comp_name)
    sk.isLightBulbOn = False

    sk = cc.sketches.add(pl_eb)
    sk.name = 'sk %s puck cradle' % comp_name
    add_circle(sk, (px, py, z_ear_bot), r_puck_in * 2.0)
    extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (z_puck_ceil - z_ear_bot), (0, 0, 1), participants=[bc],
            name='%s motor puck cradle' % comp_name)
    sk.isLightBulbOn = False

    # 2x gentle internal puck-retention ribs (+Y/-Y inside Ø 20.83 cradle, tip at R=10.24 -> 0.075 mm clear of
    # measured R=10.165 puck in CAD; gentle thumb-press friction in PETG so puck stays nested when lifted!)
    for sy, rtag in [(1.0, 'posY'), (-1.0, 'negY')]:
        sk = cc.sketches.add(pl_eb)
        sk.name = 'sk %s grip rib %s' % (comp_name, rtag)
        add_circle(sk, (px, py + sy * (r_puck_in + 0.32), z_ear_bot), 1.0)
        extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (z_puck_ceil - z_ear_bot - 0.5), (0, 0, 1), participants=[bc],
                name='%s puck grip rib %s' % (comp_name, rtag))
        sk.isLightBulbOn = False

    # 5. Open-bottomed widened plug shelter (8.0 mm wide for 7.0 mm plug, R=17.6 mm, Z=2.15..11.15 straight
    #    through lower skirt so already-plugged-in motor + 7.0 mm plugs drop straight in!) + 3.8 mm S-jog!
    for label, sign_x in port_sides:
        x0_u = px + sign_x * (r_puck_in - 0.8)
        x1_u = px + sign_x * 17.6
        sk = cc.sketches.add(pl_b)
        sk.name = 'sk %s plug bay %s' % (comp_name, label)
        add_poly(sk, _rect_xy(min(x0_u, x1_u), max(x0_u, x1_u), py - 4.0, py + 4.0, z_skirt_bot))
        extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '9.00 mm', (0, 0, 1), participants=[bc], name='%s plug shelter %s' % (comp_name, label))
        sk.isLightBulbOn = False

        xs0 = px + sign_x * 17.2
        xs1 = px + sign_x * 19.8
        xs2 = px + sign_x * 22.1
        xs3 = px + sign_x * 25.4
        hw_c = jst_w / 2.0  # 1.90 mm -> 3.80 mm caliper cord slot
        jog = 1.25
        sk = cc.sketches.add(pl_eb)
        sk.name = 'sk %s wire slot %s' % (comp_name, label)
        poly_s = [
            (xs0, py - hw_c,       z_ear_bot),
            (xs1, py - hw_c + jog, z_ear_bot),
            (xs2, py - hw_c + jog, z_ear_bot),
            (xs3, py - hw_c,       z_ear_bot),
            (xs3, py + hw_c,       z_ear_bot),
            (xs2, py + hw_c + jog, z_ear_bot),
            (xs1, py + hw_c + jog, z_ear_bot),
            (xs0, py + hw_c,       z_ear_bot),
        ]
        add_poly(sk, poly_s)
        extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5.20 mm', (0, 0, 1), participants=[bc], name='%s wire S-channel %s' % (comp_name, label))
        sk.isLightBulbOn = False

    wire_vert_edges = [
        e for e in bc.edges
        if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
        and abs(e.boundingBox.minPoint.z / MM - z_ear_bot) < 0.08
        and abs(e.boundingBox.maxPoint.z / MM - (z_ear_bot + 5.20)) < 0.10
        and abs(e.boundingBox.minPoint.x / MM - e.boundingBox.maxPoint.x / MM) < 0.05
        and abs(e.boundingBox.minPoint.y / MM - e.boundingBox.maxPoint.y / MM) < 0.05
        and abs(e.boundingBox.minPoint.x / MM - px) > 16.5
        and abs(e.boundingBox.minPoint.y / MM - py) < 5.5
    ]
    _add_fillet(cc, wire_vert_edges, '0.7 mm', '%s wire channel smooth corners' % comp_name)

    # 6. 2x Matching 45 deg HELICAL Inward Bayonet Hooks ([70..108 deg] & [250..288 deg], pitch=5.60 mm!)
    #    At theta=70 deg: bottom rim=2.15, nose up to 2.73 at R=13.15, 45 deg ramp to 4.38 at R=14.80!
    #    Vertical clearance to Base helical lug = +0.15 mm (0.11 mm normal -> zero-rattle wedged PETG lock!).
    hook_poly = [
        (r_cap_in + 0.60, z_skirt_bot),
        (r_hook_in,       z_skirt_bot),
        (r_hook_in,       2.73),
        (r_cap_in,        4.38),
        (r_cap_in + 0.60, 4.38),
    ]
    for th0, htag in [(70.0, 'posY'), (250.0, 'negY')]:
        _sweep_helical_arc_lug(cc, bc, px, py, r_cap_in, th0, 38.0, z_skirt_bot, bay_pitch, hook_poly,
                               '%s helical hook %s' % (comp_name, htag), '%s hhk %s' % (comp_name, htag))

    # 7. Bold 1.0 mm deep INSET tactile -> arrow on flat top + 1.0 mm inset -X input bar on -X ear!
    #    Both sit in the flat Z=16.80 roof -> Cap prints upside-down dead-flat on Z=0 with zero supports!
    pl_top = offset_plane(cc, cc.xYConstructionPlane, '%f mm' % z_cap_top, name='pl %s top' % comp_name)
    sk = cc.sketches.add(pl_top)
    sk.name = 'sk %s inset arrow' % comp_name
    add_poly(sk, [
        (px - 7.5, py - 1.7, z_cap_top),
        (px + 1.0, py - 1.7, z_cap_top),
        (px + 1.0, py - 4.3, z_cap_top),
        (px + 8.0, py + 0.0, z_cap_top),
        (px + 1.0, py + 4.3, z_cap_top),
        (px + 1.0, py + 1.7, z_cap_top),
        (px - 7.5, py + 1.7, z_cap_top),
    ])
    extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '1.0 mm', (0, 0, -1), participants=[bc], name='%s inset tactile arrow' % comp_name)
    sk.isLightBulbOn = False

    sk = cc.sketches.add(pl_top)
    sk.name = 'sk %s inset input bar' % comp_name
    add_poly(sk, _rect_xy(px - 21.4, px - 19.2, py - 3.6, py + 3.6, z_cap_top))
    extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '1.0 mm', (0, 0, -1), participants=[bc], name='%s inset -X input bar' % comp_name)
    sk.isLightBulbOn = False

    return bc


def run(_context: str):
    tl = timeline()

    for idx in range(tl.count - 1, -1, -1):
        it = tl.item(idx)
        if it.isGroup:
            nm = it.name
            it.deleteMe(True)
            log('deleted timeline group:', nm)
    for idx in range(root.occurrences.count - 1, -1, -1):
        occ = root.occurrences.item(idx)
        nm = occ.name
        occ.deleteMe()
        log('deleted leftover occ:', nm)

    params = [
        ('pcb_w',          '36.05 mm', 'MEASURED (EasyEDA): Small Control Unit PCB width (X)'),
        ('pcb_h',          '32.86 mm', 'MEASURED (EasyEDA): Small Control Unit PCB height (Y)'),
        ('pcb_t',          '1.6 mm',   'DATASHEET: PCB thickness'),
        ('pcb_clr',        '0.4 mm',   'DESIGN: per-side PCB cradle clearance'),
        ('under_pcb_h',    '6.6 mm',   'MEASURED (EasyEDA): clears bottom C3/C9 (5.9 mm) & L1/L2 (4.5 mm)'),
        ('xiao_w',         '21.0 mm',  'DATASHEET: XIAO ESP32-S3 length along X (USB-C facing -X)'),
        ('xiao_h',         '17.5 mm',  'DATASHEET: XIAO ESP32-S3 width along Y'),
        ('mcu_stack_h',    '6.0 mm',   'ESTIMATE: female headers + XIAO PCB + BOOT switch height above PCB top'),
        ('xiao_boot_dx',   '-6.8 mm',  'ESTIMATE (XIAO): BOOT switch X offset from MCU center'),
        ('xiao_boot_dy',   '-5.8 mm',  'ESTIMATE (XIAO): BOOT switch Y offset from MCU center (D0 / -Y side)'),
        ('usbc_housing_w', '11.9 mm',  'MEASURED (U1): USB-C rigid housing width'),
        ('usbc_housing_t', '6.35 mm',  'MEASURED (U2): USB-C rigid housing thickness'),
        ('usbc_housing_l', '18.4 mm',  'MEASURED (U3): USB-C full rigid housing length from metal shoulder'),
        ('usbc_boot_l',    '30.95 mm', 'MEASURED (U4): USB-C shoulder to end of narrowing strain relief'),
        ('usbc_sr_d',      '5.6 mm',   'MEASURED (U5): USB-C narrowing strain-relief diameter'),
        ('usbc_cord_d',    '3.25 mm',  'MEASURED (U6): USB-C flexible cord OD'),
        ('jst_cord_w',     '3.8 mm',   'CALIPER (v7+): 4-pin JST-SH cable width in strain-relief channel'),
        ('jst_cord_h',     '2.4 mm',   'ESTIMATE: 4-pin JST-SH cable clamp height'),
        ('puck_d',         '20.33 mm', 'CALIPER MEASURED: stock assembled round LRA puck upper OD'),
        ('puck_h',         '14.1 mm',  'CALIPER MEASURED: 13.9 mm puck + 0.2 mm margin'),
        ('puck_clr',       '0.25 mm',  'DESIGN: per-side drop-in pocket radial clearance'),
        ('ring_bore_d',    '19.6 mm',  'DESIGN (matched to VibraForge Ring.stl 19.4 mm): easy-slip bore for 19.2/19.3 mm puck nose'),
        ('ring_shelf_z',   '2.8 mm',   'MEASURED (VibraForge Ring.stl): rigid shoulder shelf height (puck sits 0.20 mm proud into shirt)'),
        ('v7_flange_d',    '42.8 mm',  'DESIGN: flat circular sewing flange OD (8x holes clear outside Cap skirt!)'),
        ('v7_flange_t',    '2.0 mm',   'DESIGN: flange thickness enabling 0.6 mm bottom chamfer + 0.6 mm top fillet'),
        ('sew_hole_d',     '2.8 mm',   'DESIGN: 8x chafe-free beveled & filleted sewing holes'),
        ('bayonet_pitch',  '5.60 mm',  'DESIGN: helical wedge bayonet pitch (0.70 mm axial draw-down over 45 deg!)'),
    ]
    for nm, expr, cmt in params:
        _set_param(nm, expr, cmt)

    start = tl.count
    with StepGuard('22 vibraforge v13 garmin open ring'):
        pcb_w = pv('pcb_w')
        pcb_h = pv('pcb_h')
        pcb_t = pv('pcb_t')
        pcb_clr = pv('pcb_clr')
        under_h = pv('under_pcb_h')
        xiao_w = pv('xiao_w')
        xiao_h = pv('xiao_h')
        mcu_sh = pv('mcu_stack_h')
        boot_dx = pv('xiao_boot_dx')
        boot_dy = pv('xiao_boot_dy')
        usb_hw = pv('usbc_housing_w')
        usb_ht = pv('usbc_housing_t')
        usb_hl = pv('usbc_housing_l')
        usb_sr = pv('usbc_sr_d')
        jst_w = pv('jst_cord_w')
        jst_h = pv('jst_cord_h')
        puck_d = pv('puck_d')
        puck_h = pv('puck_h')
        puck_clr = pv('puck_clr')
        ring_bore_d = pv('ring_bore_d')
        ring_shelf_z = pv('ring_shelf_z')
        flange_d = pv('v7_flange_d')
        flange_t = pv('v7_flange_t')
        sew_d = pv('sew_hole_d')
        bay_pitch = pv('bayonet_pitch')

        # ==============================================================
        # A. CONTROL UNIT CASE (UNCHANGED FROM v4/v5/v6 — 4x FLUSH C-CLIPS!)
        # ==============================================================
        cu_floor = 2.2
        z_pcb0 = cu_floor + under_h
        z_pcb1 = z_pcb0 + pcb_t
        z_mcu_top = z_pcb1 + mcu_sh
        z_cu_split = 12.2
        z_cu_ceil = 19.6
        z_cu_top = 22.8

        cu_ox, cu_oy = 62.0, 56.0
        cu_cr = 7.0

        usb1_x = 30.86 - pcb_w / 2.0
        cn_y_top = pcb_h / 2.0 - 19.30
        cn_y_bot = pcb_h / 2.0 - 27.94
        mcu_cx = 19.05 - pcb_w / 2.0
        mcu_cy = pcb_h / 2.0 - (15.49 + 30.86) / 2.0
        boot_x = mcu_cx + boot_dx
        boot_y = mcu_cy + boot_dy

        occ_cuhw = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cuhw = occ_cuhw.component
        cuhw.name = 'CU Hardware'

        pl_pcb = offset_plane(cuhw, cuhw.xYConstructionPlane, '%f mm' % z_pcb0, name='pl cu pcb')
        sk = cuhw.sketches.add(pl_pcb)
        sk.name = 'sk cu pcb'
        add_poly(sk, _rect_xy(-pcb_w / 2.0, pcb_w / 2.0, -pcb_h / 2.0, pcb_h / 2.0, z_pcb0))
        f = extrude(cuhw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'pcb_t', (0, 0, 1), name='hw CU PCB')
        pcb_body = f.bodies.item(0)
        pcb_body.name = 'Small Control Unit PCB'
        sk.isLightBulbOn = False

        sk = cuhw.sketches.add(pl_pcb)
        sk.name = 'sk cu bottom comps'
        add_poly(sk, _rect_xy(-13.0, 13.0, -11.0, 11.0, z_pcb0))
        extrude(cuhw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '5.9 mm', (0, 0, -1), participants=[pcb_body], name='hw CU under-PCB comps')
        sk.isLightBulbOn = False

        pl_pcb1 = offset_plane(cuhw, cuhw.xYConstructionPlane, '%f mm' % z_pcb1, name='pl cu pcb top')
        sk = cuhw.sketches.add(pl_pcb1)
        sk.name = 'sk hw xiao'
        add_poly(sk, _rect_xy(mcu_cx - xiao_w / 2.0, mcu_cx + xiao_w / 2.0,
                              mcu_cy - xiao_h / 2.0, mcu_cy + xiao_h / 2.0, z_pcb1))
        f = extrude(cuhw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % (mcu_sh - 0.8), (0, 0, 1), name='hw XIAO ESP32-S3')
        xiao_body = f.bodies.item(0)
        xiao_body.name = 'XIAO ESP32-S3'
        sk.isLightBulbOn = False

        pl_xtop = offset_plane(cuhw, cuhw.xYConstructionPlane, '%f mm' % (z_mcu_top - 0.8), name='pl xiao boot')
        sk = cuhw.sketches.add(pl_xtop)
        sk.name = 'sk hw xiao boot'
        add_circle(sk, (boot_x, boot_y, z_mcu_top - 0.8), 2.8)
        extrude(cuhw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '0.8 mm', (0, 0, 1), participants=[xiao_body], name='hw XIAO BOOT switch')
        sk.isLightBulbOn = False

        occ_cub = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cub = occ_cub.component
        cub.name = 'CU Bottom Shell'

        sk = cub.sketches.add(cub.xYConstructionPlane)
        sk.name = 'sk cu bot outer'
        prof = _add_rounded_rect_xy(sk, 0.0, 0.0, cu_ox, cu_oy, cu_cr, 0.0)
        f = extrude(cub, prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % z_cu_split, (0, 0, 1), name='cu bot outer')
        bcub = f.bodies.item(0)
        bcub.name = 'CU Bottom Shell'
        sk.isLightBulbOn = False

        cu_bot_edges = [
            e for e in bcub.edges
            if abs(e.boundingBox.minPoint.z / MM) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM) < 0.05
        ]
        _add_fillet(cub, cu_bot_edges, '1.8 mm', 'cu bot skier edge fillet')

        pl_cub_top = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % z_cu_split, name='pl cu bot split')
        for idx, (ax, ay) in enumerate([(-23.5, 21.5), (23.5, -21.5)]):
            sk = cub.sketches.add(pl_cub_top)
            sk.name = 'sk cu align pin %d' % idx
            add_circle(sk, (ax, ay, z_cu_split), 3.6)
            extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '2.4 mm', (0, 0, 1), participants=[bcub], name='cu align pin %d' % idx)
            sk.isLightBulbOn = False

        pl_cub_fl = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % cu_floor, name='pl cu bot floor')
        sk = cub.sketches.add(pl_cub_fl)
        sk.name = 'sk cu under pcb pocket'
        add_poly(sk, _rect_xy(-(pcb_w / 2.0 - 2.2), (pcb_w / 2.0 - 2.2),
                              -(pcb_h / 2.0 - 2.2), (pcb_h / 2.0 - 2.2), cu_floor))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_split - cu_floor + 0.5), (0, 0, 1), participants=[bcub],
                name='cu under-PCB pocket')
        sk.isLightBulbOn = False

        pl_cub_pcb = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % z_pcb0, name='pl cu bot pcb ledge')
        sk = cub.sketches.add(pl_cub_pcb)
        sk.name = 'sk cu pcb cradle'
        add_poly(sk, _rect_xy(-(pcb_w / 2.0 + pcb_clr), (pcb_w / 2.0 + pcb_clr),
                              -(pcb_h / 2.0 + pcb_clr), (pcb_h / 2.0 + pcb_clr), z_pcb0))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_split - z_pcb0 + 0.5), (0, 0, 1), participants=[bcub],
                name='cu PCB cradle')
        sk.isLightBulbOn = False

        usb_y_sh = 15.0
        usb_y_pk1 = usb_y_sh + usb_hl + 0.4
        usb_y_end = usb_y_pk1 + 4.7
        usb_pk_w = usb_hw + 0.5
        usb_pk_h = usb_ht + 0.45
        usb_sr_w = usb_sr + 0.15
        usb_sr_h = usb_sr - 0.20

        sk = cub.sketches.add(cub.xYConstructionPlane)
        sk.name = 'sk cu bot usb collar'
        prof_col = _add_rounded_rect_xy(sk, usb1_x, (26.5 + usb_y_end) / 2.0,
                                        17.0, usb_y_end - 26.5, 3.0, 0.0)
        extrude(cub, prof_col, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % z_cu_split, (0, 0, 1), participants=[bcub], name='cu bot usb collar')
        sk.isLightBulbOn = False

        pl_cub_usb = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % (z_cu_split - usb_pk_h / 2.0),
                                  name='pl cu bot usb')
        sk = cub.sketches.add(pl_cub_usb)
        sk.name = 'sk cu bot usb plug'
        add_poly(sk, _rect_xy(usb1_x - usb_pk_w / 2.0, usb1_x + usb_pk_w / 2.0,
                              usb_y_sh, usb_y_pk1, z_cu_split - usb_pk_h / 2.0))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bcub], name='cu bot usb housing pocket')
        sk.isLightBulbOn = False

        pl_cub_ucord = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % (z_cu_split - usb_sr_h / 2.0),
                                    name='pl cu bot usb sr')
        sk = cub.sketches.add(pl_cub_ucord)
        sk.name = 'sk cu bot usb sr'
        add_poly(sk, _rect_xy(usb1_x - usb_sr_w / 2.0, usb1_x + usb_sr_w / 2.0,
                              usb_y_pk1 - 0.5, usb_y_end + 1.0, z_cu_split - usb_sr_h / 2.0))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bcub], name='cu bot usb sr clamp')
        sk.isLightBulbOn = False

        pl_cub_jstp = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % (z_pcb1 - 0.2), name='pl cu bot jst plug')
        pl_cub_jstc = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % (z_cu_split - jst_h / 2.0),
                                   name='pl cu bot jst cord')
        for cname_j, sign_x, yc in [
            ('CN1', -1.0, cn_y_top), ('CN2', -1.0, cn_y_bot),
            ('CN4',  1.0, cn_y_top), ('CN3',  1.0, cn_y_bot),
        ]:
            x_in = sign_x * (pcb_w / 2.0 - 0.5)
            x_mid = sign_x * 24.5
            x_out = sign_x * (cu_ox / 2.0 + 1.0)
            sk = cub.sketches.add(pl_cub_jstp)
            sk.name = 'sk cu bot %s plug' % cname_j
            add_poly(sk, _rect_xy(min(x_in, x_mid), max(x_in, x_mid), yc - 3.2, yc + 3.2, z_pcb1 - 0.2))
            extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '4 mm', (0, 0, 1), participants=[bcub], name='cu bot %s plug pocket' % cname_j)
            sk.isLightBulbOn = False

            sk = cub.sketches.add(pl_cub_jstc)
            sk.name = 'sk cu bot %s cord' % cname_j
            add_poly(sk, _rect_xy(min(x_mid - sign_x * 0.5, x_out), max(x_mid - sign_x * 0.5, x_out),
                                  yc - jst_w / 2.0, yc + jst_w / 2.0, z_cu_split - jst_h / 2.0))
            extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '4 mm', (0, 0, 1), participants=[bcub], name='cu bot %s cord clamp' % cname_j)
            sk.isLightBulbOn = False

        occ_cut = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cut = occ_cut.component
        cut.name = 'CU Top Lid'

        pl_cut0 = offset_plane(cut, cut.xYConstructionPlane, '%f mm' % z_cu_split, name='pl cu lid base')
        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid outer'
        prof = _add_rounded_rect_xy(sk, 0.0, 0.0, cu_ox, cu_oy, cu_cr, z_cu_split)
        f = extrude(cut, prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % (z_cu_top - z_cu_split), (0, 0, 1), name='cu lid outer')
        bcut = f.bodies.item(0)
        bcut.name = 'CU Top Lid'
        sk.isLightBulbOn = False

        cu_top_edges = [
            e for e in bcut.edges
            if abs(e.boundingBox.minPoint.z / MM - z_cu_top) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - z_cu_top) < 0.05
        ]
        _add_fillet(cut, cu_top_edges, '2.5 mm', 'cu lid top pebble fillet')

        for idx, (ax, ay) in enumerate([(-23.5, 21.5), (23.5, -21.5)]):
            sk = cut.sketches.add(pl_cut0)
            sk.name = 'sk cu align sock %d' % idx
            add_circle(sk, (ax, ay, z_cu_split), 4.1)
            extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '2.8 mm', (0, 0, 1), participants=[bcut], name='cu align socket %d' % idx)
            sk.isLightBulbOn = False

        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid cavity'
        add_poly(sk, _rect_xy(-19.2, 19.2, -17.5, 17.5, z_cu_split))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_ceil - z_cu_split), (0, 0, 1), participants=[bcut], name='cu lid cavity')
        sk.isLightBulbOn = False

        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid boot flange pocket'
        add_circle(sk, (boot_x, boot_y, z_cu_split), 14.2)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_ceil - z_cu_split), (0, 0, 1), participants=[bcut],
                name='cu lid boot flange pocket')
        sk.isLightBulbOn = False

        pl_ant = offset_plane(cut, cut.xYConstructionPlane, '%f mm' % (z_cu_ceil - 0.5), name='pl cu antenna')
        sk = cut.sketches.add(pl_ant)
        sk.name = 'sk cu antenna pocket'
        add_poly(sk, _rect_xy(-21.0, 21.0, 6.5, 16.5, z_cu_ceil - 0.5))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '1.7 mm', (0, 0, 1), participants=[bcut], name='cu xiao antenna recess')
        sk.isLightBulbOn = False

        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid usb collar'
        prof_lcol = _add_rounded_rect_xy(sk, usb1_x, (26.5 + usb_y_end) / 2.0,
                                         17.0, usb_y_end - 26.5, 3.0, z_cu_split)
        extrude(cut, prof_lcol, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '6.8 mm', (0, 0, 1), participants=[bcut], name='cu lid usb collar')
        sk.isLightBulbOn = False

        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid usb plug'
        add_poly(sk, _rect_xy(usb1_x - usb_pk_w / 2.0, usb1_x + usb_pk_w / 2.0,
                              usb_y_sh, usb_y_pk1, z_cu_split))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (usb_pk_h / 2.0), (0, 0, 1), participants=[bcut], name='cu lid usb housing pocket')
        sk.isLightBulbOn = False

        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid usb sr'
        add_poly(sk, _rect_xy(usb1_x - usb_sr_w / 2.0, usb1_x + usb_sr_w / 2.0,
                              usb_y_pk1 - 0.5, usb_y_end + 1.0, z_cu_split))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (usb_sr_h / 2.0), (0, 0, 1), participants=[bcut], name='cu lid usb sr clamp')
        sk.isLightBulbOn = False

        for cname_j, sign_x, yc in [
            ('CN1', -1.0, cn_y_top), ('CN2', -1.0, cn_y_bot),
            ('CN4',  1.0, cn_y_top), ('CN3',  1.0, cn_y_bot),
        ]:
            x_in = sign_x * (pcb_w / 2.0 - 0.5)
            x_mid = sign_x * 24.5
            x_out = sign_x * (cu_ox / 2.0 + 1.0)
            sk = cut.sketches.add(pl_cut0)
            sk.name = 'sk cu lid %s plug' % cname_j
            add_poly(sk, _rect_xy(min(x_in, x_mid), max(x_in, x_mid), yc - 3.2, yc + 3.2, z_cu_split))
            extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '2.2 mm', (0, 0, 1), participants=[bcut], name='cu lid %s plug pocket' % cname_j)
            sk.isLightBulbOn = False

            sk = cut.sketches.add(pl_cut0)
            sk.name = 'sk cu lid %s cord' % cname_j
            add_poly(sk, _rect_xy(min(x_mid - sign_x * 0.5, x_out), max(x_mid - sign_x * 0.5, x_out),
                                  yc - jst_w / 2.0, yc + jst_w / 2.0, z_cu_split))
            extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (jst_h / 2.0 - 0.1), (0, 0, 1), participants=[bcut],
                    name='cu lid %s cord clamp' % cname_j)
            sk.isLightBulbOn = False

        for axis, s_out, epos, calong, tag in [
            ('y', -1.0, -cu_oy / 2.0, -15.5, 'cu clip botL'),
            ('y', -1.0, -cu_oy / 2.0,  15.5, 'cu clip botR'),
            ('x', -1.0, -cu_ox / 2.0,  13.0, 'cu clip topL'),
            ('x',  1.0,  cu_ox / 2.0,  13.0, 'cu clip topR'),
        ]:
            _cut_clip_bay(cub, bcub, cut, bcut, axis, s_out, epos, calong,
                          bay_w=10.0, spine_d=2.6, jaw_d=6.0,
                          z_bot_ledge=2.15, z_lid_shelf=20.55, z_lid_top=z_cu_top, tag=tag)

        pl_cut_top = offset_plane(cut, cut.xYConstructionPlane, '%f mm' % z_cu_top, name='pl cu lid top')
        sk = cut.sketches.add(pl_cut_top)
        sk.name = 'sk cu boot guard ring'
        add_circle(sk, (boot_x, boot_y, z_cu_top), 14.4)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '2 mm', (0, 0, 1), participants=[bcut], name='cu boot guard ring')
        sk.isLightBulbOn = False

        pl_cut_guard_top = offset_plane(cut, cut.xYConstructionPlane, '%f mm' % (z_cu_top + 2.5),
                                        name='pl cu boot hole top')
        sk = cut.sketches.add(pl_cut_guard_top)
        sk.name = 'sk cu boot hole'
        add_circle(sk, (boot_x, boot_y, z_cu_top + 2.5), 9.6)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '9.5 mm', (0, 0, -1), participants=[bcut], name='cu boot plunger guide hole')
        sk.isLightBulbOn = False

        guard_top_edges = [
            e for e in bcut.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.center.z / MM - (z_cu_top + 2.0)) < 0.05
            and e.geometry.radius / MM > 6.5
        ]
        _add_fillet(cut, guard_top_edges, '0.7 mm', 'cu boot guard rim fillet')

        sk = cut.sketches.add(pl_ant)
        sk.name = 'sk cu led dimple'
        add_circle(sk, (6.0, 10.0, z_cu_ceil - 0.5), 4.0)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_top - 0.6 - (z_cu_ceil - 0.5)), (0, 0, 1), participants=[bcut],
                name='cu closed translucent LED dimple')
        sk.isLightBulbOn = False

        dot_clusters = [
            (-25.5, cn_y_top, [(0.0, 0.0)]),
            (-25.5, cn_y_bot, [(-1.3, 0.0), (1.3, 0.0)]),
            ( 25.5, cn_y_bot, [(-1.3, -1.1), (1.3, -1.1), (0.0, 1.2)]),
            ( 25.5, cn_y_top, [(-1.3, -1.2), (1.3, -1.2), (-1.3, 1.2), (1.3, 1.2)]),
        ]
        sk_dots = cut.sketches.add(pl_cut_top)
        sk_dots.name = 'sk cu tactile chain dots'
        for cx_d, cy_d, offsets in dot_clusters:
            for ox_d, oy_d in offsets:
                add_circle(sk_dots, (cx_d + ox_d, cy_d + oy_d, z_cu_top), 1.5)
        dot_profs = adsk.core.ObjectCollection.create()
        for p in sk_dots.profiles:
            dot_profs.add(p)
        extrude(cut, dot_profs, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '0.8 mm', (0, 0, 1), participants=[bcut], name='cu tactile chain dots')
        sk_dots.isLightBulbOn = False

        occ_bp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cbp = occ_bp.component
        cbp.name = 'CU Boot Plunger'

        pl_bp_xz = offset_y_plane(cbp, '%f mm' % boot_y, name='pl cu boot plunger xz')
        sk_bp = cbp.sketches.add(pl_bp_xz)
        sk_bp.name = 'sk cu boot plunger revolve'
        bp_pts = [
            (boot_x + 0.0, boot_y, 24.4),
            (boot_x + 4.1, boot_y, 24.4),
            (boot_x + 4.5, boot_y, 24.0),
            (boot_x + 4.5, boot_y, 19.4),
            (boot_x + 6.5, boot_y, 17.4),
            (boot_x + 6.5, boot_y, 17.0),
            (boot_x + 2.0, boot_y, 17.0),
            (boot_x + 2.0, boot_y, 16.8),
            (boot_x + 0.0, boot_y, 16.8),
        ]
        bp_lines = add_poly(sk_bp, bp_pts)
        revs_bp = cbp.features.revolveFeatures
        rin_bp = revs_bp.createInput(profile_by_area(sk_bp), bp_lines[-1],
                                     adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin_bp.setAngleExtent(False, vi('360 deg'))
        f_bp = revs_bp.add(rin_bp)
        f_bp.name = 'cu boot plunger revolve'
        bbp = f_bp.bodies.item(0)
        bbp.name = 'CU Boot Plunger'
        sk_bp.isLightBulbOn = False

        pl_bp_top = offset_plane(cbp, cbp.xYConstructionPlane, '24.4 mm', name='pl cu boot top')
        sk = cbp.sketches.add(pl_bp_top)
        sk.name = 'sk cu boot dimple'
        add_circle(sk, (boot_x, boot_y, 24.4), 3.0)
        extrude(cbp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '0.4 mm', (0, 0, -1), participants=[bbp], name='cu boot tactile dimple')
        sk.isLightBulbOn = False

        occ_cplg = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        ccplg = occ_cplg.component
        ccplg.name = 'CU Port Plug'

        z_cp = z_cu_split - jst_h / 2.0 + 0.15
        pl_cp = offset_plane(ccplg, ccplg.xYConstructionPlane, '%f mm' % z_cp, name='pl cu port plug')
        sk = ccplg.sketches.add(pl_cp)
        sk.name = 'sk cu port plug'
        yc_p = cn_y_top
        add_poly(sk, [
            (21.5, yc_p - 2.9, z_cp),
            (24.3, yc_p - 2.9, z_cp),
            (24.3, yc_p - (jst_w / 2.0 - 0.15), z_cp),
            (30.8, yc_p - (jst_w / 2.0 - 0.15), z_cp),
            (30.8, yc_p + (jst_w / 2.0 - 0.15), z_cp),
            (24.3, yc_p + (jst_w / 2.0 - 0.15), z_cp),
            (24.3, yc_p + 2.9, z_cp),
            (21.5, yc_p + 2.9, z_cp),
        ])
        f = extrude(ccplg, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % (jst_h - 0.35), (0, 0, 1), name='cu port plug')
        f.bodies.item(0).name = 'CU Port Plug'
        sk.isLightBulbOn = False

        _build_c_clip('CU C-Clip', edge_y=-cu_oy / 2.0, sign_out=-1.0, x_center=-15.5,
                      clip_w=9.5, spine_t=2.4, jaw_reach=5.8,
                      z_bot_ledge=2.15, z_lid_shelf=20.55, jaw_t=2.05)

        # ==============================================================
        # B. v7 2-PART HELICAL GARMIN TWIST-LOCK MOTOR PODS
        #    - 1 identical flat 5.55 mm Sewn-On Shirt Base (print x5!)
        #    - 1-piece Twist Armor Cap w/ built-in wire ears (Mid x2, End x3!)
        # ==============================================================
        occ_phw = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        phw = occ_phw.component
        phw.name = 'Pod Hardware'

        puck_z0 = ring_shelf_z - 3.0  # -0.20 mm (3.00 mm stepped nose sits 0.20 mm proud into base-layer shirt!)
        for plabel, px, py, has_out in [('Mid', 68.0, 0.0, True), ('End', 124.0, 0.0, False)]:
            # Hardware stand-in: REAL Stepped Stock Round Vibration Unit (LRAX/LRAZ Enclosure.stl!)
            #   - Lower nose: Ø 19.30 x 3.00 mm (Z = -0.20..+2.80 mm)
            #   - Upper body: Ø 20.33 x 11.10 mm (Z = +2.80..+13.90 mm -> total 14.10 mm incl. 0.20 mm tol)
            pl_nose = offset_plane(phw, phw.xYConstructionPlane, '%f mm' % puck_z0,
                                   name='pl hw puck nose %s' % plabel)
            sk = phw.sketches.add(pl_nose)
            sk.name = 'sk hw puck nose %s' % plabel
            add_circle(sk, (px, py, puck_z0), 19.30)
            f = extrude(phw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '3.0 mm', (0, 0, 1), name='hw Round Vibration Unit Nose %s' % plabel)
            bpuck = f.bodies.item(0)
            bpuck.name = 'Round Vibration Unit %s' % plabel
            sk.isLightBulbOn = False

            pl_up = offset_plane(phw, phw.xYConstructionPlane, '%f mm' % ring_shelf_z,
                                 name='pl hw puck upper %s' % plabel)
            sk = phw.sketches.add(pl_up)
            sk.name = 'sk hw puck upper %s' % plabel
            add_circle(sk, (px, py, ring_shelf_z), puck_d, 'puck_d')
            extrude(phw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (puck_h - 3.0), (0, 0, 1), participants=[bpuck],
                    name='hw Round Vibration Unit Upper %s' % plabel)
            sk.isLightBulbOn = False

            # Identical flat 5.64 mm stepped open-center sewn-on shirt ring
            b_comp = 'Pod Garmin Shirt Base' if plabel == 'Mid' else 'Pod Garmin Shirt Base End'
            b_body = 'Pod Garmin Shirt Base' if plabel == 'Mid' else 'Pod Garmin Shirt Base End'
            _build_shirt_base(b_comp, b_body, px, py, ring_bore_d, ring_shelf_z, flange_d, flange_t, sew_d, bay_pitch)

            # 1-piece Twist Armor Cap w/ built-in wire ears (1.00 mm slimmer -> Z=2.15..16.90 mm!)
            c_comp = 'Pod Garmin %s Cap' % plabel
            _build_twist_cap(c_comp, c_comp, px, py, has_out, puck_d, puck_h, puck_clr, puck_z0, jst_w, bay_pitch)

        design.activateRootComponent()

    group_since(start, '22 vibraforge v13 garmin open ring')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
