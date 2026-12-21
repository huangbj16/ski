# Shared helpers and numbers for the VCA (big-motor) shirt pods.
# run.py (or tools/fusion_run.ps1) puts this file between prelude.py and each step.
#
# Pod frame (mm), same as the ski repo's small round pods:
#   X = wire axis, Y = long axis of the VCA unit,
#   Z = up from the skin side; Z = 0 is the bottom of the sewn flange, lying on the shirt.
#   The VCA's input is on +X (INPUT_SIDE): the opposite of the small pods, whose input is on -X.
#   v1 had it on -X; the first prints showed the arrow pointing the wrong way.
# VibraForge STL frame (Mechanical_Design/Vibration_Unit_VCA, y = unit axis, open end at +y) -> pod frame:
#   X = x - 11,  Y = z - 16,  Z = (RING_FACE_Y - y) - RING_PROUD
#
# The helpers marked "v17" are copied from make4all/ski
# vibraforge-cases/steps/29_vibraforge_v17_tapered_wire_plug.py, where they built the small pods.

INPUT_SIDE = 1.0         # sign of X on the input side: the arrow's tail, the input bar and the base notch

NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

# ---------------------------------------------------------------- the VCA unit (measured from the STLs)
# Reference meshes for steps 05 and 90, read from reference/ in the project folder (see reference/README.md),
# or from --set vca_dir=... / --set ring_stl=...
VCA_DIR = ARGS.get('vca_dir') or os.path.join(PROJECT_DIR, 'reference')
RING_V2_STL = ARGS.get('ring_stl') or os.path.join(PROJECT_DIR, 'reference', 'Ring_with_cover_v2_lip0.4_reach1.0.stl')
RING_FACE_Y = 7.6        # skin face of the VCA ring with retaining lips (v2: 0.4 lips, face raised 0.26), STL frame
RING_PROUD = 1.0         # the ring face sits this far below the flange bottom, pressing into the shirt

RING_HALF = (15.0, 20.0)     # bead outline, Z -1.0..2.4
RING_DIAG = 23.11            # farthest ring point from the axis: bead corners at Z 0.2..0.6 (under R22.4 above Z 1.7)
BODY_HALF = (13.19, 18.19)   # enclosure body, Z 2.6..13.9, corner R 2.92
BODY_R_MAX = 21.31           # farthest enclosure point from the axis (its corners); ring above Z 1.8: under R21.66
BACK_HALF = (13.54, 18.54)   # back cap plate, corner R 3.27
# Cap.stl sits 1.7 above its seat: its 1.0 plate (STL y -9..-10) rests on the enclosure's top edge (y -7.3) once
# its 2.0 plug (22.48 x 32.48) is pushed into the enclosure. v1/v2 used it as exported, so the caps were 1.7 too tall.
BACK_PUSH = 1.7
BACK_TOP_Z = 16.6 - BACK_PUSH   # 14.9; back cap Z 11.9..14.9
PORT_YC = -2.3               # JST windows in both long walls: Y -5.65..1.05, Z 10.1..13.9
# Status LED: the board's one RGB NeoPixel (5050, U3), facing up under the back cap. VibraForge
# Electrical_Design/Vibration_Unit/Board_VCA/Board_VCA_CPL.csv: U3 at (-0.38, -7.87), the side connectors at
# (+-8.0, -0.13), RX (input) at board -x; the board is 21.97 x 19.37. In the enclosure it rests on the ledges at
# Z 8.2 turned 180 deg: RX on pod +X (INPUT_SIDE), and the other way round its -Y end would hit the corner posts
# at |Y| 12.5..14. So pod X = -x, Y = -y + (PORT_YC - 0.13) (inferred, not measured on a unit).
LED_X = 0.38
LED_Y = 7.87 + PORT_YC - 0.13   # 5.44
LED_Z = (9.8, 11.4)             # estimate: on a 1.6 board; only drawn in the renders
PORT_ZC = 12.0

# ---------------------------------------------------------------- shared numbers for both variants
FLANGE_T = 2.0
SEW_D = 2.8
Z_SKIRT_BOT = 2.15           # cap skirt 0.15 above the flange
Z_CEIL = BACK_TOP_Z + 0.10   # pocket ceiling, 0.1 above the back cap
Z_TOP = Z_CEIL + 2.2         # 2.2 roof (1.0 arrow inset leaves 1.2)
POCKET_W, POCKET_L, POCKET_RC = 27.4, 36.9, 3.4   # v4: 0.5 shorter (v3 37.4): 0.26/side over the body's length,
#                                                   0.51/side over its width (the grip ribs hold it across)
POCKET_L_TOP, POCKET_Z_TOP = 37.4, BACK_TOP_Z - 1.1   # the back cap's 37.08 plate (Z 13.9..14.9) keeps v3's 0.16/side
RIB_YS = (10.0, -13.0)       # grip ribs on both long pocket walls, clear of the plug bays
RIB_R = 0.45                 # rib tip 0.06 clear of the enclosure body, as the small pods' 0.055
RIB_Z1 = 12.5
BAY_X0 = 12.6                # plug bays start 0.6 inside the enclosure wall
BAY_Y = (-6.3, 1.7)          # 8.0 wide around the port centre, as v17
BAY_Z1 = 14.4
JST_W = 3.8                  # 4-wire bundle width (v17)
DT_DZ = (PORT_ZC + 2.75) - 9.6   # v17 wire channel raised so wires ride 2.75 above the port centre
PLUG_LEN = 6.70              # stock v17 Pod Wire Plug, unchanged
PITCH = 5.6                  # helical lug/hook pitch (v17)
SNAP_ARM_ROOT = Z_TOP - 1.7  # snap arms hang from here (U cut top), 1.7 of roof above
VARIANT_ORIGIN = {'snap': (0.0, 0.0), 'twist': (90.0, 0.0)}   # where each variant is built (pod axis)
VARIANT_BODIES = {'snap': ('VCA Snap Base', 'VCA Snap Cap'), 'twist': ('VCA Twist Base', 'VCA Twist Cap')}


def new_comp(name):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = name
    return c


def zplane(c, z, name):
    return c.xYConstructionPlane if abs(z) < 1e-9 else offset_plane(c, c.xYConstructionPlane, '%f mm' % z, name=name)


def box_cut(c, b, x0, x1, y0, y1, z0, z1, name):
    """Cut an axis-aligned box (model mm) out of body b."""
    sk = c.sketches.add(zplane(c, z0, 'pl %s' % name))
    sk.name = 'sk %s' % name
    add_poly(sk, _rect_xy(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0))
    f = extrude(c, profile_by_area(sk), CUT, '%f mm' % (z1 - z0), (0, 0, 1), participants=[b], name=name)
    sk.isLightBulbOn = False
    return f


def edges_where(b, test):
    out = []
    for e in b.edges:
        bb = e.boundingBox
        lo = (bb.minPoint.x / MM, bb.minPoint.y / MM, bb.minPoint.z / MM)
        hi = (bb.maxPoint.x / MM, bb.maxPoint.y / MM, bb.maxPoint.z / MM)
        if test(e, lo, hi):
            out.append(e)
    return out


def is_round(e):
    return e.geometry.curveType in (adsk.core.Curve3DTypes.Circle3DCurveType, adsk.core.Curve3DTypes.Arc3DCurveType)


def at_z(lo, hi, z, tol=0.05):
    return abs(lo[2] - z) < tol and abs(hi[2] - z) < tol


# ---------------------------------------------------------------- v17 helpers (copied)

def _rect_xy(x0, x1, y0, y1, z=0.0):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def _add_rounded_rect_xy(sketch, cx, cy, w, h, r, z=0.0):
    hw, hh = w / 2.0, h / 2.0
    r = min(r, hw - 0.1, hh - 0.1)
    x0, x1 = cx - hw, cx + hw
    y0, y1 = cy - hh, cy + hh
    pts = sketch.sketchPoints
    p_br_b = pts.add(sk_pt(sketch, (x1 - r, y0,     z)))
    p_br_r = pts.add(sk_pt(sketch, (x1,     y0 + r, z)))
    p_tr_r = pts.add(sk_pt(sketch, (x1,     y1 - r, z)))
    p_tr_t = pts.add(sk_pt(sketch, (x1 - r, y1,     z)))
    p_tl_t = pts.add(sk_pt(sketch, (x0 + r, y1,     z)))
    p_tl_l = pts.add(sk_pt(sketch, (x0,     y1 - r, z)))
    p_bl_l = pts.add(sk_pt(sketch, (x0,     y0 + r, z)))
    p_bl_b = pts.add(sk_pt(sketch, (x0 + r, y0,     z)))
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    d = r * (1.0 - math.sqrt(0.5))
    lines.addByTwoPoints(p_bl_b, p_br_b)
    arcs.addByThreePoints(p_br_b, sk_pt(sketch, (x1 - d, y0 + d, z)), p_br_r)
    lines.addByTwoPoints(p_br_r, p_tr_r)
    arcs.addByThreePoints(p_tr_r, sk_pt(sketch, (x1 - d, y1 - d, z)), p_tr_t)
    lines.addByTwoPoints(p_tr_t, p_tl_t)
    arcs.addByThreePoints(p_tl_t, sk_pt(sketch, (x0 + d, y1 - d, z)), p_tl_l)
    lines.addByTwoPoints(p_tl_l, p_bl_l)
    arcs.addByThreePoints(p_bl_l, sk_pt(sketch, (x0 + d, y0 + d, z)), p_bl_b)
    return profile_by_area(sketch)


def _add_fillet(component, edges, radius_expr, name):
    if not edges:
        log('fillet skipped (0 edges):', name)
        return
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    fils = component.features.filletFeatures
    fin = fils.createInput()
    fin.addConstantRadiusEdgeSet(col, vi(radius_expr), True)
    f = fils.add(fin)
    f.name = name
    log('fillet %r: %d edges, r=%s' % (name, len(edges), radius_expr))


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


def _make_radial_plane(comp, px, py, theta_deg, name):
    """v17: vertical construction plane through the Z axis at (px, py), at theta_deg (CCW from +X)."""
    pl_yz = offset_plane(comp, comp.yZConstructionPlane, '%f mm' % px, name='pl %s yzref' % name)
    sk_ax = comp.sketches.add(pl_yz)
    sk_ax.name = 'sk %s zaxis' % name
    z_line = sk_ax.sketchCurves.sketchLines.addByTwoPoints(
        sk_pt(sk_ax, (px, py, 0.0)), sk_pt(sk_ax, (px, py, 20.0))
    )
    sk_ax.isLightBulbOn = False

    delta = theta_deg - 90.0
    planes = comp.constructionPlanes
    pin = planes.createInput()
    pin.setByAngle(z_line, vi('%f deg' % delta), pl_yz)
    pl = planes.add(pin)
    pl.name = name

    rad_v = adsk.core.Vector3D.create(math.cos(math.radians(theta_deg)),
                                      math.sin(math.radians(theta_deg)), 0.0)
    if abs(pl.geometry.normal.dotProduct(rad_v)) > 0.05:
        pl.deleteMe()
        pin2 = planes.createInput()
        pin2.setByAngle(z_line, vi('%f deg' % (-delta)), pl_yz)
        pl = planes.add(pin2)
        pl.name = name
    return pl, z_line


def _sweep_helical_arc_lug(comp, target_body, px, py, r_path, theta_start_deg, theta_span_deg,
                           z_start, pitch, rz_poly, name, sk_prefix):
    """v17: sweep an (r, z) wedge section along a right-hand helical arc (CCW = +Z)."""
    pl_rad, _ = _make_radial_plane(comp, px, py, theta_start_deg, 'pl %s rad' % sk_prefix)

    sk_path = comp.sketches.add(comp.xYConstructionPlane)
    sk_path.name = 'sk %s helix' % sk_prefix
    n_pts = 12
    oc = adsk.core.ObjectCollection.create()
    for i in range(n_pts + 1):
        frac = float(i) / float(n_pts)
        th_deg = theta_start_deg + theta_span_deg * frac
        th = math.radians(th_deg)
        x = px + r_path * math.cos(th)
        y = py + r_path * math.sin(th)
        z = z_start + pitch * (theta_span_deg * frac / 360.0)
        oc.add(P(x, y, z))
    spline = sk_path.sketchCurves.sketchFittedSplines.add(oc)
    sk_path.isLightBulbOn = False

    ux = math.cos(math.radians(theta_start_deg))
    uy = math.sin(math.radians(theta_start_deg))
    sk_prof = comp.sketches.add(pl_rad)
    sk_prof.name = 'sk %s prof' % sk_prefix
    add_poly(sk_prof, [(px + r * ux, py + r * uy, z) for (r, z) in rz_poly])
    sk_prof.isLightBulbOn = False

    path = comp.features.createPath(spline, False)
    sweeps = comp.features.sweepFeatures
    sin = sweeps.createInput(profile_by_area(sk_prof), path, JOIN)
    sin.orientation = adsk.fusion.SweepOrientationTypes.PerpendicularOrientationType
    sin.participantBodies = [target_body]
    f = sweeps.add(sin)
    f.name = name
    return f


def _revolve_sector_on_plane(comp, target_body, plane, axis_line, poly_pts, half_angle_deg, name, sk_name):
    """v17: revolve a section symmetrically about the pod axis, half_angle_deg each way."""
    sk = comp.sketches.add(plane)
    sk.name = sk_name
    add_poly(sk, poly_pts)
    revs = comp.features.revolveFeatures
    rin = revs.createInput(profile_by_area(sk), axis_line, JOIN)
    rin.participantBodies = [target_body]
    rin.setAngleExtent(True, vi('%f deg' % half_angle_deg))
    f = revs.add(rin)
    f.name = name
    sk.isLightBulbOn = False
    return f


# ---------------------------------------------------------------- shared base features

def sew_holes(c, b, pts, tag):
    """Ø2.8 sew holes through the flange, 0.6 bottom chamfer and 0.6 top fillet (v17)."""
    sk = c.sketches.add(c.xYConstructionPlane)
    sk.name = 'sk %s sew holes' % tag
    for (hx, hy) in pts:
        add_circle(sk, (hx, hy, 0.0), SEW_D)
    profs = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        profs.add(p)
    extrude(c, profs, CUT, '3.0 mm', (0, 0, 1), participants=[b], name='%s %dx sew holes' % (tag, len(pts)))
    sk.isLightBulbOn = False


def sew_hole_edges(b, z):
    return edges_where(b, lambda e, lo, hi: e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType
                       and abs(e.geometry.radius / MM - SEW_D / 2.0) < 0.08 and at_z(lo, hi, z))


def orientation_notch(c, b, x, y, tag):
    """v17's sew-orientation notch in the flange edge, on the input side."""
    sk = c.sketches.add(c.xYConstructionPlane)
    sk.name = 'sk %s input notch' % tag
    add_circle(sk, (x, y, 0.0), 2.8)
    extrude(c, profile_by_area(sk), CUT, '3.0 mm', (0, 0, 1), participants=[b], name='%s input-side notch' % tag)
    sk.isLightBulbOn = False


# ---------------------------------------------------------------- shared cap features

def cap_pocket(c, b, px, py, z0, tag):
    """Unit pocket from z0 up to the ceiling, 2 grip ribs per long wall, relief at the +Y end slot."""
    pl = zplane(c, z0, 'pl %s pocket' % tag)
    sk = c.sketches.add(pl)
    sk.name = 'sk %s unit pocket' % tag
    prof = _add_rounded_rect_xy(sk, px, py, POCKET_W, POCKET_L, POCKET_RC, z0)
    extrude(c, prof, CUT, '%f mm' % (Z_CEIL - z0), (0, 0, 1), participants=[b], name='%s VCA unit pocket' % tag)
    sk.isLightBulbOn = False
    # v4: the top of the pocket keeps v3's length for the back cap's plate, which is 0.7 longer than the body
    pl_t = zplane(c, POCKET_Z_TOP, 'pl %s plate relief' % tag)
    sk = c.sketches.add(pl_t)
    sk.name = 'sk %s back cap plate relief' % tag
    prof = _add_rounded_rect_xy(sk, px, py, POCKET_W, POCKET_L_TOP, POCKET_RC, POCKET_Z_TOP)
    extrude(c, prof, CUT, '%f mm' % (Z_CEIL - POCKET_Z_TOP), (0, 0, 1), participants=[b],
            name='%s back cap plate relief' % tag)
    sk.isLightBulbOn = False

    # +Y end: the enclosure's short wall has a wire slot at X -2.15..2.15, Z 2.6..8.6; keep 1 mm clear of it
    box_cut(c, b, px - 3.0, px + 3.0, py + POCKET_L / 2.0 - 0.2, py + POCKET_L_TOP / 2.0 + 1.0, z0, 10.0,
            '%s end slot relief' % tag)

    sk = c.sketches.add(pl)
    sk.name = 'sk %s grip ribs' % tag
    for sx in (1.0, -1.0):
        for ry in RIB_YS:
            add_circle(sk, (px + sx * POCKET_W / 2.0, py + ry, z0), RIB_R * 2.0)
    col = adsk.core.ObjectCollection.create()
    for p in sk.profiles:    # one profile per rib circle (nothing is projected onto a construction-plane sketch)
        col.add(p)
    extrude(c, col, JOIN, '%f mm' % (RIB_Z1 - z0), (0, 0, 1), participants=[b], name='%s grip ribs' % tag)
    sk.isLightBulbOn = False


def plug_bays_and_channels(c, b, px, py, x_tip, z_bay0, tag, drop_slot_z0=None):
    """Open-bottom JST plug bays at both long sides, then the v17 dovetail wire channel raised by DT_DZ,
    so the stock v17 Pod Wire Plug slides in flush at x_tip. drop_slot_z0: also cut the 3.8 mm wire
    mouth down to this Z (for a cap whose body reaches below the channel)."""
    x_bay1 = x_tip - 6.9          # 0.1 short of the plug's inner end, as v17
    x_dt0 = x_tip - 7.3           # channel starts 0.4 inside the bay, as v17
    yc = py + PORT_YC
    for label, sx in (('in', -1.0), ('out', 1.0)):
        box_cut(c, b, px + sx * BAY_X0, px + sx * x_bay1, py + BAY_Y[0], py + BAY_Y[1], z_bay0, BAY_Z1,
                '%s plug bay %s' % (tag, label))

        x_start = px + sx * x_dt0
        pl_dt = offset_plane(c, c.yZConstructionPlane, '%f mm' % x_start, name='pl %s dovetail %s' % (tag, label))
        sk = c.sketches.add(pl_dt)
        sk.name = 'sk %s dovetail %s' % (tag, label)
        hw_w = JST_W / 2.0
        hw_d = hw_w + 0.90
        dz = DT_DZ
        add_poly(sk, [
            (x_start, yc - hw_w, 9.60 + dz),
            (x_start, yc + hw_w, 9.60 + dz),
            (x_start, yc + hw_w, 7.40 + dz),
            (x_start, yc + hw_d, 6.50 + dz),
            (x_start, yc + hw_d, 4.60 + dz),
            (x_start, yc + hw_w, 3.70 + dz),
            (x_start, yc + hw_w, 3.00 + dz),
            (x_start, yc - hw_w, 3.00 + dz),
            (x_start, yc - hw_w, 3.70 + dz),
            (x_start, yc - hw_d, 4.60 + dz),
            (x_start, yc - hw_d, 6.50 + dz),
            (x_start, yc - hw_w, 7.40 + dz),
        ])
        extrude(c, profile_by_area(sk), CUT, '8.2 mm', (sx, 0, 0), participants=[b],
                name='%s dovetail wire slot %s' % (tag, label))
        sk.isLightBulbOn = False

        if drop_slot_z0 is not None:
            box_cut(c, b, x_start, px + sx * (x_dt0 + 8.2), yc - hw_w, yc + hw_w, drop_slot_z0, 3.30 + dz,
                    '%s wire drop slot %s' % (tag, label))


ARROW_HEAD = (1.0, 8.0, 4.3)   # head base and tip, from the arrow's origin toward the output; head half width
ARROW_TAIL, ARROW_HW = 7.5, 1.7   # shaft end, from the origin toward the input; shaft half width


def arrow_origin(px, py):
    """v3: the arrow is centred in X on the pod axis (it spans X -7.75..7.75) but moved to the status LED's Y, so
    the LED (X +0.38) sits under the junction of shaft and head. Before v3 it was on Y = 0."""
    return px + INPUT_SIDE * (ARROW_HEAD[1] - ARROW_TAIL) / 2.0, py + LED_Y


def top_marks(c, b, px, py, x_bar0, tag):
    """Arrow (input -> output) and 1.0 deep inset input bar on the flat top: v17's marks, with the input on the
    INPUT_SIDE (v17 and VCA v1: -X; VCA v2: +X). v3: the whole arrow is cut through the roof over the status LED,
    so the LED shows through it (through the back cap's 1.0 plate)."""
    s = INPUT_SIDE
    b0, b1, hw = ARROW_HEAD
    ax, ay = arrow_origin(px, py)
    pl_top = offset_plane(c, c.xYConstructionPlane, '%f mm' % Z_TOP, name='pl %s top' % tag)
    sk = c.sketches.add(pl_top)
    sk.name = 'sk %s arrow window' % tag
    add_poly(sk, [
        (ax + s * ARROW_TAIL, ay - ARROW_HW, Z_TOP), (ax - s * b0, ay - ARROW_HW, Z_TOP), (ax - s * b0, ay - hw, Z_TOP),
        (ax - s * b1, ay + 0.0, Z_TOP), (ax - s * b0, ay + hw, Z_TOP), (ax - s * b0, ay + ARROW_HW, Z_TOP),
        (ax + s * ARROW_TAIL, ay + ARROW_HW, Z_TOP),
    ])
    extrude(c, profile_by_area(sk), CUT, '%f mm' % (Z_TOP - Z_CEIL + 0.3), (0, 0, -1), participants=[b],
            name='%s arrow window' % tag)
    sk.isLightBulbOn = False
    sk = c.sketches.add(pl_top)
    sk.name = 'sk %s inset input bar' % tag
    x_a, x_b = px + s * x_bar0, px + s * (x_bar0 + 2.2)
    add_poly(sk, _rect_xy(min(x_a, x_b), max(x_a, x_b), py + PORT_YC - 3.6, py + PORT_YC + 3.6, Z_TOP))
    extrude(c, profile_by_area(sk), CUT, '1.0 mm', (0, 0, -1), participants=[b], name='%s inset input bar' % tag)
    sk.isLightBulbOn = False


def top_chamfer(c, b, tag):
    _add_chamfer(c, edges_where(b, lambda e, lo, hi: at_z(lo, hi, Z_TOP)), '0.6 mm', '%s top rim chamfer' % tag)


# ---------------------------------------------------------------- twist lock (variant B and its test coupons)
# Section (R, Z) about the pod axis. v2 was loose in every direction: its skirt hung 0.15 over the flange (the cap
# could drop 0.15 and slide 0.15 sideways) and the hooks had 4.3 deg between the hard stop and the detent.
# v3: the skirt's 45 deg inner chamfer sits on a 45 deg cone round the foot of the base rim, which fixes Z, X and Y;
# the lugs pull the hooks down onto it with an interference of TW_DELTA at lock (hooks and lugs share the pitch, so
# the gap closes like a thread, 0.016 mm per degree, over the last 64 x delta degrees of the twist); at lock the
# hooks sit 0.1 from a hard stop and 0.1 from a round detent. Everything moved in to just clear the turning unit:
# the ring's bead (R23.11) turns in the flange bore, and above the cone only the enclosure (R21.31) is inside the rim.
TW_R_BORE = RING_DIAG + 0.25          # 23.36 flange bore
TW_R_RI = TW_R_BORE                   # 23.36 v4: the rim's inner face rises straight from the flange bore, so the
#                                       unit lifts out with its ring (bead corners R23.11) when the cap comes off
#                                       and the base stays sewn on. v3 stepped it in on a 45 deg cone to R21.62
#                                       (BODY_R_MAX + 0.31), which made the pod smaller but trapped the ring.
TW_T_RIM = 1.6
TW_R_RO = TW_R_RI + TW_T_RIM          # 23.22 rim outer face
TW_H_LUG = 1.2
TW_R_LUG = TW_R_RO + TW_H_LUG         # 24.42 lug and pad tips
TW_CR = float(ARGS.get('twist_cr', 0.2))   # radial clearance: hooks to rim, skirt to lugs and pads (not a fit:
#                                            the cones centre the cap)
TW_R_HI = TW_R_RO + TW_CR             # 23.42 hook inner face
TW_R_SI = TW_R_LUG + TW_CR            # 24.62 skirt inner face
TW_T_SKIRT = 1.6
TW_R_OUT = TW_R_SI + TW_T_SKIRT       # 26.22 cap drum
TW_R_FOOT = TW_R_SI + 0.6             # 25.22 the seat cone's lower edge: 0.6 of seat under the skirt
TW_Z_FOOT = FLANGE_T + 0.4            # 2.4
TW_Z_SB = TW_Z_FOOT - 0.2             # 2.2 skirt bottom, 0.2 above the flange
TW_LAND = 0.5                         # hook's vertical inner face
TW_LUG_TOP_T = 0.7                    # lug's vertical outer face
TW_TH_HOOK, TW_SPAN_HOOK = 70.0, 38.0     # hooks at lock: 70..108 deg (and +180); the cap twists CW to lock
TW_TH_LUG, TW_SPAN_LUG = 68.0, 40.0       # lugs 68..108 (v2 68..110: the detent now sits just past their end)
TW_TWIST = 48.0
TW_CS = 0.1                           # hook leading end to the hard stop at lock, at the hook's inner face
TW_CB = 0.1                           # hook trailing end to the detent at lock
TW_BEAD, TW_BEAD_R = 0.25, 0.8        # detent: a vertical R0.8 pin reaching 0.25 into the hooks' path
TW_BEAD_Z = (3.5, 6.0)
TW_PAD_TH = 34.0                      # centring pads 30..38 deg (and +180), outside the hooks' path
TW_DELTA = float(ARGS.get('twist_delta', 0.3))   # hook preload at lock in the full cap: 0.3 chosen with the
#                                                  printed coupons (4 dots), 2026-12-21; v3 first export had 0.1


def tw_cone_z(r):
    """Z of the seat cone at radius r (base foot and cap chamfer share it)."""
    return TW_Z_FOOT + (TW_R_FOOT - r)


TW_Z_HOOK = tw_cone_z(TW_R_HI) + 0.2          # 4.4 hook bottom at its leading end (delta 0), 0.2 over the cone
TW_Z_LUG = TW_Z_HOOK + TW_LAND - TW_CR        # 4.7 lug underside at the rim face, at the hook's leading-end angle:
#                                               with delta 0 the hook's 45 deg top face touches it at lock


def tw_lug_z(theta):
    """Lug underside at the rim face (R TW_R_RO), angle theta (deg)."""
    return TW_Z_LUG + PITCH * (theta - TW_TH_HOOK) / 360.0


def tw_hook_z(theta, delta):
    """Hook bottom at angle theta with the cap locked."""
    return TW_Z_HOOK + delta + PITCH * (theta - TW_TH_HOOK) / 360.0


TW_RIM_TOP = math.ceil((tw_lug_z(TW_TH_LUG + TW_SPAN_LUG) + TW_H_LUG + TW_LUG_TOP_T) * 10.0 - 1e-6) / 10.0  # 7.2: the lugs' high end
TW_Z_CAPFLOOR = TW_RIM_TOP + 0.4      # 7.6 cap pocket floor, 0.4 over the rim
TW_STOP_TH1 = TW_TH_HOOK - math.degrees(TW_CS / TW_R_HI)
TW_BEAD_RC = TW_R_HI + TW_BEAD - TW_BEAD_R
TW_BEAD_TH = TW_TH_HOOK + TW_SPAN_HOOK + math.degrees(
    (math.sqrt(TW_BEAD_R ** 2 - (TW_R_HI - TW_BEAD_RC) ** 2) + TW_CB) / TW_R_HI)


def _revolve_full(c, b, px, py, rz_poly, op, name, theta=45.0):
    """Revolve an (r, z) polygon 360 deg about the pod axis at (px, py)."""
    pl, axis = _make_radial_plane(c, px, py, theta, 'pl %s' % name)
    ux, uy = math.cos(math.radians(theta)), math.sin(math.radians(theta))
    sk = c.sketches.add(pl)
    sk.name = 'sk %s' % name
    add_poly(sk, [(px + r * ux, py + r * uy, z) for (r, z) in rz_poly])
    revs = c.features.revolveFeatures
    rin = revs.createInput(profile_by_area(sk), axis, op)
    if b is not None:
        rin.participantBodies = [b]
    rin.setAngleExtent(False, vi('360 deg'))
    f = revs.add(rin)
    f.name = name
    sk.isLightBulbOn = False
    return f


def twist_base_joint(c, b, px, py, tag):
    """Cone foot and rim, 2 helical lugs, 2 hard stops, 2 round detents, 2 centring pads, on body b, whose flange
    (top at FLANGE_T) already has the TW_R_BORE bore. Shared by the twist base and the base coupon."""
    sec = [(TW_R_BORE, FLANGE_T - 0.5), (TW_R_FOOT, FLANGE_T - 0.5), (TW_R_FOOT, TW_Z_FOOT),
           (TW_R_RO, tw_cone_z(TW_R_RO)), (TW_R_RO, TW_RIM_TOP), (TW_R_RI, TW_RIM_TOP)]
    if TW_R_RI < TW_R_BORE - 1e-6:     # v3: an inner 45 deg cone stepped the rim in over the ring
        sec += [(TW_R_RI, FLANGE_T + (TW_R_BORE - TW_R_RI)), (TW_R_BORE, FLANGE_T)]
    _revolve_full(c, b, px, py, sec, JOIN, '%s cone foot and rim' % tag)

    z0 = tw_lug_z(TW_TH_LUG)
    zt = z0 + TW_H_LUG + TW_LUG_TOP_T
    lug = [(TW_R_RO - 0.6, z0), (TW_R_RO, z0), (TW_R_LUG, z0 + TW_H_LUG), (TW_R_LUG, zt), (TW_R_RO - 0.6, zt)]
    for th, lab in ((TW_TH_LUG, 'posY'), (TW_TH_LUG + 180.0, 'negY')):
        _sweep_helical_arc_lug(c, b, px, py, TW_R_RO, th, TW_SPAN_LUG, z0, PITCH, lug,
                               '%s helical lug %s' % (tag, lab), '%s hlug %s' % (tag, lab))

    def sectors(th0, th1, z1, what):
        mid, half = (th0 + th1) / 2.0, (th1 - th0) / 2.0
        pl, axis = _make_radial_plane(c, px, py, mid, 'pl %s %s' % (tag, what))
        ux, uy = math.cos(math.radians(mid)), math.sin(math.radians(mid))
        for sgn, lab in ((1.0, 'a'), (-1.0, 'b')):
            # from Z 3.0, inside the foot (its inner cone is at 2.74 at R 22.62, its outer cone at 3.2 at R 24.42)
            pts = [(px + sgn * r * ux, py + sgn * r * uy, z) for (r, z) in
                   ((TW_R_RO - 0.6, 3.0), (TW_R_LUG, 3.0), (TW_R_LUG, z1), (TW_R_RO - 0.6, z1))]
            _revolve_sector_on_plane(c, b, pl, axis, pts, half, '%s %s %s' % (tag, what, lab),
                                     'sk %s %s %s' % (tag, what, lab))

    sectors(TW_STOP_TH1 - 4.0, TW_STOP_TH1, tw_lug_z(TW_TH_HOOK) + TW_H_LUG + TW_LUG_TOP_T, 'hard stop')
    sectors(TW_PAD_TH - 4.0, TW_PAD_TH + 4.0, tw_lug_z(TW_TH_HOOK) + TW_H_LUG + TW_LUG_TOP_T, 'centring pad')

    pl = zplane(c, TW_BEAD_Z[0], 'pl %s detent' % tag)
    sk = c.sketches.add(pl)
    sk.name = 'sk %s detent pins' % tag
    a = math.radians(TW_BEAD_TH)
    for sgn in (1.0, -1.0):
        add_circle(sk, (px + sgn * TW_BEAD_RC * math.cos(a), py + sgn * TW_BEAD_RC * math.sin(a), TW_BEAD_Z[0]),
                   2.0 * TW_BEAD_R)
    col = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        col.add(p)
    extrude(c, col, JOIN, '%f mm' % (TW_BEAD_Z[1] - TW_BEAD_Z[0]), (0, 0, 1), participants=[b],
            name='%s detent pins' % tag)
    sk.isLightBulbOn = False


def twist_cap_skirt(c, b, px, py, delta, z_floor, tag):
    """Skirt bore up to z_floor, the 45 deg seat chamfer and 2 helical hooks raised by delta, in body b (a drum of
    R TW_R_OUT from TW_Z_SB up). Shared by the twist cap and the cap coupons."""
    sk = c.sketches.add(zplane(c, TW_Z_SB, 'pl %s skirt' % tag))
    sk.name = 'sk %s skirt bore' % tag
    add_circle(sk, (px, py, TW_Z_SB), TW_R_SI * 2.0)
    extrude(c, profile_by_area(sk), CUT, '%f mm' % (z_floor - TW_Z_SB), (0, 0, 1), participants=[b],
            name='%s skirt bore' % tag)
    sk.isLightBulbOn = False
    r_a, z_b = TW_R_SI - 0.2, TW_Z_SB - 0.3
    _revolve_full(c, b, px, py, [(r_a, tw_cone_z(r_a)), (r_a, z_b), (TW_R_FOOT + (TW_Z_FOOT - z_b), z_b)],
                  CUT, '%s 45 deg seat' % tag)

    z0 = tw_hook_z(TW_TH_HOOK, delta)
    zt = z0 + TW_LAND + (TW_R_SI - TW_R_HI)
    hook = [(TW_R_SI + 0.6, z0), (TW_R_HI, z0), (TW_R_HI, z0 + TW_LAND), (TW_R_SI, zt), (TW_R_SI + 0.6, zt)]
    for th, lab in ((TW_TH_HOOK, 'posY'), (TW_TH_HOOK + 180.0, 'negY')):
        _sweep_helical_arc_lug(c, b, px, py, TW_R_SI, th, TW_SPAN_HOOK, z0, PITCH, hook,
                               '%s helical hook %s' % (tag, lab), '%s hhk %s' % (tag, lab))


# Test coupons (step 25): one base ring and one cap ring per delta, in a row at Y = -80.
CPN_DELTAS = [float(v) for v in ARGS.get('coupon_deltas', '0,0.1,0.2,0.3').split(',')]
CPN_BASE = 'VCA Twist Coupon Base'
CPN_BASE_AT = (0.0, -80.0)


def cpn_cap_name(delta):
    return 'VCA Twist Coupon Cap d%.2f' % delta


def cpn_cap_at(i):
    return (60.0 * (i + 1), -80.0)


# ---------------------------------------------------------------- reading the unit's STLs (for checks)

def read_stl(path):
    """Triangles of a binary or ASCII STL as a list of 3 (x, y, z) tuples, in the file's own units."""
    import struct
    with open(path, 'rb') as fh:
        data = fh.read()
    n = struct.unpack('<I', data[80:84])[0] if len(data) >= 84 else 0
    tris = []
    if len(data) == 84 + 50 * n:
        for i in range(n):
            v = struct.unpack('<9f', data[84 + 50 * i + 12: 84 + 50 * i + 48])
            tris.append(((v[0], v[1], v[2]), (v[3], v[4], v[5]), (v[6], v[7], v[8])))
        return tris
    pts = []
    for line in data.decode('ascii', 'replace').splitlines():
        s = line.strip().split()
        if len(s) == 4 and s[0] == 'vertex':
            pts.append((float(s[1]), float(s[2]), float(s[3])))
            if len(pts) == 3:
                tris.append(tuple(pts))
                pts = []
    return tris


def stl_to_pod(p, px=0.0, py=0.0):
    x, y, z = p
    return (x - 11.0 + px, z - 16.0 + py, (RING_FACE_Y - y) - RING_PROUD)


def unit_stls():
    """(label, path, dz): dz moves that mesh along pod Z after stl_to_pod (the back cap is pushed in)."""
    out = [('enclosure', os.path.join(VCA_DIR, 'Enclosure.stl'), 0.0),
           ('back cap', os.path.join(VCA_DIR, 'Cap.stl'), -BACK_PUSH),
           ('ring v2', RING_V2_STL, 0.0)]
    for label, path, _dz in out:
        if not os.path.exists(path):
            raise RuntimeError('Missing reference mesh %s. Put the VCA STLs in reference/ (see reference/README.md) '
                               'or pass --set vca_dir=... / ring_stl=...' % path)
    return out
