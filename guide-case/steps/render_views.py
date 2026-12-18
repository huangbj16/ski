# Save pictures of the model from six sides and one angled view into renders/.
# Hidden parts and the camera are put back afterwards.
#
#   python run.py steps/render_views.py --set tag=v03
#   python run.py steps/render_views.py --write --set tag=v03_inside --set "hide=Lid;Cover"
#
# tag   prefix for the file names (default 'view')
# hide  component or body names to hide for these pictures, separated by ';' (hiding needs --write)
# up    which model axis points up: z (default) or y
#
# The views are orthographic: with a perspective camera, Fusion's fit zoomed inside flat models.
# Look at the pictures afterwards. One batch once came out see-through although the model was solid.
VIEWS_Z_UP = [('front', (0, -1, 0)), ('back', (0, 1, 0)), ('left', (-1, 0, 0)), ('right', (1, 0, 0)),
              ('top', (0, 0, 1)), ('bottom', (0, 0, -1)), ('angled', (1, -1, 0.8))]
VIEWS_Y_UP = [('front', (0, 0, 1)), ('back', (0, 0, -1)), ('left', (-1, 0, 0)), ('right', (1, 0, 0)),
              ('top', (0, 1, 0)), ('bottom', (0, -1, 0)), ('angled', (1, 0.8, 1))]


def model_box():
    """Centre and diagonal (mm) of all visible solid bodies."""
    lo, hi = [1e9] * 3, [-1e9] * 3
    for _label, occ, b in visible_solids():
        bb = (b.createForAssemblyContext(occ) if occ else b).boundingBox
        for k, (a, z) in enumerate(((bb.minPoint.x, bb.maxPoint.x), (bb.minPoint.y, bb.maxPoint.y),
                                    (bb.minPoint.z, bb.maxPoint.z))):
            lo[k], hi[k] = min(lo[k], a / MM), max(hi[k], z / MM)
    if lo[0] > hi[0]:
        raise RuntimeError('No visible solid bodies to render.')
    centre = tuple((lo[k] + hi[k]) / 2 for k in range(3))
    return centre, math.sqrt(sum((hi[k] - lo[k]) ** 2 for k in range(3)))


def run(_context: str):
    tag = safe_name(ARGS.get('tag', 'view'))
    y_up = ARGS.get('up', 'z').lower() == 'y'
    views = VIEWS_Y_UP if y_up else VIEWS_Z_UP
    up = (0, 1, 0) if y_up else (0, 0, 1)
    hide = [h.strip() for h in ARGS.get('hide', '').split(';') if h.strip()]
    folder = out_dir('renders')

    vp = app.activeViewport
    if vp is None and app.activeDocument is not None:
        app.activeDocument.activate()
        adsk.doEvents()
        vp = app.activeViewport
    if vp is None:
        raise RuntimeError('Fusion has no active viewport (is the Design window minimized or hidden behind the Home tab?).')
    orig_cam = vp.camera
    hidden = []
    if hide:
        need_write('Hiding parts for a render')
    try:
        for name in hide:
            found = [o for c in design.allComponents if c.name == name and c != root
                     for o in root.allOccurrencesByComponent(c)]
            found += [b for c in design.allComponents for b in c.bRepBodies if b.name == name]
            if not found:
                raise RuntimeError('Nothing to hide: no component or body named %r' % name)
            for item in found:
                hidden.append((item, item.isLightBulbOn))
                item.isLightBulbOn = False
        centre, diag = model_box()
        for view, d in views:
            n = math.sqrt(dot(d, d))
            eye = tuple(centre[k] + d[k] / n * diag * 3 for k in range(3))
            # looking straight down or up, the usual up axis is the view direction, so use another one
            view_up = up if abs(dot(d, up)) / n < 0.99 else ((0, 0, -1) if y_up else (0, 1, 0))
            cam = vp.camera
            cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
            cam.eye = Pt(eye)
            cam.target = Pt(centre)
            cam.upVector = adsk.core.Vector3D.create(*view_up)
            cam.isSmoothTransition = False
            vp.camera = cam
            vp.fit()
            vp.refresh()
            adsk.doEvents()
            path = os.path.join(folder, '%s_%s.png' % (tag, view))
            log(view, vp.saveAsImageFile(path, 1400, 1050), path)
    finally:
        for item, was in hidden:
            try:
                item.isLightBulbOn = was
            except Exception as exc:
                log('COULD NOT UNHIDE %s: %s. Turn it back on by hand before saving.' % (item.name, exc))
        try:
            orig_cam.isSmoothTransition = False
            vp.camera = orig_cam
            vp.refresh()
        except Exception as exc:
            log('could not restore the camera:', exc)
    log('hidden for these pictures:', hide or 'nothing', '| pictures with the same tag are replaced')
    finish()
