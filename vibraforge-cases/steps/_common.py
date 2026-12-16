# Shared helpers for VibraForge Ski Cases steps (automatically included by run.py).


def offset_y_plane(component, y_expr, name=None):
    """Create a construction plane at exact model Y = y_expr (handles xZConstructionPlane normal sign)."""
    pl_xz = component.xZConstructionPlane
    ny = pl_xz.geometry.normal.y
    expr = str(y_expr).strip()
    if ny < 0:
        expr = '-(%s)' % expr
    return offset_plane(component, pl_xz, expr, name=name)
