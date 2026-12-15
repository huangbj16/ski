# Read-only kinematic & clearance check for Waterproof Coupons 1-3:
#   1. Coupon 1: C1 Keyed Bead Washer axial drop-in insertion (Z offset 0..+9 mm) vs C1 Joystick Block
#   2. Coupon 1: v9 Joystick Cap envelope (Ø 8.5 stem + Ø 24 pad flare) at max ±4.0 mm lateral slide
#      + -0.8 mm center-click vs C1 Joystick Block, Washer, and Threaded Bezel Nut
#   3. Coupon 2: v9 Upper/Lower Button Plungers (18.0 x 9.0 mm paddles at Y = ±10.5 mm) through
#      C2 Button Plate and C2 Bead Bezel

tbm = adsk.fusion.TemporaryBRepManager.get()


def _world_copy(cname, bname):
    c = comp(cname)
    b = body(cname, bname)
    t = tbm.copy(b)
    occ = occ_of(c)
    if occ is not None:
        tbm.transform(t, occ.transform2 if hasattr(occ, 'transform2') else occ.transform)
    return t


def _vol_intersect(a, b):
    if not a.boundingBox.intersects(b.boundingBox):
        return 0.0
    a2 = tbm.copy(a)
    tbm.booleanOperation(a2, tbm.copy(b), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return a2.volume * 1000.0 if a2 else 0.0


def _translate(tb, dx, dy, dz):
    c = tbm.copy(tb)
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(dx * MM, dy * MM, dz * MM)
    tbm.transform(c, m)
    return c


def run(_context: str):
    blk = _world_copy('C1 Joystick Block', 'C1 Joystick Block')
    wsh = _world_copy('C1 Keyed Bead Washer', 'C1 Keyed Bead Washer')
    nut = _world_copy('C1 Threaded Bezel Nut', 'C1 Threaded Bezel Nut')

    # 1. C1 Keyed Bead Washer axial drop-in insertion check (dz = 0, 1, 2, 4, 6, 8 mm)
    max_wsh = 0.0
    for dz in (0.0, 1.0, 2.0, 4.0, 6.0, 8.0):
        v = _vol_intersect(_translate(wsh, 0.0, 0.0, dz), blk)
        max_wsh = max(max_wsh, v)
    log('C1 washer axial drop-in (0..8 mm) max overlap: %.4f mm3' % max_wsh)

    # 2. v9 Joystick Cap envelope vs all 3 Coupon 1 parts at simultaneous ±4.0 mm slide + -0.8 mm click
    # In v9: HAT face at Z=0, stem Ø 8.5 from Z=0.8..10.0, cone flare Ø 8.5->24.0 from Z=10.0..12.0, pad Z=12.0..14.3
    stem = tbm.createCylinderOrCone(P(0, 0, 0.8), 4.25 * MM, P(0, 0, 10.0), 4.25 * MM)
    flare = tbm.createCylinderOrCone(P(0, 0, 10.0), 4.25 * MM, P(0, 0, 12.0), 12.0 * MM)
    pad = tbm.createCylinderOrCone(P(0, 0, 12.0), 12.0 * MM, P(0, 0, 14.3), 12.0 * MM)
    cap = tbm.copy(stem)
    tbm.booleanOperation(cap, flare, adsk.fusion.BooleanTypes.UnionBooleanType)
    tbm.booleanOperation(cap, pad, adsk.fusion.BooleanTypes.UnionBooleanType)

    max_cap = 0.0
    worst = None
    for ang_deg in range(0, 360, 45):
        ang = math.radians(ang_deg)
        dx, dy = 4.0 * math.cos(ang), 4.0 * math.sin(ang)
        for dz in (0.0, -0.8):
            cm = _translate(cap, dx, dy, dz)
            for pname, part in [('Block', blk), ('Washer', wsh), ('Nut', nut)]:
                v = _vol_intersect(cm, part)
                if v > max_cap:
                    max_cap = v
                    worst = (ang_deg, dz, pname, v)
    log('C1 v9 Joystick Cap (±4.0 mm slide + -0.8 mm click) max overlap: %.4f mm3 %s' % (max_cap, worst or '(clear)'))

    # 3. v9 Back Button Paddles (18.0 x 9.0 mm at X=65, Y=±10.5) through C2 Plate & Bezel
    c2_pl = _world_copy('C2 Button Plate', 'C2 Button Plate')
    c2_bz = _world_copy('C2 Bead Bezel', 'C2 Bead Bezel')
    max_pad = 0.0
    for ys in (-10.5, 10.5):
        box = adsk.core.OrientedBoundingBox3D.create(
            P(65.0, ys, 6.0),
            adsk.core.Vector3D.create(1, 0, 0),
            adsk.core.Vector3D.create(0, 1, 0),
            18.0 * MM, 9.0 * MM, 14.0 * MM,
        )
        paddle = tbm.createBox(box)
        for pname, part in [('C2 Plate', c2_pl), ('C2 Bezel', c2_bz)]:
            v = _vol_intersect(paddle, part)
            max_pad = max(max_pad, v)
    log('C2 v9 Button Paddles (18.0x9.0 mm @ 21 mm pitch) max overlap: %.4f mm3' % max_pad)
    finish()
