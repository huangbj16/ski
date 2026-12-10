# Read-only: what is open, whether the timeline is healthy, and every solid body with its volume and size.
# Run this at the start of a session and compare the volumes with the latest CHANGELOG.md row.
#
#   python run.py steps/list_design.py
def run(_context: str):
    log('document:', app.activeDocument.name, '| saved:', app.activeDocument.isSaved)
    log('timeline:', timeline_summary())
    tl = timeline()
    if tl is not None:
        healthy = adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState
        bad = []
        for it in timeline_items():
            if it.healthState != healthy:
                try:
                    idx = it.index
                except Exception:
                    idx = -1
                bad.append((idx, it.name, it.errorOrWarningMessage))
        log('unhealthy items (groups looked inside):', len(bad))
        for row in bad:
            log('  unhealthy', row)
        log('timeline groups:', [g.name for g in tl.timelineGroups])
    log('user parameters:', design.userParameters.count)
    log('components:', design.allComponents.count)
    for c in design.allComponents:
        for b in c.bRepBodies:
            log('  %-30s %-20s %12.2f mm3  bbox %s%s' % (
                c.name, b.name, volume_mm3(b), bbox_mm(b), '' if b.isLightBulbOn else '  (hidden)'))
    finish()
