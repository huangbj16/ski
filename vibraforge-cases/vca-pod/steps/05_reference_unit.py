# Step 05: put the real VCA unit (VibraForge Enclosure.stl + Cap.stl + the ring with retaining lips, v2) into
# the design as reference meshes, one copy at each variant's origin, moved from the STL frame into the pod
# frame. The STLs are only read (from reference/, see reference/README.md).
# v3: the back cap goes in a child component moved down BACK_PUSH (1.7), pushed into the enclosure as on the
# real unit (Cap.stl is exported 1.7 above its seat).


def unit_matrix(px, py, dz=0.0):
    """STL frame -> pod frame: X = x - 11, Y = z - 16, Z = (RING_FACE_Y - RING_PROUD) - y + dz (cm in Fusion)."""
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(
        P(px - 11.0, py - 16.0, RING_FACE_Y - RING_PROUD + dz),
        adsk.core.Vector3D.create(1, 0, 0),     # stl x -> pod X
        adsk.core.Vector3D.create(0, 0, -1),    # stl y -> pod -Z
        adsk.core.Vector3D.create(0, 1, 0),     # stl z -> pod Y
    )
    return m


def run(_context: str):
    need_write('Adding the reference unit')
    start = timeline().count
    with StepGuard('VCA unit reference meshes'):
        for variant, (px, py) in VARIANT_ORIGIN.items():
            name = 'VCA unit ref (%s)' % variant
            if any(c.name == name for c in design.allComponents):
                log('kept existing', name)
                continue
            occ = root.occurrences.addNewComponent(unit_matrix(px, py))
            c = occ.component
            c.name = name
            meshes = unit_stls()
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            for label, path, dz in meshes:
                if dz:
                    continue
                mbs = c.meshBodies.add(path, adsk.fusion.MeshUnits.MillimeterMeshUnit, bf)
                for i in range(mbs.count):
                    mbs.item(i).name = label
            bf.finishEdit()
            bf.name = '%s meshes' % name
            m = occ.transform2
            log('%s: %d meshes, origin (%.2f, %.2f, %.2f) mm' % (name, c.meshBodies.count, m.translation.x / MM,
                                                                 m.translation.y / MM, m.translation.z / MM))
            for label, path, dz in meshes:
                if not dz:
                    continue
                # child of the unit, moved along pod Z = the parent's STL -y axis
                t = adsk.core.Matrix3D.create()
                t.translation = adsk.core.Vector3D.create(0.0, -dz * MM, 0.0)
                sub = c.occurrences.addNewComponent(t)
                sc = sub.component
                sc.name = '%s %s' % (name, label)
                sbf = sc.features.baseFeatures.add()
                sbf.startEdit()
                mbs = sc.meshBodies.add(path, adsk.fusion.MeshUnits.MillimeterMeshUnit, sbf)
                for i in range(mbs.count):
                    mbs.item(i).name = label
                sbf.finishEdit()
                sbf.name = '%s meshes' % sc.name
                log('  %s: moved %.2f mm along pod Z' % (sc.name, dz))
    group_since(start, 'VCA unit reference')
