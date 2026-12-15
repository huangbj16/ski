# Step 09: Export a single combined assembled STL (5 case parts, excluding Hardware stand-ins)
# and a universal STEP file into stl/ for easy sharing and 3D viewing with teammates.


def run(_context: str):
    need_write('Temporarily hides Hardware stand-ins during assembled STL export and restores them')
    folder = out_dir('stl')
    em = design.exportManager

    # Export full STEP (includes Hardware stand-ins for CAD teammates)
    step_path = os.path.join(folder, 'ski_controller_v5_assembled.step')
    ok_step = em.execute(em.createSTEPExportOptions(step_path, root))
    log('step:', ok_step, os.path.getsize(step_path) if os.path.exists(step_path) else 0, step_path)

    # Temporarily hide Hardware component so the assembled STL contains only the 5 printable case parts
    hw_occs = list(root.allOccurrencesByComponent(comp('Hardware')))
    saved_vis = [(o, o.isLightBulbOn) for o in hw_occs]
    try:
        for o in hw_occs:
            o.isLightBulbOn = False
        adsk.doEvents()
        stl_path = os.path.join(folder, 'ski_controller_v5_assembled.stl')
        opts = em.createSTLExportOptions(root, stl_path)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        ok_stl = em.execute(opts)
        log('assembled stl:', ok_stl, os.path.getsize(stl_path) if os.path.exists(stl_path) else 0, stl_path)
    finally:
        for o, was in saved_vis:
            o.isLightBulbOn = was
        adsk.doEvents()
    finish()
