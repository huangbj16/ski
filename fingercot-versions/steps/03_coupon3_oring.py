# Step 03: Coupon 3 — Upright-Printed 2.0 mm Buna-N O-Ring Groove Depth & Splice Test
#
# Built in isolated Fusion document (--doc fingercot_coupons --project fingercot-versions).
# Oriented UPRIGHT (Z = 0..45 mm, sealing faces vertical in XZ plane) to match v2's vertical Y = 0
# clamshell split plane layer-line orientation and 320-grit flat lapping prep.
#
# Bodies created (all 45 x 45 x 10 mm, 22 x 22 x 6 mm dry-tissue cavity, 4x corner M3 bolts):
#   - C3 Flat Lid      (X=130, Y=0.2..10.2)  — shared flat mating lid w/ 4x captive M3 hex pockets, labeled "LID"
#   - C3 Groove 1.72   (X=130, Y=-10.0..0.0) — nominal 1.72 mm deep x 2.65 mm wide groove (~14% squeeze), "1.72"
#   - C3 Groove 1.65   (X=185, Y=-10.0..0.0) — tighter 1.65 mm deep x 2.65 mm wide groove (~17.5% squeeze), "1.65"
#   - C3 Groove 1.78   (X=240, Y=-10.0..0.0) — lighter 1.78 mm deep x 2.65 mm wide groove (~11% squeeze), "1.78"
#
# O-ring centerline: 30.0 x 30.0 mm rounded square, R = 6.0 mm corners -> 109.7 mm (~110 mm) loop length.
# Includes 4 tiny outer-wall retention pips (local 1.90 mm pinch for Ø 2.0 mm Buna-N cord).


def _add_upright_block_profile(sketch, cx, cz, w, h, bot_cham, top_r, y):
    """45x45 upright profile in XZ plane: dead-flat bottom (Z=0) with 45-deg bottom corner chamfers
    for support-free upright printing, and rounded top corners."""
    hw = w / 2.0
    hh = h / 2.0
    z0 = cz - hh
    z1 = cz + hh
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    d45 = top_r * math.sqrt(0.5)

    # Bottom flat edge -> BR 45 deg chamfer -> Right edge -> TR arc -> Top edge -> TL arc -> Left edge -> BL chamfer
    l_bot = lines.addByTwoPoints(
        sk_pt(sketch, (cx - hw + bot_cham, y, z0)),
        sk_pt(sketch, (cx + hw - bot_cham, y, z0)),
    )
    l_br = lines.addByTwoPoints(l_bot.endSketchPoint, sk_pt(sketch, (cx + hw, y, z0 + bot_cham)))
    l_rgt = lines.addByTwoPoints(l_br.endSketchPoint, sk_pt(sketch, (cx + hw, y, z1 - top_r)))
    a_tr = arcs.addByThreePoints(
        l_rgt.endSketchPoint,
        sk_pt(sketch, (cx + hw - top_r + d45, y, z1 - top_r + d45)),
        sk_pt(sketch, (cx + hw - top_r, y, z1)),
    )
    pt_tr = _arc_other_end(a_tr, l_rgt.endSketchPoint)
    l_top = lines.addByTwoPoints(pt_tr, sk_pt(sketch, (cx - hw + top_r, y, z1)))
    a_tl = arcs.addByThreePoints(
        l_top.endSketchPoint,
        sk_pt(sketch, (cx - hw + top_r - d45, y, z1 - top_r + d45)),
        sk_pt(sketch, (cx - hw, y, z1 - top_r)),
    )
    pt_tl = _arc_other_end(a_tl, l_top.endSketchPoint)
    l_lft = lines.addByTwoPoints(pt_tl, sk_pt(sketch, (cx - hw, y, z0 + bot_cham)))
    l_bl = lines.addByTwoPoints(l_lft.endSketchPoint, l_bot.startSketchPoint)
    return [l_bot, l_br, l_rgt, a_tr, l_top, a_tl, l_lft, l_bl]


def _deboss_label_xz(component, body_obj, text_str, cx, cz, y_face, cut_dir_y, height_mm=7.0, depth_mm=0.5):
    """Deboss a readable label onto an XZ face (best-effort; logs warning if font unavailable)."""
    try:
        pl = offset_y_plane(component, '%f mm' % y_face, name='pl label %s' % text_str)
        sk = component.sketches.add(pl)
        sk.name = 'sk label %s' % text_str
        texts = sk.sketchTexts
        # Define bounding box in sketch space centered on (cx, cz)
        hw = max(8.0, len(text_str) * height_mm * 0.45)
        hh = height_mm * 0.75
        p1 = sk_pt(sk, (cx - hw, y_face, cz - hh))
        p2 = sk_pt(sk, (cx + hw, y_face, cz + hh))
        # Ensure p1 < p2 in sketch coords so text isn't upside-down/mirrored
        x_lo, x_hi = min(p1.x, p2.x), max(p1.x, p2.x)
        y_lo, y_hi = min(p1.y, p2.y), max(p1.y, p2.y)
        ti = texts.createInput2(text_str, height_mm * MM)
        ti.setAsMultiLine(
            adsk.core.Point3D.create(x_lo, y_lo, 0),
            adsk.core.Point3D.create(x_hi, y_hi, 0),
            adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
            adsk.core.VerticalAlignments.MiddleVerticalAlignment,
            0.0,
        )
        ti.fontName = 'Arial'
        ti.isVerticalFlip = True               # xZConstructionPlane sketch +Y points along -Z
        ti.isHorizontalFlip = (cut_dir_y < 0)  # Mirror if viewing from +Y back side so readable from outside
        st = texts.add(ti)
        col = adsk.core.ObjectCollection.create()
        col.add(st)
        extrude(component, col, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % depth_mm, (0, cut_dir_y, 0), participants=[body_obj],
                name='deboss %s' % text_str)
        sk.isLightBulbOn = False
        log('debossed label %r on %s' % (text_str, body_obj.name))
    except Exception as exc:
        log('WARNING: label deboss %r failed (non-fatal): %s' % (text_str, exc))


def _build_c3_half(comp_name, cx, y0, thickness, groove_depth, label_text, is_lid=False):
    """Build either C3 Flat Lid (is_lid=True, mating face at y0 facing -Y) or a Groove Half
    (is_lid=False, mating face at y0 + thickness = 0.0 facing +Y)."""
    w = pv('c3_block_w')        # 45.0
    cz = w / 2.0                # 22.5 (bottom rests dead-flat at Z = 0)
    gw = pv('oring_groove_w')   # 2.65
    gc_s = 30.0                 # 30x30 mm O-ring centerline (R=6.0 -> 109.7 mm loop)
    gc_r = 6.0
    cav_s = 22.0                # 22x22 mm dry-tissue cavity
    cav_d = 6.0
    bolt_dxy = 18.0
    bolts = [
        (cx - bolt_dxy, cz - bolt_dxy),
        (cx + bolt_dxy, cz - bolt_dxy),
        (cx + bolt_dxy, cz + bolt_dxy),
        (cx - bolt_dxy, cz + bolt_dxy),
    ]

    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = comp_name

    # Main 45 x 45 x 10 mm upright block extruded in +Y from y0 to y0 + thickness
    pl0 = offset_y_plane(c, '%f mm' % y0, name='pl %s base' % comp_name)
    sk = c.sketches.add(pl0)
    sk.name = 'sk %s outline' % comp_name
    _add_upright_block_profile(sk, cx, cz, w, w, 2.5, 4.0, y0)
    f = extrude(c, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                '%f mm' % thickness, (0, 1, 0), name='%s body' % comp_name)
    b = f.bodies.item(0)
    b.name = comp_name
    sk.isLightBulbOn = False

    y_mate = y0 if is_lid else (y0 + thickness)
    y_back = (y0 + thickness) if is_lid else y0
    in_dir = 1 if is_lid else -1    # Direction from mating face into the solid block

    # Dry-tissue interior cavity (22 x 22 x 6 mm, R=3.0 mm corners) cut inward from mating face
    pl_m = offset_y_plane(c, '%f mm' % y_mate, name='pl %s mate' % comp_name)
    sk = c.sketches.add(pl_m)
    sk.name = 'sk %s cavity' % comp_name
    add_rounded_rect_xz(sk, cx, cz, cav_s, cav_s, 3.0, y_mate)
    extrude(c, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % cav_d, (0, in_dir, 0), participants=[b], name='%s cavity' % comp_name)
    sk.isLightBulbOn = False

    # O-ring groove + 4 tiny retention pips (Groove Halves only)
    if not is_lid and groove_depth is not None:
        sk = c.sketches.add(pl_m)
        sk.name = 'sk %s groove' % comp_name
        add_rounded_rect_xz(sk, cx, cz, gc_s + gw, gc_s + gw, gc_r + gw / 2.0, y_mate)
        add_rounded_rect_xz(sk, cx, cz, gc_s - gw, gc_s - gw, gc_r - gw / 2.0, y_mate)
        extrude(c, annular_profile(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % groove_depth, (0, in_dir, 0), participants=[b],
                name='%s oring groove' % comp_name)
        sk.isLightBulbOn = False

        # 4 tiny outer-wall retention pips (protrude 0.75 mm inward from outer groove wall -> 1.90 mm local pinch
        # for Ø 2.0 mm Buna-N cord; 1.6 mm long, 0.60 mm deep near groove mouth Y = -0.6..0.0)
        r_out = gc_s / 2.0 + gw / 2.0   # 16.325 mm from center
        pip_protr = 0.75                # inward from outer groove wall (local gap = 2.65 - 0.75 = 1.90 mm)
        pip_len = 1.60
        pip_d = 0.60
        sk = c.sketches.add(pl_m)
        sk.name = 'sk %s retention pips' % comp_name
        # Left, Right, Top, Bottom straight midpoints (each anchored 0.4 mm into solid outer wall for clean Join)
        add_poly(sk, [(cx - r_out - 0.4, y_mate, cz - pip_len / 2.0),
                      (cx - r_out + pip_protr, y_mate, cz - pip_len / 2.0),
                      (cx - r_out + pip_protr, y_mate, cz + pip_len / 2.0),
                      (cx - r_out - 0.4, y_mate, cz + pip_len / 2.0)])
        add_poly(sk, [(cx + r_out - pip_protr, y_mate, cz - pip_len / 2.0),
                      (cx + r_out + 0.4, y_mate, cz - pip_len / 2.0),
                      (cx + r_out + 0.4, y_mate, cz + pip_len / 2.0),
                      (cx + r_out - pip_protr, y_mate, cz + pip_len / 2.0)])
        add_poly(sk, [(cx - pip_len / 2.0, y_mate, cz + r_out - pip_protr),
                      (cx + pip_len / 2.0, y_mate, cz + r_out - pip_protr),
                      (cx + pip_len / 2.0, y_mate, cz + r_out + 0.4),
                      (cx - pip_len / 2.0, y_mate, cz + r_out + 0.4)])
        add_poly(sk, [(cx - pip_len / 2.0, y_mate, cz - r_out - 0.4),
                      (cx + pip_len / 2.0, y_mate, cz - r_out - 0.4),
                      (cx + pip_len / 2.0, y_mate, cz - r_out + pip_protr),
                      (cx - pip_len / 2.0, y_mate, cz - r_out + pip_protr)])
        extrude(c, all_profiles(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % pip_d, (0, in_dir, 0), participants=[b],
                name='%s retention pips' % comp_name)
        sk.isLightBulbOn = False

    # 4x Corner M3 through-holes (Ø 3.30 mm, outside the O-ring loop)
    sk = c.sketches.add(pl0)
    sk.name = 'sk %s m3 holes' % comp_name
    for bx, bz in bolts:
        add_circle(sk, (bx, y0, bz), 3.30)
    extrude(c, all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (thickness + 2.0), (0, 1, 0), participants=[b],
            name='%s m3 holes' % comp_name)
    sk.isLightBulbOn = False

    # Captive M3 hex-nut pockets on back face of C3 Flat Lid (5.70 mm AF, 2.80 mm deep)
    if is_lid:
        pl_b = offset_y_plane(c, '%f mm' % y_back, name='pl %s hex pockets' % comp_name)
        sk = c.sketches.add(pl_b)
        sk.name = 'sk %s m3 hex' % comp_name
        for bx, bz in bolts:
            add_hex_xz(sk, bx, bz, 5.70, y_back, angle_deg=0.0)
        extrude(c, all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.80 mm', (0, -1, 0), participants=[b], name='%s m3 hex pockets' % comp_name)
        sk.isLightBulbOn = False

    # Debossed label on back face so pieces can never be mixed up in freezer testing
    _deboss_label_xz(c, b, label_text, cx, cz, y_back, -in_dir, height_mm=7.5, depth_mm=0.5)
    return b


def run(_context: str):
    need_write('Step 03 creates Coupon 3 (Buna-N O-ring groove depth test)')

    delete_group_by_name('03 coupon 3 oring')

    ensure_param('c3_block_w', '45.0 mm', 'mm', 'Coupon 3 upright block width/height')
    ensure_param('c3_half_t', '10.0 mm', 'mm', 'Coupon 3 each half thickness')
    ensure_param('oring_d', '2.0 mm', 'mm', 'Buna-N 70A O-ring cord diameter')
    ensure_param('oring_groove_w', '2.65 mm', 'mm', 'O-ring groove width (~25% expansion room)')
    ensure_param('oring_d_tight', '1.65 mm', 'mm', 'Coupon 3 tight groove depth (~17.5% squeeze)')
    ensure_param('oring_d_nom', '1.72 mm', 'mm', 'Coupon 3 nominal groove depth (~14% squeeze)')
    ensure_param('oring_d_light', '1.78 mm', 'mm', 'Coupon 3 light groove depth (~11% squeeze)')

    start = timeline().count

    with StepGuard('03 coupon 3 oring'):
        t = pv('c3_half_t')     # 10.0

        # Shared flat lid mated 0.20 mm across from the nominal 1.72 mm groove half
        _build_c3_half('C3 Flat Lid',    130.0,  0.20, t, None,               'LID',  is_lid=True)
        _build_c3_half('C3 Groove 1.72', 130.0, -t,    t, pv('oring_d_nom'),  '1.72', is_lid=False)
        _build_c3_half('C3 Groove 1.65', 185.0, -t,    t, pv('oring_d_tight'),'1.65', is_lid=False)
        _build_c3_half('C3 Groove 1.78', 240.0, -t,    t, pv('oring_d_light'),'1.78', is_lid=False)

        design.activateRootComponent()

    group_since(start, '03 coupon 3 oring')

    for label, _occ, b in visible_solids():
        if label.startswith('C3 '):
            log(label, 'vol=', round(volume_mm3(b), 2), 'bbox=', bbox_mm(b))
