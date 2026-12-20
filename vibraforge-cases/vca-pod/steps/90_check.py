# Step 90 (read-only): check both variants against the real VCA unit and against each other.
#   - size, volume, PETG mass of every part
#   - unit surface points (vertices + triangle centres of Enclosure, Cap, ring v2) inside any part = interference
#   - twist variant: the unit turns with the cap, so its points are also tested against the base at 0..48 deg
#   - cap vs base overlap volume (snap assembled; twist at 0..48 deg). Expected: 0 when locked (0 deg) and when
#     just dropped on (48 deg); in between, only the detent beads, which ride 0.25 mm under the hooks from
#     about 2 to 45 deg and click past them at the end of the twist, as in the small pods.

PETG_G_CM3 = 1.27


def unit_points(px, py):
    pts = []
    for label, path in unit_stls():
        seen = set()
        for tri in read_stl(path):
            cands = list(tri) + [tuple((tri[0][k] + tri[1][k] + tri[2][k]) / 3.0 for k in range(3))]
            for p in cands:
                key = (round(p[0], 3), round(p[1], 3), round(p[2], 3))
                if key in seen:
                    continue
                seen.add(key)
                pts.append((label, stl_to_pod(p, px, py)))
    return pts


def rotate(p, px, py, deg):
    a = math.radians(deg)
    x, y = p[0] - px, p[1] - py
    return (px + x * math.cos(a) - y * math.sin(a), py + x * math.sin(a) + y * math.cos(a), p[2])


def inside_count(b, pts, rot=None, px=0.0, py=0.0):
    bb = b.boundingBox
    lo = (bb.minPoint.x / MM, bb.minPoint.y / MM, bb.minPoint.z / MM)
    hi = (bb.maxPoint.x / MM, bb.maxPoint.y / MM, bb.maxPoint.z / MM)
    hits = []
    inside = adsk.fusion.PointContainment.PointInsidePointContainment
    for label, p in pts:
        q = rotate(p, px, py, rot) if rot else p
        if not all(lo[k] - 0.01 <= q[k] <= hi[k] + 0.01 for k in range(3)):
            continue
        if b.pointContainment(P(*q)) == inside:
            hits.append((label, tuple(round(v, 2) for v in q)))
    return hits


def overlap_mm3(cap, base, deg=0.0, px=0.0, py=0.0):
    tbm = adsk.fusion.TemporaryBRepManager.get()
    t1 = tbm.copy(cap)
    t2 = tbm.copy(base)
    if deg:
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(deg), adsk.core.Vector3D.create(0, 0, 1), P(px, py, 0.0))
        tbm.transform(t1, m)
    try:
        ok = tbm.booleanOperation(t1, t2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    except Exception:
        return 0.0
    if not ok or t1.faces.count == 0:
        return 0.0
    return t1.volume * 1000.0


def report_hits(what, hits):
    if not hits:
        log('  %-44s clear' % what)
        return
    labels = sorted(set(h[0] for h in hits))
    log('  %-44s %d points inside (%s), e.g. %s' % (what, len(hits), ', '.join(labels), hits[:4]))


def run(_context: str):
    for variant, (px, py) in VARIANT_ORIGIN.items():
        names = VARIANT_BODIES[variant]
        try:
            base, cap = body(names[0], names[0]), body(names[1], names[1])
        except RuntimeError as exc:
            log('%s: not built (%s)' % (variant, exc))
            continue
        log('== %s variant ==' % variant)
        for b in (base, cap):
            v = volume_mm3(b)
            lo, hi = bbox_mm(b)
            log('  %-16s %7.0f mm3  %5.1f g PETG  size %.1f x %.1f x %.2f  bbox %s..%s' % (
                b.name, v, v / 1000.0 * PETG_G_CM3, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], lo, hi))
        pts = unit_points(px, py)
        log('  unit surface points: %d' % len(pts))
        report_hits('unit vs %s' % cap.name, inside_count(cap, pts))
        if variant == 'snap':
            report_hits('unit vs %s' % base.name, inside_count(base, pts))
            log('  cap vs base overlap, assembled: %.3f mm3' % overlap_mm3(cap, base))
        else:
            for deg in (0.0, 12.0, 24.0, 36.0, 48.0):
                report_hits('unit vs %s, turned %+.0f deg' % (base.name, deg), inside_count(base, pts, deg, px, py))
            for deg in (0.0, 6.0, 12.0, 18.0, 21.0, 24.0, 30.0, 36.0, 42.0, 45.0, 48.0):
                log('  cap vs base overlap, cap turned %+5.1f deg CCW from locked: %.3f mm3' % (
                    deg, overlap_mm3(cap, base, deg, px, py)))
