# Step 23 (v14): High Horizontal u.FL Antenna Exit + Sealing Filler Tab (100% Zero-Support!)
#
# Updates v11 Control Unit Case (keeps BOOT button fix & open straight USB-C exit 100% intact!):
#   - Eliminates the downward coax bend seen in IMG_3877 by raising the -Y antenna exit window up to
#     exact XIAO u.FL height (Z = 23.2..27.6 mm, X = +6.0 mm, right at XIAO +X edge = +7.65 mm!):
#       * CU Top Lid: extends the 4.4 mm wide -Y lay-in slot straight up from Z = 12.6 to Z = 27.6 mm
#         (open-topped U-channel upside-down -> 100% zero supports; never unplug u.FL or thread pad!).
#       * CU Bottom Shell: replaces the low Z=11..12.6 notch with a 4.0 x 10.3 mm vertical sealing
#         filler tab rising straight up from Z = 12.6 to Z = 23.2 mm (0.20 mm/side slip fit inside the
#         lid slot, 0.5 mm filleted top coax saddle, prints right-side-up with zero supports!).
#       * Assembled: sealed below the coax, leaving only a neat 4.4 x 4.4 mm straight horizontal
#         exit window right at XIAO u.FL height (Z = 23.2..27.6 mm)!
#   - CU Boot Plunger, CU Port Plug, and CU C-Clip are 100% UNCHANGED (no need to reprint!).
#
# Way back to v11 (low split-seam antenna slot): open versions/vibraforge_v11_cu_fixes.f3d.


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
        ('pcb_w',          '36.3 mm',  'MEASURED (caliper A): Small Control Unit PCB width (X)'),
        ('pcb_h',          '32.85 mm', 'MEASURED (caliper B): Small Control Unit PCB height (Y)'),
        ('pcb_t',          '1.6 mm',   'DATASHEET: PCB thickness'),
        ('pcb_clr',        '0.45 mm',  'DESIGN: per-side PCB cradle clearance'),
        ('under_pcb_h',    '7.0 mm',   'MEASURED (caliper G=8.0 - 1.6 = 6.4 mm below PCB + 0.6 mm clearance)'),
        ('xiao_w',         '21.0 mm',  'DATASHEET: XIAO ESP32-S3 length along X (USB-C facing -X)'),
        ('xiao_h',         '17.5 mm',  'DATASHEET: XIAO ESP32-S3 width along Y'),
        ('mcu_stack_h',    '16.03 mm', 'MEASURED (caliper F1=17.63 - 1.6): female headers + XIAO USB-C top above PCB'),
        ('mcu_cx',         '-2.85 mm', 'PHOTO-VERIFIED (IMG_3873): XIAO center X (USB-C front at X=-13.35)'),
        ('mcu_cy',         '-6.75 mm', 'EASYEDA H1/H2 + IMG_3873: XIAO center Y (spans Y=-15.5..+2.0 mm!)'),
        ('xiao_boot_dx',   '-6.50 mm', 'PHOTO+DATASHEET: BOOT switch X offset from XIAO center (boot_x=-9.35)'),
        ('xiao_boot_dy',   '6.10 mm',  'PHOTO+DATASHEET: BOOT switch Y offset from XIAO center (boot_y=-0.65)'),
        ('usbc_housing_w', '11.9 mm',  'MEASURED (U1): USB-C rigid housing width'),
        ('usbc_housing_t', '6.35 mm',  'MEASURED (U2): USB-C rigid housing thickness'),
        ('usbc_open_w',    '12.8 mm',  'v11 FIX: straight-through open USB-C exit width (no narrowing!)'),
        ('usbc_open_h',    '7.6 mm',   'v11 FIX: straight-through open USB-C exit height (clears tapered boot!)'),
        ('ant_slot_x',     '6.0 mm',   'v14 FIX: -Y high antenna exit X (aligned with XIAO +X u.FL edge, clear of +10.5 C-clip!)'),
        ('ant_slot_w',     '4.4 mm',   'v14 FIX: CU Top Lid vertical lay-in antenna slot width'),
        ('ant_tab_z_top',  '23.2 mm',  'v14 FIX: CU Bottom Shell sealing filler tab top Z (leaves 4.4 x 4.4 mm window at Z=23.2..27.6)'),
        ('jst_cord_w',     '3.8 mm',   'MEASURED/FIT: widened 4-pin JST-SH cable channel'),
        ('jst_cord_h',     '2.6 mm',   'MEASURED/FIT: 4-pin JST-SH cable clamp height'),
    ]
    for nm, expr, cmt in params:
        _set_param(nm, expr, cmt)

    start = tl.count
    with StepGuard('23 vibraforge v14 CU high antenna exit'):
        pcb_w = pv('pcb_w')
        pcb_h = pv('pcb_h')
        pcb_t = pv('pcb_t')
        pcb_clr = pv('pcb_clr')
        under_h = pv('under_pcb_h')
        xiao_w = pv('xiao_w')
        xiao_h = pv('xiao_h')
        mcu_sh = pv('mcu_stack_h')
        mcu_cx = pv('mcu_cx')
        mcu_cy = pv('mcu_cy')
        boot_dx = pv('xiao_boot_dx')
        boot_dy = pv('xiao_boot_dy')
        usb_open_w = pv('usbc_open_w')
        usb_open_h = pv('usbc_open_h')
        ant_x = pv('ant_slot_x')
        ant_w = pv('ant_slot_w')
        ant_tab_z = pv('ant_tab_z_top')
        jst_w = pv('jst_cord_w')
        jst_h = pv('jst_cord_h')

        cu_floor = 2.2
        z_pcb0 = cu_floor + under_h          # 9.20
        z_pcb1 = z_pcb0 + pcb_t              # 10.80
        z_xiao_pcb_top = z_pcb1 + 13.49      # 24.29 (F2=15.09 - 1.60)
        z_boot_dome = z_xiao_pcb_top + 0.60  # 24.89 (silver B switch dome top)
        z_mcu_top = z_pcb1 + mcu_sh          # 26.83 (F1=17.63 - 1.60, XIAO silver USB-C top)
        z_cu_split = z_pcb1 + 1.8            # 12.60 (centered on USB-C & JST-SH plugs)
        z_cu_ceil = 27.60                    # +0.77 mm above XIAO USB-C top
        z_boot_pk_top = 30.00                # captive BOOT plunger flange ceiling
        z_cu_top = 33.00                     # 100% flat upside-down roof!
        z_cu_lid_shelf = z_cu_top - 2.25     # 30.75 (CU C-Clip top shelf)

        cu_ox, cu_oy = 62.0, 56.0
        cu_cr = 7.0

        usb1_x = pcb_w / 2.0 - 5.30          # +12.85
        cn_y_bot = -pcb_h / 2.0 + 4.40       # -12.025
        cn_y_top = -pcb_h / 2.0 + 13.00      # -3.425
        boot_x = mcu_cx + boot_dx            # -9.35
        boot_y = mcu_cy + boot_dy            # -0.65 (DEAD-CENTER on XIAO B button in IMG_3873!)

        # ---- 1. CU HARDWARE STAND-INS (CORRECTED XIAO POSITION!) ----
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

        # ---- 2. CU BOTTOM SHELL (Z = 0..12.60 mm) ----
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
        add_poly(sk, _rect_xy(-(pcb_w / 2.0 + pcb_clr), (pcb_w / 2.0 + pcb_clr),
                              -(pcb_h / 2.0 + pcb_clr), (pcb_h / 2.0 + pcb_clr), cu_floor))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_split - cu_floor + 0.5), (0, 0, 1), participants=[bcub],
                name='cu under-PCB full pocket')
        sk.isLightBulbOn = False

        for pname, x0_p, x1_p, y0_p, y1_p in [
            ('posX bare edge',    15.8,  19.2, -17.2,  6.5),
            ('negX bare pad',    -19.2, -15.8,  -6.5,  1.0),
            ('negX negY corner', -19.2, -15.8, -17.2, -13.8),
        ]:
            sk = cub.sketches.add(pl_cub_fl)
            sk.name = 'sk cu pcb pad %s' % pname
            add_poly(sk, _rect_xy(x0_p, x1_p, y0_p, y1_p, cu_floor))
            extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % under_h, (0, 0, 1), participants=[bcub], name='cu pcb pad %s' % pname)
            sk.isLightBulbOn = False

        # FIX 3: Straight-through open +Y USB-C collar (NO NARROWING! 12.8 x 7.6 mm straight out Y=35.0!)
        usb_y_sh = 15.0
        usb_y_end = 35.0
        usb_collar_w = 18.0  # 2.6 mm sturdy walls flanking 12.8 mm straight opening!

        sk = cub.sketches.add(cub.xYConstructionPlane)
        sk.name = 'sk cu bot usb collar'
        prof_col = _add_rounded_rect_xy(sk, usb1_x, (26.0 + usb_y_end) / 2.0,
                                        usb_collar_w, usb_y_end - 26.0, 3.0, 0.0)
        extrude(cub, prof_col, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % z_cu_split, (0, 0, 1), participants=[bcub], name='cu bot usb collar')
        sk.isLightBulbOn = False

        pl_cub_usb = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % (z_cu_split - usb_open_h / 2.0),
                                  name='pl cu bot usb')
        sk = cub.sketches.add(pl_cub_usb)
        sk.name = 'sk cu bot usb open'
        add_poly(sk, _rect_xy(usb1_x - usb_open_w / 2.0, usb1_x + usb_open_w / 2.0,
                              usb_y_sh, usb_y_end + 1.5, z_cu_split - usb_open_h / 2.0))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bcub], name='cu bot usb open straight channel')
        sk.isLightBulbOn = False

        # v14 FIX (Option 2): Vertical sealing filler tab rising from CU Bottom Shell (Z=12.6..23.2 mm)
        # into CU Top Lid's tall 4.4 mm lay-in slot (0.20 mm/side slip clearance; 0.5 mm smooth top saddle!).
        ant_tab_w = ant_w - 0.40  # 4.00 mm (0.20 mm/side clearance inside 4.40 mm lid slot!)
        sk = cub.sketches.add(pl_cub_top)
        sk.name = 'sk cu bot ant filler tab'
        add_poly(sk, _rect_xy(ant_x - ant_tab_w / 2.0, ant_x + ant_tab_w / 2.0,
                              -cu_oy / 2.0, -17.70, z_cu_split))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (ant_tab_z - z_cu_split), (0, 0, 1), participants=[bcub],
                name='cu bot -Y antenna sealing tab')
        sk.isLightBulbOn = False

        tab_top_edges = [
            e for e in bcub.edges
            if abs(e.boundingBox.minPoint.z / MM - ant_tab_z) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - ant_tab_z) < 0.05
            and e.boundingBox.minPoint.x / MM > ant_x - ant_tab_w / 2.0 - 0.2
            and e.boundingBox.maxPoint.x / MM < ant_x + ant_tab_w / 2.0 + 0.2
            and e.boundingBox.maxPoint.y / MM < -17.0
        ]
        _add_fillet(cub, tab_top_edges, '0.5 mm', 'cu bot antenna tab smooth saddle fillet')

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

        # ---- 3. CU TOP LID (Z = 12.60..33.00 mm — 100% ZERO-SUPPORT UPSIDE-DOWN!) ----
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

        # FIX 2: Captive BOOT plunger flange pocket centered on REAL B switch (-9.35, -0.65)!
        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid boot flange pocket'
        add_circle(sk, (boot_x, boot_y, z_cu_split), 14.2)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_boot_pk_top - z_cu_split), (0, 0, 1), participants=[bcut],
                name='cu lid boot flange pocket')
        sk.isLightBulbOn = False

        # Optional internal coax/slack recess along +Y open ceiling (clear of BOOT pocket Y=[-7.75..+6.45]!)
        pl_ant = offset_plane(cut, cut.xYConstructionPlane, '%f mm' % (z_cu_ceil - 0.5), name='pl cu antenna')
        sk = cut.sketches.add(pl_ant)
        sk.name = 'sk cu antenna pocket'
        add_poly(sk, _rect_xy(-18.0, 18.0, 7.5, 16.5, z_cu_ceil - 0.5))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.2 mm', (0, 0, 1), participants=[bcut], name='cu internal coax slack recess')
        sk.isLightBulbOn = False

        # FIX 3: Flush +Y USB-C collar (Z=12.6..33.0 -> prints flat upside-down!) + straight 12.8 x 7.6 mm open exit!
        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid usb collar'
        prof_lcol = _add_rounded_rect_xy(sk, usb1_x, (26.0 + usb_y_end) / 2.0,
                                         usb_collar_w, usb_y_end - 26.0, 3.0, z_cu_split)
        extrude(cut, prof_lcol, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (z_cu_top - z_cu_split), (0, 0, 1), participants=[bcut], name='cu lid usb collar flush')
        sk.isLightBulbOn = False

        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid usb open'
        add_poly(sk, _rect_xy(usb1_x - usb_open_w / 2.0, usb1_x + usb_open_w / 2.0,
                              usb_y_sh, usb_y_end + 1.5, z_cu_split))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (usb_open_h / 2.0), (0, 0, 1), participants=[bcut], name='cu lid usb open straight channel')
        sk.isLightBulbOn = False

        # v14 FIX (Option 2): Full-height -Y lay-in antenna coax slot (Z=12.6..27.6 mm -> open U-slot upside-down!)
        # Slides cleanly over CU Bottom Shell's sealing tab (Z=12.6..23.2), leaving a 4.4 x 4.4 mm exit at u.FL height!
        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid ant exit'
        add_poly(sk, _rect_xy(ant_x - ant_w / 2.0, ant_x + ant_w / 2.0,
                              -cu_oy / 2.0 - 1.5, -16.0, z_cu_split))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_ceil - z_cu_split), (0, 0, 1), participants=[bcut],
                name='cu lid -Y high antenna coax slot')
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

        # Recessed zero-support BOOT guide bore + 45-deg conical tactile finger-well at REAL (-9.35, -0.65)!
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
        _add_chamfer(cut, boot_rim_edges, '1.2 mm', 'cu boot 45deg tactile finger dish')

        # Closed translucent LED dimple over PCB status LED (shifted to +Y side at (6.0, 10.0), clear of BOOT!)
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

        # ---- 4. CAPTIVE ZERO-SUPPORT CU BOOT PLUNGER (v14: WIDER Ø 2.9 mm TIP + ANTI-TILT STEM!) ----
        occ_bp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cbp = occ_bp.component
        cbp.name = 'CU Boot Plunger'

        pl_bp_xz = offset_y_plane(cbp, '%f mm' % boot_y, name='pl cu boot plunger xz')
        sk_bp = cbp.sketches.add(pl_bp_xz)
        sk_bp.name = 'sk cu boot plunger revolve'
        z_bp_top = z_cu_top - 0.50           # 32.50
        bp_pts = [
            (boot_x + 0.0,  boot_y, z_bp_top),
            (boot_x + 4.2,  boot_y, z_bp_top),
            (boot_x + 4.6,  boot_y, z_bp_top - 0.40),       # Ø 9.20 mm stem (0.20 mm/side anti-tilt fit in Ø 9.6 bore!)
            (boot_x + 4.6,  boot_y, z_boot_pk_top - 0.20),  # 29.80
            (boot_x + 6.1,  boot_y, z_boot_pk_top - 1.70),  # 28.30 (45 deg upside-down self-supporting flare!)
            (boot_x + 6.1,  boot_y, z_boot_pk_top - 2.10),  # 27.90 (+1.07 mm above USB-C; +0.27 mm clear at -0.8 press!)
            (boot_x + 1.45, boot_y, z_boot_pk_top - 2.10),  # Ø 2.90 mm widened tip (+74% area, 0.25 mm clear of USB-C!)
            (boot_x + 1.45, boot_y, z_boot_dome + 0.16),    # 25.05 (+0.16 mm above B dome -> crisp reliable click!)
            (boot_x + 0.0,  boot_y, z_boot_dome + 0.16),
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

        # ---- 5. CU PORT PLUG (CN4) & CU C-CLIP ----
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

        design.activateRootComponent()

    group_since(start, '23 vibraforge v14 CU high antenna exit')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
