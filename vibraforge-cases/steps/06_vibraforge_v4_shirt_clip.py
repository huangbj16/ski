# Step 06 (v4): Dual-Mode Inside-Shirt Mounting + Zero-Screw Flush PETG C-Clips!
#
# Builds on v3 (zero screws/nuts, flush slide-on PETG C-Clips, caliper USB-C collar, dedicated Mid & End pods)
# and adds DUAL-MODE INSIDE-SHIRT MOUNTING on every Motor Pod Base (while keeping Pod C-Clips & 20 mm Velcro slots!):
#   1. Snap-On Split Shirt-Clamp Ring (Pod Shirt Ring, x5): thin (1.4 mm), open-center (Ø 21.0 mm -> 100% direct
#      LRA floor vibration through base-layer shirt!), XY-flex split ring (zero Z-layer bending in cold PETG, zero
#      supports) that clicks from INSIDE the shirt onto +Y/-Y catch lugs on Pod Base (no holes in shirt; wrap ring
#      in a thin cotton/jersey cloth scrap rather than plastic wrap to stay 100% allergen-safe!).
#   2. 4x Flush Vertical Safety-Pin / Sew Eyes (2.4 x 1.8 mm at Z=0..2.4 mm, 12.4 mm span) built right into the
#      +Y/-Y catch lugs so 304 stainless locking safety/diaper pins pull the pod dead-flat against the base-layer
#      shirt with ZERO plastic inside the shirt!
#   - Exports 11 zero-support 100% PETG STLs to vibraforge-cases/stl/.
#
# Way back to v3: open vibraforge-cases/versions/vibraforge_v03_clips.f3d.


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


def _cut_clip_bay(base_comp, base_body, lid_comp, lid_body,
                  axis, sign_out, edge_pos, center_along,
                  bay_w, spine_d, jaw_d, z_bot_ledge, z_lid_shelf, z_lid_top, tag,
                  cut_spine=True):
    """Cut a flush-recessed C-clip clamping bay on Base + Lid with top snap-detent notch.
    axis='y': outer edge at Y=edge_pos (sign_out=-1 for -Y, +1 for +Y), bay width along X at center_along.
    axis='x': outer edge at X=edge_pos (sign_out=-1 for -X, +1 for +X), bay width along Y at center_along.
    """
    hw = bay_w / 2.0
    # Outer spine recess (0..spine_d inward from edge_pos), full height Z=0..z_lid_top
    # Jaw recess (0..jaw_d inward from edge_pos): Z=0..z_bot_ledge on Base, Z=z_lid_shelf..z_lid_top on Lid
    # Detent notch on Lid: (jaw_d - 2.0)..(jaw_d - 0.2) inward from edge_pos, depth 0.70 mm below z_lid_shelf
    def _box_rect(d0, d1, z):
        p0 = edge_pos - sign_out * d0
        p1 = edge_pos - sign_out * d1
        lo, hi = min(p0, p1), max(p0, p1)
        if axis == 'y':
            return _rect_xy(center_along - hw, center_along + hw, lo, hi, z)
        else:
            return _rect_xy(lo, hi, center_along - hw, center_along + hw, z)

    # 1. Base outer spine recess (Z = 0..z_lid_top) — skipped on pod tabs whose face already ends at spine_d!
    if cut_spine:
        sk = base_comp.sketches.add(base_comp.xYConstructionPlane)
        sk.name = 'sk %s b spine' % tag
        add_poly(sk, _box_rect(-1.5, spine_d, 0.0))
        extrude(base_comp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '15 mm', (0, 0, 1), participants=[base_body], name='%s base spine recess' % tag)
        sk.isLightBulbOn = False

    # 2. Base underside jaw bay (Z = 0..z_bot_ledge -> clean straight bridge, keeps clip flush above Z=0!)
    sk = base_comp.sketches.add(base_comp.xYConstructionPlane)
    sk.name = 'sk %s b jaw' % tag
    add_poly(sk, _box_rect(-1.5, jaw_d, 0.0))
    extrude(base_comp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % z_bot_ledge, (0, 0, 1), participants=[base_body], name='%s base jaw bay' % tag)
    sk.isLightBulbOn = False

    # 3. Lid outer spine recess (Z = z_lid_shelf - 15 .. z_lid_top + 1)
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

    # 4. Lid top jaw recess (Z = z_lid_shelf .. z_lid_top + 1 -> keeps top clip jaw flush!)
    pl_ls = offset_plane(lid_comp, lid_comp.xYConstructionPlane, '%f mm' % z_lid_shelf,
                         name='pl %s l jaw' % tag)
    sk = lid_comp.sketches.add(pl_ls)
    sk.name = 'sk %s l jaw' % tag
    add_poly(sk, _box_rect(-1.5, jaw_d, z_lid_shelf))
    extrude(lid_comp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '%f mm' % (z_lid_top - z_lid_shelf + 2.0), (0, 0, 1), participants=[lid_body],
            name='%s lid jaw bay' % tag)
    sk.isLightBulbOn = False

    # 5. Lid top snap-detent notch (0.70 mm deep below z_lid_shelf so C-clip clicks positively & locks!)
    sk = lid_comp.sketches.add(pl_ls)
    sk.name = 'sk %s l detent' % tag
    add_poly(sk, _box_rect(jaw_d - 2.1, jaw_d - 0.3, z_lid_shelf))
    extrude(lid_comp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
            '0.7 mm', (0, 0, -1), participants=[lid_body], name='%s lid detent notch' % tag)
    sk.isLightBulbOn = False


def _build_c_clip(comp_name, edge_y, sign_out, x_center, clip_w, spine_t, jaw_reach,
                  z_bot_ledge, z_lid_shelf, jaw_t):
    """Build a slide-on flush PETG C-clip seated cleanly inside a Y-edge bay (0 overlaps, prints flat on side!)."""
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cc = occ.component
    cc.name = comp_name

    # Profile in YZ plane at X = x_center - clip_w/2, extruding +X by clip_w!
    # Y coordinates relative to outer case edge_y (sign_out = -1 for -Y edge, +1 for +Y edge):
    #   y_out = edge_y (flush with case exterior!)
    #   y_sp_in = edge_y - sign_out * spine_t (0.20 mm clear of spine recess wall!)
    #   y_tip = edge_y - sign_out * jaw_reach (0.20 mm clear of jaw bay back wall!)
    x0 = x_center - clip_w / 2.0
    pl_yz = offset_plane(cc, cc.yZConstructionPlane, '%f mm' % x0, name='pl %s yz' % comp_name)
    sk = cc.sketches.add(pl_yz)
    sk.name = 'sk %s profile' % comp_name

    y_out = edge_y
    y_sp = edge_y - sign_out * spine_t
    y_det0 = edge_y - sign_out * (jaw_reach - 1.75)
    y_det1 = edge_y - sign_out * (jaw_reach - 0.45)
    y_tip = edge_y - sign_out * jaw_reach

    z_b0 = z_bot_ledge - jaw_t - 0.05        # sits >= 0.05 mm ABOVE Z=0 (flush on skier side!)
    z_b1 = z_bot_ledge - 0.05                # 0.05 mm CAD gap to base ledge -> snug off printer!
    z_t0 = z_lid_shelf + 0.05                # 0.05 mm CAD gap to lid shelf
    z_t1 = z_lid_shelf + jaw_t + 0.05        # flush with lid dome top!
    z_dn = z_lid_shelf - 0.55                # 0.55 mm downward snap-detent nib inside 0.70 mm notch!

    pts = [
        (x0, y_out,  z_b0 + 0.4),            # rounded outer bottom corner
        (x0, y_out - sign_out * 0.4, z_b0),
        (x0, y_tip + sign_out * 0.4, z_b0),
        (x0, y_tip,  z_b0 + 0.4),            # bottom jaw lead-in chamfer
        (x0, y_tip,  z_b1),
        (x0, y_sp,   z_b1),                  # inner C-corner bottom
        (x0, y_sp,   z_t0),                  # inner C-corner top
        (x0, y_det0, z_t0),                  # start of snap-detent nib
        (x0, y_det0 - sign_out * 0.30, z_dn),
        (x0, y_det1 + sign_out * 0.30, z_dn),
        (x0, y_det1, z_t0),                  # ramp finishes 0.35 mm inside detent notch wall
        (x0, y_tip,  z_t0),                  # flat nose of top jaw tip
        (x0, y_tip,  z_t1 - 0.4),
        (x0, y_tip + sign_out * 0.4, z_t1),
        (x0, y_out - sign_out * 0.4, z_t1),
        (x0, y_out,  z_t1 - 0.4),            # rounded outer top corner
    ]
    add_poly(sk, pts)
    f = extrude(cc, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                '%f mm' % clip_w, (1, 0, 0), name='%s body' % comp_name)
    b = f.bodies.item(0)
    b.name = comp_name
    sk.isLightBulbOn = False
    return b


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
        ('jst_cord_w',     '3.4 mm',   'ESTIMATE: 4-pin JST-SH cable width in strain-relief clamp'),
        ('jst_cord_h',     '2.4 mm',   'ESTIMATE: 4-pin JST-SH cable clamp height'),
        ('puck_d',         '20.5 mm',  'MEASURED (STL): stock assembled round LRA puck OD'),
        ('puck_h',         '13.0 mm',  'MEASURED/PARAM: stock puck height (12.5 mm STL + 0.5 mm cap lip)'),
        ('puck_clr',       '0.25 mm',  'DESIGN: per-side drop-in pocket radial clearance'),
        ('pod_floor_t',    '0.8 mm',   'DESIGN: solid rigid PETG skin-facing floor (zero air gap)'),
        ('strap_w',        '21.5 mm',  'DATASHEET: 20 mm Velcro strap slot width (+1.5 mm clearance)'),
        ('strap_t',        '2.8 mm',   'DATASHEET: 20 mm Velcro strap slot thickness'),
        ('shirt_clip_clr', '0.7 mm',   'DESIGN: radial clearance around pod catch lug for base-layer shirt + thin cloth wrap'),
    ]
    for nm, expr, cmt in params:
        _set_param(nm, expr, cmt)

    start = tl.count
    with StepGuard('06 vibraforge ski cases v4 shirt clip'):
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
        strap_w = pv('strap_w')
        strap_t = pv('strap_t')
        shirt_clr = pv('shirt_clip_clr')

        # ==============================================================
        # A. CONTROL UNIT CASE (ZERO SCREWS — 4x FLUSH SLIDE-ON C-CLIPS!)
        # ==============================================================
        cu_floor = 2.2
        z_pcb0 = cu_floor + under_h          # 8.8
        z_pcb1 = z_pcb0 + pcb_t              # 10.4
        z_mcu_top = z_pcb1 + mcu_sh          # 16.4
        z_cu_split = 12.2
        z_cu_ceil = 19.6
        z_cu_top = 22.8

        cu_ox, cu_oy = 62.0, 56.0            # X = ±31.0, Y = ±28.0
        cu_cr = 7.0

        usb1_x = 30.86 - pcb_w / 2.0         # +12.835
        cn_y_top = pcb_h / 2.0 - 19.30       # -2.87
        cn_y_bot = pcb_h / 2.0 - 27.94       # -11.51
        mcu_cx = 19.05 - pcb_w / 2.0         # +1.025
        mcu_cy = pcb_h / 2.0 - (15.49 + 30.86) / 2.0  # -6.745
        boot_x = mcu_cx + boot_dx            # -5.775
        boot_y = mcu_cy + boot_dy            # -12.545

        # ---- A1. CU HARDWARE STAND-INS ----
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

        # ---- A2. CU BOTTOM SHELL (Z = 0..12.2 mm) ----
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

        # 2x molded alignment pins on CU Bottom Shell (Z=12.2..14.6 mm) so lid registers dead-square!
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

        # Pull-out-proof USB-C clamping collar (U1=11.9, U2=6.35, U3=18.4, U5=5.60)
        usb_y_sh = 15.0
        usb_y_pk1 = usb_y_sh + usb_hl + 0.4  # 33.8
        usb_y_end = usb_y_pk1 + 4.7          # 38.5
        usb_pk_w = usb_hw + 0.5              # 12.40
        usb_pk_h = usb_ht + 0.45             # 6.80
        usb_sr_w = usb_sr + 0.15             # 5.75
        usb_sr_h = usb_sr - 0.20             # 5.40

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

        # ---- A3. CU TOP LID (Z = 12.2..22.8 mm) ----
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

        # 2x matching alignment pin sockets (Ø 4.1 mm x 2.8 mm deep -> 0.25 mm/side slip fit)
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

        # Upper USB-C clamping collar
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

        # Cut 4x identical flush C-Clip bays on CU Bottom Shell + CU Top Lid!
        #   - 2 on -Y bottom edge (X=-15.5, +15.5); 2 on -X/+X upper walls (Y=+13.0)
        #   - Bay width 10.0 mm, spine recess 2.6 mm, jaw reach 6.0 mm, ledges Z=2.15 & Z=20.55 mm
        for axis, s_out, epos, calong, tag in [
            ('y', -1.0, -cu_oy / 2.0, -15.5, 'cu clip botL'),
            ('y', -1.0, -cu_oy / 2.0,  15.5, 'cu clip botR'),
            ('x', -1.0, -cu_ox / 2.0,  13.0, 'cu clip topL'),
            ('x',  1.0,  cu_ox / 2.0,  13.0, 'cu clip topR'),
        ]:
            _cut_clip_bay(cub, bcub, cut, bcut, axis, s_out, epos, calong,
                          bay_w=10.0, spine_d=2.6, jaw_d=6.0,
                          z_bot_ledge=2.15, z_lid_shelf=20.55, z_lid_top=z_cu_top, tag=tag)

        # Blind-findable XIAO BOOT guard ring + through bore + LED dimple + tactile chain dot clusters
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

        # ---- A4. CU BOOT PLUNGER ----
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

        # ---- A5. CU PORT PLUG (CN4) ----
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

        # ---- A6. CU C-CLIP (1x shown seated flush in botL bay; print x4 + spares!) ----
        _build_c_clip('CU C-Clip', edge_y=-cu_oy / 2.0, sign_out=-1.0, x_center=-15.5,
                      clip_w=9.5, spine_t=2.4, jaw_reach=5.8,
                      z_bot_ledge=2.15, z_lid_shelf=20.55, jaw_t=2.05)

        # ==============================================================
        # B. MOTOR ARMOR PODS — MIDDLE POD (x2) & END POD (x3), ZERO SCREWS!
        #    2x flush diagonal PETG Pod C-Clips per pod (sliding along ±Y, clear of cables & Velcro!)
        # ==============================================================
        pod_r_in = puck_d / 2.0 + puck_clr   # 10.50
        pod_r_out = pod_r_in + 2.2           # 12.70
        z_pod_split = 8.3
        z_pod_puck1 = pod_fl + puck_h        # 13.80
        z_pod_top = z_pod_puck1 + 2.8        # 16.60
        z_pod_ear = z_pod_top - 2.0          # 14.60 (clamping tab top)

        pod_configs = [
            # (label, px, py, has_output_ear, clip_tab_specs)
            # Each clip tab: (axis, sign_out, edge_pos_rel, center_along_rel)
            #   - Mid: 2 diagonal tabs fused cleanly onto -X/+X cable ears (X=px±17.4, sliding along ±Y),
            #          clearing Velcro strap tabs (px±12.75) by >= 0.90 mm when sliding clips on/off!
            #   - End: 1 tab on -X/+Y cable ear + 1 compact tab centered directly on solid +X wall (Y=0),
            #          so BOTH Mid & End pods take the EXACT SAME Pod C-Clip!
            ('Mid', 68.0,  0.0, True,  [('y',  1.0,  10.8, -17.4), ('y', -1.0, -10.8,  17.4)]),
            ('End', 124.0, 0.0, False, [('y',  1.0,  10.8, -17.4), ('x',  1.0,  17.6,   0.0)]),
        ]

        occ_phw = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        phw = occ_phw.component
        phw.name = 'Pod Hardware'

        for plabel, px, py, has_out, clip_tabs in pod_configs:
            port_sides = [('in', -1.0), ('out', 1.0)] if has_out else [('in', -1.0)]

            pl_puck = offset_plane(phw, phw.xYConstructionPlane, '%f mm' % pod_fl,
                                   name='pl hw puck %s' % plabel)
            sk = phw.sketches.add(pl_puck)
            sk.name = 'sk hw puck %s' % plabel
            add_circle(sk, (px, py, pod_fl), puck_d, 'puck_d')
            f = extrude(phw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        'puck_h', (0, 0, 1), name='hw Round Vibration Unit %s' % plabel)
            f.bodies.item(0).name = 'Round Vibration Unit %s' % plabel
            sk.isLightBulbOn = False

            # ---- POD BASE (Z = 0..8.3 mm) ----
            occ_pb = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cpb = occ_pb.component
            cpb.name = 'Pod %s Base' % plabel

            sk = cpb.sketches.add(cpb.xYConstructionPlane)
            sk.name = 'sk pod %s base cyl' % plabel
            add_circle(sk, (px, py, 0.0), pod_r_out * 2.0)
            f = extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % z_pod_split, (0, 0, 1), name='pod %s base body' % plabel)
            bpb = f.bodies.item(0)
            bpb.name = 'Pod %s Base' % plabel
            sk.isLightBulbOn = False

            sk = cpb.sketches.add(cpb.xYConstructionPlane)
            sk.name = 'sk pod %s base ears' % plabel
            if has_out:
                prof_e = _add_rounded_rect_xy(sk, px, py, 45.6, 10.5, 3.0, 0.0)
            else:
                prof_e = _add_rounded_rect_xy(sk, px - 11.4, py, 22.8, 10.5, 3.0, 0.0)
            extrude(cpb, prof_e, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % z_pod_split, (0, 0, 1), participants=[bpb],
                    name='pod %s base cable ears' % plabel)
            sk.isLightBulbOn = False

            # 2x solid flat-faced C-Clip clamping tabs (10.8 mm wide -> 1.4 mm jaw-guide cheeks flanking 8.0 mm bay;
            # tab face ends cleanly at spine_d=2.4 mm inward so there are ZERO protruding thin fork prongs!)
            for idx, (ax_t, sout_t, epos_r, calong_r) in enumerate(clip_tabs):
                sk = cpb.sketches.add(cpb.xYConstructionPlane)
                sk.name = 'sk pod %s base ctab %d' % (plabel, idx)
                if ax_t == 'y':
                    xc_t = px + calong_r
                    y_in_t = py + sout_t * 1.5
                    y_out_t = py + epos_r - sout_t * 2.4
                    add_poly(sk, _rect_xy(xc_t - 5.4, xc_t + 5.4,
                                          min(y_in_t, y_out_t), max(y_in_t, y_out_t), 0.0))
                else:
                    yc_t = py + calong_r
                    x_in_t = px + sout_t * 9.5
                    x_out_t = px + epos_r - sout_t * 2.4
                    add_poly(sk, _rect_xy(min(x_in_t, x_out_t), max(x_in_t, x_out_t),
                                          yc_t - 5.4, yc_t + 5.4, 0.0))
                extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '%f mm' % z_pod_split, (0, 0, 1), participants=[bpb],
                        name='pod %s base clip tab %d' % (plabel, idx))
                sk.isLightBulbOn = False

            # Dual-mode +Y/-Y inside-shirt catch lugs (Z=0..2.4 mm, |Y|=14.8 mm, 45 deg bottom lead-in chamfer,
            # zero overhangs!) — shared by Pod Shirt Ring AND 4x flush stainless safety-pin/sew eyes!
            pl_lug_yz = offset_plane(cpb, cpb.yZConstructionPlane, '%f mm' % (px - 8.8),
                                     name='pl pod %s shirt lug yz' % plabel)
            for sy_l, ltag in [(1.0, 'posY'), (-1.0, 'negY')]:
                sk = cpb.sketches.add(pl_lug_yz)
                sk.name = 'sk pod %s shirt lug %s' % (plabel, ltag)
                x_l = px - 8.8
                add_poly(sk, [
                    (x_l, py + sy_l * 8.8,  0.0),
                    (x_l, py + sy_l * 14.2, 0.0),
                    (x_l, py + sy_l * 14.8, 0.6),
                    (x_l, py + sy_l * 14.8, 2.4),
                    (x_l, py + sy_l * 8.8,  2.4),
                ])
                extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '17.6 mm', (1, 0, 0), participants=[bpb],
                        name='pod %s base shirt lug %s' % (plabel, ltag))
                sk.isLightBulbOn = False

            # 4x flush vertical safety-pin / sew eyes (2.4 x 1.8 mm through-slots at Z=0..2.4 mm, 12.4 mm span)
            sk_eyes = cpb.sketches.add(cpb.xYConstructionPlane)
            sk_eyes.name = 'sk pod %s pin eyes' % plabel
            for sx_e in (-1.0, 1.0):
                for sy_e in (-1.0, 1.0):
                    ex_c = px + sx_e * 6.2
                    ey_c = py + sy_e * 12.4
                    add_poly(sk_eyes, _rect_xy(ex_c - 1.2, ex_c + 1.2, ey_c - 0.9, ey_c + 0.9, 0.0))
            eye_profs = adsk.core.ObjectCollection.create()
            for p in sk_eyes.profiles:
                eye_profs.add(p)
            extrude(cpb, eye_profs, adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '3 mm', (0, 0, 1), participants=[bpb], name='pod %s base pin eyes' % plabel)
            sk_eyes.isLightBulbOn = False

            pl_pb_fl = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % pod_fl,
                                    name='pl pod %s floor' % plabel)
            sk = cpb.sketches.add(pl_pb_fl)
            sk.name = 'sk pod %s puck pocket' % plabel
            add_circle(sk, (px, py, pod_fl), pod_r_in * 2.0)
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_pod_split - pod_fl + 0.5), (0, 0, 1), participants=[bpb],
                    name='pod %s base puck pocket' % plabel)
            sk.isLightBulbOn = False

            pl_pb_jp = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % (z_pod_split - 2.0),
                                    name='pl pod %s jst plug' % plabel)
            pl_pb_jc = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % (z_pod_split - jst_h / 2.0),
                                    name='pl pod %s jst cord' % plabel)
            for label, sign_x in port_sides:
                x_in = px + sign_x * (pod_r_in - 0.5)
                x_mid = px + sign_x * 16.5
                x_out = px + sign_x * 23.5
                sk = cpb.sketches.add(pl_pb_jp)
                sk.name = 'sk pod %s base plug %s' % (plabel, label)
                add_poly(sk, _rect_xy(min(x_in, x_mid), max(x_in, x_mid), py - 3.1, py + 3.1, z_pod_split - 2.0))
                extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '3 mm', (0, 0, 1), participants=[bpb], name='pod %s base %s plug pocket' % (plabel, label))
                sk.isLightBulbOn = False

                sk = cpb.sketches.add(pl_pb_jc)
                sk.name = 'sk pod %s base cord %s' % (plabel, label)
                add_poly(sk, _rect_xy(min(x_mid - sign_x * 0.5, x_out), max(x_mid - sign_x * 0.5, x_out),
                                      py - jst_w / 2.0, py + jst_w / 2.0, z_pod_split - jst_h / 2.0))
                extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '3 mm', (0, 0, 1), participants=[bpb], name='pod %s base %s cord clamp' % (plabel, label))
                sk.isLightBulbOn = False

            sk = cpb.sketches.add(pl_pb_fl)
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

            # ---- POD LID (Z = 8.3..16.6 mm) ----
            occ_pl = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cpl = occ_pl.component
            cpl.name = 'Pod %s Lid' % plabel

            pl_pl0 = offset_plane(cpl, cpl.xYConstructionPlane, '%f mm' % z_pod_split,
                                  name='pl pod %s lid split' % plabel)
            sk = cpl.sketches.add(pl_pl0)
            sk.name = 'sk pod %s lid cyl' % plabel
            add_circle(sk, (px, py, z_pod_split), pod_r_out * 2.0)
            f = extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % (z_pod_top - z_pod_split), (0, 0, 1), name='pod %s lid body' % plabel)
            bpl = f.bodies.item(0)
            bpl.name = 'Pod %s Lid' % plabel
            sk.isLightBulbOn = False

            sk = cpl.sketches.add(pl_pl0)
            sk.name = 'sk pod %s lid ears' % plabel
            if has_out:
                prof_e = _add_rounded_rect_xy(sk, px, py, 45.6, 10.5, 3.0, z_pod_split)
            else:
                prof_e = _add_rounded_rect_xy(sk, px - 11.4, py, 22.8, 10.5, 3.0, z_pod_split)
            extrude(cpl, prof_e, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (z_pod_ear - z_pod_split), (0, 0, 1), participants=[bpl],
                    name='pod %s lid cable ears' % plabel)
            sk.isLightBulbOn = False

            for idx, (ax_t, sout_t, epos_r, calong_r) in enumerate(clip_tabs):
                sk = cpl.sketches.add(pl_pl0)
                sk.name = 'sk pod %s lid ctab %d' % (plabel, idx)
                if ax_t == 'y':
                    xc_t = px + calong_r
                    y_in_t = py + sout_t * 1.5
                    y_out_t = py + epos_r - sout_t * 2.4
                    add_poly(sk, _rect_xy(xc_t - 5.4, xc_t + 5.4,
                                          min(y_in_t, y_out_t), max(y_in_t, y_out_t), z_pod_split))
                else:
                    yc_t = py + calong_r
                    x_in_t = px + sout_t * 9.5
                    x_out_t = px + epos_r - sout_t * 2.4
                    add_poly(sk, _rect_xy(min(x_in_t, x_out_t), max(x_in_t, x_out_t),
                                          yc_t - 5.4, yc_t + 5.4, z_pod_split))
                extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '%f mm' % (z_pod_ear - z_pod_split), (0, 0, 1), participants=[bpl],
                        name='pod %s lid clip tab %d' % (plabel, idx))
                sk.isLightBulbOn = False

            # 2x integrated 21.5 x 2.8 mm Velcro strap tabs on +Y and -Y (X = px ± 12.75)
            for label, sign_y in [('posY', 1.0), ('negY', -1.0)]:
                y_in = py + sign_y * 10.5
                y_out = py + sign_y * 18.2
                sk = cpl.sketches.add(pl_pl0)
                sk.name = 'sk pod %s strap tab %s' % (plabel, label)
                prof_st = _add_rounded_rect_xy(sk, px, (y_in + y_out) / 2.0,
                                               strap_w + 4.0, abs(y_out - y_in), 2.2, z_pod_split)
                extrude(cpl, prof_st, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '4.5 mm', (0, 0, 1), participants=[bpl], name='pod %s strap tab %s' % (plabel, label))
                sk.isLightBulbOn = False

                y_s0 = py + sign_y * 13.0
                y_s1 = py + sign_y * (13.0 + strap_t)
                sk = cpl.sketches.add(pl_pl0)
                sk.name = 'sk pod %s strap slot %s' % (plabel, label)
                add_poly(sk, _rect_xy(px - strap_w / 2.0, px + strap_w / 2.0,
                                      min(y_s0, y_s1), max(y_s0, y_s1), z_pod_split))
                extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '6 mm', (0, 0, 1), participants=[bpl], name='pod %s strap slot %s' % (plabel, label))
                sk.isLightBulbOn = False

            sk = cpl.sketches.add(pl_pl0)
            sk.name = 'sk pod %s lid puck pocket' % plabel
            add_circle(sk, (px, py, z_pod_split), pod_r_in * 2.0)
            extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (z_pod_puck1 - z_pod_split), (0, 0, 1), participants=[bpl],
                    name='pod %s lid puck pocket' % plabel)
            sk.isLightBulbOn = False

            for label, sign_x in port_sides:
                x_in = px + sign_x * (pod_r_in - 0.5)
                x_mid = px + sign_x * 16.5
                x_out = px + sign_x * 23.5
                sk = cpl.sketches.add(pl_pl0)
                sk.name = 'sk pod %s lid plug %s' % (plabel, label)
                add_poly(sk, _rect_xy(min(x_in, x_mid), max(x_in, x_mid), py - 3.1, py + 3.1, z_pod_split))
                extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '2.0 mm', (0, 0, 1), participants=[bpl], name='pod %s lid %s plug pocket' % (plabel, label))
                sk.isLightBulbOn = False

                sk = cpl.sketches.add(pl_pl0)
                sk.name = 'sk pod %s lid cord %s' % (plabel, label)
                add_poly(sk, _rect_xy(min(x_mid - sign_x * 0.5, x_out), max(x_mid - sign_x * 0.5, x_out),
                                      py - jst_w / 2.0, py + jst_w / 2.0, z_pod_split))
                extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        '%f mm' % (jst_h / 2.0 - 0.1), (0, 0, 1), participants=[bpl],
                        name='pod %s lid %s cord clamp' % (plabel, label))
                sk.isLightBulbOn = False

            # Cut 2x identical flush C-Clip bays on Pod Base + Pod Lid!
            # Bay width 8.0 mm, spine recess 2.4 mm, jaw reach 5.5 mm, ledges Z=2.05 & Z=12.55 mm
            for idx, (ax_t, sout_t, epos_r, calong_r) in enumerate(clip_tabs):
                epos = (py + epos_r) if ax_t == 'y' else (px + epos_r)
                calong = (px + calong_r) if ax_t == 'y' else (py + calong_r)
                _cut_clip_bay(cpb, bpb, cpl, bpl, axis=ax_t, sign_out=sout_t,
                              edge_pos=epos, center_along=calong,
                              bay_w=8.0, spine_d=2.4, jaw_d=5.5,
                              z_bot_ledge=2.05, z_lid_shelf=12.55, z_lid_top=z_pod_ear,
                              tag='pod %s clip %d' % (plabel, idx), cut_spine=False)

            pl_pl_top = offset_plane(cpl, cpl.xYConstructionPlane, '%f mm' % z_pod_top,
                                     name='pl pod %s lid top' % plabel)
            sk = cpl.sketches.add(pl_pl_top)
            sk.name = 'sk pod %s tactile arrow' % plabel
            add_poly(sk, [
                (px - 6.5, py - 1.6, z_pod_top),
                (px + 1.0, py - 1.6, z_pod_top),
                (px + 1.0, py - 4.0, z_pod_top),
                (px + 7.0, py + 0.0, z_pod_top),
                (px + 1.0, py + 4.0, z_pod_top),
                (px + 1.0, py + 1.6, z_pod_top),
                (px - 6.5, py + 1.6, z_pod_top),
            ])
            extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '1 mm', (0, 0, 1), participants=[bpl], name='pod %s tactile arrow' % plabel)
            sk.isLightBulbOn = False

            pl_ear_top = offset_plane(cpl, cpl.xYConstructionPlane, '%f mm' % z_pod_ear,
                                      name='pl pod %s ear top' % plabel)
            sk = cpl.sketches.add(pl_ear_top)
            sk.name = 'sk pod %s input ridge' % plabel
            add_poly(sk, _rect_xy(px - 20.6, px - 18.8, py - 4.0, py + 0.4, z_pod_ear))
            extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '1 mm', (0, 0, 1), participants=[bpl], name='pod %s -X input ridge' % plabel)
            sk.isLightBulbOn = False

        # ---- B3. POD C-CLIP (1x shown seated flush on Pod Mid tab 0; fits BOTH Mid & End pods! Print x10+) ----
        _build_c_clip('Pod C-Clip', edge_y=10.8, sign_out=1.0, x_center=68.0 - 17.4,
                      clip_w=7.5, spine_t=2.2, jaw_reach=5.3,
                      z_bot_ledge=2.05, z_lid_shelf=12.55, jaw_t=1.95)

        # ---- B4. POD SHIRT RING (1x shown seated on Pod Mid Base; fits BOTH Mid & End pods! Print x5) ----
        # Thin (1.4 mm) open-center (Ø 21.0 mm) split PETG ring that flexes in XY (zero Z-layer bending!)
        # and clips from INSIDE the shirt onto the +Y/-Y catch lugs (zero shirt holes; wrap in thin cloth!).
        occ_sr = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        csr = occ_sr.component
        csr.name = 'Pod Shirt Ring'

        sr_px, sr_py = 68.0, 0.0
        z_sr_bot = -1.75
        z_sr_top = -0.35                     # 0.35 mm axial gap below Z=0 for compressed base-layer shirt
        y_lug = 14.8
        y_arm_in = y_lug + shirt_clr         # 15.50 mm (0.70 mm radial fabric clearance outside lug!)
        y_arm_out = y_arm_in + 2.2           # 17.70 mm (2.20 mm sturdy outer arm wall)
        y_hook = y_lug - 0.8                 # 14.00 mm (0.80 mm positive hook behind lug; 1.30 mm off cylinder!)
        z_ramp0 = 2.70                       # 0.30 mm vertical clearance above Z=2.40 lug shelf
        z_ramp1 = z_ramp0 + (y_arm_in - y_hook)  # 4.20 mm -> EXACT 45 deg zero-support underside ramp!
        z_arm_top = z_ramp1 + 0.60           # 4.80 mm (3.50 mm clear below Pod Lid Velcro strap tabs at Z=8.3!)

        pl_sr0 = offset_plane(csr, csr.xYConstructionPlane, '%f mm' % z_sr_bot, name='pl pod shirt ring bot')
        sk = csr.sketches.add(pl_sr0)
        sk.name = 'sk pod shirt ring base'
        add_circle(sk, (sr_px, sr_py, z_sr_bot), 28.4)
        f = extrude(csr, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % (z_sr_top - z_sr_bot), (0, 0, 1), name='pod shirt ring disc')
        bsr = f.bodies.item(0)
        bsr.name = 'Pod Shirt Ring'
        sk.isLightBulbOn = False

        # +Y/-Y flat arm footings joining smoothly into ring base
        for sy_a, atag in [(1.0, 'posY'), (-1.0, 'negY')]:
            sk = csr.sketches.add(pl_sr0)
            sk.name = 'sk pod shirt ring foot %s' % atag
            add_poly(sk, _rect_xy(sr_px - 7.5, sr_px + 7.5,
                                  min(sr_py + sy_a * 11.0, sr_py + sy_a * y_arm_out),
                                  max(sr_py + sy_a * 11.0, sr_py + sy_a * y_arm_out), z_sr_bot))
            extrude(csr, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (z_sr_top - z_sr_bot), (0, 0, 1), participants=[bsr],
                    name='pod shirt ring foot %s' % atag)
            sk.isLightBulbOn = False

        # +Y/-Y snap-catch walls with 45 deg support-free inward catch hooks (X = px ± 7.5)
        pl_sr_yz = offset_plane(csr, csr.yZConstructionPlane, '%f mm' % (sr_px - 7.5),
                                name='pl pod shirt ring arms yz')
        for sy_a, atag in [(1.0, 'posY'), (-1.0, 'negY')]:
            sk = csr.sketches.add(pl_sr_yz)
            sk.name = 'sk pod shirt ring arm %s' % atag
            x_a = sr_px - 7.5
            add_poly(sk, [
                (x_a, sr_py + sy_a * y_arm_in,          z_sr_top),
                (x_a, sr_py + sy_a * y_arm_out,         z_sr_top),
                (x_a, sr_py + sy_a * y_arm_out,         z_arm_top - 0.3),
                (x_a, sr_py + sy_a * (y_arm_out - 0.3), z_arm_top),
                (x_a, sr_py + sy_a * (y_hook + 0.3),    z_arm_top),
                (x_a, sr_py + sy_a * y_hook,            z_arm_top - 0.3),
                (x_a, sr_py + sy_a * y_hook,            z_ramp1),
                (x_a, sr_py + sy_a * y_arm_in,          z_ramp0),
            ])
            extrude(csr, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '15 mm', (1, 0, 0), participants=[bsr], name='pod shirt ring arm %s' % atag)
            sk.isLightBulbOn = False

        # Open center Ø 21.0 mm (zero plastic over vibrating LRA floor!)
        sk = csr.sketches.add(pl_sr0)
        sk.name = 'sk pod shirt ring center bore'
        add_circle(sk, (sr_px, sr_py, z_sr_bot), 21.0)
        extrude(csr, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3 mm', (0, 0, 1), participants=[bsr], name='pod shirt ring open center')
        sk.isLightBulbOn = False

        # -X expansion split (5.0 mm gap -> entire ring flexes gently in XY, zero Z-layer bending!)
        sk = csr.sketches.add(pl_sr0)
        sk.name = 'sk pod shirt ring split'
        add_poly(sk, _rect_xy(sr_px - 16.0, sr_px - 9.0, sr_py - 2.5, sr_py + 2.5, z_sr_bot))
        extrude(csr, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3 mm', (0, 0, 1), participants=[bsr], name='pod shirt ring xy flex split')
        sk.isLightBulbOn = False

        # Smooth 0.5 mm underside edge fillet so ring feels pebble-smooth under thin cloth wrap
        sr_bot_edges = [
            e for e in bsr.edges
            if abs(e.boundingBox.minPoint.z / MM - z_sr_bot) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - z_sr_bot) < 0.05
        ]
        _add_fillet(csr, sr_bot_edges, '0.5 mm', 'pod shirt ring underside comfort fillet')

        design.activateRootComponent()

    group_since(start, '06 vibraforge ski cases v4 shirt clip')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
