# Step 25: twist-lock test coupons, to pick the hook preload before printing a full twist cap. Each coupon is only
# the joint, made by the same _common.py functions as step 20, so a coupon cap on the coupon base fits exactly as
# the full cap on the full base.
#   VCA Twist Coupon Base: the base's cone foot, rim, lugs, stops, detents and pads on a 1.2 ring (Z 0.8..2.0,
#     the flange's top 1.2) with two grip tabs. About 3 g PETG.
#   VCA Twist Coupon Cap dX.XX (one per delta in CPN_DELTAS, default 0 / 0.1 / 0.2 / 0.3): the cap's skirt with its
#     seat chamfer, hooks and wire drop slots, under a 2.0 top ring. 1..4 dots on top = 1st..4th delta.
#     About 3.5 g each.
# Try each cap: it should drop on freely, get stiff over the last few degrees of the twist, click at the end and
# then not move. Too loose: next delta up; will not reach the click: next delta down. Then rebuild the full cap
# with --set twist_delta=<that delta>.

CPN_Z0 = 0.8                     # base ring bottom (flange top stays at FLANGE_T)
CPN_TAB = dict(w=14.0, h=8.0, rc=2.5)
CPN_TOP_T = 2.0                  # cap top ring
CPN_R_IN = 21.9                  # top ring inner radius (the full cap's pocket corners: R21.79)
CPN_DOT_D, CPN_DOT_DEPTH, CPN_DOT_PITCH = 1.6, 0.6, 3.0


def build_coupon_base(px, py):
    tag = 'coupon base'
    c = new_comp(CPN_BASE)
    pl = zplane(c, CPN_Z0, 'pl %s bottom' % tag)
    sk = c.sketches.add(pl)
    sk.name = 'sk %s ring' % tag
    add_circle(sk, (px, py, CPN_Z0), (TW_R_OUT + 1.0) * 2.0)
    f = extrude(c, profile_by_area(sk), NEW, '%f mm' % (FLANGE_T - CPN_Z0), (0, 0, 1), name='%s ring' % tag)
    b = f.bodies.item(0)
    b.name = CPN_BASE
    sk.isLightBulbOn = False
    for sy, lab in ((1.0, 'posY'), (-1.0, 'negY')):
        sk = c.sketches.add(pl)
        sk.name = 'sk %s grip tab %s' % (tag, lab)
        prof = _add_rounded_rect_xy(sk, px, py + sy * (TW_R_OUT + 3.0), CPN_TAB['w'], CPN_TAB['h'], CPN_TAB['rc'],
                                    CPN_Z0)
        extrude(c, prof, JOIN, '%f mm' % (FLANGE_T - CPN_Z0), (0, 0, 1), participants=[b],
                name='%s grip tab %s' % (tag, lab))
        sk.isLightBulbOn = False
    sk = c.sketches.add(pl)
    sk.name = 'sk %s bore' % tag
    add_circle(sk, (px, py, CPN_Z0), TW_R_BORE * 2.0)
    extrude(c, profile_by_area(sk), CUT, '%f mm' % (FLANGE_T - CPN_Z0), (0, 0, 1), participants=[b],
            name='%s bore' % tag)
    sk.isLightBulbOn = False
    twist_base_joint(c, b, px, py, tag)
    return b


def build_coupon_cap(px, py, delta, idx):
    tag = 'coupon cap d%.2f' % delta
    c = new_comp(cpn_cap_name(delta))
    z_top = TW_Z_CAPFLOOR + CPN_TOP_T
    pl = zplane(c, TW_Z_SB, 'pl %s bottom' % tag)
    sk = c.sketches.add(pl)
    sk.name = 'sk %s drum' % tag
    add_circle(sk, (px, py, TW_Z_SB), TW_R_OUT * 2.0)
    f = extrude(c, profile_by_area(sk), NEW, '%f mm' % (z_top - TW_Z_SB), (0, 0, 1), name='%s drum' % tag)
    b = f.bodies.item(0)
    b.name = cpn_cap_name(delta)
    sk.isLightBulbOn = False
    _add_chamfer(c, edges_where(b, lambda e, lo, hi: at_z(lo, hi, z_top)), '0.6 mm', '%s top chamfer' % tag)

    sk = c.sketches.add(pl)
    sk.name = 'sk %s top ring bore' % tag
    add_circle(sk, (px, py, TW_Z_SB), CPN_R_IN * 2.0)
    extrude(c, profile_by_area(sk), CUT, '%f mm' % (z_top - TW_Z_SB), (0, 0, 1), participants=[b],
            name='%s top ring bore' % tag)
    sk.isLightBulbOn = False

    twist_cap_skirt(c, b, px, py, delta, TW_Z_CAPFLOOR, tag)
    # the full cap's wire drop slots split its skirt at +-X; same here, so the skirt flexes the same
    yc = py + PORT_YC
    for sx, lab in ((1.0, 'out'), (-1.0, 'in')):
        box_cut(c, b, px + sx * (TW_R_SI - 0.5), px + sx * (TW_R_OUT + 0.5), yc - JST_W / 2.0, yc + JST_W / 2.0,
                TW_Z_SB - 0.1, 3.30 + DT_DZ, '%s wire drop slot %s' % (tag, lab))

    pl_t = offset_plane(c, c.xYConstructionPlane, '%f mm' % z_top, name='pl %s top' % tag)
    sk = c.sketches.add(pl_t)
    sk.name = 'sk %s dots' % tag
    n = idx + 1
    r_dot = (CPN_R_IN + TW_R_OUT - 0.6) / 2.0
    for k in range(n):
        add_circle(sk, (px + (k - (n - 1) / 2.0) * CPN_DOT_PITCH, py + r_dot, z_top), CPN_DOT_D)
    col = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        col.add(p)
    extrude(c, col, CUT, '%f mm' % CPN_DOT_DEPTH, (0, 0, -1), participants=[b], name='%s %d dots' % (tag, n))
    sk.isLightBulbOn = False
    return b


def run(_context: str):
    need_write('Building the twist-lock test coupons')
    start = timeline().count
    with StepGuard('VCA twist coupons'):
        names = [CPN_BASE] + [cpn_cap_name(d) for d in CPN_DELTAS]
        for n in names:
            if any(c.name == n for c in design.allComponents):
                raise RuntimeError('%s already exists in this design' % n)
        out = [build_coupon_base(*CPN_BASE_AT)]
        for i, d in enumerate(CPN_DELTAS):
            out.append(build_coupon_cap(cpn_cap_at(i)[0], cpn_cap_at(i)[1], d, i))
        for b in out:
            log('%s: %.1f mm3 (%.1f g PETG), bbox %s, faces %d' % (b.name, volume_mm3(b), volume_mm3(b) * 1.27e-3,
                                                                  bbox_mm(b), b.faces.count))
    group_since(start, 'VCA twist-lock test coupons')
