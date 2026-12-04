# Shared helpers. run.py puts this file in front of every step script before sending it to Fusion,
# so a step can use everything defined here without importing it.
#
# A step defines run(_context), logs with log(...), and ends with finish().
# A step that edits the design wraps its edits in `with StepGuard('label'):`.

import json
import math
import os
import re
import traceback

import adsk.core
import adsk.fusion

# run.py fills in the four values below. (To run a step by hand inside Fusion, fill them in yourself.)
PROJECT_DIR = __PROJECT_DIR__     # folder for backups, renders and versions, as a string with forward slashes
ARGS = __ARGS__                   # dict made from --set key=value
DOC = __DOC__                     # document tag from --doc or fusion_doc.txt; '' means whichever design is active
WRITE = __WRITE__                 # True when run with --write
MM = 0.1                          # Fusion's internal length unit is cm: multiply mm by MM

app = adsk.core.Application.get()


def _design_of(doc):
    return adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))


def _tag_of(des):
    attr = des.attributes.itemByName('cad_agent', 'doc') if des else None
    return attr.value if attr else None


def _open_doc(tag):
    """Make the Fusion document tagged `tag` the active one. Unsaved documents are all called
    'Untitled', so the tag is stored as an attribute on the design."""
    docs = [app.documents.item(i) for i in range(app.documents.count)]
    tagged = [d for d in docs if _tag_of(_design_of(d)) == tag]
    if len(tagged) > 1:
        raise RuntimeError('%d open Fusion documents are tagged %r. A backup or version copy keeps its tag, '
                           'so close the copies and leave one open.' % (len(tagged), tag))
    if tagged:
        if _tag_of(adsk.fusion.Design.cast(app.activeProduct)) != tag:
            tagged[0].activate()
            adsk.doEvents()
    elif not WRITE:
        raise RuntimeError('No open Fusion document is tagged %r. If its design is closed, reopen it. To tag '
                           'the design that is open now, run steps/tag_this_design.py. To start a new empty '
                           'document with this tag, run any step with --write.' % tag)
    else:
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        _design_of(doc).attributes.add('cad_agent', 'doc', tag)
        adsk.doEvents()
    if _tag_of(adsk.fusion.Design.cast(app.activeProduct)) != tag:
        raise RuntimeError('Could not make the Fusion document tagged %r the active one.' % tag)


if DOC:
    _open_doc(DOC)
design = adsk.fusion.Design.cast(app.activeProduct)
if not design:
    raise RuntimeError('No active design. Open one in the Design workspace and make it the active tab.')
root = design.rootComponent
LOG = []
_FINISHED = False


def log(*args):
    LOG.append(' '.join(str(a) for a in args))


def finish():
    """Print the log, and also write it to _last_output.txt (Fusion's own output capture sometimes returns nothing).
    run.py calls this for you at the end of a step if the step did not."""
    global _FINISHED
    _FINISHED = True
    text = '\n'.join(LOG)
    try:
        with open(os.path.join(PROJECT_DIR, '_last_output.txt'), 'w', encoding='utf-8') as fh:
            fh.write(text)
    except Exception:
        pass
    print(text)


def _finish_once():
    if not _FINISHED:
        finish()


def need_write(what):
    """Stop with a clear message when something that changes Fusion's state is asked for without --write."""
    if not WRITE:
        raise RuntimeError('%s needs --write.' % what)


# ---------------------------------------------------------------- timeline

def timeline():
    """The design's timeline, or None for a design without history (direct modelling, some imports)."""
    if design.designType != adsk.fusion.DesignTypes.ParametricDesignType:
        return None
    return design.timeline


def timeline_items():
    """Every timeline item, including the ones inside groups. A plain loop over the timeline skips
    whatever sits inside a collapsed group."""
    tl = timeline()
    out = []
    for i in range(tl.count if tl else 0):
        item = tl.item(i)
        if item.isGroup:
            group = adsk.fusion.TimelineGroup.cast(item)
            for j in range(group.count if group else 0):
                out.append(group.item(j))
        else:
            out.append(item)
    return out


def timeline_summary():
    tl = timeline()
    if tl is None:
        return 'no timeline (this design has no history)'
    return '%d rows, %d items, marker at %d' % (tl.count, len(timeline_items()), tl.markerPosition)


def group_since(start, name):
    """Put the timeline rows added since row index `start` into one named group, so the change can be
    switched off in one click. Call it after a StepGuard block has finished, never inside one."""
    tl = timeline()
    if tl is None or tl.count - start < 2:
        return None
    try:
        g = tl.timelineGroups.add(start, tl.count - 1)
        g.name = name
        return g
    except Exception as exc:
        log('could not group timeline rows %d..%d as %r: %s' % (start, tl.count - 1, name, exc))
        return None


def out_dir(name):
    """Folder PROJECT_DIR/name, created if missing."""
    path = os.path.join(PROJECT_DIR, name).replace('/', os.sep)
    os.makedirs(path, exist_ok=True)
    return path


def safe_name(text):
    return re.sub(r'[^A-Za-z0-9._-]+', '_', text).strip('_') or 'design'


# ---------------------------------------------------------------- points, values, lookups

def P(x, y, z):
    """Model-space point from millimetres."""
    return adsk.core.Point3D.create(x * MM, y * MM, z * MM)


def Pt(t):
    return P(*t)


def vi(expr):
    """Value input from an expression string such as '12 mm' or '30 deg'."""
    return adsk.core.ValueInput.createByString(expr)


def comp(name):
    for c in design.allComponents:
        if c.name == name:
            return c
    raise RuntimeError('No component named %r' % name)


def body(comp_name, body_name):
    b = comp(comp_name).bRepBodies.itemByName(body_name)
    if b is None:
        raise RuntimeError('No body %r in %r' % (body_name, comp_name))
    return b


def occ_of(component):
    if component == root:
        return None
    occs = root.allOccurrencesByComponent(component)
    return occs.item(0) if occs.count else None


def proxy(b):
    """The body as seen from the root component (applies its occurrence's position)."""
    occ = occ_of(b.parentComponent)
    return b.createForAssemblyContext(occ) if occ else b


def visible_solids():
    """Every visible solid body as (label, occurrence or None, body). Root-level bodies have no occurrence."""
    rows = []
    for b in root.bRepBodies:
        if b.isSolid and b.isVisible:
            rows.append(('%s / %s' % (root.name, b.name), None, b))
    for o in root.allOccurrences:
        if not o.isVisible:               # false when the occurrence or any parent assembly is hidden
            continue
        for b in o.component.bRepBodies:
            if b.isSolid and b.createForAssemblyContext(o).isVisible:
                rows.append(('%s / %s' % (o.fullPathName, b.name), o, b))
    return rows


# ---------------------------------------------------------------- parameters

def ensure_param(name, expr, unit='mm', comment=''):
    p = design.userParameters.itemByName(name)
    if p is None:
        design.userParameters.add(name, vi(expr), unit, comment)
        log('param added', name, '=', expr)
    else:
        log('param kept', name, '=', p.expression)
    return design.userParameters.itemByName(name)


def pv(name):
    """Current value of a user parameter in mm (or the plain number for other units)."""
    p = design.userParameters.itemByName(name)
    if p is None:
        raise RuntimeError('Missing user parameter %s' % name)
    return p.value / MM if p.unit == 'mm' else p.value


# ---------------------------------------------------------------- sketches and features

def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def sk_pt(sketch, t):
    """Sketch-space point from a model point given as an mm tuple."""
    return sketch.modelToSketchSpace(Pt(t))


def sketch_normal(sketch):
    n = sketch.xDirection.crossProduct(sketch.yDirection)
    n.normalize()
    return (n.x, n.y, n.z)


def add_poly(sketch, pts):
    """Closed polygon through model points (mm tuples)."""
    lines = sketch.sketchCurves.sketchLines
    sp = [sk_pt(sketch, p) for p in pts]
    made = []
    for i in range(len(sp)):
        a = made[-1].endSketchPoint if made else sp[0]
        b = made[0].startSketchPoint if i == len(sp) - 1 else sp[i + 1]
        made.append(lines.addByTwoPoints(a, b))
    return made


def add_circle(sketch, c, d, expr=None):
    """Circle of diameter d (mm) at model point c. expr, if given, becomes the driving diameter."""
    circ = sketch.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sketch, c), d * MM / 2)
    if expr:
        try:
            g = circ.centerSketchPoint.geometry
            dim = sketch.sketchDimensions.addDiameterDimension(
                circ, adsk.core.Point3D.create(g.x + d * MM, g.y + d * MM, 0))
            dim.parameter.expression = expr
        except Exception as exc:
            log('dimension failed for', expr, exc)
    return circ


def profile_by_area(sketch, smallest=True):
    """One profile of a sketch, chosen by size. A sketch drawn on a face also picks up the face's
    outline as extra profiles, so always choose the profile you mean instead of taking all of them."""
    best = None
    for p in sketch.profiles:
        a = p.areaProperties().area
        if best is None or (a < best[0] if smallest else a > best[0]):
            best = (a, p)
    if best is None:
        raise RuntimeError('Sketch %r has no closed profile.' % sketch.name)
    col = adsk.core.ObjectCollection.create()
    col.add(best[1])
    return col


def extrude(component, profiles, operation, dist_expr, direction, participants=None, name=None):
    """One-sided extrude of profiles along a model direction (unit tuple)."""
    feats = component.features.extrudeFeatures
    ext_in = feats.createInput(profiles, operation)
    sk = profiles.item(0).parentSketch if hasattr(profiles, 'item') else profiles.parentSketch
    sgn = dot(sketch_normal(sk), direction)
    d = adsk.fusion.ExtentDirections.PositiveExtentDirection if sgn > 0 else \
        adsk.fusion.ExtentDirections.NegativeExtentDirection
    ext_in.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi(dist_expr)), d)
    if participants is not None:
        ext_in.participantBodies = list(participants)
    f = feats.add(ext_in)
    if name:
        f.name = name
    return f


def extrude_through(component, profiles, operation, reach_expr='120 mm', participants=None, name=None):
    """Extrude both ways from the sketch plane. reach_expr is the TOTAL length, half on each side, so
    the default reaches 60 mm each way: make it longer for a part further from the sketch plane.
    Use this for a through cut: Fusion's own 'through all, symmetric' option cut only one side."""
    feats = component.features.extrudeFeatures
    ei = feats.createInput(profiles, operation)
    ei.setSymmetricExtent(vi(reach_expr), True, vi('0 deg'))
    if participants is not None:
        ei.participantBodies = list(participants)
    f = feats.add(ei)
    if name:
        f.name = name
    return f


def offset_plane(component, ref, expr, name=None):
    planes = component.constructionPlanes
    pin = planes.createInput()
    pin.setByOffset(ref, vi(expr))
    pl = planes.add(pin)
    if name:
        pl.name = name
    return pl


# ---------------------------------------------------------------- measurements

def volume_mm3(b):
    return b.physicalProperties.volume * 1000.0


def bbox_mm(b):
    bb = b.boundingBox
    return [[round(v / MM, 3) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z)],
            [round(v / MM, 3) for v in (bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)]]


# ---------------------------------------------------------------- safety

class StepGuard:
    """If the step fails, delete the timeline rows it added. That is all it undoes: features the step
    deleted or edited, parameters, names and visibility stay changed, so look at the model after a failure.
    Do not create timeline groups inside a guard; call group_since() after it has finished."""

    def __init__(self, label):
        self.label = label
        self.tl = timeline()
        if self.tl is not None and self.tl.markerPosition != self.tl.count:
            raise RuntimeError('The timeline marker is at row %d of %d. Move it to the end first: new features '
                               'would land in the middle and could not be rolled back safely.'
                               % (self.tl.markerPosition, self.tl.count))
        self.start = self.tl.count if self.tl is not None else 0

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        tl = self.tl
        if et is None:
            log('[%s] ok, timeline %d -> %d' % (self.label, self.start, tl.count if tl is not None else 0))
            return False
        log('[%s] FAILED: %s' % (self.label, ev))
        log(''.join(traceback.format_exception(et, ev, tb))[-2500:])
        if tl is None:
            log('  NOT ROLLED BACK: this design has no timeline, so the step\'s changes are still there.')
            return True
        for i in range(tl.count - 1, self.start - 1, -1):
            try:
                tl.item(i).entity.deleteMe()
            except Exception as exc:
                log('  could not delete timeline item', i, exc)
        if tl.count == self.start:
            log('  rolled back to timeline count', tl.count)
        else:
            log('  ROLLBACK INCOMPLETE: the timeline has %d rows, it had %d before the step. Inspect it.'
                % (tl.count, self.start))
        return True


def run(_context: str):
    pass
