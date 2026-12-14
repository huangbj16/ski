# Step 07: Add top screw-entry bore (6.2 mm dia, Z = 56..86) and bottom side-entry
# M3 locknut pocket (Z = 0..10) along the flush hinge axis (X = -20.0, Y = 0.0) so the
# M3 x 55 mm stainless socket-head screw and M3 nylon locknut assemble cleanly and stay
# completely recessed inside the handle contour.
# Undo: suppress timeline group '07 hinge access' or open versions/case_v04_flush_hinge.f3d.


def _rect_xy(x0, x1, y0, y1, z=0.0):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def run(_context: str):
    need_write('Step 07 cuts hinge pin entry bore and locknut pocket')
    start = timeline().count

    before_vols = {label: round(volume_mm3(b), 2) for label, _o, b in visible_solids()}

    with StepGuard('07 hinge access'):
        hinge_cx = -20.0
        entry_d = 6.2     # clears 5.5 mm M3 socket head cap screw
        nut_d = 7.0       # clears 5.5 mm A/F (6.35 mm across corners) M3 nylon locknut

        for cname in ['Front Shell', 'Back Shell']:
            c = comp(cname)
            b = body(cname, cname)

            # 1. Top screw-entry bore: Z = 56.0 upward to 86.0 (exits smooth upper-left shoulder)
            pl_top = offset_plane(c, c.xYConstructionPlane, '56 mm', name='pl hinge entry top')
            sk = c.sketches.add(pl_top)
            sk.name = 'sk hinge entry bore'
            add_circle(sk, (hinge_cx, 0.0, 56.0), entry_d)
            extrude(c, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '30 mm', (0, 0, 1), participants=[b], name='hinge entry bore')
            sk.isLightBulbOn = False

            # 2. Bottom locknut pocket: Z = 0.0..10.0, cylindrical bore + -X side entry slot
            pl_nut = offset_plane(c, c.xYConstructionPlane, '0 mm', name='pl hinge nut pocket')
            sk_nc = c.sketches.add(pl_nut)
            sk_nc.name = 'sk hinge nut bore'
            add_circle(sk_nc, (hinge_cx, 0.0, 0.0), nut_d)
            extrude(c, profile_by_area(sk_nc), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '10 mm', (0, 0, 1), participants=[b], name='hinge nut bore')
            sk_nc.isLightBulbOn = False

            sk_ns = c.sketches.add(pl_nut)
            sk_ns.name = 'sk hinge nut slot'
            add_poly(sk_ns, _rect_xy(-26.0, hinge_cx, -nut_d / 2.0, nut_d / 2.0, 0.0))
            extrude(c, profile_by_area(sk_ns), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '10 mm', (0, 0, 1), participants=[b], name='hinge nut side slot')
            sk_ns.isLightBulbOn = False

        design.activateRootComponent()

    group_since(start, '07 hinge access')
    for label, _o, b in visible_solids():
        v_after = round(volume_mm3(b), 2)
        v_before = before_vols.get(label, 0.0)
        log('%-45s before=%9.2f after=%9.2f delta=%+8.2f' % (label, v_before, v_after, v_after - v_before))
