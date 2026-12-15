# Step 08 (v6): Internal Screw-In Top Sew-On Motor Pods (Max Wire Protection + Chafe-Free Sewing Holes!)
#
# Alternative to v5 Bayonet Twist (v5 archive & STLs remain untouched for side-by-side comparison!):
#   - Keeps the v4/v5 zero-screw Control Unit Case (CU Bottom Shell, CU Top Lid, CU Boot Plunger,
#     CU Port Plug, CU C-Clip) 100% identical.
#   - Replaces Motor Pods with 3 zero-support 100% PETG parts (exported to dedicated pod_screw_*.stl files!):
#       1. Pod Screw Mid Base (x2) & Pod Screw End Base (x3):
#            - Chafe-free circular sewing flange (Ø 40.0 x 2.0 mm, 0.7 mm outer top fillet) with
#              8x Ø 2.8 mm sewing holes — EVERY hole has a 0.6 mm 45 deg bottom chamfer (zero overhang,
#              eliminates first-layer sharp edge!) + 0.6 mm smooth top fillet so thread never chafes!
#            - Deep smooth Ø 30.0 mm cup (Z = 0..19.25 mm) with 0.8 mm solid skier floor + interior -> cue,
#              lower Ø 21.0 mm pocket around puck (Z = 0.8..13.8 mm), and upper coarse 45 deg support-free
#              FEMALE helical threads (pitch 3.20 mm, ~1.7 turns, Z = 13.9..19.25 mm) completely ABOVE
#              the motor puck (~3.6 mm above JST-SH plugs & wires!).
#            - Open-topped 6.6 mm plug U-slots (-X/+X on Mid, -X only on End) + low-profile (Z <= 10.0 mm)
#              gentle S-jog wire strain-relief cleats with filleted wire contact edges (zero sharp corners!)
#              and a tactile -X input bar on the -X ear cheek.
#       2. Pod Screw Cap (x5 + spares, IDENTICAL for BOTH Mid & End pods!):
#            - Solid male 45 deg helical threaded plug (0.30 mm radial PETG clearance everywhere!) screwing
#              INTO the sewn base and stopping flat on the puck top (Z = 13.85 mm -> 3.5+ mm above wires!).
#            - Flush-matched Ø 30.0 x 2.4 mm fluted finger-grip crown (16x flutes, 0.6 mm 45 deg top chamfer,
#              total assembled height 21.70 mm). Prints UPSIDE-DOWN dead-flat on Z = 0, zero supports!
#
# Way back to v5 Bayonet: open vibraforge-cases/versions/vibraforge_v05_bayonet_pods.f3d.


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


def _sweep_helical_thread(comp, target_body, px, py, r_path, z0, pitch, turns,
                          rz_poly, operation, name, sk_prefix, theta0_deg=0.0):
    """Sweep an exact 45 deg trapezoidal tooth profile along a smooth 3D helical spline.
    - Right-hand helix: theta goes theta0 -> theta0 + 360*turns (CCW from +X as Z increases).
    - Supports theta0_deg = 0.0 (profile on XZ plane Y=py) or -90.0 (profile on YZ plane X=px, -Y side).
    """
    sk_path = comp.sketches.add(comp.xYConstructionPlane)
    sk_path.name = 'sk %s helix' % sk_prefix
    n_pts = max(24, int(round(turns * 24)))
    oc = adsk.core.ObjectCollection.create()
    th0 = math.radians(theta0_deg)
    for i in range(n_pts + 1):
        frac = float(i) / float(n_pts)
        th = th0 + 2.0 * math.pi * turns * frac
        x = px + r_path * math.cos(th)
        y = py + r_path * math.sin(th)
        z = z0 + pitch * turns * frac
        oc.add(P(x, y, z))
    spline = sk_path.sketchCurves.sketchFittedSplines.add(oc)
    sk_path.isLightBulbOn = False

    if abs(theta0_deg) < 1e-3:
        pl_p = offset_y_plane(comp, '%f mm' % py, name='pl %s prof' % sk_prefix)
        sk_prof = comp.sketches.add(pl_p)
        sk_prof.name = 'sk %s prof' % sk_prefix
        add_poly(sk_prof, [(px + r, py, z0 + dz) for (r, dz) in rz_poly])
    elif abs(theta0_deg + 90.0) < 1e-3:
        pl_p = offset_plane(comp, comp.yZConstructionPlane, '%f mm' % px, name='pl %s prof' % sk_prefix)
        sk_prof = comp.sketches.add(pl_p)
        sk_prof.name = 'sk %s prof' % sk_prefix
        add_poly(sk_prof, [(px, py - r, z0 + dz) for (r, dz) in rz_poly])
    else:
        raise RuntimeError('Unsupported theta0_deg: %s' % theta0_deg)
    sk_prof.isLightBulbOn = False

    path = comp.features.createPath(spline, False)
    sweeps = comp.features.sweepFeatures
    sin = sweeps.createInput(profile_by_area(sk_prof), path, operation)
    sin.orientation = adsk.fusion.SweepOrientationTypes.PerpendicularOrientationType
    sin.participantBodies = [target_body]
    f = sweeps.add(sin)
    f.name = name
    return f


def _build_screw_cap(comp_name, body_name, px, py, puck_h, pod_fl, pitch, screw_clr):
    """Build identical zero-support Pod Screw Cap (prints UPSIDE-DOWN flat on Z=0!).
    - Male 45 deg helical thread screws INTO sewn base, stopping at Z = 13.85 mm (3.55+ mm ABOVE wires!).
    - Flush-matched Ø 30.0 x 2.4 mm fluted finger-grip crown (total assembled height 21.70 mm).
    """
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cc = occ.component
    cc.name = comp_name

    r_f_min = 11.40
    r_f_max = 12.55
    r_m_min = r_f_min - screw_clr        # 11.10 mm (0.30 mm radial clearance to female crest!)
    r_m_max = r_f_max - screw_clr        # 12.25 mm (0.30 mm radial clearance to female root!)
    r_crown = 15.00                      # Ø 30.0 mm flush with Base outer cup!

    dz_p = puck_h - 13.0                 # +1.10 mm shift for measured 13.9 mm puck (puck_h = 14.1 mm)
    z_cap_bot = pod_fl + puck_h + 0.05   # 14.95 mm (0.05 mm snug contact above 14.90 puck top!)
    z_crown_bot = 19.30 + dz_p           # 20.40 mm (0.05 mm above Base rim Z = 20.35!)
    z_cap_top = 21.70 + dz_p             # 22.80 mm (2.40 mm fluted finger-grip crown!)

    # 1. Solid male threaded core plug (Z = 13.85..19.30 mm, R = 11.10 mm)
    pl_b = offset_plane(cc, cc.xYConstructionPlane, '%f mm' % z_cap_bot, name='pl %s bot' % comp_name)
    sk = cc.sketches.add(pl_b)
    sk.name = 'sk %s core' % comp_name
    add_circle(sk, (px, py, z_cap_bot), r_m_min * 2.0)
    f = extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                '%f mm' % (z_crown_bot - z_cap_bot + 0.4), (0, 0, 1), name='%s male core' % comp_name)
    bc = f.bodies.item(0)
    bc.name = body_name
    sk.isLightBulbOn = False

    # 2. Flush-matched fluted finger-grip crown (Z = 19.30..21.70 mm, Ø 30.0 mm)
    pl_cr = offset_plane(cc, cc.xYConstructionPlane, '%f mm' % z_crown_bot, name='pl %s crown' % comp_name)
    sk = cc.sketches.add(pl_cr)
    sk.name = 'sk %s crown' % comp_name
    add_circle(sk, (px, py, z_crown_bot), r_crown * 2.0)
    extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
            '%f mm' % (z_cap_top - z_crown_bot), (0, 0, 1), participants=[bc],
            name='%s finger grip crown' % comp_name)
    sk.isLightBulbOn = False

    # 3. 16x vertical finger-grip flutes around crown perimeter (0.45 mm smooth scallop)
    sk_fl = cc.sketches.add(pl_cr)
    sk_fl.name = 'sk %s flutes' % comp_name
    for i in range(16):
        ang = math.radians(i * 22.5)
        fx = px + (r_crown + 0.75) * math.cos(ang)
        fy = py + (r_crown + 0.75) * math.sin(ang)
        add_circle(sk_fl, (fx, fy, z_crown_bot), 2.4)  # R=1.20 at R+0.75 -> 0.45 mm smooth grip flute!
    fl_profs = adsk.core.ObjectCollection.create()
    for p in sk_fl.profiles:
        fl_profs.add(p)
    extrude(cc, fl_profs, adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (z_cap_top - z_crown_bot - 0.65), (0, 0, 1), participants=[bc],
            name='%s grip flutes' % comp_name)
    sk_fl.isLightBulbOn = False

    # 4. 45 deg top outer chamfer (0.60 mm) so upside-down print starts cleanly with zero lip sag!
    top_edges = [
        e for e in bc.edges
        if abs(e.boundingBox.minPoint.z / MM - z_cap_top) < 0.05
        and abs(e.boundingBox.maxPoint.z / MM - z_cap_top) < 0.05
        and e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
        and e.geometry.radius / MM > 13.0
    ]
    _add_chamfer(cc, top_edges, '0.6 mm', '%s top chamfer' % comp_name)

    # 5. Swept 45 deg MALE helical thread tooth (exact 0.30 mm radial clearance to female groove!)
    #    Phase-matched to Base female thread: z_phase0 = 14.00 mm (at theta=0)!
    #    Start at theta = 0.25 turn (Z = 14.80) so bottom of male thread clears Z=13.85 cleanly!
    #    Wait: keep theta=0 at exact z0 = 14.00 + 0.5*pitch = 15.60? Even simpler:
    #    Start both Female & Male at exact theta=0, z0 = 14.20 + 0.0 mm, and sweep Male from z0_m = 15.30?
    #    NO — for exact phase match at theta=0, z0_male MUST equal z0_female + k * pitch (integer k)!
    #    Female sweeps from z0_f = 12.60 mm for 2.50 turns (12.60 .. 20.60 mm) — exits cleanly at both ends!
    #    Male sweeps from z0_m = 15.80 mm (= 12.60 + 1*3.20, EXACT phase match!) for 0.75 turns?
    #    Better: set z0_f = 13.00 mm (turns = 2.40 -> 13.00 .. 20.68 mm) and z0_m = 13.00 mm, then trim
    #    Male below Z = 13.95 mm and above Z = 19.05 mm! That gives 1.6 full turns with ZERO overhangs!
    dr = r_m_max - r_m_min  # 1.15 mm
    male_poly = [
        (r_m_min - 0.60, -(0.25 + dr)),
        (r_m_min,        -(0.25 + dr)),
        (r_m_max,        -0.25),
        (r_m_max,        +0.25),
        (r_m_min,        +(0.25 + dr)),
        (r_m_min - 0.60, +(0.25 + dr)),
    ]
    # Sweep male thread from Z = 14.60 (exact integer phase = z0_f + 1*pitch if z0_f = 11.40) ->
    # Let's use z0_f = 11.60 mm (turns = 2.90 -> 11.60 .. 20.88 mm)
    # and z0_m = 14.80 mm (= 11.60 + 3.20, EXACT phase match!) for 1.10 turns (14.80 .. 18.32 mm)!
    # Wait: check vertical span of male tooth when z0_m = 14.80, turns = 1.10:
    #   Bottom of lowest tooth flank = 14.80 - 1.40 = 13.40 -> trim cleanly at Z = 13.85 mm!
    #   Top of highest tooth flank   = 18.32 + 1.40 = 19.72 -> ends smoothly inside crown at Z = 19.30 mm!
    #   Even cleaner: z0_m = 15.30, z0_f = 12.10 (= 15.30 - 3.20):
    #     - Male sweep: 15.30 .. 15.30 + 1.05*3.20 = 18.66 mm -> bottom flank at 15.30 - 1.40 = 13.90 mm
    #       (above Z = 13.85 mm cap floor — zero bottom protrusion!!),
    #       and top flank at 18.66 + 1.40 = 20.06 (merges smoothly into solid crown at Z = 19.30 mm —
    #       wait: crown radius is 15.00 > 12.25 so anything above Z = 19.30 is completely inside the crown!).
    #   Wait: check if 1.05 turns of 3.20 mm pitch + lead-in is enough? Let's get 1.35 FULL turns!
    #   If z0_f = 11.95 mm, z0_m = 15.15 mm? No, start Male at z0_m = 15.15 (turns = 1.25 -> 15.15..19.15)
    #   AND start Female at z0_f = 11.95 (turns = 2.80 -> 11.95..20.91)!
    #   Wait: 15.15 - 1.40 = 13.75 mm -> only 0.10 mm below Z = 13.85, which we cleanly shave flat at Z = 13.85!
    #   AND check if we put a tiny 0.25 mm flat chamfer at Z = 13.85..14.30 -> easy thread start!
    z0_m = 15.15 + dz_p
    _sweep_helical_thread(cc, bc, px, py, r_m_min, z0_m, pitch, 1.15, male_poly,
                          adsk.fusion.FeatureOperations.JoinFeatureOperation,
                          '%s male helical thread' % comp_name, '%s mthr' % comp_name, theta0_deg=0.0)

    # Shave any thread start below Z = 13.85 mm dead-flat so cap bottom sits cleanly on puck top!
    pl_shave = offset_plane(cc, cc.xYConstructionPlane, '%f mm' % z_cap_bot, name='pl %s shave' % comp_name)
    sk = cc.sketches.add(pl_shave)
    sk.name = 'sk %s shave bot' % comp_name
    add_circle(sk, (px, py, z_cap_bot), 28.0)
    extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '3.0 mm', (0, 0, -1), participants=[bc], name='%s flat puck seat' % comp_name)
    sk.isLightBulbOn = False

    # Light hollow weight-saving dimple? No — keep solid 5.45 mm puck roof for rock-solid fall armor & easy print!
    # Add a subtle tactile center dimple (Ø 6.0 x 0.6 mm) on top center for clean thumb feel (still flat on Z=0!).
    pl_top = offset_plane(cc, cc.xYConstructionPlane, '%f mm' % z_cap_top, name='pl %s top' % comp_name)
    sk = cc.sketches.add(pl_top)
    sk.name = 'sk %s center dimple' % comp_name
    add_circle(sk, (px, py, z_cap_top), 7.0)
    extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '0.6 mm', (0, 0, -1), participants=[bc], name='%s tactile center dimple' % comp_name)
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
        ('pcb_w',            '36.3 mm',  'MEASURED (caliper A): Small Control Unit PCB width (X)'),
        ('pcb_h',            '32.85 mm', 'MEASURED (caliper B): Small Control Unit PCB height (Y)'),
        ('pcb_t',            '1.6 mm',   'DATASHEET: PCB thickness'),
        ('pcb_clr',          '0.45 mm',  'DESIGN: per-side PCB cradle clearance'),
        ('under_pcb_h',      '7.0 mm',   'MEASURED (caliper G=8.0 - 1.6 = 6.4 mm below PCB + 0.6 mm clearance)'),
        ('xiao_w',           '21.0 mm',  'DATASHEET: XIAO ESP32-S3 length along X (USB-C facing -X)'),
        ('xiao_h',           '17.5 mm',  'DATASHEET: XIAO ESP32-S3 width along Y'),
        ('mcu_stack_h',      '16.03 mm', 'MEASURED (caliper F1=17.63 - 1.6): female headers + XIAO USB-C top above PCB'),
        ('xiao_boot_dx',     '-7.85 mm', 'MEASURED (photo): BOOT switch X offset from XIAO center (-10.1 mm from PCB center)'),
        ('xiao_boot_dy',     '6.0 mm',   'MEASURED (photo): BOOT switch Y offset from XIAO center (+Y LiPo-header side!)'),
        ('usbc_housing_w', '11.9 mm',  'MEASURED (U1): USB-C rigid housing width'),
        ('usbc_housing_t', '6.35 mm',  'MEASURED (U2): USB-C rigid housing thickness'),
        ('usbc_housing_l', '18.4 mm',  'MEASURED (U3): USB-C full rigid housing length from metal shoulder'),
        ('usbc_boot_l',    '30.95 mm', 'MEASURED (U4): USB-C shoulder to end of narrowing strain relief'),
        ('usbc_sr_d',      '5.6 mm',   'MEASURED (U5): USB-C narrowing strain-relief diameter'),
        ('usbc_cord_d',    '3.25 mm',  'MEASURED (U6): USB-C flexible cord OD'),
        ('jst_cord_w',     '3.8 mm',   'MEASURED/FIT: widened 4-pin JST-SH cable channel for clean exit'),
        ('jst_cord_h',     '2.6 mm',   'MEASURED/FIT: 4-pin JST-SH cable clamp height'),
        ('puck_d',         '20.5 mm',  'MEASURED (STL): stock assembled round LRA puck OD'),
        ('puck_h',         '14.1 mm',  'MEASURED (caliper 13.9 mm + 0.2 mm fit -> 14.1 mm, Ø 20.33 mm puck)'),
        ('puck_clr',       '0.25 mm',  'DESIGN: per-side drop-in pocket radial clearance'),
        ('pod_floor_t',    '0.8 mm',   'DESIGN: solid rigid PETG skin-facing floor (zero air gap)'),
        ('screw_flange_d', '40.0 mm',  'DESIGN: flat circular sewing flange OD for basting & whip-stitching'),
        ('screw_flange_t', '2.0 mm',   'DESIGN: flange thickness enabling 0.6 mm bottom chamfer + 0.6 mm top fillet'),
        ('sew_hole_d',     '2.8 mm',   'DESIGN: 8x chafe-free beveled & filleted sewing holes'),
        ('screw_pitch',    '3.20 mm',  'DESIGN: coarse 45 deg support-free PETG helical thread pitch'),
        ('screw_clr',      '0.30 mm',  'DESIGN: radial PETG thread clearance on flanks, crest & root'),
    ]
    for nm, expr, cmt in params:
        _set_param(nm, expr, cmt)

    start = tl.count
    with StepGuard('14 vibraforge v9 zero-support upside-down CU lid'):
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
        pod_fl = pv('pod_floor_t')
        flange_d = pv('screw_flange_d')
        flange_t = pv('screw_flange_t')
        sew_d = pv('sew_hole_d')
        pitch = pv('screw_pitch')
        screw_clr = pv('screw_clr')

        # ==============================================================
        # A. CALIPER-VERIFIED CONTROL UNIT CASE (4x FLUSH C-CLIPS!)
        #    Measured: A=36.30, B=32.85, C1=4.4, C2=13.0, D=1.3, E=5.3,
        #              F1=17.63 (16.03 above PCB), F2=15.09 (13.49 above PCB), G=8.0 (6.40 below PCB)
        # ==============================================================
        cu_floor = 2.2
        z_pcb0 = cu_floor + under_h          # 9.20
        z_pcb1 = z_pcb0 + pcb_t              # 10.80
        z_xiao_pcb_top = z_pcb1 + 13.49      # 24.29 (F2=15.09 - 1.60)
        z_boot_dome = z_xiao_pcb_top + 0.60  # 24.89 (tiny B button dome top)
        z_mcu_top = z_pcb1 + mcu_sh          # 26.83 (F1=17.63 - 1.60, XIAO silver USB-C top)
        z_cu_split = z_pcb1 + 1.8            # 12.60 (centered on USB-C & JST-SH plugs)
        z_cu_ceil = 27.60                    # +0.77 mm above XIAO USB-C top (26.83)
        z_boot_pk_top = 30.00                # captive BOOT plunger flange ceiling (clears USB-C +0.27 mm even at -0.8 press!)
        z_cu_top = 33.00                     # 2.40 mm solid roof above flange pocket + 2.0 mm guard ring
        z_cu_lid_shelf = z_cu_top - 2.25     # 30.75 (CU C-Clip top shelf)

        cu_ox, cu_oy = 62.0, 56.0
        cu_cr = 7.0

        usb1_x = pcb_w / 2.0 - 5.30          # +12.85 (measured E = 5.3 mm from +X CHAIN#3/#4 edge)
        cn_y_bot = -pcb_h / 2.0 + 4.40       # -12.025 (measured C1 = 4.4 mm from -Y edge)
        cn_y_top = -pcb_h / 2.0 + 13.00      # -3.425  (measured C2 = 13.0 mm from -Y edge)
        mcu_cx = -2.25                       # measured from photo (5.4 + 21.0 + 9.8 = 36.2 mm)
        mcu_cy = 0.0                         # measured from photo (7.9 + 17.5 + 7.6 = 33.0 mm)
        boot_x = mcu_cx + boot_dx            # -10.10
        boot_y = mcu_cy + boot_dy            # +5.60 (+Y LiPo-header side!)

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
        add_poly(sk, _rect_xy(-14.5, 14.5, -14.5, 14.5, z_pcb0))
        extrude(cuhw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '6.4 mm', (0, 0, -1), participants=[pcb_body], name='hw CU under-PCB comps')
        sk.isLightBulbOn = False

        pl_pcb1 = offset_plane(cuhw, cuhw.xYConstructionPlane, '%f mm' % z_pcb1, name='pl cu pcb top')
        sk = cuhw.sketches.add(pl_pcb1)
        sk.name = 'sk hw xiao'
        add_poly(sk, _rect_xy(mcu_cx - xiao_w / 2.0, mcu_cx + xiao_w / 2.0,
                              mcu_cy - xiao_h / 2.0, mcu_cy + xiao_h / 2.0, z_pcb1))
        f = extrude(cuhw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % (z_xiao_pcb_top - z_pcb1), (0, 0, 1), name='hw XIAO ESP32-S3')
        xiao_body = f.bodies.item(0)
        xiao_body.name = 'XIAO ESP32-S3'
        sk.isLightBulbOn = False

        pl_xpcb = offset_plane(cuhw, cuhw.xYConstructionPlane, '%f mm' % z_xiao_pcb_top, name='pl xiao pcb top')
        sk = cuhw.sketches.add(pl_xpcb)
        sk.name = 'sk hw xiao usbc'
        add_poly(sk, _rect_xy(mcu_cx - xiao_w / 2.0 - 0.5, mcu_cx - xiao_w / 2.0 + 7.5,
                              mcu_cy - 4.4, mcu_cy + 4.4, z_xiao_pcb_top))
        extrude(cuhw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (z_mcu_top - z_xiao_pcb_top), (0, 0, 1), participants=[xiao_body], name='hw XIAO USB-C')
        sk.isLightBulbOn = False

        sk = cuhw.sketches.add(pl_xpcb)
        sk.name = 'sk hw xiao boot'
        add_circle(sk, (boot_x, boot_y, z_xiao_pcb_top), 2.2)
        extrude(cuhw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '0.6 mm', (0, 0, 1), participants=[xiao_body], name='hw XIAO BOOT switch')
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

        # Full-footprint under-PCB pocket (ZERO shelf on +Y/-Y edges -> clears L2/VCC->, D2, C9, C3, L1!)
        pl_cub_fl = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % cu_floor, name='pl cu bot floor')
        sk = cub.sketches.add(pl_cub_fl)
        sk.name = 'sk cu under pcb pocket'
        add_poly(sk, _rect_xy(-(pcb_w / 2.0 + pcb_clr), (pcb_w / 2.0 + pcb_clr),
                              -(pcb_h / 2.0 + pcb_clr), (pcb_h / 2.0 + pcb_clr), cu_floor))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_split - cu_floor + 0.5), (0, 0, 1), participants=[bcub],
                name='cu under-PCB full pocket')
        sk.isLightBulbOn = False

        # 3x solid bare-zone PCB support ledges (Z = 2.2..9.2 mm, verified component-free on back-PCB photo!)
        for pname, x0_p, x1_p, y0_p, y1_p in [
            ('posX bare edge',    15.8,  19.2, -17.2,  6.5),   # under bare +X silkscreen/left edge
            ('negX bare pad',    -19.2, -15.8,  -6.5,  1.0),   # under bare VCC/+5V/GND/TX silkscreen box
            ('negX negY corner', -19.2, -15.8, -17.2, -13.8),  # under bare -X/-Y corner
        ]:
            sk = cub.sketches.add(pl_cub_fl)
            sk.name = 'sk cu pcb pad %s' % pname
            add_poly(sk, _rect_xy(x0_p, x1_p, y0_p, y1_p, cu_floor))
            extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % under_h, (0, 0, 1), participants=[bcub], name='cu pcb pad %s' % pname)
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

        pl_cub_jstp = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % (z_pcb1 - 0.3), name='pl cu bot jst plug')
        pl_cub_jstc = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % (z_cu_split - jst_h / 2.0),
                                   name='pl cu bot jst cord')
        for cname_j, sign_x, yc in [
            ('CN1', -1.0, cn_y_top), ('CN2', -1.0, cn_y_bot),
            ('CN4',  1.0, cn_y_top), ('CN3',  1.0, cn_y_bot),
        ]:
            x_in = sign_x * (pcb_w / 2.0 - 0.5)
            x_mid = sign_x * 24.8
            x_out = sign_x * (cu_ox / 2.0 + 1.0)
            sk = cub.sketches.add(pl_cub_jstp)
            sk.name = 'sk cu bot %s plug' % cname_j
            add_poly(sk, _rect_xy(min(x_in, x_mid), max(x_in, x_mid), yc - 3.7, yc + 3.7, z_pcb1 - 0.3))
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
        _add_chamfer(cut, cu_top_edges, '1.8 mm', 'cu lid top 45deg bevel')

        for idx, (ax, ay) in enumerate([(-23.5, 21.5), (23.5, -21.5)]):
            sk = cut.sketches.add(pl_cut0)
            sk.name = 'sk cu align sock %d' % idx
            add_circle(sk, (ax, ay, z_cu_split), 4.1)
            extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '2.8 mm', (0, 0, 1), participants=[bcut], name='cu align socket %d' % idx)
            sk.isLightBulbOn = False

        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid cavity'
        add_poly(sk, _rect_xy(-19.5, 19.5, -17.5, 17.5, z_cu_split))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_ceil - z_cu_split), (0, 0, 1), participants=[bcut], name='cu lid cavity')
        sk.isLightBulbOn = False

        # Captive BOOT plunger flange pocket up to Z = 30.60 mm (flange stays above XIAO USB-C even at -0.8 press!)
        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid boot flange pocket'
        add_circle(sk, (boot_x, boot_y, z_cu_split), 14.2)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_boot_pk_top - z_cu_split), (0, 0, 1), participants=[bcut],
                name='cu lid boot flange pocket')
        sk.isLightBulbOn = False

        # XIAO u.FL adhesive antenna recess along -Y side (clear of BOOT guard ring at Y=+5.6!)
        pl_ant = offset_plane(cut, cut.xYConstructionPlane, '%f mm' % (z_cu_ceil - 0.5), name='pl cu antenna')
        sk = cut.sketches.add(pl_ant)
        sk.name = 'sk cu antenna pocket'
        add_poly(sk, _rect_xy(-19.0, 19.0, -17.5, -7.5, z_cu_ceil - 0.5))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.2 mm', (0, 0, 1), participants=[bcut], name='cu xiao antenna recess')
        sk.isLightBulbOn = False

        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid usb collar'
        prof_lcol = _add_rounded_rect_xy(sk, usb1_x, (26.5 + usb_y_end) / 2.0,
                                         17.0, usb_y_end - 26.5, 3.0, z_cu_split)
        extrude(cut, prof_lcol, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (z_cu_top - z_cu_split), (0, 0, 1), participants=[bcut], name='cu lid usb collar flush')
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
            x_mid = sign_x * 24.8
            x_out = sign_x * (cu_ox / 2.0 + 1.0)
            sk = cut.sketches.add(pl_cut0)
            sk.name = 'sk cu lid %s plug' % cname_j
            add_poly(sk, _rect_xy(min(x_in, x_mid), max(x_in, x_mid), yc - 3.7, yc + 3.7, z_cu_split))
            extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '2.5 mm', (0, 0, 1), participants=[bcut], name='cu lid %s plug pocket' % cname_j)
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
                          z_bot_ledge=2.15, z_lid_shelf=z_cu_lid_shelf, z_lid_top=z_cu_top, tag=tag)

        # Recessed zero-support BOOT guide bore + 45-deg conical tactile finger-well (Ø 12.8 -> Ø 9.6 mm!)
        pl_cut_top = offset_plane(cut, cut.xYConstructionPlane, '%f mm' % z_cu_top, name='pl cu lid top')
        sk = cut.sketches.add(pl_cut_top)
        sk.name = 'sk cu boot hole'
        add_circle(sk, (boot_x, boot_y, z_cu_top), 9.6)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '4.0 mm', (0, 0, -1), participants=[bcut], name='cu boot plunger guide hole')
        sk.isLightBulbOn = False

        boot_rim_edges = [
            e for e in bcut.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.center.z / MM - z_cu_top) < 0.05
            and abs(e.geometry.radius / MM - 4.8) < 0.1
        ]
        _add_chamfer(cut, boot_rim_edges, '1.6 mm', 'cu boot 45deg tactile finger dish')

        sk = cut.sketches.add(pl_ant)
        sk.name = 'sk cu led dimple'
        add_circle(sk, (6.0, 10.0, z_cu_ceil - 0.5), 4.0)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_top - 0.6 - (z_cu_ceil - 0.5)), (0, 0, 1), participants=[bcut],
                name='cu closed translucent LED dimple')
        sk.isLightBulbOn = False

        # Flush-topped tactile chain dots inside 1.0 mm recessed 5.6x5.6 mm squares (prints dead-flat upside-down!)
        dot_clusters = [
            (-25.0, cn_y_top, [(0.0, 0.0)]),
            (-25.0, cn_y_bot, [(-1.3, 0.0), (1.3, 0.0)]),
            ( 25.0, cn_y_bot, [(-1.3, -1.1), (1.3, -1.1), (0.0, 1.2)]),
            ( 25.0, cn_y_top, [(-1.3, -1.2), (1.3, -1.2), (-1.3, 1.2), (1.3, 1.2)]),
        ]
        sk_sq = cut.sketches.add(pl_cut_top)
        sk_sq.name = 'sk cu tactile dot squares'
        for cx_d, cy_d, _offsets in dot_clusters:
            add_poly(sk_sq, _rect_xy(cx_d - 2.8, cx_d + 2.8, cy_d - 2.8, cy_d + 2.8, z_cu_top))
        sq_profs = adsk.core.ObjectCollection.create()
        for p in sk_sq.profiles:
            sq_profs.add(p)
        extrude(cut, sq_profs, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '1.0 mm', (0, 0, -1), participants=[bcut], name='cu tactile recessed squares')
        sk_sq.isLightBulbOn = False

        pl_dot_fl = offset_plane(cut, cut.xYConstructionPlane, '%f mm' % (z_cu_top - 1.0), name='pl cu dot floor')
        sk_dots = cut.sketches.add(pl_dot_fl)
        sk_dots.name = 'sk cu tactile chain dots'
        for cx_d, cy_d, offsets in dot_clusters:
            for ox_d, oy_d in offsets:
                add_circle(sk_dots, (cx_d + ox_d, cy_d + oy_d, z_cu_top - 1.0), 1.5)
        dot_profs = adsk.core.ObjectCollection.create()
        for p in sk_dots.profiles:
            dot_profs.add(p)
        extrude(cut, dot_profs, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '1.0 mm', (0, 0, 1), participants=[bcut], name='cu tactile flush raised dots')
        sk_dots.isLightBulbOn = False

        # Captive zero-support CU Boot Plunger (prints upside-down flat on Z=34.6; Ø 2.6 mm pin clears XIAO USB-C!)
        occ_bp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cbp = occ_bp.component
        cbp.name = 'CU Boot Plunger'

        pl_bp_xz = offset_y_plane(cbp, '%f mm' % boot_y, name='pl cu boot plunger xz')
        sk_bp = cbp.sketches.add(pl_bp_xz)
        sk_bp.name = 'sk cu boot plunger revolve'
        z_bp_top = z_cu_top - 0.50           # 32.50 (0.50 mm recessed inside Ø 12.8x1.6 mm conical finger dish!)
        bp_pts = [
            (boot_x + 0.0, boot_y, z_bp_top),
            (boot_x + 4.1, boot_y, z_bp_top),
            (boot_x + 4.5, boot_y, z_bp_top - 0.40),
            (boot_x + 4.5, boot_y, z_boot_pk_top - 0.20),   # 29.80
            (boot_x + 5.9, boot_y, z_boot_pk_top - 1.60),   # 28.40 (exact 45 deg upside-down self-supporting flare!)
            (boot_x + 5.9, boot_y, z_boot_pk_top - 2.10),   # 27.90 (+1.07 mm above USB-C; +0.27 mm at -0.8 press!)
            (boot_x + 1.1, boot_y, z_boot_pk_top - 2.10),   # steps inward to narrow Ø 2.2 mm pin
            (boot_x + 1.1, boot_y, z_boot_dome + 0.36),     # 25.25 (+0.36 mm above B button dome)
            (boot_x + 0.0, boot_y, z_boot_dome + 0.36),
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

        pl_bp_top = offset_plane(cbp, cbp.xYConstructionPlane, '%f mm' % z_bp_top, name='pl cu boot top')
        sk = cbp.sketches.add(pl_bp_top)
        sk.name = 'sk cu boot dimple'
        add_circle(sk, (boot_x, boot_y, z_bp_top), 3.0)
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
            (21.8, yc_p - 3.4, z_cp),
            (24.6, yc_p - 3.4, z_cp),
            (24.6, yc_p - (jst_w / 2.0 - 0.15), z_cp),
            (30.8, yc_p - (jst_w / 2.0 - 0.15), z_cp),
            (30.8, yc_p + (jst_w / 2.0 - 0.15), z_cp),
            (24.6, yc_p + (jst_w / 2.0 - 0.15), z_cp),
            (24.6, yc_p + 3.4, z_cp),
            (21.8, yc_p + 3.4, z_cp),
        ])
        f = extrude(ccplg, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % (jst_h - 0.35), (0, 0, 1), name='cu port plug')
        f.bodies.item(0).name = 'CU Port Plug'
        sk.isLightBulbOn = False

        _build_c_clip('CU C-Clip', edge_y=-cu_oy / 2.0, sign_out=-1.0, x_center=-15.5,
                      clip_w=9.5, spine_t=2.4, jaw_reach=5.8,
                      z_bot_ledge=2.15, z_lid_shelf=z_cu_lid_shelf, jaw_t=2.05)

        # ==============================================================
        # B. INTERNAL SCREW-IN SEW-ON MOTOR PODS (MID x2, END x3, CAP x5!)
        # ==============================================================
        pod_r_in = puck_d / 2.0 + puck_clr   # 10.50 mm (Ø 21.0 mm lower puck pocket)
        r_f_min = 11.40                      # Ø 22.8 mm female thread minor bore (above puck!)
        r_f_max = 12.55                      # Ø 25.1 mm female thread root
        r_cup_out = 15.00                    # Ø 30.0 mm smooth sleek cup OD (2.45 mm wall outside root!)
        dz_p = puck_h - 13.0                 # +1.10 mm shift for measured 13.9 mm puck
        z_cup_top = 19.25 + dz_p             # 20.35 mm rim height
        z_thr_step = 13.85 + dz_p            # 14.95 mm female thread bore starts right at puck top!
        z_ear_top = 10.00                    # low wire ears stop 3.85 mm BELOW screw cap!
        z_wire_fl = 6.20                     # open U-slot & rounded S-cleat floor

        pod_configs = [
            ('Mid', 68.0,  0.0, True),
            ('End', 124.0, 0.0, False),
        ]

        occ_phw = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        phw = occ_phw.component
        phw.name = 'Pod Hardware'

        for plabel, px, py, has_out in pod_configs:
            port_sides = [('in', -1.0), ('out', 1.0)] if has_out else [('in', -1.0)]

            # Hardware stand-in: Round Vibration Unit puck (Z = 0.8..13.8 mm)
            pl_puck = offset_plane(phw, phw.xYConstructionPlane, '%f mm' % pod_fl,
                                   name='pl hw puck %s' % plabel)
            sk = phw.sketches.add(pl_puck)
            sk.name = 'sk hw puck %s' % plabel
            add_circle(sk, (px, py, pod_fl), puck_d, 'puck_d')
            f = extrude(phw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        'puck_h', (0, 0, 1), name='hw Round Vibration Unit %s' % plabel)
            f.bodies.item(0).name = 'Round Vibration Unit %s' % plabel
            sk.isLightBulbOn = False

            # ---- POD SCREW BASE (SEWN TO SHIRT, PRINTS RIGHT-SIDE-UP, ZERO SUPPORTS!) ----
            occ_pb = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cpb = occ_pb.component
            cpb.name = 'Pod Screw %s Base' % plabel

            # 1. Smooth circular sewing flange (Ø 40.0 x 2.0 mm -> plenty of room for top fillet + bottom chamfer!)
            sk = cpb.sketches.add(cpb.xYConstructionPlane)
            sk.name = 'sk pod %s sew flange' % plabel
            add_circle(sk, (px, py, 0.0), flange_d, 'screw_flange_d')
            f = extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        'screw_flange_t', (0, 0, 1), name='pod %s sewing flange' % plabel)
            bpb = f.bodies.item(0)
            bpb.name = 'Pod Screw %s Base' % plabel
            sk.isLightBulbOn = False

            # 2. Deep smooth cup cylinder (Ø 30.0 mm, Z = 0..19.25 mm)
            sk = cpb.sketches.add(cpb.xYConstructionPlane)
            sk.name = 'sk pod %s cup wall' % plabel
            add_circle(sk, (px, py, 0.0), r_cup_out * 2.0)
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % z_cup_top, (0, 0, 1), participants=[bpb], name='pod %s cup cylinder' % plabel)
            sk.isLightBulbOn = False

            # 3. Low-profile wire cleat ears (-X on End & Mid; +X on Mid only; Z = 0..10.0 mm)
            for label, sign_x in port_sides:
                sk = cpb.sketches.add(cpb.xYConstructionPlane)
                sk.name = 'sk pod %s ear %s' % (plabel, label)
                ear_cx = px + sign_x * 17.6
                prof_ear = _add_rounded_rect_xy(sk, ear_cx, py, 13.0, 12.4, 3.2, 0.0)
                extrude(cpb, prof_ear, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '%f mm' % z_ear_top, (0, 0, 1), participants=[bpb],
                        name='pod %s wire ear %s' % (plabel, label))
                sk.isLightBulbOn = False

            # Tactile -X Input ridge on outer -X ear cheek (well outside Ø 30 cup!)
            pl_in_bar = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % z_ear_top,
                                     name='pl pod %s input ridge' % plabel)
            sk = cpb.sketches.add(pl_in_bar)
            sk.name = 'sk pod %s input bar' % plabel
            add_poly(sk, _rect_xy(px - 23.0, px - 21.2, py - 5.4, py - 2.4, z_ear_top))
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '1.0 mm', (0, 0, 1), participants=[bpb], name='pod %s -X input ridge' % plabel)
            sk.isLightBulbOn = False

            # 4. 8x CHAFE-FREE sewing / basting holes (Ø 2.8 mm on R = 17.4 mm, clear of -X/+X ears!)
            #    EVERY hole gets BOTH a 0.6 mm 45 deg bottom chamfer (zero overhang!) AND a 0.6 mm top fillet!
            sk_sew = cpb.sketches.add(cpb.xYConstructionPlane)
            sk_sew.name = 'sk pod %s sew holes' % plabel
            for deg in (32.0, 62.0, 118.0, 148.0, -32.0, -62.0, -118.0, -148.0):
                rad = math.radians(deg)
                hx = px + 17.4 * math.cos(rad)
                hy = py + 17.4 * math.sin(rad)
                add_circle(sk_sew, (hx, hy, 0.0), sew_d)
            sew_profs = adsk.core.ObjectCollection.create()
            for p in sk_sew.profiles:
                sew_profs.add(p)
            extrude(cpb, sew_profs, adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '3.0 mm', (0, 0, 1), participants=[bpb], name='pod %s 8x sewing holes' % plabel)
            sk_sew.isLightBulbOn = False

            sew_bot_edges = [
                e for e in bpb.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
                and abs(e.geometry.radius / MM - sew_d / 2.0) < 0.08
                and abs(e.boundingBox.minPoint.z / MM) < 0.05
                and abs(e.boundingBox.maxPoint.z / MM) < 0.05
            ]
            _add_chamfer(cpb, sew_bot_edges, '0.6 mm', 'pod %s sew hole bottom chafe chamfer' % plabel)

            sew_top_edges = [
                e for e in bpb.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
                and abs(e.geometry.radius / MM - sew_d / 2.0) < 0.08
                and abs(e.boundingBox.minPoint.z / MM - flange_t) < 0.05
                and abs(e.boundingBox.maxPoint.z / MM - flange_t) < 0.05
            ]
            _add_fillet(cpb, sew_top_edges, '0.6 mm', 'pod %s sew hole top chafe fillet' % plabel)

            # Smooth 0.7 mm outer flange top-rim fillet (snag-free in wash!)
            fl_edges = [
                e for e in bpb.edges
                if abs(e.boundingBox.minPoint.z / MM - flange_t) < 0.05
                and abs(e.boundingBox.maxPoint.z / MM - flange_t) < 0.05
                and e.geometry.curveType in (adsk.core.Curve3DTypes.Circle3DCurveType,
                                             adsk.core.Curve3DTypes.Arc3DCurveType)
                and e.geometry.radius / MM > 18.5
            ]
            _add_fillet(cpb, fl_edges, '0.7 mm', 'pod %s flange comfort fillet' % plabel)

            # 5. Lower motor puck pocket (Ø 21.0 mm, Z = 0.8..19.25 mm) + interior -> alignment cue
            pl_fl = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % pod_fl,
                                 name='pl pod %s floor' % plabel)
            sk = cpb.sketches.add(pl_fl)
            sk.name = 'sk pod %s puck pocket' % plabel
            add_circle(sk, (px, py, pod_fl), pod_r_in * 2.0)
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_cup_top - pod_fl + 0.5), (0, 0, 1), participants=[bpb],
                    name='pod %s puck pocket' % plabel)
            sk.isLightBulbOn = False

            sk = cpb.sketches.add(pl_fl)
            sk.name = 'sk pod %s interior arrow' % plabel
            add_poly(sk, [
                (px - 5.0, py - 1.0, pod_fl),
                (px + 1.0, py - 1.0, pod_fl),
                (px + 1.0, py - 2.6, pod_fl),
                (px + 5.5, py + 0.0, pod_fl),
                (px + 1.0, py + 2.6, pod_fl),
                (px + 1.0, py + 1.0, pod_fl),
                (px - 5.0, py + 1.0, pod_fl),
            ])
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '0.25 mm', (0, 0, -1), participants=[bpb], name='pod %s interior arrow' % plabel)
            sk.isLightBulbOn = False

            # 6. Upper female thread minor bore (Ø 22.8 mm, Z = 13.85..19.25 mm) w/ 45 deg support-free transition!
            pl_tb = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % z_thr_step,
                                 name='pl pod %s thr bore' % plabel)
            sk = cpb.sketches.add(pl_tb)
            sk.name = 'sk pod %s thr bore' % plabel
            add_circle(sk, (px, py, z_thr_step), r_f_min * 2.0)
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_cup_top - z_thr_step + 0.5), (0, 0, 1), participants=[bpb],
                    name='pod %s female thread bore' % plabel)
            sk.isLightBulbOn = False

            # 45 deg transition chamfer at Z = 13.85 (R = 10.50 -> 11.40 mm = 0.90 mm -> zero internal overhang!)
            step_edges = [
                e for e in bpb.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
                and abs(e.geometry.radius / MM - pod_r_in) < 0.08
                and abs(e.boundingBox.minPoint.z / MM - z_thr_step) < 0.05
                and abs(e.boundingBox.maxPoint.z / MM - z_thr_step) < 0.05
            ]
            _add_chamfer(cpb, step_edges, '0.85 mm', 'pod %s bore step 45deg chamfer' % plabel)

            # 7. Cut coarse 45 deg FEMALE helical thread groove BEFORE U-slots so U-slots stay cleanly open!
            #    Starts 90 deg BEFORE Male (theta0 = -90 deg, z0_f = 15.15 - 0.25*pitch = 14.35 mm) for 2.05 turns
            #    (14.35 .. 20.91 mm) -> exact phase match with Male at theta=0, z=15.15 mm, zero start/end bind!
            dr_f = r_f_max - r_f_min  # 1.15 mm
            fem_poly = [
                (r_f_min - 0.60, -(0.25 + dr_f)),
                (r_f_min,        -(0.25 + dr_f)),
                (r_f_max,        -0.25),
                (r_f_max,        +0.25),
                (r_f_min,        +(0.25 + dr_f)),
                (r_f_min - 0.60, +(0.25 + dr_f)),
            ]
            _sweep_helical_thread(cpb, bpb, px, py, r_f_min, (15.15 + dz_p) - 0.25 * pitch, pitch, 2.05, fem_poly,
                                  adsk.fusion.FeatureOperations.CutFeatureOperation,
                                  'pod %s female helical thread' % plabel, 'pod %s fthr' % plabel, theta0_deg=-90.0)

            # 8. Open-topped 6.6 mm plug U-slots (Z = 6.2..19.25) + gentle S-jog wire cleats w/ filleted edges!
            pl_wf = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % z_wire_fl,
                                 name='pl pod %s wire floor' % plabel)
            for label, sign_x in port_sides:
                x0_u = px + sign_x * (pod_r_in - 0.6)
                x1_u = px + sign_x * 17.5
                sk = cpb.sketches.add(pl_wf)
                sk.name = 'sk pod %s uslot %s' % (plabel, label)
                add_poly(sk, _rect_xy(min(x0_u, x1_u), max(x0_u, x1_u), py - 3.3, py + 3.3, z_wire_fl))
                extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '%f mm' % (z_cup_top - z_wire_fl + 1.0), (0, 0, 1), participants=[bpb],
                        name='pod %s open U-slot %s' % (plabel, label))
                sk.isLightBulbOn = False

                xs0 = px + sign_x * 17.1
                xs1 = px + sign_x * 19.6
                xs2 = px + sign_x * 21.8
                xs3 = px + sign_x * 24.8
                hw_c = 1.70
                jog = 1.30
                sk = cpb.sketches.add(pl_wf)
                sk.name = 'sk pod %s scleat %s' % (plabel, label)
                poly_s = [
                    (xs0, py - hw_c,       z_wire_fl),
                    (xs1, py - hw_c + jog, z_wire_fl),
                    (xs2, py - hw_c + jog, z_wire_fl),
                    (xs3, py - hw_c,       z_wire_fl),
                    (xs3, py + hw_c,       z_wire_fl),
                    (xs2, py + hw_c + jog, z_wire_fl),
                    (xs1, py + hw_c + jog, z_wire_fl),
                    (xs0, py + hw_c,       z_wire_fl),
                ]
                add_poly(sk, poly_s)
                extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '4.8 mm', (0, 0, 1), participants=[bpb],
                        name='pod %s S-jog wire cleat %s' % (plabel, label))
                sk.isLightBulbOn = False

            # Fillet vertical wire-contact corners inside the S-jog cleats + exit lip so cables never chafe!
            wire_vert_edges = [
                e for e in bpb.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
                and abs(e.boundingBox.minPoint.z / MM - z_wire_fl) < 0.08
                and abs(e.boundingBox.maxPoint.z / MM - z_ear_top) < 0.08
                and abs(e.boundingBox.minPoint.x / MM - e.boundingBox.maxPoint.x / MM) < 0.05
                and abs(e.boundingBox.minPoint.y / MM - e.boundingBox.maxPoint.y / MM) < 0.05
                and abs(e.boundingBox.minPoint.x / MM - px) > 16.5
                and abs(e.boundingBox.minPoint.y / MM - py) < 5.0
            ]
            _add_fillet(cpb, wire_vert_edges, '0.7 mm', 'pod %s wire cleat smooth corners' % plabel)

            wire_exit_floor_edges = [
                e for e in bpb.edges
                if e.geometry.curveType == adsk.core.Curve3DTypes.Line3DCurveType
                and abs(e.boundingBox.minPoint.z / MM - z_wire_fl) < 0.05
                and abs(e.boundingBox.maxPoint.z / MM - z_wire_fl) < 0.05
                and abs(e.boundingBox.minPoint.x / MM - e.boundingBox.maxPoint.x / MM) < 0.05
                and abs(e.boundingBox.minPoint.x / MM - px) > 23.0
            ]
            _add_fillet(cpb, wire_exit_floor_edges, '0.8 mm', 'pod %s wire exit floor fillet' % plabel)

            # ---- POD SCREW CAP (100% IDENTICAL FOR BOTH MID & END PODS!) ----
            cap_comp = 'Pod Screw Cap' if plabel == 'Mid' else 'Pod Screw Cap End'
            cap_body = 'Pod Screw Cap' if plabel == 'Mid' else 'Pod Screw Cap End'
            _build_screw_cap(cap_comp, cap_body, px, py, puck_h, pod_fl, pitch, screw_clr)

        design.activateRootComponent()

    group_since(start, '14 vibraforge v9 zero-support upside-down CU lid')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
