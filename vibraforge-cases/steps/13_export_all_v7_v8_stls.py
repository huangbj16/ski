# Step 13: Export ALL 11 fresh v7/v8 VibraForge zero-support PETG STLs into vibraforge-cases/stl/:
#   From active v8 document:
#     - cu_bottom_shell.stl, cu_top_lid.stl, cu_boot_plunger.stl, cu_port_plug.stl, cu_c_clip.stl
#     - pod_screw_mid_base.stl, pod_screw_end_base.stl, pod_screw_cap.stl
#   From saved versions/vibraforge_v07_caliper_bayonet.f3d (imported to temp doc, closed without saving):
#     - pod_mid_base.stl, pod_end_base.stl, pod_bayonet_cap.stl

import struct


def _rot_identity(v):
    return v


def _rot_x_180(v):
    return (v[0], -v[1], -v[2])


def _rot_y_plus90(v):
    return (v[2], v[1], -v[0])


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


def _find_body(des, cname, bname):
    for c in des.allComponents:
        if c.name == cname:
            for b in c.bRepBodies:
                if b.name == bname:
                    return b
    raise RuntimeError('Body not found: %s / %s' % (cname, bname))


def _export_list(des, folder, items):
    em = des.exportManager
    for cname, bname, fname, rot_fn in items:
        b = _find_body(des, cname, bname)
        path = os.path.join(folder, fname)
        opts = em.createSTLExportOptions(b, path)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        ok = em.execute(opts)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        dims, tris = _reorient_binary_stl(path, rot_fn) if ok and size > 84 else ((0, 0, 0), 0)
        log('stl:', fname, 'ok=', ok, 'tris=', tris, 'size_mm=', dims, 'bytes=', size)


def run(_context: str):
    need_write('Opening v7 archive briefly to export Bayonet STLs without modifying active doc')
    folder = out_dir('stl')
    src_doc = app.activeDocument

    # 1. Export Control Unit (5) + Screw-In Pods (3) from active v8 design
    _export_list(design, folder, [
        ('CU Bottom Shell',    'CU Bottom Shell',    'cu_bottom_shell.stl',    _rot_identity),
        ('CU Top Lid',         'CU Top Lid',         'cu_top_lid.stl',         _rot_x_180),
        ('CU Boot Plunger',    'CU Boot Plunger',    'cu_boot_plunger.stl',    _rot_x_180),
        ('CU Port Plug',       'CU Port Plug',       'cu_port_plug.stl',       _rot_identity),
        ('CU C-Clip',          'CU C-Clip',          'cu_c_clip.stl',          _rot_y_plus90),
        ('Pod Screw Mid Base', 'Pod Screw Mid Base', 'pod_screw_mid_base.stl', _rot_identity),
        ('Pod Screw End Base', 'Pod Screw End Base', 'pod_screw_end_base.stl', _rot_identity),
        ('Pod Screw Cap',      'Pod Screw Cap',      'pod_screw_cap.stl',      _rot_x_180),
    ])

    # 2. Import saved v7 Bayonet archive into temp doc, export 3 Bayonet Pod STLs, close without saving
    v7_path = os.path.join(out_dir('versions'), 'vibraforge_v07_caliper_bayonet.f3d')
    opts = app.importManager.createFusionArchiveImportOptions(v7_path)
    tmp_doc = app.importManager.importToNewDocument(opts)
    try:
        d7 = adsk.fusion.Design.cast(tmp_doc.products.itemByProductType('DesignProductType'))
        _export_list(d7, folder, [
            ('Pod Mid Base',    'Pod Mid Base',    'pod_mid_base.stl',    _rot_identity),
            ('Pod End Base',    'Pod End Base',    'pod_end_base.stl',    _rot_identity),
            ('Pod Bayonet Cap', 'Pod Bayonet Cap', 'pod_bayonet_cap.stl', _rot_x_180),
        ])
    finally:
        try:
            tmp_doc.close(False)
        except Exception as exc:
            log('could not close temp v7 doc:', exc)
        try:
            src_doc.activate()
        except Exception as exc:
            log('could not reactivate src doc:', exc)

    finish()
