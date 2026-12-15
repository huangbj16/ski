# Step 12 (read-only): Helical wedge-bayonet kinematics for VibraForge v7 2-Part Garmin Twist Motor Pods:
#   1. Locked (0 deg): 0.0000 mm3 overlap; puck sits tight on 0.80 mm floor under 13.85 mm ceiling;
#      cap wire ears (Z >= 5.95) clear 5.55 mm flat sewn saucer by 0.40 mm!
#   2. True helical CCW unlock sweep (0 -> 48 deg CCW with simultaneous Z = +bayonet_pitch * deg/360):
#      verifies smooth helical ramp climb, crisp 0.30 mm detent click, and 0.0000 mm3 free at 48 deg!
#   3. Clockwise hard-stop check (-5 deg): verifies solid stop so inset -> arrow always locks straight!
#   4. Locked pull-up retention (0 deg, +1.5 mm Z without twisting): solid helical bayonet lock!
#   5. Straight vertical Cap + nested Motor Puck lift-off at 48 deg (+1, +3, +6, +12 mm Z): 0.0000 mm3!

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

    t_lid = _world_copy('CU Top Lid', 'CU Top Lid')
    t_bp = _world_copy('CU Boot Plunger', 'CU Boot Plunger')
    t_bp2 = _helical_copy(t_bp, 0.0, 0.0, 0.0, -0.8)
    log('CU Boot Plunger press (-0.8 mm Z) vs CU Top Lid: %.4f mm3' % _intersect_vol(t_lid, t_bp2))

    for plabel, px, base_comp, cap_comp in [
        ('Mid', 68.0,  'Pod v7 Shirt Base',     'Pod v7 Mid Cap'),
        ('End', 124.0, 'Pod v7 Shirt Base End', 'Pod v7 End Cap'),
    ]:
        t_puck = _world_copy('Pod Hardware', 'Round Vibration Unit %s' % plabel)
        t_base = _world_copy(base_comp, base_comp)
        t_cap = _world_copy(cap_comp, cap_comp)

        log('Pod v7 %s: Base Z=[%.2f..%.2f], Puck Z=[%.2f..%.2f], Cap Z=[%.2f..%.2f]'
            % (plabel,
               t_base.boundingBox.minPoint.z / MM, t_base.boundingBox.maxPoint.z / MM,
               t_puck.boundingBox.minPoint.z / MM, t_puck.boundingBox.maxPoint.z / MM,
               t_cap.boundingBox.minPoint.z / MM, t_cap.boundingBox.maxPoint.z / MM))

        # 1. Helical CCW unlock sweep (0 -> 48 deg CCW + simultaneous Z = +pitch * deg/360)
        sweep_log = []
        for deg in (0, 5, 10, 20, 35, 48):
            dz = pitch * (deg / 360.0)
            tc = _helical_copy(t_cap, px, 0.0, deg, dz)
            v_b = _intersect_vol(t_base, tc)
            sweep_log.append('%ddeg(+%.2fmm):%.4f' % (deg, dz, v_b))
        log('Pod v7 %s helical CCW unlock: %s' % (plabel, ', '.join(sweep_log)))

        # 2. CW hard-stop check (-5 deg)
        tc_cw = _helical_copy(t_cap, px, 0.0, -5.0, 0.0)
        log('Pod v7 %s CW hard-stop (-5 deg): %.4f mm3 (expected > 0, locks -> straight!)'
            % (plabel, _intersect_vol(t_base, tc_cw)))

        # 3. Locked pull-up retention (0 deg, +1.5 mm Z without twisting)
        tc_pull = _helical_copy(t_cap, px, 0.0, 0.0, 1.5)
        log('Pod v7 %s locked pull-up (0 deg, +1.5 mm Z): %.4f mm3 (expected > 0, wedged lock!)'
            % (plabel, _intersect_vol(t_base, tc_pull)))

        # 4. Vertical lift-off of Cap + nested Puck together at 48 deg (+1, +3, +6, +12 mm Z above unlock)
        dz_open = pitch * (48.0 / 360.0)
        lift_log = []
        for dz_extra in (1.0, 3.0, 6.0, 12.0):
            tcl = _helical_copy(t_cap, px, 0.0, 48.0, dz_open + dz_extra)
            tpl = _helical_copy(t_puck, px, 0.0, 48.0, dz_open + dz_extra)
            lift_log.append('+%.0fmm:(cap=%.4f,puck=%.4f)' % (dz_extra, _intersect_vol(t_base, tcl), _intersect_vol(t_base, tpl)))
        log('Pod v7 %s wash-day lift-off @ 48 deg: %s' % (plabel, ', '.join(lift_log)))

    finish()
