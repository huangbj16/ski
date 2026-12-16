# Step 08 (read-only): Export all 12 printable bodies to stl/ as high-refinement binary STL files
# pre-oriented flat on the build plate (min_z = 0, centered in X/Y) for slicing in Bambu Studio / PrusaSlicer.
# Excludes Hardware stand-ins. ALL 12 parts print with Supports: None!
#
# Print orientations applied (proper right-handed rotations det = +1, preserving outward triangle normals):
#   - Front Shell & Back Shell: upright bottom-up on Z = -60.0 mm flat base -> identity (x, y, z)
#   - Hand Guard (v17 removable ski-pole D-guard + split-fork snap tenons): coplanar s = -5.80 mm side
#     laid 100% flat on Z = 0 (+g_n pointing +Z up, +g_u along +X, -Z_world along +Y; det = +1!)
#   - Joystick Cap (v17 zero-support pyramid + bayonet flats): CUP-FACE DOWN (Y=-29.5 -> Z=0) -> +90 deg X (x, -z, y)
#   - Joystick Retaining Clip (v17 unbroken Ø 27.4 x 1.6 mm flat glide plate + tail): flat DOWN -> +90 deg X (x, -z, y)
#   - Joystick Cap Wide Crown (Option 2 open-center snap-on): flat underside DOWN (Y=-26.2 -> Z=0) -> -90 deg X (x, z, -y)
#   - Upper/Lower Button Plungers: flat inner flange DOWN (Y=+15.2 -> Z=0, paddle +Z) -> +90 deg X (x, -z, y)
#   - Front M5 Button Flush & Protruding: flat inner flange DOWN (Y=-16.6 -> Z=0, tip +Z) -> -90 deg X (x, z, -y)
#   - Side Power Button (-X): flat outer push tip DOWN (X=-19.0 -> Z=0, nose +Z) -> (-z, y, x)
#   - Side Program Button (+X): flat outer push tip DOWN (X=+19.0 -> Z=0, nose +Z) -> (z, y, -x)

import struct

_G_CA = math.cos(math.radians(25.0))
_G_SA = math.sin(math.radians(25.0))


def _rot_identity(v):
    return v


def _rot_hand_guard_flat(v):
    # e1 = (cos25, -sin25, 0), e2 = (0, 0, -1), e3 = (sin25, cos25, 0) -> det = +1.000000
    return (
        v[0] * _G_CA - v[1] * _G_SA,
        -v[2],
        v[0] * _G_SA + v[1] * _G_CA,
    )


def _rot_x_plus90(v):
    return (v[0], -v[2], v[1])


def _rot_x_minus90(v):
    return (v[0], v[2], -v[1])


def _rot_neg_x_down(v):
    return (-v[2], v[1], v[0])


def _rot_pos_x_down(v):
    return (v[2], v[1], -v[0])


PRINTABLE = [
    ('Front Shell', 'Front Shell', 'front_shell.stl', _rot_identity),
    ('Back Shell', 'Back Shell', 'back_shell.stl', _rot_identity),
    ('Hand Guard', 'Hand Guard', 'hand_guard.stl', _rot_hand_guard_flat),
    ('Joystick Cap', 'Joystick Cap', 'joystick_cap.stl', _rot_x_plus90),
    ('Joystick Retaining Clip', 'Joystick Retaining Clip', 'joystick_retaining_clip.stl', _rot_x_plus90),
    ('Joystick Cap Wide Crown', 'Joystick Cap Wide Crown', 'joystick_cap_wide_crown.stl', _rot_x_minus90),
    ('Upper Button Plunger', 'Upper Button Plunger', 'upper_button_plunger.stl', _rot_x_plus90),
    ('Lower Button Plunger', 'Lower Button Plunger', 'lower_button_plunger.stl', _rot_x_plus90),
    ('Front M5 Button Flush', 'Front M5 Button Flush', 'front_m5_button_flush.stl', _rot_x_minus90),
    ('Front M5 Button Protruding', 'Front M5 Button Protruding', 'front_m5_button_protruding.stl', _rot_x_minus90),
    ('Side Power Button', 'Side Power Button', 'side_power_button.stl', _rot_neg_x_down),
    ('Side Program Button', 'Side Program Button', 'side_program_button.stl', _rot_pos_x_down),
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
