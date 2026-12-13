# Step 03 (read-only): Kinematic & clip-clearance check for VibraForge v3 zero-screw Ski Cases:
#   1. CU Boot Plunger press (-0.8 mm Z) vs CU Top Lid.
#   2. Verify CU C-Clip & Pod C-Clip sit flush ABOVE Z=0 (zero skier-side protrusion) and 0 overlaps!
#   3. Verify both Middle Pod and End Pod puck coupling (0.80 mm rigid floor -> 13.80 mm preload rim).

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


def run(_context: str):
    t_lid = _world_copy('CU Top Lid', 'CU Top Lid')
    t_bp = _world_copy('CU Boot Plunger', 'CU Boot Plunger')
    t_xiao = _world_copy('CU Hardware', 'XIAO ESP32-S3')
    t_cuc = _world_copy('CU C-Clip', 'CU C-Clip')
    t_pdc = _world_copy('Pod C-Clip', 'Pod C-Clip')
    t_sr = _world_copy('Pod Shirt Ring', 'Pod Shirt Ring')

    z_xiao_top = t_xiao.boundingBox.maxPoint.z / MM
    z_bp_bot = t_bp.boundingBox.minPoint.z / MM
    z_bp_top = t_bp.boundingBox.maxPoint.z / MM
    z_guard_top = t_lid.boundingBox.maxPoint.z / MM
    log('CU Boot Plunger: guard_top=%.2f, plunger_top=%.2f (recess=%.2f mm); plunger_bot=%.2f, xiao_boot=%.2f (gap=%.2f mm)'
        % (z_guard_top, z_bp_top, z_guard_top - z_bp_top, z_bp_bot, z_xiao_top, z_bp_bot - z_xiao_top))

    m_press = adsk.core.Matrix3D.create()
    m_press.translation = adsk.core.Vector3D.create(0, 0, -0.8 * MM)
    t_bp2 = tbm.copy(t_bp)
    tbm.transform(t_bp2, m_press)
    log('CU Boot Plunger press (-0.8 mm Z) vs CU Top Lid: %.4f mm3' % _intersect_vol(t_lid, t_bp2))

    log('CU C-Clip Z=[%.2f..%.2f] (flush above Z=0 & below lid 22.80)'
        % (t_cuc.boundingBox.minPoint.z / MM, t_cuc.boundingBox.maxPoint.z / MM))
    log('Pod C-Clip Z=[%.2f..%.2f] (flush above Z=0 & below ear 14.60)'
        % (t_pdc.boundingBox.minPoint.z / MM, t_pdc.boundingBox.maxPoint.z / MM))
    log('Pod Shirt Ring Z=[%.2f..%.2f], Y=[%.2f..%.2f] (clears lid strap tabs at Z=8.30 by %.2f mm)'
        % (t_sr.boundingBox.minPoint.z / MM, t_sr.boundingBox.maxPoint.z / MM,
           t_sr.boundingBox.minPoint.y / MM, t_sr.boundingBox.maxPoint.y / MM,
           8.30 - t_sr.boundingBox.maxPoint.z / MM))

    for plabel in ['Mid', 'End']:
        t_puck = _world_copy('Pod Hardware', 'Round Vibration Unit %s' % plabel)
        t_pbase = _world_copy('Pod %s Base' % plabel, 'Pod %s Base' % plabel)
        t_plid = _world_copy('Pod %s Lid' % plabel, 'Pod %s Lid' % plabel)
        log('Pod %s: Puck Z=[%.2f..%.2f], Base X=[%.2f..%.2f], Lid Z=[%.2f..%.2f]'
            % (plabel, t_puck.boundingBox.minPoint.z / MM, t_puck.boundingBox.maxPoint.z / MM,
               t_pbase.boundingBox.minPoint.x / MM, t_pbase.boundingBox.maxPoint.x / MM,
               t_plid.boundingBox.minPoint.z / MM, t_plid.boundingBox.maxPoint.z / MM))
    finish()
