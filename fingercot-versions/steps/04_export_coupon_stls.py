# Step 04 (read-only): Export all 9 printable waterproof coupon bodies to fingercot-versions/stl/
# as high-refinement binary STL files, pre-oriented flat on the build plate (min_z = 0, centered in X/Y)
# for direct slicing in Bambu Studio / PrusaSlicer (100% PETG, zero supports).
#
# Print orientations (all proper right-handed rotations, det = +1):
#   - C1 Joystick Block      : identity (Z=0 flat bottom on bed; U-groove & M30x2 thread facing +Z)
#   - C1 Keyed Bead Washer   : 180 deg X (flat top on bed; rounded clamping bead facing +Z)
#   - C1 Threaded Bezel Nut  : 180 deg X (Ø 34 flat grip flange on bed; M30x2 thread & 45 deg bevel facing +Z)
#   - C2 Button Plate        : identity (Z=0 flat bottom on bed; U-groove facing +Z)
#   - C2 Bead Bezel          : 180 deg X (flat snag-free top on bed; rounded clamping bead facing +Z)
#   - C3 Flat Lid            : identity (upright on Z=0 flat base; vertical mating face matches v2 Back Shell)
#   - C3 Groove 1.65/1.72/1.78: identity (upright on Z=0 flat base; vertical O-ring groove matches v2 Front Shell)

import struct


def _rot_identity(v):
    return v


def _rot_x_180(v):
    return (v[0], -v[1], -v[2])


PRINTABLE = [
    ('C1 Joystick Block',     'C1 Joystick Block',     'c1_joystick_block.stl',     _rot_identity),
    ('C1 Keyed Bead Washer',  'C1 Keyed Bead Washer',  'c1_keyed_bead_washer.stl',  _rot_x_180),
    ('C1 Threaded Bezel Nut', 'C1 Threaded Bezel Nut', 'c1_threaded_bezel_nut.stl', _rot_x_180),
    ('C2 Button Plate',       'C2 Button Plate',       'c2_button_plate.stl',       _rot_identity),
    ('C2 Bead Bezel',         'C2 Bead Bezel',         'c2_bead_bezel.stl',         _rot_x_180),
    ('C3 Flat Lid',           'C3 Flat Lid',           'c3_flat_lid.stl',           _rot_identity),
    ('C3 Groove 1.65',        'C3 Groove 1.65',        'c3_groove_1.65.stl',        _rot_identity),
    ('C3 Groove 1.72',        'C3 Groove 1.72',        'c3_groove_1.72.stl',        _rot_identity),
    ('C3 Groove 1.78',        'C3 Groove 1.78',        'c3_groove_1.78.stl',        _rot_identity),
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
        log('stl: %-26s ok=%s tris=%6d size_mm=%-22s bytes=%d' % (fname, ok, tris, str(dims), size))
    finish()
