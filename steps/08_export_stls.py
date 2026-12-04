# Step 08 (read-only): Export all 5 printable bodies to stl/ as high-refinement STL files
# for slicing in Bambu Studio / PrusaSlicer. Excludes Hardware stand-ins.


PRINTABLE = [
    ('Front Shell', 'Front Shell', 'front_shell.stl'),
    ('Back Shell', 'Back Shell', 'back_shell.stl'),
    ('Joystick Cap', 'Joystick Cap', 'joystick_cap.stl'),
    ('Upper Button Plunger', 'Upper Button Plunger', 'upper_button_plunger.stl'),
    ('Lower Button Plunger', 'Lower Button Plunger', 'lower_button_plunger.stl'),
]


def run(_context: str):
    folder = out_dir('stl')
    em = design.exportManager
    for cname, bname, fname in PRINTABLE:
        b = body(cname, bname)
        path = os.path.join(folder, fname)
        opts = em.createSTLExportOptions(b, path)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        ok = em.execute(opts)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        log('stl:', fname, 'ok=', ok, 'bytes=', size, path)
    finish()
