# Step 19 (read-only): Kinematics & clearance check for v11 Control Unit fixes:
#   - Verifies 0.0000 mm3 collision on CU Boot Plunger press (-0.8 mm Z) vs CU Top Lid AND vs XIAO USB-C!
#   - Verifies BOOT plunger tip lands dead-center on XIAO B switch (-9.35, -0.65) and hits dome at -0.8 mm press!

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
    t_bot = _world_copy('CU Bottom Shell', 'CU Bottom Shell')
    t_bp = _world_copy('CU Boot Plunger', 'CU Boot Plunger')
    t_xiao = _world_copy('CU Hardware', 'XIAO ESP32-S3')
    t_cuc = _world_copy('CU C-Clip', 'CU C-Clip')

    bb_bp = t_bp.boundingBox
    cx = (bb_bp.minPoint.x + bb_bp.maxPoint.x) / (2 * MM)
    cy = (bb_bp.minPoint.y + bb_bp.maxPoint.y) / (2 * MM)
    log('CU Boot Plunger center=(%.2f, %.2f), Z=[%.2f..%.2f]'
        % (cx, cy, bb_bp.minPoint.z / MM, bb_bp.maxPoint.z / MM))
    log('CU C-Clip Z=[%.2f..%.2f]' % (t_cuc.boundingBox.minPoint.z / MM, t_cuc.boundingBox.maxPoint.z / MM))

    # Press -0.35 mm (just before B dome contact): must be 0.0000 vs lid AND 0.0000 vs XIAO!
    for dz in (-0.35, -0.80):
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(0, 0, dz * MM)
        tp = tbm.copy(t_bp)
        tbm.transform(tp, m)
        log('BOOT press (%.2f mm Z): vs Lid=%.4f mm3, vs Bot=%.4f mm3, vs XIAO=%.4f mm3'
            % (dz, _intersect_vol(t_lid, tp), _intersect_vol(t_bot, tp), _intersect_vol(t_xiao, tp)))

    finish()
