# Step 13 (v9): Lower-profile sliding Joystick Cap (non-destructive, own timeline group).
# User confirmed M5StickC Joystick HAT is a SLIDING (not tilting) thumbstick:
#   - Shortens Joystick Cap from Y = -31.0 to Y = -27.5 mm (13.0 mm total height, ~5.5 mm past Front Shell)
#     cutting sideways lever-arm torque on the bare 3.0 mm shaft by ~25%.
#   - Widens stem nose from Ø 6.5 to Ø 7.5 mm at Y = -14.5 mm (1.6 mm PETG wall around Ø 4.30 mm D-socket)
#     while keeping 0.8 mm center-click clearance to the HAT face (Y = -13.7 mm).
#   - Pad underside starts at Y = -24.7 mm (1.88 mm clear of Front Shell peak Y = -22.82 mm), clearing
#     ±4.0 mm lateral slide in all directions simultaneously with +0.8 mm center-click.
#   - 100% support-free thumb-face down (0.8 mm x 45 deg bed chamfer, 1.0 mm dish, D-socket pointing +Z).
#
# Way back to v8: suppress timeline group '13 v9 sliding joystick cap' or open
# versions/case_v08_cradles_printability.f3d.


def _add_d_profile_xz(sketch, y_mm, z_center, dia, flat_width):
    r = dia / 2.0
    xf = flat_width - r
    dz = math.sqrt(max(0.0, r * r - xf * xf))
    p_top = sk_pt(sketch, (xf, y_mm, z_center + dz))
    p_mid = sk_pt(sketch, (-r, y_mm, z_center))
    p_bot = sk_pt(sketch, (xf, y_mm, z_center - dz))
    arc = sketch.sketchCurves.sketchArcs.addByThreePoints(p_top, p_mid, p_bot)
    sketch.sketchCurves.sketchLines.addByTwoPoints(arc.startSketchPoint, arc.endSketchPoint)
    return profile_by_area(sketch)


def _add_chamfer(component, edges, dist_expr, name):
    if not edges:
        log('WARNING: no edges matched for chamfer', name)
        return None
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    feats = component.features.chamferFeatures
    cin = feats.createInput2()
    cin.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col, vi(dist_expr), True)
    f = feats.add(cin)
    f.name = name
    log('chamfer %r: %d edges, d=%s' % (name, len(edges), dist_expr))
    return f


def _delete_group_by_name(group_name):
    tl = timeline()
    for i in range(tl.count - 1, -1, -1):
        item = tl.item(i)
        if item.isGroup and item.name == group_name:
            g = adsk.fusion.TimelineGroup.cast(item)
            g.deleteMe(True)
            log('deleted timeline group:', group_name)
            return True
    return False


def run(_context: str):
    need_write('Step 13 replaces Joystick Cap with lower-profile sliding cap (v9)')

    _delete_group_by_name('13 v9 sliding joystick cap')

    cjc = comp('Joystick Cap')
    old_cap = body('Joystick Cap', 'Joystick Cap')
    log('v8 Joystick Cap vol=', round(volume_mm3(old_cap), 2), 'bbox=', bbox_mm(old_cap))

    start = timeline().count

    with StepGuard('13 v9 sliding joystick cap'):
        z_joy = pv('stick_h') + pv('joy_center_z')   # 63.97 mm
        r_pad = pv('joy_cap_d') / 2.0                # 12.0 mm
        y_stem_tip = -14.5

        # Non-destructive parametric Remove of v8 Joystick Cap body
        f_rem = cjc.features.removeFeatures.add(old_cap)
        f_rem.name = 'remove v8 joy cap'

        # Revolved lower-profile sliding cap (Y = -14.5 .. -28.0 mm, 13.5 mm tall)
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk joy cap v9 revolve'
        rev_pts = [
            (0.0, y_stem_tip, z_joy + 0.0),
            (0.0, y_stem_tip, z_joy + 3.75),         # Ø 7.5 mm beefy nose (1.6 mm wall around socket)
            (0.0, -17.5,      z_joy + 4.25),         # Ø 8.5 mm stem
            (0.0, -23.7,      z_joy + 4.25),         # clears Front Shell peak (-22.82) + 0.8 mm click
            (0.0, -25.7,      z_joy + r_pad),        # Ø 24 mm pad underside (zero overhang thumb-down)
            (0.0, -27.2,      z_joy + r_pad),        # 1.5 mm outer pad rim
            (0.0, -28.0,      z_joy + r_pad - 0.8),  # 0.8 mm x 45 deg bed chamfer
            (0.0, -28.0,      z_joy + r_pad - 2.5),  # 1.7 mm flat bed-contact ring
            (0.0, -27.0,      z_joy + r_pad - 3.5),  # 1.0 mm x 45 deg concave thumb dish
            (0.0, -27.0,      z_joy + 0.0),          # flat center of concave dish
        ]
        rev_lines = add_poly(sk_rev, rev_pts)
        axis_line = rev_lines[-1]
        revs = cjc.features.revolveFeatures
        rin = revs.createInput(profile_by_area(sk_rev), axis_line,
                               adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin.setAngleExtent(False, vi('360 deg'))
        f_rev = revs.add(rin)
        f_rev.name = 'joy cap v9 revolve'
        bjc = f_rev.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk_rev.isLightBulbOn = False

        # Bare-shaft D-flat socket: Ø 4.30 mm, 3.35 mm across flat, 3.0 mm deep (Y=-14.5..-17.5)
        pl_js = offset_y_plane(cjc, '%f mm' % y_stem_tip, name='pl joy v9 stem tip')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy v9 d-socket'
        prof_dsock = _add_d_profile_xz(sk, y_stem_tip, z_joy, 4.30, 3.35)
        extrude(cjc, prof_dsock, adsk.fusion.FeatureOperations.CutFeatureOperation,
                '3.0 mm', (0, -1, 0), participants=[bjc], name='joy v9 d-socket')
        sk.isLightBulbOn = False

        # Gentle 0.4 mm entry chamfer on D-socket rim at Y = -14.5 mm
        sock_rim_edges = [
            e for e in bjc.edges
            if abs(e.startVertex.geometry.y / MM - y_stem_tip) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_stem_tip) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM,
                           e.startVertex.geometry.z / MM - z_joy) < 2.6
        ]
        _add_chamfer(cjc, sock_rim_edges, '0.4 mm', 'joy v9 socket entry chamfer')

        design.activateRootComponent()

    group_since(start, '13 v9 sliding joystick cap')
    new_cap = body('Joystick Cap', 'Joystick Cap')
    log('v9 Joystick Cap vol=', round(volume_mm3(new_cap), 2), 'bbox=', bbox_mm(new_cap))
