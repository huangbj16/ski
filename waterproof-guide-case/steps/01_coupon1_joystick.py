# Step 01: Coupon 1 — Joystick Intact Finger Cot + Keyed Bead Washer + M30x2 Threaded Bezel Nut
#
# Built in isolated Fusion document (--doc fingercot_coupons --project fingercot-versions).
# Matches v9 Front Shell standoff (9.0 mm above Joystick HAT face) and Ø 18.0 mm joystick bore
# (±4.0 mm radial slide + 0.8 mm center-click clearance for v9 Joystick Cap).
# Sized for CONOVOZON Medium Nitrile Finger Cots (B0BNJDT8M5).
#
# Bodies created (centered at X = 0, Y = 0, base at Z = 0):
#   - C1 Joystick Block      (38 x 38 x 9.0 mm, Ø 18 bore, 2.0x0.80 U-groove, M30x2 int thread, 2 keyways)
#   - C1 Keyed Bead Washer   (Ø 25.4 OD x Ø 18.6 ID x 1.50 mm + 1.4x0.70 rounded bead + 2 anti-twist tabs)
#   - C1 Threaded Bezel Nut  (M30x2 ext thread w/ 0.25 mm radial FDM clearance, Ø 34 scalloped low-profile flange)


def _apply_m30x2_thread(component, cyl_face, is_internal, name):
    tf = component.features.threadFeatures
    tq = tf.threadDataQuery
    t_type = 'ISO Metric profile'
    t_desig = 'M30x2'
    t_class = '6H' if is_internal else '6g'
    t_info = tf.createThreadInfo(is_internal, t_type, t_desig, t_class)
    faces = adsk.core.ObjectCollection.create()
    faces.add(cyl_face)
    tin = tf.createInput(faces, t_info)
    tin.isFullLength = True
    tin.isModeled = True
    tin.isRightHanded = True
    f = tf.add(tin)
    f.name = name
    log('thread %r: internal=%s, faces=%d' % (name, is_internal, f.faces.count))
    return f


def _find_cyl_face(body_obj, target_r_mm, z_lo, z_hi, tol_r=0.35):
    best = None
    for f in body_obj.faces:
        if f.geometry.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType:
            cyl = adsk.core.Cylinder.cast(f.geometry)
            r_mm = cyl.radius / MM
            bb = f.boundingBox
            fz0, fz1 = bb.minPoint.z / MM, bb.maxPoint.z / MM
            if abs(r_mm - target_r_mm) < tol_r and fz0 >= z_lo - 0.5 and fz1 <= z_hi + 0.5:
                span = fz1 - fz0
                if best is None or span > best[0]:
                    best = (span, f)
    if best is None:
        raise RuntimeError('Could not find cylinder face r=%.2f in Z=[%.2f, %.2f]' % (target_r_mm, z_lo, z_hi))
    return best[1]


def run(_context: str):
    need_write('Step 01 creates Coupon 1 (Joystick seal)')

    # Clean up prior group if re-running cleanly
    delete_group_by_name('01 coupon 1 joystick')

    # Ensure shared parametric dimensions exist
    ensure_param('cot_groove_w', '2.0 mm', 'mm', 'Finger-cot clamping U-groove width')
    ensure_param('cot_groove_d', '0.80 mm', 'mm', 'Finger-cot clamping U-groove depth')
    ensure_param('cot_bead_w', '1.40 mm', 'mm', 'Finger-cot clamping bead width')
    ensure_param('cot_bead_h', '0.70 mm', 'mm', 'Finger-cot clamping bead height')
    ensure_param('c1_block_w', '38.0 mm', 'mm', 'Coupon 1 block width/length')
    ensure_param('c1_block_h', '9.0 mm', 'mm', 'Coupon 1 block height (matches v9 Front Shell standoff)')
    ensure_param('c1_bore_d', '18.0 mm', 'mm', 'Joystick through-bore diameter')
    ensure_param('c1_thread_clr', '0.22 mm', 'mm', 'Perpendicular thread flank offset (~0.254 mm radial)')

    start = timeline().count

    with StepGuard('01 coupon 1 joystick'):
        bw = pv('c1_block_w')       # 38.0
        bh = pv('c1_block_h')       # 9.0
        r_bore = pv('c1_bore_d') / 2.0  # 9.0
        r_g = 11.20                 # U-groove centerline radius (Ø 22.4 mm, compact for Medium nitrile cot)
        gw = pv('cot_groove_w')     # 2.0
        gd = pv('cot_groove_d')     # 0.80
        bw_bead = pv('cot_bead_w')  # 1.40
        bh_bead = pv('cot_bead_h')  # 0.70
        z_floor = 3.00              # Counterbore floor (3.0 mm solid base; 2.2 mm under U-groove)
        z_th0 = 4.60                # Start of M30x2 thread zone (4.4 mm = 2.2 turns)
        r_cbore = 13.00             # Ø 26.0 mm washer counterbore
        r_th_hole = 14.00           # Ø 28.0 mm pre-thread bore for M30x2 6H

        # =====================================================================
        # 1A. C1 JOYSTICK BLOCK
        # =====================================================================
        occ_blk = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c_blk = occ_blk.component
        c_blk.name = 'C1 Joystick Block'

        sk = c_blk.sketches.add(c_blk.xYConstructionPlane)
        sk.name = 'sk c1 block outline'
        add_rounded_rect_xy(sk, 0.0, 0.0, bw, bw, 4.0, 0.0)
        f_blk = extrude(c_blk, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % bh, (0, 0, 1), name='c1 block body')
        b_blk = f_blk.bodies.item(0)
        b_blk.name = 'C1 Joystick Block'
        sk.isLightBulbOn = False

        # Revolved internal bore + smooth U-groove + washer counterbore + M30x2 pre-thread bore
        # Sketch on XZ plane (Y = 0), revolved around Z axis (X = 0)
        sk_rev = c_blk.sketches.add(c_blk.xZConstructionPlane)
        sk_rev.name = 'sk c1 block cavity rev'
        lines = sk_rev.sketchCurves.sketchLines
        arcs = sk_rev.sketchCurves.sketchArcs

        # Build clean closed half-section from r=0 up to r=r_th_hole, Z=0..bh+0.5
        # Smooth U-groove at Z=z_floor (3.00) down to Z=2.20, centered at r=11.20, width 2.00 (10.20..12.20)
        # With R=0.50 bottom corners and R=0.40 top entry fillets (no sharp edge touches nitrile!)
        r_gl = r_g - gw / 2.0   # 10.20
        r_gr = r_g + gw / 2.0   # 12.20
        z_gb = z_floor - gd     # 2.20

        pts_blk = [
            (0.0,         0.0, -0.5),
            (r_bore,      0.0, -0.5),
            (r_bore,      0.0, z_floor),       # bore lip (filleted below)
            (r_gl,        0.0, z_floor),       # U-groove inner lip
            (r_gl,        0.0, z_gb),          # U-groove inner bottom
            (r_gr,        0.0, z_gb),          # U-groove outer bottom
            (r_gr,        0.0, z_floor),       # U-groove outer lip
            (r_cbore,     0.0, z_floor),       # counterbore corner
            (r_cbore,     0.0, z_th0),         # step to thread bore
            (r_th_hole,   0.0, z_th0),         # thread bore start
            (r_th_hole,   0.0, bh + 0.5),      # top of thread bore
            (0.0,         0.0, bh + 0.5),      # close on Z axis
        ]
        rev_lines = add_poly(sk_rev, pts_blk)
        axis_z = rev_lines[-1]  # closing segment along X=0 (Z axis)
        revs = c_blk.features.revolveFeatures
        rin = revs.createInput(profile_by_area(sk_rev), axis_z,
                               adsk.fusion.FeatureOperations.CutFeatureOperation)
        rin.setAngleExtent(False, vi('360 deg'))
        rin.participantBodies = [b_blk]
        f_cav = revs.add(rin)
        f_cav.name = 'c1 block cavity rev'
        sk_rev.isLightBulbOn = False

        # Smooth fillets on U-groove bottom corners (R=0.50 mm) and top lips + bore lip (R=0.40 mm)
        groove_bot_edges = [
            e for e in b_blk.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.center.z / MM - z_gb) < 0.05
            and abs(e.geometry.radius / MM - r_gl) < 0.05 or
            (e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
             and abs(e.geometry.center.z / MM - z_gb) < 0.05
             and abs(e.geometry.radius / MM - r_gr) < 0.05)
        ]
        add_fillet(c_blk, groove_bot_edges, '0.50 mm', 'c1 groove bottom fillets')

        groove_lip_edges = [
            e for e in b_blk.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.center.z / MM - z_floor) < 0.05
            and any(abs(e.geometry.radius / MM - rr) < 0.05 for rr in (r_bore, r_gl, r_gr))
        ]
        add_fillet(c_blk, groove_lip_edges, '0.40 mm', 'c1 groove and bore lip fillets')

        # Modeled M30x2 internal thread on the Z=4.6..9.0 cylindrical bore (unbroken before keyways)
        th_face_blk = _find_cyl_face(b_blk, r_th_hole, z_th0, bh)
        _apply_m30x2_thread(c_blk, th_face_blk, True, 'c1 block M30x2 internal thread')

        # 2 vertical anti-rotation keyways at ±X (3.2 mm wide, R=12.0..14.2 mm, Z=3.0..9.0 mm)
        pl_kw = offset_plane(c_blk, c_blk.xYConstructionPlane, '%f mm' % z_floor, name='pl c1 keyways')
        for sgn, sname in [(-1.0, 'negX'), (1.0, 'posX')]:
            sk = c_blk.sketches.add(pl_kw)
            sk.name = 'sk c1 keyway %s' % sname
            x0, x1 = (12.0, 14.2) if sgn > 0 else (-14.2, -12.0)
            add_rect_xy(sk, x0, x1, -1.60, 1.60, z_floor)
            extrude(c_blk, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (bh - z_floor + 1.0), (0, 0, 1), participants=[b_blk],
                    name='c1 keyway %s' % sname)
            sk.isLightBulbOn = False

        # Gentle 0.5 mm chamfer on outer bottom and top block edges (midpoint > 16.5 mm avoids R=15 thread)
        outer_rim_edges = [
            e for e in b_blk.edges
            if (abs(e.boundingBox.minPoint.z / MM - 0.0) < 0.05 and abs(e.boundingBox.maxPoint.z / MM - 0.0) < 0.05
                and max(abs((e.boundingBox.minPoint.x + e.boundingBox.maxPoint.x) / (2 * MM)),
                        abs((e.boundingBox.minPoint.y + e.boundingBox.maxPoint.y) / (2 * MM))) > 16.5)
            or (abs(e.boundingBox.minPoint.z / MM - bh) < 0.05 and abs(e.boundingBox.maxPoint.z / MM - bh) < 0.05
                and max(abs((e.boundingBox.minPoint.x + e.boundingBox.maxPoint.x) / (2 * MM)),
                        abs((e.boundingBox.minPoint.y + e.boundingBox.maxPoint.y) / (2 * MM))) > 16.5)
        ]
        add_chamfer(c_blk, outer_rim_edges, '0.5 mm', 'c1 block outer rim chamfers')

        # =====================================================================
        # 1B. C1 KEYED BEAD WASHER (seated in-situ at Z = 3.12..4.62 mm)
        # =====================================================================
        occ_wsh = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c_wsh = occ_wsh.component
        c_wsh.name = 'C1 Keyed Bead Washer'

        z_w0 = z_floor + 0.12       # 3.12 mm (0.12 mm nominal nitrile pinch gap above Z=3.00 floor)
        z_w1 = z_w0 + 1.50          # 4.62 mm (1.50 mm rigid PETG washer body)
        r_wi = 9.30                 # Ø 18.6 mm ID
        r_wo = 12.70                # Ø 25.4 mm OD (0.30 mm radial clearance inside Ø 26.0 counterbore)
        r_bl = r_g - bw_bead / 2.0  # 10.50
        r_br = r_g + bw_bead / 2.0  # 11.90

        sk_w = c_wsh.sketches.add(c_wsh.xZConstructionPlane)
        sk_w.name = 'sk c1 washer rev'
        wl = sk_w.sketchCurves.sketchLines
        wa = sk_w.sketchCurves.sketchArcs

        # Half-section with exact semi-circular 1.40 x 0.70 mm bead protruding downward to Z = 2.42 mm
        l1 = wl.addByTwoPoints(sk_pt(sk_w, (r_wi, 0.0, z_w0)), sk_pt(sk_w, (r_bl, 0.0, z_w0)))
        a_bead = wa.addByThreePoints(
            l1.endSketchPoint,
            sk_pt(sk_w, (r_g, 0.0, z_w0 - bh_bead)),
            sk_pt(sk_w, (r_br, 0.0, z_w0)),
        )
        l2 = wl.addByTwoPoints(a_bead.endSketchPoint, sk_pt(sk_w, (r_wo, 0.0, z_w0)))
        l3 = wl.addByTwoPoints(l2.endSketchPoint, sk_pt(sk_w, (r_wo, 0.0, z_w1)))
        l4 = wl.addByTwoPoints(l3.endSketchPoint, sk_pt(sk_w, (r_wi, 0.0, z_w1)))
        l5 = wl.addByTwoPoints(l4.endSketchPoint, l1.startSketchPoint)

        # Construction axis along Z (X = 0)
        ax_w = wl.addByTwoPoints(sk_pt(sk_w, (0.0, 0.0, 0.0)), sk_pt(sk_w, (0.0, 0.0, 10.0)))
        ax_w.isConstruction = True

        revs_w = c_wsh.features.revolveFeatures
        rin_w = revs_w.createInput(all_profiles(sk_w), ax_w,
                                   adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin_w.setAngleExtent(False, vi('360 deg'))
        f_wsh = revs_w.add(rin_w)
        f_wsh.name = 'c1 washer revolve'
        b_wsh = f_wsh.bodies.item(0)
        b_wsh.name = 'C1 Keyed Bead Washer'
        sk_w.isLightBulbOn = False

        # Smooth R=0.40 mm fillet on washer inner-bottom edge so nitrile glides freely
        w_in_edge = [
            e for e in b_wsh.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.boundingBox.minPoint.z / MM - z_w0) < 0.1
            and abs(e.boundingBox.maxPoint.z / MM - z_w0) < 0.1
            and abs(e.geometry.radius / MM - r_wi) < 0.1
        ]
        add_fillet(c_wsh, w_in_edge, '0.40 mm', 'c1 washer inner lip fillet')

        # 2 anti-rotation tabs at ±X (2.60 mm wide, R=12.0..13.90 mm, Z=3.12..4.62 mm)
        pl_wt = offset_plane(c_wsh, c_wsh.xYConstructionPlane, '%f mm' % z_w0, name='pl c1 washer tabs')
        for sgn, sname in [(-1.0, 'negX'), (1.0, 'posX')]:
            sk = c_wsh.sketches.add(pl_wt)
            sk.name = 'sk c1 washer tab %s' % sname
            x0, x1 = (12.0, 13.90) if sgn > 0 else (-13.90, -12.0)
            add_rect_xy(sk, x0, x1, -1.30, 1.30, z_w0)
            extrude(c_wsh, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '1.50 mm', (0, 0, 1), participants=[b_wsh], name='c1 washer tab %s' % sname)
            sk.isLightBulbOn = False

        # =====================================================================
        # 1C. C1 THREADED BEZEL NUT (seated in-situ at Z = 4.70..10.25 mm)
        # =====================================================================
        occ_nut = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c_nut = occ_nut.component
        c_nut.name = 'C1 Threaded Bezel Nut'

        z_n0 = 4.70                 # 0.08 mm nominal CAD clearance above washer top (4.62)
        z_fl0 = 9.05                # 0.05 mm above block top (9.00) -> nut clamps washer, never bottoms on block
        z_n1 = 10.25                # 1.20 mm low-profile grip flange (clears v9 cap at max slide+click)
        r_ni = 10.50                # Ø 21.0 mm bore (clears stem+slide+nitrile; centered over R=11.2 bead)
        r_nth = 15.00               # Ø 30.0 mm pre-thread cylinder for M30x2 6g external thread
        r_nfl = 17.00               # Ø 34.0 mm outer grip flange

        sk_n = c_nut.sketches.add(c_nut.xZConstructionPlane)
        sk_n.name = 'sk c1 nut rev'
        pts_nut = [
            (r_ni,        0.0, z_n0),
            (r_nth,       0.0, z_n0),
            (r_nth,       0.0, z_fl0),
            (r_nfl,       0.0, z_fl0),
            (r_nfl,       0.0, z_n1),
            (r_ni + 2.0,  0.0, z_n1),       # Ø 25.0 mm top opening -> 45 deg flare for cap clearance
            (r_ni,        0.0, z_n1 - 2.0), # 45 deg support-free bevel down to Ø 21.0 bore
        ]
        add_poly(sk_n, pts_nut)
        ax_n = sk_n.sketchCurves.sketchLines.addByTwoPoints(
            sk_pt(sk_n, (0.0, 0.0, 0.0)), sk_pt(sk_n, (0.0, 0.0, 12.0)))
        ax_n.isConstruction = True

        revs_n = c_nut.features.revolveFeatures
        rin_n = revs_n.createInput(profile_by_area(sk_n), ax_n,
                                   adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin_n.setAngleExtent(False, vi('360 deg'))
        f_nut = revs_n.add(rin_n)
        f_nut.name = 'c1 nut revolve'
        b_nut = f_nut.bodies.item(0)
        b_nut.name = 'C1 Threaded Bezel Nut'
        sk_n.isLightBulbOn = False

        # Apply modeled external M30x2 (6g) thread on r=15.0, Z=4.70..9.05 cylinder
        th_face_nut = _find_cyl_face(b_nut, r_nth, z_n0, z_fl0)
        f_nth = _apply_m30x2_thread(c_nut, th_face_nut, False, 'c1 nut M30x2 external thread')

        # Apply FDM radial clearance via OffsetFaces on all thread flank faces (-0.22 mm = ~0.254 mm radial)
        t_clr = pv('c1_thread_clr')
        off_faces = [
            f for f in f_nth.faces
            if f.geometry.surfaceType != adsk.core.SurfaceTypes.PlaneSurfaceType
        ]
        log('c1 nut thread faces to offset:', len(off_faces))
        if off_faces:
            of_feats = c_nut.features.offsetFacesFeatures
            of_in = of_feats.createInput(off_faces, vi('-%f mm' % t_clr))
            f_off = of_feats.add(of_in)
            f_off.name = 'c1 nut FDM thread clearance'
            log('offset faces applied: -%.2f mm' % t_clr)

        # 8 smooth finger-grip scallops around Ø 34 mm flange (Z=9.05..10.25 mm)
        pl_sc = offset_plane(c_nut, c_nut.xYConstructionPlane, '%f mm' % (z_fl0 - 0.1), name='pl c1 nut scallops')
        sk_sc = c_nut.sketches.add(pl_sc)
        sk_sc.name = 'sk c1 nut scallops'
        for k in range(8):
            ang = math.radians(k * 45.0 + 22.5)
            cx = 17.8 * math.cos(ang)
            cy = 17.8 * math.sin(ang)
            add_circle(sk_sc, (cx, cy, z_fl0 - 0.1), 4.0)
        extrude(c_nut, all_profiles(sk_sc), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.0 mm', (0, 0, 1), participants=[b_nut], name='c1 nut grip scallops')
        sk_sc.isLightBulbOn = False

        # 2 opposing coin/thumb-nail drive notches on top rim at ±Y (2.4 mm wide, 0.7 mm deep)
        pl_cn = offset_plane(c_nut, c_nut.xYConstructionPlane, '%f mm' % (z_n1 + 0.1), name='pl c1 coin notches')
        sk_cn = c_nut.sketches.add(pl_cn)
        sk_cn.name = 'sk c1 coin notches'
        add_rect_xy(sk_cn, -1.2, 1.2, 12.2, 17.5, z_n1 + 0.1)
        add_rect_xy(sk_cn, -1.2, 1.2, -17.5, -12.2, z_n1 + 0.1)
        extrude(c_nut, all_profiles(sk_cn), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '0.80 mm', (0, 0, -1), participants=[b_nut], name='c1 nut coin notches')
        sk_cn.isLightBulbOn = False

        design.activateRootComponent()

    group_since(start, '01 coupon 1 joystick')

    for label, _occ, b in visible_solids():
        log(label, 'vol=', round(volume_mm3(b), 2), 'bbox=', bbox_mm(b))
