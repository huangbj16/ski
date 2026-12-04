# Step 02: Build Front Shell (Y <= 0) and Back Shell (Y >= 0) hinged clamshell.
# - Hinge knuckles on -X (2 on Front Shell, 1 on Back Shell) for M3 pin.
# - Flat mounting pads on +X for bought mini draw latch (M2.5 holes).
# - Wrist strap lug on -Z bottom of Front Shell.
# - Front joystick opening (18 mm dia) and Back captured button plunger openings.
# - Internal retention rails with clearance from hardware stand-ins.


def _rect_xy(x0, x1, y0, y1, z=0.0):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def _rect_xz(x0, x1, z0, z1, y=0.0):
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


def _rect_yz(y0, y1, z0, z1, x=0.0):
    return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]


def run(_context: str):
    need_write('Step 02 builds Front Shell and Back Shell')
    start = timeline().count

    with StepGuard('02 clamshell shells'):
        sw = pv('stick_w')
        sh = pv('stick_h')
        sd = pv('stick_d')
        jh = pv('joy_h')
        jcz = pv('joy_center_z')
        bw = pv('btn_unit_w')
        bh = pv('btn_unit_h')
        bd = pv('btn_unit_d')
        bp = pv('btn_pitch')
        bch = pv('btn_cap_h')
        boz = pv('btn_offset_z')
        sg = pv('stack_gap')
        cph = pv('cable_pocket_h')
        wall = pv('wall')
        clr_xy = pv('clr_xy')
        clr_f = pv('clr_front')
        clr_t = pv('clr_top')
        bpg = pv('back_plunger_gap')
        jod = pv('joy_opening_d')
        pd = pv('plunger_d')
        pclr = pv('plunger_clr')
        h_pin = pv('hinge_pin_d')
        h_od = pv('hinge_od')
        l_pad = pv('latch_pad_t')
        l_hd = pv('latch_hole_d')
        l_hp = pv('latch_hole_pitch')

        # Derived cavity and outer bounds (mm)
        in_x = sw / 2.0 + clr_xy                     # 14.0
        out_x = in_x + wall                          # 17.0
        in_z0 = -cph                                 # -14.0
        in_z1 = sh + jh + clr_t                      # 80.0
        out_z0 = in_z0 - wall                        # -17.0
        out_z1 = in_z1 + wall                        # 83.0
        out_h = out_z1 - out_z0                      # 100.0
        in_h = in_z1 - in_z0                         # 94.0

        in_yf = -(sd + clr_f)                        # -17.0
        out_yf = in_yf - wall                        # -20.0
        in_yb = sg + bd + bch + bpg                  # 12.5
        out_yb = in_yb + wall                        # 15.5

        z_btn_low = boz + bh / 2.0 - bp / 2.0        # 18.0
        z_btn_high = boz + bh / 2.0 + bp / 2.0       # 42.0
        z_joy = sh + jcz                             # 63.0

        hinge_cx = -(out_x + h_od / 2.0)             # -21.0
        latch_zc = 33.0                              # mid-height for draw latch

        # ==============================================================
        # FRONT SHELL (Y in [out_yf, 0])
        # ==============================================================
        occ_f = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cf = occ_f.component
        cf.name = 'Front Shell'

        # 1. Outer block
        pl_z0 = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % out_z0, name='pl front z0')
        sk = cf.sketches.add(pl_z0)
        sk.name = 'sk front outer'
        add_poly(sk, _rect_xy(-out_x, out_x, out_yf, 0.0, out_z0))
        f = extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % out_h, (0, 0, 1), name='front outer')
        bf = f.bodies.item(0)
        bf.name = 'Front Shell'

        # 2. Inner cavity cut (from Z = in_z0 to in_z1, Y = in_yf to 0)
        pl_iz0 = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % in_z0, name='pl front in z0')
        sk = cf.sketches.add(pl_iz0)
        sk.name = 'sk front cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, in_yf, 0.0, in_z0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h, (0, 0, 1), participants=[bf], name='front cavity')

        # 3. Joystick circular opening through front wall (X = 0, Z = z_joy)
        pl_fw = offset_y_plane(cf, '%f mm' % out_yf, name='pl front outer face')
        sk = cf.sketches.add(pl_fw)
        sk.name = 'sk front joy opening'
        add_circle(sk, (0.0, out_yf, z_joy), jod, 'joy_opening_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (wall + 2.0), (0, 1, 0), participants=[bf], name='front joy opening')

        # 4. Internal side retention rails in Front Shell (0.4 mm clearance from M5StickS3 X = ±12)
        for side_name, x0, x1 in [('left', -in_x, -(sw / 2.0 + 0.4)), ('right', sw / 2.0 + 0.4, in_x)]:
            pl_rail = offset_plane(cf, cf.xYConstructionPlane, '4 mm', name='pl front rail %s' % side_name)
            sk = cf.sketches.add(pl_rail)
            sk.name = 'sk front rail %s' % side_name
            add_poly(sk, _rect_xy(x0, x1, -sd + 1.0, -0.2, 4.0))
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '40 mm', (0, 0, 1), participants=[bf], name='front rail %s' % side_name)

        # 5. Hinge knuckles on -X (2 outer knuckles: Z=[10, 24] and Z=[42, 56])
        for idx, (kz0, kz1) in enumerate([(10.0, 24.0), (42.0, 56.0)]):
            pl_k = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % kz0, name='pl f knuckle %d' % idx)
            # Bridge connecting knuckle to Front Shell (-X wall, Y <= 0)
            sk_b = cf.sketches.add(pl_k)
            sk_b.name = 'sk f hinge bridge %d' % idx
            add_poly(sk_b, _rect_xy(hinge_cx, -out_x + 0.5, -h_od / 2.0, 0.0, kz0))
            extrude(cf, profile_by_area(sk_b), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bf], name='f hinge bridge %d' % idx)
            # Cylindrical knuckle barrel
            sk_c = cf.sketches.add(pl_k)
            sk_c.name = 'sk f hinge cyl %d' % idx
            add_circle(sk_c, (hinge_cx, 0.0, kz0), h_od, 'hinge_od')
            extrude(cf, profile_by_area(sk_c), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bf], name='f hinge cyl %d' % idx)

        # Cut M3 hinge pin through-hole in Front Shell knuckles
        pl_pin = offset_plane(cf, cf.xYConstructionPlane, '8 mm', name='pl f hinge pin')
        sk = cf.sketches.add(pl_pin)
        sk.name = 'sk f hinge hole'
        add_circle(sk, (hinge_cx, 0.0, 8.0), h_pin, 'hinge_pin_d')
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '52 mm', (0, 0, 1), participants=[bf], name='f hinge hole')

        # 6. Bought draw latch mounting pad on +X (Y in [-16, -1], Z in [22, 44])
        pl_rx = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % out_x, name='pl f latch x')
        sk = cf.sketches.add(pl_rx)
        sk.name = 'sk f latch pad'
        add_poly(sk, _rect_yz(-16.0, -1.0, latch_zc - 11.0, latch_zc + 11.0, out_x))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                'latch_pad_t', (1, 0, 0), participants=[bf], name='f latch pad')

        pl_rxe = offset_plane(cf, cf.yZConstructionPlane, '%f mm' % (out_x + l_pad), name='pl f latch face')
        for idx, zh in enumerate([latch_zc - l_hp / 2.0, latch_zc + l_hp / 2.0]):
            sk = cf.sketches.add(pl_rxe)
            sk.name = 'sk f latch hole %d' % idx
            add_circle(sk, (out_x + l_pad, -8.5, zh), l_hd, 'latch_hole_d')
            extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (l_pad + wall + 1.0), (-1, 0, 0), participants=[bf], name='f latch hole %d' % idx)

        # 7. Wrist strap lug on bottom (-Z) of Front Shell
        pl_bot = offset_plane(cf, cf.xYConstructionPlane, '%f mm' % out_z0, name='pl strap top')
        sk = cf.sketches.add(pl_bot)
        sk.name = 'sk wrist strap lug'
        add_poly(sk, _rect_xy(-9.0, 9.0, -14.0, -6.0, out_z0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '10 mm', (0, 0, -1), participants=[bf], name='wrist strap lug')

        # Cut slot through wrist strap lug along Y
        pl_s = offset_y_plane(cf, '-15 mm', name='pl strap slot')
        sk = cf.sketches.add(pl_s)
        sk.name = 'sk strap slot'
        add_poly(sk, _rect_xz(-5.0, 5.0, out_z0 - 7.0, out_z0 - 2.0, -15.0))
        extrude(cf, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '12 mm', (0, 1, 0), participants=[bf], name='wrist strap slot')

        # ==============================================================
        # BACK SHELL (Y in [0, out_yb])
        # ==============================================================
        occ_b = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        cb = occ_b.component
        cb.name = 'Back Shell'

        # 1. Outer block
        pl_bz0 = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % out_z0, name='pl back z0')
        sk = cb.sketches.add(pl_bz0)
        sk.name = 'sk back outer'
        add_poly(sk, _rect_xy(-out_x, out_x, 0.0, out_yb, out_z0))
        f = extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    '%f mm' % out_h, (0, 0, 1), name='back outer')
        bb = f.bodies.item(0)
        bb.name = 'Back Shell'

        # 2. Inner cavity cut (Z = in_z0 to in_z1, Y = 0 to in_yb)
        pl_biz0 = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % in_z0, name='pl back in z0')
        sk = cb.sketches.add(pl_biz0)
        sk.name = 'sk back cavity'
        add_poly(sk, _rect_xy(-in_x, in_x, 0.0, in_yb, in_z0))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % in_h, (0, 0, 1), participants=[bb], name='back cavity')

        # 3. Two back button plunger openings (diameter = plunger_d + 2*plunger_clr)
        pl_bw = offset_y_plane(cb, '%f mm' % out_yb, name='pl back outer face')
        hole_d = pd + 2.0 * pclr
        for label, zb in [('lower', z_btn_low), ('upper', z_btn_high)]:
            sk = cb.sketches.add(pl_bw)
            sk.name = 'sk back btn hole %s' % label
            add_circle(sk, (0.0, out_yb, zb), hole_d, 'plunger_d + 2 * plunger_clr')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (wall + 2.0), (0, -1, 0), participants=[bb], name='back btn hole %s' % label)

        # 4. Internal side retention rails for Dual Button Unit (0.4 mm X clearance)
        for side_name, x0, x1 in [('left', -in_x, -(bw / 2.0 + 0.4)), ('right', bw / 2.0 + 0.4, in_x)]:
            pl_r = offset_plane(cb, cb.xYConstructionPlane, 'btn_offset_z', name='pl back rail %s' % side_name)
            sk = cb.sketches.add(pl_r)
            sk.name = 'sk back rail %s' % side_name
            add_poly(sk, _rect_xy(x0, x1, sg, sg + bd, boz))
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    'btn_unit_h', (0, 0, 1), participants=[bb], name='back rail %s' % side_name)

        # 5. Center hinge knuckle on -X (Z = [24.5, 41.5], 0.5 mm clearance from Front knuckles)
        kz0, kz1 = 24.5, 41.5
        pl_bk = offset_plane(cb, cb.xYConstructionPlane, '%f mm' % kz0, name='pl b knuckle')
        sk_bb = cb.sketches.add(pl_bk)
        sk_bb.name = 'sk b hinge bridge'
        add_poly(sk_bb, _rect_xy(hinge_cx, -out_x + 0.5, 0.0, h_od / 2.0, kz0))
        extrude(cb, profile_by_area(sk_bb), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bb], name='b hinge bridge')

        sk_bc = cb.sketches.add(pl_bk)
        sk_bc.name = 'sk b hinge cyl'
        add_circle(sk_bc, (hinge_cx, 0.0, kz0), h_od, 'hinge_od')
        extrude(cb, profile_by_area(sk_bc), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                '%f mm' % (kz1 - kz0), (0, 0, 1), participants=[bb], name='b hinge cyl')

        sk_bh = cb.sketches.add(pl_bk)
        sk_bh.name = 'sk b hinge hole'
        add_circle(sk_bh, (hinge_cx, 0.0, kz0), h_pin, 'hinge_pin_d')
        extrude(cb, profile_by_area(sk_bh), adsk.fusion.FeatureOperations.CutFeatureOperation,
                '%f mm' % (kz1 - kz0 + 2.0), (0, 0, 1), participants=[bb], name='b hinge hole')

        # 6. Bought draw latch keeper pad on +X (Y in [1, 14], Z in [22, 44])
        pl_bx = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % out_x, name='pl b latch x')
        sk = cb.sketches.add(pl_bx)
        sk.name = 'sk b latch pad'
        add_poly(sk, _rect_yz(1.0, 14.0, latch_zc - 11.0, latch_zc + 11.0, out_x))
        extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                'latch_pad_t', (1, 0, 0), participants=[bb], name='b latch pad')

        pl_bxe = offset_plane(cb, cb.yZConstructionPlane, '%f mm' % (out_x + l_pad), name='pl b latch face')
        for idx, zh in enumerate([latch_zc - l_hp / 2.0, latch_zc + l_hp / 2.0]):
            sk = cb.sketches.add(pl_bxe)
            sk.name = 'sk b latch hole %d' % idx
            add_circle(sk, (out_x + l_pad, 7.5, zh), l_hd, 'latch_hole_d')
            extrude(cb, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                    '%f mm' % (l_pad + wall + 1.0), (-1, 0, 0), participants=[bb], name='b latch hole %d' % idx)

        design.activateRootComponent()

    group_since(start, '02 clamshell shells')
    for label, _occ, b in visible_solids():
        log(label, 'vol=', round(volume_mm3(b), 1), 'bbox=', bbox_mm(b))
