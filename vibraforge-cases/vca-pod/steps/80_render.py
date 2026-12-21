# Step 80 (needs --write only to toggle visibility; restores it): save pictures to renders/.
# Optional --set shots=snap_assembled,twist_cap_below to take only some.
# Section shots draw cut copies of the bodies (and of the unit's meshes) as temporary custom graphics, so the
# design itself is not changed; the graphics are removed after each shot.

UNIT_REF = {'snap': 'VCA unit ref (snap)', 'twist': 'VCA unit ref (twist)'}


def _occ(name):
    for o in root.occurrences:
        if o.component.name == name:
            return o
    return None


def shots():
    out = []
    for v, (px, py) in VARIANT_ORIGIN.items():
        base, cap = VARIANT_BODIES[v]
        out.append(('%s_assembled' % v, [base, cap, UNIT_REF[v]], (px, py, 8.0), (0.55, -0.70, 0.55), 5.2))
        out.append(('%s_base_with_unit' % v, [base, UNIT_REF[v]], (px, py, 4.0), (0.45, -0.75, 0.60), 5.0))
        out.append(('%s_base_only' % v, [base], (px, py, 2.0), (0.30, -0.55, 0.80), 4.8))
        out.append(('%s_cap_below' % v, [cap], (px, py, 10.0), (0.45, -0.70, -0.75), 4.8))
        out.append(('%s_cap_with_unit_below' % v, [cap, UNIT_REF[v]], (px, py, 8.0), (0.45, -0.70, -0.75), 4.8))
        if v == 'snap':     # close-ups of the +Y latch: barb in the post window, and the rim gap behind the arm
            out.append(('snap_latch', [base, cap], (px, py + 24.5, 4.5), (0.30, 1.0, 0.30), 2.4, 5.5))
            out.append(('snap_base_rim_gap', [base], (px, py + 22.0, 3.0), (0.35, -0.55, 0.75), 2.6, 6.0))
        if v == 'twist':
            out.append(('twist_base_joint', [base], (px, py + TW_R_RO - 0.2, 4.5), (0.55, 0.45, 0.55), 2.6, 6.0))
    caps = [cpn_cap_name(d) for d in CPN_DELTAS]
    bx, by = CPN_BASE_AT
    x_mid = (bx - 33.0 + cpn_cap_at(len(caps) - 1)[0] + TW_R_OUT) / 2.0
    out.append(('coupons_all', [CPN_BASE] + caps, (x_mid, by, 4.0), (0.10, -0.75, 0.90), 18.0, 62.0))
    out.append(('coupon_base', [CPN_BASE], (bx, by, 3.0), (0.35, -0.60, 0.75), 5.0, 14.0))
    cx, cy = cpn_cap_at(min(1, len(caps) - 1))
    out.append(('coupon_cap_below', [caps[min(1, len(caps) - 1)]], (cx, cy, 5.0), (0.35, -0.60, -0.75), 5.0, 14.0))
    return out


COL_BASE, COL_CAP, COL_UNIT, COL_LED = (70, 120, 200), (235, 140, 60), (150, 150, 150), (40, 220, 90)


def led_shots():
    """(name, variant): the cap seen from straight above over the enclosure (back cap left out) and the status LED
    as a green 5 x 5 box, to show the LED through the open arrow."""
    return [('%s_led_window' % v, v) for v in VARIANT_ORIGIN]


def draw_led_view(group, v):
    tbm = adsk.fusion.TemporaryBRepManager.get()
    px, py = VARIANT_ORIGIN[v]
    cap = VARIANT_BODIES[v][1]
    _colour(group.addBRepBody(tbm.copy(body(cap, cap))), COL_CAP)
    for label, path, dz in unit_stls():
        if dz:              # the back cap: it would hide the LED
            continue
        coords, idx = [], []
        for tri in read_stl(path):
            k0 = len(coords) // 3
            for p in tri:
                q = stl_to_pod(p, px, py)
                coords += [q[0] * MM, q[1] * MM, q[2] * MM]
            idx += [k0, k0 + 1, k0 + 2]
        _colour(group.addMesh(adsk.fusion.CustomGraphicsCoordinates.create(coords), idx, [], []), COL_UNIT)
    ob = adsk.core.OrientedBoundingBox3D.create(
        P(px + LED_X, py + LED_Y, (LED_Z[0] + LED_Z[1]) / 2.0), adsk.core.Vector3D.create(1, 0, 0),
        adsk.core.Vector3D.create(0, 1, 0), 5.0 * MM, 5.0 * MM, (LED_Z[1] - LED_Z[0]) * MM)
    _colour(group.addBRepBody(tbm.createBox(ob)), COL_LED)


def section_shots():
    """(name, [(body name, colour, (dx, dy))], unit origin or None, axis (x, y), cut angle, target, extents cm,
    slice mm). The cut plane holds the pod axis and the direction at the cut angle (deg); the half on the -normal
    side is kept (or only a slice that thick, so that just the profile shows) and seen square-on from +normal with
    an orthographic camera."""
    px, py = VARIANT_ORIGIN['twist']
    base, cap = VARIANT_BODIES['twist']
    th = TW_TH_HOOK + TW_SPAN_HOOK / 2.0
    a = math.radians(th)
    r_j = (TW_R_RI + TW_R_OUT) / 2.0
    joint = (px + r_j * math.cos(a), py + r_j * math.sin(a), 5.0)
    out = [
        ('twist_section', [(base, COL_BASE, (0, 0)), (cap, COL_CAP, (0, 0))], (px, py), (px, py), th,
         (px, py, 8.0), 7.0, None),
        ('twist_joint_section', [(base, COL_BASE, (0, 0)), (cap, COL_CAP, (0, 0))], None, (px, py), th,
         joint, 1.5, 0.6),
    ]
    if CPN_DELTAS:
        bx, by = CPN_BASE_AT
        i = min(1, len(CPN_DELTAS) - 1)
        cx, cy = cpn_cap_at(i)
        cj = (bx + r_j * math.cos(a), by + r_j * math.sin(a), 5.0)
        out.append(('coupon_joint_section', [(CPN_BASE, COL_BASE, (0, 0)),
                                             (cpn_cap_name(CPN_DELTAS[i]), COL_CAP, (bx - cx, by - cy))],
                    None, (bx, by), th, cj, 1.5, 0.6))
    return out


def _half_space_box(c, th, z0=-20.0, z1=40.0, size=200.0, slab=None):
    n = (-math.sin(math.radians(th)), math.cos(math.radians(th)))
    u = (math.cos(math.radians(th)), math.sin(math.radians(th)))
    depth = slab or size
    ctr = P(c[0] - n[0] * depth / 2.0, c[1] - n[1] * depth / 2.0, (z0 + z1) / 2.0)
    ob = adsk.core.OrientedBoundingBox3D.create(ctr, adsk.core.Vector3D.create(n[0], n[1], 0),
                                                adsk.core.Vector3D.create(u[0], u[1], 0),
                                                depth * MM, size * MM, (z1 - z0) * MM)
    return adsk.fusion.TemporaryBRepManager.get().createBox(ob), n


def _colour(cg, rgb):
    cg.color = adsk.fusion.CustomGraphicsSolidColorEffect.create(adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255))


def draw_section(group, items, unit_at, c, th, slab=None):
    tbm = adsk.fusion.TemporaryBRepManager.get()
    for name, rgb, (dx, dy) in items:
        t = tbm.copy(body(name, name))
        if dx or dy:
            m = adsk.core.Matrix3D.create()
            m.translation = adsk.core.Vector3D.create(dx * MM, dy * MM, 0.0)
            tbm.transform(t, m)
        box, _n = _half_space_box(c, th, slab=slab)
        tbm.booleanOperation(t, box, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        _colour(group.addBRepBody(t), rgb)
    if unit_at is None:
        return
    _box, n = _half_space_box(c, th)
    for label, path, dz in unit_stls():
        coords, idx = [], []
        for tri in read_stl(path):
            q = [stl_to_pod(v, unit_at[0], unit_at[1]) for v in tri]
            q = [(v[0], v[1], v[2] + dz) for v in q]
            cx = sum(v[0] for v in q) / 3.0 - c[0]
            cy = sum(v[1] for v in q) / 3.0 - c[1]
            if cx * n[0] + cy * n[1] > 0.0:
                continue
            k0 = len(coords) // 3
            for v in q:
                coords += [v[0] * MM, v[1] * MM, v[2] * MM]
            idx += [k0, k0 + 1, k0 + 2]
        if not idx:
            continue
        mesh = group.addMesh(adsk.fusion.CustomGraphicsCoordinates.create(coords), idx, [], [])
        _colour(mesh, COL_UNIT)


def run(_context: str):
    need_write('Toggling visibility for renders')
    want = set(s for s in ARGS.get('shots', '').split(',') if s)
    folder = out_dir('renders')
    vp = app.activeViewport
    occs = [o for o in root.occurrences]
    before = {o.fullPathName: o.isLightBulbOn for o in occs}
    cam0 = vp.camera
    try:
        for shot in shots():
            name, show, tgt, d, ext = shot[:5]
            dist = shot[5] if len(shot) > 5 else 16.0     # cm; with a perspective camera this sets the zoom
            if want and name not in want:
                continue
            for o in occs:
                o.isLightBulbOn = o.component.name in show
            n = math.sqrt(sum(c * c for c in d))
            cam = vp.camera
            cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
            cam.isSmoothTransition = False
            cam.target = P(*tgt)
            cam.eye = adsk.core.Point3D.create(tgt[0] * MM + dist * d[0] / n, tgt[1] * MM + dist * d[1] / n,
                                               tgt[2] * MM + dist * d[2] / n)
            cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
            cam.viewExtents = ext
            for _ in range(2):        # the first camera change of a run is sometimes not applied before the save
                vp.camera = cam
                vp.refresh()
                adsk.doEvents()
            path = os.path.join(folder, '%s.png' % name)
            vp.saveAsImageFile(path, 1400, 1050)
            log('%s -> %s' % (name, 'ok' if os.path.exists(path) else 'MISSING'))
        for name, items, unit_at, c, th, tgt, ext, slab in section_shots():
            if want and name not in want:
                continue
            for o in occs:
                o.isLightBulbOn = False
            group = root.customGraphicsGroups.add()
            try:
                draw_section(group, items, unit_at, c, th, slab)
                n = (-math.sin(math.radians(th)), math.cos(math.radians(th)))
                cam = vp.camera
                cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
                cam.isSmoothTransition = False
                cam.target = P(*tgt)
                cam.eye = adsk.core.Point3D.create(tgt[0] * MM + 20.0 * n[0], tgt[1] * MM + 20.0 * n[1], tgt[2] * MM)
                cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
                cam.viewExtents = ext
                for _ in range(2):
                    vp.camera = cam
                    vp.refresh()
                    adsk.doEvents()
                path = os.path.join(folder, '%s.png' % name)
                vp.saveAsImageFile(path, 1400, 1050)
                log('%s -> %s' % (name, 'ok' if os.path.exists(path) else 'MISSING'))
            finally:
                group.deleteMe()
        for name, v in led_shots():
            if want and name not in want:
                continue
            for o in occs:
                o.isLightBulbOn = False
            group = root.customGraphicsGroups.add()
            try:
                draw_led_view(group, v)
                px, py = VARIANT_ORIGIN[v]
                cam = vp.camera
                cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
                cam.isSmoothTransition = False
                cam.target = P(px, py, Z_TOP)
                cam.eye = adsk.core.Point3D.create(px * MM, py * MM, Z_TOP * MM + 20.0)
                cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
                cam.viewExtents = 6.8
                for _ in range(2):
                    vp.camera = cam
                    vp.refresh()
                    adsk.doEvents()
                path = os.path.join(folder, '%s.png' % name)
                vp.saveAsImageFile(path, 1400, 1050)
                log('%s -> %s' % (name, 'ok' if os.path.exists(path) else 'MISSING'))
            finally:
                group.deleteMe()
    finally:
        for o in occs:
            if o.fullPathName in before:
                o.isLightBulbOn = before[o.fullPathName]
        vp.camera = cam0
        vp.refresh()
