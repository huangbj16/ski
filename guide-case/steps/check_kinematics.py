# Read-only kinematic check (updated for v17):
#   1. Sweep Back Shell around the bottom horizontal hinge axis (X=0, Y=+12.1, Z=z_hinge) from 0..120 deg
#      and verify 0.0000 mm3 collision with BOTH Front Shell AND the installed Hand Guard.
#   2. Verify Hand Guard seated clearance (0.0000 mm3 at 0 mm) and pull-out release clearance (+16, +24 mm along +u).
#   3. Press Upper & Lower Button Plungers inward (-0.8 mm in Y) vs Back Shell, plus report exact
#      gap/travel margin between the plunger flange and Dual Button Unit cap face.
#   4. Slide Joystick Cap + Ø 27.4 mm Retaining Glide Plate ±4.20 mm (±X, ±Z, diagonal) + measured +0.30 mm click
#      against BOTH Front Shell AND Joystick HAT, and verify positive 360-deg anti-pop-out hole overlap.
#   5. Press Front M5 Button Flush (+1.2 mm Y) and both guarded Side Buttons (0.45 mm free gap & 1.20 mm press).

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
    try:
        thg = _world_copy('Hand Guard', 'Hand Guard')
    except Exception:
        thg = None

    # 1. Bottom Horizontal Hinge swing: rotate Back Shell around (X=0, Y=+12.1, Z=z_hinge) -X axis from 0..120 deg
    z_hinge = -pv('cable_pocket_h') - 5.0 + 4.0
    origin = P(0.0, 12.1, z_hinge)
    hinge_axis = adsk.core.Vector3D.create(-1, 0, 0)
    for deg in [5, 15, 30, 60, 90, 120]:
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(deg), hinge_axis, origin)
        tb_rot = tbm.copy(tb)
        tbm.transform(tb_rot, m)
        v_f, box_f = _intersect_info(tf, tb_rot)
        v_hg, box_hg = _intersect_info(thg, tb_rot) if thg is not None else (0.0, None)
        log('bottom hinge %3d deg (z_h=%.1f): vs Front=%.4f mm3 %s | vs HandGuard=%.4f mm3 %s'
            % (deg, z_hinge, v_f, box_f, v_hg, box_hg))

    # 2. Hand Guard seated & pull-out check along 25-deg diagonal axis u = (cos 25, -sin 25, 0)
    if thg is not None:
        g_ang = math.radians(25.0)
        ux, uy = math.cos(g_ang), -math.sin(g_ang)
        for du, desc in [(0.0, 'seated 0.0 mm'), (5.0, 'snap-detent transit +5.0 mm'), (16.0, 'cleared +16.0 mm'), (24.0, 'removed +24.0 mm')]:
            m_hg = adsk.core.Matrix3D.create()
            m_hg.translation = adsk.core.Vector3D.create(du * ux * MM, du * uy * MM, 0.0)
            thg2 = tbm.copy(thg)
            tbm.transform(thg2, m_hg)
            vf_hg, box_fhg = _intersect_info(tf, thg2)
            vb_hg, box_bhg = _intersect_info(tb, thg2)
            log('hand guard (%s): vs Front=%.4f mm3 %s | vs Back=%.4f mm3 %s'
                % (desc, vf_hg, box_fhg, vb_hg, box_bhg))

    # 3. Plunger press travel (-0.8 mm in Y) vs Back Shell and each other
    m_press = adsk.core.Matrix3D.create()
    m_press.translation = adsk.core.Vector3D.create(0, -0.8 * MM, 0)
    for name, tp in [('Upper', tup), ('Lower', tlo)]:
        tp2 = tbm.copy(tp)
        tbm.transform(tp2, m_press)
        v, box = _intersect_info(tb, tp2)
        log('plunger press (-0.8 mm Y) %s vs Back Shell: %.4f mm3  bbox=%s' % (name, v, box))
    v, box = _intersect_info(tup, tlo)
    log('plunger Upper vs Lower overlap: %.4f mm3' % v)

    y_shroud = tbtn.boundingBox.maxPoint.y / MM
    y_flange_in = tup.boundingBox.minPoint.y / MM
    log('plunger flat-flange check: standin_y=%.2f, flange_in_y=%.2f (gap=%.2f mm)'
        % (y_shroud, y_flange_in, y_flange_in - y_shroud))

    # 4. Sliding Joystick Cap + Ø 27.4 mm Retaining Glide Plate: ±4.20 mm lateral slide + measured +0.30 mm click
    r_hole = pv('joy_opening_d') / 2.0
    r_ret = pv('joy_retainer_d') / 2.0
    d_max = 4.20
    log('joystick anti-pop-out math: R_ret=%.2f mm, R_hole=%.2f mm, D_max=%.2f mm -> min trailing 360-deg overlap = +%.2f mm'
        % (r_ret, r_hole, d_max, r_ret - d_max - r_hole))

    y_hat_face = -pv('joy_d')
    y_cap_nose = tjc.boundingBox.maxPoint.y / MM
    log('joystick nose clearance check: HAT_face_y=%.2f, cap_nose_y=%.2f (gap=%.2f mm -> margin after 0.30 mm click = %.2f mm)'
        % (y_hat_face, y_cap_nose, y_hat_face - y_cap_nose, (y_hat_face - y_cap_nose) - 0.30))
    try:
        trc = _world_copy('Joystick Retaining Clip', 'Joystick Retaining Clip')
    except Exception:
        trc = None
    diag = round(d_max / math.sqrt(2.0), 3)
    for label, dx, dy, dz in [
        ('slide +X 4.2 mm', d_max, 0.0, 0.0),
        ('slide -X 4.2 mm', -d_max, 0.0, 0.0),
        ('slide +Z 4.2 mm', 0.0, 0.0, d_max),
        ('slide -Z 4.2 mm', 0.0, 0.0, -d_max),
        ('center-click +0.30 mm Y', 0.0, 0.30, 0.0),
        ('slide +Z 4.2 mm + click +0.30 mm Y', 0.0, 0.30, d_max),
        ('slide -Z 4.2 mm + click +0.30 mm Y', 0.0, 0.30, -d_max),
        ('slide +X/+Z 4.2 mm diag + click +0.30 mm Y', diag, 0.30, diag),
        ('slide -X/-Z 4.2 mm diag + click +0.30 mm Y', -diag, 0.30, -diag),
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
            log('retaining plate %s vs Front Shell: %.4f mm3 (vs HAT: %.4f mm3) bbox=%s'
                % (label, v_rc_s, v_rc_h, box_rcs or box_rch))
    for dy_click in [0.30, 0.50]:
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(0.0, dy_click * MM, 0.0)
        t2 = tbm.copy(tjc)
        tbm.transform(t2, m)
        v_hat, box_h = _intersect_info(that, t2)
        log('joystick click +%.2f mm Y vs Joystick HAT: %.4f mm3  bbox=%s' % (dy_click, v_hat, box_h))

    # 5. Front M5 Button Flush press (+1.2 mm Y inward toward StickS3) vs Front Shell & M5StickS3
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

    # 6. Side Power (-X) & Side Program (+X) guarded buttons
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
