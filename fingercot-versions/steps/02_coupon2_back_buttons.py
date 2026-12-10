# Step 02: Coupon 2 — Back Buttons Slit Finger Cot & 6-Bolt M2.5 Bead-in-Groove Bezel
#
# Built in isolated Fusion document (--doc fingercot_coupons --project fingercot-versions).
# Placed at X = 65.0 mm, Y = 0.0 mm, Z = 0.0 mm (clear of Coupon 1 at X = 0).
# Matches v9 Back Shell paddle slots (two 18.8 x 9.8 mm slots at 21.0 mm pitch, 6.0 mm plate wall)
# so existing v9 Upper/Lower Button Plungers drop straight in.
# Outer U-groove kept compact (25.8 x 37.8 mm) so one slit-open CONOVOZON Medium nitrile cot
# (~40-48 x 60-65 mm) clears all 4 sides with >= 7 mm margin.
#
# Bodies created:
#   - C2 Button Plate  (42 x 48 x 6.0 mm, 2 slots, smooth 2.0x0.80 U-groove, 6x captive M2.5 hex pockets)
#   - C2 Bead Bezel    (42 x 48 x 3.5 mm, 1.4x0.70 rounded bead, 6x counterbored M2.5 holes, snag-free rim)


def run(_context: str):
    need_write('Step 02 creates Coupon 2 (Back buttons seal)')

    delete_group_by_name('02 coupon 2 back buttons')

    ensure_param('c2_plate_w', '42.0 mm', 'mm', 'Coupon 2 plate width (X)')
    ensure_param('c2_plate_h', '48.0 mm', 'mm', 'Coupon 2 plate height (Y)')
    ensure_param('c2_plate_t', '6.0 mm', 'mm', 'Coupon 2 plate thickness (matches v9 Back Shell wall)')
    ensure_param('c2_slot_w', '18.8 mm', 'mm', 'Back button paddle slot width (v9: 18.0 + 2x0.4)')
    ensure_param('c2_slot_h', '9.8 mm', 'mm', 'Back button paddle slot height (v9: 9.0 + 2x0.4)')
    ensure_param('c2_slot_pitch', '21.0 mm', 'mm', 'Back button paddle center-to-center pitch (v9)')
    ensure_param('c2_bezel_t', '3.5 mm', 'mm', 'Coupon 2 rigid PETG bead bezel thickness')

    start = timeline().count

    with StepGuard('02 coupon 2 back buttons'):
        cx = 65.0
        pw = pv('c2_plate_w')       # 42.0
        ph = pv('c2_plate_h')       # 48.0
        pt = pv('c2_plate_t')       # 6.0
        sw = pv('c2_slot_w')        # 18.8
        sh = pv('c2_slot_h')        # 9.8
        pitch = pv('c2_slot_pitch') # 21.0
        bt = pv('c2_bezel_t')       # 3.5

        gw = pv('cot_groove_w')     # 2.0
        gd = pv('cot_groove_d')     # 0.80
        bw_b = pv('cot_bead_w')     # 1.40
        bh_b = pv('cot_bead_h')     # 0.70

        # U-groove & bead centerline: 23.8 x 35.8 mm rounded rect, R = 3.5 mm
        # Inner wall: 21.8 x 33.8 mm (1.5 mm clear of slots); Outer wall: 25.8 x 37.8 mm
        gc_w, gc_h, gc_r = 23.8, 35.8, 3.5
        bolt_dx = 16.8
        bolt_ys = [-17.9, 0.0, 17.9]
        bolt_pts = [(cx - bolt_dx, y) for y in bolt_ys] + [(cx + bolt_dx, y) for y in bolt_ys]

        # =====================================================================
        # 2A. C2 BUTTON PLATE (Z = 0.0 .. 6.0 mm)
        # =====================================================================
        occ_pl = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c_pl = occ_pl.component
        c_pl.name = 'C2 Button Plate'

        sk = c_pl.sketches.add(c_pl.xYConstructionPlane)
        sk.name = 'sk c2 plate outline'
        add_rounded_rect_xy(sk, cx, 0.0, pw, ph, 4.0, 0.0)
        f_pl = extrude(c_pl, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                       '%f mm' % pt, (0, 0, 1), name='c2 plate body')
        b_pl = f_pl.bodies.item(0)
        b_pl.name = 'C2 Button Plate'
        sk.isLightBulbOn = False

        # Two through paddle slots (18.8 x 9.8 mm at Y = ±10.5 mm, R = 0.5 mm corners)
        sk = c_pl.sketches.add(c_pl.xYConstructionPlane)
        sk.name = 'sk c2 paddle slots'
        for ys in (-pitch / 2.0, pitch / 2.0):
            add_rounded_rect_xy(sk, cx, ys, sw, sh, 0.5, 0.0)
        extrude(c_pl, all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (pt + 2.0), (0, 0, 1), participants=[b_pl], name='c2 paddle slots')
        sk.isLightBulbOn = False

        # Perimeter U-groove cut on top face Z = pt down by gd (0.80 mm)
        pl_top = offset_plane(c_pl, c_pl.xYConstructionPlane, '%f mm' % pt, name='pl c2 plate top')
        sk = c_pl.sketches.add(pl_top)
        sk.name = 'sk c2 u-groove'
        add_rounded_rect_xy(sk, cx, 0.0, gc_w + gw, gc_h + gw, gc_r + gw / 2.0, pt)
        add_rounded_rect_xy(sk, cx, 0.0, gc_w - gw, gc_h - gw, gc_r - gw / 2.0, pt)
        extrude(c_pl, annular_profile(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % gd, (0, 0, -1), participants=[b_pl], name='c2 u-groove cut')
        sk.isLightBulbOn = False

        # Smooth fillets on U-groove bottom (R=0.45 mm) and U-groove + slot top lips (R=0.35 mm)
        z_gb = pt - gd
        gr_bot_edges = [
            e for e in b_pl.edges
            if abs(e.boundingBox.minPoint.z / MM - z_gb) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - z_gb) < 0.05
        ]
        add_fillet(c_pl, gr_bot_edges, '0.45 mm', 'c2 groove bottom fillets')

        gr_top_edges = [
            e for e in b_pl.edges
            if abs(e.boundingBox.minPoint.z / MM - pt) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - pt) < 0.05
            # Exclude outer plate perimeter (|x - cx| > 15 or |y| > 20)
            and abs((e.boundingBox.minPoint.x + e.boundingBox.maxPoint.x) / (2 * MM) - cx) < 14.5
            and abs((e.boundingBox.minPoint.y + e.boundingBox.maxPoint.y) / (2 * MM)) < 20.5
        ]
        add_fillet(c_pl, gr_top_edges, '0.35 mm', 'c2 groove and slot lip fillets')

        # 6x M2.5 bolt clearance holes (Ø 2.80 mm)
        sk = c_pl.sketches.add(c_pl.xYConstructionPlane)
        sk.name = 'sk c2 bolt holes'
        for bx, by in bolt_pts:
            add_circle(sk, (bx, by, 0.0), 2.80)
        extrude(c_pl, all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (pt + 2.0), (0, 0, 1), participants=[b_pl], name='c2 m2.5 bolt holes')
        sk.isLightBulbOn = False

        # 6x Underside captive M2.5 hex nut pockets (5.25 mm AF, 2.60 mm deep from Z=0)
        sk = c_pl.sketches.add(c_pl.xYConstructionPlane)
        sk.name = 'sk c2 hex pockets'
        for bx, by in bolt_pts:
            add_hex_xy(sk, bx, by, 5.25, 0.0, angle_deg=30.0)
        extrude(c_pl, all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.60 mm', (0, 0, 1), participants=[b_pl], name='c2 m2.5 hex pockets')
        sk.isLightBulbOn = False

        # Gentle 0.5 mm bottom outer bed chamfer
        pl_bot_outer = [
            e for e in b_pl.edges
            if abs(e.boundingBox.minPoint.z / MM - 0.0) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - 0.0) < 0.05
            and (abs(e.startVertex.geometry.x / MM - cx) > 19.5
                 or abs(e.startVertex.geometry.y / MM) > 22.5)
        ]
        add_chamfer(c_pl, pl_bot_outer, '0.5 mm', 'c2 plate bed chamfer')

        # =====================================================================
        # 2B. C2 BEAD BEZEL (seated in-situ at Z = 6.12 .. 9.62 mm)
        # =====================================================================
        occ_bz = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c_bz = occ_bz.component
        c_bz.name = 'C2 Bead Bezel'

        z_bz0 = pt + 0.12           # 6.12 mm (0.12 mm nominal nitrile pinch gap above plate)
        z_bz1 = z_bz0 + bt          # 9.62 mm

        pl_bz0 = offset_plane(c_bz, c_bz.xYConstructionPlane, '%f mm' % z_bz0, name='pl c2 bezel base')
        sk = c_bz.sketches.add(pl_bz0)
        sk.name = 'sk c2 bezel outline'
        add_rounded_rect_xy(sk, cx, 0.0, pw, ph, 4.0, z_bz0)
        f_bz = extrude(c_bz, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                       '%f mm' % bt, (0, 0, 1), name='c2 bezel body')
        b_bz = f_bz.bodies.item(0)
        b_bz.name = 'C2 Bead Bezel'
        sk.isLightBulbOn = False

        # Two softened paddle windows (19.4 x 10.4 mm, R = 1.2 mm corners)
        sk = c_bz.sketches.add(pl_bz0)
        sk.name = 'sk c2 bezel windows'
        for ys in (-pitch / 2.0, pitch / 2.0):
            add_rounded_rect_xy(sk, cx, ys, sw + 0.6, sh + 0.6, 1.2, z_bz0)
        extrude(c_bz, all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (bt + 2.0), (0, 0, 1), participants=[b_bz], name='c2 bezel windows')
        sk.isLightBulbOn = False

        # Matching continuous clamping bead protruding downward from Z=z_bz0 by bh_b (0.70 mm)
        sk = c_bz.sketches.add(pl_bz0)
        sk.name = 'sk c2 clamping bead'
        add_rounded_rect_xy(sk, cx, 0.0, gc_w + bw_b, gc_h + bw_b, gc_r + bw_b / 2.0, z_bz0)
        add_rounded_rect_xy(sk, cx, 0.0, gc_w - bw_b, gc_h - bw_b, gc_r - bw_b / 2.0, z_bz0)
        extrude(c_bz, annular_profile(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % bh_b, (0, 0, -1), participants=[b_bz], name='c2 clamping bead')
        sk.isLightBulbOn = False

        # Full-round fillet on clamping bead bottom edges (R = 0.65 mm on 1.40 mm wide bead)
        z_btip = z_bz0 - bh_b
        bead_tip_edges = [
            e for e in b_bz.edges
            if abs(e.boundingBox.minPoint.z / MM - z_btip) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - z_btip) < 0.05
        ]
        add_fillet(c_bz, bead_tip_edges, '0.65 mm', 'c2 clamping bead roundover')

        # Smooth R=0.50 mm fillet on bezel window underside edges (nitrile glides freely)
        bz_win_bot = [
            e for e in b_bz.edges
            if abs(e.boundingBox.minPoint.z / MM - z_bz0) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - z_bz0) < 0.05
            and abs((e.boundingBox.minPoint.x + e.boundingBox.maxPoint.x) / (2 * MM) - cx) < 10.0
            and 4.8 < abs((e.boundingBox.minPoint.y + e.boundingBox.maxPoint.y) / (2 * MM)) < 16.0
        ]
        add_fillet(c_bz, bz_win_bot, '0.50 mm', 'c2 bezel window bottom fillets')

        # 6x M2.5 bolt clearance holes (Ø 2.80 mm)
        sk = c_bz.sketches.add(pl_bz0)
        sk.name = 'sk c2 bezel bolt holes'
        for bx, by in bolt_pts:
            add_circle(sk, (bx, by, z_bz0), 2.80)
        extrude(c_bz, all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (bt + 2.0), (0, 0, 1), participants=[b_bz], name='c2 bezel m2.5 holes')
        sk.isLightBulbOn = False

        # 6x Top counterbores for M2.5 pan heads (Ø 5.50 mm, 1.60 mm deep from Z = z_bz1)
        pl_bz1 = offset_plane(c_bz, c_bz.xYConstructionPlane, '%f mm' % z_bz1, name='pl c2 bezel top')
        sk = c_bz.sketches.add(pl_bz1)
        sk.name = 'sk c2 bezel cbore'
        for bx, by in bolt_pts:
            add_circle(sk, (bx, by, z_bz1), 5.50)
        extrude(c_bz, all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '1.60 mm', (0, 0, -1), participants=[b_bz], name='c2 bezel m2.5 cbore')
        sk.isLightBulbOn = False

        # Smooth 1.2 mm chamfer on bezel top outer perimeter (exact 8 outer edges, excluding counterbore circles)
        bz_top_outer = [
            e for e in b_bz.edges
            if e.geometry.curveType != adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.boundingBox.minPoint.z / MM - z_bz1) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - z_bz1) < 0.05
            and (abs(e.startVertex.geometry.x / MM - cx) > 19.5
                 or abs(e.startVertex.geometry.y / MM) > 22.5)
        ]
        add_chamfer(c_bz, bz_top_outer, '1.2 mm', 'c2 bezel snag-free rim chamfer')

        design.activateRootComponent()

    group_since(start, '02 coupon 2 back buttons')

    for label, _occ, b in visible_solids():
        if label.startswith('C2 '):
            log(label, 'vol=', round(volume_mm3(b), 2), 'bbox=', bbox_mm(b))
