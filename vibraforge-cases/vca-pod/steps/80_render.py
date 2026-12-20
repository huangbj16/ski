# Step 80 (needs --write only to toggle visibility; restores it): save pictures to renders/.
# Optional --set shots=snap_assembled,twist_cap_below to take only some.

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
    return out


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
    finally:
        for o in occs:
            if o.fullPathName in before:
                o.isLightBulbOn = before[o.fullPathName]
        vp.camera = cam0
        vp.refresh()
