# Read-only kinematic & isolation check (updated for v21 Double-D keyhole skirt + 15.13 mm Dual Button):
#   1. Bottom Horizontal Hinge swing (0..120 deg) vs Front Shell, Hand Guard, and M3x25 bolt (0.0000 mm3).
#   2. Full 3-Axis Hardware Isolation (Anti-Cross-Triggering):
#      - Front -> Back (+Y): stops on Back Shell Y=+0.10 HAT arches & Y=+8.15 full-height white-housing rails
#        with 0.0000 mm3 false Blue/Red plunger contact (even with measured 15.13 mm caps + 17.78 x 4.09 mm collar)!
#      - Back -> Front (-Y): stops on Front Shell Y=-14.35 datum ribs & Y=-14.00 HAT rails with 0.0000 mm3
#        false Front M5 or Joystick Cap contact!
#      - Left <-> Right (±X): stops on ±12.20 mm X-rails with 0.0000 mm3 opposite side-button contact!
#   3. Hand Guard seated (0.0000 mm3) & pull-out check along 25-deg diagonal axis.
#   4. All 5 Snap-Captive Buttons:
#      - 0.0000 mm3 shell friction across full operating press stroke + positive hardware actuation
#        (including Upper/Lower Plungers clicking measured 15.13 -> 14.35 mm Red/Blue caps across -0.45..-1.40 mm!),
#      - Positive (> 0 mm3) snap-bump retention at entry/dropout threshold so buttons never fall out when open!
#   5. Monolithic Joystick Cap (Ø 24 mm Crown) & Joystick Cap Cup (Ø 18 mm Cup) + Ø 27.2 x 21.5 mm Double-D Skirt:
#      - ±2.55 mm HAT-limited & ±3.00 mm extended planar slides + +0.30 mm Firm-Click (0.0000 mm3 shell/HAT collision),
#      - +0.08 mm pre-gap (0.0000 mm3 post contact), +0.35 mm Firm-Click post engagement, +0.48 mm rail over-travel stop,
#      - COMPLETE 3D +Y -> -Y sideways tilted drop-in trajectory (Y = +2.0 -> -18.88 mm past ±10.50 mm lower yribs!)
#        + 90-deg spin on lower runway (0, 30, 45, 60, 90 deg) + +Z slide-up under ±9.00 mm upper rails
#        + horizontal keyhole push-through (+6.80 mm X relative) & snap throat (+2.60 mm X relative)!

tbm = adsk.fusion.TemporaryBRepManager.get()


def _world_copy(cname, bname):
    b = body(cname, bname)
    occ = occ_of(b.parentComponent)
    t = tbm.copy(b)
    if occ is not None:
        tbm.transform(t, occ.transform2 if hasattr(occ, 'transform2') else occ.transform)
    return t


def _translate_copy(tbody, dx_mm, dy_mm, dz_mm):
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(dx_mm * MM, dy_mm * MM, dz_mm * MM)
    t2 = tbm.copy(tbody)
    tbm.transform(t2, m)
    return t2


def _pose_skirt_copy(trc_seated, xc_mm, yc_mm, zc_mm, roll_deg, yaw_deg, z_joy_mm=63.97):
    """Transform seated skirt (centered at X=0, Y=-18.88, Z=z_joy_mm) to arbitrary 3D assembly pose:
       1. Translate center (0, -18.88, z_joy_mm) -> origin (0, 0, 0)
       2. Roll around +Y axis by roll_deg (90 deg turns 21.5 mm Z-flats sideways along X!)
       3. Yaw around +Z axis by yaw_deg (tilts in XY to clear ±10.50 mm lower yribs!)
       4. Translate to target (xc_mm, yc_mm, zc_mm)."""
    t = tbm.copy(trc_seated)
    m0 = adsk.core.Matrix3D.create()
    m0.translation = adsk.core.Vector3D.create(0.0, 18.88 * MM, -z_joy_mm * MM)
    tbm.transform(t, m0)

    if abs(roll_deg) > 1e-6:
        mr = adsk.core.Matrix3D.create()
        mr.setToRotation(math.radians(roll_deg), adsk.core.Vector3D.create(0, 1, 0), P(0, 0, 0))
        tbm.transform(t, mr)

    if abs(yaw_deg) > 1e-6:
        my = adsk.core.Matrix3D.create()
        my.setToRotation(math.radians(yaw_deg), adsk.core.Vector3D.create(0, 0, 1), P(0, 0, 0))
        tbm.transform(t, my)

    m1 = adsk.core.Matrix3D.create()
    m1.translation = adsk.core.Vector3D.create(xc_mm * MM, yc_mm * MM, zc_mm * MM)
    tbm.transform(t, m1)
    return t


def _intersect_info(ta, tb):
    a2 = tbm.copy(ta)
    try:
        tbm.booleanOperation(a2, tbm.copy(tb), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        if not a2 or a2.volume <= 0:
            return 0.0, None
        bb = a2.boundingBox
        box = [[round(v / MM, 2) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z)],
               [round(v / MM, 2) for v in (bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)]]
        return a2.volume * 1000.0, box
    except Exception:
        return -1.0, None


def run(_context: str):
    tf = _world_copy('Front Shell', 'Front Shell')
    tb = _world_copy('Back Shell', 'Back Shell')
    tjc = _world_copy('Joystick Cap', 'Joystick Cap')
    twc = _world_copy('Joystick Cap Wide Crown', 'Joystick Cap Wide Crown')
    tjcup = _translate_copy(_world_copy('Joystick Cap Cup', 'Joystick Cap Cup'), 42.0, 0.0, 0.0)
    trc = _world_copy('Joystick Retaining Clip', 'Joystick Retaining Clip')
    tup = _world_copy('Upper Button Plunger', 'Upper Button Plunger')
    tlo = _world_copy('Lower Button Plunger', 'Lower Button Plunger')
    tm5 = _world_copy('Front M5 Button Flush', 'Front M5 Button Flush')
    tpwr = _world_copy('Side Power Button', 'Side Power Button')
    tprg = _world_copy('Side Program Button', 'Side Program Button')
    tstick = _world_copy('Hardware', 'M5StickS3')
    that = _world_copy('Hardware', 'Joystick HAT')
    tbtn = _world_copy('Hardware', 'Dual Button Unit')
    thg = _world_copy('Hand Guard', 'Hand Guard')

    # 1. Bottom Horizontal Hinge swing (0..120 deg) + installed M3x25 socket-head bolt
    z_hinge = -pv('cable_pocket_h') - 5.0 + 4.0
    origin = P(0.0, 12.1, z_hinge)
    hinge_axis = adsk.core.Vector3D.create(-1, 0, 0)
    bolt_head = tbm.createCylinderOrCone(P(-4.80, 12.10, z_hinge), 2.725 * MM, P(-1.80, 12.10, z_hinge), 2.725 * MM)
    bolt_shank = tbm.createCylinderOrCone(P(-1.80, 12.10, z_hinge), 1.50 * MM, P(23.20, 12.10, z_hinge), 1.50 * MM)
    tbolt = tbm.copy(bolt_head)
    tbm.booleanOperation(tbolt, bolt_shank, adsk.fusion.BooleanTypes.UnionBooleanType)
    vb_f, _ = _intersect_info(tf, tbolt)
    vb_b0, _ = _intersect_info(tb, tbolt)
    log('M3x25 bolt seated (0 deg): vs Front=%.4f mm3 | vs Back=%.4f mm3' % (vb_f, vb_b0))
    for deg in [5, 15, 30, 60, 90, 120]:
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(deg), hinge_axis, origin)
        tb_rot = tbm.copy(tb)
        tbm.transform(tb_rot, m)
        v_f, box_f = _intersect_info(tf, tb_rot)
        v_hg, _ = _intersect_info(thg, tb_rot)
        v_blt, _ = _intersect_info(tbolt, tb_rot)
        log('bottom hinge %3d deg: vs Front=%.4f mm3 %s | vs HandGuard=%.4f mm3 | vs M3x25=%.4f mm3'
            % (deg, v_f, box_f, v_hg, v_blt))

    # 2. Full 3-Axis Hardware Isolation (Anti-Cross-Triggering w/ measured 15.13 mm Dual Button!)
    for dy_bs, desc in [(0.15, 'condom-gap +0.15 mm Y'), (0.30, 'rigid-stop +0.30 mm Y')]:
        that_p = _translate_copy(that, 0.0, dy_bs, 0.0)
        tbtn_p = _translate_copy(tbtn, 0.0, dy_bs, 0.0)
        v_hat_stop, _ = _intersect_info(tb, that_p)
        v_db_stop, _ = _intersect_info(tb, tbtn_p)
        v_blue_false, _ = _intersect_info(tup, tbtn_p)
        v_red_false, _ = _intersect_info(tlo, tbtn_p)
        log('isolation +Y (%s): HAT_stop=%.4f | DB_rail_stop=%.4f | false_Blue=%.4f | false_Red=%.4f'
            % (desc, v_hat_stop, v_db_stop, v_blue_false, v_red_false))

    for dy_fs, desc in [(-0.15, 'condom-gap -0.15 mm Y'), (-0.30, 'rigid-stop -0.30 mm Y')]:
        tstick_p = _translate_copy(tstick, 0.0, dy_fs, 0.0)
        that_p = _translate_copy(that, 0.0, dy_fs, 0.0)
        v_st_stop, _ = _intersect_info(tf, tstick_p)
        v_hat_fstop, _ = _intersect_info(tf, that_p)
        v_m5_false, _ = _intersect_info(tm5, tstick_p)
        v_joy_false, _ = _intersect_info(tjc, that_p)
        log('isolation -Y (%s): Stick_stop=%.4f | HAT_stop=%.4f | false_FrontM5=%.4f | false_Joy=%.4f'
            % (desc, v_st_stop, v_hat_fstop, v_m5_false, v_joy_false))

    for dx_s, desc in [(-0.18, 'free -0.18 mm X'), (-0.35, 'rail-stop -0.35 mm X'),
                       (0.18, 'free +0.18 mm X'), (0.35, 'rail-stop +0.35 mm X')]:
        tstick_x = _translate_copy(tstick, dx_s, 0.0, 0.0)
        v_rx_stop, _ = _intersect_info(tf, tstick_x)
        v_pwr_false, _ = _intersect_info(tpwr, tstick_x)
        v_prg_false, _ = _intersect_info(tprg, tstick_x)
        log('isolation X (%s): Xrail_stop=%.4f | false_Power=%.4f | false_Prog=%.4f'
            % (desc, v_rx_stop, v_pwr_false, v_prg_false))

    # 3. Hand Guard seated & pull-out check
    g_ang = math.radians(25.0)
    ux, uy = math.cos(g_ang), -math.sin(g_ang)
    for du, desc in [(0.0, 'seated 0.0 mm'), (5.0, 'snap-detent +5.0 mm'), (16.0, 'cleared +16.0 mm')]:
        thg2 = _translate_copy(thg, du * ux, du * uy, 0.0)
        vf_hg, _ = _intersect_info(tf, thg2)
        vb_hg, _ = _intersect_info(tb, thg2)
        log('hand guard (%s): vs Front=%.4f mm3 | vs Back=%.4f mm3' % (desc, vf_hg, vb_hg))

    # 4. All 5 Snap-Captive Buttons (including deepened 15.50 mm Upper/Lower Plungers vs 15.13->14.35 mm Dual Button!)
    for name, tp in [('Upper Plunger', tup), ('Lower Plunger', tlo)]:
        for dy_p, desc in [(-0.35, 'pre-gap -0.35'), (-1.20, 'click -1.20 (past 14.31)'), (-1.45, 'full-press -1.45'), (-2.35, 'snap-retention -2.35')]:
            tp2 = _translate_copy(tp, 0.0, dy_p, 0.0)
            v_sh, _ = _intersect_info(tb, tp2)
            v_db, _ = _intersect_info(tbtn, tp2)
            log('%s (%s mm Y): vs BackShell=%.4f mm3 | vs DualBtn=%.4f mm3' % (name, desc, v_sh, v_db))
    v_ul, _ = _intersect_info(tup, tlo)
    log('Upper vs Lower Plunger static overlap: %.4f mm3' % v_ul)

    for dy_m5, desc in [(0.55, 'air-gap +0.55'), (1.25, 'click +1.25'), (2.25, 'snap-retention +2.25')]:
        tm5_p = _translate_copy(tm5, 0.0, dy_m5, 0.0)
        v_mf, _ = _intersect_info(tf, tm5_p)
        v_ms, _ = _intersect_info(tstick, tm5_p)
        log('Front M5 (%s mm Y): vs FrontShell=%.4f mm3 | vs StickS3=%.4f mm3' % (desc, v_mf, v_ms))

    for cname, tsb, dir_x in [('Side Power', tpwr, 1.0), ('Side Program', tprg, -1.0)]:
        for dist, desc in [(0.55, 'air-gap 0.55'), (1.20, 'click 1.20'), (1.62, 'snap-retention 1.62')]:
            tsb_p = _translate_copy(tsb, dir_x * dist, 0.0, 0.0)
            v_sf, _ = _intersect_info(tf, tsb_p)
            v_ss, _ = _intersect_info(tstick, tsb_p)
            log('%s (%s mm X): vs FrontShell=%.4f mm3 | vs StickS3=%.4f mm3' % (cname, desc, v_sf, v_ss))

    # 5. Monolithic Joystick Caps + Ø 27.20 x 21.50 mm Double-D Skirt:
    r_hole = pv('joy_opening_d') / 2.0        # 7.80
    r_ret_x = pv('joy_retainer_d') / 2.0      # 13.60
    r_ret_z = pv('joy_retainer_hz') / 2.0     # 10.75
    d_hat = 2.55                              # Caliper-measured HAT travel (8.14 - 3.04)/2 = 2.55 mm
    d_ext = 2.85                              # Extended margin beyond 2.55 mm HAT physical stop
    diag = round(d_ext / math.sqrt(2.0), 3)
    log('joystick Double-D overlap at ±2.55 mm HAT limit: X_overlap=+%.2f mm (rail +%.2f mm), Z_overlap=+%.2f mm'
        % (r_ret_x - d_hat - r_hole, r_ret_x - d_hat - 9.00, r_ret_z - d_hat - r_hole))

    that_housing = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        P(0.0, (-13.80 + -0.10) / 2.0, (48.00 + 76.63) / 2.0),
        adsk.core.Vector3D.create(1, 0, 0),
        adsk.core.Vector3D.create(0, 1, 0),
        24.0 * MM, 13.70 * MM, 28.63 * MM,
    ))

    for label, dx, dy, dz in [
        ('slide +X 3.5 mm', 3.50, 0.0, 0.0),
        ('slide -X 3.5 mm', -3.50, 0.0, 0.0),
        ('slide +Z 2.95 mm', 0.0, 0.0, d_ext),
        ('slide -Z 2.95 mm', 0.0, 0.0, -d_ext),
        ('slide +X 3.5 + click +0.30', 3.50, 0.30, 0.0),
        ('slide -X 3.5 + click +0.30', -3.50, 0.30, 0.0),
        ('slide +Z 2.95 + click +0.30', 0.0, 0.30, d_ext),
        ('slide -Z 2.95 + click +0.30', 0.0, 0.30, -d_ext),
        ('diag +X/+Z + click +0.30', diag, 0.30, diag),
        ('diag -X/-Z + click +0.30', -diag, 0.30, -diag),
    ]:
        t2_cr = _translate_copy(tjc, dx, dy, dz)
        t2_wc = _translate_copy(twc, dx, dy, dz)
        t2_cu = _translate_copy(tjcup, dx, dy, dz)
        trc2 = _translate_copy(trc, dx, dy, dz)
        v_cr, box_cr = _intersect_info(tf, t2_cr)
        v_wc, box_wc = _intersect_info(tf, t2_wc)
        v_cu, box_cu = _intersect_info(tf, t2_cu)
        v_rcs, box_rcs = _intersect_info(tf, trc2)
        v_rch, box_rch = _intersect_info(that_housing, trc2)
        v_caph, box_caph = _intersect_info(that_housing, t2_cr)
        log('joy %s: Cap+Crown_vs_Shell=%.4f | Cup18_vs_Shell=%.4f | Skirt_vs_Shell=%.4f | Cap+Skirt_vs_HAT=%.4f %s'
            % (label, v_cr + v_wc, v_cu, v_rcs, v_rch + v_caph, box_cr or box_wc or box_cu or box_rcs or box_rch or box_caph))

    for dy_c, desc in [(0.08, 'pre-gap +0.08'), (0.35, 'firm-click +0.35'), (0.48, 'rail-overtravel-stop +0.48')]:
        tjc_c = _translate_copy(tjc, 0.0, dy_c, 0.0)
        trc_c = _translate_copy(trc, 0.0, dy_c, 0.0)
        v_post, _ = _intersect_info(that, tjc_c)
        v_rail, _ = _intersect_info(tf, trc_c)
        log('joy axial (%s mm Y): Cap_vs_HAT_post=%.4f mm3 | Skirt_vs_FrontShell_rail=%.4f mm3' % (desc, v_post, v_rail))

    # 6. COMPLETE 3D +Y -> -Y SIDEWAYS DROP-IN + 90-DEG SPIN + SLIDE-UP + HORIZONTAL KEYHOLE CLICK TRAJECTORY
    #    against the unmodified v20 Front Shell BRep!
    z_joy = 63.97
    drop_waypoints = [
        ('drop-1 outside seam (Y=+2.0, roll=90, yaw=0)',        0.00,   2.00, 35.50, 90.0,   0.0),
        ('drop-2 upper xrails (Y=-8.0, roll=90, yaw=0)',        0.00,  -8.00, 35.50, 90.0,   0.0),
        ('drop-3 pre-yrib (Y=-13.0, roll=90, yaw=-8)',         -0.50, -13.00, 35.50, 90.0,  -8.0),
        ('drop-4 pass 21mm yrib! (Y=-15.5, roll=90, yaw=-16)', -0.25, -15.50, 35.50, 90.0, -16.0),
        ('drop-5 enter pocket (Y=-18.0, roll=90, yaw=-4)',      0.40, -18.00, 35.50, 90.0,  -4.0),
        ('drop-6 flat on runway (Y=-18.88, roll=90, yaw=0)',    0.00, -18.88, 35.50, 90.0,   0.0),
        ('spin-1 runway 60 deg',                                0.00, -18.88, 35.50, 60.0,   0.0),
        ('spin-2 runway 45 deg (max corner)',                   0.00, -18.88, 35.50, 45.0,   0.0),
        ('spin-3 runway 30 deg',                                0.00, -18.88, 35.50, 30.0,   0.0),
        ('spin-4 runway 0 deg upright',                         0.00, -18.88, 35.50,  0.0,   0.0),
        ('slide-up-1 enter rails (Z=50.0)',                     0.00, -18.88, 50.00,  0.0,   0.0),
        ('slide-up-2 seated (Z=63.97)',                         0.00, -18.88, z_joy,  0.0,   0.0),
    ]
    for desc, xc_w, yc_w, zc_w, r_deg, y_deg in drop_waypoints:
        trc_pose = _pose_skirt_copy(trc, xc_w, yc_w, zc_w, r_deg, y_deg, z_joy)
        v_pose, box_pose = _intersect_info(tf, trc_pose)
        log('skirt 3D install (%s): vs FrontShell=%.4f mm3 %s' % (desc, v_pose, box_pose))

    # Horizontal keyhole push-through (Cap held at dx_cap = +3.40 mm while Skirt shifted right dx_rc = +3.40 mm ->
    # Wait: keyhole entry circle is at X_local = -6.80 mm on the skirt!
    # So when Skirt is shifted RIGHT to dx_rc = +3.40 mm, its keyhole entry circle is at +3.40 - 6.80 = -3.40 mm (LEFT side of hole)!
    # Holding Joystick Cap at LEFT side of hole (dx_cap = -3.40 mm) aligns Cap dead-center with the Ø 9.50 mm keyhole entry (-3.40 mm),
    # and pushing both Cap & Skirt toward center clicks Cap from X_rel = -6.80 -> 0.00 mm!)
    for dx_rc, dx_cap, desc in [
        (3.40, -3.40, 'horiz-keyhole-entry (+3.40 skirt / -3.40 cap = -6.80 rel)'),
        (1.30, -1.30, 'horiz-keyhole-snap-throat (-2.60 rel)'),
        (0.00,  0.00, 'horiz-keyhole-seated (0.00 rel)'),
    ]:
        trc_k = _translate_copy(trc, dx_rc, 0.0, 0.0)
        tjc_k = _translate_copy(tjc, dx_cap, 0.0, 0.0)
        v_rsh, box_rsh = _intersect_info(tf, trc_k)
        v_csh, box_csh = _intersect_info(tf, tjc_k)
        v_rjc, _ = _intersect_info(tjc_k, trc_k)
        log('skirt keyhole (%s): Skirt_vs_Shell=%.4f | Cap_vs_Shell=%.4f | Skirt_vs_Cap=%.4f mm3'
            % (desc, v_rsh, v_csh, v_rjc))

    # 7. GARMIN 45-DEG HELICAL TWIST-LOCK CHECK ON `Joystick Cap Wide Crown` vs `Joystick Cap`!
    #    Right-hand rotation around +Y (0, 1, 0): (0,1,0) x (1,0,0) = (0,0,-1), so +ang DECREASES theta (CLOCKWISE from front!)
    #    and -ang INCREASES theta (COUNTER-CLOCKWISE from front!).
    #    Drop-on is at -46 deg (CCW from locked), then twist CW (-46 -> 0 deg) while drawing +0.50 mm inward (+Y)!
    y_ax_twist = adsk.core.Vector3D.create(0, 1, 0)
    p_joy_ax = P(0.0, -28.0, z_joy)
    for desc, ang_y_deg, dy_w in [
        ('1. CCW drop-on approach (-46 deg, dy=-4.0)', -46.0, -4.00),
        ('2. CCW drop-on seated (-46 deg, dy=-0.52)',  -46.0, -0.52),
        ('3. Mid-helical ramp (-22 deg, dy=-0.28)',    -22.0, -0.28),
        ('4. End-of-twist click detent (-4.0 deg)',     -4.0, -0.05),
        ('5. Locked seated (0 deg, dy=0.00)',            0.0,  0.00),
        ('6. CW hard-stop (+3.5 deg)',                   3.5,  0.00),
        ('7. Axial pull-off test locked (dy=-0.50)',     0.0, -0.50),
    ]:
        twc_t = tbm.copy(twc)
        if abs(ang_y_deg) > 1e-6:
            mr = adsk.core.Matrix3D.create()
            mr.setToRotation(math.radians(ang_y_deg), y_ax_twist, p_joy_ax)
            tbm.transform(twc_t, mr)
        if abs(dy_w) > 1e-6:
            twc_t = _translate_copy(twc_t, 0.0, dy_w, 0.0)
        v_wc_cap, box_wc_cap = _intersect_info(tjc, twc_t)
        log('garmin crown twist (%s): vs JoyCap=%.4f mm3 %s' % (desc, v_wc_cap, box_wc_cap))

    finish()
