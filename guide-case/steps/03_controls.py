# Step 03: Build glove-friendly Joystick Cap and captured Upper/Lower Button Plungers.
# - Joystick Cap: wide thumb pad (24 mm) with stem socket that slips over Joystick HAT shaft
#   outside the Front Shell, with clearance from the shaft and shell opening.
# - Upper & Lower Button Plungers: captured T-shaped plungers sitting inside the Back Shell
#   openings, protruding 6 mm past the outer back face for ski-glove feel.
#   Upper Button Plunger includes a raised tactile ridge for blind differentiation.


def _rect_xz(x0, x1, z0, z1, y=0.0):
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


def run(_context: str):
    need_write('Step 03 builds Joystick Cap and Button Plungers')
    start = timeline().count

    with StepGuard('03 controls'):
        sh = pv('stick_h')
        sd = pv('stick_d')
        jcz = pv('joy_center_z')
        jsd = pv('joy_shaft_d')
        jsl = pv('joy_shaft_len')
        jcd = pv('joy_cap_d')
        jch = pv('joy_cap_h')

        bh = pv('btn_unit_h')
        bd = pv('btn_unit_d')
        bp = pv('btn_pitch')
        bch = pv('btn_cap_h')
        boz = pv('btn_offset_z')
        sg = pv('stack_gap')
        wall = pv('wall')
        clr_f = pv('clr_front')
        bpg = pv('back_plunger_gap')
        pd = pv('plunger_d')
        p_prot = pv('plunger_protrusion')

        z_joy = sh + jcz                             # 63.0
        out_yf = -(sd + clr_f + wall)                # -20.0
        in_yb = sg + bd + bch + bpg                  # 12.5
        out_yb = in_yb + wall                        # 15.5
        z_btn_low = boz + bh / 2.0 - bp / 2.0        # 18.0
        z_btn_high = boz + bh / 2.0 + bp / 2.0       # 42.0

        # ==============================================================
        # 1. JOYSTICK CAP (sits on shaft outside Front Shell)
        # ==============================================================
        occ_jc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cjc = occ_jc.component
        cjc.name = 'Joystick Cap'

        # Stem collar starts at Y = -18.5 (inside opening, 3.5 mm past shaft base, 0 overlap w/ shell)
        # and extends to Y = out_yf - jch (-31.0 mm)
        y_stem_start = -18.5
        stem_d = jsd + 4.5                           # 9.0 mm outer collar dia (fits easily inside 18 mm opening)
        stem_len = abs((out_yf - 4.0) - y_stem_start)  # to Y = -24.0 (5.5 mm)

        pl_js = offset_y_plane(cjc, '%f mm' % y_stem_start, name='pl joy stem start')
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy stem'
        add_circle(sk, (0.0, y_stem_start, z_joy), stem_d)
        f = extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % stem_len, (0, -1, 0), name='joy stem')
        bjc = f.bodies.item(0)
        bjc.name = 'Joystick Cap'

        # Wide glove-friendly thumb pad from Y = -24.0 to -31.0 (7.0 mm thick)
        y_pad_start = out_yf - 4.0                   # -24.0
        pad_t = jch - 4.0                            # 7.0 mm
        pl_jp = offset_y_plane(cjc, '%f mm' % y_pad_start, name='pl joy pad start')
        sk = cjc.sketches.add(pl_jp)
        sk.name = 'sk joy thumb pad'
        add_circle(sk, (0.0, y_pad_start, z_joy), jcd, 'joy_cap_d')
        extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % pad_t, (0, -1, 0), participants=[bjc], name='joy thumb pad')

        # Subtle thumb dish cut on front face of Joystick Cap (Y = -31.0 inward 2.0 mm)
        y_pad_end = y_pad_start - pad_t              # -31.0
        pl_jd = offset_y_plane(cjc, '%f mm' % y_pad_end, name='pl joy dish')
        sk = cjc.sketches.add(pl_jd)
        sk.name = 'sk joy dish'
        add_circle(sk, (0.0, y_pad_end, z_joy), jcd - 5.0)
        extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '2 mm', (0, 1, 0), participants=[bjc], name='joy thumb dish')

        # Shaft socket cut from Y = -18.5 toward -Y past shaft tip (-22.0) to -23.0 (4.5 mm deep)
        # Diameter = joy_shaft_d + 0.4 mm (clearance so no overlap with stand-in shaft)
        sk = cjc.sketches.add(pl_js)
        sk.name = 'sk joy socket'
        add_circle(sk, (0.0, y_stem_start, z_joy), jsd + 0.4, 'joy_shaft_d + 0.4 mm')
        extrude(cjc, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '4.5 mm', (0, -1, 0), participants=[bjc], name='joy shaft socket')

        # ==============================================================
        # 2. CAPTURED BACK BUTTON PLUNGERS (Upper & Lower)
        # ==============================================================
        # Inner flange sits in Y = [in_yb - 0.9, in_yb - 0.1] = [11.6, 12.4]
        # (0.1 mm clearance from native button tip at 11.5 and inner back wall at 12.5)
        # Plunger cylinder extends from Y = 12.4 through back wall to Y = out_yb + p_prot (21.5)
        y_flange0 = in_yb - 0.9                      # 11.6
        flange_t = 0.8                               # to 12.4
        flange_d = pd + 4.0                          # 19.0 mm (captured behind 15.8 mm hole)
        y_cyl0 = y_flange0 + flange_t                # 12.4
        cyl_len = (out_yb + p_prot) - y_cyl0         # 9.1 mm (protrudes 6 mm past outer wall)

        for cname, zb, add_ridge in [
            ('Upper Button Plunger', z_btn_high, True),
            ('Lower Button Plunger', z_btn_low, False),
        ]:
            occ_p = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cp = occ_p.component
            cp.name = cname

            pl_f = offset_y_plane(cp, '%f mm' % y_flange0, name='pl flange')
            sk = cp.sketches.add(pl_f)
            sk.name = 'sk flange'
            add_circle(sk, (0.0, y_flange0, zb), flange_d)
            f = extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                        '%f mm' % flange_t, (0, 1, 0), name='plunger flange')
            bp_body = f.bodies.item(0)
            bp_body.name = cname

            pl_c = offset_y_plane(cp, '%f mm' % y_cyl0, name='pl cyl')
            sk = cp.sketches.add(pl_c)
            sk.name = 'sk cyl'
            add_circle(sk, (0.0, y_cyl0, zb), pd, 'plunger_d')
            extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % cyl_len, (0, 1, 0), participants=[bp_body], name='plunger body')

            if add_ridge:
                # Raised horizontal tactile ridge on outer face of Upper Button Plunger
                y_tip = out_yb + p_prot
                pl_t = offset_y_plane(cp, '%f mm' % y_tip, name='pl ridge')
                sk = cp.sketches.add(pl_t)
                sk.name = 'sk tactile ridge'
                add_poly(sk, _rect_xz(-5.0, 5.0, zb - 1.25, zb + 1.25, y_tip))
                extrude(cp, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                        '1.8 mm', (0, 1, 0), participants=[bp_body], name='tactile ridge')

        design.activateRootComponent()

    group_since(start, '03 controls')
    for label, _occ, b in visible_solids():
        log(label, 'vol=', round(volume_mm3(b), 1), 'bbox=', bbox_mm(b))
