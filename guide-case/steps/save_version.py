# Save the open design as a new numbered copy in versions/, then reopen the copy and compare it.
# Never overwrites an older copy, and does not save the open document itself.
#
#   python run.py steps/save_version.py --write --set name=bracket_v03_shorter_arm
#
# Afterwards add a row to CHANGELOG.md: what changed, each body's volume, and how to undo it.
def body_volumes(des):
    return sorted((c.name, b.name, round(b.physicalProperties.volume * 1000, 2))
                  for c in des.allComponents for b in c.bRepBodies)


def run(_context: str):
    need_write('Saving a version (it opens the copy to check it)')
    if not ARGS.get('name'):
        raise RuntimeError('Give the version a name: --set name=<design>_v<N>_<what_changed>')
    name = safe_name(ARGS['name'])
    src_doc = app.activeDocument
    path = os.path.join(out_dir('versions'), name + '.f3d')
    if os.path.exists(path):
        raise RuntimeError('refusing to overwrite existing ' + path)
    em = design.exportManager
    ok = em.execute(em.createFusionArchiveExportOptions(path))
    size = os.path.getsize(path) if os.path.exists(path) else 0
    log('export ok:', ok, path, size)
    if not ok or size == 0:
        raise RuntimeError('SAVE FAILED: Fusion did not write ' + path)

    # reopen the copy as a separate document, compare it, close it without saving
    before = body_volumes(design)
    opts = app.importManager.createFusionArchiveImportOptions(path)
    new_doc = app.importManager.importToNewDocument(opts)
    after = None
    try:
        d2 = adsk.fusion.Design.cast(new_doc.products.itemByProductType('DesignProductType'))
        after = body_volumes(d2)
        log('copy: components', d2.allComponents.count)
        for comp_name, body_name, vol in after:
            log('copy: %-30s %-20s %12.2f mm3' % (comp_name, body_name, vol))
    finally:
        try:
            new_doc.close(False)
        except Exception as exc:
            log('could not close the copy; close it by hand without saving:', exc)
        try:
            src_doc.activate()
        except Exception as exc:
            log('could not switch back to the design:', exc)
    log('active document again:', app.activeDocument.name)
    # The root component of an unsaved design is named after its document, so compare bodies and volumes only.
    if [r[1:] for r in before] != [r[1:] for r in after]:
        raise RuntimeError('COPY DIFFERS from the open design. Open design: %s. Copy: %s.' % (before, after))
    log('copy matches the open design: %d bodies, same volumes' % len(after))
    finish()
