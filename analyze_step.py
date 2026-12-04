"""Summarise a STEP file: solids, bounding boxes, analytic faces, and HLR renders."""
import sys, math, json
from collections import defaultdict
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve
from OCP.GeomAbs import (GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Sphere,
                         GeomAbs_Torus, GeomAbs_BSplineSurface, GeomAbs_SurfaceOfRevolution,
                         GeomAbs_SurfaceOfExtrusion)
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.GCPnts import GCPnts_QuasiUniformDeflection

NAMES = {GeomAbs_Plane: "plane", GeomAbs_Cylinder: "cyl", GeomAbs_Cone: "cone",
         GeomAbs_Sphere: "sphere", GeomAbs_Torus: "torus", GeomAbs_BSplineSurface: "bspline",
         GeomAbs_SurfaceOfRevolution: "revolve", GeomAbs_SurfaceOfExtrusion: "extrusion"}


def r(v, n=3):
    v = round(v, n)
    return 0.0 if v == 0 else v


def vec(p):
    return (r(p.X()), r(p.Y()), r(p.Z()))


def load(path):
    rd = STEPControl_Reader()
    assert rd.ReadFile(path) == 1, "read failed"
    rd.TransferRoots()
    return rd.OneShape()


def solids(shape):
    out, ex = [], TopExp_Explorer(shape, TopAbs_SOLID)
    while ex.More():
        out.append(TopoDS.Solid(ex.Current()))
        ex.Next()
    return out


def bbox(s):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(s, b, False, False)
    lo_, hi_ = b.CornerMin(), b.CornerMax()
    x0, y0, z0, x1, y1, z1 = lo_.X(), lo_.Y(), lo_.Z(), hi_.X(), hi_.Y(), hi_.Z()
    return [r(x0), r(y0), r(z0)], [r(x1), r(y1), r(z1)]


def volume(s):
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(s, g)
    return g.Mass(), vec(g.CentreOfMass())


def faces(s, verbose):
    ex = TopExp_Explorer(s, TopAbs_FACE)
    rows = []
    while ex.More():
        f = TopoDS.Face(ex.Current())
        a = BRepAdaptor_Surface(f)
        t = a.GetType()
        g = GProp_GProps()
        BRepGProp.SurfaceProperties_s(f, g)
        area = r(g.Mass(), 2)
        fb = bbox(f)
        kind = NAMES.get(t, str(t))
        info = ""
        if t == GeomAbs_Plane:
            pl = a.Plane()
            n = pl.Axis().Direction()
            d = n.X() * pl.Location().X() + n.Y() * pl.Location().Y() + n.Z() * pl.Location().Z()
            info = f"n={vec(n)} d={r(d)}"
        elif t == GeomAbs_Cylinder:
            c = a.Cylinder()
            info = f"R={r(c.Radius())} axis={vec(c.Axis().Direction())} at={vec(c.Location())}"
        elif t == GeomAbs_Cone:
            c = a.Cone()
            info = f"half={r(math.degrees(c.SemiAngle()))}deg axis={vec(c.Axis().Direction())} apex={vec(c.Apex())}"
        elif t == GeomAbs_Torus:
            c = a.Torus()
            info = f"R={r(c.MajorRadius())} r={r(c.MinorRadius())} axis={vec(c.Axis().Direction())} at={vec(c.Location())}"
        elif t == GeomAbs_Sphere:
            c = a.Sphere()
            info = f"R={r(c.Radius())} at={vec(c.Location())}"
        rows.append((kind, area, info, fb))
        ex.Next()
    return rows


def render(shape, out_png, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    views = {"top (look -Z)": ((0, 0, 1), (1, 0, 0)), "front (look +Y)": ((0, -1, 0), (1, 0, 0)),
             "right (look -X)": ((1, 0, 0), (0, 1, 0)), "iso": ((1, -1, 1), None)}
    fig, axs = plt.subplots(2, 2, figsize=(14, 14))
    for ax, (name, (d, xd)) in zip(axs.flat, views.items()):
        ax2 = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*d), gp_Dir(*xd)) if xd else gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*d))
        algo = HLRBRep_Algo()
        algo.Add(shape)
        algo.Projector(HLRAlgo_Projector(ax2))
        algo.Update()
        algo.Hide()
        h = HLRBRep_HLRToShape(algo)
        for getter, style in ((h.HCompound, dict(color="#bbbbbb", lw=0.5, ls="--")),
                              (h.OutLineHCompound, dict(color="#bbbbbb", lw=0.5, ls="--")),
                              (h.VCompound, dict(color="k", lw=1.0)),
                              (h.OutLineVCompound, dict(color="k", lw=1.0)),
                              (h.Rg1LineVCompound, dict(color="k", lw=0.5))):
            comp = getter()
            if comp is None or comp.IsNull():
                continue
            ex = TopExp_Explorer(comp, TopAbs_EDGE)
            while ex.More():
                c = BRepAdaptor_Curve(TopoDS.Edge(ex.Current()))
                try:
                    disc = GCPnts_QuasiUniformDeflection(c, 0.05)
                    pts = [c.Value(disc.Parameter(i)) for i in range(1, disc.NbPoints() + 1)]
                    ax.plot([p.X() for p in pts], [p.Y() for p in pts], **style)
                except Exception:
                    pass
                ex.Next()
        ax.set_aspect("equal")
        ax.set_title(name)
        ax.grid(True, lw=0.3, alpha=0.5)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(out_png, dpi=70)
    plt.close(fig)


def main():
    path, out_png = sys.argv[1], sys.argv[2]
    verbose = len(sys.argv) > 3 and sys.argv[3] == "-v"
    only = int(sys.argv[4]) if len(sys.argv) > 4 else None
    shape = load(path)
    ss = solids(shape)
    print("solids:", len(ss), "overall bbox:", bbox(shape))
    for i, s in enumerate(ss):
        if only is not None and i != only:
            continue
        v, com = volume(s)
        lo, hi = bbox(s)
        size = [r(hi[k] - lo[k]) for k in range(3)]
        rows = faces(s, verbose)
        kinds = defaultdict(int)
        for k, *_ in rows:
            kinds[k] += 1
        print(f"\n[{i}] vol={r(v,1)} mm3 bbox={lo}..{hi} size={size} com={com} faces={dict(kinds)}")
        if verbose:
            for k, area, info, fb in sorted(rows, key=lambda x: (x[0], x[2])):
                print(f"   {k:8s} A={area:9.2f} {info}  bb={fb[0]}..{fb[1]}")
    if only is not None:
        shape = ss[only]
    render(shape, out_png, path.replace("\\", "/").split("/")[-1] + (f" solid {only}" if only is not None else ""))


main()
