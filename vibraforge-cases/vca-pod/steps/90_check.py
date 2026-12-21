# Step 90 (read-only): check both variants against the real VCA unit and against each other.
#   - size, volume, PETG mass of every part
#   - unit surface points (vertices + triangle centres of Enclosure, Cap, ring v2) inside any part = interference
#   - twist variant: the unit turns with the cap, so its points are also tested against the base at 0..48 deg
#   - snap: cap vs base overlap volume, assembled; latch hook depth (barb tip past the post face), bent arm vs base
#   - twist base vs itself turned 180 deg (only the input notch should differ)
#   - twist fit, measured on the solids (full cap on base, and every coupon cap on the coupon base):
#     seat gap along the cone normal, hook-to-lug gap at lock (negative = preload), hook over the cone, rotary gaps
#     to the hard stop and the detent, radial gaps, and the cap vs base overlap through the twist. Expected overlap:
#     the hook preload near lock (none for delta 0), the detent pins riding 0.25 under the hooks from about 4 to
#     45 deg, the stop below -0.25 deg and the detent above +0.25 deg.
#   - coupons: the coupon base's joint equals the full base's, and the coupon cap with the full cap's delta equals
#     the full cap's skirt (overlap volumes in an annulus round the joint)

PETG_G_CM3 = 1.27


def unit_points(px, py):
    pts = []
    for label, path, dz in unit_stls():
        seen = set()
        for tri in read_stl(path):
            cands = list(tri) + [tuple((tri[0][k] + tri[1][k] + tri[2][k]) / 3.0 for k in range(3))]
            for p in cands:
                key = (round(p[0], 3), round(p[1], 3), round(p[2], 3))
                if key in seen:
                    continue
                seen.add(key)
                q = stl_to_pod(p, px, py)
                pts.append((label, (q[0], q[1], q[2] + dz)))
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


def edge_along_y(b, x, z, y0, y1, step=0.01):
    """Walk from y0 to y1 at (x, z); return the first y inside body b, or None."""
    inside = adsk.fusion.PointContainment.PointInsidePointContainment
    n = int(abs(y1 - y0) / step) + 1
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        if b.pointContainment(P(x, y, z)) == inside:
            return y
    return None


# Snap arm, from steps/10_snap_variant.py: inner face Y 22.9, X +-5.0, 1.2 thick, hanging from SNAP_ARM_ROOT to
# 2.15; the barb pushes on the post around Z 4.0.
ARM = dict(hx=5.0, y_in=22.9, t=1.2, root=SNAP_ARM_ROOT, bot=Z_SKIRT_BOT, load=4.0)


def snap_latch(cap, base, px, py):
    """Hook depth measured from the solids, and whether the bent arm clears the base."""
    for sy in (1.0, -1.0):
        tip = edge_along_y(cap, px, 4.0, py + sy * 27.0, py + sy * 23.0)      # barb tip, from outside in
        post = edge_along_y(base, px, 5.5, py + sy * 23.0, py + sy * 27.0)    # post inner face, from inside out
        hook = abs(tip - py) - abs(post - py)
        a = ARM['root'] - ARM['load']
        d_bot = hook * (1.0 + 1.5 * (ARM['load'] - ARM['bot']) / a)          # cantilever, point load at the barb
        strain = 1.5 * ARM['t'] * hook / (a * a) * 100.0
        log('  latch %s: barb tip |Y| %.2f, post face |Y| %.2f -> hooks %.2f deep; the arm bends in %.2f at the '
            'barb, %.2f at its end (outer-fibre strain about %.1f%%, estimate)' % (
                '+Y' if sy > 0 else '-Y', abs(tip - py), abs(post - py), hook, hook, d_bot, strain))
        # everything the arm sweeps through while it is bent in, cap still up to 0.05 above seated
        tbm = adsk.fusion.TemporaryBRepManager.get()
        y_a, y_b = py + sy * (ARM['y_in'] - d_bot - 0.1), py + sy * ARM['y_in']
        ob = adsk.core.OrientedBoundingBox3D.create(
            P(px, (y_a + y_b) / 2.0, (ARM['bot'] + 0.05 + 6.6) / 2.0), adsk.core.Vector3D.create(1, 0, 0),
            adsk.core.Vector3D.create(0, 1, 0), 2 * ARM['hx'] * MM, abs(y_b - y_a) * MM, (6.6 - ARM['bot'] - 0.05) * MM)
        box = tbm.createBox(ob)
        tb = tbm.copy(base)
        ok = tbm.booleanOperation(box, tb, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        hit = box.volume * 1000.0 if ok and box.faces.count else 0.0
        log('  bent arm %s (Y %.2f..%.2f, Z %.2f..6.6) vs base: %.3f mm3' % (
            '+Y' if sy > 0 else '-Y', min(abs(y_a - py), abs(y_b - py)), max(abs(y_a - py), abs(y_b - py)),
            ARM['bot'] + 0.05, hit))


INSIDE = adsk.fusion.PointContainment.PointInsidePointContainment


def _in(b, x, y, z):
    return b.pointContainment(P(x, y, z)) == INSIDE


def _cyl(r, theta, z, c):
    a = math.radians(theta)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


def _walk(n0, n1, step, fn):
    """Values n0 -> n1 in steps; fn(v) -> (in_base, in_cap). Returns (last v in base, first v in cap after it),
    each None if not found."""
    n = int(round(abs(n1 - n0) / step)) + 1
    last_b, first_c = None, None
    for i in range(n):
        v = n0 + (n1 - n0) * i / float(n - 1)
        ib, ic = fn(v)
        if ib:
            last_b = v
        if ic and first_c is None:
            first_c = v
    return last_b, first_c


def _tmp_annulus(c, r0, r1, z0, z1):
    tbm = adsk.fusion.TemporaryBRepManager.get()
    outer = tbm.createCylinderOrCone(P(c[0], c[1], z0), r1 * MM, P(c[0], c[1], z1), r1 * MM)
    inner = tbm.createCylinderOrCone(P(c[0], c[1], z0 - 1), r0 * MM, P(c[0], c[1], z1 + 1), r0 * MM)
    tbm.booleanOperation(outer, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return outer


def _moved(b, dx=0.0, dy=0.0, deg=0.0, c=(0.0, 0.0)):
    """Temporary copy of b, translated by (dx, dy) mm, then turned deg about the vertical axis through c."""
    tbm = adsk.fusion.TemporaryBRepManager.get()
    t = tbm.copy(b)
    if dx or dy:
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(dx * MM, dy * MM, 0.0)
        tbm.transform(t, m)
    if deg:
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(deg), adsk.core.Vector3D.create(0, 0, 1), P(c[0], c[1], 0.0))
        tbm.transform(t, m)
    return t


def _common_mm3(t1, t2):
    tbm = adsk.fusion.TemporaryBRepManager.get()
    a = tbm.copy(t1)
    try:
        ok = tbm.booleanOperation(a, t2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    except Exception:
        return 0.0
    return a.volume * 1000.0 if ok and a.faces.count else 0.0


def twist_fit(base, cap, c, off, delta, label):
    """c: the base's axis; off: the cap's axis minus c. Gaps in mm, measured by walking through the solids."""
    def both(p, turned=0.0):
        # turned: the cap's angle CCW from lock (its point is turned back by that much)
        q = rotate(p, c[0], c[1], -turned) if turned else p
        return _in(base, *p), _in(cap, q[0] + off[0], q[1] + off[1], q[2])
    log('  -- %s (delta %.2f) --' % (label, delta))
    for th in (45.0, 135.0, 225.0, 315.0):
        rm = (TW_R_SI + TW_R_FOOT) / 2.0
        k = math.sqrt(0.5)
        def on_normal(s):
            p = _cyl(rm + s * k, th, tw_cone_z(rm) + s * k, c)
            return both(p)
        sb, sc = _walk(-0.4, 0.4, 0.005, on_normal)
        log('    seat at %3.0f deg: base cone to cap chamfer %.3f along the normal' % (th, sc - sb))
    th_m = TW_TH_HOOK + TW_SPAN_HOOK / 2.0
    for pair in (0.0, 180.0):
        rm = TW_R_HI + 0.6
        out = []
        for f in (4.0, TW_SPAN_HOOK / 2.0, TW_SPAN_HOOK - 4.0):
            th = TW_TH_HOOK + f
            zf = tw_hook_z(th, delta) + TW_LAND + 0.6
            top, lug = None, None
            n = 241
            for i in range(n):
                z = zf - 0.6 + 1.2 * i / (n - 1.0)
                ib, ic = both(_cyl(rm, th + pair, z, c))
                if ic:
                    top = z
                if ib and lug is None:
                    lug = z
            out.append('%.0f deg %+.3f' % (th + pair, lug - top))
        log('    hook to lug, vertical, on the 45 deg faces (R %.2f; negative = preload; x0.71 = normal): %s' % (
            rm, ', '.join(out)))
    # probes that need the hooks clear of the lugs: cap turned 46 deg CCW (just short of the drop-on angle)
    tu = TW_TWIST - 2.0
    zb = tw_hook_z(TW_TH_HOOK + 0.5, delta)
    sb, sc = _walk(zb - 0.6, zb + 0.3, 0.005,
                   lambda z: both(_cyl(TW_R_HI + 0.02, TW_TH_HOOK + 0.5 + tu, z, c), tu))
    log('    hook leading end over the cone: %.3f' % (sc - sb))
    for th0, lab in ((TW_TH_HOOK, '+Y'), (TW_TH_HOOK + 180.0, '-Y')):
        r = TW_R_HI + 0.3
        z = tw_hook_z(TW_TH_HOOK, delta) + 0.1
        hook_end, stop = None, None
        n = 501
        for i in range(n):
            th = th0 + 1.0 - 2.5 * i / (n - 1.0)          # walking CW from inside the hook
            ib, ic = both(_cyl(r, th, z, c))
            if ic:
                hook_end = th
            if ib and stop is None:
                stop = th
        g_stop = r * math.radians(hook_end - stop)
        r2 = TW_R_HI + 0.02
        z2 = tw_hook_z(TW_TH_HOOK + TW_SPAN_HOOK, delta) + 0.1
        hook_end2, bead = None, None
        for i in range(n):
            th = th0 + TW_SPAN_HOOK - 1.0 + 3.0 * i / (n - 1.0)   # walking CCW from inside the hook
            ib, ic = both(_cyl(r2, th, z2, c))
            if ic:
                hook_end2 = th
            if ib and bead is None and hook_end2 is not None:
                bead = th
        g_bead = r2 * math.radians(bead - hook_end2)
        log('    %s hook: %.3f to the hard stop (R %.2f), %.3f to the detent (R %.2f) -> turns %.3f mm in all' % (
            lab, g_stop, r, g_bead, r2, g_stop + g_bead))
    zh = tw_hook_z(th_m, delta) + TW_LAND / 2.0
    sb, sc = _walk(TW_R_RO - 0.3, TW_R_HI + 0.3, 0.005, lambda r: both(_cyl(r, th_m + tu, zh, c), tu))
    sb2, sc2 = _walk(TW_R_LUG - 0.3, TW_R_SI + 0.3, 0.005, lambda r: both(_cyl(r, TW_PAD_TH, 5.5, c)))
    log('    radial: hook inner face to rim %.3f, skirt to centring pad %.3f (the cones centre the cap; these only '
        'have to clear)' % (sc - sb, sc2 - sb2))
    rows = []
    for deg in (-0.5, -0.2, 0.0, 0.2, 0.5, 2.0, 4.0, 8.0, 16.0, 24.0, 32.0, 40.0, 44.0, 46.0, 48.0):
        t = _moved(cap, -off[0], -off[1], deg, c)
        rows.append('%+.1f:%.3f' % (deg, _common_mm3(t, _moved(base))))
    log('    cap vs base overlap (mm3) by cap angle CCW from lock: %s' % '  '.join(rows))


def coupon_match(full_base, full_cap, cpn_base, cpn_caps):
    c_full = VARIANT_ORIGIN['twist']
    rb, rc = (TW_R_RI - 0.6, TW_R_FOOT + 0.8), (TW_R_HI - 0.9, TW_R_OUT - 0.2)
    ring_b = _tmp_annulus(c_full, rb[0], rb[1], FLANGE_T, TW_RIM_TOP + 0.3)
    ring_c = _tmp_annulus(c_full, rc[0], rc[1], TW_Z_SB - 0.1, TW_Z_CAPFLOOR - 0.05)
    fb = _common_mm3(_moved(full_base), ring_b)
    cb_t = _moved(cpn_base, c_full[0] - CPN_BASE_AT[0], c_full[1] - CPN_BASE_AT[1])
    cb = _common_mm3(cb_t, ring_b)
    log('  coupon base joint vs full base joint (R%.1f..%.1f, Z 2..%.1f): %.2f vs %.2f mm3, %.2f in common' % (
        rb[0], rb[1], TW_RIM_TOP + 0.3, cb, fb, _common_mm3(_tmp_common(ring_b, cb_t), _moved(full_base))))
    fc = _common_mm3(_moved(full_cap), ring_c)
    for i, (d, cap) in enumerate(cpn_caps):
        at = cpn_cap_at(i)
        cc_t = _moved(cap, c_full[0] - at[0], c_full[1] - at[1])
        cc = _common_mm3(cc_t, ring_c)
        inter = _common_mm3(_tmp_common(ring_c, cc_t), _moved(full_cap))
        log('  coupon cap d%.2f skirt vs full cap (delta %.2f) skirt (R%.1f..%.1f, Z 2.1..7.55): %.2f vs %.2f mm3, '
            '%.2f in common' % (d, TW_DELTA, rc[0], rc[1], cc, fc, inter))


def _tmp_common(t1, t2):
    tbm = adsk.fusion.TemporaryBRepManager.get()
    a = tbm.copy(t1)
    tbm.booleanOperation(a, t2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return a


def led_window(cap, px, py):
    """v3: the arrow is open through the roof over the status LED. Walk out from the LED's centre in 24
    directions, at three heights in the roof, to the first point with cap material: the clear radius over the LED,
    and the LED (5 x 5) area seen through the opening."""
    cx, cy = px + LED_X, py + LED_Y
    zs = (Z_CEIL + 0.2, (Z_CEIL + Z_TOP) / 2.0, Z_TOP - 0.2)

    def clear(x, y):
        return not any(_in(cap, x, y, z) for z in zs)

    if not clear(cx, cy):
        log('  LED window: roof is closed over the LED centre (%.2f, %.2f)' % (LED_X, LED_Y))
        return
    reach = []
    for k in range(24):
        a = math.radians(15.0 * k)
        r = 0.0
        while r < 12.0 and clear(cx + (r + 0.05) * math.cos(a), cy + (r + 0.05) * math.sin(a)):
            r += 0.05
        reach.append(r)
    n_in = n_all = 0
    for i in range(21):
        for j in range(21):
            n_all += 1
            n_in += clear(cx - 2.5 + 0.25 * i, cy - 2.5 + 0.25 * j)
    log('  LED window over (%.2f, %.2f): clear radius %.2f mm (farthest %.2f); %.0f%% of the 5 x 5 LED is '
        'under the opening' % (LED_X, LED_Y, min(reach), max(reach), 100.0 * n_in / n_all))


def lift_out(base, pts, px, py, deg, r_min=None):
    """v4: the cap comes off with the unit in it, ring included, while the base stays sewn on. Lift the unit
    straight up out of the base in 0.25 steps (turned deg CCW from lock: the twist's unlock angle) and look for
    unit points inside the base on the way. r_min: skip points nearer the axis (no base material there)."""
    zmax = bbox_mm(base)[1][2]
    moved = []
    for lab, p in pts:
        q = rotate(p, px, py, deg) if deg else p
        if q[2] > zmax + 0.1 or (r_min is not None and math.hypot(q[0] - px, q[1] - py) < r_min):
            continue
        moved.append((lab, q))
    hits, n_dz = [], 0
    z_lo = min(q[2] for _, q in moved) if moved else zmax
    dz = 0.0
    while dz <= zmax - z_lo + 0.25:
        cand = [(lab, (q[0], q[1], q[2] + dz)) for lab, q in moved if -0.1 <= q[2] + dz <= zmax + 0.1]
        h = inside_count(base, cand)
        if h:
            hits.append((round(dz, 2), len(h), h[0]))
        n_dz += 1
        dz += 0.25
    what = 'unit lifted out of %s%s (%d steps to %.1f mm, %d points)' % (
        base.name, ', turned %+.0f deg' % deg if deg else '', n_dz, dz - 0.25, len(moved))
    if not hits:
        log('  %s: clear' % what)
    else:
        log('  %s: BLOCKED at %d lifts, first at +%.2f mm (%d points, e.g. %s)' % (what, len(hits), hits[0][0],
                                                                             hits[0][1], hits[0][2]))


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
        led_window(cap, px, py)
        if variant == 'snap':
            report_hits('unit vs %s' % base.name, inside_count(base, pts))
            lift_out(base, pts, px, py, 0.0)
            log('  cap vs base overlap, assembled: %.3f mm3' % overlap_mm3(cap, base))
            snap_latch(cap, base, px, py)
        else:
            same = overlap_mm3(base, base, 180.0, px, py)
            log('  base vs itself turned 180 deg: %.1f mm3 differ (the input notch alone is about 6)' % (
                volume_mm3(base) - same))
            for deg in (0.0, 12.0, 24.0, 36.0, 48.0):
                report_hits('unit vs %s, turned %+.0f deg' % (base.name, deg), inside_count(base, pts, deg, px, py))
            lift_out(base, pts, px, py, TW_TWIST, r_min=TW_R_BORE - 0.6)
            twist_fit(base, cap, (px, py), (0.0, 0.0), TW_DELTA, 'full twist cap on base')
            try:
                cb = body(CPN_BASE, CPN_BASE)
                caps = [(d, body(cpn_cap_name(d), cpn_cap_name(d))) for d in CPN_DELTAS]
            except RuntimeError as exc:
                log('  coupons: not built (%s)' % exc)
                continue
            log('== twist-lock coupons ==')
            for b in [cb] + [cc for _, cc in caps]:
                v = volume_mm3(b)
                lo, hi = bbox_mm(b)
                log('  %-28s %7.0f mm3  %4.1f g PETG  size %.1f x %.1f x %.2f' % (
                    b.name, v, v / 1000.0 * PETG_G_CM3, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]))
            coupon_match(base, cap, cb, caps)
            for i, (d, cc) in enumerate(caps):
                at = cpn_cap_at(i)
                twist_fit(cb, cc, CPN_BASE_AT, (at[0] - CPN_BASE_AT[0], at[1] - CPN_BASE_AT[1]), d,
                          'coupon cap d%.2f on coupon base' % d)
