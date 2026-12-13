# Step 01 (v1): Ruggedized VibraForge Ski Cases — 100% PETG, zero supports, zero elastomers.
#
# Builds two isolated assemblies in the `vibraforge_cases` Fusion Assembly document:
#   A. Control Unit Case (centered at X=0, Y=0, skier-facing closed floor at Z=0):
#      - Hardware stand-ins: Small Control Unit PCB v2.0 (36.05 x 32.86 x 1.6 mm, EasyEDA-measured
#        USB1, CN1-CN4, H1/H2), Seeed XIAO ESP32-S3 (21.0 x 17.5 mm, USB-C -X, BOOT switch at
#        parameterized xiao_boot_dx/dy), XIAO u.FL external antenna keepout.
#      - CU Bottom Shell: 2.2 mm closed smooth floor, 6.6 mm under-PCB component pocket, PCB ledges,
#        4x top-drop M3 hex nut traps (5.75 mm AF) at split seam Z=12.2, lower cable clamping cradles.
#      - CU Top Lid: pebble-rounded dome (Z=12.2..22.8), 4x M3 SEMS washer counterbores (Ø 8.0 mm),
#        upper clamping tongues, 42 x 10 mm internal antenna pocket, 0.6 mm closed LED dimple,
#        raised tactile dot markers (1-4) beside CN1-CN4, and blind-findable Ø 14.4 x 2.0 mm raised
#        circular guard ring centered over the XIAO BOOT (GPIO 0) button.
#      - CU Boot Plunger: zero-support captive PETG plunger (Ø 9.0 mm face, 0.4 mm recessed inside
#        guard ring, 45-deg tapered Ø 13.0 mm captive flange, Ø 4.0 mm actuator stem 0.4 mm clear
#        of XIAO BOOT dome -> crisp click, zero accidental pocket/fall presses).
#      - CU Port Plug: clamped blind PETG plug seated in unused CN4 port (0.15 mm clearance).
#
#   B. Motor Armor Pod (centered at X=+68, Y=0, skier-facing 0.8 mm rigid floor at Z=0):
#      - Hardware stand-in: Stock round VibraForge LRA puck (Ø 20.50 x 13.0 mm parameterized).
#      - Pod Base: 0.8 mm solid rigid skier-facing floor (zero air gap for crisp 170 Hz cues),
#        Ø 20.9 mm drop-in pocket w/ interior -> cue, opposing -X/+X cable clamping ears, 2x diagonal
#        top-drop M2.5 hex nut traps (5.25 mm AF) at split seam Z=8.3 mm.
#      - Pod Lid: preload rim pressing puck onto 0.8 mm floor, 2x M2.5 SEMS washer counterbores
#        (Ø 7.0 mm), upper JST-SH clamping tongues, bold 1.0 mm raised tactile -> arrow (Input -X ->
#        Output +X), raised -X tactile input ridge, and 2x 21.5 x 2.8 mm Velcro strap slots (+Y/-Y).
#      - Pod Port Plug: clamped blind PETG plug seated in +X output port for end-of-chain pods.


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


def _rect_xz(x0, x1, z0, z1, y=0.0):
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


def _rect_yz(y0, y1, z0, z1, x=0.0):
    return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]


def _hex_xy(cx, cy, af, z=0.0):
    """Regular hexagon in XY centered at (cx, cy) with across-flats = af."""
    r = af / math.sqrt(3.0)
    h = af / 2.0
    return [
        (cx + r,       cy,     z),
        (cx + r / 2.0, cy + h, z),
        (cx - r / 2.0, cy + h, z),
        (cx - r,       cy,     z),
        (cx - r / 2.0, cy - h, z),
        (cx + r / 2.0, cy - h, z),
    ]


def _add_rounded_rect_xy(sketch, cx, cy, w, h, r, z=0.0):
    """Closed rounded rectangle centered at (cx, cy) in XY plane at Z=z."""
    hw, hh = w / 2.0, h / 2.0
    r = min(r, hw - 0.1, hh - 0.1)
    x0, x1 = cx - hw, cx + hw
    y0, y1 = cy - hh, cy + hh
    pts = sketch.sketchPoints
    # 8 tangent points CCW starting from bottom-right corner end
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


def run(_context: str):
    tl = timeline()

    # Clean wipe if re-running v1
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

    # Named User Parameters (Measured + Datasheet + Parameterized Estimates)
    params = [
        # Small Control Unit PCB v2.0 (MEASURED from EasyEDA JSON)
        ('pcb_w',          '36.05 mm', 'MEASURED (EasyEDA): Small Control Unit PCB width (X)'),
        ('pcb_h',          '32.86 mm', 'MEASURED (EasyEDA): Small Control Unit PCB height (Y)'),
        ('pcb_t',          '1.6 mm',   'DATASHEET: PCB thickness'),
        ('pcb_clr',        '0.4 mm',   'DESIGN: per-side PCB cradle clearance'),
        ('under_pcb_h',    '6.6 mm',   'MEASURED (EasyEDA): clears bottom C3/C9 (5.9 mm) & L1/L2 (4.5 mm)'),
        # Seeed XIAO ESP32-S3 (DATASHEET + PARAMETERIZED BOOT coords)
        ('xiao_w',         '21.0 mm',  'DATASHEET: XIAO ESP32-S3 length along X (USB-C facing -X)'),
        ('xiao_h',         '17.5 mm',  'DATASHEET: XIAO ESP32-S3 width along Y'),
        ('mcu_stack_h',    '6.0 mm',   'ESTIMATE: female headers + XIAO PCB + BOOT switch height above PCB top'),
        ('xiao_boot_dx',   '-6.8 mm',  'ESTIMATE (XIAO): BOOT switch X offset from MCU center (3.7 mm from -X USB edge)'),
        ('xiao_boot_dy',   '-5.8 mm',  'ESTIMATE (XIAO): BOOT switch Y offset from MCU center (D0 / -Y side)'),
        # Cables & fasteners
        ('usbc_cord_d',    '4.2 mm',   'ESTIMATE: Control Unit USB-C power cord clamp channel dia'),
        ('jst_cord_w',     '3.4 mm',   'ESTIMATE: 4-pin JST-SH cable width in strain-relief clamp'),
        ('jst_cord_h',     '2.4 mm',   'ESTIMATE: 4-pin JST-SH cable clamp height (clamps flat/bunched cord)'),
        ('m3_bore_d',      '3.4 mm',   'DATASHEET: M3 screw clearance bore'),
        ('m3_cbore_d',     '8.0 mm',   'ESTIMATE: HanTof M3 SEMS washer counterbore (washer ~7.0 mm)'),
        ('m3_hex_af',      '5.75 mm',  'MEASURED/VERIFIED: anti-rotation M3 hex nut trap (5.5 mm nut + 0.25)'),
        ('m25_bore_d',     '2.9 mm',   'DATASHEET: M2.5 screw clearance bore'),
        ('m25_cbore_d',    '7.0 mm',   'ESTIMATE: HanTof M2.5 SEMS washer counterbore (washer ~6.0 mm)'),
        ('m25_hex_af',     '5.25 mm',  'DATASHEET: anti-rotation M2.5 hex nut trap (5.0 mm nut + 0.25)'),
        # Round Motor Armor Pod (MEASURED from Vibration_Unit STL)
        ('puck_d',         '20.5 mm',  'MEASURED (STL): stock assembled round LRA puck OD'),
        ('puck_h',         '13.0 mm',  'MEASURED/PARAM: stock puck height (12.5 mm STL + 0.5 mm cap lip)'),
        ('puck_clr',       '0.25 mm',  'DESIGN: per-side drop-in pocket radial clearance'),
        ('pod_floor_t',    '0.8 mm',   'DESIGN: solid rigid PETG skin-facing floor (zero air gap, max 170 Hz feel)'),
        ('strap_w',        '21.5 mm',  'DATASHEET: 20 mm Velcro strap slot width (+1.5 mm clearance)'),
        ('strap_t',        '2.8 mm',   'DATASHEET: 20 mm Velcro strap slot thickness'),
    ]
    for nm, expr, cmt in params:
        _set_param(nm, expr, cmt)

    start = tl.count
    with StepGuard('01 vibraforge ski cases v1'):
        # Read parameters
        pcb_w = pv('pcb_w')                  # 36.05
        pcb_h = pv('pcb_h')                  # 32.86
        pcb_t = pv('pcb_t')                  # 1.6
        pcb_clr = pv('pcb_clr')              # 0.4
        under_h = pv('under_pcb_h')          # 6.6
        xiao_w = pv('xiao_w')                # 21.0
        xiao_h = pv('xiao_h')                # 17.5
        mcu_sh = pv('mcu_stack_h')           # 6.0
        boot_dx = pv('xiao_boot_dx')         # -6.8
        boot_dy = pv('xiao_boot_dy')         # -5.8
        usbc_d = pv('usbc_cord_d')           # 4.2
        jst_w = pv('jst_cord_w')             # 3.4
        jst_h = pv('jst_cord_h')             # 2.4
        m3_d = pv('m3_bore_d')               # 3.4
        m3_cb = pv('m3_cbore_d')             # 8.0
        m3_af = pv('m3_hex_af')              # 5.75
        m25_d = pv('m25_bore_d')             # 2.9
        m25_cb = pv('m25_cbore_d')           # 7.0
        m25_af = pv('m25_hex_af')            # 5.25
        puck_d = pv('puck_d')                # 20.5
        puck_h = pv('puck_h')                # 13.0
        puck_clr = pv('puck_clr')            # 0.25
        pod_fl = pv('pod_floor_t')           # 0.8
        strap_w = pv('strap_w')              # 21.5
        strap_t = pv('strap_t')              # 2.8

        # ==============================================================
        # CONTROL UNIT DERIVED COORDINATES (X=0, Y=0 center; Z=0 skier back)
        # ==============================================================
        cu_floor = 2.2                       # closed smooth skier-facing floor
        z_pcb0 = cu_floor + under_h          # 8.8
        z_pcb1 = z_pcb0 + pcb_t              # 10.4
        z_mcu_top = z_pcb1 + mcu_sh          # 16.4 (XIAO BOOT switch dome top)
        z_cu_split = 12.2                    # clamshell split plane right through cable centerlines!
        z_cu_ceil = 19.6                     # lid inner ceiling (3.2 mm above BOOT dome for captive flange)
        z_cu_top = 22.8                      # outer lid dome top (3.2 mm solid roof)

        cu_ox, cu_oy = 62.0, 56.0            # outer rounded pebble footprint (X=±31, Y=±28)
        cu_cr = 7.0                          # pebble corner radius
        cu_sx, cu_sy = 25.0, 22.0            # 4x M3 corner screw centers (clear of PCB & plugs)

        # EasyEDA-measured connector coordinates in case frame:
        # X = x_left - 18.025, Y = 16.43 - y_top
        usb1_x = 30.86 - pcb_w / 2.0         # +12.835
        cn_y_top = pcb_h / 2.0 - 19.30       # -2.87  (CN1 left, CN4 right)
        cn_y_bot = pcb_h / 2.0 - 27.94       # -11.51 (CN2 left, CN3 right)
        mcu_cx = 19.05 - pcb_w / 2.0         # +1.025
        mcu_cy = pcb_h / 2.0 - (15.49 + 30.86) / 2.0  # -6.745
        boot_x = mcu_cx + boot_dx            # -5.775
        boot_y = mcu_cy + boot_dy            # -12.545

        # ==============================================================
        # A1. CONTROL UNIT HARDWARE STAND-INS (Reference only)
        # ==============================================================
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

        # Under-PCB tall component keepout block (C3/C9/L1/L2, 5.9 mm tall beneath PCB)
        sk = cuhw.sketches.add(pl_pcb)
        sk.name = 'sk cu bottom comps'
        add_poly(sk, _rect_xy(-13.0, 13.0, -11.0, 11.0, z_pcb0))
        extrude(cuhw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '5.9 mm', (0, 0, -1), participants=[pcb_body], name='hw CU under-PCB comps')
        sk.isLightBulbOn = False

        # XIAO ESP32-S3 mounted on headers (Z = 10.4..16.4 mm) + tiny BOOT button dome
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

        # ==============================================================
        # A2. CU BOTTOM SHELL (Z = 0..12.2 mm, 100% closed smooth floor)
        # ==============================================================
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

        # Under-PCB component pocket (Z = 2.2..8.8 mm, inset 2.5 mm from PCB edge so PCB rests on ledges!)
        pl_cub_fl = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % cu_floor, name='pl cu bot floor')
        sk = cub.sketches.add(pl_cub_fl)
        sk.name = 'sk cu under pcb pocket'
        add_poly(sk, _rect_xy(-(pcb_w / 2.0 - 2.2), (pcb_w / 2.0 - 2.2),
                              -(pcb_h / 2.0 - 2.2), (pcb_h / 2.0 - 2.2), cu_floor))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_split - cu_floor + 0.5), (0, 0, 1), participants=[bcub],
                name='cu under-PCB pocket')
        sk.isLightBulbOn = False

        # PCB cradle pocket (Z = 8.8..12.2 mm, 0.4 mm/side clearance around 36.05 x 32.86 mm PCB)
        pl_cub_pcb = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % z_pcb0, name='pl cu bot pcb ledge')
        sk = cub.sketches.add(pl_cub_pcb)
        sk.name = 'sk cu pcb cradle'
        add_poly(sk, _rect_xy(-(pcb_w / 2.0 + pcb_clr), (pcb_w / 2.0 + pcb_clr),
                              -(pcb_h / 2.0 + pcb_clr), (pcb_h / 2.0 + pcb_clr), z_pcb0))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_split - z_pcb0 + 0.5), (0, 0, 1), participants=[bcub],
                name='cu PCB cradle')
        sk.isLightBulbOn = False

        # USB-C plug pocket + clamped exit channel on +Y edge (X = usb1_x = +12.835 mm)
        # Plug pocket Y = +16.43..+24.0 (width 11.6 mm), cord clamp Y = +24.0..+28.5 (width usbc_d = 4.2 mm)
        pl_cub_usb = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % (z_pcb1 - 0.6), name='pl cu bot usb')
        sk = cub.sketches.add(pl_cub_usb)
        sk.name = 'sk cu bot usb plug'
        add_poly(sk, _rect_xy(usb1_x - 5.8, usb1_x + 5.8, pcb_h / 2.0 - 0.5, 24.0, z_pcb1 - 0.6))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bcub], name='cu bot usb plug pocket')
        sk.isLightBulbOn = False

        pl_cub_ucord = offset_plane(cub, cub.xYConstructionPlane, '%f mm' % (z_cu_split - usbc_d / 2.0),
                                    name='pl cu bot usb cord')
        sk = cub.sketches.add(pl_cub_ucord)
        sk.name = 'sk cu bot usb cord'
        add_poly(sk, _rect_xy(usb1_x - usbc_d / 2.0, usb1_x + usbc_d / 2.0, 23.5, cu_oy / 2.0 + 1.0,
                              z_cu_split - usbc_d / 2.0))
        extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '5 mm', (0, 0, 1), participants=[bcub], name='cu bot usb cord channel')
        sk.isLightBulbOn = False

        # 4x JST-SH plug pockets + clamped cord exit channels (CN1/CN2 on -X, CN4/CN3 on +X)
        # Plug pocket: 5.5 mm past PCB edge (X = ±18.0..±24.5), cord clamp: X = ±24.5..±31.5 (width jst_w = 3.4 mm)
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

        # 4x top-drop M3 hex nut traps at split seam (Z=8.2..12.2) + Ø 3.5 mm screw-tail bores (Z=4.0..8.2)
        # Keeps Z=0..4.0 mm skier-facing floor 100% closed & smooth!
        pl_cu_tail = offset_plane(cub, cub.xYConstructionPlane, '4 mm', name='pl cu nut tail')
        pl_cu_hex = offset_plane(cub, cub.xYConstructionPlane, '8.2 mm', name='pl cu hex nut')
        for idx, (sx, sy) in enumerate([(-cu_sx, -cu_sy), (cu_sx, -cu_sy), (cu_sx, cu_sy), (-cu_sx, cu_sy)]):
            sk = cub.sketches.add(pl_cu_tail)
            sk.name = 'sk cu tail %d' % idx
            add_circle(sk, (sx, sy, 4.0), 3.5)
            extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '5 mm', (0, 0, 1), participants=[bcub], name='cu tail bore %d' % idx)
            sk.isLightBulbOn = False

            sk = cub.sketches.add(pl_cu_hex)
            sk.name = 'sk cu hex %d' % idx
            add_poly(sk, _hex_xy(sx, sy, m3_af, 8.2))
            extrude(cub, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '4.5 mm', (0, 0, 1), participants=[bcub], name='cu hex nut trap %d' % idx)
            sk.isLightBulbOn = False

        # Smooth skier-facing bottom perimeter fillet (r = 1.8 mm — snag-free inside shirt pocket!)
        cu_bot_edges = [
            e for e in bcub.edges
            if abs(e.boundingBox.minPoint.z / MM) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM) < 0.05
        ]
        _add_fillet(cub, cu_bot_edges, '1.8 mm', 'cu bot skier edge fillet')

        # ==============================================================
        # A3. CU TOP LID (Z = 12.2..22.8 mm, closed pebble dome + blind-findable BOOT guard!)
        # ==============================================================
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

        # Smooth top pebble perimeter fillet (r = 2.5 mm)
        cu_top_edges = [
            e for e in bcut.edges
            if abs(e.boundingBox.minPoint.z / MM - z_cu_top) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM - z_cu_top) < 0.05
        ]
        _add_fillet(cut, cu_top_edges, '2.5 mm', 'cu lid top pebble fillet')

        # Inner lid cavity (Z = 12.2..19.6 mm, X=±19.2, Y=-17.5..+17.5 — holds PCB top, XIAO, BOOT flange)
        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid cavity'
        add_poly(sk, _rect_xy(-19.2, 19.2, -17.5, 17.5, z_cu_split))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_ceil - z_cu_split), (0, 0, 1), participants=[bcut], name='cu lid cavity')
        sk.isLightBulbOn = False

        # Local Ø 14.2 mm circular flange clearance pocket inside CU Top Lid around (boot_x, boot_y)
        # (clears Ø 13.0 mm CU Boot Plunger flange with 0.60 mm radial margin while keeping 8+ mm to -Y edge!)
        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid boot flange pocket'
        add_circle(sk, (boot_x, boot_y, z_cu_split), 14.2)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_ceil - z_cu_split), (0, 0, 1), participants=[bcut],
                name='cu lid boot flange pocket')
        sk.isLightBulbOn = False

        # Internal flat pocket for XIAO u.FL adhesive FPC antenna (42 x 10 x 1.2 mm at Z=19.6..20.8 mm)
        # Leaves 2.0 mm solid dome above; sits at Y=+6.5..+16.5 clear of BOOT button (Y=-12.5) & corner screws!
        pl_ant = offset_plane(cut, cut.xYConstructionPlane, '%f mm' % (z_cu_ceil - 0.5), name='pl cu antenna')
        sk = cut.sketches.add(pl_ant)
        sk.name = 'sk cu antenna pocket'
        add_poly(sk, _rect_xy(-21.0, 21.0, 6.5, 16.5, z_cu_ceil - 0.5))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '1.7 mm', (0, 0, 1), participants=[bcut], name='cu xiao antenna recess')
        sk.isLightBulbOn = False

        # Upper cable clamping channels in CU Top Lid (matching USB1 & CN1-CN4)
        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid usb plug'
        add_poly(sk, _rect_xy(usb1_x - 5.8, usb1_x + 5.8, pcb_h / 2.0 - 0.5, 24.0, z_cu_split))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2.8 mm', (0, 0, 1), participants=[bcut], name='cu lid usb plug pocket')
        sk.isLightBulbOn = False

        sk = cut.sketches.add(pl_cut0)
        sk.name = 'sk cu lid usb cord'
        add_poly(sk, _rect_xy(usb1_x - usbc_d / 2.0, usb1_x + usbc_d / 2.0, 23.5, cu_oy / 2.0 + 1.0, z_cu_split))
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (usbc_d / 2.0 - 0.15), (0, 0, 1), participants=[bcut], name='cu lid usb cord clamp')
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

        # 4x M3 SEMS screw clearance bores + Ø 8.0 mm recessed washer counterbores (floor at Z=18.0 mm)
        pl_cu_cb = offset_plane(cut, cut.xYConstructionPlane, '18 mm', name='pl cu cbore')
        for idx, (sx, sy) in enumerate([(-cu_sx, -cu_sy), (cu_sx, -cu_sy), (cu_sx, cu_sy), (-cu_sx, cu_sy)]):
            sk = cut.sketches.add(pl_cut0)
            sk.name = 'sk cu lid bore %d' % idx
            add_circle(sk, (sx, sy, z_cu_split), m3_d, 'm3_bore_d')
            extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '12 mm', (0, 0, 1), participants=[bcut], name='cu lid screw bore %d' % idx)
            sk.isLightBulbOn = False

            sk = cut.sketches.add(pl_cu_cb)
            sk.name = 'sk cu lid cbore %d' % idx
            add_circle(sk, (sx, sy, 18.0), m3_cb, 'm3_cbore_d')
            extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '6 mm', (0, 0, 1), participants=[bcut], name='cu lid sems cbore %d' % idx)
            sk.isLightBulbOn = False

        # Blind-findable raised circular tactile guard ring around XIAO BOOT (GPIO 0) button:
        # Ø 14.4 mm OD, 2.0 mm proud (Z = 22.8..24.8 mm) + Ø 9.6 mm through guide hole for CU Boot Plunger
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

        # Round outer edge of BOOT guard ring (r = 0.7 mm) so it feels smooth through base layer
        guard_top_edges = [
            e for e in bcut.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.center.z / MM - (z_cu_top + 2.0)) < 0.05
            and e.geometry.radius / MM > 6.5
        ]
        _add_fillet(cut, guard_top_edges, '0.7 mm', 'cu boot guard rim fillet')

        # 0.6 mm closed translucent LED dimple on inner ceiling over power LED (X=+6.0, Y=+9.0 -> Z=20.8..22.2)
        sk = cut.sketches.add(pl_ant)
        sk.name = 'sk cu led dimple'
        add_circle(sk, (6.0, 10.0, z_cu_ceil - 0.5), 4.0)
        extrude(cut, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_cu_top - 0.6 - (z_cu_ceil - 0.5)), (0, 0, 1), participants=[bcut],
                name='cu closed translucent LED dimple')
        sk.isLightBulbOn = False

        # Raised tactile dot clusters (1-4) beside CN1..CN4 on CU Top Lid (0.8 mm proud, Ø 1.6 mm)
        # Distinct 2D patterns (1=dot, 2=horiz pair, 3=triangle, 4=2x2 square) with wide gap between ports!
        dot_clusters = [
            (-25.5, cn_y_top, [(0.0, 0.0)]),                                          # CN1: 1 dot
            (-25.5, cn_y_bot, [(-1.3, 0.0), (1.3, 0.0)]),                             # CN2: 2 dots
            ( 25.5, cn_y_bot, [(-1.3, -1.1), (1.3, -1.1), (0.0, 1.2)]),               # CN3: 3-dot triangle
            ( 25.5, cn_y_top, [(-1.3, -1.2), (1.3, -1.2), (-1.3, 1.2), (1.3, 1.2)]),  # CN4: 2x2 square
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

        # ==============================================================
        # A4. CU BOOT PLUNGER (zero-support captive PETG plunger, top-down print!)
        #     - Ø 9.0 mm top face at Z=24.4 (0.4 mm recessed below 24.8 mm guard ring!)
        #     - 45-deg tapered Ø 13.0 mm captive flange (Z=19.4..17.4 mm, 0.2 mm clear of 19.6 ceiling)
        #     - Ø 4.0 mm actuator stem reaching Z=16.8 mm (0.4 mm clear of XIAO BOOT dome at 16.4 mm)
        # ==============================================================
        occ_bp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cbp = occ_bp.component
        cbp.name = 'CU Boot Plunger'

        pl_bp_xz = offset_y_plane(cbp, '%f mm' % boot_y, name='pl cu boot plunger xz')
        sk_bp = cbp.sketches.add(pl_bp_xz)
        sk_bp.name = 'sk cu boot plunger revolve'
        # Revolved around X = boot_x, Y = boot_y, Z axis
        bp_pts = [
            (boot_x + 0.0, boot_y, 24.4),            # top face center (0.4 mm recessed inside 24.8 guard ring)
            (boot_x + 4.1, boot_y, 24.4),            # 0.4 mm top rim chamfer
            (boot_x + 4.5, boot_y, 24.0),            # Ø 9.0 mm shaft (0.30 mm/side in Ø 9.6 mm hole)
            (boot_x + 4.5, boot_y, 19.4),            # 0.2 mm clear of 19.6 lid ceiling
            (boot_x + 6.5, boot_y, 17.4),            # exact 45-deg self-supporting captive flange (Ø 13.0 mm!)
            (boot_x + 6.5, boot_y, 17.0),            # 0.4 mm flat flange shoulder
            (boot_x + 2.0, boot_y, 17.0),            # Ø 4.0 mm actuator stem
            (boot_x + 2.0, boot_y, 16.8),            # 0.4 mm clear of XIAO BOOT switch dome (16.4 mm)
            (boot_x + 0.0, boot_y, 16.8),            # bottom center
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

        # Subtle recessed tactile center dimple (Ø 3.2 x 0.4 mm) on top face (still bridges cleanly face-down!)
        pl_bp_top = offset_plane(cbp, cbp.xYConstructionPlane, '24.4 mm', name='pl cu boot top')
        sk = cbp.sketches.add(pl_bp_top)
        sk.name = 'sk cu boot dimple'
        add_circle(sk, (boot_x, boot_y, 24.4), 3.0)
        extrude(cbp, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '0.4 mm', (0, 0, -1), participants=[bbp], name='cu boot tactile dimple')
        sk.isLightBulbOn = False

        # ==============================================================
        # A5. CU PORT PLUG (clamped blind PETG plug seated in unused CN4 port)
        # ==============================================================
        occ_cplg = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        ccplg = occ_cplg.component
        ccplg.name = 'CU Port Plug'

        # Seated in CN4 (+X, Y=cn_y_top=-2.87): T-shaped captured plug (0.15 mm clearance -> 0 overlaps!)
        pl_cp = offset_plane(ccplg, ccplg.xYConstructionPlane, '%f mm' % (z_cu_split - jst_h / 2.0 + 0.15),
                             name='pl cu port plug')
        sk = ccplg.sketches.add(pl_cp)
        sk.name = 'sk cu port plug'
        yc_p = cn_y_top
        z_cp = z_cu_split - jst_h / 2.0 + 0.15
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

        # ==============================================================
        # B. MOTOR ARMOR POD (centered at X = +68.0, Y = 0.0, Z = 0 skier floor)
        # ==============================================================
        px, py = 68.0, 0.0
        pod_r_in = puck_d / 2.0 + puck_clr   # 10.50 mm (Ø 21.0 mm drop-in pocket)
        pod_r_out = pod_r_in + 2.2           # 12.70 mm (Ø 25.4 mm armor wall)
        z_pod_split = 8.3                    # JST-SH cable centerline (~7.5 mm above puck bottom + 0.8 floor)
        z_pod_puck1 = pod_fl + puck_h        # 13.80 mm (preload rim touches puck top -> zero air gap!)
        z_pod_top = z_pod_puck1 + 2.8        # 16.60 mm (2.8 mm solid dome roof)

        pod_sx, pod_sy = 16.8, 6.2           # diagonal opposing M2.5 screws at (-16.8, +6.2) & (+16.8, -6.2)
        pod_screws = [(px - pod_sx, py + pod_sy), (px + pod_sx, py - pod_sy)]

        # ---- B1. POD HARDWARE STAND-IN (Stock round VibraForge puck) ----
        occ_phw = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        phw = occ_phw.component
        phw.name = 'Pod Hardware'

        pl_puck = offset_plane(phw, phw.xYConstructionPlane, '%f mm' % pod_fl, name='pl hw puck')
        sk = phw.sketches.add(pl_puck)
        sk.name = 'sk hw puck'
        add_circle(sk, (px, py, pod_fl), puck_d, 'puck_d')
        f = extrude(phw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'puck_h', (0, 0, 1), name='hw Round Vibration Unit')
        f.bodies.item(0).name = 'Round Vibration Unit'
        sk.isLightBulbOn = False

        # ---- B2. POD BASE (Z = 0..8.3 mm, solid 0.8 mm rigid skin-facing floor!) ----
        occ_pb = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cpb = occ_pb.component
        cpb.name = 'Pod Base'

        # Main circular armor body + opposing -X/+X cable ears + diagonal M2.5 screw bosses
        sk = cpb.sketches.add(cpb.xYConstructionPlane)
        sk.name = 'sk pod base cyl'
        add_circle(sk, (px, py, 0.0), pod_r_out * 2.0)
        f = extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % z_pod_split, (0, 0, 1), name='pod base body')
        bpb = f.bodies.item(0)
        bpb.name = 'Pod Base'
        sk.isLightBulbOn = False

        # Opposing cable clamping ears (-X Input, +X Output, extending ±21.5 mm, Y = ±5.0 mm)
        sk = cpb.sketches.add(cpb.xYConstructionPlane)
        sk.name = 'sk pod base ears'
        prof_e = _add_rounded_rect_xy(sk, px, py, 43.0, 10.5, 3.0, 0.0)
        extrude(cpb, prof_e, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % z_pod_split, (0, 0, 1), participants=[bpb], name='pod base cable ears')
        sk.isLightBulbOn = False

        # 2x diagonal M2.5 clamping bosses (Ø 9.6 mm, joined to body & ears -> symmetric clamping!)
        for idx, (sx, sy) in enumerate(pod_screws):
            sk = cpb.sketches.add(cpb.xYConstructionPlane)
            sk.name = 'sk pod base boss %d' % idx
            add_circle(sk, (sx, sy, 0.0), 9.6)
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % z_pod_split, (0, 0, 1), participants=[bpb], name='pod base boss %d' % idx)
            sk.isLightBulbOn = False

        # Drop-in puck pocket starting at Z = 0.80 mm (leaves solid 0.80 mm rigid floor!)
        pl_pb_fl = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % pod_fl, name='pl pod floor')
        sk = cpb.sketches.add(pl_pb_fl)
        sk.name = 'sk pod puck pocket'
        add_circle(sk, (px, py, pod_fl), pod_r_in * 2.0)
        extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_pod_split - pod_fl + 0.5), (0, 0, 1), participants=[bpb],
                name='pod base puck pocket')
        sk.isLightBulbOn = False

        # Opposing JST-SH plug pockets (X = ±10.2..±16.5, Y = ±3.2) + cord clamping channels (X = ±16.5..±22.0)
        pl_pb_jp = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % (z_pod_split - 2.0), name='pl pod jst plug')
        pl_pb_jc = offset_plane(cpb, cpb.xYConstructionPlane, '%f mm' % (z_pod_split - jst_h / 2.0),
                                name='pl pod jst cord')
        for label, sign_x in [('in', -1.0), ('out', 1.0)]:
            x_in = px + sign_x * (pod_r_in - 0.5)
            x_mid = px + sign_x * 16.5
            x_out = px + sign_x * 22.5
            sk = cpb.sketches.add(pl_pb_jp)
            sk.name = 'sk pod base plug %s' % label
            add_poly(sk, _rect_xy(min(x_in, x_mid), max(x_in, x_mid), py - 3.1, py + 3.1, z_pod_split - 2.0))
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '3 mm', (0, 0, 1), participants=[bpb], name='pod base %s plug pocket' % label)
            sk.isLightBulbOn = False

            sk = cpb.sketches.add(pl_pb_jc)
            sk.name = 'sk pod base cord %s' % label
            add_poly(sk, _rect_xy(min(x_mid - sign_x * 0.5, x_out), max(x_mid - sign_x * 0.5, x_out),
                                  py - jst_w / 2.0, py + jst_w / 2.0, z_pod_split - jst_h / 2.0))
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '3 mm', (0, 0, 1), participants=[bpb], name='pod base %s cord clamp' % label)
            sk.isLightBulbOn = False

        # 2x top-drop M2.5 hex nut traps (Z = 4.8..8.3 mm) + tail bores (Z = 2.0..4.8 mm; closed Z=0..2.0 floor!)
        pl_pb_tail = offset_plane(cpb, cpb.xYConstructionPlane, '2 mm', name='pl pod tail')
        pl_pb_hex = offset_plane(cpb, cpb.xYConstructionPlane, '4.8 mm', name='pl pod hex')
        for idx, (sx, sy) in enumerate(pod_screws):
            sk = cpb.sketches.add(pl_pb_tail)
            sk.name = 'sk pod tail %d' % idx
            add_circle(sk, (sx, sy, 2.0), 3.0)
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '3.5 mm', (0, 0, 1), participants=[bpb], name='pod tail bore %d' % idx)
            sk.isLightBulbOn = False

            sk = cpb.sketches.add(pl_pb_hex)
            sk.name = 'sk pod hex %d' % idx
            add_poly(sk, _hex_xy(sx, sy, m25_af, 4.8))
            extrude(cpb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '4 mm', (0, 0, 1), participants=[bpb], name='pod hex nut trap %d' % idx)
            sk.isLightBulbOn = False

        # Interior alignment cue arrow engraved 0.25 mm deep on the Pod Base floor (-X -> +X)
        sk = cpb.sketches.add(pl_pb_fl)
        sk.name = 'sk pod interior arrow'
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
                '0.25 mm', (0, 0, -1), participants=[bpb], name='pod interior alignment arrow')
        sk.isLightBulbOn = False

        # Smooth skier-facing bottom rim fillet (r = 0.6 mm so floor stays full 0.8 mm under puck)
        pb_bot_edges = [
            e for e in bpb.edges
            if abs(e.boundingBox.minPoint.z / MM) < 0.05
            and abs(e.boundingBox.maxPoint.z / MM) < 0.05
        ]
        _add_fillet(cpb, pb_bot_edges, '0.6 mm', 'pod base skier edge fillet')

        # ---- B3. POD LID (Z = 8.3..16.6 mm, preload rim + bold -> tactile arrow + Velcro strap slots!) ----
        occ_pl = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cpl = occ_pl.component
        cpl.name = 'Pod Lid'

        pl_pl0 = offset_plane(cpl, cpl.xYConstructionPlane, '%f mm' % z_pod_split, name='pl pod lid split')
        sk = cpl.sketches.add(pl_pl0)
        sk.name = 'sk pod lid cyl'
        add_circle(sk, (px, py, z_pod_split), pod_r_out * 2.0)
        f = extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % (z_pod_top - z_pod_split), (0, 0, 1), name='pod lid body')
        bpl = f.bodies.item(0)
        bpl.name = 'Pod Lid'
        sk.isLightBulbOn = False

        # Opposing cable clamping ears + diagonal M2.5 screw bosses (matching Pod Base)
        sk = cpl.sketches.add(pl_pl0)
        sk.name = 'sk pod lid ears'
        prof_e = _add_rounded_rect_xy(sk, px, py, 43.0, 10.5, 3.0, z_pod_split)
        extrude(cpl, prof_e, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (z_pod_top - z_pod_split - 2.0), (0, 0, 1), participants=[bpl],
                name='pod lid cable ears')
        sk.isLightBulbOn = False

        for idx, (sx, sy) in enumerate(pod_screws):
            sk = cpl.sketches.add(pl_pl0)
            sk.name = 'sk pod lid boss %d' % idx
            add_circle(sk, (sx, sy, z_pod_split), 9.6)
            extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (z_pod_top - z_pod_split - 1.5), (0, 0, 1), participants=[bpl],
                    name='pod lid boss %d' % idx)
            sk.isLightBulbOn = False

        # 2x integrated 21.5 x 2.8 mm Velcro strap pass-through tabs on +Y and -Y of Pod Lid
        # Flush with Z_split = 8.3 mm (ZERO overhang/bridging when printed split-face down!)
        for label, sign_y in [('posY', 1.0), ('negY', -1.0)]:
            y_in = py + sign_y * 10.5
            y_out = py + sign_y * 18.2
            sk = cpl.sketches.add(pl_pl0)
            sk.name = 'sk pod strap tab %s' % label
            prof_st = _add_rounded_rect_xy(sk, px, (y_in + y_out) / 2.0,
                                           strap_w + 4.4, abs(y_out - y_in), 2.2, z_pod_split)
            extrude(cpl, prof_st, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '4.5 mm', (0, 0, 1), participants=[bpl], name='pod strap tab %s' % label)
            sk.isLightBulbOn = False

            y_s0 = py + sign_y * 13.0
            y_s1 = py + sign_y * (13.0 + strap_t)
            sk = cpl.sketches.add(pl_pl0)
            sk.name = 'sk pod strap slot %s' % label
            add_poly(sk, _rect_xy(px - strap_w / 2.0, px + strap_w / 2.0,
                                  min(y_s0, y_s1), max(y_s0, y_s1), z_pod_split))
            extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '6 mm', (0, 0, 1), participants=[bpl], name='pod strap slot %s' % label)
            sk.isLightBulbOn = False

        # Inner puck pocket in Pod Lid (Z = 8.3..13.80 mm -> presses puck firmly onto 0.8 mm floor!)
        sk = cpl.sketches.add(pl_pl0)
        sk.name = 'sk pod lid puck pocket'
        add_circle(sk, (px, py, z_pod_split), pod_r_in * 2.0)
        extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (z_pod_puck1 - z_pod_split), (0, 0, 1), participants=[bpl],
                name='pod lid puck pocket')
        sk.isLightBulbOn = False

        # Upper JST-SH plug pockets + cord clamping channels
        for label, sign_x in [('in', -1.0), ('out', 1.0)]:
            x_in = px + sign_x * (pod_r_in - 0.5)
            x_mid = px + sign_x * 16.5
            x_out = px + sign_x * 22.5
            sk = cpl.sketches.add(pl_pl0)
            sk.name = 'sk pod lid plug %s' % label
            add_poly(sk, _rect_xy(min(x_in, x_mid), max(x_in, x_mid), py - 3.1, py + 3.1, z_pod_split))
            extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '2.0 mm', (0, 0, 1), participants=[bpl], name='pod lid %s plug pocket' % label)
            sk.isLightBulbOn = False

            sk = cpl.sketches.add(pl_pl0)
            sk.name = 'sk pod lid cord %s' % label
            add_poly(sk, _rect_xy(min(x_mid - sign_x * 0.5, x_out), max(x_mid - sign_x * 0.5, x_out),
                                  py - jst_w / 2.0, py + jst_w / 2.0, z_pod_split))
            extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (jst_h / 2.0 - 0.1), (0, 0, 1), participants=[bpl],
                    name='pod lid %s cord clamp' % label)
            sk.isLightBulbOn = False

        # 2x M2.5 SEMS clearance bores + Ø 7.0 mm washer counterbores (floor at Z = 12.2 mm)
        pl_pl_cb = offset_plane(cpl, cpl.xYConstructionPlane, '12.2 mm', name='pl pod cbore')
        for idx, (sx, sy) in enumerate(pod_screws):
            sk = cpl.sketches.add(pl_pl0)
            sk.name = 'sk pod lid bore %d' % idx
            add_circle(sk, (sx, sy, z_pod_split), m25_d, 'm25_bore_d')
            extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '10 mm', (0, 0, 1), participants=[bpl], name='pod lid screw bore %d' % idx)
            sk.isLightBulbOn = False

            sk = cpl.sketches.add(pl_pl_cb)
            sk.name = 'sk pod lid cbore %d' % idx
            add_circle(sk, (sx, sy, 12.2), m25_cb, 'm25_cbore_d')
            extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '5 mm', (0, 0, 1), participants=[bpl], name='pod lid sems cbore %d' % idx)
            sk.isLightBulbOn = False

        # Smooth dome rim fillet on Pod Lid top (r = 1.5 mm)
        pl_top_edges = [
            e for e in bpl.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.center.z / MM - z_pod_top) < 0.05
            and e.geometry.radius / MM > 11.0
        ]
        _add_fillet(cpl, pl_top_edges, '1.5 mm', 'pod lid top dome fillet')

        # Bold 1.0 mm raised tactile direction arrow (-> from -X Input to +X Output) on Pod Lid top!
        pl_pl_top = offset_plane(cpl, cpl.xYConstructionPlane, '%f mm' % z_pod_top, name='pl pod lid top')
        sk = cpl.sketches.add(pl_pl_top)
        sk.name = 'sk pod tactile arrow'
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
                '1 mm', (0, 0, 1), participants=[bpl], name='pod tactile direction arrow')
        sk.isLightBulbOn = False

        # Raised -X Input tactile ridge on the -X cable ear (clear of (-16.8, +6.2) screw boss!)
        z_ear_top = z_pod_top - 2.0          # 14.6 mm
        pl_ear_top = offset_plane(cpl, cpl.xYConstructionPlane, '%f mm' % z_ear_top, name='pl pod ear top')
        sk = cpl.sketches.add(pl_ear_top)
        sk.name = 'sk pod input tactile ridge'
        add_poly(sk, _rect_xy(px - 20.4, px - 18.4, py - 4.0, py + 0.6, z_ear_top))
        extrude(cpl, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '1 mm', (0, 0, 1), participants=[bpl], name='pod -X input tactile ridge')
        sk.isLightBulbOn = False

        # ---- B4. POD PORT PLUG (clamped blind PETG plug seated in +X output port) ----
        occ_pplg = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cpplg = occ_pplg.component
        cpplg.name = 'Pod Port Plug'

        z_pp = z_pod_split - jst_h / 2.0 + 0.15
        pl_pp = offset_plane(cpplg, cpplg.xYConstructionPlane, '%f mm' % z_pp, name='pl pod port plug')
        sk = cpplg.sketches.add(pl_pp)
        sk.name = 'sk pod port plug'
        add_poly(sk, [
            (px + 13.5, py - 2.8, z_pp),
            (px + 16.3, py - 2.8, z_pp),
            (px + 16.3, py - (jst_w / 2.0 - 0.15), z_pp),
            (px + 21.3, py - (jst_w / 2.0 - 0.15), z_pp),
            (px + 21.3, py + (jst_w / 2.0 - 0.15), z_pp),
            (px + 16.3, py + (jst_w / 2.0 - 0.15), z_pp),
            (px + 16.3, py + 2.8, z_pp),
            (px + 13.5, py + 2.8, z_pp),
        ])
        f = extrude(cpplg, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % (jst_h - 0.35), (0, 0, 1), name='pod port plug')
        f.bodies.item(0).name = 'Pod Port Plug'
        sk.isLightBulbOn = False

        design.activateRootComponent()

    group_since(start, '01 vibraforge ski cases v1')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
