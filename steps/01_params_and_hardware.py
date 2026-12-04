# Step 01: Create user parameters and simplified M5Stack hardware stand-ins.
# Coordinate system:
#   +Z = Up (toward Joystick HAT)
#   -Y = Front (thumb / Joystick face)
#   +Y = Back (fingers / Dual Button face)
#   X  = Left (-X, hinge) / Right (+X, draw latch)
#   Y = 0 is the clamshell split plane; Z = 0 is the bottom of M5StickS3.


def _rect_pts(x0, x1, y0, y1, z=0.0):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def _rect_xz(x0, x1, z0, z1, y=0.0):
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


def run(_context: str):
    need_write('Step 01 creates parameters and hardware stand-in bodies')
    start = timeline().count

    with StepGuard('01 params and hardware'):
        # ---- Datasheet dimensions (M5Stack) ----
        ensure_param('stick_w', '24 mm', comment='DATASHEET: M5StickS3 width (X)')
        ensure_param('stick_h', '48 mm', comment='DATASHEET: M5StickS3 height (Z)')
        ensure_param('stick_d', '15 mm', comment='DATASHEET: M5StickS3 depth (Y)')

        ensure_param('joy_w', '24 mm', comment='DATASHEET: Joystick HAT width (X)')
        ensure_param('joy_h', '30 mm', comment='DATASHEET: Joystick HAT height (Z)')
        ensure_param('joy_d', '15 mm', comment='ESTIMATE: Joystick HAT body depth (Y, 17 mm overall w/ stick)')
        ensure_param('joy_center_z', '15 mm', comment='ESTIMATE: Joystick shaft Z above StickS3 top')
        ensure_param('joy_shaft_d', '4.5 mm', comment='ESTIMATE: Joystick shaft diameter')
        ensure_param('joy_shaft_len', '7 mm', comment='ESTIMATE: Joystick shaft protrusion in -Y')

        ensure_param('btn_unit_w', '24 mm', comment='DATASHEET: Mini Dual Button Unit width (X)')
        ensure_param('btn_unit_h', '48 mm', comment='DATASHEET: Mini Dual Button Unit height (Z)')
        ensure_param('btn_unit_d', '8 mm', comment='DATASHEET: Mini Dual Button Unit body depth (Y)')
        ensure_param('btn_pitch', '24 mm', comment='DATASHEET: Center-to-center spacing of Red/Blue buttons')
        ensure_param('btn_cap_d', '6.5 mm', comment='ESTIMATE: Dual Button native cap diameter (6-7 mm)')
        ensure_param('btn_cap_h', '2.5 mm', comment='ESTIMATE: Dual Button native cap protrusion in +Y')

        # ---- Ergonomic & layout parameters ----
        ensure_param('btn_offset_z', '6 mm', comment='ERGONOMIC PARAM: Dual Button Unit bottom Z offset for hand fit')
        ensure_param('stack_gap', '1 mm', comment='Clearance between M5StickS3 back and Dual Button Unit front')
        ensure_param('cable_pocket_h', '14 mm', comment='ESTIMATE: Bottom internal pocket for Grove HY2.0-4P cable loop + balloon neck')

        # ---- Enclosure & printing parameters (PETG, 0.4 mm nozzle) ----
        ensure_param('wall', '3 mm', comment='Shell wall thickness (PETG cold-weather sturdy)')
        ensure_param('clr_xy', '2 mm', comment='Side clearance for latex balloon + print tolerance')
        ensure_param('clr_front', '2 mm', comment='Front clearance for latex balloon')
        ensure_param('clr_top', '2 mm', comment='Top clearance for latex balloon')
        ensure_param('back_plunger_gap', '1 mm', comment='Space between native button tip and inner back wall for balloon + plunger flange')

        # ---- Control & hardware parameters ----
        ensure_param('joy_opening_d', '18 mm', comment='Front shell opening diameter for full joystick deflection')
        ensure_param('joy_cap_d', '24 mm', comment='Glove-friendly 3D-printed joystick thumb cap diameter')
        ensure_param('joy_cap_h', '11 mm', comment='Glove-friendly joystick cap height')
        ensure_param('plunger_d', '15 mm', comment='Glove-friendly back button plunger diameter')
        ensure_param('plunger_clr', '0.4 mm', comment='Radial clearance for plunger in back shell hole')
        ensure_param('plunger_protrusion', '6 mm', comment='Plunger protrusion past outer back shell face')

        ensure_param('hinge_pin_d', '3.3 mm', comment='Through-hole for M3 stainless hinge screw')
        ensure_param('hinge_od', '8 mm', comment='Outer diameter of printed hinge knuckles')
        ensure_param('latch_pad_t', '3 mm', comment='Thickness of flat latch mounting pads on +X')
        ensure_param('latch_hole_d', '2.7 mm', comment='ESTIMATE: M2.5 mounting holes for bought mini draw latch')
        ensure_param('latch_hole_pitch', '12 mm', comment='ESTIMATE: Z spacing of latch mounting holes')

        # Create Hardware component
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        hw = occ.component
        hw.name = 'Hardware'

        sw = pv('stick_w')
        sh = pv('stick_h')
        sd = pv('stick_d')
        jw = pv('joy_w')
        jh = pv('joy_h')
        jd = pv('joy_d')
        jcz = pv('joy_center_z')
        jsd = pv('joy_shaft_d')
        jsl = pv('joy_shaft_len')
        bw = pv('btn_unit_w')
        bh = pv('btn_unit_h')
        bd = pv('btn_unit_d')
        bp = pv('btn_pitch')
        bcd = pv('btn_cap_d')
        bch = pv('btn_cap_h')
        boz = pv('btn_offset_z')
        sg = pv('stack_gap')
        cph = pv('cable_pocket_h')

        # 1. M5StickS3 body: X [-sw/2, sw/2], Y [-sd, 0], Z [0, sh]
        sk = hw.sketches.add(hw.xYConstructionPlane)
        sk.name = 'sk hw stick'
        add_poly(sk, _rect_pts(-sw / 2, sw / 2, -sd, 0.0, 0.0))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'stick_h', (0, 0, 1), name='hw M5StickS3')
        f.bodies.item(0).name = 'M5StickS3'

        # 2. Joystick HAT body: X [-jw/2, jw/2], Y [-jd, 0], Z [sh, sh + jh]
        pl_top = offset_plane(hw, hw.xYConstructionPlane, 'stick_h', name='pl stick top')
        sk = hw.sketches.add(pl_top)
        sk.name = 'sk hw joy body'
        add_poly(sk, _rect_pts(-jw / 2, jw / 2, -jd, 0.0, sh))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'joy_h', (0, 0, 1), name='hw Joystick HAT')
        joy_body = f.bodies.item(0)
        joy_body.name = 'Joystick HAT'

        # Joystick shaft protruding -Y from Y = -jd
        pl_jf = offset_y_plane(hw, '-joy_d', name='pl joy front')
        sk = hw.sketches.add(pl_jf)
        sk.name = 'sk hw joy shaft'
        add_circle(sk, (0.0, -jd, sh + jcz), jsd, 'joy_shaft_d')
        extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                'joy_shaft_len', (0, -1, 0), participants=[joy_body], name='hw Joystick Shaft')

        # 3. Mini Dual Button Unit: X [-bw/2, bw/2], Y [sg, sg + bd], Z [boz, boz + bh]
        pl_btn_z = offset_plane(hw, hw.xYConstructionPlane, 'btn_offset_z', name='pl btn bottom')
        sk = hw.sketches.add(pl_btn_z)
        sk.name = 'sk hw dual btn'
        add_poly(sk, _rect_pts(-bw / 2, bw / 2, sg, sg + bd, boz))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'btn_unit_h', (0, 0, 1), name='hw Dual Button Unit')
        btn_body = f.bodies.item(0)
        btn_body.name = 'Dual Button Unit'

        # Two native button caps protruding +Y from Y = sg + bd
        pl_bb = offset_y_plane(hw, 'stack_gap + btn_unit_d', name='pl btn back')
        z_low = boz + bh / 2.0 - bp / 2.0
        z_high = boz + bh / 2.0 + bp / 2.0
        for label, zb in [('lower', z_low), ('upper', z_high)]:
            sk = hw.sketches.add(pl_bb)
            sk.name = 'sk hw btn %s' % label
            add_circle(sk, (0.0, sg + bd, zb), bcd, 'btn_cap_d')
            extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                    'btn_cap_h', (0, 1, 0), participants=[btn_body], name='hw btn %s' % label)

        # 4. Grove Cable Keepout below Z = 0: X [-10, 10], Y [-12, 8], Z [-cph, 0]
        sk = hw.sketches.add(hw.xYConstructionPlane)
        sk.name = 'sk hw cable keepout'
        add_poly(sk, _rect_pts(-10.0, 10.0, -12.0, 8.0, 0.0))
        f = extrude(hw, profile_by_area(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                    'cable_pocket_h', (0, 0, -1), name='hw Grove Cable Keepout')
        f.bodies.item(0).name = 'Grove Cable Keepout'

        design.activateRootComponent()

    group_since(start, '01 params and hardware')
    for label, _occ, b in visible_solids():
        log(label, 'vol=', round(volume_mm3(b), 1), 'bbox=', bbox_mm(b))
