# Step 95 (read-only on the design): export print-ready STLs and an .f3d copy.
#   stl/vca_<variant>_base.stl  right side up (flange on the bed)
#   stl/vca_<variant>_cap.stl   upside down (flat top on the bed)
#   stl/vca_twist_coupon_base.stl, stl/vca_twist_coupon_cap_d0.10.stl ...  the step-25 test coupons, same way up
#   all centred in XY with min Z = 0. --set label=v2 adds _v2 to the STL names and writes versions/vca_pod_v2.f3d.
import struct


def exports():
    """(body name, file name, upside down)"""
    out = []
    for v in VARIANT_ORIGIN:
        base, cap = VARIANT_BODIES[v]
        out += [(base, 'vca_%s_base.stl' % v, False), (cap, 'vca_%s_cap.stl' % v, True)]
    out.append((CPN_BASE, 'vca_twist_coupon_base.stl', False))
    out += [(cpn_cap_name(d), 'vca_twist_coupon_cap_d%.2f.stl' % d, True) for d in CPN_DELTAS]
    return out


def flip_x180(v):
    return (v[0], -v[1], -v[2])


def place_on_bed(path, flip):
    with open(path, 'rb') as fh:
        data = fh.read()
    header, n = data[:80], struct.unpack('<I', data[80:84])[0]
    if len(data) != 84 + 50 * n:
        raise RuntimeError('%s is not a binary STL' % path)
    tris = []
    lo, hi = [1e9] * 3, [-1e9] * 3
    for i in range(n):
        rec = struct.unpack('<12fH', data[84 + 50 * i: 134 + 50 * i])
        vs = [rec[0:3], rec[3:6], rec[6:9], rec[9:12]]
        if flip:
            vs = [flip_x180(v) for v in vs]
        for v in vs[1:]:
            for k in range(3):
                lo[k] = min(lo[k], v[k])
                hi[k] = max(hi[k], v[k])
        tris.append((vs, rec[12]))
    d = (-(lo[0] + hi[0]) / 2.0, -(lo[1] + hi[1]) / 2.0, -lo[2])
    with open(path, 'wb') as fh:
        fh.write(header)
        fh.write(struct.pack('<I', n))
        for vs, attr in tris:
            out = list(vs[0])
            for v in vs[1:]:
                out += [v[0] + d[0], v[1] + d[1], v[2] + d[2]]
            fh.write(struct.pack('<12fH', *(out + [attr])))
    return [round(hi[k] - lo[k], 2) for k in range(3)], n


def run(_context: str):
    folder = out_dir('stl')
    em = design.exportManager
    for name, fname, flip in exports():
        try:
            b = body(name, name)
        except RuntimeError:
            log('skip %s (not built)' % name)
            continue
        if not b.isLightBulbOn:
            raise RuntimeError('%s is hidden; a hidden body exports nothing. Turn it on first.' % name)
        if ARGS.get('label'):
            fname = fname.replace('.stl', '_%s.stl' % safe_name(ARGS['label']))
        path = os.path.join(folder, fname)
        if os.path.exists(path):
            os.remove(path)
        opts = em.createSTLExportOptions(b, path)
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opts.isBinaryFormat = True
        em.execute(opts)
        if not os.path.exists(path):
            raise RuntimeError('STL export wrote nothing for %s' % name)
        size, n = place_on_bed(path, flip=flip)
        log('%-36s %6d triangles, %s mm, %s' % (fname, n, size, 'upside down' if flip else 'right side up'))
    label = ARGS.get('label')
    if label:
        vpath = os.path.join(out_dir('versions'), 'vca_pod_%s.f3d' % safe_name(label))
        if os.path.exists(vpath):
            raise RuntimeError('%s exists; pick another label' % vpath)
        em.execute(em.createFusionArchiveExportOptions(vpath))
        log('f3d copy: %s (%s)' % (vpath, 'ok' if os.path.exists(vpath) else 'MISSING'))
