# Read-only: what is selected and where the camera is looking.
def run(_context: str):
    ui = app.userInterface
    sels = ui.activeSelections
    log('selections:', sels.count)
    for i in range(sels.count):
        e = sels.item(i).entity
        p = sels.item(i).point
        info = [e.objectType.split('::')[-1]]
        try:
            b = e.body if hasattr(e, 'body') else e
            info.append('body=' + b.name)
            info.append('comp=' + b.parentComponent.name)
            bb = e.boundingBox
            info.append('bbox mm (%.1f %.1f %.1f)-(%.1f %.1f %.1f)' % (
                bb.minPoint.x / MM, bb.minPoint.y / MM, bb.minPoint.z / MM,
                bb.maxPoint.x / MM, bb.maxPoint.y / MM, bb.maxPoint.z / MM))
        except Exception as ex:
            info.append('err ' + str(ex)[:60])
        info.append('pick mm (%.1f %.1f %.1f)' % (p.x / MM, p.y / MM, p.z / MM))
        log(' ', *info)
    cam = app.activeViewport.camera
    log('eye mm (%.1f %.1f %.1f)' % (cam.eye.x / MM, cam.eye.y / MM, cam.eye.z / MM))
    log('target mm (%.1f %.1f %.1f)' % (cam.target.x / MM, cam.target.y / MM, cam.target.z / MM))
    log('up (%.2f %.2f %.2f)' % (cam.upVector.x, cam.upVector.y, cam.upVector.z))
    try:
        log('view extents mm %.1f' % (cam.viewExtents / MM))
    except Exception as ex:
        log('extents err', str(ex)[:60])
    log('doc', app.activeDocument.name)
    finish()
