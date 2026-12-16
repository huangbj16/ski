# Step 20 (read-only): Export all 5 updated v11 zero-support Control Unit STLs to vibraforge-cases/stl/
# (keeps all Motor Pod STLs untouched!):
#   - cu_bottom_shell.stl  (right-side-up flat on Z=0, open straight USB-C exit + -Y antenna coax slot!)
#   - cu_top_lid.stl       (UPSIDE-DOWN dead-flat on Z=0, zero supports, BOOT at real (-9.35, -0.65)!)
#   - cu_boot_plunger.stl  (UPSIDE-DOWN flat on Z=0, zero supports!)
#   - cu_port_plug.stl     (flat on Z=0)
#   - cu_c_clip.stl        (FLAT ON ITS SIDE for continuous XY fibers!)

import struct


def _rot_identity(v):
    return v


def _rot_x_180(v):
    return (v[0], -v[1], -v[2])


def _rot_y_plus90(v):
    return (v[2], v[1], -v[0])


PRINTABLE = [
    ('CU Bottom Shell', 'CU Bottom Shell', 'cu_bottom_shell.stl', _rot_identity),
    ('CU Top Lid',      'CU Top Lid',      'cu_top_lid.stl',      _rot_x_180),
    ('CU Boot Plunger', 'CU Boot Plunger', 'cu_boot_plunger.stl', _rot_x_180),
    ('CU Port Plug',    'CU Port Plug',    'cu_port_plug.stl',    _rot_identity),
    ('CU C-Clip',       'CU C-Clip',       'cu_c_clip.stl',       _rot_y_plus90),
]


def _reorient_binary_stl(path, rot_fn):
    with open(path, 'rb') as f:
        header = f.read(80)
        count_bytes = f.read(4)
        count = struct.unpack('<I', count_bytes)[0]
        tris = []
        mins = [1e9, 1e9, 1e9]
        maxs = [-1e9, -1e9, -1e9]
        for _ in range(count):
            data = struct.unpack('<12fH', f.read(50))
            n = rot_fn(data[0:3])
            v1 = rot_fn(data[3:6])
            v2 = rot_fn(data[6:9])
            v3 = rot_fn(data[9:12])
            attr = data[12]
            for v in (v1, v2, v3):
                for i in range(3):
                    if v[i] < mins[i]:
                        mins[i] = v[i]
                    if v[i] > maxs[i]:
                        maxs[i] = v[i]
            tris.append((n, v1, v2, v3, attr))

    dx = -(mins[0] + maxs[0]) / 2.0
    dy = -(mins[1] + maxs[1]) / 2.0
    dz = -mins[2]
    with open(path, 'wb') as f:
        f.write(header)
        f.write(count_bytes)
        for n, v1, v2, v3, attr in tris:
            f.write(struct.pack(
                '<12fH',
                n[0], n[1], n[2],
                v1[0] + dx, v1[1] + dy, v1[2] + dz,
                v2[0] + dx, v2[1] + dy, v2[2] + dz,
                v3[0] + dx, v3[1] + dy, v3[2] + dz,
                attr,
            ))
    return (round(maxs[0] - mins[0], 2), round(maxs[1] - mins[1], 2), round(maxs[2] - mins[2], 2)), count


def run(_context: str):
    folder = out_dir('stl')
    em = design.exportManager
    for cname, bname, fname, rot_fn in PRINTABLE:
        b = body(cname, bname)
        path = os.path.join(folder, fname)
        opts = em.createSTLExportOptions(b, path)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        ok = em.execute(opts)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        dims, tris = _reorient_binary_stl(path, rot_fn) if ok and size > 84 else ((0, 0, 0), 0)
        log('stl:', fname, 'ok=', ok, 'tris=', tris, 'size_mm=', dims, 'bytes=', size, path)
    finish()
