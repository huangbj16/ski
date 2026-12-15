# Read-only: the overlap volume of every pair of visible solid bodies.
# It intersects temporary copies instead of using Fusion's own interference check,
# which missed parts nested inside sub-assemblies.
#
#   python run.py steps/check_overlaps.py [--set min=0.001]
#
# min is the smallest overlap to report, in mm3. A volume of -1 means the intersection failed: look at that pair.
tbm = adsk.fusion.TemporaryBRepManager.get()


def world_copy(occ, b):
    """Temporary copy of a body in model coordinates (applies the occurrence's position)."""
    t = tbm.copy(b)
    if occ is not None:
        tbm.transform(t, occ.transform2 if hasattr(occ, 'transform2') else occ.transform)
    return t


def run(_context: str):
    threshold = float(ARGS.get('min', 0.001))
    pool = [(label, world_copy(occ, b)) for label, occ, b in visible_solids()]
    log('visible solid bodies:', len(pool))
    hits = []
    for i, (la, ta) in enumerate(pool):
        bba = ta.boundingBox
        for lb, tb in pool[i + 1:]:
            if not bba.intersects(tb.boundingBox):
                continue
            a2 = tbm.copy(ta)
            try:
                tbm.booleanOperation(a2, tbm.copy(tb), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                v = a2.volume * 1000.0 if a2 else 0.0
            except Exception:
                v = -1.0
            if v > threshold or v < 0:
                hits.append((v, la, lb))
    hits.sort(reverse=True)
    log('overlaps found:', len(hits))
    for v, a, b in hits:
        log('%10.3f mm3  %s  <->  %s' % (v, a, b))
    finish()
