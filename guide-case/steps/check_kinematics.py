# Read-only kinematic check:
#   1. Sweep Back Shell around the hinge axis (X=-20, Y=0) from 0..120 deg
#      and verify 0.000 mm3 collision with Front Shell (tests both hinge knuckles and USB-C clamping tongue).
#   2. Press Upper & Lower Button Plungers inward (-0.8 mm in Y) vs Back Shell, plus report exact
#      gap/travel margin between the plunger flange, actuator nub, and Dual Button Unit shroud rim (Y=12.6).
#   3. Slide Joystick Cap ±4.0 mm (±X, ±Z, diagonal) and center-click +0.8 mm in Y (design estimates —
#      verify with calipers!) and check collision against BOTH Front Shell AND the Joystick HAT body face.

tbm = adsk.fusion.TemporaryBRepManager.get()


def _world_copy(cname, bname):
    b = body(cname, bname)
    occ = occ_of(b.parentComponent)
    t = tbm.copy(b)
    if occ is not None:
        tbm.transform(t, occ.transform2 if hasattr(occ, 'transform2') else occ.transform)
    return t


def _intersect_info(ta, tb):
    a2 = tbm.copy(ta)
    try:
        tbm.booleanOperation(a2, tbm.copy(tb), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        if not a2 or a2.volume <= 0:
            return 0.0, None
        bb = a2.boundingBox
        box = [[round(v / MM, 2) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z)],
               [round(v / MM, 2) for v in (bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)]]
        return a2.volume * 1000.0, box
    except Exception:
        return -1.0, None


def run(_context: str):
    tf = _world_copy('Front Shell', 'Front Shell')
    tb = _world_copy('Back Shell', 'Back Shell')
    tjc = _world_copy('Joystick Cap', 'Joystick Cap')
    tup = _world_copy('Upper Button Plunger', 'Upper Button Plunger')
    tlo = _world_copy('Lower Button Plunger', 'Lower Button Plunger')
    that = _world_copy('Hardware', 'Joystick HAT')
    tbtn = _world_copy('Hardware', 'Dual Button Unit')

    # 1. Bottom Horizontal Hinge swing (v16): rotate Back Shell around (X=0, Y=+12.1, Z=-41.0) -X axis from 0..120 deg
    origin = P(0.0, 12.1, -41.0)
    hinge_axis = adsk.core.Vector3D.create(-1, 0, 0)
    for deg in [5, 15, 30, 60, 90, 120]:
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(deg), hinge_axis, origin)
        tb_rot = tbm.copy(tb)
        tbm.transform(tb_rot, m)
        v, box = _intersect_info(tf, tb_rot)
        log('bottom hinge %3d deg: vol=%8.4f mm3  bbox=%s' % (deg, v, box))

    # 2. Plunger press travel (-0.8 mm in Y) vs Back Shell and each other
    m_press = adsk.core.Matrix3D.create()
    m_press.translation = adsk.core.Vector3D.create(0, -0.8 * MM, 0)
    for name, tp in [('Upper', tup), ('Lower', tlo)]:
        tp2 = tbm.copy(tp)
        tbm.transform(tp2, m_press)
        v, box = _intersect_info(tb, tp2)
        log('plunger press (-0.8 mm Y) %s vs Back Shell: %.4f mm3  bbox=%s' % (name, v, box))
    v, box = _intersect_info(tup, tlo)
    log('plunger Upper vs Lower overlap: %.4f mm3' % v)

    # Report exact flat-flange actuation clearance vs Dual Button Unit shroud rim (Y = max_y of stand-in)
    y_shroud = tbtn.boundingBox.maxPoint.y / MM
    y_flange_in = tup.boundingBox.minPoint.y / MM
    log('plunger flat-flange check: standin_y=%.2f, flange_in_y=%.2f (gap=%.2f mm)'
        % (y_shroud, y_flange_in, y_flange_in - y_shroud))

    # 3. Sliding Joystick Cap (+ Retaining Clip if present): ±4.0 mm lateral slide + measured +0.30 mm center-click
    #    Check against BOTH Front Shell AND Joystick HAT body face (Y = -joy_d)
    y_hat_face = -pv('joy_d')
    y_cap_nose = tjc.boundingBox.maxPoint.y / MM
    log('joystick nose clearance check: HAT_face_y=%.2f, cap_nose_y=%.2f (gap=%.2f mm -> margin after 0.30 mm click = %.2f mm)'
        % (y_hat_face, y_cap_nose, y_hat_face - y_cap_nose, (y_hat_face - y_cap_nose) - 0.30))
    try:
        trc = _world_copy('Joystick Retaining Clip', 'Joystick Retaining Clip')
    except Exception:
        trc = None
    for label, dx, dy, dz in [
        ('slide +X 4.0 mm', 4.0, 0.0, 0.0),
        ('slide -X 4.0 mm', -4.0, 0.0, 0.0),
        ('slide +Z 4.0 mm', 0.0, 0.0, 4.0),
        ('slide -Z 4.0 mm', 0.0, 0.0, -4.0),
        ('center-click +0.30 mm Y', 0.0, 0.30, 0.0),
        ('slide +Z 4.0 mm + click +0.30 mm Y', 0.0, 0.30, 4.0),
        ('slide +X/+Z 4.0 mm diag + click +0.30 mm Y', 2.83, 0.30, 2.83),
    ]:
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(dx * MM, dy * MM, dz * MM)
        t2 = tbm.copy(tjc)
        tbm.transform(t2, m)
        v_shell, box_s = _intersect_info(tf, t2)
        log('joystick %s vs Front Shell: %.4f mm3  bbox=%s' % (label, v_shell, box_s))
        if trc is not None:
            trc2 = tbm.copy(trc)
            tbm.transform(trc2, m)
            v_rc_s, box_rcs = _intersect_info(tf, trc2)
            v_rc_h, box_rch = _intersect_info(that, trc2)
            log('retaining clip %s vs Front Shell: %.4f mm3 (vs HAT: %.4f mm3) bbox=%s'
                % (label, v_rc_s, v_rc_h, box_rcs or box_rch))
    # Direct center-click collision test vs Joystick HAT body (measured 0.30 mm + 0.50 mm margin)
    for dy_click in [0.30, 0.50]:
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(0.0, dy_click * MM, 0.0)
        t2 = tbm.copy(tjc)
        tbm.transform(t2, m)
        v_hat, box_h = _intersect_info(that, t2)
        log('joystick click +%.2f mm Y vs Joystick HAT: %.4f mm3  bbox=%s' % (dy_click, v_hat, box_h))

    # 4. Front M5 Button Flush press (+1.2 mm Y inward toward StickS3) vs Front Shell & M5StickS3
    try:
        tm5 = _world_copy('Front M5 Button Flush', 'Front M5 Button Flush')
        tstick = _world_copy('Hardware', 'M5StickS3')
        m_m5 = adsk.core.Matrix3D.create()
        m_m5.translation = adsk.core.Vector3D.create(0.0, 1.2 * MM, 0.0)
        tm5_p = tbm.copy(tm5)
        tbm.transform(tm5_p, m_m5)
        v_mf, box_mf = _intersect_info(tf, tm5_p)
        v_ms, box_ms = _intersect_info(tstick, tm5_p)
        log('front M5 button press (+1.2 mm Y) vs Front Shell: %.4f mm3  bbox=%s' % (v_mf, box_mf))
        log('front M5 button press (+1.2 mm Y) vs M5StickS3:   %.4f mm3  bbox=%s' % (v_ms, box_ms))
    except Exception as ex:
        log('front M5 button check skipped:', ex)

    # 5. Side Power (-X) & Side Program (+X) guarded buttons:
    #    - 0.45 mm inward free-play check (must be 0.0000 mm3 vs M5StickS3 -> confirms 0.50 mm zero-preload gap!)
    #    - 1.20 mm inward full-press check (must be 0.0000 mm3 vs Front Shell, and nose-only contact vs M5StickS3!)
    try:
        tstick = _world_copy('Hardware', 'M5StickS3')
        for cname, dir_x in [('Side Power Button', 1.0), ('Side Program Button', -1.0)]:
            tsb = _world_copy(cname, cname)
            for dist, desc in [(0.45, 'free-gap 0.45 mm'), (1.20, 'full-press 1.20 mm')]:
                ms = adsk.core.Matrix3D.create()
                ms.translation = adsk.core.Vector3D.create(dir_x * dist * MM, 0.0, 0.0)
                tsb_p = tbm.copy(tsb)
                tbm.transform(tsb_p, ms)
                v_sf, box_sf = _intersect_info(tf, tsb_p)
                v_ss, box_ss = _intersect_info(tstick, tsb_p)
                log('%s (%s) vs Front Shell: %.4f mm3 %s | vs StickS3: %.4f mm3 %s'
                    % (cname, desc, v_sf, box_sf, v_ss, box_ss))
    except Exception as ex:
        log('side button check skipped:', ex)
    finish()
