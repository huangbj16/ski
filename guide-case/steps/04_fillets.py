# Step 04: Add ergonomic outer fillets as one finishing timeline group.
# Narrowly filtered edges only so hinges, latch pads, and mating seams stay untouched.


def _edge_mid_mm(edge):
    p0 = edge.startVertex.geometry
    p1 = edge.endVertex.geometry
    return ((p0.x + p1.x) / (2.0 * MM),
            (p0.y + p1.y) / (2.0 * MM),
            (p0.z + p1.z) / (2.0 * MM))


def _edge_dir(edge):
    p0 = edge.startVertex.geometry
    p1 = edge.endVertex.geometry
    dx, dy, dz = p1.x - p0.x, p1.y - p0.y, p1.z - p0.z
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    if L < 1e-9:
        return (0.0, 0.0, 0.0), 0.0
    return (abs(dx) / L, abs(dy) / L, abs(dz) / L), L / MM


def _add_fillet(component, edges, radius_expr, name):
    if not edges:
        raise RuntimeError('No edges matched for fillet %r' % name)
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    feats = component.features.filletFeatures
    fin = feats.createInput()
    fin.addConstantRadiusEdgeSet(col, vi(radius_expr), True)
    f = feats.add(fin)
    f.name = name
    log('fillet %r: %d edges, r=%s' % (name, len(edges), radius_expr))
    return f


def run(_context: str):
    need_write('Step 04 adds ergonomic outer fillets')
    start = timeline().count

    before_vols = {label: round(volume_mm3(b), 2) for label, _o, b in visible_solids()}

    with StepGuard('04 ergonomic fillets'):
        sw = pv('stick_w')
        sh = pv('stick_h')
        sd = pv('stick_d')
        jh = pv('joy_h')
        bd = pv('btn_unit_d')
        bch = pv('btn_cap_h')
        sg = pv('stack_gap')
        cph = pv('cable_pocket_h')
        wall = pv('wall')
        clr_xy = pv('clr_xy')
        clr_f = pv('clr_front')
        clr_t = pv('clr_top')
        bpg = pv('back_plunger_gap')
        jcd = pv('joy_cap_d')
        jch = pv('joy_cap_h')
        pd = pv('plunger_d')
        p_prot = pv('plunger_protrusion')

        out_x = sw / 2.0 + clr_xy + wall             # 17.0
        out_z0 = -cph - wall                         # -17.0
        out_z1 = sh + jh + clr_t + wall              # 83.0
        out_yf = -(sd + clr_f + wall)                # -20.0
        out_yb = sg + bd + bch + bpg + wall          # 15.5
        y_joy_end = (out_yf - 4.0) - (jch - 4.0)     # -31.0
        y_joy_back = out_yf - 4.0                    # -24.0
        y_btn_tip = out_yb + p_prot                  # 21.5

        # 1. Front Shell: 2 outer vertical front corners (r=3 mm), then re-query top/bottom front edges (r=2.5 mm)
        cf = comp('Front Shell')
        bf = body('Front Shell', 'Front Shell')
        front_vert = []
        for e in bf.edges:
            if e.geometry.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
                continue
            d, L = _edge_dir(e)
            mx, my, mz = _edge_mid_mm(e)
            if d[2] > 0.99 and L > 90.0 and abs(my - out_yf) < 0.2 and abs(abs(mx) - out_x) < 0.2:
                front_vert.append(e)
        _add_fillet(cf, front_vert, '3 mm', 'front outer vert fillets')

        front_horiz = []
        for e in bf.edges:
            if e.geometry.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
                continue
            d, L = _edge_dir(e)
            mx, my, mz = _edge_mid_mm(e)
            if d[0] > 0.99 and L > 20.0 and abs(my - out_yf) < 0.2 and (abs(mz - out_z0) < 0.2 or abs(mz - out_z1) < 0.2):
                front_horiz.append(e)
        _add_fillet(cf, front_horiz, '2.5 mm', 'front outer top/bot fillets')

        # 2. Back Shell: 2 outer vertical back corners (r=1.2 mm), then re-query top/bottom back edges (r=2.5 mm)
        cb = comp('Back Shell')
        bb = body('Back Shell', 'Back Shell')
        back_vert = []
        for e in bb.edges:
            if e.geometry.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
                continue
            d, L = _edge_dir(e)
            mx, my, mz = _edge_mid_mm(e)
            if d[2] > 0.99 and L > 90.0 and abs(my - out_yb) < 0.2 and abs(abs(mx) - out_x) < 0.2:
                back_vert.append(e)
        _add_fillet(cb, back_vert, '1.2 mm', 'back outer vert fillets')

        back_horiz = []
        for e in bb.edges:
            if e.geometry.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
                continue
            d, L = _edge_dir(e)
            mx, my, mz = _edge_mid_mm(e)
            if d[0] > 0.99 and L > 20.0 and abs(my - out_yb) < 0.2 and (abs(mz - out_z0) < 0.2 or abs(mz - out_z1) < 0.2):
                back_horiz.append(e)
        _add_fillet(cb, back_horiz, '2.5 mm', 'back outer top/bot fillets')

        # 3. Joystick Cap: front outer rim (r=1.5 mm), then re-query rear pad rim (r=1.0 mm)
        cjc = comp('Joystick Cap')
        bjc = body('Joystick Cap', 'Joystick Cap')
        joy_front_rim = [
            e for e in bjc.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.radius / MM - jcd / 2.0) < 0.2
            and abs(e.geometry.center.y / MM - y_joy_end) < 0.2
        ]
        _add_fillet(cjc, joy_front_rim, '1.5 mm', 'joy cap front rim fillet')

        joy_back_rim = [
            e for e in bjc.edges
            if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
            and abs(e.geometry.radius / MM - jcd / 2.0) < 0.2
            and abs(e.geometry.center.y / MM - y_joy_back) < 0.2
        ]
        _add_fillet(cjc, joy_back_rim, '1 mm', 'joy cap back rim fillet')

        # 4. Upper & Lower Button Plungers: outer circular tip rim (r=1.5 mm)
        for cname in ['Upper Button Plunger', 'Lower Button Plunger']:
            cp = comp(cname)
            bp = body(cname, cname)
            rim = []
            for e in bp.edges:
                if e.geometry.curveType != adsk.core.Curve3DTypes.Circle3DCurveType:
                    continue
                c = e.geometry
                r_mm = c.radius / MM
                cy_mm = c.center.y / MM
                if abs(r_mm - pd / 2.0) < 0.2 and abs(cy_mm - y_btn_tip) < 0.2:
                    rim.append(e)
            _add_fillet(cp, rim, '1.5 mm', '%s rim fillet' % cname)

        design.activateRootComponent()

    group_since(start, '04 ergonomic fillets')
    for label, _o, b in visible_solids():
        v_after = round(volume_mm3(b), 2)
        v_before = before_vols.get(label, 0.0)
        log('%-45s before=%9.2f after=%9.2f delta=%+8.2f' % (label, v_before, v_after, v_after - v_before))
