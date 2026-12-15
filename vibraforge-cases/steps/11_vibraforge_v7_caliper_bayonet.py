# Step 07 (v5): Bayonet Twist Sew-On Motor Pods (Washable Shirt Architecture!)
#
# Keeps the v4 zero-screw Control Unit Case (CU Bottom Shell, CU Top Lid, CU Boot Plunger, CU Port Plug,
# CU C-Clip) 100% identical, and replaces the Velcro/C-clip/Shirt-Ring motor pods with sleek, round,
# 100% zero-support PETG Bayonet Twist Sew-On Motor Pods:
#   - 3 STLs total for all 5 motor pods (down from 6 STLs / 25 pieces in v4 to 10 pieces!):
#       1. Pod Mid Base (x2): flat Ø 39.0 mm sewing flange w/ 8x Ø 2.6 mm sewing holes (easy to baste & sew),
#          0.8 mm solid smooth skier floor, deep Ø 25.8 mm cup, open-topped 6.6 mm -X/+X wire U-slots so the
#          whole wired chain lifts straight out on wash day without unplugging JST-SH connectors, low-profile
#          (Z <= 9.6 mm) press-in S-jog wire strain-relief cleats, -X tactile input bar, 2x 45 deg support-free
#          bayonet lugs at +Y/-Y (Z=11.35..15.35 mm, completely above wires!), clockwise hard-stop ribs, and
#          subtle 0.30 mm anti-vibration detent beads.
#       2. Pod End Base (x3): identical sew-on bayonet base with -X wire U-slot + cleat only and solid +X wall.
#       3. Pod Bayonet Cap (x5, IDENTICAL for BOTH Mid & End pods!): prints upside-down dead-flat on Z=0 with
#          zero supports! Ø 35.0 mm fluted grip skirt stopping at Z=10.60 mm (above all wires & cleats!),
#          central Ø 19.6 mm preload boss pressing the puck flat onto the 0.8 mm floor, 1.0 mm deep INSET
#          tactile -> arrow on the flat top (clocked dead straight at hard stop!), 2x 45 deg inward bayonet
#          hooks unlocking with a 50 deg CCW twist. Total assembled height: 17.85 mm.
#
# Way back to v4: open vibraforge-cases/versions/vibraforge_v04_shirt_clip.f3d
#                 or vibraforge-cases/backup/vibraforge_v04_shirt_clip_20261215_070423.f3d.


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
    """Cut a flush-recessed C-clip clamping bay on Base + Lid with top snap-detent notch."""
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
    """Build a standalone flush slide-on PETG C-clip with a gentle snap-detent nib."""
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


def _revolve_sector_on_plane(comp, target_body, plane, axis_line, poly_pts, half_angle_deg, name, sk_name):
    """Sketch a closed polygon on `plane` (which contains `axis_line`) and revolve symmetrically ±half_angle_deg."""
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


def _make_radial_plane(comp, px, py, theta_deg, name):
    """Create a vertical construction plane passing through Z-axis at (px, py) at exact angle theta_deg (CCW from +X)."""
    pl_yz = offset_plane(comp, comp.yZConstructionPlane, '%f mm' % px, name='pl %s yzref' % name)
    sk_ax = comp.sketches.add(pl_yz)
    sk_ax.name = 'sk %s zaxis' % name
    z_line = sk_ax.sketchCurves.sketchLines.addByTwoPoints(
        sk_pt(sk_ax, (px, py, 0.0)), sk_pt(sk_ax, (px, py, 20.0))
    )
    sk_ax.isLightBulbOn = False

    # YZ plane lies along theta = 90 deg (+Y) / 270 deg (-Y). Rotate around z_line by delta = theta_deg - 90.
    # Verify actual orientation using plane normal so Fusion's angle-sign convention can never flip us!
    delta = theta_deg - 90.0
    planes = comp.constructionPlanes
    pin = planes.createInput()
    pin.setByAngle(z_line, vi('%f deg' % delta), pl_yz)
    pl = planes.add(pin)
    pl.name = name

    # Check whether the intended radial vector (cos(theta), sin(theta), 0) lies inside `pl` (dot with normal ~ 0).
    rad_v = adsk.core.Vector3D.create(math.cos(math.radians(theta_deg)),
                                      math.sin(math.radians(theta_deg)), 0.0)
    if abs(pl.geometry.normal.dotProduct(rad_v)) > 0.05:
        pl.deleteMe()
        pin2 = planes.createInput()
        pin2.setByAngle(z_line, vi('%f deg' % (-delta)), pl_yz)
        pl = planes.add(pin2)
        pl.name = name
    return pl, z_line


def _build_bayonet_cap(comp_name, body_name, px, py, puck_h, pod_fl, bay_clr):
    """Build identical zero-support Pod Bayonet Cap (prints upside-down flat on Z=0!)."""
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cc = occ.component
    cc.name = comp_name

    r_base = 12.90
    r_lug = 14.90
    r_cap_in = r_lug + bay_clr           # 15.20 mm (0.30 mm radial clearance over Base lugs!)
    r_cap_out = 17.50                    # Ø 35.0 mm OD (2.30 mm sturdy outer skirt wall!)
    r_hook_in = r_base + 0.35            # 13.25 mm (0.35 mm radial clearance to Base wall; 1.65 mm engagement!)

    dz_p = puck_h - 13.0                 # +1.10 mm shift for measured 13.9 mm puck (puck_h = 14.1 mm)
    z_cap_bot = 10.60 + dz_p             # 11.70 mm (2.10 mm ABOVE Z=9.60 wire cleats!)
    z_hook_nose = 11.40 + dz_p           # 12.50 mm
    z_hook_ramp1 = z_hook_nose + (r_cap_in - r_hook_in)  # 14.45 mm -> EXACT 45 deg zero-support ramp upside-down!
    z_puck_ceil = pod_fl + puck_h + 0.05 # 14.95 mm (0.05 mm snug contact above 14.90 puck top!)
    z_ann_ceil = 15.85 + dz_p            # 16.95 mm (clears Base cup rim Z=16.70 by 0.25 mm!)
    z_cap_top = 17.85 + dz_p             # 18.95 mm (2.0 mm over rim, 4.0 mm through center boss!)

    # 1. Outer cap cylinder (Z = 10.60..17.85 mm)
    pl_c0 = offset_plane(cc, cc.xYConstructionPlane, '%f mm' % z_cap_bot, name='pl %s bot' % comp_name)
    sk = cc.sketches.add(pl_c0)
    sk.name = 'sk %s outer' % comp_name
    add_circle(sk, (px, py, z_cap_bot), r_cap_out * 2.0)
    f = extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                '%f mm' % (z_cap_top - z_cap_bot), (0, 0, 1), name='%s outer body' % comp_name)
    bc = f.bodies.item(0)
    bc.name = body_name
    sk.isLightBulbOn = False

    # 2. 12x vertical finger-grip flutes around perimeter (0.50 mm shallow scallop -> min 1.80 mm wall!)
    sk_fl = cc.sketches.add(pl_c0)
    sk_fl.name = 'sk %s grip flutes' % comp_name
    for i in range(12):
        ang = math.radians(i * 30.0 + 15.0)
        fx = px + (r_cap_out + 0.90) * math.cos(ang)
        fy = py + (r_cap_out + 0.90) * math.sin(ang)
        add_circle(sk_fl, (fx, fy, z_cap_bot), 2.8)  # R=1.40 at R_cap+0.90 -> 0.50 mm smooth scallop!
    fl_profs = adsk.core.ObjectCollection.create()
    for p in sk_fl.profiles:
        fl_profs.add(p)
    extrude(cc, fl_profs, adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (z_cap_top - z_cap_bot - 1.0), (0, 0, 1), participants=[bc],
            name='%s grip flutes' % comp_name)
    sk_fl.isLightBulbOn = False

    # 3. 45 deg top outer chamfer (0.60 mm) so upside-down print starts cleanly with zero lip sag!
    top_edges = [
        e for e in bc.edges
        if abs(e.boundingBox.minPoint.z / MM - z_cap_top) < 0.05
        and abs(e.boundingBox.maxPoint.z / MM - z_cap_top) < 0.05
        and e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
        and e.geometry.radius / MM > 15.0
    ]
    _add_chamfer(cc, top_edges, '0.6 mm', '%s top rim chamfer' % comp_name)

    # 4. Inner cavity cut full Ø 30.4 mm up to Z = 15.85 mm (clears Base rim Z=15.60 by 0.25 mm),
    #    then JOIN central Ø 19.6 mm puck-preload boss down from Z = 15.85 to 13.85 mm (zero profile ambiguity!)
    sk = cc.sketches.add(pl_c0)
    sk.name = 'sk %s inner main bore' % comp_name
    add_circle(sk, (px, py, z_cap_bot), r_cap_in * 2.0)
    extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (z_ann_ceil - z_cap_bot), (0, 0, 1), participants=[bc],
            name='%s main inner bore' % comp_name)
    sk.isLightBulbOn = False

    pl_boss = offset_plane(cc, cc.xYConstructionPlane, '%f mm' % z_ann_ceil, name='pl %s boss ceil' % comp_name)
    sk = cc.sketches.add(pl_boss)
    sk.name = 'sk %s preload boss' % comp_name
    add_circle(sk, (px, py, z_ann_ceil), 19.6)
    extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
            '%f mm' % (z_ann_ceil - z_puck_ceil), (0, 0, -1), participants=[bc],
            name='%s puck preload boss' % comp_name)
    sk.isLightBulbOn = False

    # 5. 2x Inward 45 deg Support-Free Bayonet Hooks at +Y (71..109 deg) and -Y (251..289 deg)
    #    Centered symmetrically on YZ plane (X = px) with ±19 deg revolve -> ZERO angled planes needed!
    pl_yz = offset_plane(cc, cc.yZConstructionPlane, '%f mm' % px, name='pl %s hooks yz' % comp_name)
    sk_ax = cc.sketches.add(pl_yz)
    sk_ax.name = 'sk %s zaxis' % comp_name
    z_line = sk_ax.sketchCurves.sketchLines.addByTwoPoints(
        sk_pt(sk_ax, (px, py, 0.0)), sk_pt(sk_ax, (px, py, 20.0))
    )
    sk_ax.isLightBulbOn = False

    for sy, htag in [(1.0, 'posY'), (-1.0, 'negY')]:
        pts_h = [
            (px, py + sy * (r_cap_in + 0.6), z_cap_bot),
            (px, py + sy * r_hook_in,        z_cap_bot),
            (px, py + sy * r_hook_in,        z_hook_nose),
            (px, py + sy * r_cap_in,         z_hook_ramp1),
            (px, py + sy * (r_cap_in + 0.6), z_hook_ramp1),
        ]
        _revolve_sector_on_plane(cc, bc, pl_yz, z_line, pts_h, 19.0,
                                 '%s bayonet hook %s' % (comp_name, htag),
                                 'sk %s hook %s' % (comp_name, htag))

    # 6. Bold 1.0 mm deep INSET (debossed) tactile -> arrow on flat top (Z = 16.85..17.85 mm)
    #    Leaves 85%+ of Ø 35 mm cap roof dead-flat on Z=0 build plate AND 3.0 mm solid PETG behind arrow!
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
        ('usbc_housing_w',   '11.9 mm',  'MEASURED (U1): USB-C rigid housing width'),
        ('usbc_housing_t',   '6.35 mm',  'MEASURED (U2): USB-C rigid housing thickness'),
        ('usbc_housing_l',   '18.4 mm',  'MEASURED (U3): USB-C full rigid housing length from metal shoulder'),
        ('usbc_boot_l',      '30.95 mm', 'MEASURED (U4): USB-C shoulder to end of narrowing strain relief'),
        ('usbc_sr_d',        '5.6 mm',   'MEASURED (U5): USB-C narrowing strain-relief diameter'),
        ('usbc_cord_d',      '3.25 mm',  'MEASURED (U6): USB-C flexible cord OD'),
        ('jst_cord_w',       '3.8 mm',   'MEASURED/FIT: widened 4-pin JST-SH cable channel for clean exit'),
        ('jst_cord_h',       '2.6 mm',   'MEASURED/FIT: 4-pin JST-SH cable clamp height'),
        ('puck_d',           '20.5 mm',  'MEASURED (STL): stock assembled round LRA puck OD'),
        ('puck_h',           '14.1 mm',  'MEASURED (caliper 13.9 mm + 0.2 mm fit -> 14.1 mm, Ø 20.33 mm puck)'),
        ('puck_clr',         '0.25 mm',  'DESIGN: per-side drop-in pocket radial clearance'),
        ('pod_floor_t',      '0.8 mm',   'DESIGN: solid rigid PETG skin-facing floor (zero air gap)'),
        ('bayonet_flange_d', '39.0 mm',  'DESIGN: flat circular sewing flange OD for basting & whip-stitching'),
        ('bayonet_flange_t', '1.6 mm',   'DESIGN: smooth snag-free sewing flange thickness'),
        ('sew_hole_d',       '2.6 mm',   'DESIGN: 8x rounded needle/basting holes around sewing flange'),
        ('bayonet_clr',      '0.30 mm',  'DESIGN: radial/axial PETG bayonet running clearance'),
    ]
    for nm, expr, cmt in params:
        _set_param(nm, expr, cmt)

    start = tl.count
    with StepGuard('11 vibraforge v7 caliper CU and bayonet pods'):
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
        flange_d = pv('bayonet_flange_d')
        flange_t = pv('bayonet_flange_t')
        sew_d = pv('sew_hole_d')
        bay_clr = pv('bayonet_clr')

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
        z_boot_pk_top = 30.60                # captive BOOT plunger flange ceiling (clears USB-C even at -0.8 press!)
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
                '7.5 mm', (0, 0, -1), participants=[bcut], name='cu boot plunger guide hole')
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

        # Captive zero-support CU Boot Plunger (prints upside-down flat on Z=34.6; Ø 2.6 mm pin clears XIAO USB-C!)
        occ_bp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cbp = occ_bp.component
        cbp.name = 'CU Boot Plunger'

        pl_bp_xz = offset_y_plane(cbp, '%f mm' % boot_y, name='pl cu boot plunger xz')
        sk_bp = cbp.sketches.add(pl_bp_xz)
        sk_bp.name = 'sk cu boot plunger revolve'
        z_bp_top = z_cu_top + 1.60           # 34.60 (0.40 mm recessed inside 35.0 mm guard ring)
        bp_pts = [
            (boot_x + 0.0, boot_y, z_bp_top),
            (boot_x + 4.1, boot_y, z_bp_top),
            (boot_x + 4.5, boot_y, z_bp_top - 0.40),
            (boot_x + 4.5, boot_y, z_boot_pk_top - 0.20),
            (boot_x + 6.3, boot_y, z_boot_pk_top - 2.00),   # exact 45 deg upside-down self-supporting flare!
            (boot_x + 6.3, boot_y, z_boot_pk_top - 2.50),   # 28.10 (+1.27 mm above USB-C; +0.47 mm at -0.8 press!)
            (boot_x + 1.1, boot_y, z_boot_pk_top - 2.50),   # steps inward to narrow Ø 2.6 mm pin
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
        # B. BAYONET TWIST SEW-ON MOTOR PODS (MID x2, END x3, IDENTICAL CAP x5!)
        # ==============================================================
        pod_r_in = puck_d / 2.0 + puck_clr   # 10.50 mm (Ø 21.0 mm)
        r_base = 12.90                       # Ø 25.8 mm cup OD (2.40 mm wall!)
        r_lug = 14.90                        # 2.00 mm outward bayonet lug projection
        dz_p = puck_h - 13.0                 # +1.10 mm shift for measured 13.9 mm puck
        z_base_top = 15.60 + dz_p            # 16.70 mm deep cup rim
        z_lug_bot = 11.35 + dz_p             # 12.45 mm
        z_lug_mid = 13.35 + dz_p             # 14.45 mm
        z_lug_top = 15.35 + dz_p             # 16.45 mm
        z_ear_top = 9.60                     # wire cleat ear stops 1.00 mm BELOW Cap skirt (Z=10.60)!
        z_wire_fl = 6.20                     # open U-slot & wire cleat floor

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

            # ---- POD BASE (SEWN TO SHIRT, PRINTS RIGHT-SIDE-UP, ZERO SUPPORTS!) ----
            occ_pb = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cpb = occ_pb.component
            cpb.name = 'Pod %s Base' % plabel

            # 1. Flat circular sewing flange (Ø 39.0 mm, Z = 0..1.6 mm)
            sk = cpb.sketches.add(cpb.xYConstructionPlane)
            sk.name = 'sk pod %s sew flange' % plabel
            add_circle(sk, (px, py, 0.0), flange_d, 'bayonet_flange_d')
            f = extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        'bayonet_flange_t', (0, 0, 1), name='pod %s sewing flange' % plabel)
            bpb = f.bodies.item(0)
            bpb.name = 'Pod %s Base' % plabel
            sk.isLightBulbOn = False

            # 2. Deep round motor cup cylinder (R = 12.90 mm, Z = 0..15.60 mm)
            sk = cpb.sketches.add(cpb.xYConstructionPlane)
            sk.name = 'sk pod %s cup wall' % plabel
            add_circle(sk, (px, py, 0.0), r_base * 2.0)
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % z_base_top, (0, 0, 1), participants=[bpb], name='pod %s cup cylinder' % plabel)
            sk.isLightBulbOn = False

            # 3. Low-profile wire cleat ears (-X on End & Mid; +X on Mid only; Z = 0..9.60 mm, clear below Cap!)
            for label, sign_x in port_sides:
                sk = cpb.sketches.add(cpb.xYConstructionPlane)
                sk.name = 'sk pod %s ear %s' % (plabel, label)
                ear_cx = px + sign_x * 16.5
                prof_ear = _add_rounded_rect_xy(sk, ear_cx, py, 13.0, 12.0, 3.0, 0.0)
                extrude(cpb, prof_ear, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '%f mm' % z_ear_top, (0, 0, 1), participants=[bpb],
                        name='pod %s wire ear %s' % (plabel, label))
                sk.isLightBulbOn = False

            # Tactile -X Input ridge on outer -X ear cheek (X = px-22.2..px-20.4, outside Ø 35 Cap!)
            pl_in_bar = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % z_ear_top,
                                     name='pl pod %s input ridge' % plabel)
            sk = cpb.sketches.add(pl_in_bar)
            sk.name = 'sk pod %s input bar' % plabel
            add_poly(sk, _rect_xy(px - 22.0, px - 20.4, py - 5.2, py - 2.2, z_ear_top))
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '0.9 mm', (0, 0, 1), participants=[bpb], name='pod %s -X input ridge' % plabel)
            sk.isLightBulbOn = False

            # 4. 8x rounded sewing / basting holes around flange (R = 16.5 mm, clear of -X/+X cable ears!)
            sk_sew = cpb.sketches.add(cpb.xYConstructionPlane)
            sk_sew.name = 'sk pod %s sew holes' % plabel
            for deg in (28.0, 56.0, 124.0, 152.0, -28.0, -56.0, -124.0, -152.0):
                rad = math.radians(deg)
                hx = px + 16.5 * math.cos(rad)
                hy = py + 16.5 * math.sin(rad)
                add_circle(sk_sew, (hx, hy, 0.0), sew_d)
            sew_profs = adsk.core.ObjectCollection.create()
            for p in sk_sew.profiles:
                sew_profs.add(p)
            extrude(cpb, sew_profs, adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '3.0 mm', (0, 0, 1), participants=[bpb], name='pod %s 8x sewing holes' % plabel)
            sk_sew.isLightBulbOn = False

            # 5. Smooth 0.5 mm top-edge fillet on sewing flange outer rim (snag-free in laundry & jacket!)
            fl_edges = [
                e for e in bpb.edges
                if abs(e.boundingBox.minPoint.z / MM - flange_t) < 0.05
                and abs(e.boundingBox.maxPoint.z / MM - flange_t) < 0.05
                and e.geometry.curveType in (adsk.core.Curve3DTypes.Circle3DCurveType,
                                             adsk.core.Curve3DTypes.Arc3DCurveType)
                and e.geometry.radius / MM > 18.0
            ]
            _add_fillet(cpb, fl_edges, '0.5 mm', 'pod %s flange comfort fillet' % plabel)

            # 6. Motor puck pocket (Ø 21.0 mm, Z = 0.8..15.6 mm -> 0.8 mm solid rigid skier floor!)
            pl_fl = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % pod_fl,
                                 name='pl pod %s floor' % plabel)
            sk = cpb.sketches.add(pl_fl)
            sk.name = 'sk pod %s puck pocket' % plabel
            add_circle(sk, (px, py, pod_fl), pod_r_in * 2.0)
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_base_top - pod_fl + 0.5), (0, 0, 1), participants=[bpb],
                    name='pod %s puck pocket' % plabel)
            sk.isLightBulbOn = False

            # Interior alignment -> arrow recessed 0.25 mm in floor so puck can't be dropped in backwards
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

            # 7. Open-topped 6.6 mm plug U-slots (Z=6.2..16.2) + press-in S-jog wire strain-relief cleats!
            pl_wf = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % z_wire_fl,
                                 name='pl pod %s wire floor' % plabel)
            for label, sign_x in port_sides:
                # Open-topped plug bay U-slot through cup wall out to X = px ± 16.6 mm (lifts straight out!)
                x0_u = px + sign_x * (pod_r_in - 0.6)
                x1_u = px + sign_x * 16.6
                sk = cpb.sketches.add(pl_wf)
                sk.name = 'sk pod %s uslot %s' % (plabel, label)
                add_poly(sk, _rect_xy(min(x0_u, x1_u), max(x0_u, x1_u), py - 3.3, py + 3.3, z_wire_fl))
                extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '%f mm' % (z_base_top - z_wire_fl + 1.0), (0, 0, 1), participants=[bpb],
                        name='pod %s open U-slot %s' % (plabel, label))
                sk.isLightBulbOn = False

                # Press-in S-jog wire strain-relief channel (X = px ± 16.2 .. px ± 23.6 mm, Z = 6.2..9.6 mm)
                # Gently jogs +1.4 mm in +Y around a smooth inner cheek so cable tugs grip instead of pulling plug!
                xs0 = px + sign_x * 16.2
                xs1 = px + sign_x * 18.6
                xs2 = px + sign_x * 21.0
                xs3 = px + sign_x * 23.8
                hw_c = 1.70  # 3.40 mm snug S-jog press-in wire grip
                jog = 1.40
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
                        '4.5 mm', (0, 0, 1), participants=[bpb],
                        name='pod %s S-jog wire cleat %s' % (plabel, label))
                sk.isLightBulbOn = False

            # 8. 2x Support-Free 45 deg Outward Bayonet Lugs at +Y (68..112 deg) & -Y (248..292 deg)
            pl_yz = offset_plane(cpb, cpb.yZConstructionPlane, '%f mm' % px,
                                 name='pl pod %s lugs yz' % plabel)
            sk_ax = cpb.sketches.add(pl_yz)
            sk_ax.name = 'sk pod %s zaxis' % plabel
            z_line = sk_ax.sketchCurves.sketchLines.addByTwoPoints(
                sk_pt(sk_ax, (px, py, 0.0)), sk_pt(sk_ax, (px, py, 20.0))
            )
            sk_ax.isLightBulbOn = False

            for sy, ltag in [(1.0, 'posY'), (-1.0, 'negY')]:
                pts_l = [
                    (px, py + sy * (r_base - 0.6), z_lug_bot),
                    (px, py + sy * r_base,         z_lug_bot),
                    (px, py + sy * r_lug,          z_lug_mid),
                    (px, py + sy * r_lug,          z_lug_top),
                    (px, py + sy * (r_base - 0.6), z_lug_top),
                ]
                _revolve_sector_on_plane(cpb, bpb, pl_yz, z_line, pts_l, 22.0,
                                         'pod %s bayonet lug %s' % (plabel, ltag),
                                         'sk pod %s lug %s' % (plabel, ltag))

            # 9. 2x Clockwise Hard-Stop Ribs at 67 deg ([64.5..69.5 deg]) & 247 deg ([244.5..249.5 deg])
            #    Stops Cap dead at theta=0 so the inset -> arrow ALWAYS aligns along -X -> +X!
            pl_stop, z_line_stop = _make_radial_plane(cpb, px, py, 67.0, 'pl pod %s stop' % plabel)
            ux = math.cos(math.radians(67.0))
            uy = math.sin(math.radians(67.0))
            for sgn, stag in [(1.0, 'posY'), (-1.0, 'negY')]:
                pts_s = [
                    (px + sgn * (r_base - 0.6) * ux, py + sgn * (r_base - 0.6) * uy, 8.60 + dz_p),
                    (px + sgn * r_base * ux,         py + sgn * r_base * uy,         8.60 + dz_p),
                    (px + sgn * r_lug * ux,          py + sgn * r_lug * uy,         10.60 + dz_p),
                    (px + sgn * r_lug * ux,          py + sgn * r_lug * uy,         z_lug_top),
                    (px + sgn * (r_base - 0.6) * ux, py + sgn * (r_base - 0.6) * uy, z_lug_top),
                ]
                _revolve_sector_on_plane(cpb, bpb, pl_stop, z_line_stop, pts_s, 2.5,
                                         'pod %s hard stop %s' % (plabel, stag),
                                         'sk pod %s stop %s' % (plabel, stag))

            # 10. 2x Anti-Vibration Detent Beads at 113.5 deg & 293.5 deg (0.30 mm radial click, 0 overlap locked!)
            #     Sticks out to R = 13.55 mm across Z = 10.50..12.10 mm with 45 deg support-free underside!
            pl_det, z_line_det = _make_radial_plane(cpb, px, py, 113.5, 'pl pod %s detent' % plabel)
            dx_u = math.cos(math.radians(113.5))
            dy_u = math.sin(math.radians(113.5))
            r_det_out = r_base + 0.65  # 13.55 mm -> 0.30 mm gentle elastic click past R=13.25 Cap hook!
            for sgn, dtag in [(1.0, 'posY'), (-1.0, 'negY')]:
                pts_d = [
                    (px + sgn * (r_base - 0.6) * dx_u, py + sgn * (r_base - 0.6) * dy_u,  9.85 + dz_p),
                    (px + sgn * r_base * dx_u,         py + sgn * r_base * dy_u,          9.85 + dz_p),
                    (px + sgn * r_det_out * dx_u,      py + sgn * r_det_out * dy_u,      10.50 + dz_p),
                    (px + sgn * r_det_out * dx_u,      py + sgn * r_det_out * dy_u,      12.10 + dz_p),
                    (px + sgn * (r_base - 0.6) * dx_u, py + sgn * (r_base - 0.6) * dy_u, 12.10 + dz_p),
                ]
                _revolve_sector_on_plane(cpb, bpb, pl_det, z_line_det, pts_d, 2.4,
                                         'pod %s detent bead %s' % (plabel, dtag),
                                         'sk pod %s detent %s' % (plabel, dtag))

            # ---- POD BAYONET CAP (100% IDENTICAL FOR BOTH MID & END PODS!) ----
            cap_comp = 'Pod Bayonet Cap' if plabel == 'Mid' else 'Pod Bayonet Cap End'
            cap_body = 'Pod Bayonet Cap' if plabel == 'Mid' else 'Pod Bayonet Cap End'
            _build_bayonet_cap(cap_comp, cap_body, px, py, puck_h, pod_fl, bay_clr)

        design.activateRootComponent()

    group_since(start, '11 vibraforge v7 caliper CU and bayonet pods')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
