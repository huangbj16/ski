# Step 05: put the real VCA unit (VibraForge Enclosure.stl + Cap.stl + the ring with retaining lips, v2) into
# the design as reference meshes, one copy at each variant's origin, moved from the STL frame into the pod
# frame. The STLs are only read (from reference/, see reference/README.md).


def unit_matrix(px, py):
    """STL frame -> pod frame: X = x - 11, Y = z - 16, Z = (RING_FACE_Y - RING_PROUD) - y (cm in Fusion)."""
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(
        P(px - 11.0, py - 16.0, RING_FACE_Y - RING_PROUD),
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
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            for label, path in unit_stls():
                mbs =c.meshBodies.add(path, adsk.fusion.MeshUnits.MillimeterMeshUnit, bf)
                for i in range(mbs.count):
                    mbs.item(i).name = label
            bf.finishEdit()
            bf.name = '%s meshes' % name
            m = occ.transform2
            log('%s: %d meshes, origin (%.2f, %.2f, %.2f) mm' % (name, c.meshBodies.count, m.translation.x / MM,
                                                                 m.translation.y / MM, m.translation.z / MM))
    group_since(start, 'VCA unit reference')
