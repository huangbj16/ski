# CAD agent starter kit (Fusion 360)

**Start here.** This file is for you. `CLAUDE.md` is for the AI agent, and it reads that one by itself.

The kit lets an AI coding agent, such as Claude Code, read and edit a Fusion 360 design by script. It goes with
the guide "Prompting an AI Agent for CAD Work" and saves the agent from writing its own connection, safety nets
and checks.

## What you need

- Fusion 360 with **Preferences > General > API > Fusion MCP Server (runs locally on this device)** ticked.
  If the setting is not there, update Fusion.
- Python 3.9 or later. Everything here uses the standard library only, except `analyze_step.py`.
  The commands below say `python`; on macOS type `python3`.
- Fusion open, with your design as the active tab.
- This folder somewhere Fusion can write to. Fusion, not Python, writes the backups, pictures and copies.

## Quick start

Run these from this folder. None of them changes the design.

```
python fusion_mcp.py tools                   # is the connection working?
python run.py steps/list_design.py           # what is open: timeline health, bodies, volumes
python run.py steps/check_overlaps.py        # do any parts overlap?
python run.py steps/backup.py                # export a backup copy into backup/
```

Or start the agent in this folder and let it do the same with the guide's "First time" prompt:

```
Read README.md and CLAUDE.md in this folder. Run fusion_mcp.py tools, then
steps/list_design.py and steps/check_overlaps.py, and tell me what you find.
Then run steps/backup.py, tell me where the backup is, and record it as v0
in CHANGELOG.md with each body's volume. Change nothing in the design.
```

Next, get the spec written down before any design work. This prompt has the agent interview you and write
`HANDOFF.md`:

```
Before we design anything, grill me until the spec is complete. Ask one question at a
time and wait for my answer: the goal and who uses it, the bought parts and their
models, how it will be made (process, materials, machine limits), hard rules, and
which way is up. Push back on vague answers. Then write the spec into HANDOFF.md,
list what is still unknown, and wait for me to say it is complete.
```

Start each later session with this prompt:

```
Read HANDOFF.md and CHANGELOG.md. The open design should be v[N]; check its body
volumes against that entry before changing anything. Follow the rules in CLAUDE.md
and HANDOFF.md. Don't save the Fusion document itself unless I ask.
```

## What is here

| File | What it does | Changes the design? |
|---|---|---|
| `README.md` | This file | |
| `CLAUDE.md` | Standing rules for the agent: the loop for every change, the checks, Fusion API quirks | |
| `templates/` | Blank `HANDOFF.md` (the spec and current state) and `CHANGELOG.md` (one row per saved version). The agent copies them into this folder in its first session | |
| `fusion_mcp.py` | Client for Fusion's local server. `tools` lists its tools; `export` writes the design history. Prefer `run.py` for running scripts | `export --roll` moves the timeline marker and puts it back. `script FILE` can change the design unless you add `--read-only` |
| `run.py` | Runs a step from `steps/` inside Fusion. Read-only unless you add `--write` | Only with `--write` |
| `prelude.py` | Helpers every step can use: units, lookups, sketch and extrude helpers, volume and size, timeline groups, and `StepGuard`, which removes what a failed step added | |
| `steps/list_design.py` | Lists timeline health and every body with its volume and size | No |
| `steps/read_selection.py` | Reports what you have selected in Fusion, so you can point instead of describe | No |
| `steps/check_overlaps.py` | Overlap volume of every pair of visible bodies | No |
| `steps/backup.py` | Exports the open design to `backup/` with a timestamp | No; writes a file only |
| `steps/render_views.py` | Saves seven pictures to `renders/`; can hide named components or bodies | No, unless you hide parts (`--write`); restores camera and visibility |
| `steps/save_version.py` | Exports a numbered copy to `versions/`, reopens it and compares it with the open design, refuses to overwrite | Needs `--write`; writes a file only |
| `steps/tag_this_design.py` | Only for several agents sharing one Fusion (below) | Needs `--write`; adds a hidden tag |
| `ExportTimeline/` | Fusion script that writes the design history (every step with its inputs) to JSON | No |
| `analyze_step.py` | Measures every solid in a STEP file and draws it from four sides. Needs `pip install cadquery matplotlib`. Use: `python analyze_step.py FILE.step OUT.png` | Not a Fusion script |

"Read-only" is about the design. A read-only step can still write files, such as pictures and backups.

## Exporting the design history

```
python fusion_mcp.py export           # quick, read-only; some feature inputs will be missing
python fusion_mcp.py export --roll    # complete: steps the timeline marker back through every feature, then restores it
```

The JSON lands in `exports/`. Export again after any change, because the file goes out of date. You can also
run `ExportTimeline` from inside Fusion: **Utilities > Add-Ins > Scripts and Add-Ins**, add the folder, Run.

## Writing a new step

Ask the agent to write each edit as a new numbered file in `steps/`. The shape of a step:

```python
def run(_context: str):
    start = timeline().count
    with StepGuard('add 5 mm test hole'):
        sk = root.sketches.add(root.xYConstructionPlane)
        sk.name = 'sk test hole'
        add_circle(sk, (10, 10, 0), 5)
        extrude_through(root, profile_by_area(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                        name='test hole')
    group_since(start, 'test hole')
```

Run it with `python run.py steps/10_test_hole.py --write`.

If a step fails inside a `StepGuard`, the guard deletes the timeline rows the step added. It does not restore
anything the step deleted or edited, so keep the numbered copies: they are the real way back.

## If something goes wrong

- **"Cannot reach Fusion's MCP server"**: Fusion is closed, or the setting is not ticked.
- **A step prints nothing**: read `_last_output.txt`. Fusion sometimes returns no output although the script ran.
- **The wrong design changed**: the server acts on whichever design tab is active. Don't switch tabs while the
  agent is working.
- **"Waiting for another run to finish in Fusion"**: another `run.py` is still running. Runs are queued through
  the lock file `.cad_agent_fusion.lock` in your home folder. It frees itself when that run ends, even if it
  was killed.
- **A long step is cut off**: agent tools often stop a command after two minutes. Ask the agent to give long
  steps (big overlap checks, `export --roll`) a longer time limit.
- **No server at all**: run a step by hand from **Utilities > Add-Ins > Scripts and Add-Ins**. Paste
  `prelude.py` above the step first, and in it replace `__PROJECT_DIR__` with a quoted folder path that uses
  forward slashes, `__ARGS__` with `{}`, `__DOC__` with `''` and `__WRITE__` with `True`.

## Several agents, one Fusion (experimental)

Fusion's server acts on whichever design tab is active, so two agents would normally trample each other.
To let them share one Fusion, give each agent its own copy of this folder and put a different one-word tag
in a file named `fusion_doc.txt` in each copy. `run.py` then runs every step in the Fusion document carrying
that tag, whichever tab is in front, and brings that tab to the front as it does so.

- A tagged document starts **empty**: the first `--write` run creates it. To use a design that is already
  open instead, tag it first: `python run.py steps/tag_this_design.py --write --doc none --set tag=NAME`.
- Backups and version copies keep the tag. Open one next to the original and `run.py` stops and asks you to
  close one of them.
- Use `run.py` only. `fusion_mcp.py script` and `fusion_mcp.py export` skip the tag and the queue.

## What was tested

The client, `ExportTimeline`, `read_selection.py` and `analyze_step.py` are unchanged from a project where an
agent took one design through about 20 versions. `run.py`, `prelude.py` and the other steps were generalised
from that project's scripts.

Every script except `analyze_step.py` was run in Fusion on Windows 11 on 2026-11-25 against a small test model
(two overlapping blocks, one with a through hole). The volumes and the overlap matched hand calculation, a
failed step was rolled back, and the renders were checked by eye. Eight agents then shared one Fusion through
the tag and queue for a design exercise.

Not tested: macOS, designs with several components or nested sub-assemblies, designs without a timeline
(direct modelling), and `analyze_step.py`. Run the read-only steps first on a design you have backed up.
