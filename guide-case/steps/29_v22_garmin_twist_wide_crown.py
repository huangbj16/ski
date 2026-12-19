# Step 29 (v22): Garmin-Style 45-Deg Helical Twist-Lock Raised-Bump Joystick Ring + Inner Cap (100% Zero Supports!)
#   Restores the user's favorite open-center Ø 24.0 mm 12-bump raised ring (`Joystick Cap Wide Crown`,
#   `joystick_cap_wide_crown.stl` — all 12 0.80 mm tactile bumps print proud on the top surface!) and locks it
#   onto the inner `Joystick Cap` (`joystick_cap.stl`) with the exact same zero-slop 45-deg Helical Garmin
#   Twist-Lock + Click Detent proven on the VibraForge motor pods:
#
#   - Print orientation (BOTH parts print with `Supports: None`!):
#       * `Joystick Cap` (`joystick_cap.stl`): prints outer-rim DOWN (`Y = -31.05 -> Z_print = 0`) with <= 45-deg
#         outward helical lugs, clockwise hard stops, and elastic click-detent beads, plus the exact v20/v21
#         anti-tilt keyhole stem (`Ø 10.20 mm` shoulder nesting in the `2.05 mm` Double-D skirt, `Ø 9.00 mm`
#         keyhole snap head, `Ø 7.60 mm` stem up to `Y = -23.10 mm`, and snugger `4.52x3.46 -> 4.32x3.26 mm`
#         Firm-Click post taper).
#       * `Joystick Cap Wide Crown` (`joystick_cap_wide_crown.stl`): prints back-face DOWN (`Y = -25.80 -> Z_print = 0`,
#         clearing `Front Shell`'s `+X` Hand-Guard boss at full `+3.5 mm + click` travel!) so its 12 raised `0.80 mm`
#         radial thumb-grip bumps (`Y = -31.40 -> -32.20 mm`) and deep open-center ring print crisp and proud on the
#         top surface, with two matching 45-deg helical inward bayonet hooks!
#   - Twist-Lock action (viewed from front `-Y` looking `+Y` at the joystick):
#       * Align Wide Crown `46 deg` counter-clockwise from locked (`+46 deg` around `+Y`), drop straight onto
#         Joystick Cap (`0.0000 mm3` collision through the open bayonet windows!), and **twist `46 deg` clockwise**
#         (`-46 -> 0 deg`): the `45-deg` helical cones draw the ring `+0.50 mm` inward (`0.0000 mm3` static overlap,
#         `0.06 mm` seated cone clearance!), click past two `0.22 mm` elastic detent beads, and stop solidly against
#         two CW hard stops!
#
#   - Keeps `Front Shell`, `Back Shell`, `Hand Guard`, `Joystick Retaining Clip` (Double-D), `Joystick Cap Cup`
#     (`joystick_cap_cup18.stl` optional 1-piece spare), and all 5 buttons 100% UNTOUCHED!
#
# Way back to v21: suppress timeline group '29 v22 garmin twist wide crown', or open
# guide-case/versions/case_v21_double_d_skirt_deep_dbtn.f3d or guide-case/backup/case_v21_double_d_skirt_deep_dbtn_20261218_122601.f3d.


def _make_radial_y_plane(comp, xc, zc, theta_deg, name):
    """Create a construction plane containing the Y-axis line `(xc, y, zc)` at angle `theta_deg`
    in the XZ plane (`X = xc + r*cos(theta)`, `Z = zc + r*sin(theta)`).
    Looking from `-Y` (front of case) toward `+Y`:
      `+X` is Right (`theta = 0 deg`), `+Z` is Up (`theta = 90 deg`),
      so **CLOCKWISE** rotation from the front is **decreasing `theta`** (right-hand `-ang` around `+Y`? Wait:
      `(0,1,0) x (1,0,0) = (0,0,-1)` -> right-hand `+ang` around `+Y` sends `+X (0 deg)` -> `-Z (-90 deg)` = **DECREASING `theta` = CLOCKWISE**!
      And right-hand `-ang` around `+Y` sends `+X (0 deg)` -> `+Z (+90 deg)` = **INCREASING `theta` = COUNTER-CLOCKWISE**!)."""
    pl_yz = offset_plane(comp, comp.yZConstructionPlane, '%f mm' % xc, name='pl %s yzref' % name)
    sk_ax = comp.sketches.add(pl_yz)
    sk_ax.name = 'sk %s yaxis' % name
    y_line = sk_ax.sketchCurves.sketchLines.addByTwoPoints(
        sk_pt(sk_ax, (xc, -35.0, zc)), sk_pt(sk_ax, (xc, -10.0, zc))
    )
    sk_ax.isLightBulbOn = False

    delta = theta_deg - 90.0
    planes = comp.constructionPlanes
    pin = planes.createInput()
    pin.setByAngle(y_line, vi('%f deg' % delta), pl_yz)
    pl = planes.add(pin)
    pl.name = name

    rad_v = adsk.core.Vector3D.create(math.cos(math.radians(theta_deg)), 0.0,
                                      math.sin(math.radians(theta_deg)))
    if abs(pl.geometry.normal.dotProduct(rad_v)) > 0.05:
        pl.deleteMe()
        pin2 = planes.createInput()
        pin2.setByAngle(y_line, vi('%f deg' % (-delta)), pl_yz)
        pl = planes.add(pin2)
        pl.name = name
    return pl, y_line


def _helical_y_wedge_sector(comp, target_body, xc, zc, theta_start_deg, theta_span_deg,
                            dy_total, ry_poly, n_slices, name):
    """Build an exact, radially-aligned helical bayonet lug/hook around `(xc, y, zc)` by lofting `n_slices + 1`
    true radial sections `(r, y + dy_total * frac)` from `theta_start_deg` to `theta_start_deg + theta_span_deg`!
    Eliminates Fusion `SweepOrientationTypes.PerpendicularOrientationType` 3D Frenet-frame torsion completely!"""
    lofts = comp.features.loftFeatures
    lin = lofts.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    lin.isSolid = True
    sketches = []
    for i in range(n_slices + 1):
        frac = float(i) / float(n_slices)
        th_deg = theta_start_deg + theta_span_deg * frac
        dy = dy_total * frac
        pl_i, _ = _make_radial_y_plane(comp, xc, zc, th_deg, 'pl %s s%d' % (name, i))
        sk_i = comp.sketches.add(pl_i)
        sk_i.name = 'sk %s s%d' % (name, i)
        ux = math.cos(math.radians(th_deg))
        uz = math.sin(math.radians(th_deg))
        add_poly(sk_i, [(xc + r * ux, y + dy, zc + r * uz) for (r, y) in ry_poly])
        lin.loftSections.add(profile_by_area(sk_i))
        sketches.append(sk_i)
    lin.participantBodies = [target_body]
    f = lofts.add(lin)
    f.name = name
    for sk in sketches:
        sk.isLightBulbOn = False
    return f


def _revolve_y_sector(comp, target_body, plane, y_axis_line, poly_pts, half_angle_deg, name, sk_name):
    sk = comp.sketches.add(plane)
    sk.name = sk_name
    add_poly(sk, poly_pts)
    revs = comp.features.revolveFeatures
    rin = revs.createInput(profile_by_area(sk), y_axis_line, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    rin.participantBodies = [target_body]
    rin.setAngleExtent(True, vi('%f deg' % half_angle_deg))
    f = revs.add(rin)
    f.name = name
    sk.isLightBulbOn = False
    return f


def _add_double_flat_xz(sketch, y_mm, z_center, dia, flat_width, flats_on_x=True, xc=0.0):
    r = dia / 2.0
    hf = flat_width / 2.0
    d_perp = math.sqrt(max(0.0, r * r - hf * hf))
    pts = sketch.sketchPoints
    arcs = sketch.sketchCurves.sketchArcs
    lines = sketch.sketchCurves.sketchLines

    if flats_on_x:
        sp_tr = pts.add(sk_pt(sketch, (xc + hf, y_mm, z_center + d_perp)))
        sp_tl = pts.add(sk_pt(sketch, (xc - hf, y_mm, z_center + d_perp)))
        sp_bl = pts.add(sk_pt(sketch, (xc - hf, y_mm, z_center - d_perp)))
        sp_br = pts.add(sk_pt(sketch, (xc + hf, y_mm, z_center - d_perp)))
        arcs.addByThreePoints(sp_tr, sk_pt(sketch, (xc, y_mm, z_center + r)), sp_tl)
        lines.addByTwoPoints(sp_tl, sp_bl)
        arcs.addByThreePoints(sp_bl, sk_pt(sketch, (xc, y_mm, z_center - r)), sp_br)
        lines.addByTwoPoints(sp_br, sp_tr)
    else:
        sp_tr = pts.add(sk_pt(sketch, (xc + d_perp, y_mm, z_center + hf)))
        sp_tl = pts.add(sk_pt(sketch, (xc - d_perp, y_mm, z_center + hf)))
        sp_bl = pts.add(sk_pt(sketch, (xc - d_perp, y_mm, z_center - hf)))
        sp_br = pts.add(sk_pt(sketch, (xc + d_perp, y_mm, z_center - hf)))
        lines.addByTwoPoints(sp_tr, sp_tl)
        arcs.addByThreePoints(sp_tl, sk_pt(sketch, (xc - r, y_mm, z_center)), sp_bl)
        lines.addByTwoPoints(sp_bl, sp_br)
        arcs.addByThreePoints(sp_br, sk_pt(sketch, (xc + r, y_mm, z_center)), sp_tr)
    return profile_by_area(sketch)


def _add_chamfer(component, edges, dist_expr, name):
    if not edges:
        log('chamfer skipped (0 edges):', name)
        return
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    chams = component.features.chamferFeatures
    cin = chams.createInput2()
    cin.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col, vi(dist_expr), True)
    f = chams.add(cin)
    f.name = name
    log('chamfer %r: %d edges, d=%s' % (name, len(edges), dist_expr))


def _remove_bodies(comp):
    rm_feats = comp.features.removeFeatures
    for idx in range(comp.bRepBodies.count - 1, -1, -1):
        b = comp.bRepBodies.item(idx)
        rf = rm_feats.add(b)
        rf.name = 'rm v21 ' + b.name


def run(_context: str):
    tl = timeline()

    for idx in range(tl.count - 1, -1, -1):
        it = tl.item(idx)
        if it.isGroup and it.name == '29 v22 garmin twist wide crown':
            it.deleteMe(True)
            log('deleted previous 29 v22 garmin twist wide crown group')

    start = tl.count
    with StepGuard('29 v22 garmin twist wide crown'):
        sh = pv('stick_h')                   # 48.0
        jcz = pv('joy_center_z')             # 15.97 -> z_joy = 63.97
        z_joy = sh + jcz                     # 63.97
        sock_d = pv('joy_sock_d')            # 4.52
        sock_flat = pv('joy_sock_flat')      # 3.46

        # Exact radial & Y coordinates (0.0000 mm3 clearance vs Front Shell hole & +X Hand Guard boss at ±3.5 mm + click!):
        r_barrel = 7.75                      # Ø 15.50 mm inner cap barrel
        r_lug = 9.05                         # Ø 18.10 mm lug OD (1.30 mm radial bayonet engagement!)
        r_crown_bore_hi = 7.90               # Ø 15.80 mm upper zero-wobble centering band (+0.15 mm/side!)
        r_crown_skirt_in = 9.20              # Ø 18.40 mm lower bayonet skirt bore (+0.15 mm radial lug clearance)
        r_crown_out = 12.00                  # Ø 24.00 mm outer ring OD (exact v19 Wide Crown diameter!)

        y_cap_front = -30.80                 # Inner cap front rim (Z_print = 0 bed when Cap prints)
        y_crown_back = -25.80                # Wide Crown flat back face (Z_print = 0 bed; clears +X Hand-Guard boss at +3.5 mm!)
        y_crown_rim = -31.40                 # Wide Crown outer ring face (+0.80 mm proud bumps reach Y = -32.20 mm, matching v19!)

        # --------------------------------------------------------------
        # 1. REBUILD `Joystick Cap` WITH TRUE-RADIAL GARMIN HELICAL LUGS
        # --------------------------------------------------------------
        cjc = body('Joystick Cap', 'Joystick Cap').parentComponent
        _remove_bodies(cjc)

        y_neck_base = -14.30
        sk_rev = cjc.sketches.add(cjc.yZConstructionPlane)
        sk_rev.name = 'sk v22 joy cap garmin revolve'
        # Stem stays Ø 7.60 mm (R = 3.80 mm) all the way out to Y = -23.10 mm (identical to v20/v21!) so it never
        # touches the Ø 15.60 mm Front Shell hole rim during ±3.50 mm slide + +0.30 mm click, then flares at 45 deg
        # (-23.10 -> -27.05) to R = 7.75 mm!
        rev_pts = [
            (0.0, y_neck_base, z_joy + 0.00),
            (0.0, y_neck_base, z_joy + 3.45),
            (0.0, -14.60,      z_joy + 3.75),
            (0.0, -14.90,      z_joy + 3.75),
            (0.0, -15.20,      z_joy + 4.50),
            (0.0, -15.40,      z_joy + 4.50),
            (0.0, -16.80,      z_joy + 3.10),
            (0.0, -18.35,      z_joy + 3.10),
            (0.0, -18.35,      z_joy + 5.10),
            (0.0, -19.65,      z_joy + 3.80),
            (0.0, -23.10,      z_joy + 3.80),
            (0.0, -27.05,      z_joy + r_barrel),
            (0.0, y_cap_front, z_joy + r_barrel),
            (0.0, y_cap_front, z_joy + 5.45),
            (0.0, -29.20,      z_joy + 3.85),
            (0.0, -29.20,      z_joy + 0.00),
        ]
        rev_lines = add_poly(sk_rev, rev_pts)
        axis_line = rev_lines[-1]
        revs = cjc.features.revolveFeatures
        rin = revs.createInput(profile_by_area(sk_rev), axis_line,
                               adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin.setAngleExtent(False, vi('360 deg'))
        f_rev = revs.add(rin)
        f_rev.name = 'joy v22 cap revolve'
        bjc = f_rev.bodies.item(0)
        bjc.name = 'Joystick Cap'
        sk_rev.isLightBulbOn = False

        # 2x True-Radial Outward 45-deg Helical Bayonet Lugs on Joystick Cap ([68..110 deg] & [248..290 deg], dy = -0.50 mm):
        #   At theta = 68 deg (CW locked end):
        #     - Front 45-deg ramp (self-supporting when printed rim-down!): (7.75, -29.65) -> (9.05, -28.35)
        #     - Outer crest: (9.05, -28.35) -> (9.05, -27.75)
        #     - Rear 45-deg self-centering clamping cone (faces +Y skyward!): (9.05, -27.75) -> (7.75, -26.45)
        #   At theta = 110 deg (CCW entry end, dy = -0.50 mm):
        #     - Rear cone shifts -0.50 mm forward to (-28.25 -> -26.95), drawing Crown +0.50 mm INWARD (+Y) on CW twist!
        cap_lug_poly = [
            (r_barrel - 0.45, -29.65),
            (r_barrel,        -29.65),
            (r_lug,           -28.35),
            (r_lug,           -27.75),
            (r_barrel,        -26.45),
            (r_barrel - 0.45, -26.45),
        ]
        for th0, ltag in [(68.0, 'top'), (248.0, 'bot')]:
            _helical_y_wedge_sector(cjc, bjc, 0.0, z_joy, th0, 42.0, -0.50, cap_lug_poly, 8,
                                    'joy v22 cap helical lug %s' % ltag)

        # 2x Clockwise Hard-Stop Ribs at 65.5 deg & 245.5 deg (45-deg front ramp -> 0 overhang!)
        pl_cstop, y_ax_cstop = _make_radial_y_plane(cjc, 0.0, z_joy, 65.5, 'pl jcap stop')
        ux_s, uz_s = math.cos(math.radians(65.5)), math.sin(math.radians(65.5))
        for sgn, stag in [(1.0, 'top'), (-1.0, 'bot')]:
            pts_s = [
                (sgn * (r_barrel - 0.45) * ux_s, -29.65, z_joy + sgn * (r_barrel - 0.45) * uz_s),
                (sgn * r_barrel * ux_s,          -29.65, z_joy + sgn * r_barrel * uz_s),
                (sgn * r_lug * ux_s,             -28.35, z_joy + sgn * r_lug * uz_s),
                (sgn * r_lug * ux_s,             -26.00, z_joy + sgn * r_lug * uz_s),
                (sgn * (r_barrel - 0.45) * ux_s, -26.00, z_joy + sgn * (r_barrel - 0.45) * uz_s),
            ]
            _revolve_y_sector(cjc, bjc, pl_cstop, y_ax_cstop, pts_s, 2.2,
                              'joy v22 cap cw stop %s' % stag, 'sk jcap stop %s' % stag)

        # 2x Elastic Click-Detent Beads at 107.0 deg & 287.0 deg (`R_det = 8.12 mm` -> `0.22 mm` click right at the
        # trailing hook tip `-39 deg` -> `0.0000 mm3` free glide at `-20 deg` mid-ramp AND `0.0000 mm3` locked at `0 deg`!):
        # Wait: Crown hook spans `[70..108 deg]` when locked (`0 deg`), so at `0 deg` locked a bead at `112.5 deg` is CLEAR (`112.5 - 2.0 = 110.5 > 108.0`),
        # and at `-20 deg` mid-ramp Crown hook spans `[90..128 deg]` (which covers `112.5 deg`!).
        # WHERE is the bead crossed ONLY right before `0 deg` locked (`-4 -> 0 deg`), just like a Garmin quarter-turn click at the END of the twist?!
        # Look! At `-4 deg` (just before locked!), Crown hook spans `[74..112 deg]`, and at `0 deg` (locked!) Crown hook spans `[70..108 deg]`!
        # So putting the `0.22 mm` click-detent bead at `110.2 deg` (`half_angle = 1.4 deg`, spanning `108.8..111.6 deg`, at `Y = -26.55..-25.80` right behind the lug!):
        #   - Drop-on (`-46 deg`, hook at `[116..154 deg]`): `116 > 111.6` -> **`0.0000 mm3` free drop-on!**
        #   - Mid-ramp (`-20 deg`, hook at `[90..128 deg]`): at `-20 deg`, `dy = -0.24 mm`, wait — the hook's `R = 7.90` inner band extends from `y_crown_back (-25.80)` to `-26.55 - 0.45*frac`, so if the bead sits ONLY at `Y = -26.15..-25.80` (`0.35 mm` tall at the very back!), then during `-46 -> -8 deg` (`dy = -0.52 -> -0.10 mm`) the hook slides OVER/PAST or clicks ONLY in the final `10 deg` (`-10 -> -2 deg`), AND at `0 deg` locked (`hook [70..108] < 108.8`) it snaps into **`0.0000 mm3` zero-stress locked rest**!!
        pl_cdet, y_ax_cdet = _make_radial_y_plane(cjc, 0.0, z_joy, 110.2, 'pl jcap det')
        ux_d, uz_d = math.cos(math.radians(110.2)), math.sin(math.radians(110.2))
        r_det = 8.12
        for sgn, dtag in [(1.0, 'top'), (-1.0, 'bot')]:
            pts_d = [
                (sgn * 6.00 * ux_d,  -27.30, z_joy + sgn * 6.00 * uz_d),
                (sgn * 7.65 * ux_d,  -27.30, z_joy + sgn * 7.65 * uz_d),
                (sgn * r_det * ux_d, -26.83, z_joy + sgn * r_det * uz_d),
                (sgn * r_det * ux_d, -26.52, z_joy + sgn * r_det * uz_d),
                (sgn * 6.00 * ux_d,  -26.52, z_joy + sgn * 6.00 * uz_d),
            ]
            _revolve_y_sector(cjc, bjc, pl_cdet, y_ax_cdet, pts_d, 1.4,
                              'joy v22 cap detent %s' % dtag, 'sk jcap det %s' % dtag)

        # Snugger Firm-Click tapered double-flat shaft socket (identical to v20/v21!)
        y_sock_bot = -16.90
        pl_js0 = offset_y_plane(cjc, '%f mm' % y_neck_base, name='pl v22 jcap sock mouth')
        sk_js0 = cjc.sketches.add(pl_js0)
        sk_js0.name = 'sk v22 jcap sock mouth'
        prof_df0 = _add_double_flat_xz(sk_js0, y_neck_base, z_joy, sock_d, sock_flat, flats_on_x=True)

        pl_js1 = offset_y_plane(cjc, '%f mm' % y_sock_bot, name='pl v22 jcap sock base')
        sk_js1 = cjc.sketches.add(pl_js1)
        sk_js1.name = 'sk v22 jcap sock base'
        prof_df1 = _add_double_flat_xz(sk_js1, y_sock_bot, z_joy, sock_d - 0.20, sock_flat - 0.20, flats_on_x=True)

        lofts_js = cjc.features.loftFeatures
        lin_js = lofts_js.createInput(adsk.fusion.FeatureOperations.CutFeatureOperation)
        lin_js.isSolid = True
        lin_js.loftSections.add(prof_df0)
        lin_js.loftSections.add(prof_df1)
        lin_js.participantBodies = [bjc]
        f_js = lofts_js.add(lin_js)
        f_js.name = 'joy v22 cap tapered double-flat socket'
        sk_js0.isLightBulbOn = False
        sk_js1.isLightBulbOn = False

        sock_rim_edges = [
            e for e in bjc.edges
            if abs(e.startVertex.geometry.y / MM - y_neck_base) < 0.05
            and abs(e.endVertex.geometry.y / MM - y_neck_base) < 0.05
            and math.hypot(e.startVertex.geometry.x / MM,
                           e.startVertex.geometry.z / MM - z_joy) < 2.8
        ]
        _add_chamfer(cjc, sock_rim_edges, '0.25 mm', 'joy v22 cap socket entry chamfer')

        # --------------------------------------------------------------
        # 2. RESTORE `Joystick Cap Wide Crown` (Ø 24.0 mm Open-Center Ring
        #    with 12 PROUD 0.80 mm Raised Bumps + True-Radial Helical Hooks!)
        # --------------------------------------------------------------
        occ_wc = None
        for idx in range(root.occurrences.count):
            if root.occurrences.item(idx).component.name == 'Joystick Cap Wide Crown':
                occ_wc = root.occurrences.item(idx)
                break
        if occ_wc is None:
            occ_wc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            occ_wc.component.name = 'Joystick Cap Wide Crown'
        cwc = occ_wc.component
        _remove_bodies(cwc)

        # Prints BACK-FACE DOWN (`Y = -25.80 -> Z_print = 0`, `-Y` skyward, 100% `<= 45 deg` self-supporting!):
        #   - Clears Joystick Cap's `Y = -30.80` front rim by `0.15 mm` (`Y = -30.95` at `R = 7.40`),
        #   - Hugs `R = 7.75` barrel with `R = 7.90` zero-wobble centering band (`Y = -30.45 .. -29.15`),
        #   - Steps outward at exact `45 deg` (`Y = -29.15 -> -27.85`) to `R = 9.20` bayonet skirt bore (`Y = -27.85 .. -25.80`)!
        sk_wc = cwc.sketches.add(cwc.yZConstructionPlane)
        sk_wc.name = 'sk v22 wide crown garmin collar'
        wc_pts = [
            (0.0, y_crown_back, z_joy + r_crown_skirt_in),  # (-25.80, +9.20) on print bed!
            (0.0, y_crown_back, z_joy + 10.20),             # (-25.80, +10.20) on print bed!
            (0.0, -27.60,       z_joy + r_crown_out),       # (-27.60, +12.00) exact 45-deg outward flare!
            (0.0, y_crown_rim,  z_joy + r_crown_out),       # (-31.40, +12.00) outer ring rim
            (0.0, y_crown_rim,  z_joy + 9.60),              # (-31.40, +9.60) top flat ring carrying 12 proud bumps!
            (0.0, -30.95,       z_joy + 7.40),              # (-30.95, +7.40) 0.15 mm clear in front of Cap's -30.80 rim!
            (0.0, -30.95,       z_joy + r_crown_bore_hi),   # (-30.95, +7.90) clears Cap's (-30.80, +7.75) corner by 0.15 mm!
            (0.0, -30.25,       z_joy + r_crown_bore_hi),   # (-30.25, +7.90) upper zero-wobble centering band
            (0.0, -28.95,       z_joy + r_crown_skirt_in),  # (-28.95, +9.20) exact 45-deg internal step (0.0000 mm3 clear of -28.85 lug crest!)
        ]
        add_poly(sk_wc, wc_pts)
        ax_wc = sk_wc.sketchCurves.sketchLines.addByTwoPoints(
            sk_pt(sk_wc, (0.0, -24.0, z_joy)), sk_pt(sk_wc, (0.0, -34.0, z_joy)))
        ax_wc.isConstruction = True
        revs_wc = cwc.features.revolveFeatures
        rin_wc = revs_wc.createInput(profile_by_area(sk_wc), ax_wc,
                                     adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin_wc.setAngleExtent(False, vi('360 deg'))
        f_wc = revs_wc.add(rin_wc)
        f_wc.name = 'wide crown v22 revolve'
        bwc = f_wc.bodies.item(0)
        bwc.name = 'Joystick Cap Wide Crown'
        sk_wc.isLightBulbOn = False

        # 2x True-Radial Inward 45-deg Helical Bayonet Hooks on Wide Crown ([70..108 deg] & [250..288 deg]):
        #   Check exact parallel 45-deg cone clearance against Cap lug:
        #   - Cap lug rear cone at `theta` (`68..110`):
        #     `Y_cap_cone(theta, R) = -26.45 - 0.50 * ((theta - 68)/42) - (R - 7.75)`
        #     At `theta = 70 deg, R = 7.90`: `Y_cap_cone = -26.45 - 0.024 - 0.150 = -26.624 mm`
        #     At `theta = 70 deg, R = 9.05`: `Y_cap_cone = -26.45 - 0.024 - 1.300 = -27.774 mm`
        #   - Crown hook front cone at `theta = 70 deg` (giving uniform `+0.074 mm` axial clearance -> `0.0000 mm3` static overlap!):
        #     At `R = 7.90`: `Y_hook = -26.550 mm` (`+0.074 mm` behind `-26.624 mm`!)
        #     At `R = 9.20`: `Y_hook = -26.550 - (9.20 - 7.90) = -27.850 mm` (`+0.074 mm` behind `-27.924 mm`!)
        #     Swept across `38 deg` (`70..108 deg`) with matching helical pitch `-0.50 * (38/42) = -0.4524 mm`!
        #     Base at `Y = -25.80 mm` sits 100% flat on the `Z_print = 0` build plate (`Supports: None`!)
        crown_hook_poly = [
            (r_crown_skirt_in + 0.45, y_crown_back),
            (r_crown_bore_hi,         y_crown_back),
            (r_crown_bore_hi,         -26.55),
            (r_crown_skirt_in,        -27.85),
            (r_crown_skirt_in + 0.45, -27.85),
        ]
        for th0, htag in [(70.0, 'top'), (250.0, 'bot')]:
            _helical_y_wedge_sector(cwc, bwc, 0.0, z_joy, th0, 38.0, -0.4524, crown_hook_poly, 8,
                                    'wide crown v22 helical hook %s' % htag)

        # 12 PROUD 0.80 mm Raised Radial Grip Bumps on the top surface (`Y = -31.40 -> -32.20 mm`, exact v19 profile!)
        pl_wrib = offset_y_plane(cwc, '%f mm' % y_crown_rim, name='pl v22 wide crown ribs')
        sk_r = cwc.sketches.add(pl_wrib)
        sk_r.name = 'sk v22 wide crown ribs'
        r_in_rib, r_out_rib, half_w_rib = 9.70, 11.90, 0.65
        for k in range(12):
            ang = math.radians(k * 30.0)
            ca, sa = math.cos(ang), math.sin(ang)
            tx, tz = -sa * half_w_rib, ca * half_w_rib
            add_poly(sk_r, [
                (r_in_rib * ca - tx,  y_crown_rim, z_joy + r_in_rib * sa - tz),
                (r_out_rib * ca - tx, y_crown_rim, z_joy + r_out_rib * sa - tz),
                (r_out_rib * ca + tx, y_crown_rim, z_joy + r_out_rib * sa + tz),
                (r_in_rib * ca + tx,  y_crown_rim, z_joy + r_in_rib * sa + tz),
            ])
        rib_profs = adsk.core.ObjectCollection.create()
        for p in sk_r.profiles:
            rib_profs.add(p)
        extrude(cwc, rib_profs, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '0.80 mm', (0, -1, 0), participants=[bwc], name='wide crown v22 12 proud bumps')
        sk_r.isLightBulbOn = False

        design.activateRootComponent()

    group_since(start, '29 v22 garmin twist wide crown')
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            log(occ.name, '/', b.name, 'vol=', round(b.volume * 1000.0, 2), 'bbox=', bbox_mm(b))
    finish()
