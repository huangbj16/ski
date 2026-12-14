# Shared CAD helpers for waterproof coupon steps (auto-loaded by run.py).


def offset_y_plane(component, y_expr, name=None):
    """Construction plane at exact model Y = y_expr."""
    pl_xz = component.xZConstructionPlane
    ny = pl_xz.geometry.normal.y
    expr = str(y_expr).strip()
    if ny < 0:
        expr = '-(%s)' % expr
    return offset_plane(component, pl_xz, expr, name=name)


def add_rect_xy(sketch, x0, x1, y0, y1, z):
    """Axis-aligned rectangle in XY plane at Z = z (mm)."""
    return add_poly(sketch, [
        (x0, y0, z),
        (x1, y0, z),
        (x1, y1, z),
        (x0, y1, z),
    ])


def _arc_other_end(arc, known_pt):
    """Return the arc endpoint that is NOT known_pt (Fusion swaps start/end on CW arcs)."""
    return arc.endSketchPoint if arc.startSketchPoint == known_pt else arc.startSketchPoint


def add_rounded_rect_xy(sketch, cx, cy, w, h, r, z):
    """Watertight closed rounded rectangle centered at (cx, cy, z) in XY plane (mm).
    Uses exact shared SketchPoints between tangent lines and 90-deg arcs."""
    hw = w / 2.0
    hh = h / 2.0
    r = min(r, hw - 0.01, hh - 0.01)
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    d45 = r * math.sqrt(0.5)

    p0 = sk_pt(sketch, (cx - hw + r, cy - hh, z))
    p1 = sk_pt(sketch, (cx + hw - r, cy - hh, z))
    l_bot = lines.addByTwoPoints(p0, p1)

    m_br = sk_pt(sketch, (cx + hw - r + d45, cy - hh + r - d45, z))
    p2 = sk_pt(sketch, (cx + hw, cy - hh + r, z))
    a_br = arcs.addByThreePoints(l_bot.endSketchPoint, m_br, p2)
    pt2 = _arc_other_end(a_br, l_bot.endSketchPoint)

    p3 = sk_pt(sketch, (cx + hw, cy + hh - r, z))
    l_rgt = lines.addByTwoPoints(pt2, p3)

    m_tr = sk_pt(sketch, (cx + hw - r + d45, cy + hh - r + d45, z))
    p4 = sk_pt(sketch, (cx + hw - r, cy + hh, z))
    a_tr = arcs.addByThreePoints(l_rgt.endSketchPoint, m_tr, p4)
    pt4 = _arc_other_end(a_tr, l_rgt.endSketchPoint)

    p5 = sk_pt(sketch, (cx - hw + r, cy + hh, z))
    l_top = lines.addByTwoPoints(pt4, p5)

    m_tl = sk_pt(sketch, (cx - hw + r - d45, cy + hh - r + d45, z))
    p6 = sk_pt(sketch, (cx - hw, cy + hh - r, z))
    a_tl = arcs.addByThreePoints(l_top.endSketchPoint, m_tl, p6)
    pt6 = _arc_other_end(a_tl, l_top.endSketchPoint)

    p7 = sk_pt(sketch, (cx - hw, cy - hh + r, z))
    l_lft = lines.addByTwoPoints(pt6, p7)

    m_bl = sk_pt(sketch, (cx - hw + r - d45, cy - hh + r - d45, z))
    a_bl = arcs.addByThreePoints(l_lft.endSketchPoint, m_bl, l_bot.startSketchPoint)

    return [l_bot, a_br, l_rgt, a_tr, l_top, a_tl, l_lft, a_bl]


def add_rounded_rect_xz(sketch, cx, cz, w, h, r, y):
    """Watertight closed rounded rectangle centered at (cx, y, cz) in XZ plane (mm)."""
    hw = w / 2.0
    hh = h / 2.0
    r = min(r, hw - 0.01, hh - 0.01)
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    d45 = r * math.sqrt(0.5)

    p0 = sk_pt(sketch, (cx - hw + r, y, cz - hh))
    p1 = sk_pt(sketch, (cx + hw - r, y, cz - hh))
    l_bot = lines.addByTwoPoints(p0, p1)

    m_br = sk_pt(sketch, (cx + hw - r + d45, y, cz - hh + r - d45))
    p2 = sk_pt(sketch, (cx + hw, y, cz - hh + r))
    a_br = arcs.addByThreePoints(l_bot.endSketchPoint, m_br, p2)
    pt2 = _arc_other_end(a_br, l_bot.endSketchPoint)

    p3 = sk_pt(sketch, (cx + hw, y, cz + hh - r))
    l_rgt = lines.addByTwoPoints(pt2, p3)

    m_tr = sk_pt(sketch, (cx + hw - r + d45, y, cz + hh - r + d45))
    p4 = sk_pt(sketch, (cx + hw - r, y, cz + hh))
    a_tr = arcs.addByThreePoints(l_rgt.endSketchPoint, m_tr, p4)
    pt4 = _arc_other_end(a_tr, l_rgt.endSketchPoint)

    p5 = sk_pt(sketch, (cx - hw + r, y, cz + hh))
    l_top = lines.addByTwoPoints(pt4, p5)

    m_tl = sk_pt(sketch, (cx - hw + r - d45, y, cz + hh - r + d45))
    p6 = sk_pt(sketch, (cx - hw, y, cz + hh - r))
    a_tl = arcs.addByThreePoints(l_top.endSketchPoint, m_tl, p6)
    pt6 = _arc_other_end(a_tl, l_top.endSketchPoint)

    p7 = sk_pt(sketch, (cx - hw, y, cz - hh + r))
    l_lft = lines.addByTwoPoints(pt6, p7)

    m_bl = sk_pt(sketch, (cx - hw + r - d45, y, cz - hh + r - d45))
    a_bl = arcs.addByThreePoints(l_lft.endSketchPoint, m_bl, l_bot.startSketchPoint)

    return [l_bot, a_br, l_rgt, a_tr, l_top, a_tl, l_lft, a_bl]


def add_hex_xy(sketch, cx, cy, across_flats, z, angle_deg=0.0):
    """Regular hexagon in XY plane at Z = z with given across-flats width (mm)."""
    r_corner = (across_flats / 2.0) / math.cos(math.radians(30.0))
    pts = []
    for k in range(6):
        ang = math.radians(angle_deg + k * 60.0)
        pts.append((cx + r_corner * math.cos(ang), cy + r_corner * math.sin(ang), z))
    return add_poly(sketch, pts)


def add_hex_xz(sketch, cx, cz, across_flats, y, angle_deg=0.0):
    """Regular hexagon in XZ plane at Y = y with given across-flats width (mm)."""
    r_corner = (across_flats / 2.0) / math.cos(math.radians(30.0))
    pts = []
    for k in range(6):
        ang = math.radians(angle_deg + k * 60.0)
        pts.append((cx + r_corner * math.cos(ang), y, cz + r_corner * math.sin(ang)))
    return add_poly(sketch, pts)


def annular_profile(sketch):
    """Return the annular (2-loop) profile of a sketch containing two nested closed contours."""
    info = [(i, p.profileLoops.count, round(p.areaProperties().area * 100.0, 2))
            for i, p in enumerate(sketch.profiles)]
    matches = [p for p in sketch.profiles if p.profileLoops.count == 2]
    if not matches:
        raise RuntimeError('Sketch %r has no 2-loop annular profile (found %d profiles: %s).' %
                           (sketch.name, sketch.profiles.count, info))
    matches.sort(key=lambda p: p.areaProperties().area)
    col = adsk.core.ObjectCollection.create()
    col.add(matches[0])
    return col


def all_profiles(sketch):
    col = adsk.core.ObjectCollection.create()
    for p in sketch.profiles:
        col.add(p)
    return col


def add_fillet(component, edges, radius_expr, name):
    if not edges:
        log('WARNING: no edges matched for fillet', name)
        return None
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


def add_chamfer(component, edges, dist_expr, name):
    if not edges:
        log('WARNING: no edges matched for chamfer', name)
        return None
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    feats = component.features.chamferFeatures
    cin = feats.createInput2()
    cin.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col, vi(dist_expr), True)
    f = feats.add(cin)
    f.name = name
    log('chamfer %r: %d edges, d=%s' % (name, len(edges), dist_expr))
    return f


def delete_group_by_name(group_name):
    tl = timeline()
    if tl is None:
        return False
    for i in range(tl.count - 1, -1, -1):
        item = tl.item(i)
        if item.isGroup and item.name == group_name:
            g = adsk.fusion.TimelineGroup.cast(item)
            g.deleteMe(True)
            log('deleted timeline group:', group_name)
            return True
    return False
