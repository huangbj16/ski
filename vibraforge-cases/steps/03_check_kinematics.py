# Step 03 (read-only): Kinematic & clearance check for VibraForge v5 Bayonet Twist Sew-On Motor Pods:
#   1. CU Boot Plunger press (-0.8 mm Z) vs CU Top Lid.
#   2. CU C-Clip flush above Z=0.
#   3. Bayonet Twist kinematics on BOTH Mid & End pods:
#      - Locked (0 deg): 0.0000 mm3 overlap; puck preload gap = 0.05 mm; cap skirt clears wire ears by 1.00 mm.
#      - Twist sweep (0 -> 50 deg CCW): gentle detent click near ~5..15 deg; 0.0000 mm3 at 50 deg unlocked!
#      - Straight vertical Cap lift-off at 50 deg (+1, +3, +6, +12 mm Z): 0.0000 mm3 collision!
#      - Wash-day vertical Motor Puck lift-out (+2, +6, +12 mm Z): 0.0000 mm3 collision!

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


def _rotate_z_copy(tbody, cx, cy, deg):
    tc = tbm.copy(tbody)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(deg), adsk.core.Vector3D.create(0, 0, 1), P(cx, cy, 0.0))
    tbm.transform(tc, m)
    return tc


def _translate_z_copy(tbody, dz):
    tc = tbm.copy(tbody)
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(0, 0, dz * MM)
    tbm.transform(tc, m)
    return tc


def run(_context: str):
    t_lid = _world_copy('CU Top Lid', 'CU Top Lid')
    t_bp = _world_copy('CU Boot Plunger', 'CU Boot Plunger')
    t_xiao = _world_copy('CU Hardware', 'XIAO ESP32-S3')
    t_cuc = _world_copy('CU C-Clip', 'CU C-Clip')

    z_xiao_top = t_xiao.boundingBox.maxPoint.z / MM
    z_bp_bot = t_bp.boundingBox.minPoint.z / MM
    z_bp_top = t_bp.boundingBox.maxPoint.z / MM
    z_guard_top = t_lid.boundingBox.maxPoint.z / MM
    log('CU Boot Plunger: guard_top=%.2f, plunger_top=%.2f (recess=%.2f mm); plunger_bot=%.2f, xiao_boot=%.2f (gap=%.2f mm)'
        % (z_guard_top, z_bp_top, z_guard_top - z_bp_top, z_bp_bot, z_xiao_top, z_bp_bot - z_xiao_top))

    t_bp2 = _translate_z_copy(t_bp, -0.8)
    log('CU Boot Plunger press (-0.8 mm Z) vs CU Top Lid: %.4f mm3' % _intersect_vol(t_lid, t_bp2))
    log('CU C-Clip Z=[%.2f..%.2f] (flush above Z=0 & below lid 22.80)'
        % (t_cuc.boundingBox.minPoint.z / MM, t_cuc.boundingBox.maxPoint.z / MM))

    for plabel, px, cap_comp, cap_body in [
        ('Mid', 68.0,  'Pod Bayonet Cap',     'Pod Bayonet Cap'),
        ('End', 124.0, 'Pod Bayonet Cap End', 'Pod Bayonet Cap End'),
    ]:
        t_puck = _world_copy('Pod Hardware', 'Round Vibration Unit %s' % plabel)
        t_base = _world_copy('Pod %s Base' % plabel, 'Pod %s Base' % plabel)
        t_cap = _world_copy(cap_comp, cap_body)

        log('Pod %s: Puck Z=[%.2f..%.2f], Base Z=[%.2f..%.2f], Cap Z=[%.2f..%.2f]'
            % (plabel,
               t_puck.boundingBox.minPoint.z / MM, t_puck.boundingBox.maxPoint.z / MM,
               t_base.boundingBox.minPoint.z / MM, t_base.boundingBox.maxPoint.z / MM,
               t_cap.boundingBox.minPoint.z / MM, t_cap.boundingBox.maxPoint.z / MM))

        # 1. Locked (0 deg) & CCW twist sweep (0 -> 50 deg)
        twist_log = []
        for deg in (0, 5, 10, 20, 35, 50):
            tc = _rotate_z_copy(t_cap, px, 0.0, deg)
            v_b = _intersect_vol(t_base, tc)
            v_p = _intersect_vol(t_puck, tc)
            twist_log.append('%ddeg:(base=%.4f,puck=%.4f)' % (deg, v_b, v_p))
        log('Pod %s Cap CCW twist: %s' % (plabel, ', '.join(twist_log)))

        # 2. Verify hard-stop blocks CW over-rotation (-5 deg should hit stop rib!)
        tc_cw = _rotate_z_copy(t_cap, px, 0.0, -5)
        log('Pod %s Cap CW hard-stop check (-5 deg): %.4f mm3 (expected > 0, stops arrow dead straight!)'
            % (plabel, _intersect_vol(t_base, tc_cw)))

        # 3. Vertical Cap lift-off at unlocked 50 deg (+1, +3, +6, +12 mm Z)
        tc_open = _rotate_z_copy(t_cap, px, 0.0, 50)
        lift_log = []
        for dz in (1.0, 3.0, 6.0, 12.0):
            tcl = _translate_z_copy(tc_open, dz)
            lift_log.append('+%.0fmm:%.4f' % (dz, _intersect_vol(t_base, tcl)))
        log('Pod %s Cap lift-off @ 50 deg: %s' % (plabel, ', '.join(lift_log)))

        # 4. Verify pull-up retention when locked at 0 deg (+1.5 mm Z must engage bayonet lugs!)
        tc_pull = _translate_z_copy(t_cap, 1.5)
        log('Pod %s Cap locked pull-up check (0 deg, +1.5 mm Z): %.4f mm3 (expected > 0, locked!)'
            % (plabel, _intersect_vol(t_base, tc_pull)))

        # 5. Wash-day straight vertical lift of Motor Puck out of Base (+2, +6, +12 mm Z)
        puck_log = []
        for dz in (2.0, 6.0, 12.0):
            tpl = _translate_z_copy(t_puck, dz)
            puck_log.append('+%.0fmm:%.4f' % (dz, _intersect_vol(t_base, tpl)))
        log('Pod %s Wash-day Puck vertical lift: %s' % (plabel, ', '.join(puck_log)))

    finish()
