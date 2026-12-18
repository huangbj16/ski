# Step 26 (temporary scratch slice -> cleans up after itself):
# Exports a fast 16.0 mm tall (Z = -60.0..-44.0 mm) 2-piece bottom-hinge screw-insertion & USB-C cord-release
# test coupon directly from the active v19 Front Shell and Back Shell:
#   - stl/test_bottom_hinge_front.stl
#   - stl/test_bottom_hinge_back.stl
# Both print flat on Z = 0 with Supports: None in ~15 minutes!

import struct


def _ground_binary_stl(path):
    with open(path, 'rb') as f:
        header = f.read(80)
        count_bytes = f.read(4)
        count = struct.unpack('<I', count_bytes)[0]
        tris = []
        mins = [1e9, 1e9, 1e9]
        maxs = [-1e9, -1e9, -1e9]
        for _ in range(count):
            data = struct.unpack('<12fH', f.read(50))
            n = data[0:3]
            v1, v2, v3 = data[3:6], data[6:9], data[9:12]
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
    z0, z1 = -60.0, -44.0
    folder = out_dir('stl')
    tbm = adsk.fusion.TemporaryBRepManager.get()
    em = design.exportManager
    tl = timeline()

    for idx in range(tl.count - 1, -1, -1):
        it = tl.item(idx)
        if it.isGroup and it.name == '_temp_bottom_hinge_coupon':
            it.deleteMe(True)
            log('removed leftover _temp_bottom_hinge_coupon group')

    box_center = P(2.0, -4.0, (z0 + z1) / 2.0)
    obb = adsk.core.OrientedBoundingBox3D.create(
        box_center,
        adsk.core.Vector3D.create(1, 0, 0),
        adsk.core.Vector3D.create(0, 1, 0),
        70.0 * MM, 90.0 * MM, (z1 - z0) * MM,
    )
    slab = tbm.createBox(obb)

    start = tl.count
    temp_comps = []
    with StepGuard('26 temp bottom hinge coupon export'):
        for cname, bname, tcomp_name, fname in [
            ('Front Shell', 'Front Shell', '_TempBtmHingeFront', 'test_bottom_hinge_front.stl'),
            ('Back Shell',  'Back Shell',  '_TempBtmHingeBack',  'test_bottom_hinge_back.stl'),
        ]:
            src = body(cname, bname)
            occ = occ_of(src.parentComponent)
            tb = tbm.copy(src)
            if occ is not None:
                tbm.transform(tb, occ.transform2 if hasattr(occ, 'transform2') else occ.transform)
            tbm.booleanOperation(tb, tbm.copy(slab), adsk.fusion.BooleanTypes.IntersectionBooleanType)

            occ_t = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            ct = occ_t.component
            ct.name = tcomp_name
            bf = ct.features.baseFeatures.add()
            bf.startEdit()
            ct.bRepBodies.add(tb, bf)
            bf.finishEdit()
            temp_comps.append((ct, fname))

        design.activateRootComponent()

    g = group_since(start, '_temp_bottom_hinge_coupon')
    adsk.doEvents()
    for ct, fname in temp_comps:
        real_b = ct.bRepBodies.item(0)
        path = os.path.join(folder, fname)
        opts = em.createSTLExportOptions(real_b, path)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        ok = em.execute(opts)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        dims, tris = _ground_binary_stl(path) if ok and size > 84 else ((0, 0, 0), 0)
        log('coupon stl:', fname, 'ok=', ok, 'vol_mm3=', round(real_b.volume * 1000.0, 1),
            'tris=', tris, 'size_mm=', dims, 'bytes=', size, path)

    if g is not None:
        g.deleteMe(True)
    log('cleaned up temp bottom hinge coupon; timeline count =', tl.count)
    finish()
