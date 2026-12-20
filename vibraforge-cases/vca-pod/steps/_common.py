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
RING_DIAG = 22.8             # farthest ring point from the axis (corner of the bead)
BODY_HALF = (13.19, 18.19)   # enclosure body, Z 2.6..13.9, corner R 2.92
BACK_HALF = (13.54, 18.54)   # back cap, Z 13.6..16.6, corner R 3.27
BACK_TOP_Z = 16.6
PORT_YC = -2.3               # JST windows in both long walls: Y -5.65..1.05, Z 10.1..13.9
PORT_ZC = 12.0

# ---------------------------------------------------------------- shared numbers for both variants
FLANGE_T = 2.0
SEW_D = 2.8
Z_SKIRT_BOT = 2.15           # cap skirt 0.15 above the flange
Z_CEIL = BACK_TOP_Z + 0.10   # pocket ceiling, 0.1 above the back cap
Z_TOP = Z_CEIL + 2.2         # 2.2 roof (1.0 arrow inset leaves 1.2)
POCKET_W, POCKET_L, POCKET_RC = 27.4, 37.4, 3.4   # 0.16/side over the back cap, 0.51/side over the body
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

    # +Y end: the enclosure's short wall has a wire slot at X -2.15..2.15, Z 2.6..8.6; keep 1 mm clear of it
    box_cut(c, b, px - 3.0, px + 3.0, py + POCKET_L / 2.0 - 0.2, py + POCKET_L / 2.0 + 1.0, z0, 10.0,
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


def top_marks(c, b, px, py, x_bar0, tag):
    """1.0 deep inset arrow (input -> output) and input bar on the flat top: v17's marks, with the
    input on the INPUT_SIDE (v17 and VCA v1: -X; VCA v2: +X)."""
    s = INPUT_SIDE
    pl_top = offset_plane(c, c.xYConstructionPlane, '%f mm' % Z_TOP, name='pl %s top' % tag)
    sk = c.sketches.add(pl_top)
    sk.name = 'sk %s inset arrow' % tag
    add_poly(sk, [
        (px + s * 7.5, py - 1.7, Z_TOP), (px - s * 1.0, py - 1.7, Z_TOP), (px - s * 1.0, py - 4.3, Z_TOP),
        (px - s * 8.0, py + 0.0, Z_TOP), (px - s * 1.0, py + 4.3, Z_TOP), (px - s * 1.0, py + 1.7, Z_TOP),
        (px + s * 7.5, py + 1.7, Z_TOP),
    ])
    extrude(c, profile_by_area(sk), CUT, '1.0 mm', (0, 0, -1), participants=[b], name='%s inset arrow' % tag)
    sk.isLightBulbOn = False
    sk = c.sketches.add(pl_top)
    sk.name = 'sk %s inset input bar' % tag
    x_a, x_b = px + s * x_bar0, px + s * (x_bar0 + 2.2)
    add_poly(sk, _rect_xy(min(x_a, x_b), max(x_a, x_b), py + PORT_YC - 3.6, py + PORT_YC + 3.6, Z_TOP))
    extrude(c, profile_by_area(sk), CUT, '1.0 mm', (0, 0, -1), participants=[b], name='%s inset input bar' % tag)
    sk.isLightBulbOn = False


def top_chamfer(c, b, tag):
    _add_chamfer(c, edges_where(b, lambda e, lo, hi: at_z(lo, hi, Z_TOP)), '0.6 mm', '%s top rim chamfer' % tag)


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
    out = [('enclosure', os.path.join(VCA_DIR, 'Enclosure.stl')), ('back cap', os.path.join(VCA_DIR, 'Cap.stl')),
           ('ring v2', RING_V2_STL)]
    for label, path in out:
        if not os.path.exists(path):
            raise RuntimeError('Missing reference mesh %s. Put the VCA STLs in reference/ (see reference/README.md) '
                               'or pass --set vca_dir=... / ring_stl=...' % path)
    return out
