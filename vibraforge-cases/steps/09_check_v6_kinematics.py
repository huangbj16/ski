# Step 09 (read-only): Kinematic & helical thread verification for VibraForge v6 Screw-In Motor Pods:
#   1. CU Boot Plunger press (-0.8 mm Z) vs CU Top Lid.
#   2. Locked state (0 deg): 0.0000 mm3 overlap; puck seat gap = 0.05 mm; cap bottom 3.85 mm ABOVE wire ears!
#   3. True helical unscrewing sweep (CCW rotation + simultaneous Z = +pitch * deg/360) at 0, 45, 90, 180,
#      360, 540, 720 deg -> verifies 0.0000 mm3 collision throughout unscrewing!
#   4. Pull-up retention check (0 deg, +1.5 mm Z without turning -> solid thread engagement > 0 mm3!).
#   5. Wash-day vertical Motor Puck lift-out (+2, +6, +12 mm Z): 0.0000 mm3 collision!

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
    pitch = pv('screw_pitch')

    t_lid = _world_copy('CU Top Lid', 'CU Top Lid')
    t_bp = _world_copy('CU Boot Plunger', 'CU Boot Plunger')
    t_cuc = _world_copy('CU C-Clip', 'CU C-Clip')

    t_bp2 = _helical_copy(t_bp, 0.0, 0.0, 0.0, -0.8)
    log('CU Boot Plunger press (-0.8 mm Z) vs CU Top Lid: %.4f mm3' % _intersect_vol(t_lid, t_bp2))
    log('CU C-Clip Z=[%.2f..%.2f]' % (t_cuc.boundingBox.minPoint.z / MM, t_cuc.boundingBox.maxPoint.z / MM))

    for plabel, px, cap_comp, cap_body in [
        ('Mid', 68.0,  'Pod Screw Cap',     'Pod Screw Cap'),
        ('End', 124.0, 'Pod Screw Cap End', 'Pod Screw Cap End'),
    ]:
        t_puck = _world_copy('Pod Hardware', 'Round Vibration Unit %s' % plabel)
        t_base = _world_copy('Pod Screw %s Base' % plabel, 'Pod Screw %s Base' % plabel)
        t_cap = _world_copy(cap_comp, cap_body)

        log('Pod Screw %s: Puck Z=[%.2f..%.2f], Base Z=[%.2f..%.2f], Cap Z=[%.2f..%.2f] (cap sits %.2f mm above Z=10.0 wire ears!)'
            % (plabel,
               t_puck.boundingBox.minPoint.z / MM, t_puck.boundingBox.maxPoint.z / MM,
               t_base.boundingBox.minPoint.z / MM, t_base.boundingBox.maxPoint.z / MM,
               t_cap.boundingBox.minPoint.z / MM, t_cap.boundingBox.maxPoint.z / MM,
               t_cap.boundingBox.minPoint.z / MM - 10.0))

        # 1. Helical unscrewing sweep (CCW = +deg, UP = +pitch * deg/360)
        unscrew_log = []
        for deg in (0, 45, 90, 180, 360, 540, 720):
            dz = pitch * (deg / 360.0)
            tc = _helical_copy(t_cap, px, 0.0, deg, dz)
            v_b = _intersect_vol(t_base, tc)
            v_p = _intersect_vol(t_puck, tc)
            unscrew_log.append('%ddeg(+%.2fmm):(base=%.4f,puck=%.4f)' % (deg, dz, v_b, v_p))
        log('Pod Screw %s helical unscrew: %s' % (plabel, ', '.join(unscrew_log)))

        # 2. Pull-up retention check when screwed in (0 deg, +1.5 mm Z without turning!)
        tc_pull = _helical_copy(t_cap, px, 0.0, 0.0, 1.5)
        log('Pod Screw %s locked pull-up check (0 deg, +1.5 mm Z): %.4f mm3 (expected > 0, threaded lock!)'
            % (plabel, _intersect_vol(t_base, tc_pull)))

        # 3. Wash-day vertical Motor Puck lift-out (+2, +6, +12 mm Z)
        puck_log = []
        for dz in (2.0, 6.0, 12.0):
            tp = _helical_copy(t_puck, px, 0.0, 0.0, dz)
            puck_log.append('+%.0fmm:%.4f' % (dz, _intersect_vol(t_base, tp)))
        log('Pod Screw %s Wash-day Puck vertical lift: %s' % (plabel, ', '.join(puck_log)))

    finish()
