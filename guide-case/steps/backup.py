# Export the open design as a Fusion archive into backup/. Never overwrites: the name carries a timestamp.
# Run this before the first change of a session. It works in read-only mode: exporting changes nothing.
# It fails loudly if no file was written (Fusion cannot archive some designs, such as ones with linked parts).
#
#   python run.py steps/backup.py
import datetime


def run(_context: str):
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    path = os.path.join(out_dir('backup'), '%s_%s.f3d' % (safe_name(app.activeDocument.name), stamp))
    if os.path.exists(path):
        raise RuntimeError('refusing to overwrite existing ' + path)
    em = design.exportManager
    ok = em.execute(em.createFusionArchiveExportOptions(path))
    size = os.path.getsize(path) if os.path.exists(path) else 0
    log('export ok:', ok, path, size)
    log('timeline:', timeline_summary())
    if not ok or size == 0:
        raise RuntimeError('BACKUP FAILED: Fusion did not write %s. Do not change the design.' % path)
    finish()
