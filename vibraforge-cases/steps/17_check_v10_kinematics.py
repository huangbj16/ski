# Step 17 (read-only): Helical wedge-bayonet kinematics for caliper-verified v10 2-Part Garmin Twist Pods!

tbm = adsk.fusion.TemporaryBRepManager.get()


def _world_copy(cname, bname):
    b = body(cname, bname)
    occ = occ_of(b.parentComponent)
    t = tbm.copy(b)
    if occ is not None:
        tbm.transform(t, occ.transform2 if hasattr(occ, 'transform2') else occ.transform)
    return t


def _intersect_vol(ta, tb):
    a2 = tbm.copy(ta)
    try:
        tbm.booleanOperation(a2, tbm.copy(tb), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return (a2.volume * 1000.0) if (a2 and a2.volume > 0) else 0.0
    except Exception:
        return -1.0


def _helical_copy(tbody, cx, cy, deg, dz):
    tc = tbm.copy(tbody)
    m_rot = adsk.core.Matrix3D.create()
    m_rot.setToRotation(math.radians(deg), adsk.core.Vector3D.create(0, 0, 1), P(cx, cy, 0.0))
    tbm.transform(tc, m_rot)
    m_tr = adsk.core.Matrix3D.create()
    m_tr.translation = adsk.core.Vector3D.create(0, 0, dz * MM)
    tbm.transform(tc, m_tr)
    return tc


def run(_context: str):
    pitch = pv('bayonet_pitch')
    for plabel, px, base_comp, cap_comp in [
        ('Mid', 68.0,  'Pod Garmin Shirt Base',     'Pod Garmin Mid Cap'),
        ('End', 124.0, 'Pod Garmin Shirt Base End', 'Pod Garmin End Cap'),
    ]:
        t_puck = _world_copy('Pod Hardware', 'Round Vibration Unit %s' % plabel)
        t_base = _world_copy(base_comp, base_comp)
        t_cap = _world_copy(cap_comp, cap_comp)

        log('Pod Garmin %s: Base Z=[%.2f..%.2f], Puck Z=[%.2f..%.2f], Cap Z=[%.2f..%.2f]'
            % (plabel,
               t_base.boundingBox.minPoint.z / MM, t_base.boundingBox.maxPoint.z / MM,
               t_puck.boundingBox.minPoint.z / MM, t_puck.boundingBox.maxPoint.z / MM,
               t_cap.boundingBox.minPoint.z / MM, t_cap.boundingBox.maxPoint.z / MM))

        sweep_log = []
        for deg in (0, 5, 10, 20, 35, 48):
            dz = pitch * (deg / 360.0)
            tc = _helical_copy(t_cap, px, 0.0, deg, dz)
            sweep_log.append('%ddeg(+%.2fmm):%.4f' % (deg, dz, _intersect_vol(t_base, tc)))
        log('Pod Garmin %s helical CCW unlock: %s' % (plabel, ', '.join(sweep_log)))

        tc_cw = _helical_copy(t_cap, px, 0.0, -5.0, 0.0)
        log('Pod Garmin %s CW hard-stop (-5 deg): %.4f mm3' % (plabel, _intersect_vol(t_base, tc_cw)))

        tc_pull = _helical_copy(t_cap, px, 0.0, 0.0, 1.5)
        log('Pod Garmin %s locked pull-up (0 deg, +1.5 mm Z): %.4f mm3' % (plabel, _intersect_vol(t_base, tc_pull)))

        dz_open = pitch * (48.0 / 360.0)
        lift_log = []
        for dz_extra in (1.0, 3.0, 6.0, 12.0):
            tcl = _helical_copy(t_cap, px, 0.0, 48.0, dz_open + dz_extra)
            tpl = _helical_copy(t_puck, px, 0.0, 48.0, dz_open + dz_extra)
            lift_log.append('+%.0fmm:(cap=%.4f,puck=%.4f)' % (dz_extra, _intersect_vol(t_base, tcl), _intersect_vol(t_base, tpl)))
        log('Pod Garmin %s wash-day lift-off @ 48 deg: %s' % (plabel, ', '.join(lift_log)))

    finish()
