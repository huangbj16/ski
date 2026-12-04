"""Export Timeline -- a Fusion script.

Writes the active design's timeline (every step with its inputs), its parameters,
and its component/body tree to one JSON file, so the design history can be read
outside Fusion.

Run it from Fusion: Utilities > Add-Ins > Scripts and Add-Ins, add this folder,
select "ExportTimeline", Run.

The script only reads the design. To read feature inputs it can move the timeline
marker back step by step; the marker is put back where it was at the end.

Units: every raw number is in Fusion's internal units (lengths in cm, angles in
radians, areas in cm^2, volumes in cm^3). Parameter "expression" strings are in
the units shown in Fusion's own dialogs.
"""

import datetime
import json
import os
import re
import traceback

import adsk.core
import adsk.fusion

MAX_DEPTH = 4            # how many nested API objects to follow below a timeline entity
MAX_ITEMS = 300          # most items listed from one collection on a feature
MAX_SKETCH_ITEMS = 5000  # most curves / points / constraints listed per sketch

ERR = '__error__'

# Properties never read: bookkeeping, back-references, or expensive to compute.
SKIP = {
    'thisown', 'objectType', 'isValid', 'entityToken', 'attributes', 'nativeObject',
    'assemblyContext', 'timelineObject', 'parentDesign', 'parentTimeline', 'parentSketch',
    'asNurbsCurve', 'evaluator', 'physicalProperties', 'dependentParameters',
    'dependencyParameters', 'linkedFeatures', 'revisionId', 'meshManager',
    'preciseBoundingBox', 'orientedMinimumBoundingBox',
}

# On the timeline entity itself these are result geometry: report the count only.
COUNT_ONLY = {'faces', 'startFaces', 'endFaces', 'sideFaces'}


def _types(module, names):
    found = (getattr(module, name, None) for name in names)
    return tuple(t for t in found if isinstance(t, type))


# Objects that are described by a short reference instead of being read in full.
REF_TYPES = _types(adsk.fusion, [
    'BRepBody', 'BRepFace', 'BRepEdge', 'BRepVertex', 'BRepLoop', 'BRepCoEdge', 'BRepShell',
    'BRepLump', 'BRepWire', 'MeshBody', 'Sketch', 'SketchEntity', 'SketchDimension',
    'GeometricConstraint', 'SketchText', 'Profile', 'ConstructionPlane', 'ConstructionAxis',
    'ConstructionPoint', 'Component', 'Occurrence', 'Feature', 'Design', 'Timeline',
    'TimelineObject', 'Joint', 'AsBuiltJoint', 'JointOrigin', 'RigidGroup', 'TSplineBody',
    'TSplineFace', 'TSplineEdge', 'TSplineVertex',
])

# adsk.core objects that are plain geometry and safe to read in full. Every other
# adsk.core object (documents, cloud data files, materials, UI) becomes a reference.
CORE_GEOMETRY = _types(adsk.core, [
    'Curve2D', 'Curve3D', 'Surface', 'BoundingBox2D', 'BoundingBox3D',
    'OrientedBoundingBox3D', 'ObjectCollection',
])

T_NUMERIC = _types(adsk.core, ['Point2D', 'Point3D', 'Vector2D', 'Vector3D', 'Matrix2D', 'Matrix3D'])
T_PARAMETER = _types(adsk.fusion, ['Parameter'])
T_USER_PARAMETER = _types(adsk.fusion, ['UserParameter'])
T_GROUP = _types(adsk.fusion, ['TimelineGroup'])
T_SKETCH = _types(adsk.fusion, ['Sketch'])
T_SKETCH_ENTITY = _types(adsk.fusion, ['SketchEntity'])
T_PROFILE = _types(adsk.fusion, ['Profile'])
T_BODY = _types(adsk.fusion, ['BRepBody'])
T_FACE = _types(adsk.fusion, ['BRepFace'])
T_EDGE = _types(adsk.fusion, ['BRepEdge'])
T_VERTEX = _types(adsk.fusion, ['BRepVertex'])
T_OCCURRENCE = _types(adsk.fusion, ['Occurrence'])

_props_cache = {}
_enum_cache = {}
_ids = {}                  # entity token -> (sketch name, id inside that sketch)
_ctx = {'sketch': None}    # name of the sketch currently being dumped
_script_bugs = []          # exceptions that are not Fusion API errors


class Cancelled(Exception):
    pass


# ---------------------------------------------------------------- helpers

def err(exc):
    """Turn an exception into an error marker. Fusion reports unreadable properties
    as RuntimeError; anything else points at a mistake in this script, so keep it."""
    missing_object = isinstance(exc, AttributeError) and str(exc).startswith("'NoneType'")
    if not isinstance(exc, RuntimeError) and not missing_object:
        where = ''
        frames = traceback.extract_tb(exc.__traceback__)
        if frames:
            where = ' (line %d in %s)' % (frames[-1].lineno, frames[-1].name)
        note = '%s: %s%s' % (type(exc).__name__, exc, where)
        if note not in _script_bugs and len(_script_bugs) < 60:
            _script_bugs.append(note)
    lines = str(exc).strip().splitlines()
    return {ERR: lines[0][:200] if lines else type(exc).__name__}


def is_err(value):
    return isinstance(value, dict) and ERR in value


def quiet(fn):
    try:
        return fn()
    except Exception as exc:
        err(exc)
        return None


def num(value):
    if isinstance(value, float):
        if value != value or value in (float('inf'), float('-inf')):
            return str(value)
        return round(value, 9)
    return value


def is_api_object(value):
    return isinstance(getattr(type(value), 'objectType', None), property)


def short_type(obj):
    try:
        return obj.objectType.split('::')[-1]
    except Exception:
        return type(obj).__name__


def props_of(cls):
    """{property name: return type of its getter} for an API class and its bases."""
    table = _props_cache.get(cls)
    if table is None:
        table = {}
        for klass in cls.__mro__:
            for name, attr in vars(klass).items():
                if name.startswith('_') or name in table or not isinstance(attr, property):
                    continue
                annotations = getattr(attr.fget, '__annotations__', None) or {}
                table[name] = str(annotations.get('return', ''))
        _props_cache[cls] = table
    return table


def enum_name(annotation, value):
    """Name of an enum value, found through the getter's declared return type."""
    names = _enum_cache.get(annotation)
    if names is None:
        names = {}
        parts = annotation.split('.')
        if len(parts) == 3 and parts[0] == 'adsk':
            cls = getattr(getattr(adsk, parts[1], None), parts[2], None)
            if isinstance(cls, type) and not hasattr(cls, 'objectType'):
                for key, val in vars(cls).items():
                    if not key.startswith('_') and isinstance(val, int) and not isinstance(val, bool):
                        names[int(val)] = key
        _enum_cache[annotation] = names
    return names.get(value)


def each(coll, cap=MAX_SKETCH_ITEMS):
    """Iterate an API collection (count / item) without stopping on a bad item."""
    if coll is None:
        return
    try:
        count = min(coll.count, cap)
    except Exception as exc:
        err(exc)
        return
    for i in range(count):
        try:
            item = coll.item(i)
        except Exception as exc:
            err(exc)
            continue
        if item is not None:
            yield item


# ---------------------------------------------------------------- generic reader

def dump(value, annotation='', depth=0):
    """Convert any API value into JSON-friendly data."""
    if value is None or isinstance(value, (bool, str)):
        return value
    if isinstance(value, int):
        return enum_name(annotation, value) or int(value)
    if isinstance(value, float):
        return num(value)
    if isinstance(value, (list, tuple)):
        inner = annotation[5:-1] if annotation.startswith('list[') and annotation.endswith(']') else ''
        out = [dump(v, inner, depth) for v in value[:MAX_ITEMS]]
        if len(value) > MAX_ITEMS:
            out.append({'truncated': len(value) - MAX_ITEMS})
        return out
    if not is_api_object(value):
        # Fusion returns some lists as its own vector type (BRepBodyVector, Point3DVector...).
        try:
            items = list(value)
        except TypeError:
            return str(value)
        return dump(items, annotation, depth)
    if isinstance(value, T_NUMERIC):                       # points, vectors, matrices
        return [num(x) for x in value.asArray()]
    if isinstance(value, T_PARAMETER):
        return param_brief(value)
    if isinstance(value, REF_TYPES) or type(value).__name__.startswith('Configuration'):
        return ref(value)
    if type(value).__module__.endswith('core') and not isinstance(value, CORE_GEOMETRY):
        return ref(value)
    if 'count' in props_of(type(value)) and callable(getattr(type(value), 'item', None)):
        return dump_collection(value, depth)
    if depth >= MAX_DEPTH:
        return {'type': short_type(value)}
    return walk(value, depth + 1)


def dump_collection(coll, depth):
    count = coll.count
    out = []
    for i in range(min(count, MAX_ITEMS)):
        try:
            out.append(dump(coll.item(i), '', depth))
        except Exception as exc:
            out.append(err(exc))
    if count > MAX_ITEMS:
        return {'count': count, 'firstItems': out}
    return out


def walk(obj, depth):
    """Read every property of an API object."""
    out = {'type': short_type(obj)}
    for name, annotation in props_of(type(obj)).items():
        if name in SKIP:
            continue
        try:
            value = getattr(obj, name)
            if depth == 0 and name in COUNT_ONLY and value is not None:
                out[name] = {'count': value.count}
            else:
                out[name] = dump(value, annotation, depth)
        except Exception as exc:
            out[name] = err(exc)
    return out


def read(obj, name, depth=MAX_DEPTH - 1):
    """Read one named property (enum values come back as names)."""
    props = props_of(type(obj))
    if name not in props:
        return err(AttributeError('%s has no property %s' % (type(obj).__name__, name)))
    try:
        return dump(getattr(obj, name), props[name], depth)
    except Exception as exc:
        return err(exc)


def param_brief(param):
    out = {'parameter': quiet(lambda: param.name), 'expression': quiet(lambda: param.expression)}
    try:
        out['value'] = num(param.value)
    except Exception:
        pass                      # text parameters have no numeric value
    out['unit'] = quiet(lambda: param.unit)
    return out


def ref(obj):
    """Short description of an entity that something else points at."""
    out = {'ref': short_type(obj)}
    if 'name' in props_of(type(obj)):
        name = quiet(lambda: obj.name)
        if name:
            out['name'] = name
    geometry_depth = MAX_DEPTH - 1
    if isinstance(obj, T_SKETCH_ENTITY):
        known = _ids.get(quiet(lambda: obj.entityToken))
        if known:
            out['id'] = known[1]
            if known[0] != _ctx['sketch']:
                out['sketch'] = known[0]
        else:
            out['sketch'] = quiet(lambda: obj.parentSketch.name)
            if 'geometry' in props_of(type(obj)):
                out['geometry'] = quiet(lambda: dump(obj.geometry, '', geometry_depth))
    elif isinstance(obj, T_PROFILE):
        known = _ids.get(quiet(lambda: obj.entityToken))
        if known:
            out['sketch'], out['index'] = known
        else:
            out['sketch'] = quiet(lambda: obj.parentSketch.name)
        out['boundingBox'] = quiet(lambda: dump(obj.boundingBox, '', geometry_depth))
    elif isinstance(obj, T_FACE):
        out['body'] = quiet(lambda: obj.body.name)
        out['geometry'] = quiet(lambda: dump(obj.geometry, '', geometry_depth))
        out['area'] = quiet(lambda: num(obj.area))
        out['centroid'] = quiet(lambda: dump(obj.centroid))
    elif isinstance(obj, T_EDGE):
        out['body'] = quiet(lambda: obj.body.name)
        out['geometry'] = quiet(lambda: dump(obj.geometry, '', geometry_depth))
        out['length'] = quiet(lambda: num(obj.length))
        out['start'] = quiet(lambda: dump(obj.startVertex.geometry))
        out['end'] = quiet(lambda: dump(obj.endVertex.geometry))
    elif isinstance(obj, T_VERTEX):
        out['body'] = quiet(lambda: obj.body.name)
        out['point'] = quiet(lambda: dump(obj.geometry))
    elif isinstance(obj, T_BODY):
        out['component'] = quiet(lambda: obj.parentComponent.name)
    elif isinstance(obj, T_OCCURRENCE):
        out['component'] = quiet(lambda: obj.component.name)
    return out


# ---------------------------------------------------------------- sketches

SKETCH_HEADER = (
    'name', 'isVisible', 'isFullyConstrained', 'isParametric', 'healthState',
    'errorOrWarningMessage', 'parentComponent', 'referencePlane', 'origin', 'xDirection',
    'yDirection', 'transform', 'boundingBox',
)
CURVE_FLAGS = ('isConstruction', 'isReference', 'isFixed', 'isFullyConstrained', 'length', 'geometry')
CURVE_POINTS = (('startSketchPoint', 'start'), ('endSketchPoint', 'end'), ('centerSketchPoint', 'center'))


def register(obj, sketch_name, ident):
    token = quiet(lambda: obj.entityToken)
    if token:
        _ids[token] = (sketch_name, ident)


def local_id(obj):
    """Id of a sketch entity inside the sketch being dumped, or a reference to it."""
    if obj is None:
        return None
    known = _ids.get(quiet(lambda: obj.entityToken))
    if known and known[0] == _ctx['sketch']:
        return known[1]
    return ref(obj)


def dump_sketch(sketch, header_only=False):
    """A sketch: placement, points, curves, dimensions, constraints, profiles, texts.
    Curve geometry is in sketch coordinates; 'transform' maps them to model space."""
    out = {'type': 'Sketch'}
    for name in SKETCH_HEADER:
        out[name] = read(sketch, name)
    if header_only:
        return out

    sketch_name = out['name'] if isinstance(out['name'], str) else '?'
    previous = _ctx['sketch']
    _ctx['sketch'] = sketch_name
    try:
        points = []
        for i, point in enumerate(each(quiet(lambda: sketch.sketchPoints))):
            ident = 'p%d' % i
            register(point, sketch_name, ident)
            points.append({'id': ident, 'xyz': read(point, 'geometry')})
        out['points'] = points

        curves = []
        for i, curve in enumerate(each(quiet(lambda: sketch.sketchCurves))):
            ident = 'c%d' % i
            register(curve, sketch_name, ident)
            props = props_of(type(curve))
            entry = {'id': ident, 'type': short_type(curve)}
            for name in CURVE_FLAGS:
                if name in props:
                    entry[name] = read(curve, name)
            for name, key in CURVE_POINTS:
                if name in props:
                    try:
                        entry[key] = local_id(getattr(curve, name))
                    except Exception as exc:
                        err(exc)
            if entry.get('isReference') is True and 'referencedEntity' in props:
                try:
                    entry['referencedEntity'] = dump(curve.referencedEntity, '', MAX_DEPTH - 1)
                except Exception:
                    pass          # the projected source no longer exists at this point
            curves.append(entry)
        out['curves'] = curves

        out['dimensions'] = [walk(d, MAX_DEPTH - 2) for d in each(quiet(lambda: sketch.sketchDimensions))]
        out['constraints'] = [walk(c, MAX_DEPTH - 2) for c in each(quiet(lambda: sketch.geometricConstraints))]

        profiles = []
        for i, profile in enumerate(each(quiet(lambda: sketch.profiles))):
            register(profile, sketch_name, i)
            entry = {'index': i, 'boundingBox': read(profile, 'boundingBox')}
            try:
                entry['area'] = num(profile.areaProperties().area)
            except Exception as exc:
                err(exc)
            loops = []
            for loop in each(quiet(lambda: profile.profileLoops)):
                loop_curves = []
                for profile_curve in each(quiet(lambda: loop.profileCurves)):
                    try:
                        loop_curves.append(local_id(profile_curve.sketchEntity))
                    except Exception as exc:
                        err(exc)
                loops.append({'isOuter': read(loop, 'isOuter'), 'curves': loop_curves})
            entry['loops'] = loops
            profiles.append(entry)
        out['profiles'] = profiles

        texts = [walk(t, MAX_DEPTH - 2) for t in each(quiet(lambda: sketch.sketchTexts))]
        if texts:
            out['texts'] = texts
    finally:
        _ctx['sketch'] = previous
    return out


# ---------------------------------------------------------------- design-level tables

def dump_parameters(design):
    out = []
    for param in each(quiet(lambda: design.allParameters), 50000):
        entry = param_brief(param)
        entry = {'name': entry.pop('parameter'), **entry}
        entry['kind'] = 'user' if isinstance(param, T_USER_PARAMETER) else 'model'
        entry['comment'] = read(param, 'comment')
        props = props_of(type(param))
        if 'role' in props:
            entry['role'] = read(param, 'role')
        if 'createdBy' in props:
            entry['createdBy'] = read(param, 'createdBy', MAX_DEPTH)
        if 'component' in props:
            entry['component'] = quiet(lambda: param.component.name)
        out.append(entry)
    return out


def dump_body(body):
    out = {name: read(body, name) for name in ('name', 'isSolid', 'isVisible', 'volume', 'area', 'boundingBox')}
    out['material'] = quiet(lambda: body.material.name)
    out['faceCount'] = quiet(lambda: body.faces.count)
    out['edgeCount'] = quiet(lambda: body.edges.count)
    return out


def dump_components(design):
    out = []
    for comp in each(quiet(lambda: design.allComponents)):
        out.append({
            'name': read(comp, 'name'),
            'partNumber': read(comp, 'partNumber'),
            'description': read(comp, 'description'),
            'bodies': [dump_body(b) for b in each(quiet(lambda: comp.bRepBodies))],
            'sketches': [read(s, 'name') for s in each(quiet(lambda: comp.sketches))],
            'constructionPlanes': [read(p, 'name') for p in each(quiet(lambda: comp.constructionPlanes))],
        })
    return out


def dump_occurrences(occurrences, level=0):
    out = []
    if level > 25:
        return out
    for occ in each(occurrences):
        out.append({
            'name': read(occ, 'name'),
            'component': quiet(lambda: occ.component.name),
            'isGrounded': read(occ, 'isGrounded'),
            'isLightBulbOn': read(occ, 'isLightBulbOn'),
            'transform': read(occ, 'transform2'),
            'children': dump_occurrences(quiet(lambda: occ.childOccurrences), level + 1),
        })
    return out


# ---------------------------------------------------------------- timeline

def dump_entity(entity, header_only=False):
    if isinstance(entity, T_SKETCH):
        return dump_sketch(entity, header_only)
    return walk(entity, 0)


def describe_item(item, group, step):
    out = {'step': step, 'name': read(item, 'name'), 'group': group}
    for name in ('isSuppressed', 'isRolledBack', 'healthState', 'errorOrWarningMessage'):
        out[name] = read(item, name)
    entity = quiet(lambda: item.entity)
    out['entityType'] = short_type(entity) if entity is not None else None
    out['entity'] = dump_entity(entity) if entity is not None else None
    return out


def flatten(timeline):
    """Timeline rows in order as (item, group name), looking inside collapsed groups."""
    out = []
    for item in each(timeline, 100000):
        if quiet(lambda: item.isGroup):
            group_name = quiet(lambda: item.name)
            if isinstance(item, T_GROUP):
                for child in each(item, 100000):
                    out.append((child, group_name))
            else:
                out.append((item, group_name))
        else:
            group = quiet(lambda: item.parentGroup)
            out.append((item, quiet(lambda: group.name) if group is not None else None))
    return out


def has_error(node):
    if is_err(node):
        return True
    if isinstance(node, dict):
        return any(has_error(v) for v in node.values())
    if isinstance(node, list):
        return any(has_error(v) for v in node)
    return False


def merge(first, second):
    """Combine two reads of the same entity: keep the first, fill its gaps from the second."""
    if is_err(second):
        return first
    if is_err(first) or first is None or first == []:
        return second
    if isinstance(first, dict) and isinstance(second, dict):
        out = dict(first)
        for key, value in second.items():
            out[key] = merge(first[key], value) if key in first else value
        return out
    if isinstance(first, list) and isinstance(second, list) and len(first) == len(second):
        return [merge(a, b) for a, b in zip(first, second)]
    return first


def strip(node, path, sink):
    """Remove error markers, noting where each one was."""
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            if is_err(value):
                sink.append('%s%s: %s' % (path, key, value[ERR]))
            else:
                out[key] = strip(value, '%s%s.' % (path, key), sink)
        return out
    if isinstance(node, list):
        out = []
        for i, value in enumerate(node):
            if is_err(value):
                sink.append('%s%d: %s' % (path, i, value[ERR]))
                out.append(None)
            else:
                out.append(strip(value, '%s%d.' % (path, i), sink))
        return out
    return node


def set_collapsed(group, state):
    try:
        group.isCollapsed = state
    except Exception as exc:
        err(exc)


def collect_timeline(design, roll, tick):
    info = {'rolledForInputs': bool(roll), 'steps': []}
    timeline = quiet(lambda: design.timeline)
    if timeline is None:
        info['note'] = 'This design has no timeline (direct modeling mode).'
        return info

    marker = quiet(lambda: timeline.markerPosition)
    info['markerPosition'] = marker
    info['rowCount'] = quiet(lambda: timeline.count)
    collapsed = [g for g in each(quiet(lambda: timeline.timelineGroups)) if quiet(lambda: g.isCollapsed)]
    steps = []
    try:
        for group in collapsed:
            set_collapsed(group, False)
        if roll:
            quiet(timeline.moveToEnd)
        items = flatten(timeline)
        total = len(items) * (2 if roll else 1)

        # Pass 1: everything readable with the timeline at its end.
        for n, (item, group) in enumerate(items):
            tick(n, total)
            steps.append(describe_item(item, group, n + 1))

        # Pass 2: walk backwards, putting the marker just before each step. Fusion only
        # exposes many feature inputs (profiles, picked faces and edges) in that state.
        if roll:
            for done, n in enumerate(reversed(range(len(items)))):
                tick(len(items) + done, total)
                item, step = items[n][0], steps[n]
                if step['entity'] is None:
                    continue
                if step['entityType'] == 'Sketch' and not has_error(step['entity']):
                    continue
                try:
                    if not item.rollTo(True):
                        continue
                    entity = item.entity
                    if entity is not None:
                        step['entity'] = merge(step['entity'], dump_entity(entity, header_only=True))
                except Exception as exc:
                    err(exc)
    finally:
        for group in collapsed:
            set_collapsed(group, True)
        try:
            if marker is not None:
                timeline.markerPosition = marker
        except Exception as exc:
            err(exc)
            quiet(timeline.moveToEnd)

    for step in steps:
        sink = []
        cleaned = strip(step, '', sink)
        if sink:
            cleaned['unreadable'] = sink[:80]
        info['steps'].append(cleaned)
    return info


def collect(app, design, roll, tick=lambda done, total: None):
    """Everything that goes into the JSON file."""
    _ids.clear()
    del _script_bugs[:]
    _ctx['sketch'] = None

    data = {
        'exportedBy': 'ExportTimeline.py',
        'exportedAt': datetime.datetime.now().isoformat(timespec='seconds'),
        'fusionVersion': quiet(lambda: app.version),
        'document': quiet(lambda: app.activeDocument.name),
        'designType': read(design, 'designType'),
        'units': {
            'displayLength': quiet(lambda: design.unitsManager.defaultLengthUnits),
            'note': 'Raw numbers are in Fusion internal units: lengths cm, angles radians, '
                    'areas cm^2, volumes cm^3. Parameter expressions use the displayed units.',
        },
    }
    other = []
    data['parameters'] = strip(dump_parameters(design), 'parameters.', other)
    data['components'] = strip(dump_components(design), 'components.', other)
    root = quiet(lambda: design.rootComponent)
    data['rootComponent'] = quiet(lambda: root.name) if root is not None else None
    data['occurrences'] = strip(dump_occurrences(quiet(lambda: root.occurrences) if root is not None else None),
                                'occurrences.', other)
    data['timeline'] = collect_timeline(design, roll, tick)
    data = strip(data, '', other)
    if other:
        data['unreadable'] = other[:200]
    if _script_bugs:
        data['scriptWarnings'] = list(_script_bugs)
    return data


def to_json(node, level=0):
    """JSON text, indented, but with coordinate lists and small flat records on one line."""
    pad = ' ' * level
    flat = lambda values: all(not isinstance(v, (dict, list)) for v in values)
    if isinstance(node, dict) and node:
        if flat(node.values()) and len(node) <= 4:
            return json.dumps(node, ensure_ascii=False, default=str)
        rows = ['%s %s: %s' % (pad, json.dumps(str(key), ensure_ascii=False), to_json(value, level + 1))
                for key, value in node.items()]
        return '{\n' + ',\n'.join(rows) + '\n' + pad + '}'
    if isinstance(node, list) and node and not flat(node):
        rows = ['%s %s' % (pad, to_json(value, level + 1)) for value in node]
        return '[\n' + ',\n'.join(rows) + '\n' + pad + ']'
    return json.dumps(node, ensure_ascii=False, default=str)


# ---------------------------------------------------------------- entry point

def default_path(app):
    name = quiet(lambda: app.activeDocument.name) or 'design'
    name = re.sub(r'[^A-Za-z0-9._-]+', '_', name).strip('_') or 'design'
    folder = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'exports'))
    return folder, name + '_timeline.json'


def run(context):
    ui = None
    progress = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('Open a design in the Design workspace, then run this script again.',
                          'Export Timeline')
            return

        answer = ui.messageBox(
            'Also step the timeline marker back through every feature?\n\n'
            'Yes: complete export. Fusion only reveals many feature inputs (profiles, picked '
            'faces and edges) with the marker just before the feature. Slower on big designs; '
            'the marker is put back afterwards.\n\n'
            'No: quick export without moving the marker. Some inputs will be missing.',
            'Export Timeline',
            adsk.core.MessageBoxButtonTypes.YesNoCancelButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType)
        if answer == adsk.core.DialogResults.DialogCancel:
            return
        roll = answer == adsk.core.DialogResults.DialogYes

        folder, filename = default_path(app)
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError:
            folder = os.path.expanduser('~')
        dialog = ui.createFileDialog()
        dialog.title = 'Save timeline export'
        dialog.filter = 'JSON files (*.json)'
        dialog.initialDirectory = folder
        dialog.initialFilename = filename
        if dialog.showSave() != adsk.core.DialogResults.DialogOK:
            return
        path = dialog.filename

        progress = ui.createProgressDialog()
        progress.cancelButtonText = 'Cancel'
        progress.isBackgroundTranslucent = False
        progress.show('Export Timeline', 'Reading step %v of %m', 0, 1, 0)

        def tick(done, total):
            if progress.wasCancelled:
                raise Cancelled()
            progress.maximumValue = max(total, 1)
            progress.progressValue = done
            adsk.doEvents()

        try:
            data = collect(app, design, roll, tick)
        except Cancelled:
            progress.hide()
            ui.messageBox('Export cancelled. Nothing was written.', 'Export Timeline')
            return
        progress.hide()

        with open(path, 'w', encoding='utf-8') as handle:
            handle.write(to_json(data))
            handle.write('\n')

        steps = data['timeline']['steps']
        incomplete = sum(1 for s in steps if s.get('unreadable'))
        message = 'Wrote %d timeline steps and %d parameters to:\n%s' % (
            len(steps), len(data['parameters']), path)
        if incomplete:
            message += '\n\n%d steps have properties Fusion would not return; each lists them under "unreadable".' % incomplete
        if data.get('scriptWarnings'):
            message += '\n\n%d script warnings were recorded under "scriptWarnings".' % len(data['scriptWarnings'])
        ui.messageBox(message, 'Export Timeline')
    except Exception:
        if progress:
            quiet(progress.hide)
        if ui:
            ui.messageBox('Export Timeline failed:\n' + traceback.format_exc(), 'Export Timeline')
