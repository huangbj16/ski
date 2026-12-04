"""Run a step script inside Fusion 360 through Fusion's local MCP server.

  python run.py steps/STEP.py [--write] [--set key=value ...] [--project DIR] [--doc TAG]

Read-only unless --write is given: in read-only mode Fusion itself refuses any change
to the design. Listing, checking, exporting a backup and rendering work read-only.
Editing the design, hiding parts and saving a version need --write. Read-only is about
the design only: a read-only step can still write files such as pictures and backups.

Exit codes: 0 the step ran; 1 the script raised an error or a StepGuard rolled a step
back; 2 bad arguments or a missing file; 3 Fusion can't be reached; 4 Fusion stayed
busy with another run.

The step is appended to prelude.py (shared helpers) and sent to the server's
script-execution tool. --set values reach the step as the dict ARGS. Output folders
(backup/, renders/, versions/) and _last_output.txt go in --project, which defaults
to this folder. A file named _common.py next to the step is inserted before it, for
helpers shared by a project's steps. The step's log is printed even if it forgets to
call finish().

Runs are queued through a lock file in your home folder, so two scripts are never sent
to Fusion at once from this runner. Experimental, for several agents sharing one
Fusion: --doc TAG (or a file fusion_doc.txt holding the tag) makes the step run in the
Fusion document carrying that tag. --doc none ignores fusion_doc.txt for one run.
"""

import json
import os
import re
import sys
import time
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fusion_mcp  # noqa: E402

LOCK = os.path.join(os.path.expanduser('~'), '.cad_agent_fusion.lock')

# Appended after the step: prints the log even when the step forgets finish() or raises.
FOOTER = '''

_step_run = run


def run(_context):
    try:
        return _step_run(_context)
    finally:
        _finish_once()
'''


def take_lock(wait=1800):
    """Hold an operating-system lock on LOCK until this process ends. The system releases it
    even if the process is killed, so a dead run can never block the next one."""
    handle = open(LOCK, 'a+')
    start, told = time.time(), False
    while True:
        try:
            if os.name == 'nt':
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return handle
        except OSError:
            waited = time.time() - start
            if waited > wait:
                handle.close()
                raise TimeoutError('Fusion stayed busy with another run for %d s (lock file %s).' % (wait, LOCK))
            if waited > 5 and not told:
                print('Waiting for another run to finish in Fusion...', file=sys.stderr, flush=True)
                told = True
            time.sleep(0.5)


def read_tag(path):
    """The document tag in fusion_doc.txt: its first line, letters, digits, _ and - only."""
    try:
        with open(path, encoding='utf-8-sig') as handle:
            return handle.readline().strip()
    except UnicodeDecodeError:
        raise ValueError('%s is not plain UTF-8 text. Recreate it with only the tag in it.' % path)


def main(argv):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    # The step is the first argument that is neither a flag nor a flag's value, wherever it sits.
    step_at = None
    for n, a in enumerate(argv):
        if not a.startswith('-') and (n == 0 or argv[n - 1] not in ('--set', '--project', '--doc')):
            step_at = n
            break
    if step_at is None:
        print(__doc__)
        return 2
    step = argv[step_at]
    rest = argv[:step_at] + argv[step_at + 1:]
    write = False
    project = HERE
    args = {}
    doc = None
    i = 0
    while i < len(rest):
        if rest[i] == '--set' and i + 1 < len(rest) and '=' in rest[i + 1]:
            key, value = rest[i + 1].split('=', 1)
            args[key] = value
            i += 2
        elif rest[i] == '--project' and i + 1 < len(rest):
            project = os.path.abspath(rest[i + 1])
            i += 2
        elif rest[i] == '--doc' and i + 1 < len(rest):
            doc = rest[i + 1]
            i += 2
        elif rest[i] == '--write':
            write = True
            i += 1
        else:
            print('Unknown argument: %s\n%s' % (rest[i], __doc__), file=sys.stderr)
            return 2

    try:
        doc_file = os.path.join(HERE, 'fusion_doc.txt')
        if doc is None:
            doc = read_tag(doc_file) if os.path.exists(doc_file) else ''
        if doc == 'none':
            doc = ''
        if doc and not re.fullmatch(r'[A-Za-z0-9_-]{1,40}', doc):
            raise ValueError('A document tag may hold only letters, digits, _ and -. Got %r.' % doc)
        with open(os.path.join(HERE, 'prelude.py'), encoding='utf-8') as handle:
            prelude = handle.read()
        with open(step, encoding='utf-8') as handle:
            body = handle.read()
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    # Project helpers: a file named _common.py next to the step goes between the prelude and the step.
    common = os.path.join(os.path.dirname(os.path.abspath(step)), '_common.py')
    if os.path.exists(common) and os.path.abspath(step) != common:
        with open(common, encoding='utf-8') as handle:
            body = handle.read() + '\n\n' + body
    source = (prelude.replace('__PROJECT_DIR__', repr(project.replace('\\', '/')))
                     .replace('__ARGS__', repr(args))
                     .replace('__DOC__', repr(doc))
                     .replace('__WRITE__', repr(write))) + '\n\n' + body + FOOTER

    last = os.path.join(project, '_last_output.txt')
    lock = None
    try:
        lock = take_lock()          # one script in Fusion at a time
        if os.path.exists(last):
            os.remove(last)
        client = fusion_mcp.Client().connect()
        result = client.run_script(source, read_only=not write)
    except urllib.error.URLError as exc:
        print('Cannot reach Fusion\'s MCP server at %s (%s).\nIs Fusion open, and is "Fusion MCP Server '
              '(runs locally on this device)" ticked under Preferences > General > API?'
              % (fusion_mcp.URL, exc.reason), file=sys.stderr)
        return 3
    except TimeoutError as exc:
        print(str(exc), file=sys.stderr)
        return 4
    except (RuntimeError, OSError) as exc:
        print('The connection to Fusion failed: %s' % exc, file=sys.stderr)
        return 3
    finally:
        if lock:
            lock.close()

    text = [part.get('text', '') for part in (result or {}).get('content') or [] if part.get('type') == 'text']
    raw = '\n'.join(text)
    message, error = raw, ''
    try:
        reply = json.loads(raw)
        if isinstance(reply, dict):
            message = reply.get('message') or ''
            if reply.get('success') is False:
                error = reply.get('error') or 'Fusion reported that the script failed.'
    except Exception:
        pass
    # Fusion sometimes returns no output even though the script ran: fall back to the log file finish() wrote.
    if not message.strip() and os.path.exists(last):
        with open(last, encoding='utf-8') as handle:
            message = handle.read()
    if message.strip():
        print(message)
    elif not error:
        print('(no output: check Fusion, the script may still have run)')
    if error:
        print(error.strip(), file=sys.stderr)
        return 1
    if (result or {}).get('isError'):
        print('(Fusion reported an error)', file=sys.stderr)
        return 1
    if '] FAILED:' in message:
        print('(a StepGuard caught a failure and rolled the step back)', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
