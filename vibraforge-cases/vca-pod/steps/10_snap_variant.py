# Step 10: VCA pod, variant A "squeeze-release snap" (rectangular), built at the origin.
#   VCA Snap Base (sewn to the shirt): 47.2 x 57.2 x 2.0 flange, 12x Ø2.8 sew holes, 30.6 x 40.6 window the
#     VCA ring (with its retaining lips) passes through, 1.6 locating rim to Z 4.5, and two end posts with a
#     9.8 x 2.05 window each, and a gap in the rim inside each post for the arm to flex into. Prints right
#     side up, no supports (the post windows are short bridges).
#   VCA Snap Cap: holds the unit (back cap against the ceiling, ring face 1.0 below the flange bottom), JST
#     plug bays and v17 dovetail wire channels in both ears, and two 10 mm squeeze arms at the +-Y ends whose
#     outward barbs click into the post windows. Squeeze both arms (about 0.65 mm each, pressed above the
#     posts) to release, lift off. Prints upside down; the only overhang is each barb's 1.3 mm catch face.
# v2: barb 1.3 deep (v1: 0.65, which hooked only 0.45 into the 2.0 post: too little in print), rim gaps.
# v3: 1.7 lower (the back cap is now pushed into the enclosure, see BACK_PUSH); arms hang from Z 15.5.

SB_FLANGE = (47.2, 57.2, 9.0)        # w, l, corner R
SB_WIN = (30.6, 40.6, 5.05)          # the 30 x 40 R4.75 ring bead offset 0.3 all round
SB_RIM = (33.8, 43.8, 6.65)
SB_RIM_TOP = 4.5
POST_HX, POST_Y0, POST_Y1, POST_TOP = 6.5, 24.3, 26.3, 6.5
PWIN_HX, PWIN_Z0, PWIN_Z1 = 4.9, 2.3, 4.35
SB_HOLES = [(sx * 20.8, y) for sx in (1, -1) for y in (-19.5, -6.5, 6.5, 19.5)] + \
           [(sx * 12.0, sy * 25.8) for sx in (1, -1) for sy in (1, -1)]

SC_BODY = (38.2, 48.2, 8.85)         # skirt wall 2.0 around the rim + 0.2
SC_BORE = (34.2, 44.2, 6.85)
SC_BORE_TOP = 5.0
SC_EAR = (20.0, 16.0, 13.8, 3.2)     # centre |X|, w, h, R  -> ears X 12..28
SC_EAR_BOT = 3.2 + DT_DZ             # v17 ear bottom raised with the channel
SC_X_TIP = 28.0
ARM_HX, SLOT_HX, GAP_Y0, ARM_Y0, ARM_Y1 = 5.0, 5.8, 20.9, 22.9, 24.1
ARM_ROOT = SNAP_ARM_ROOT          # 15.5 (v2: 16.0, with the cap 1.7 taller)
BARB_DEPTH = 1.3                     # v1 0.65; hooks BARB_TIP - POST_Y0 = 1.1 into the post (v1 0.45)
BARB_HX, BARB_TIP, BARB_Z0, BARB_Z1 = 4.5, ARM_Y1 + BARB_DEPTH, 2.35, 4.3
# Gap in the base rim inside each post: going on and off, the arm bends in by the hook depth (1.35 at its
# bottom end), past the rim's outer face (Y 21.9, 1.0 inside the arm). The rim stays at the corners and sides.
RIM_GAP_HX = SLOT_HX + 0.5


def build_snap_base(px, py):
    tag = 'snap base'
    c = new_comp('VCA Snap Base')
    xy = c.xYConstructionPlane

    sk = c.sketches.add(xy)
    sk.name = 'sk %s flange' % tag
    f = extrude(c, _add_rounded_rect_xy(sk, px, py, *SB_FLANGE), NEW, '%f mm' % FLANGE_T, (0, 0, 1),
                name='%s sewing flange' % tag)
    b = f.bodies.item(0)
    b.name = 'VCA Snap Base'
    sk.isLightBulbOn = False

    sk = c.sketches.add(xy)
    sk.name = 'sk %s rim' % tag
    extrude(c, _add_rounded_rect_xy(sk, px, py, *SB_RIM), JOIN, '%f mm' % SB_RIM_TOP, (0, 0, 1),
            participants=[b], name='%s locating rim' % tag)
    sk.isLightBulbOn = False

    for sy, lab in ((1.0, 'posY'), (-1.0, 'negY')):
        sk = c.sketches.add(xy)
        sk.name = 'sk %s post %s' % (tag, lab)
        add_poly(sk, _rect_xy(px - POST_HX, px + POST_HX, py + min(sy * POST_Y0, sy * POST_Y1),
                              py + max(sy * POST_Y0, sy * POST_Y1)))
        extrude(c, profile_by_area(sk), JOIN, '%f mm' % POST_TOP, (0, 0, 1), participants=[b],
                name='%s latch post %s' % (tag, lab))
        sk.isLightBulbOn = False

    sk = c.sketches.add(xy)
    sk.name = 'sk %s ring window' % tag
    extrude(c, _add_rounded_rect_xy(sk, px, py, *SB_WIN), CUT, '10 mm', (0, 0, 1), participants=[b],
            name='%s ring window' % tag)
    sk.isLightBulbOn = False

    for sy, lab in ((1.0, 'posY'), (-1.0, 'negY')):
        box_cut(c, b, px - PWIN_HX, px + PWIN_HX, py + sy * (POST_Y0 - 0.3), py + sy * (POST_Y1 + 0.3),
                PWIN_Z0, PWIN_Z1, '%s post window %s' % (tag, lab))

    sew_holes(c, b, [(px + hx, py + hy) for (hx, hy) in SB_HOLES], tag)
    orientation_notch(c, b, px + INPUT_SIDE * SB_FLANGE[0] / 2.0, py, tag)

    _add_chamfer(c, sew_hole_edges(b, 0.0), '0.6 mm', '%s sew hole bottom chamfer' % tag)
    _add_fillet(c, sew_hole_edges(b, FLANGE_T), '0.6 mm', '%s sew hole top fillet' % tag)

    def flange_outline(e, lo, hi):
        if not at_z(lo, hi, FLANGE_T):
            return False
        if is_round(e) and e.geometry.radius / MM < 2.0:
            return False
        ex = max(abs(lo[0] - px), abs(hi[0] - px))
        ey = max(abs(lo[1] - py), abs(hi[1] - py))
        return ex > SB_FLANGE[0] / 2.0 - 0.2 or ey > SB_FLANGE[1] / 2.0 - 0.2
    _add_fillet(c, edges_where(b, flange_outline), '0.7 mm', '%s flange comfort fillet' % tag)

    def window_bottom(e, lo, hi):
        return at_z(lo, hi, 0.0) and max(abs(lo[0] - px), abs(hi[0] - px)) < SB_WIN[0] / 2.0 + 0.1 \
            and max(abs(lo[1] - py), abs(hi[1] - py)) < SB_WIN[1] / 2.0 + 0.1
    _add_chamfer(c, edges_where(b, window_bottom), '0.3 mm', '%s window bottom chamfer' % tag)

    def rim_outer_top(e, lo, hi):
        if not at_z(lo, hi, SB_RIM_TOP):
            return False
        ex = max(abs(lo[0] - px), abs(hi[0] - px))
        ey = max(abs(lo[1] - py), abs(hi[1] - py))
        return ex > SB_RIM[0] / 2.0 - 0.2 or ey > SB_RIM[1] / 2.0 - 0.2
    _add_chamfer(c, edges_where(b, rim_outer_top), '0.5 mm', '%s rim lead-in chamfer' % tag)

    def post_inner_top(e, lo, hi):
        return at_z(lo, hi, POST_TOP) and abs(abs(lo[1] - py) - POST_Y0) < 0.05 and abs(abs(hi[1] - py) - POST_Y0) < 0.05
    _add_chamfer(c, edges_where(b, post_inner_top), '0.8 mm', '%s post lead-in chamfer' % tag)

    for sy, lab in ((1.0, 'posY'), (-1.0, 'negY')):
        box_cut(c, b, px - RIM_GAP_HX, px + RIM_GAP_HX, py + sy * (SB_WIN[1] / 2.0 - 0.5),
                py + sy * (SB_RIM[1] / 2.0 + 0.5), FLANGE_T, SB_RIM_TOP + 0.5, '%s rim gap for arm %s' % (tag, lab))
    return b


def build_snap_cap(px, py):
    tag = 'snap cap'
    c = new_comp('VCA Snap Cap')
    pl_b = zplane(c, Z_SKIRT_BOT, 'pl %s skirt' % tag)

    sk = c.sketches.add(pl_b)
    sk.name = 'sk %s body' % tag
    f = extrude(c, _add_rounded_rect_xy(sk, px, py, SC_BODY[0], SC_BODY[1], SC_BODY[2], Z_SKIRT_BOT), NEW,
                '%f mm' % (Z_TOP - Z_SKIRT_BOT), (0, 0, 1), name='%s body' % tag)
    b = f.bodies.item(0)
    b.name = 'VCA Snap Cap'
    sk.isLightBulbOn = False

    pl_e = zplane(c, SC_EAR_BOT, 'pl %s ear bot' % tag)
    for lab, sx in (('in', -1.0), ('out', 1.0)):
        sk = c.sketches.add(pl_e)
        sk.name = 'sk %s ear %s' % (tag, lab)
        prof = _add_rounded_rect_xy(sk, px + sx * SC_EAR[0], py + PORT_YC, SC_EAR[1], SC_EAR[2], SC_EAR[3], SC_EAR_BOT)
        extrude(c, prof, JOIN, '%f mm' % (Z_TOP - SC_EAR_BOT), (0, 0, 1), participants=[b],
                name='%s wire ear %s' % (tag, lab))
        sk.isLightBulbOn = False

    top_chamfer(c, b, tag)

    sk = c.sketches.add(pl_b)
    sk.name = 'sk %s skirt bore' % tag
    extrude(c, _add_rounded_rect_xy(sk, px, py, SC_BORE[0], SC_BORE[1], SC_BORE[2], Z_SKIRT_BOT), CUT,
            '%f mm' % (SC_BORE_TOP - Z_SKIRT_BOT), (0, 0, 1), participants=[b], name='%s skirt bore' % tag)
    sk.isLightBulbOn = False

    cap_pocket(c, b, px, py, SC_BORE_TOP, tag)
    plug_bays_and_channels(c, b, px, py, SC_X_TIP, Z_SKIRT_BOT, tag)

    # Squeeze arms: a U cut frees a 10 x 1.2 arm in each end wall, hanging from the roof at Z = ARM_ROOT
    for sy, lab in ((1.0, 'posY'), (-1.0, 'negY')):
        sk = c.sketches.add(pl_b)
        sk.name = 'sk %s arm cut %s' % (tag, lab)
        y = lambda v: py + sy * v
        add_poly(sk, [
            (px - SLOT_HX, y(GAP_Y0), Z_SKIRT_BOT), (px + SLOT_HX, y(GAP_Y0), Z_SKIRT_BOT),
            (px + SLOT_HX, y(ARM_Y1 + 0.4), Z_SKIRT_BOT), (px + ARM_HX, y(ARM_Y1 + 0.4), Z_SKIRT_BOT),
            (px + ARM_HX, y(ARM_Y0), Z_SKIRT_BOT), (px - ARM_HX, y(ARM_Y0), Z_SKIRT_BOT),
            (px - ARM_HX, y(ARM_Y1 + 0.4), Z_SKIRT_BOT), (px - SLOT_HX, y(ARM_Y1 + 0.4), Z_SKIRT_BOT),
        ])
        extrude(c, profile_by_area(sk), CUT, '%f mm' % (ARM_ROOT - Z_SKIRT_BOT), (0, 0, 1), participants=[b],
                name='%s squeeze arm cut %s' % (tag, lab))
        sk.isLightBulbOn = False

        x0 = px - BARB_HX
        pl_x = offset_plane(c, c.yZConstructionPlane, '%f mm' % x0, name='pl %s barb %s' % (tag, lab))
        sk = c.sketches.add(pl_x)
        sk.name = 'sk %s barb %s' % (tag, lab)
        add_poly(sk, [
            (x0, y(ARM_Y1 - 0.1), BARB_Z0), (x0, y(ARM_Y1), BARB_Z0),
            (x0, y(BARB_TIP), BARB_Z0 + (BARB_TIP - ARM_Y1)),
            (x0, y(BARB_TIP), BARB_Z1), (x0, y(ARM_Y1 - 0.1), BARB_Z1),
        ])
        extrude(c, profile_by_area(sk), JOIN, '%f mm' % (2 * BARB_HX), (1, 0, 0), participants=[b],
                name='%s barb %s' % (tag, lab))
        sk.isLightBulbOn = False

    top_marks(c, b, px, py, SC_X_TIP - 4.0, tag)
    return b


def run(_context: str):
    need_write('Building the snap variant')
    start = timeline().count
    with StepGuard('VCA snap variant'):
        if design.designType != adsk.fusion.DesignTypes.ParametricDesignType:
            design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        for n in ('VCA Snap Base', 'VCA Snap Cap'):
            if any(c.name == n for c in design.allComponents):
                raise RuntimeError('%s already exists in this design' % n)
        px, py = VARIANT_ORIGIN['snap']
        bb = build_snap_base(px, py)
        bc = build_snap_cap(px, py)
        for b in (bb, bc):
            log('%s: %.1f mm3, bbox %s, faces %d' % (b.name, volume_mm3(b), bbox_mm(b), b.faces.count))
    group_since(start, 'VCA snap variant (A)')
