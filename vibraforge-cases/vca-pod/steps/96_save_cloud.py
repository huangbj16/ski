# Step 96: save the open document to a Fusion cloud project for the first time.
#   --set project="Your Fusion project" --set name=20261220_vca_shirt_pod [--set description="..."]
# Refuses if the document is already saved or the project already holds a file with that name.
import time


def run(_context: str):
    need_write('Saving the document')
    proj_name = ARGS.get('project')
    if not proj_name:
        raise RuntimeError('Say which Fusion project: --set project="Project name"')
    name = ARGS.get('name', '20261220_vca_shirt_pod')
    doc = app.activeDocument
    if doc.isSaved and doc.dataFile:
        raise RuntimeError('This document is already saved as %r; use File > Save for a new version.' % doc.dataFile.name)
    proj = None
    for i in range(app.data.dataProjects.count):
        if app.data.dataProjects.item(i).name == proj_name:
            proj = app.data.dataProjects.item(i)
    if proj is None:
        raise RuntimeError('No Fusion project named %r' % proj_name)
    folder = proj.rootFolder
    for j in range(folder.dataFiles.count):
        if folder.dataFiles.item(j).name == name:
            raise RuntimeError('%r already holds a file named %r' % (proj_name, name))
    desc = ARGS.get('description', 'VCA big-motor shirt pod, snap (A) and twist (B) variants')
    ok = doc.saveAs(name, folder, desc, '')
    log('saveAs returned', ok)
    t0 = time.time()
    while time.time() - t0 < 120:
        adsk.doEvents()
        df = doc.dataFile
        if df is not None and doc.isSaved:
            log('saved: %s / %s, version %s, id %s' % (proj_name, df.name, df.latestVersionNumber, df.id))
            return
        time.sleep(0.5)
    log('saveAs did not finish within 120 s; check the Data Panel')
